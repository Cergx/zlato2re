// Visible, operator-controlled RE iteration loop for the zlato2re checkout.
//
// Why this exists: the headless adapter (tools/opencode_autonomous.py) creates a
// separate headless session. This plugin instead repeats work in the *visible*
// session where the operator armed it, so every invocation keeps its messages,
// tool calls and permissions on screen.
//
// Contract (see docs/OPENCODE_AUTONOMOUS.md):
//  - `/re-loop-start [count]` arms the loop for the invoking session and sends the
//    first invocation; `/re-loop-stop` forbids the next send (the running
//    invocation keeps going and can be interrupted normally); `/re-loop-status`
//    reports state.
//  - One invocation at a time, in the same session, bounded by `count`
//    (hard max HARD_MAX_SENDS).
//  - A send happens only when the previous invocation succeeded AND accounting is
//    clean AND a new iteration was durably consumed (RE mode) AND the free model is
//    available AND no other executor owns the checkout.
//  - Every failure mode (failed/interrupted run, timeout, missing free model,
//    unfinished iteration, pending review/report, another executor) halts the loop
//    instead of retrying.
//
// Runtime state lives under runs/opencode-loop/ (state.json, log.jsonl,
// driver.lock) and is never shared with the headless runner's control files.

export const ID = "zlato2re.re-loop"
export const HARD_MAX_SENDS = 10
export const DEFAULT_SENDS = 3
const BUSY_TIMEOUT_MS = 5 * 60 * 1000
const TERMINAL_TIMEOUT_MS = 120 * 60 * 1000
const GAP_MS = 1500
const PROMPT_FILE = ".opencode/re-loop-prompt.md"

/**
 * Pure continuation decision. `facts` is a snapshot gathered before a send:
 *   stopMarker   - runs/opencode-control/STOP exists (shared stop signal)
 *   outcome      - outcome of the previous invocation: null | succeeded | failed |
 *                  interrupted | timeout
 *   freeModel    - { ok, detail }
 *   otherExecutor- "" or a description of the competing owner
 *   accounting   - { ok, reason }
 *   progress     - true when a new iteration was consumed since the last send
 * Returns { action: "send" | "halt" | "ignore", reason }.
 */
export function decideNext(state, facts) {
  if (!state || state.enabled !== true) return { action: "ignore", reason: "not armed" }
  if (facts.stopMarker) return { action: "halt", reason: "shared STOP marker present" }
  if (state.remaining <= 0) return { action: "halt", reason: "send bound reached" }
  if (facts.outcome && facts.outcome !== "succeeded") {
    return { action: "halt", reason: "previous invocation " + facts.outcome }
  }
  if (!facts.freeModel || facts.freeModel.ok !== true) {
    return { action: "halt", reason: "free model unavailable" + (facts.freeModel?.detail ? ": " + facts.freeModel.detail : "") }
  }
  if (facts.otherExecutor) return { action: "halt", reason: "another executor owns the checkout: " + facts.otherExecutor }
  if (!facts.accounting || facts.accounting.ok !== true) {
    return { action: "halt", reason: "accounting not clean" + (facts.accounting?.reason ? ": " + facts.accounting.reason : "") }
  }
  // The first send needs no progress: the invocation that is about to start is the
  // one that must consume a new iteration. Every later send requires that the
  // previous invocation actually consumed one.
  if (state.mode === "re" && state.sent > 0 && facts.progress !== true) {
    return { action: "halt", reason: "no durable iteration progress since the previous invocation" }
  }
  return { action: "send", reason: "invocation " + (state.sent + 1) + " of " + (state.sent + state.remaining) }
}

export function parseInvocation(text) {
  const raw = String(text ?? "")
  const match = /(\d+)/.exec(raw)
  return { count: match ? Number(match[1]) : DEFAULT_SENDS }
}

export function isAlive(pid) {
  try {
    process.kill(pid, 0)
    return true
  } catch (error) {
    return Boolean(error) && error.code === "EPERM"
  }
}

export function progressSince(baseline, now) {
  if (!now || now.ok !== true) return false
  const base = baseline || {}
  const maxNow = Math.max(0, ...(now.ids || []))
  const maxBase = Math.max(0, ...(base.ids || []))
  return maxNow > maxBase || (now.counted || 0) > (base.counted || 0)
}

function diagnosticPrompt(sessionID, sent, bound) {
  return [
    "DIAGNOSTIC ONLY - visible RE-loop verification, not an RE iteration.",
    "Do not start RE, do not run tests/builds, do not edit files, do not touch accounting.",
    "Read runs/opencode-loop/state.json and the tail of runs/opencode-loop/log.jsonl,",
    "then report exactly one line in the form:",
    "DIAG_OK session=<id> sent=<n> remaining=<n> armed=<true|false>",
    "and stop.",
  ].join(" ")
}

export default {
  id: ID,
  async setup(ctx) {
    // A throw from setup surfaces as a failed plugin in the TUI; fail closed instead.
    try {
      const fs = await import("node:fs")
      const path = await import("node:path")
      const cp = await import("node:child_process")

      const dir = ctx?.location?.directory || process.cwd()
      const runDir = path.join(dir, "runs", "opencode-loop")
      const statePath = path.join(runDir, "state.json")
      const logPath = path.join(runDir, "log.jsonl")
      const lockPath = path.join(runDir, "driver.lock")
      const statusPath = path.join(runDir, "status.txt")
      const controlDir = path.join(dir, "runs", "opencode-control")

      if (!ctx?.session?.prompt || !ctx?.command?.transform || !ctx?.event?.subscribe) return async () => {}

      const iso = () => new Date().toISOString()
      const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms))
      const log = (entry) => {
        try {
          fs.mkdirSync(runDir, { recursive: true })
          fs.appendFileSync(logPath, JSON.stringify({ utc: iso(), ...entry }) + "\n")
        } catch {}
      }
      const emptyState = () => ({
        version: 1,
        enabled: false,
        run: null,
        sessionID: null,
        mode: null,
        remaining: 0,
        sent: 0,
        sending: false,
        stopReason: "",
        notice: "",
        armedUtc: "",
        lastSendUtc: "",
        baseline: null,
        history: [],
      })
      const readState = () => {
        try {
          return { ...emptyState(), ...JSON.parse(fs.readFileSync(statePath, "utf8")) }
        } catch {
          return emptyState()
        }
      }
      const writeState = (state) => {
        try {
          fs.mkdirSync(runDir, { recursive: true })
          state.history = (state.history || []).slice(-20)
          fs.writeFileSync(statePath, JSON.stringify(state, null, 2) + "\n")
        } catch {}
      }
      const note = (state, text) => {
        state.notice = text
        try {
          state.history = [...(state.history || []), { utc: iso(), text }].slice(-20)
        } catch {}
      }

      // ---- shared signals -------------------------------------------------
      const stopMarker = () => {
        try { return fs.existsSync(path.join(controlDir, "STOP")) } catch { return false }
      }
      const competingExecutor = () => {
        try {
          const owner = JSON.parse(fs.readFileSync(path.join(controlDir, "owner.json"), "utf8"))
          if (owner?.status && owner.status !== "idle" && owner.status !== "reconciled") {
            return "runner status " + owner.status + " (pid " + owner.pid + ")"
          }
        } catch {}
        try {
          const lock = path.join(controlDir, "executor.lock")
          if (fs.existsSync(lock)) {
            const held = JSON.parse(fs.readFileSync(lock, "utf8"))
            if (held?.pid && isAlive(held.pid)) return "headless executor.lock held by pid " + held.pid
          }
        } catch {}
        try {
          const bridgeLocks = fs.readdirSync(path.join(dir, "runs", "opencode-migration"))
            .filter((name) => name.endsWith(".lock"))
          if (bridgeLocks.length) return "specialist bridge lock present: " + bridgeLocks.join(", ")
        } catch {}
        return ""
      }
      const accounting = () => new Promise((resolve) => {
        cp.execFile("python", ["tools/re_workflow.py", "status"], { cwd: dir, timeout: 60000, windowsHide: true },
          (error, stdout) => {
            if (error) return resolve({ ok: false, reason: "status command failed: " + (error.message || error) })
            try {
              const line = String(stdout).trim().split(/\r?\n/).pop()
              const parsed = JSON.parse(line)
              if (parsed.decision !== "execute") return resolve({ ok: false, reason: "decision " + parsed.decision })
              if ((parsed.unfinished || []).length) return resolve({ ok: false, reason: "unfinished iteration present" })
              if (parsed.reporting) return resolve({ ok: false, reason: "results reporting pending" })
              if ((parsed.unreported_highwater || []).length) return resolve({ ok: false, reason: "unreported highwater" })
              resolve({ ok: true, reason: "", ids: parsed.iteration_ids || [], counted: parsed.counted_iterations || 0, cycle: parsed.cycle_id, next: parsed.next_iteration })
            } catch {
              resolve({ ok: false, reason: "status output not parsable" })
            }
          })
      })
      const freeModel = async () => {
        try {
          const models = await ctx.model.list()
          const list = Array.isArray(models) ? models : (models?.data ?? [])
          const found = list.find((model) => model.providerID === "opencode" && model.id === "deepseek-v4.1-flash-free")
          if (!found) return { ok: false, detail: "opencode/deepseek-v4.1-flash-free is not offered" }
          if (found.enabled === false) return { ok: false, detail: "opencode/deepseek-v4.1-flash-free is disabled" }
          return { ok: true, detail: "" }
        } catch (error) {
          return { ok: false, detail: "model registry unavailable: " + (error?.message || error) }
        }
      }

      // ---- single-driver ownership ---------------------------------------
      // The lock file is defence in depth: the state's `run` token already makes a
      // disarmed or superseded pump unable to send. The lock keeps a competing
      // process (or a second arm while a pump is winding down) from starting one.
      const acquireDriver = (token) => {
        try {
          fs.mkdirSync(runDir, { recursive: true })
          fs.writeFileSync(lockPath, JSON.stringify({ token, pid: process.pid, utc: iso() }) + "\n", { flag: "wx" })
          return true
        } catch {}
        try {
          const held = JSON.parse(fs.readFileSync(lockPath, "utf8"))
          const ours = held?.pid === process.pid
          if (ours || !held?.pid || !isAlive(held.pid)) {
            if (held?.token) log({ t: "lock-takeover", previous: held.token, ours })
            fs.writeFileSync(lockPath, JSON.stringify({ token, pid: process.pid, utc: iso() }) + "\n")
            return true
          }
        } catch {}
        return false
      }
      const releaseDriver = (token) => {
        try {
          if (token) {
            const held = JSON.parse(fs.readFileSync(lockPath, "utf8"))
            if (held?.token && held.token !== token) { log({ t: "lock-left-to-owner", held: held.token }); return }
          }
          fs.unlinkSync(lockPath)
        } catch {}
      }

      // ---- turn boundaries ------------------------------------------------
      // An invocation boundary is anchored on the inbox item we sent: only the
      // delivery of *our* item proves that the execution which follows is ours.
      // Bare execution/step events cannot be told apart from the execution of the
      // command that armed the loop, which would desynchronise the send counter.
      let deliveredWaiter = null
      let terminalWaiter = null
      let recentDelivered = []
      let disposed = false
      const settle = (waiter, value) => {
        if (waiter && waiter.resolve) {
          const resolve = waiter.resolve
          waiter.resolve = null
          resolve(value)
        }
      }
      const waitDelivered = (sessionID) => {
        const waiter = { sessionID, inboxID: null, resolve: null }
        const promise = new Promise((resolve) => { waiter.resolve = resolve })
        deliveredWaiter = waiter
        setTimeout(() => {
          if (deliveredWaiter === waiter) {
            deliveredWaiter = null
            settle(waiter, "timeout")
          }
        }, BUSY_TIMEOUT_MS)
        return { waiter, promise }
      }
      const waitTerminal = (sessionID) => new Promise((resolve) => {
        terminalWaiter = { sessionID, resolve }
        setTimeout(() => { if (terminalWaiter && terminalWaiter.sessionID === sessionID) terminalWaiter = null; resolve("timeout") }, TERMINAL_TIMEOUT_MS)
      })

      let pumping = null
      const halt = async (state, reason) => {
        state.enabled = false
        state.stopReason = reason
        note(state, "halted: " + reason)
        writeState(state)
        log({ t: "halt", reason })
        announce("re-loop halted: " + reason + " (no further invocation will be sent; see runs/opencode-loop/status.txt and log.jsonl)")
      }

      const promptText = (state, index) => {
        const body = state.mode === "diag"
          ? diagnosticPrompt(state.sessionID, index, state.sent + state.remaining)
          : String(state.promptText || "").trim()
        const marker = "[re-loop invocation " + index + " of " + (state.sent + state.remaining) +
          ", mode=" + state.mode + ", session=" + state.sessionID + ", utc=" + iso() + "]"
        return body + "\n\n" + marker
      }

      const pump = async (sessionID, token) => {
        log({ t: "pump-start", sessionID, token })
        let outcome = null
        try {
          for (;;) {
            const state = readState()
            if (disposed) { log({ t: "pump-end", reason: "plugin disposed" }); return }
            if (!state.enabled || state.run !== token) { log({ t: "pump-end", reason: "disarmed" }); return }
            if (state.sessionID !== sessionID) { log({ t: "pump-end", reason: "session changed" }); return }

            const book = await accounting()
            const facts = {
              stopMarker: stopMarker(),
              outcome,
              freeModel: await freeModel(),
              otherExecutor: competingExecutor(),
              accounting: book,
              progress: progressSince(state.baseline, book),
            }
            const verdict = decideNext(state, facts)
            log({ t: "decide", action: verdict.action, reason: verdict.reason, sent: state.sent, remaining: state.remaining })
            if (verdict.action !== "send") { await halt(state, verdict.reason); return }

            const index = state.sent + 1
            const text = promptText(state, index)
            const sending = { ...readState(), sending: true }
            writeState(sending)

            const delivery = waitDelivered(sessionID)
            let inboxID = null
            try {
              const sent = await ctx.session.prompt({ sessionID, text, delivery: "queue" })
              inboxID = sent?.id ?? sent?.data?.id ?? null
            } catch (error) {
              await halt(readState(), "send failed: " + (error?.message || error))
              return
            }
            delivery.waiter.inboxID = inboxID || "*"
            if (inboxID && recentDelivered.some((entry) => entry.sessionID === sessionID && entry.inboxID === inboxID)) {
              settle(delivery.waiter, "delivered")
            }
            const afterSend = readState()
            afterSend.sent = index
            afterSend.remaining = Math.max(0, (afterSend.remaining || 0) - 1)
            afterSend.sending = false
            afterSend.lastSendUtc = iso()
            // Snapshot taken before this send: the next iteration must show strictly
            // more consumed iterations, otherwise the loop halts instead of repeating.
            afterSend.baseline = { ids: book.ids || [], counted: book.counted || 0 }
            writeState(afterSend)
            log({ t: "sent", index, remaining: afterSend.remaining, inboxID, text: text.slice(0, 160) })

            if (await delivery.promise !== "delivered") { await halt(readState(), "timed out waiting for the invocation to start"); return }
            outcome = await waitTerminal(sessionID)
            log({ t: "terminal", outcome })
            if (outcome === "timeout") { await halt(readState(), "timed out waiting for the invocation to finish"); return }
            if (outcome !== "succeeded") { await halt(readState(), "previous invocation " + outcome); return }
            await sleep(GAP_MS)
          }
        } catch (error) {
          log({ t: "pump-error", error: String(error?.message || error) })
          try { await halt(readState(), "internal error: " + (error?.message || error)) } catch {}
        } finally {
          if (pumping === token) pumping = null
          releaseDriver(token)
        }
      }

      const startPump = (sessionID, token) => {
        if (pumping) { log({ t: "pump-skip", reason: "already pumping", token: pumping }); return }
        pumping = token
        void pump(sessionID, token)
      }

      // ---- reporting -------------------------------------------------------
      // Notices go to runs/opencode-loop/status.txt and log.jsonl only.
      // ctx.session.synthetic() must never be used: measured on 2.0.32 it starts a model
      // turn in the loop's own session, i.e. an unaccounted invocation that also delays
      // the next real one. The ban is asserted by tools/re_loop_selftest.mjs.
      const announce = (text) => {
        const body = String(text)
        try {
          fs.mkdirSync(runDir, { recursive: true })
          fs.writeFileSync(statusPath, iso() + "  " + body.split("\n").join("\n           ") + "\n")
        } catch {}
        log({ t: "notice", text: body })
      }

      const arm = async ({ sessionID, mode, count }) => {
        if (!sessionID) { log({ t: "arm-refused", reason: "no session" }); return }
        const current = readState()
        if (current.enabled) {
          announce("re-loop: already armed for " + current.sessionID + " (mode " + current.mode + "). Run /re-loop-stop first.")
          return
        }
        if (!Number.isFinite(count) || count < 1) { announce("re-loop: count must be >= 1"); return }
        if (count > HARD_MAX_SENDS) { announce("re-loop: count " + count + " exceeds the hard maximum " + HARD_MAX_SENDS); return }
        let body = ""
        if (mode === "re") {
          try {
            body = fs.readFileSync(path.join(dir, PROMPT_FILE), "utf8").trim()
          } catch {
            announce("re-loop: cannot read " + PROMPT_FILE + "; refusing to arm")
            return
          }
          if (!body) { announce("re-loop: " + PROMPT_FILE + " is empty; refusing to arm"); return }
        }
        const competing = competingExecutor()
        if (competing) { announce("re-loop: refused - " + competing); return }
        if (stopMarker()) { announce("re-loop: refused - runs/opencode-control/STOP is present"); return }
        const book = await accounting()
        if (!book.ok) { announce("re-loop: refused - accounting not clean: " + book.reason); return }
        const model = await freeModel()
        if (!model.ok) { announce("re-loop: refused - " + model.detail); return }
        const token = "run-" + Date.now().toString(36) + "-" + Math.random().toString(36).slice(2, 8)
        if (!acquireDriver(token)) {
          announce("re-loop: refused - another loop driver holds " + lockPath)
          return
        }
        const state = {
          ...emptyState(),
          enabled: true,
          run: token,
          sessionID,
          mode,
          remaining: count,
          sent: 0,
          promptText: body,
          armedUtc: iso(),
          baseline: { ids: book.ids || [], counted: book.counted || 0 },
        }
        note(state, "armed for " + sessionID + " mode=" + mode + " count=" + count)
        writeState(state)
        log({ t: "arm", sessionID, mode, count, token, cycle: book.cycle, next: book.next })
        announce("re-loop armed: mode=" + mode + ", " + count + " invocation(s), session " + sessionID + ". Stop with /re-loop-stop.")
        startPump(sessionID, token)
      }

      const stop = async ({ sessionID }) => {
        const state = readState()
        if (!state.enabled) { announce("re-loop: not armed"); return }
        state.enabled = false
        state.stopReason = "operator stop"
        note(state, "stopped by operator")
        writeState(state)
        log({ t: "stop", sessionID: state.sessionID, sent: state.sent, remaining: state.remaining })
        releaseDriver(state.run)
        announce("re-loop stopped: no next invocation will be sent. The invocation currently running keeps going - interrupt it with Esc if you want it to end.")
      }

      const status = async ({ sessionID }) => {
        const state = readState()
        const lines = [
          "re-loop: enabled=" + state.enabled + " mode=" + state.mode + " session=" + state.sessionID,
          "sent=" + state.sent + " remaining=" + state.remaining + " stopReason=" + (state.stopReason || "-"),
          "promptFile=" + (state.mode === "re" ? PROMPT_FILE : "(built-in diagnostic)"),
          "state=" + statePath,
        ]
        if (state.notice) lines.push("notice=" + state.notice)
        if (stopMarker()) lines.push("shared STOP marker present - the loop will not send")
        const competing = competingExecutor()
        if (competing) lines.push("competing executor: " + competing)
        announce(lines.join("\n"))
      }

      // ---- command registration ------------------------------------------
      const define = (name, description, run) => ({
        name,
        description,
        execute: async (input) => {
          try {
            const parts = Array.isArray(input?.prompt?.parts)
              ? input.prompt.parts.map((part) => part?.text ?? "").join(" ")
              : ""
            const text = [input?.prompt?.text ?? "", parts].filter(Boolean).join(" ")
            await run({ sessionID: input?.sessionID, text })
          } catch (error) {
            log({ t: "command-error", name, error: String(error?.message || error) })
          }
        },
      })
      await ctx.command.transform((editor) => {
        editor.add(define("re-loop-start", "RE loop: run N bounded RE invocations in this visible session (" + PROMPT_FILE + ")", async ({ sessionID, text }) => {
          await arm({ sessionID, mode: "re", count: parseInvocation(text).count })
        }))
        editor.add(define("re-loop-diag", "RE loop: verification-only diagnostic invocations (no RE, no accounting change)", async ({ sessionID, text }) => {
          await arm({ sessionID, mode: "diag", count: parseInvocation(text).count })
        }))
        editor.add(define("re-loop-stop", "RE loop: forbid the next invocation (the running one continues)", async ({ sessionID }) => {
          await stop({ sessionID })
        }))
        editor.add(define("re-loop-status", "RE loop: show arm state, counters and stop reason", async ({ sessionID }) => {
          await status({ sessionID })
        }))
      })
      log({ t: "setup", version: ctx?.app?.version, dir, runDir })

      // ---- event feed ------------------------------------------------------
      const controller = new AbortController()
      void (async () => {
        try {
          for await (const event of ctx.event.subscribe({ signal: controller.signal })) {
            const type = event?.type
            const data = event?.data ?? {}
            const sessionID = data.sessionID ?? data.session?.id ?? data.info?.id
            if (type === "session.inbox.delivered") {
              if (sessionID) {
                recentDelivered.push({ sessionID, inboxID: data.inboxID })
                if (recentDelivered.length > 50) recentDelivered = recentDelivered.slice(-50)
                if (deliveredWaiter && deliveredWaiter.sessionID === sessionID &&
                    (deliveredWaiter.inboxID === "*" || deliveredWaiter.inboxID === data.inboxID)) {
                  log({ t: "boundary", type, sessionID, inboxID: data.inboxID })
                  settle(deliveredWaiter, "delivered")
                }
              }
              continue
            }
            if (type === "session.execution.started" || type === "session.next.step.started" || type === "session.step.started") {
              continue
            }
            if (type === "session.execution.succeeded" || type === "session.execution.failed" || type === "session.execution.interrupted") {
              const outcome = type.slice("session.execution.".length)
              if (terminalWaiter && terminalWaiter.sessionID === sessionID) { log({ t: "boundary", type, sessionID, outcome }); settle(terminalWaiter, outcome) }
              else log({ t: "unmatched-terminal", type, sessionID })
              continue
            }
            if ((type === "session.next.prompt.admitted" || type === "session.error") && sessionID === readState().sessionID) {
              log({ t: "observed", type, sessionID })
            }
          }
        } catch (error) {
          if (!disposed) log({ t: "event-stream-error", error: String(error?.message || error) })
        }
      })()

      return async () => {
        disposed = true
        controller.abort()
        const mine = pumping
        const state = readState()
        if (state.enabled && mine === state.run) {
          state.enabled = false
          state.stopReason = "plugin unloaded (reload/restart); re-arm to continue"
          note(state, state.stopReason)
          writeState(state)
          log({ t: "dispose", reason: state.stopReason })
        } else {
          log({ t: "dispose" })
        }
        if (mine) releaseDriver(mine)
      }
    } catch (error) {
      return async () => {}
    }
  },
}
