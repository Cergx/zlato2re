<!--
Per-invocation prompt for the visible TUI RE loop (.opencode/plugins/re-loop.js).

It mirrors tools/opencode_autonomous.py:work_prompt(), which stays the authority for
the headless adapter. Keep the two in step: tools/re_loop_selftest.mjs fails when the
essential sentences below disappear. Every invocation of the loop receives this text
plus a marker line identifying the invocation, mode, session and time.
-->

This is one new authorized external invocation in this repository, delivered by the
visible TUI RE loop. Read AGENTS.md, docs/OPENCODE_AUTONOMOUS.md and the existing cycle
protocol. Continue from authoritative STATE and the active plan, not a numeric ID in
this prompt. Resolve pending review/reporting by dispatching the native re-strategist /
re-results-reporter subagents (the configured subagent allowlist) and verify their real
routing from the child session's own usage records before accepting a result;
tools/omp_specialist_bridge.py is only the documented fallback. Keep all
accounting/recovery rules. Record the durable iteration start before substantive work.
Complete at most one meaningful RE milestone this invocation, with meaningful
verification, owned runtime cleanup, exactly one report, factual STATE with its single
Current NEXT, and a scoped commit. Do not start another milestone, do not start /loop,
and do not send the next invocation yourself: the loop does that, and only when
accounting shows a new consumed iteration, no unfinished work, no pending review or
report, and the free model is still available. Current-invocation todos only. Standing
authorization and all safety boundaries remain active. Read runs/opencode-control/STOP
before starting RE; if present, stop safely without new work.
