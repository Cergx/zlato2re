# Official OmO autonomy verification — 2026-10-19

> Historical pre-activation verification. The operator subsequently selected4.14.1;
> it is now active and checked in the working profile. Preserve the findings below
> as history; current readiness is in `OPENCODE_OMO_ACTIVATION.md`.

## Verdict

**Installed OpenCode1.19.3 + OmO4.19.4: BLOCKED, not ready for sustained RE.**
Goal is disabled and the operator STOP is present. No RE iteration, native game,
cycle transition or fabricated result was started. Official OmO4.14.1 is a verified
isolated compatibility candidate, not an activated project downgrade. No package
patch, new loop, adapter, watcher or role/authentication change was introduced.

## Authoritative baseline preserved

RE-C027 revision2, N3, counted starts `[1009]` (1/3), NEXT1010; no unfinished start,
pending review or pending reporting. The setup-only changes reconcile continuation
instructions, not gameplay facts or acceptance. REPORTS, RESULTS_RU, GLOBAL_PLAN,
workflow-status and historical transition receipts remain unchanged. Existing
unrelated working-tree changes are preserved; LOOP had pre-existing changes and
requires hunk-scoped staging rather than blanket staging.

STOP was absent at entry and explicitly restored for this no-RE setup. Entry had
no OpenCode executor. All owned diagnostic servers were stopped after their tests.
The original V2 history/database/authentication were not opened for downgrade.

## Actual installed4.19.4 failure

Source: `.vendor/omo-4.19.4/node_modules/oh-my-openagent/dist/index.js`:

- objective validation/limit:107147–107162;
- native generated continuation builder:107249–107279;
- normal-message Goal handling:169739–169776;
- idle continuation dispatch:107298–107361.

One real native Goal completed diagnostic phase1. Its first automatic dispatch
then raised `InvalidObjectiveError: Objective exceeds maximum length of 2000
characters`. The internal continuation is treated as a new objective on this
installed path. Executing the exact builder for minimum objective `x` returned
2016 characters versus limit2000. A shorter user goal therefore does not repair
this path. Registration/source-only inspection had initially looked sufficient;
the real failure supersedes that conclusion.

Native `/goal pause` returned status `paused`. Raw abort alone is not a Goal stop.
`skill(name="goal", arguments="pause")` instead creates a new objective; do not
use it as cancellation. Goal and competing continuation hooks are disabled again.

## Compatible official candidate, isolated only

Official npm `oh-my-openagent@4.14.1`, gitHead
`4d260cf4f72b06eb73fa4e317435c11ae73df56d`, integrity
`sha512-mVItQ0+9EEa1G7vkZiSCFwVIPFR2K9UVQGZVheW8cseHyTJhbAQ38Kll/+KuEI9ZJvyBu4rgapZU6zGSYkaKmg==`.
Installed under `.vendor/omo-4.14.1`; real `opencode.json` remains pinned4.19.4.
Official metadata/install logs are retained, including Node-engine/deprecation
warnings; this is an observed compatibility smoke, not a general security audit.

The actual4.14.1 native registration provides `/ralph-loop`, `/ulw-loop`,
`/cancel-ralph`, `/stop-continuation`. Its parser accepts `--max-iterations=N`,
`--completion-promise=TOKEN`, `--strategy=continue|reset`. Regular Ralph was tested,
not an assumed alias from another version. The native cap counts turns, not RE N.

Isolated config/data/cache/state/TMP are under
`runs/omo-autonomous-setup-20261019/official-4.14.1-*`; the probe used project-config
isolation and `opencode/deepseek-v4.1-flash-free`, no paid fallback. One external
native command produced phase1, native `RALPH LOOP 2/8`, phase2, then native
`RALPH LOOP 3/8` and a running harmless sleep tool. Thus TWO automatic continuations
were observed, not two manual requests or direct model pings.

During that tool, native `/cancel-ralph` removed its state BEFORE native abort.
After193.07 seconds, session remained idle, messages stayed12→12 and state stayed
absent. Native log records cancellation at iteration3. A separate checkpoint probe
read the actual repository STOP and invoked official `cancel-ralph` at iteration1;
STOP stayed present. The model's incidental claim about a maximum-turn guard is
not evidence; native cancellation/state/logs are the proof.

Our first4.14.1 probe incorrectly supplied an absolute `state_dir`: the package
joins it as a state-file path, not a directory. Removing that optional override
and using `.omo/ralph-loop.local.md` fixed the probe. This failed configuration is
preserved, not misreported as an upstream package failure.

## Real Sol ownership reconciliation

Existing bridge, fresh compact file-backed assignments; actual child assistant
usage independently confirms `openai-codex/gpt-6.1-sol`, high, existing `@slow`.
Sol changed its owned LOOP/TASK_PLAN/USER_ACTIONS control wording only: one external
assignment may authorize separate durable iterations and verified transitions,
without mandatory new re-step/per-milestone stop. N/early-review, archive-before-
reset, required Luna reporting, verified receipts, one primary, protected inputs,
STOP and user-required blocker cancellation remain. Wait for required specialists
before corresponding continuation. No new plan revision, cycle closure or reporter.

Sol's first conditional source-based decision was superseded after the real Goal
failure by `strategist-followup-decision.md`. Its pending quiet-period observation
was subsequently completed by the parent as recorded above. Luna's existing bridge
role is preserved; no fake closed-cycle report was commissioned for this setup.

Receipts:
- `runs/opencode-migration/20261019T131239Z-0ce3b88d.json`
- `runs/opencode-migration/20261019T134409Z-c42c251a.json`

## Evidence and operational limits

All following paths are under `runs/omo-autonomous-setup-20261019/`:

- `goal-attempt1-{events.jsonl,messages.json,paused.json}`
- `goal-native-minimum-builder.json`, `tmp/oh-my-opencode.log`
- `official-alternative-4.14.1-metadata.json`, `official-alternative-proof.json`
- `alternative-ralph-corrected-{events.jsonl,messages.json}`
- `alternative-native-cancel.json`, `alternative-ralph-state-before-stop.md`
- `alternative-ralph-after-stop.json`, `alternative-stop-checkpoint.jsonl`
- `official-4.14.1-profile/tmp/oh-my-opencode.log`
- `strategist-{assignment.md,decision.md}` and
  `strategist-followup-{assignment.md,decision.md}`
- `backup/` contains pre-change controls; `loop-HEAD-before-staging.md` records
  the older committed LOOP for selective staging, not a replacement working file.

Cancellation used the native command/API, not a separately tested physical Esc.
The193.07-second quiet interval exceeds ordinary Ralph's actual default API timeout
5000ms and idle-settle delay150ms (source98063–98064, used98079–98080).
The probe did not enable ultrawork/oracle verification or background tasks.
This is bounded evidence, not a guarantee against every possible future race.
STOP is checked by the primary at protocol checkpoints, not asynchronously by a
filesystem watcher. Goal/Ralph do not enforce RE accounting or file ownership.
Provider failure may require native operator cancellation; do not assume an
unavailable model can execute an agent-side stop. Free availability is temporary.

## Remaining decision and commands

Select/configure the tested official4.14.1 candidate or verify an upstream Goal
fix; do not silently activate a different version. The proposed ONE native launch
and exact `/cancel-ralph` stop are in `docs/OPENCODE_AUTONOMOUS.md`. They are not
represented as working commands in currently active4.19.4. Keep STOP until the
operator intentionally resumes after driver selection. No new custom loop is a
fallback. OMP remains intact for bounded specialist dispatch or reconciled fallback.
