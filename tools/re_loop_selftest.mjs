#!/usr/bin/env node
//
// Guard self-test for the visible TUI RE loop plugin (.opencode/plugins/re-loop.js).
//
// Why this exists: the loop decides, unattended, whether to send another RE
// invocation. A wrong "send" costs a whole iteration and a wrong "halt" stalls the
// loop, so every halt condition is pinned here instead of being trusted to review.
//
// It touches no session, no server, no accounting and no RE state: it imports the
// real plugin source (as a data: ES module, so OpenCode's own loader is not involved
// and the module's `setup` is never called) and exercises its pure helpers.
//
//     node tools/re_loop_selftest.mjs
//
import assert from "node:assert/strict"
import { readFileSync } from "node:fs"
import { dirname, join } from "node:path"
import { fileURLToPath } from "node:url"

const here = dirname(fileURLToPath(import.meta.url))
const root = join(here, "..")
const pluginPath = join(root, ".opencode", "plugins", "re-loop.js")
const promptPath = join(root, ".opencode", "re-loop-prompt.md")

const source = readFileSync(pluginPath, "utf8")
// Comments are stripped before the source invariants below, so that a comment which
// *names* a forbidden call cannot satisfy or break a check about calling it.
const code = source
  .replace(/\/\*[\s\S]*?\*\//g, " ")
  .split("\n")
  .map((line) => line.replace(/(^|[^:"'`\\])\/\/.*$/, "$1"))
  .join("\n")
const plugin = await import(
  "data:text/javascript;base64," + Buffer.from(source, "utf8").toString("base64")
)
const { decideNext, parseInvocation, progressSince, isAlive, HARD_MAX_SENDS, DEFAULT_SENDS } = plugin

const checks = []
const check = (name, fn) => checks.push({ name, fn })
const armed = (over = {}) => ({ enabled: true, mode: "re", remaining: 3, sent: 0, ...over })
const facts = (over = {}) => ({
  stopMarker: false,
  outcome: null,
  freeModel: { ok: true, detail: "" },
  otherExecutor: "",
  accounting: { ok: true, reason: "" },
  progress: true,
  ...over,
})
const back = (over = {}) => ({ ok: true, ids: [1004, 1005], counted: 2, ...over })

// --- continuation decision ------------------------------------------------
check("not armed is ignored", () => {
  assert.equal(decideNext(armed({ enabled: false }), facts()).action, "ignore")
  assert.equal(decideNext(null, facts()).action, "ignore")
})

check("sends when armed and every precondition holds", () => {
  const verdict = decideNext(armed(), facts())
  assert.equal(verdict.action, "send")
  assert.match(verdict.reason, /invocation 1 of 3/)
})

check("halts on the shared STOP marker", () => {
  const verdict = decideNext(armed(), facts({ stopMarker: true }))
  assert.equal(verdict.action, "halt")
  assert.match(verdict.reason, /STOP/)
})

check("halts when the send bound is exhausted", () => {
  const verdict = decideNext(armed({ remaining: 0 }), facts())
  assert.equal(verdict.action, "halt")
  assert.match(verdict.reason, /bound/)
})

check("halts after any non-successful invocation, never retries", () => {
  for (const outcome of ["failed", "interrupted", "timeout"]) {
    const verdict = decideNext(armed({ sent: 1 }), facts({ outcome }))
    assert.equal(verdict.action, "halt", outcome + " must halt")
    assert.match(verdict.reason, new RegExp(outcome))
  }
  assert.equal(decideNext(armed({ sent: 1 }), facts({ outcome: "succeeded" })).action, "send")
})

check("halts when the free model is gone or disabled", () => {
  assert.equal(decideNext(armed(), facts({ freeModel: { ok: false, detail: "not offered" } })).action, "halt")
  assert.equal(decideNext(armed(), facts({ freeModel: null })).action, "halt")
  assert.match(decideNext(armed(), facts({ freeModel: { ok: false, detail: "not offered" } })).reason, /free model/)
})

check("halts when another executor owns the checkout", () => {
  const verdict = decideNext(armed(), facts({ otherExecutor: "headless executor.lock held by pid 123" }))
  assert.equal(verdict.action, "halt")
  assert.match(verdict.reason, /another executor/)
})

check("halts on unclean accounting", () => {
  for (const reason of ["decision reconcile_accounting", "unfinished iteration present", "results reporting pending", "unreported highwater"]) {
    const verdict = decideNext(armed({ sent: 1 }), facts({ accounting: { ok: false, reason } }))
    assert.equal(verdict.action, "halt", reason + " must halt")
    assert.match(verdict.reason, /accounting/)
  }
  assert.equal(decideNext(armed({ sent: 1 }), facts({ accounting: null })).action, "halt")
})

check("RE mode requires a new consumed iteration before the next send", () => {
  assert.equal(
    decideNext(armed({ sent: 1 }), facts({ progress: false })).action,
    "halt",
    "a repeat confirmation must not loop",
  )
  assert.match(decideNext(armed({ sent: 1 }), facts({ progress: false })).reason, /no durable iteration progress/)
  assert.equal(decideNext(armed({ sent: 1 }), facts({ progress: true })).action, "send")
})

check("the first send does not need progress; diagnostic mode never needs it", () => {
  assert.equal(decideNext(armed({ sent: 0 }), facts({ progress: false })).action, "send")
  assert.equal(decideNext(armed({ mode: "diag", sent: 2 }), facts({ progress: false })).action, "send")
})

check("a diagnostic send is still bounded and still honours every external halt", () => {
  const diag = armed({ mode: "diag", sent: 1 })
  assert.equal(decideNext(diag, facts()).action, "send")
  assert.equal(decideNext(diag, facts({ stopMarker: true })).action, "halt")
  assert.equal(decideNext(diag, facts({ outcome: "interrupted" })).action, "halt")
  assert.equal(decideNext(armed({ mode: "diag", remaining: 0 }), facts()).action, "halt")
})

// --- helpers --------------------------------------------------------------
check("progressSince only accepts real, new iteration consumption", () => {
  assert.equal(progressSince({ ids: [1004, 1005], counted: 2 }, back({ ids: [1004, 1005, 1006], counted: 3 })), true)
  assert.equal(progressSince({ ids: [1004, 1005], counted: 2 }, back()), false)
  assert.equal(progressSince({ ids: [1004, 1005], counted: 2 }, { ok: false, reason: "unavailable" }), false)
  assert.equal(progressSince(null, back()), true)
  assert.equal(progressSince({ ids: [1004, 1005], counted: 2 }, back({ ids: [1004, 1005], counted: 3 })), true)
})

check("parseInvocation reads the count and falls back safely", () => {
  assert.equal(parseInvocation("5").count, 5)
  assert.equal(parseInvocation("  7 ").count, 7)
  assert.equal(parseInvocation("").count, DEFAULT_SENDS)
  assert.equal(parseInvocation("continue").count, DEFAULT_SENDS)
  assert.equal(parseInvocation(undefined).count, DEFAULT_SENDS)
})

check("isAlive is false for a dead pid and true for this process", () => {
  assert.equal(isAlive(process.pid), true)
  assert.equal(isAlive(0x7ffffffe), false)
})

// --- source invariants the operator contract depends on -------------------
check("the loop never sends synthetic messages, which would start a model turn", () => {
  // Measured on 2.0.32: ctx.session.synthetic() starts an execution in the loop's own
  // session, i.e. a model turn that is not one of the bounded invocations.
  assert.equal(code.includes("synthetic"), false, "code must not reference synthetic messages")
  assert.match(source, /synthetic\(\) must never be used/, "the ban must stay documented")
})

check("notices are written to the status file and the log, not to the session", () => {
  assert.match(code, /const announce = \(text\) => \{/)
  assert.match(code, /writeFileSync\(statusPath/)
  assert.equal(code.includes("notify"), false, "the old session-notifying helper must be gone")
})

check("the loop never creates a session, so no hidden RE session exists", () => {
  assert.equal(code.includes("session.create("), false)
  assert.equal(code.includes("session.remove("), false)
})

check("stop only blocks the next send; it never interrupts the running invocation", () => {
  assert.equal(code.includes("session.interrupt("), false)
  assert.match(code, /no next invocation will be sent/)
})

check("every loop prompt is queued in the same session", () => {
  assert.match(code, /delivery: "queue"/)
  assert.match(code, /ctx\.session\.prompt\(\{ sessionID, text, delivery: "queue" \}\)/)
})

check("the invocation boundary is anchored on our own inbox item", () => {
  assert.match(source, /session\.inbox\.delivered/)
  assert.match(source, /delivery\.waiter\.inboxID = inboxID/)
  assert.match(source, /waitTerminal\(sessionID\)/)
})

check("the free-model guard names the exact provider and model", () => {
  assert.match(source, /providerID === "opencode" && model\.id === "deepseek-v4\.1-flash-free"/)
})

check("the four operator commands are registered", () => {
  for (const name of ["re-loop-start", "re-loop-stop", "re-loop-status", "re-loop-diag"]) {
    assert.ok(source.includes('"' + name + '"'), name + " must be registered")
  }
})

check("the send bound is the documented hard maximum", () => {
  assert.equal(HARD_MAX_SENDS, 10)
  assert.ok(DEFAULT_SENDS >= 1 && DEFAULT_SENDS <= HARD_MAX_SENDS)
  assert.match(source, /count > HARD_MAX_SENDS/)
})

check("the module exports the plugin shape OpenCode 2 loads", () => {
  // A renamed `setup` or a dropped default export removes every command from the
  // TUI while all the pure decision checks above still pass, so the loaded shape is
  // pinned here: 2.0.32 loads the default export and calls `setup(ctx)`.
  assert.equal(typeof plugin.default?.setup, "function", "a plugin without setup is never loaded")
  assert.equal(plugin.default?.id, "zlato2re.re-loop", "the plugin id must stay project-scoped")
  assert.equal(plugin.ID, plugin.default?.id)
})

check("the RE iteration prompt keeps the milestone contract", () => {
  const prompt = readFileSync(promptPath, "utf8")
  for (const phrase of [
    "AGENTS.md",
    "docs/OPENCODE_AUTONOMOUS.md",
    "one meaningful RE milestone",
    "re-strategist",
    "re-results-reporter",
    "runs/opencode-control/STOP",
  ]) {
    assert.ok(prompt.includes(phrase), "prompt file lost: " + phrase)
  }
})

// --- run ------------------------------------------------------------------
let failed = 0
for (const { name, fn } of checks) {
  try {
    fn()
    console.log("PASS " + name)
  } catch (error) {
    failed += 1
    console.log("FAIL " + name + " :: " + (error?.message || error))
  }
}
console.log(`${checks.length - failed}/${checks.length} checks passed`)
process.exit(failed ? 1 : 0)
