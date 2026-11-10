# RE-C188 r1b — corrected-input review stopped on a new identity inconsistency

## Disposition

**INCONSISTENCY STOP; no close, extension or revision decision issued.** Assignment `runs/opencode-migration/assignment-RE-C188-review2.md:36` requires stopping instead of deciding on a genuine new inconsistency. `acceptance_met` remains **not established**; `project_complete:false`. This is the same unfinished RE-C188 r1/G3/N3 review: baseline/review1884, three COMPLETED starts1885–1887, interval3/3, cycle3/10. No new begin, cycle closure, successor plan, archive/reset, ready receipt or reporter input is produced.

## New inconsistency — mixed canonical fault identities

`evidence/product-iteration-1887.json` now identifies `measured.canonical` as `runs/iteration1887-c188/canonical`, `measured.child_pid` as **15080** and the strengthened verifier as `23fb9abcfdebad1ababece547e229985c8f1e1af99cd93f5f92627be6f765767` (lines17–27), but its nested `measured.fault.pid` still says **1808** (lines32–39).

The retained canonical `manifest.json:15` names **15080**, `child.out:2` names **15080**, and the entire canonical `fault-proof.jsonl:1` is:

```json
{"event": "text_fault", "caller": "print_owners", "reference": 812, "restored_is_real": true, "pid": 15080}
```

The evidence presents these as one measured canonical run, not as separately attributed historical trials. PID1808 is preserved in the original 1887 report, but that does not make it the fault PID of the replacement canonical15080 run. This is a new stale-identity inconsistency in the corrected evidence, not a contradiction in the raw consumer artifacts or proof of a product defect. The verifier compares the raw fault PID with the manifest and correctly passes; it does not consume the curated evidence JSON, so its green result cannot reconcile this discrepancy.

Default should explicitly reconcile the nested fault attribution to the retained canonical record while preserving the original report/body/hash and historical PID1808 claim as historical. No new RE start or product run is needed merely to correct this attribution. This specialist does not own evidence and did not edit it.

## Requested verifier — exercised

Executed the requested command against the retained artifacts, without launching the consumer, tests, mutations, game or desktop operations:

```text
python runs/iteration1887-c188/verify.py --out runs/iteration1887-c188/canonical
{"passed": 15, "failures": 0, "failed": []}
```

Exit0. The verifier itself regenerates `canonical/verify.json` (`verify.py:370`); therefore this is not literally a zero-write command. Its output destination and this review path were checked through `automation.host_paths` to be inside resolved project_root and outside all configured protected/legacy roots before execution. No raw stdin/output/proof/manifest, predicate, implementation or evidence file was edited.

## Acceptance-relevant observations retained, not a final verdict

1. **Readable real ledger:** canonical output supports empty owners, actual7742 payment, exact `L10.P543_Anarchists_Agent / MON_1_0_1 / reference812 / amount5` with literal Russian name/description, identical retry/control, and retired-empty after Restart. Hero inventory shows995 money and sword532/1. The page correction is substantiated:7742→7750,7744→7748, reentry→7741. Calculated executed-move readout only; no NPC stock/price/native-owner/chronological-history claim or new gameplay.
2. **Atomic readout:** the retained failed owners segment contains the named text-preparation refusal and no successful header/row; successful retry/control have the exact one-row body. The strengthened predicate now compares complete nonblank body-line lists rather than only finding the expected row substring. This review did not rerun product behavior tests or establish every unknown-key/table negative.
3. **Reached recovery:** raw fault PID15080 joins the manifest and identical same-child owners retry. The shim restores the exact description binding before raising (`child_main.py:34–47`). This is a description-call interception after prior technical/name work, **not** a consumed-description failure: it raises before calling the real description reader on that attempt. Every declared owners/inventory/inspect pair is checked by the retained verifier. Its file scope is the recorded33 watched paths, not every independently required raw file.
4. **Finite proof:** resolver checks now join unset overrides to actual default pak/authoritative roots and config pins; boundary model/receiver/file shapes and read successors have explicit guards. Those repairs are useful, but **do not by themselves establish original group4 in full**. The previously identified independent file-population gap remains: `run.py:60–65` omits all ten configured save candidates from watched paths; `verify.py:204–211` takes its pair expectation from that same manifest declaration. Save candidates have before/after launch pins, not immediate read-boundary pairs. The consumed-pack check builds its expectation from observed pin names and checks only a subset (`verify.py:155–170`). Exact pin names use the producer's `pins.py` declarations and observed save-candidate list (`verify.py:174–185`), not a separately reconstructed complete boundary population. These are the earlier review's unresolved scope limits, not newly discovered product failures. Do not infer full original acceptance from15/15.

The eight retained mutation results are **artifact/record predicate witnesses**, not live consumer defect trials. `ablate.py` copies the canonical directory and edits output/fault/proof records. The first three substitutions alter both printed occurrences, so their named exact-label failures are not merely retry/control inequality; partial publication names its refusal-output check. Missing restoration changes a recorded boolean. Wrong/retired ledger cases change proof records and fail the live-ledger predicate as well as preservation. The malformed case reports named `boundary 4`, not an unscored crash. These observations come from retained script/summary inspection; this dispatch did not rerun mutations. The1886 held child is the live consumer trial specified by the assignment; the15080 canonical is a separately retained held-run artifact set, not eight additional live trials.

## Parent handoff

- Keep STATE Iteration1887; compact sole NEXT to **RE-C188 r1/G3/N3 review pending; interval3/3, cycle3/10; reconcile canonical fault attribution per review-r1b, then resume the unfinished review**. Preserve all starts/reports, earlier review records, desktop pause, STOP/owner/roles and prior cycle verdicts.
- Correct the evidence attribution explicitly. Return corrected inputs for a decision under existing specialist provenance/routing gates, carrying the unresolved original group3/4 boundary-population scope honestly; no acceptance promotion from counts or artifact witnesses.
- No successor cycle/type/baseline/N, transition/revision receipt or reporter-inputs path exists for this stop. `verify-transition`/`verify-revision` was not run because no ready receipt was issued. No user-only action is required; optimization UNMEASURED.
- Only this review was authored; the requested verifier regenerated its derived verify.json. Plans, REPORTS, STATE, workflow-status, RESULTS_RU, evidence and implementation remain unchanged. No git operations or delegation. Parent must verify execution provenance independently; this role label is not a bridge receipt.
