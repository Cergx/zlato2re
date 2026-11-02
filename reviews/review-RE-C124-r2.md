# RE-C124 r2 review — consumer exists and resolves its target; Tk key not wired; extend

Decision: `extend_budget`; `cycle_id` `RE-C124`; `cycle_remains_open:true`;
`acceptance_met:false`; `cycle_closed:false`; `project_complete:false`. All FIVE
canonical COMPLETED starts/reports 1551–1555 remain COMPLETED. No failed/partial/
interrupted/research-only/unfinished IDs. Original baseline 1550, new review
baseline 1555, counted 5/10 (interval 2/2). Five ceiling starts remain. Next
interval 0/2, next 1556, review by 1557 (then 7/10). Hard ceiling 10.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, active r2
plan/REPORTS/status, assignment and all five canonical bodies. No harness
reruns, no re-analysis, no product/game/debugger/research, tests/builds/
formatters, other agents or advisor sessions, staging or commits by reviewer.
REPORTS markers carry the five body_sha256/started_utc values consistent with
the assignment facts — no provenance variance to reconcile. `reporting:null`:
no pending reporting gate. Evidence files `evidence/product-iteration-1554.json`
and `evidence/product-iteration-1555.json` exist and agree with the REPORTS
bodies. Read-only spot-check confirms the shipped surface:
`replay/placed_dialogue.py` defines `placed_dialogue_view` (speaker, phrase
line, numbered replies, `selectable_keys`; key without packaged text fails
closed), `present_placed_dialogue` (refuses any result other than
DISPLAYED/UNCHANGED), `open_placed_dialogue`, `open_placed_dialogue_at`,
`nearest_placed_person` (Chebyshev, `None` when nobody near, ties refused via
`DialogueEntryError`) and `choose_placed_reply` (`native_reentry_state` over
the view's key list); `tests/test_placed_dialogue.py` pins Алфей 13762/13763/
13764 → 13765/close, (40, 19) finds `L2_2.P72_Alfey`, empty corner finds nobody,
ties raise, open returns 13762. Working-tree modifications outside this cycle
preserved untouched and unattributed.

## What the r2 interval actually did (versus the r2 plan)

1. 1554 SUPPORTED the viewer consumer. `replay/placed_dialogue.py` publishes any
   placed person's page through the same `DialogueDelivery`/`DialoguePresentation`
   machinery the Zemfira route uses. Proven for Алфей: page 13762 DISPLAYED at
   generation 0→1; reply 13763 → page 13765 DISPLAYED through the same
   presentation; reply 13764 refused (close request, no phrase). Suite 727 → 730 OK.
2. 1555 SUPPORTED the target rule. `nearest_placed_person` picks the nearest
   placed row by Chebyshev cell distance, returns `None` when nobody is near,
   and refuses ties rather than inventing a choice; `open_placed_dialogue_at`
   resolves from `level_inhabitants` so moved people keep working. Proven:
   (40, 19) finds Алфей, empty corner finds nobody, ties raise, open returns
   13762. Suite 730 → 731 OK.
3. Bounds kept: static reads plus in-tree product/tests only; no game launch,
   input, debugger, memory writes, authoritative/legacy writes, or unrelated
   process changes.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve all five verbatim.
- No fragmentation: consumer view → target rule is one dependent join on the
  same anchored producer across one interval.
- Control discipline held: fail-closed text (no placeholder pages), fail-closed
  publishing (DISPLAYED/UNCHANGED only), fail-closed targeting (`None`/raise,
  never a guess), same delivery/presentation machinery (no parallel loop).
  No fabricated pages.
- Captured/admitted/PORT_ONLY labels unchanged: calculated PORT_ONLY join
  through the existing evaluator; no native gameplay/input parity claimed.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
  speculated.
- LOOP not stale. No user-only blocker, no new approval gate.

## Why extend rather than close or revise

The r2 plan asked for ONE visible second-NPC viewer page joined against the
port viewer state. Resolution, view, publishing and re-entry are each proven —
but only at module level: the Tk keybinding inside `play()` is still not wired,
so no player can press a key and no HUD shows the page. That is one bounded
viewer mechanic (key handler + HUD hook), not a new outcome, with concrete
checkable acceptance: in a launched actual Tk viewer, press the key next to a
placed person and observe that person's page (speaker plus replies) drawn in the
HUD, then choose a reply and observe the next page or the close — or record the
exact anchor-scoped reason the viewer cannot consume it. Five ceiling starts
remain, enough for this slice. Closing now would fragment that same consumer
join across cycles; revising the method is unwarranted (route not invalidated,
no protected-file change, no repeated equivalent failures with no in-plan
alternative). Extension keeps the normal 3–5+2 span (5 spent + 2 = 7/10) and
leaves the remaining hold-outs (random 8, operand/tag-21 8, non-hero
inventories 3, entity properties) out of scope as distinct semantic outcomes.

## Next slice (RE-C124 r3)

RE-C124 r3/G2/N2, original baseline 1550, review baseline 1555, counted 5/10,
interval 0/2, next 1556, review by 1557 (then 7/10), hard ceiling 10. Wire the
Tk key handler and HUD hook in `play()` (`open_placed_dialogue_at` at the
viewer's position → `present_placed_dialogue` → HUD lines; reply keys →
`choose_placed_reply` → next page or close), with an observing regression that
fails before and passes after plus one bounded actual-Tk verification (verified
viewer window, target-gated key under standing input rules) — or record the
exact anchor-scoped reason the key cannot reach the consumer. Successor
alternatives in order: entity-property reads behind branch variables, non-hero
item owners, node-tag switch via a small-tag dispatch reaching a `D_Say`
argument. Out of scope: random-range rows, operand/tag-21 semantics, non-hero
inventories beyond the chosen target, C104–C123 recertification beyond reuse.
Bounded actual-Tk viewer check only (no native game/DXWnd launch, no debugger,
no memory writes); no authoritative/legacy writes; run outputs under
`project_root/runs/`. Only operator clears STOP. The C104–C123 joins are not
recertified here.

## Handoff

Superseded r2 plan BEFORE this revision:
`reviews/archive/RE-C124/task-plan-r2.md`. Pre-revision reports BEFORE
metadata edit:
`reviews/archive/RE-C124/iteration-reports-before-r3.md`. Same-cycle
disposition (cycle_closed:false):
`reviews/archive/RE-C124/revision2-closure.json`. Recovery:
`reviews/transitions/RE-C124-r2-to-r3.pre-revision.json`. Ready REVISION
receipt LAST: `reviews/transitions/RE-C124-r2-to-r3.json`. No reporter for
this in-cycle revision.
Default verifies authentic completed bridge/actual agent_id and
verify-revision; preserves 1551–1555 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting; aligns sole STATE/NEXT at
1555 (RE-C124 r3/G2/N2 at 5/10: 1551 page-state binding, 1552 reply producer
with input_play cutover, 1553 second-NPC re-entry with carried-write rule,
suite 727 OK; 1554 viewer consumer through shared delivery/presentation,
suite 730 OK; 1555 target rule from level record with tie refusal, suite 731
OK; Tk key/HUD hook unverified, route intact; successor r3/G2/N2 Tk key + HUD
hook with bounded actual-Tk verification, review baseline 1555, interval 0/2,
next 1556/by 1557); then revises to r3. No REPORTS reset, no cycle activation,
no reporter. Reviewer does not edit STATE/status/RESULTS_RU/product/evidence,
dispatch, activate, stage or commit.
