// Local retry-delay plugin for the zlato2re checkout (OpenCode 2.0.32).
//
// What it does: for the main executor's model only, transient provider HTTP
// 500/502/503/504 failures wait 15s, 30s, 60s, then 120s before the next attempt,
// and no delay OpenCode already proposed - including a provider Retry-After it
// honoured - is ever shortened.
//
// What it deliberately does not do: it never changes the retry *decision*
// (`decision.retry` is only read, and the new decision is a spread of the old one,
// so `retry` keeps OpenCode's value); it never re-sends a request, sends
// "continue"/a prompt, creates an execution, interrupts or cancels anything, edits
// files, touches accounting, or hooks any other event. The candidate for the delay
// is `max(proposed, scheduled)`, so "only lengthen" is structural, not incidental.
//
// WHY THIS IS THE SUPPORTED API (installed binary, read-only, byte offsets in the
// 213,722,504-byte `@opencode/cli` 2.0.32 `opencode.exe`):
//  - plugin registration: the promise plugin context exposes `session.hook`
//    (`@opencode/plugin/promise/session` is embedded, byte ~99,575,742).
//  - the hook is called from the retry-decision driver in `SessionRunner.runStep`
//    (`retry: (cause, error, retryable) => te.decide({ cause, error, agent, model,
//    hook: fe.retry, retry })`, byte 145,927,627; `fe.retry` =
//    `(event) => e.trigger("session", "retry", event)`, byte 145,194,651).
//  - the driver builds `{ sessionID, agent, model, error, attempt, decision }`
//    (byte 145,501,123) and calls the hook before computing the wait, so mutating
//    `decision.delay` is exactly the documented "replace its delay" surface.
//  - `.retry(` has no other agent-loop call site in the bundle; the other hits
//    belong to redis/audio/git/export code, so this hook is consulted only for the
//    primary agent-loop request (not title/compaction/generate), which is the
//    "main executor" scope the task requires.
//  - 5xx classification: `status === 408 || status === 409 || status >= 500`
//    becomes `AI.Error.ProviderInternal` (byte ~144,509,4xx) and is reported to
//    plugins as `error.type === "provider.internal"` (byte 145,141,959, the
//    `_tag` switch); 429 becomes `provider.rate-limit`.
//  - a hook can only veto or re-time a retry inside OpenCode's own attempt budget:
//    "The built-in maximum attempt count remains a hard limit" (V2 plugin docs,
//    retry policy). This plugin never tries to exceed it.
//
// Delays and opencode.json: the retry event carries `model.providerID`/`model.id`,
// so the gate is the exact free executor model, and no other model, provider or
// specialist shares it (re-strategist/re-results-reporter are openai/gpt-6.x).
//
// Decisions are appended to `runs/retry-backoff/log.jsonl` for auditability; the
// write is best-effort and can never fail a retry.

export const ID = "zlato2re.retry-backoff"
export const PROVIDER_ID = "opencode"
export const MODEL_ID = "deepseek-v4.1-flash-free"
export const TRANSIENT_STATUSES = Object.freeze([500, 502, 503, 504])
// Retry 1 -> 15s, retry 2 -> 30s, retry 3 -> 60s, retry 4 and later -> 120s.
export const RETRY_DELAYS_MS = Object.freeze([15000, 30000, 60000, 120000])

/**
 * Delay this plugin wants for a physical attempt number (1 = initial request).
 * `null` means "no opinion" (initial request, or a non-integer attempt).
 */
export function scheduledDelayMs(attempt) {
  if (!Number.isInteger(attempt) || attempt < 2) return null
  const index = Math.min(attempt - 2, RETRY_DELAYS_MS.length - 1)
  return RETRY_DELAYS_MS[index]
}

function isTransientStatus(status) {
  return TRANSIENT_STATUSES.includes(status)
}

/**
 * Pure policy for one retry event. Returns
 * { apply, delay, proposed, desired, reason }. `apply: false` means "leave the
 * decision exactly as OpenCode made it".
 */
export function planRetry(event) {
  const model = event?.model || {}
  if (model.providerID !== PROVIDER_ID || model.id !== MODEL_ID) {
    return { apply: false, reason: "not the free executor model" }
  }
  const error = event?.error || {}
  const type = typeof error.type === "string" ? error.type : ""
  if (!type.startsWith("provider.")) {
    return { apply: false, reason: "not a provider failure (" + (type || "no type") + ")" }
  }
  if (!isTransientStatus(error.status)) {
    return { apply: false, reason: "status " + String(error.status) + " is not a transient 5xx" }
  }
  if (event?.decision?.retry !== true) {
    return { apply: false, reason: "OpenCode did not propose a retry" }
  }
  const desired = scheduledDelayMs(event?.attempt)
  if (desired === null) return { apply: false, reason: "attempt " + String(event?.attempt) + " is not a retry" }
  const raw = event?.decision?.delay
  const proposed = Number.isFinite(raw) && raw >= 0 ? raw : 0
  const delay = Math.max(proposed, desired)
  return {
    apply: delay !== proposed,
    delay,
    proposed,
    desired,
    reason: delay === proposed
      ? "OpenCode proposed " + proposed + "ms, not shortened"
      : "delay " + proposed + "ms -> " + delay + "ms",
  }
}

/** Apply the policy to a hook event in place. Returns the plan (for logging). */
export function applyRetry(event) {
  const plan = planRetry(event)
  if (plan.apply && event?.decision?.retry === true) {
    // Spread, not a fresh literal: every other field of OpenCode's own decision is
    // preserved, including `retry`, which this plugin never sets.
    event.decision = { ...event.decision, delay: plan.delay }
  }
  return plan
}

export default {
  id: ID,
  async setup(ctx) {
    // A throw from setup surfaces as a failed plugin; fail closed instead.
    try {
      const fs = await import("node:fs")
      const path = await import("node:path")

      const dir = ctx?.location?.directory || process.cwd()
      const runDir = path.join(dir, "runs", "retry-backoff")
      const logPath = path.join(runDir, "log.jsonl")
      const log = (entry) => {
        try {
          fs.mkdirSync(runDir, { recursive: true })
          fs.appendFileSync(logPath, JSON.stringify({ utc: new Date().toISOString(), ...entry }) + "\n")
        } catch {}
      }

      if (typeof ctx?.session?.hook !== "function") {
        log({ event: "unsupported", detail: "ctx.session.hook is not available in this build" })
        return async () => {}
      }

      const registration = await ctx.session.hook(
        "retry",
        (event) => {
          try {
            const plan = applyRetry(event)
            log({
              event: "decision",
              sessionID: event?.sessionID,
              agent: event?.agent,
              model: event?.model?.providerID + "/" + event?.model?.id,
              errorType: event?.error?.type,
              status: event?.error?.status,
              attempt: event?.attempt,
              retry: event?.decision?.retry === true,
              proposed: plan.proposed ?? null,
              desired: plan.desired ?? null,
              applied: plan.apply,
              delay: plan.delay ?? null,
              reason: plan.reason,
            })
          } catch (error) {
            log({ event: "hook-error", detail: String((error && error.message) || error) })
          }
        },
        { providerID: PROVIDER_ID },
      )
      log({ event: "registered", plugin: ID, providerID: PROVIDER_ID, model: PROVIDER_ID + "/" + MODEL_ID, delaysMs: RETRY_DELAYS_MS })

      return async () => {
        try {
          await registration?.dispose?.()
        } catch {}
      }
    } catch (error) {
      return async () => {}
    }
  },
}
