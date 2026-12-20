<!-- re-plan {"cycle_id":"RE-C601","revision":1,"status":"active","type":"offline PORT_ONLY RL_5 Training self-cast and movement","global_milestone":"G4","baseline_iteration":2743,"review_baseline":2743,"N":6,"latest_review":"reviews/review-RE-C600.md","cycle_hard_max":10,"next_iteration":2744,"review_by_iteration":2750,"review_by_exclusive":true,"review_due_after_iteration":2749,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C601 r1/G4 — Cast a known self-spell, then move on the balance

[Latest review](reviews/review-RE-C600.md) · [Successor recommendation](reviews/review-RE-C600-r4.md) · [Casting scope](docs/RE_TASKS.md#L45)

**Player outcome.** In RL_5 Training, use one known self-spell, read its
cost and effect and make a legal move with the AP actually left. Refused
casts explain why and spend nothing. Leaving Training restores the original
state. This is one offline PORT_ONLY outcome, not another C600 handback check.

## Follow the action from the loaded save to the next move

1. **Establish admission.** In the withdrawn production viewer with
   `--play rl_5 --training-mode full`, trace the [loaded hero, known entries
   and pools](replay/input_play.py#L917-L930). Record the actual save identity,
   ordered eligible entries, stats, skills and live starting LIFE/EP/AP.
   Verify the [Cast control](replay/input_play.py#L11744-L11770) and readout
   are reachable in the real layout, including [details scrolling](replay/input_play.py#L2100-L2134)
   as needed. A widget reference alone is insufficient. Prefer
   `dark_boiling_blood` if known and admitted. Use only a sourced known
   self-cast with a supported effect. The [L1_3 example](evidence/viewer-cast-button-tk-20261215.json)
   does not establish RL_5 inputs or acceptance.
2. **Cast and spend the balance in the same battle.** Establish an affordable
   living hero turn with room to move through ordinary play. Derive costs and
   effect from the entry and pre-cast values via the [projection](replay/scenario_demo.py#L66-L94).
   Record the installed command, selected entry, result and live state before
   and after one invocation. Require exactly one EP/AP debit and LIFE effect,
   correct alive state, and agreement between display, battle, movement AP and
   [saved cast mirror](replay/skirmish_ui.py#L1328-L1342). Check the
   [callback's direct writes](replay/input_play.py#L4688-L4749) before assuming
   a defect. Follow the actual movement producer through a registered ground
   order to its intended cell and settled cost. Require the reduced budget
   throughout: no stale AP credit, lost LIFE/EP effect or duplicate charge.
3. **Prove refusal and recovery.** Reach busy states through normal actions
   (including NPC ownership) and an unaffordable cast on an otherwise idle
   hero turn. Check the installed reason immediately. Compare with matched
   quiet runs through settlement and the next legal action. No cast debit,
   effect, consumed choice, changed turn, RNG advance or interrupted action
   attributable to refusal. Distinguish normal progression from refusal.
   Toggle Training off; compare with the [pre-Training snapshot](replay/skirmish_ui.py#L25-L59),
   including cast selection, pools and movement. Re-enter and demonstrate a
   fresh action without leaked costs, stale work or extra credit.

## Verification and limits

Use the [withdrawn viewer harness](tests/test_skirmish_viewer_path.py#L9108-L9146)
at 1280×720 and 1440×1040. Observe dispatch and mutation before any nested
refresh, allow synchronous completion and capture the settled result. Do not
retry a delivered input to obtain a pending sample. Keep separate traces by
run, size and branch under `runs/`. Retain actual inputs, failures, skips and
callback errors. A fixture, model-only check or older save does not replace
consumer acceptance. Fix demonstrated product or harness faults at their
source in this outcome. Show red/green evidence for fixes and run focused
viewer, cast, skirmish UI and Training movement checks as affected.

No seeding, forced turns, invented targets, changes to spell rules, costs
or RNG. The deterministic projection is not a native draw, general spellbook
support or save persistence. Keep C8 parked without a sourced Client idle
draw. No Journey, inventory, wear or unrelated feedback expansion.

Withdraw root and children before updates. No game, DXWnd, runtime changes,
visible windows, focus, dialogs, audio, desktop probes, input or capture,
gate bypass, legacy access or push. The [night window](runs/night-autonomy-20261220/session.json)
expired on 20 December at 09:24:17Z; no extension. Protect immutable inputs
and unrelated changes. No game data, PNGs, dumps or saves in commits.

## Accounting

Baseline and review baseline **2743**, **N=6**, first possible start **2744**.
Review after six starts (2749, before 2750) or early on acceptance, material
invalidation, necessary protected change or repeated equivalent failures
without a useful alternative. Ten unique starts maximum including failed and
interrupted work. These checkpoints are dependencies, not separate starts or
a quota. Repair local problems and pivot within scope. Stop immediately for
safety, STOP or pause. Default verifies the transition, aligns STATE, activates
and completes C600 reporting before continuation. Under valid continuation
gates record `begin` before substantive work; retain evidence, clean up,
update STATE/NEXT, finish and commit locally.
