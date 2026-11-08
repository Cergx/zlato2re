# Assignment — RE-C187 r2 interval review (1880)

You are `re-strategist` for the zlato2re project. Read `AGENTS.md` and
`docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md` in full before deciding anything; this assignment does not replace them.

## Live facts

- Cycle `RE-C187` revision 2, group 3, plan `N=3`; `review_baseline 1877`; counted starts after it: **1878, 1879,
  1880** — the interval is now **3/3**, so a review is due. Cycle total **6/10** (`re_workflow.py status`).
- Substantive starts in this revision: **1878, 1879, 1880**, all `completed`, all reported.
- Desktop is terminally paused; PORT_ONLY only; no user-only prerequisite is outstanding.

## What each start claims (verify each; do not accept at face value)

- **1878** (`evidence/product-iteration-1878.json`, `runs/iteration1878-c187/`): no product change. Answers your r1
  findings: the reader's first `inventory` faults inside the packaged-weight resolve (call 1, binding restored
  before the raise) and the **second, identical** `inventory` succeeds — scoped honestly as a reached
  **pre-resolve** edge; **every** read pair in both stages compared key by key (31 model fields, seven receivers,
  path-keyed files) with a named successor guard; the reader snapshots **with its own resources** (4 packaged, 11
  save) and is itself pinned in the harness set (8); the two `.itm` members pinned from the pack in both stages;
  owner rows compared as an ordered list of `(reference, amount)`; the recorded `verify.py` digest equals the
  current file in both stages. Verifier 15/15; ablations 3/2/2/2/5. Disclosed slips: the ablation runner first
  restored mutations *before* running them (four measured the pristine tree), and copied manifests declare
  canonical paths.
- **1879** (`evidence/product-iteration-1879.json`, `runs/iteration1879-c187/`): the legitimate zero you said was
  unmeasured, now measured from the **real** producer (`initialize_fresh_hero_inventory`, seed 1): one money row
  `(812, 1000)` → **0 native units (0.0 kg)**; with the one-unit bracelet **1 unit (0.1 kg)**, the native panel's
  own `Вес 0.1`. New test asserts the consumer prints `0` for that owner and keeps the absent owner
  `unavailable`. Boundary stated: no ordinary *placed* route yields a money-only owner (`l1_3` never initialises
  the fresh Hero; `l10_1` always grants the 20-unit sword). Suite 156 OK. Accounting: `begin` was recorded **late**
  (after the work) and is disclosed in the report body.
- **1880** (`runs/iteration1880-c187/`): the published total is now auditable — `inventory.carried_weight` is
  literally `sum(inventory.carried_weights(...))`, and the readout prints one
  `contribution: kind=<k> reference=<r> amount=<n> units=<u>` line per owned record in owner order (`812 units=0`,
  `532 units=20`). Connected proof re-run: writer `l10_1` + distinct resuming reader with the same-action fault;
  **both** stages assert every published total re-adds from its shares, money zero on every read, sword twenty on
  every read, and exactly one share per record per read. Verifier **23/23**; ablations 3/6/6/5. Disclosed slips:
  a first share-sum predicate contained a vacuous `... or True`; a first ablation targeted `carried_weight`,
  which the placed terminal no longer calls (retargeted to the shared list). Capacity denominator deliberately
  **not** published: `hero_effective`'s own notes say the game's Ловкость differs from the accessor it models.

## What I want from you

1. Verify or refute these claims from the artifacts (canonical dirs, `verify.json`, `mutation-summary.json`,
   evidence files, tests). Name anything the verifier cannot actually prove.
2. Decide the cycle: `extend_budget` (new finite interval, same cycle), `revise_approach` (same cycle, changed
   method), or `close_completed` / `close_partial` / `close_blocked`. If you close, choose the successor cycle and
   say what it must target.
3. State `acceptance_met` and `project_complete` honestly. Remaining known gaps: no native actor/speaker parity,
   no equipment slots, no trade, no capacity denominator, no native AI/LIFE/commerce, optimization UNMEASURED,
   and C186 groups 2/4 remain partial.

## Format

Write `reviews/review-RE-C187-r2.md` starting with your decision line, then the findings with file/line evidence,
then the executable next step. Update `reviews/workflow-status.json` only as the workflow requires for a review
outcome; do not rewrite `AUTONOMOUS_RE_STATE.md`, reports, plans, or any `replay/` code.
