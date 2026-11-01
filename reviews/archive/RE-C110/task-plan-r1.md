<!-- re-plan {"cycle_id":"RE-C110","revision":1,"status":"active","type":"Static character-screen derivation-site join","global_milestone":"G2","baseline_iteration":1484,"review_baseline":1484,"N":3,"latest_review":"reviews/review-RE-C109-r1.md"} -->

# RE-C110 — Static character-screen derivation-site join

## Coherent outcome and accounting

After C109's PARTIAL close (live process holds only the serialized base sheet — 1482 pid 18212: derived 11-dword sheet 0 hits, base at 4 addresses; 1483 pid 12396: base byte-identical before/after the character screen, 51 retained, only a transient copy address differs; 1484 pid 9732: no 47 and no contiguous derived sequence in any 0x1800-byte neighbourhood, only scattered small ints — displayed values transient at draw time, 51→47 transform unexplained; zero product change; zero defects), take ONE bounded new route to the remaining mechanism: join the static draw-time derivation site, instead of retrying the closed live-memory route. No game launch, no input, and no memory reads or writes are required or attempted. Product change only on a bounded defect with a stated visible contract (expected: none), otherwise no product change.

C110 r1/G2/N3, original baseline 1484, review baseline 1484, ZERO starts/reports (0/10), interval 0/3, next 1485, review by 1488 (then 3/10), hard ceiling 10 unique substantive starts; all failed/interrupted/research-only starts count. No r-campaign fragmentation: one site, one static join, one bounded decision in the same outcome.

C109 CLOSED PARTIAL finalr1 at 3/10, acceptance false; all three canonical COMPLETED starts 1482-1484 preserved verbatim, seven ceiling starts unused. C108 CLOSED PARTIAL finalr1 at 3/10 preserved; C107 CLOSED PARTIAL finalr1 at 3/10 preserved; C106 CLOSED PARTIAL finalr1 at 3/10 preserved; C105 CLOSED PARTIAL finalr1 at 3/10 preserved; C104 CLOSED COMPLETED finalr1 at 3/10 preserved; C103 CLOSED PARTIAL finalr1 at 3/10 preserved; C102 CLOSED COMPLETED finalr1 at 3/10 preserved; C101 CLOSED PARTIAL finalr1 at 3/10 preserved; C100/C099/C098 CLOSED COMPLETED unchanged; C097/C096 CLOSED PARTIAL unchanged; C095/C094/C093 CLOSED COMPLETED unchanged. G2/G5/G6 and the whole project remain incomplete.

## Required-input producers and dependent work

1. PRODUCERS REUSED. C109's memory negatives stand (derived sheet not materialized, base never mutated in place, no neighbourhood cache — do not re-scan live memory here). C108's stability/source join stands (47 stable, present at load, no serialized counterpart in any configured save — do not re-prove stability or rescan saves here). C107's screen join stands (5 MATCH, attributes base-vs-derived — do not re-prove the screen join, the UI negative or the static scan here). C109's base addresses and 11-dword sheet layout are the static query producers for this route. C104's pointer-follow override decode stands. Do not re-prove the port route, the onward leg, the keyboard negative, the HUD map, the C101 detector/negatives, or the C104/C105/C106/C107/C108/C109 joins beyond reuse.
2. Through bounded section-mapped Ghidra headless queries only (no game launch, no input, no debugger, no memory reads/writes), name the draw-time derivation site for the displayed reputation 47: function VA, caller chain, and the base-51 plus candidate-modifier input offsets it reads. Resolve `ghidra_home` from ignored `local/host.json` through `automation.host_paths`; mutate nothing outside project_root; authoritative/legacy roots untouched.
3. Bound every zero-hit claim with an exact positive control (a known-present string/VA the same query finds); an unvalidated zero is a property of the scanner, not evidence. Honestly unbound remainder stays unbound; no guessed sites or modifiers.
4. Join the observed static site against the live reads over the observable subset: base input, modifier inputs or honestly-unbound remainder. Label captured, admitted, PORT_ONLY and native claims separately.
5. Only on a bounded defect (one named derivation site with a stated visible contract) land a minimal port correction with its observing regression; otherwise make no product change. An unbound site after the bounded queries closes partial with the exact reason.

## Observable intended-consumer acceptance

1. A static probe record names the derivation site (or the exact blocker), with function VA, caller chain, input offsets and section-mapped query provenance; no guessed addresses.
2. The site join covers the port expectation across named reads: each read (base input, modifier inputs) is matched, honestly unobservable, or mismatched with exact evidence. No silent narrowing of the comparison set.
3. Existing port behavior is unchanged unless a bounded defect with a stated visible contract is corrected; any correction carries an observing regression that fails before and passes after (or a stated reason it cannot), and the 1454 route, the C100 vicinity, the C101 detector/negatives, the C102 onward/screen-map/HUD contracts, the C103 HUD map and the C104/C105/C106/C107/C108/C109 joins are not recertified here.
4. No runtime started, no disposable/input state touched, no persistent external change; static query outputs under `project_root/runs/`. Only operator clears STOP.
5. Full finite pins for any product change (changed product, PAKs, scenarios, host config, configured save); otherwise the standing 1454 pins are referenced, not recomputed. No new observer framework or permanent checker floor.

## Verification, boundaries and checkpoint

Use existing behavioral tests only for a plausible bug in a bounded defect correction; remove obsolete wording/incidental-behavior pins rather than repin. Do not rerun the unchanged-product suite here. No game/DXWnd launch, no input, no memory reads/writes, no debugger; static queries only. Optimization UNMEASURED unless matched baseline.

No live-memory rescans, no display-vs-save retries, no route-cause retries, no all-saves rescans, no panel position-mapping retries, no screen-join retries, no save-menu hunt, no keyboard delivery retries, no whole VM, native actor activation/AI/follow/combat, live pose/proximity, native close/audio/world parity beyond the recorded join, new slot/schema, trade/door/equipment/travel, parked campaign or C100–C109 recertification beyond reuse. If the exact site requires a small new bounded producer, recover it before using it; never widen gates or fake a fallback merely to close the record.

Review by N3/1488 (intervals 1485..1487), or early ONLY on achieved outcome, materially invalidated route/scope, necessary protected-file change, repeated equivalent failures with no useful in-plan alternative, or immediate safety stop. At 10 close honestly; no renamed extension.

Resolve `automation.host_paths`; guard every mutation inside project_root. Protected authoritative/legacy roots immutable; no game/runtime mutations at all in this static route. No new primary/driver/role mapping or user approval gate. Common mode/STOP/pause/mode/owner/input/intervention rules remain; only operator clears STOP, C089 clearance is not perpetual.

## Transition handoff

Review: `reviews/review-RE-C109-r1.md`; close_partial, acceptance false. Verbatim final r1 plan/ALL THREE reports/closure: `reviews/archive/RE-C109/{task-plan-r1.md,iteration-reports.md,closure.json,reporter-inputs.json}`. Recovery: `reviews/transitions/RE-C109-to-RE-C110.pre-transition.json`. Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C109-to-RE-C110.json`. Closed-cycle reporter input: `reviews/archive/RE-C109/reporter-inputs.json`. Default verifies authentic completed bridge/actual agent_id, verify-transition; aligns sole STATE/NEXT at 1484 preserving 1482-1484 canonical COMPLETED bodies, Iteration1411/history/136 lessons/all accounting; then activate and dispatch ONE verified @task C109 reporter BEFORE 1485. No new user gate. C108/C107/C106/C105/C104/C103/C102/C101 closures stay historical. Reviewer does not edit STATE/status/RESULTS_RU/product/evidence, dispatch, activate, stage or commit.
