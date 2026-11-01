# RE-C112 r2 review — writer bound, emission site unlocated; slice-scoped anchor named

Decision: `revise_approach`; `cycle_closed:false`; `cycle_remains_open:true`;
`acceptance_met:false`; `project_complete:false`. All SIX canonical
COMPLETED starts/reports 1492–1497 remain COMPLETED. No failed/partial/
interrupted/research-only/unfinished IDs. Interval 3/3 spent exactly at the
checkpoint; four ceiling starts intentionally unused. No r3 campaign split.

## Accounting and independent inspection

Original baseline 1491; review baseline 1494; counted 6/10
(1492, 1493, 1494, 1495, 1496, 1497). The r2 plan's close criterion is met
only in its partial form: the layout is exact, the immediate-store route is
honestly closed, and the dispatcher → branch → writer → container chain is
bound — but the per-record emission site of `[-1][value][id][65][0]` inside
the 3,331-instruction writer `0x14032C2C` is not pinpointed, so the
writer join the plan required (function VA **plus** keyed-B write offsets
and instruction windows) is not closed. Accepting it as `COMPLETED` would
weaken the plan's explicit no-guessed-addresses rule and contradict the
C109–C104 zero-mismatch bar.

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, plans, active
REPORTS/status, assignment, all six canonical bodies and evidence
`product-iteration-1495/1496/1497.json`. Committed `005b24e6`/`c507f250`/
`ab85fe3d` (r1) plus the three r2 commits are trusted per assignment: no
harness reruns, hash recompute or pin re-verification. No product/game/
debugger/research, tests/builds/formatters, other agents or advisor sessions,
staging or commits by reviewer. REPORTS markers carry the six
body_sha256/started_utc values (1495 `bf05772a…`, 1496 `b0ab9cc8…`,
1497 `b24e5ec4…`) consistent with the evidence JSONs — no provenance variance
to reconcile. Zero product files changed in all three r2 starts per
assignment and evidence counts (`product_files_changed:0`). Unrelated
working-tree modifications, if any, are preserved untouched and
unattributed to this cycle. `reporting:null` confirms no pending reporting
gate (C111 reporter acknowledged before 1492).

## Acceptance — chain bound, emission unlocated, remainder supported

1. **SUPPORTED record layout plus closed immediate route.** 1495 proves five
   consecutive 20-byte `[-1][value][id][65][0]` records (slot1 hero body
   27240–27340, values 29/42/47/44/28, ids 5/25/25/25/−10) followed by
   serialized server pointers (`0x14091BC8`-family word `0x14091F48` maps
   into Server.dll `.data`) — class id 65 confirmed as a serialized class
   tag, not a stat index. The 388,301-instruction immediate-`0x41` sweep
   finds only stack locals and the float bit patterns `0x41A00000`/
   `0x41F00000`: the class id is written from a variable, and the
   immediate-scan route is honestly closed, not merely unproductive.
2. **SUPPORTED dispatcher → branch → writer chain.** 1496 binds dispatcher
   `0x14031B64` (SEH frame, world in `[ebp-0x14]`, stream via
   `[0x140891BC]`→`[eax+0xcc]`, per-tag section through
   `[eax+0x28]`→`[ebx+4]`), BT_HERO branch `0x14031E44` (bitmask over
   `[edx+0x2568]`/`[edx+0x256C]`, item `[ecx+edi*4]`), and writer
   `0x14032C2C` called at `0x14031F6F` (second caller `0x14033765`).
3. **SUPPORTED writer bounds plus support/emission separation.** 1497 bounds
   the writer at `0x14032C2C`…`0x140358D1` (3,331 instructions), separates
   the two container-clear blocks (`0x14033B0F` for `[world+0x2568]`,
   `0x14033D77` for `[world+0x1CF8]` plus `[world+0x1d00]`, then
   `call 0x14005D18` — data `[edx]`, length `[edx+8]`, used-bitmap
   `[edx+0xc]=0`, `rep stosd/stosb`) as serialization support, and records
   the honest miss: the emission site is not located because function-wide
   scanning is too coarse at this size. The 26 `+0xc` / 7 `+0x10` refs are
   almost all `[ebp+0xc]`/`[ebp-0x10]` (params/world), not record stores.
4. **SUPPORTED no-product-change rule.** Zero product files changed in all
   three starts; read-only static queries and save-body scans only. No pins
   and no observing regression due.
5. **SUPPORTED pins.** Standing 1454 pins referenced, none recomputed —
   correct with zero product change. No new observer framework.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve the 1495 layout/immediate
  negative, the 1496 chain binding and the 1497 writer bounds verbatim.
- One chain, one static join, one bounded decision per interval: no
  fragmentation inside C112. Across cycles, C107–C112 is six cycles on the
  sheet theme with two COMPLETED (C104 screen-join-corrected scope, C100
  route) — but 1493's stored-47 correction overturned C107/C108's
  "computed at runtime" reading and 1496/1497 put the writer one slice away
  behind two named call sites, so this interval advanced the same route
  rather than re-searching it. Parking now would abandon a bounded writer
  whose endpoints (16 sentinel stores, two call sites) are already named.
- Recurring method note: function-wide scanning does not scale to a
  3,331-instruction serializer — every future query inside `0x14032C2C`
  must anchor on a named endpoint (sentinel store, call-site argument
  setup) and exclude the two delimited clear blocks, with a positive
  control for every zero-hit claim. `prev_insn_end_ok` (r1) plus this
  scoping rule are now both standing static-query law for Server.dll.
- Optimization UNMEASURED. No user-only blocker or new approval gate.
  UA-C023-ATTACH optional/dormant; UA-OMO-VERSION fulfilled.
  Captured/admitted/PORT_ONLY labels unchanged: calculated port only, no
  native Save/world parity, actor/AI/audio, or G2/G5/G6 claim.

## Distinct successor and handoff

Select **RE-C112 r3/G2/N2**, original baseline 1491, review baseline 1497,
six starts 1492–1497 preserved (cycle 6/10, four remaining), new interval
0/2, next 1498, review by 1499 (then 8/10), hard ceiling 10. Outcome: same
static downstream-chain input join — locate the type-65 record emission
inside `0x14032C2C` by a **slice-scoped** join, not another function-wide
scan: back-slice from the 16 sentinel `-1` stores named in 1496 (eight
`mov edi,-1`, eight `mov [ebp-4],-1`) and forward-slice from the argument
preparation at the two writer call sites (`0x14031F6F` in the BT_HERO
branch with its `[ecx+edi*4]` item pointer, `push 0x68` payload prologue
and `0x1401E690`/`0x1401E340` calls; `0x14033765` second caller),
explicitly excluding the two delimited clear blocks (`0x14033B0F`,
`0x14033D77`) as emission candidates. Section-mapped decoding, positive
control for every zero claim, no guessed addresses. Product change only on
a bounded defect with a stated visible contract (expected: none); an
emission still unbound after the slice-scoped join closes PARTIAL with the
exact slice-scoped blocker — no r4 rename. Grounded: 1497 leaves both
endpoint sets named and both exclusion blocks delimited inside the same
outcome — this is same-outcome method narrowing, not a replaced outcome.
C111's harness negatives, C110's reader/caller/census/label map, C109's
memory negatives, C108's stability/source join, C107's screen join, C104's
override decode and the C100–C112-r1 joins stand as producers and are not
recertified. Milestone after either r3 outcome: writer bound → one bounded
port-side join of the resolved record against the port save path as
successor-cycle input; writer unbound → honest PARTIAL close and default
selects the next G2 spine slice from STATE.

Verbatim r2 plan and pre-r3 REPORTS BEFORE replacement:
`reviews/archive/RE-C112/task-plan-r2.md`,
`reviews/archive/RE-C112/iteration-reports-before-r3.md`.
OPEN-cycle disposition: `reviews/archive/RE-C112/revision2-closure.json`.
Recovery: `reviews/transitions/RE-C112-r2-to-r3.pre-revision.json`.
Ready REVISION receipt LAST:
`reviews/transitions/RE-C112-r2-to-r3.json`.

Default verifies authentic completed bridge/actual agent_id, runs
verify-revision, aligns sole STATE/NEXT at 1497 (RE-C112 r2 static join
PARTIAL: five-record `[-1][value][id][65][0]` layout with serialized server
pointers; immediate-`0x41` route honestly closed; dispatcher `0x14031B64`
→ BT_HERO branch `0x14031E44` → writer `0x14032C2C` (3,331 instructions)
bound with container-clear support separated; emission site unlocated,
function-wide scanning too coarse; zero product change; zero defects; four
ceiling starts unused; r3/G2/N2 same outcome, review baseline 1497,
interval 0/2, next 1498/by 1499). Preserve 1492–1497 canonical COMPLETED
bodies, Iteration1411/history/136 lessons and all accounting. C111 CLOSED
PARTIAL finalr1 preserved; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/
C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED; C101 PARTIAL;
C100/C099/C098 COMPLETED; C097/C096 PARTIAL; C095/C094/C093 COMPLETED
unchanged. No closed-cycle verify-transition/activate/reporter; reporter
inputs null; no REPORTS reset. Reviewer does not edit STATE/status/
RESULTS_RU/implementation/tests/evidence, dispatch, activate, stage or commit.

Why not close (`close_partial/close_completed` rejected): 1497 names both
endpoint sets (16 sentinel stores, two call sites with argument context)
and both exclusion blocks inside this interval, with a genuinely different
method (endpoint-anchored slicing vs function-wide scanning) still untried
and four ceiling starts unspent; closing now would strand a bounded writer
one slice away and force the same join to reopen under a renamed cycle.
Why not extend with the same method (`extend_budget` rejected): repeating
the function-wide scan that 1497 already proved too coarse would be
equivalent failure — the next bounded query must consume the named
endpoints and exclusions, which is an approach revision on identical
acceptance, exactly what `revise_approach` records. N is cut to 2 (not 3):
one slice-scoped join gets one interval; an unbound emission then closes
honestly at 8/10 with two starts unspent, no further revision without a new
method.

LOOP is not stale: intentionally unchanged, as are roles/drivers/STOP/pause/
mode/owner/input/intervention/protected roots. Only operator clears STOP;
C089 clearance is not perpetual.
