# RE-C104 r1 review — close COMPLETED; read-only memory join decodes both session overrides

Decision: `close_completed`; `cycle_closed:true`; `acceptance_met:true`;
`project_complete:false`. Three canonical COMPLETED starts/reports 1467–1469
remain COMPLETED. No failed/partial/interrupted/research-only IDs. Interval
3/3 spent exactly at the checkpoint; seven ceiling starts intentionally
unused. No r2.

## Accounting and independent inspection

Original baseline/review 1466; counted 3/10 (1467, 1468, 1469). The plan's
own close criterion is met: one bounded memory probe with an observable-subset
join, zero save-write requirement, product change only on a bounded defect —
and the actual run decoded the two nameable session overrides with zero
mismatches. No extension is warranted: the remaining open point (roster/person
container decode) is explicitly extra-scope per the assignment's open question,
not an acceptance item.

Explicitly read AGENTS, workflow protocol, STATE/NEXT, LOOP, active
plan/reports/status, assignment, all three canonical bodies and evidence
`product-iteration-1467/1468/1469.json`. Committed `5c9b8c9`/`959ef14`/
`1c85822` are trusted per assignment: no harness rerun, hash recompute or
pin re-verification. No product/game/debugger/research, tests/builds,
agents, staging or commits by reviewer. Cross-checked PIDs/runs across
REPORTS bodies and evidence JSONs (15132/16088; 11196/11 steps; 4848/11 steps)
— consistent, no provenance variance to reconcile. Run artifacts live under
the four named `runs/20261101T11*` dirs. Unrelated working-tree modifications,
if any, are preserved untouched and unattributed to this cycle.

## Acceptance — all five supported

1. **SUPPORTED probe record.** 1467's name-anchored `SAMPLE`/`_vars_sample`
   (read-only `PROCESS_QUERY_INFORMATION | PROCESS_VM_READ`, 64 KB chunks,
   230.8 MB sampled, 93 name hits, 0 save-layout entries, positive synthetic
   control firing 10.0/2.0) names the reached post-15088-close state and the
   exact layout blocker with per-run provenance. 1468's pointer-follow
   `SAMPLE2` then decodes both overrides after the close in the live process:
   `L23_zevfira_povtor` name `0x104616c8`, pointer dword `0x104616b0`,
   double `0x10461698` = **10.0**; `HeroHasParty` name `0x1044efc8`,
   pointer `0x1044efb0`, value `0x1044ef98` = **2.0** — observed 24-byte
   relation, one referrer each, not a general table claim. 1469's `SAMPLE3`
   probes the roster person name (`L2_1.P143_Zemfira`, 16 string hits,
   1 referrer `0x3e7f108`, zero doubles nearby) and honestly leaves roster
   membership UNOBSERVABLE. No guessed native values.
2. **SUPPORTED observable-subset join, no silent narrowing.** Both decodable
   Save#2 override fields MATCH native memory exactly; roster, policies,
   policy_flags and spatial fields are honestly UNOBSERVABLE with exact
   reason (person name referenced once with no adjacent numeric state; no
   decoder for those containers). Zero mismatches, so correctly no bounded
   defect and no product correction. The comparison set is intact over the
   decodable subset, narrowed only where the native decode does not exist.
3. **SUPPORTED no-product-change rule.** Zero product files changed in all
   three starts; only disposable-runtime/tool gains
   (`tools/_native_menu_input.py` SAMPLE steps). No pins and no observing
   regression due.
4. **SUPPORTED cleanup.** All sampled runs `COMPLETED`; 1467/1468
   `hkcu_restored` + `disposable_reset_after` + `cleanup_errors:[]`;
   1469's harness reset failure (`WinError 299`) was repaired by an explicit
   `automation.disposable.reset()` (`reset:true`,
   `baseline_hashes_match:true`, `work==base` byte-for-byte with equal
   mtime) — deviation and repair recorded, not smoothed over. No owned
   processes left; outputs under `project_root/runs/`.
5. **SUPPORTED pins.** Standing 1454 pins referenced, none recomputed —
   correct with zero product change. No new observer framework.

## Corrections and operational assessment

- No corrections to canonical bodies; no detector supersession this cycle.
- Durable native contract, not product defect: the runtime variable entries
  are found by pointer-follow (double 24 bytes before the name-pointer
  dword), not by the save-file `[len][name][double]` layout — one negative
  plus one positive control, then two-field MATCH.
- One sample, one join, one bounded decision: no fragmentation. 1467 refuted
  the layout hypothesis, 1468 decoded the two fields with the new method,
  1469 bounded the roster edge on the same method. Optimization UNMEASURED.
  No user-only blocker or new approval gate. UA-C023-ATTACH
  optional/dormant; UA-OMO-VERSION fulfilled. Captured/admitted/PORT_ONLY
  labels unchanged: calculated port only, no native Save/world parity,
  actor/AI/audio, or G2/G5/G6 claim.
- The leftover edge is the roster/person container decode (same
  pointer-follow method could be tried there). That is a distinct outcome
  with a newly-grounded lead, not same-outcome work — and the plan's own
  criterion already closes COMPLETED on the decoded subset, so parking it
  as the next cycle is honest, not a dodge.

Limit honestly kept: party roster membership, policies/policy_flags and
spatial fields have no byte decode; no actor/AI/audio claim; G2/G5/G6 and
the whole project remain incomplete.

## Distinct successor and handoff

Select **RE-C105 r1/G2/N3**, baseline/review 1469, zero starts/reports,
next 1470, review by 1473, hard ceiling 10. Outcome: decode the
post-close roster/person container read-only in memory from the SAME
proven reunion checkpoint (reuse the 1468 pointer-follow sampler against
`L2_1.P143_Zemfira` and adjacent person-name referrers), and join the
decoded membership against the port's Save#2 roster field; product change
only on a bounded defect; an undecodable container closes partial with
the exact reason, not a renamed continuation. The 1454 consumer
acceptance, the C100 vicinity/differential, the C101 detector/loop/
negatives, the C102 onward leg plus keyboard/mouse contracts, the C103
HUD map and the C104 memory-join stand and are not recertified; they are
reused as producers.

Archive final r1 plan and ALL THREE reports BEFORE active replacement; no
prior revision closure exists for C104. Closure/reporter inputs under
`reviews/archive/RE-C104/`. Recovery:
`reviews/transitions/RE-C104-to-RE-C105.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C104-to-RE-C105.json`. Closed-cycle reporter
input: `reviews/archive/RE-C104/reporter-inputs.json`.

Default verifies authentic bridge/actual agent_id, runs
verify-transition, aligns sole STATE/NEXT at 1469 (C104 CLOSED COMPLETED
finalr1 at 3/10: read-only post-close memory sample decodes both session
overrides 10.0/2.0 MATCH Save#2 via pointer-follow, roster/person
container honestly UNOBSERVABLE, zero product change, zero mismatches,
seven ceiling starts unused; C105 r1/G2/N3 zero starts, first 1470/by 1473
after verified transition activation and one verified closed-C104 reporter
acknowledgement). Preserve 1467–1468–1469 canonical COMPLETED bodies,
Iteration1411/history/136 lessons and all accounting. C103 CLOSED PARTIAL
finalr1 at 3/10 preserved; C102 CLOSED COMPLETED; C101 CLOSED PARTIAL;
C100/C099/C098 CLOSED COMPLETED; C097/C096 CLOSED PARTIAL; C095/C094/C093
CLOSED COMPLETED unchanged.

Why not extend (`extend_budget`/`revise_approach` rejected): C104's own
acceptance is met — the observable-subset join MATCHED on every decodable
field with zero mismatches and the remainder is honestly UNOBSERVABLE for
a stated reason. Roster-container decoding changes the mechanism and the
acceptance (person-container decode plus roster-field join instead of
override-field join) — it is a distinct outcome needing its own bounded
plan, not same-outcome work.

LOOP is not stale: intentionally unchanged, as are roles/drivers/STOP/
pause/mode/owner/input/protected roots. Only operator clears STOP; C089
clearance is not perpetual. Reviewer does not edit STATE/status/
RESULTS_RU/implementation/tests/evidence, dispatch, activate, stage or
commit.
