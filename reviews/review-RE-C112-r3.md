# RE-C112 r3 review — corrected premise, array family located; writer unbound; close PARTIAL

Decision: `close_partial`; `cycle_closed:true`; `acceptance_met:false`;
`project_complete:false`. All EIGHT canonical COMPLETED starts/reports
1492–1499 remain COMPLETED. No failed/partial/interrupted/research-only/
unfinished IDs. Interval 2/2 spent exactly at the checkpoint; two ceiling
starts intentionally unused. No r4: the interval invalidated the r3 outcome
itself, so a same-outcome revision would mislabel a replaced outcome.

## Accounting and independent inspection

Original baseline 1491; review baseline 1497; counted 8/10
(1492, 1493, 1494, 1495, 1496, 1497, 1498, 1499). The r3 plan's close
criterion is met only in its partial form: 1498 ran the slice-scoped join
and 1499 decoded the class-id family plus the stride-20 infrastructure — but
the type-65 record writer VA is still unbound, the keyed-B write offsets are
unexplained, and the plan's emission-join acceptance (function VA plus write
offsets and instruction windows, no guessed addresses) is not closed.
Accepting it as `COMPLETED` would weaken the no-guessed-addresses rule and
contradict the C109–C104 zero-mismatch bar.

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, plans, active
REPORTS/status, assignment, all eight canonical bodies and evidence
`product-iteration-1498/1499.json`. Committed r1/r2/r3 producer commits are
trusted per assignment: no harness reruns, hash recompute or pin
re-verification. No product/game/debugger/research, tests/builds/formatters,
other agents or advisor sessions, staging or commits by reviewer. REPORTS
markers carry the eight body_sha256/started_utc values (1498 `d68a310a…`,
1499 `8c57165b…`) consistent with the evidence JSONs — no provenance variance
to reconcile. Zero product files changed in both r3 starts per assignment
and evidence counts (`product_files_changed:0`). Unrelated working-tree
modifications, if any, are preserved untouched and unattributed to this
cycle. `reporting:null` confirms no pending reporting gate (C111 reporter
acknowledged before 1492).

## Acceptance — corrected premise, located family, unbound writer

1. **SUPPORTED r3 premise correction.** 1498 proves the r3 emission premise
   does not hold: window `0x14032C2C..0x140358D1` (3,331 instructions)
   contains no 20-byte stride arithmetic (the four `0x14` mentions are stack
   addresses, a `sub esp`, and a parameter add) and performs 41 indirect
   calls (`[eax+0x54]`, `[edx+4]`, `[edx+8]`, `[eax+0x58]`, `[eax+0x18]`,
   `[eax+0x4]`, `[eax+0xc8]`, …). Record emission is delegated to per-item
   virtual serializers; the single in-writer emission site does not exist.
2. **SUPPORTED class-id decode plus array infrastructure.** 1499 proves `X`
   in the `[-1,A,B,X,0]` family is a class id (slot1 65×9, 0×4, 129×2, 68,
   255, 16777215; slot2 65×4; slot3 65; slot7 0×3/−1) and locates the
   stride-20 array infrastructure via
   `lea r1,[r2+r2*4]; lea r3,[r1+r1]; add r3,r3`: six sites (Server
   `0x14047438`, `0x14058032`; Client `0x1202BE05`, `0x1202F1CE`,
   `0x120AB9CE`, `0x120B3214`). At `0x14047438` the size is `esi*20`
   allocated by `call [edx+4]`, pointer stored at `[obj+0x7c]`, count at
   `[obj+0x78]`, zeroed by `rep stosd` over `esi*5` dwords.
3. **SUPPORTED negative guard.** The consumer at `0x14058032` tests a bitmask
   at `+8` (`and eax,0x41; cmp eax,0x41`) while the save family keeps the
   class id at `+0xc`, so it is a different record type — honestly recorded,
   not silently joined.
4. **PARTIAL the emission join.** The writer of the class-65 entries is
   still unbound: no function VA, no keyed-B write offsets, no instruction
   windows. The 1493 stored-47 fact, the 1495 layout, the 1496 chain binding
   and the 1497 bounds/clears stand as producers; 1498/1499 do not complete
   the join they were planned to complete.
5. **SUPPORTED no-product-change rule.** Zero product files changed in both
   starts; read-only static queries and save-body scans only. No pins and no
   observing regression due.
6. **SUPPORTED pins.** Standing 1454 pins referenced, none recomputed —
   correct with zero product change. No new observer framework.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve the 1498 delegation
  correction and the 1499 class-id/array findings verbatim.
- One chain, one static join, one bounded decision per interval: no
  fragmentation inside C112. Across cycles, C107–C112 is six cycles on the
  sheet theme with two COMPLETED (C104 scope-corrected, C100 route) — but
  1493's stored-47 correction overturned C107/C108's "computed at runtime"
  reading and 1498/1499 replaced the "one emission site in the writer" model
  with delegation plus a located array family, so this cycle advanced the
  route rather than re-searching it. Two starts remain unspent by design.
- Recurring method law stands: endpoint-anchored slicing with positive
  controls; `prev_insn_end_ok` stays disqualified on Server.dll; function-
  wide scans do not scale to a 3,331-instruction serializer; stride-pattern
  `lea r1,[r2+r2*4]; lea r3,[r1+r1]; add r3,r3` is the proven 20-byte-array
  locator. New law from this interval: a writer window with zero stride
  arithmetic plus dozens of indirect calls is a delegation signature — stop
  scanning it for emission and resolve the per-class serializer instead.
- Optimization UNMEASURED. No user-only blocker or new approval gate.
  UA-C023-ATTACH optional/dormant; UA-OMO-VERSION fulfilled.
  Captured/admitted/PORT_ONLY labels unchanged: calculated port only, no
  native Save/world parity, actor/AI/audio, or G2/G5/G6 claim.

## Why close rather than extend or revise

Why not extend (`extend_budget` rejected): N=2 is spent and the r3 outcome
— "locate the emission inside the writer by slicing" — is materially
invalidated, not merely incomplete. Spending the last two starts on more
writer slicing would be equivalent failure after 1498 proved the emission is
not there.

Why not revise in-cycle (`revise_approach` rejected): a same-outcome revision
preserves the outcome; here the outcome itself changed from "emission site in
the writer" to "per-class serializer behind an item vtable, plus a located
array family with a same-stride different-layout consumer". That is a
replaced outcome with a different anchor set (class-65 vtable entry,
`[obj+0x78]`/`[obj+0x7c]` array owner, six stride-20 sites), which the
close protocol records as a distinct successor, not a silent r4 rename. The
r2 review already promised exactly this: "an emission still unbound after
the slice-scoped join closes PARTIAL … no r4 rename."

Why `close_partial` and not `close_completed`: the writer VA, keyed-B write
offsets and input values are unexplained; the acceptance join is open.

## Distinct successor and handoff

Select **RE-C113 r1/G2/N3**, original baseline 1499, review baseline 1499,
zero starts, new interval 0/3, next 1500, review by 1502 (then 3/10), hard
ceiling 10. Outcome: **class-65 serializer and array-family join** — bind the
writer of the `[-1,A,B,65,0]` family starting from the located anchors, then
join the resolved record against the port save path. Bounded static work only:
no game launch, no input, no debugger, no memory writes. Concrete anchors
carried forward (not re-derived): class-65 entries (slot1 body 27240–27340
and slot1 27,280 `[-1,47,25,65,0]`); stride-20 sites Server `0x14047438`
(allocation: `esi*20`, `call [edx+4]`, `[obj+0x7c]` pointer, `[obj+0x78]`
count, `rep stosd` over `esi*5`) and `0x14058032` (different record type:
bitmask at +8 vs class id at +0xc — do not join it as the save layout);
Client `0x1202BE05`, `0x1202F1CE`, `0x120AB9CE`, `0x120B3214`; writer window
`0x14032C2C..0x140358D1` with its 41 indirect calls as the delegation proof
(do not re-scan it for emission); dispatcher `0x14031B64`, BT_HERO branch
`0x14031E44`, call sites `0x14031F6F`/`0x14033765`, clear blocks
`0x14033B0F`/`0x14033D77`. Suggested first slice: resolve the item vtable
behind the 41 call sites to the class-65 serializer entry, then slice from
the `[obj+0x78]`/`[obj+0x7c]` owner at `0x14047438`. C111's harness
negatives, C110's reader/caller/census/label map, C109's memory negatives,
C108's stability/source join, C107's screen join, C104's override decode and
the C100–C112 joins stand as producers and are not recertified. Milestone
after either r1 outcome: serializer bound → one bounded port-side join of the
resolved record as successor-cycle input; serializer unbound → honest PARTIAL
close and default selects the next G2 spine slice from STATE.

Verbatim final r3 plan and all eight reports BEFORE replacement:
`reviews/archive/RE-C112/task-plan-r3.md`,
`reviews/archive/RE-C112/iteration-reports.md`.
Genuine-cycle disposition: `reviews/archive/RE-C112/closure.json`.
Recovery: `reviews/transitions/RE-C112-to-RE-C113.pre-transition.json`.
Ready genuine-cycle receipt LAST:
`reviews/transitions/RE-C112-to-RE-C113.json`.
Closed-cycle reporter input: `reviews/archive/RE-C112/reporter-inputs.json`.

Default verifies authentic completed bridge/actual agent_id, runs
verify-transition, aligns sole STATE/NEXT at 1499 (RE-C112 r3 static join
PARTIAL: 1498 corrected the emission premise — no stride arithmetic, 41
virtual calls, delegation; 1499 proved X is a class id and located the
stride-20 array family at six sites with the `0x14047438` allocation shape,
plus the `0x14058032` different-layout guard; class-65 writer VA, keyed-B
write offsets and input values unexplained; zero product change; zero
defects; two ceiling starts unused; RE-C113 r1/G2/N3 class-65 serializer join,
review baseline 1499, interval 0/3, next 1500/by 1502). Preserve 1492–1499
canonical COMPLETED bodies, Iteration1411/history/136 lessons and all
accounting. C111 CLOSED PARTIAL finalr1 preserved; C110 CLOSED PARTIAL
finalr2; C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL;
C102 COMPLETED; C101 PARTIAL; C100/C099/C098 COMPLETED; C097/C096 PARTIAL;
C095/C094/C093 COMPLETED unchanged. After verified transition activation,
ONE verified existing @task C112 reporter with fresh parent-clock UTC/unique
complete result/ack BEFORE 1500. Reviewer does not edit STATE/status/
RESULTS_RU/implementation/tests/evidence, dispatch, activate, stage or commit.

LOOP is not stale: intentionally unchanged, as are roles/drivers/STOP/pause/
mode/owner/input/intervention/protected roots. Only operator clears STOP;
C089 clearance is not perpetual.
