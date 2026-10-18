#!/usr/bin/env node
//
// Guard self-test for the local retry-delay plugin (.opencode/plugins/retry-backoff.js).
//
// Why this exists: the plugin silently re-times unattended retries of the main
// executor. A wrong delay lengthens every transient failure; a wrong gate changes
// other models, specialists or non-retryable errors; a wrong decision rewrite could
// flip OpenCode's own retry decision. None of that is visible in a green RE run, so
// the policy is pinned here.
//
// It contacts nothing: it imports the real plugin source as a data: ES module (so
// OpenCode's loader is not involved and `setup` is never called), then exercises the
// pure policy with synthetic events. No provider request, session, server, MCP,
// accounting or RE state is touched.
//
//     node tools/retry_backoff_selftest.mjs
//
import assert from "node:assert/strict"
import { readFileSync } from "node:fs"
import { dirname, join } from "node:path"
import { fileURLToPath } from "node:url"

const here = dirname(fileURLToPath(import.meta.url))
const root = join(here, "..")
const pluginPath = join(root, ".opencode", "plugins", "retry-backoff.js")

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
const { planRetry, applyRetry, scheduledDelayMs, RETRY_DELAYS_MS, TRANSIENT_STATUSES } = plugin

const FREE = "opencode/deepseek-v4.1-flash-free"
const delaySeconds = RETRY_DELAYS_MS.map((ms) => ms / 1000)

/** A synthetic retry event exactly as 2.0.32 hands it to the hook. */
const retryEvent = (over = {}) => {
  const { model, error, ...rest } = over
  return {
    sessionID: "ses_diagnostic000000000000000000",
    agent: "re-executor",
    model: { providerID: "opencode", id: "deepseek-v4.1-flash-free", ...(model || {}) },
    error: { type: "provider.internal", message: "upstream 503", status: 503, ...(error || {}) },
    attempt: 2,
    decision: { retry: true, delay: 2000 },
    ...rest,
  }
}

const checks = []
const check = (name, fn) => checks.push({ name, fn })

// --- the requested schedule -------------------------------------------------
check("the schedule is 15, 30, 60, then 120 seconds", () => {
  assert.deepEqual(delaySeconds, [15, 30, 60, 120], "the four documented delays")
  assert.equal(scheduledDelayMs(1), null, "the initial request is not a retry")
  assert.equal(scheduledDelayMs(2), 15000)
  assert.equal(scheduledDelayMs(3), 30000)
  assert.equal(scheduledDelayMs(4), 60000)
  for (let attempt = 5; attempt <= 11; attempt += 1) {
    assert.equal(scheduledDelayMs(attempt), 120000, "attempt " + attempt + " keeps the last delay")
  }
})

check("a nonsense attempt number gets no opinion instead of a delay", () => {
  for (const attempt of [undefined, null, 0, -1, "2", 2.5, NaN, Infinity]) {
    assert.equal(scheduledDelayMs(attempt), null, String(attempt) + " must not schedule")
  }
})

// --- scope: only the free executor model ------------------------------------
check("only the main executor's free model is touched", () => {
  const plan = planRetry(retryEvent())
  assert.equal(plan.apply, true)
  assert.equal(plan.delay, 15000)
})

check("the specialists' models and any other model are left alone", () => {
  for (const model of [
    { providerID: "openai", id: "gpt-6.1-sol" },
    { providerID: "openai", id: "gpt-6-luna" },
    { providerID: "opencode", id: "deepseek-v4.1-flash" },
    { providerID: "opencode", id: "some-other-free-model" },
    { providerID: "opencode", id: undefined },
    { providerID: undefined, id: "deepseek-v4.1-flash-free" },
    { providerID: null, id: null },
  ]) {
    const event = retryEvent({ model })
    const before = JSON.stringify(event)
    const plan = planRetry(event)
    assert.equal(plan.apply, false, JSON.stringify(model) + " must be skipped")
    applyRetry(event)
    assert.equal(JSON.stringify(event), before, "a skipped event must be byte-identical")
  }
})

// --- scope: only transient HTTP 500/502/503/504 -----------------------------
check("all four transient statuses are re-timed", () => {
  for (const status of [500, 502, 503, 504]) {
    assert.deepEqual(TRANSIENT_STATUSES.includes(status), true, status + " is transient")
    const plan = planRetry(retryEvent({ error: { status } }))
    assert.equal(plan.apply, true, status + " must be re-timed")
    assert.equal(plan.delay, 15000)
  }
})

check("every other status is untouched", () => {
  for (const status of [200, 400, 401, 403, 404, 408, 409, 418, 429, 501, 505, 599, undefined, null, "503", NaN]) {
    const event = retryEvent({ error: { status } })
    const before = JSON.stringify(event)
    applyRetry(event)
    assert.equal(JSON.stringify(event), before, "status " + String(status) + " must be skipped")
  }
})

check("a non-provider failure with a 5xx status is untouched", () => {
  for (const type of ["tool.execution", "permission.rejected", "providerish.internal", "", undefined]) {
    const event = retryEvent({ error: { type } })
    const before = JSON.stringify(event)
    applyRetry(event)
    assert.equal(JSON.stringify(event), before, "type " + String(type) + " must be skipped")
  }
  // The documented provider failure types stay accepted.
  for (const type of ["provider.internal", "provider.rate-limit", "provider.transport"]) {
    assert.equal(planRetry(retryEvent({ error: { type, status: 503 } })).apply, true, type + " must stay eligible")
  }
})

// --- never change OpenCode's decision ---------------------------------------
check("a failure OpenCode will not retry is never made retryable", () => {
  for (const decision of [{ retry: false }, { retry: false, delay: 0 }, {}, { retry: "true" }, null, undefined]) {
    const event = retryEvent({ decision })
    const before = JSON.stringify(event)
    const plan = planRetry(event)
    assert.equal(plan.apply, false, "decision " + JSON.stringify(decision) + " must be preserved")
    applyRetry(event)
    assert.equal(JSON.stringify(event), before, "the decision must stay byte-identical")
  }
})

check("the rewritten decision keeps retry: true and every other field", () => {
  const event = retryEvent()
  event.decision = { retry: true, delay: 2000, note: "open-code field" }
  applyRetry(event)
  assert.equal(event.decision.retry, true, "the plugin must not flip the decision")
  assert.equal(event.decision.note, "open-code field", "unknown fields must survive")
  assert.equal(event.decision.delay, 15000)
})

check("a longer delay OpenCode already proposed is never shortened", () => {
  for (const attempt of [2, 3, 4, 5, 6, 10, 11]) {
    for (const proposed of [scheduledDelayMs(attempt), 300000, 600000, 900000, 2147483647]) {
      const event = retryEvent({ attempt, decision: { retry: true, delay: proposed } })
      const plan = planRetry(event)
      assert.equal(plan.apply, false, "attempt " + attempt + " proposed " + proposed)
      applyRetry(event)
      assert.equal(event.decision.delay, proposed, "Retry-After-style delay must survive verbatim")
    }
  }
  // A Retry-After below our schedule is still raised to our schedule, never lowered.
  const small = retryEvent({ attempt: 4, decision: { retry: true, delay: 250 } })
  applyRetry(small)
  assert.equal(small.decision.delay, 60000)
})

check("a missing or invalid proposed delay falls back to our schedule", () => {
  for (const delay of [undefined, NaN, Infinity, -1, -1000, "5000", null]) {
    const event = retryEvent({ decision: { retry: true, delay } })
    assert.equal(planRetry(event).delay, 15000, "delay " + String(delay) + " must fall back to the schedule")
    applyRetry(event)
    assert.equal(event.decision.delay, 15000)
  }
})

check("the applied delay is exactly max(proposed, scheduled) for the whole series", () => {
  for (const attempt of [2, 3, 4, 5, 6, 10, 11]) {
    for (const proposed of [0, 2000, 10000, 15000, 30000, 60000, 120000, 300000]) {
      const event = retryEvent({ attempt, decision: { retry: true, delay: proposed } })
      const plan = planRetry(event)
      assert.equal(plan.delay, Math.max(proposed, scheduledDelayMs(attempt)), "attempt " + attempt + " proposed " + proposed)
      assert.ok(plan.delay >= proposed, "a delay must never shrink")
      if (plan.apply) {
        applyRetry(event)
        assert.equal(event.decision.delay, plan.delay)
      }
    }
  }
})

check("re-running the policy on its own output is a no-op", () => {
  const event = retryEvent()
  applyRetry(event)
  const once = JSON.stringify(event)
  const plan = planRetry(event)
  assert.equal(plan.apply, false, "the second pass must not claim a change")
  applyRetry(event)
  assert.equal(JSON.stringify(event), once, "the policy must be idempotent")
})

check("a malformed event never throws and never applies", () => {
  for (const event of [undefined, null, {}, 42, "text", [], { decision: { retry: true, delay: 5 } }]) {
    assert.equal(planRetry(event).apply, false, JSON.stringify(event) + " must be inert")
    assert.doesNotThrow(() => applyRetry(event))
  }
})

// --- source invariants ------------------------------------------------------
check("the only hook registered is session retry", () => {
  const names = [...code.matchAll(/session\.hook\(\s*"([^"]+)"/g)].map((m) => m[1])
  assert.deepEqual(names, ["retry"], "exactly one hook, and it is retry")
  for (const other of ["model.request", "http.request", "http.response", "context", "prompt", "event", "tool"]) {
    assert.equal(code.includes('"' + other + '"'), false, "must not hook " + other)
  }
})

check("no session API is called at all: no continue, no new execution, no cancel", () => {
  for (const call of [
    "ctx.session.prompt(",
    "ctx.session.synthetic(",
    "ctx.session.interrupt(",
    "ctx.session.create(",
    "ctx.session.remove(",
    "ctx.session.generate(",
    "ctx.session.command(",
    "ctx.event.subscribe(",
    "ctx.command.transform(",
    "ctx.mcp.",
    "ctx.tool.",
  ]) {
    assert.equal(code.includes(call), false, "must not call " + call)
  }
})

check("the retry decision is only ever spread, never constructed or flipped", () => {
  assert.equal(/event\.decision\s*=\s*\{\s*retry\s*:/.test(code), false, "must not build a fresh decision")
  assert.equal(/event\.decision\.retry\s*=/.test(code), false, "must not assign decision.retry")
  assert.equal(/decision\s*=\s*\{\s*retry\s*:/.test(code), false, "must not write a retry literal")
  assert.match(code, /event\.decision = \{ \.\.\.event\.decision, delay: plan\.delay \}/)
})

check("the never-shorten rule is structural, not incidental", () => {
  assert.match(code, /const delay = Math\.max\(proposed, desired\)/)
  assert.equal(/delay:\s*desired\b/.test(code), false, "the scheduled delay must never be assigned directly")
  assert.equal(/delay:\s*RETRY_DELAYS_MS/.test(code), false, "no raw schedule assignment")
})

check("the scheme is gated on a retry OpenCode already proposed", () => {
  assert.match(code, /event\?\.decision\?\.retry !== true/)
  assert.match(code, /plan\.apply && event\?\.decision\?\.retry === true/)
})

check("the gate names the exact free executor model and the exact statuses", () => {
  assert.match(code, /model\.providerID !== PROVIDER_ID \|\| model\.id !== MODEL_ID/)
  assert.match(source, /PROVIDER_ID = "opencode"/)
  assert.match(source, /MODEL_ID = "deepseek-v4\.1-flash-free"/)
  assert.match(source, /TRANSIENT_STATUSES = Object\.freeze\(\[500, 502, 503, 504\]\)/)
  assert.match(source, /RETRY_DELAYS_MS = Object\.freeze\(\[15000, 30000, 60000, 120000\]\)/)
})

check("nothing here touches accounting, RE state, the loop or the binary", () => {
  for (const forbidden of [
    "AUTONOMOUS_RE_STATE",
    "AUTONOMOUS_RE_TASK_PLAN",
    "GLOBAL_PLAN",
    "re_workflow",
    "opencode-control",
    "re-loop",
    "opencode.exe",
    "child_process",
    "execFile",
    "spawn",
    "unlink",
  ]) {
    assert.equal(code.includes(forbidden), false, "must not reference " + forbidden)
  }
})

check("the module exports the plugin shape OpenCode 2 loads", () => {
  // A renamed `setup` or a dropped default export loads nothing at all, while every
  // pure check above still passes, so the loaded shape is pinned here.
  assert.equal(typeof plugin.default?.setup, "function", "a plugin without setup is never loaded")
  assert.equal(plugin.default?.id, "zlato2re.retry-backoff", "the plugin id must stay project-scoped")
  assert.equal(plugin.ID, plugin.default?.id)
})

// --- run --------------------------------------------------------------------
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
