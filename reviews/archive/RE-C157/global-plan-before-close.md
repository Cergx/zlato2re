# Autonomous RE global plan — Last reconciled: 2026-11-06 — Iteration1702 — RE-C157 r2, same open cycle

## Authority and read path

This compact file is authoritative for current whole-project strategy, milestone status and completion criteria. `AUTONOMOUS_RE_STATE.md` remains factual authority and contains the sole Current NEXT; `AUTONOMOUS_RE_TASK_PLAN.md` owns the active bounded cycle. Actual code, evidence and intended-consumer results constrain all claims.

`docs/AUTONOMOUS_RE_GLOBAL_PLAN_HISTORY.md` is the archived per-cycle record, read only for historical context or recovery, not a mandatory entry read. It preserves the former global plan byte-for-byte, including superseded directions, incomplete acceptance and corrections. Historical instructions do not override this file, live STATE or the active task plan.

## Whole-project completion criteria

Deliver a finished, runnable behavioral reimplementation of GoldenLand 2, playable from supported fresh start through progression and ending, comparable to native behavior. Full charter wording: `AUTONOMOUS_RE_LOOP.md`, section 1, “Ultimate goal”; whole-game scope: `FULL_GAME_SCOPE.md`.

- Packaged resources produce actual fresh playable identity, placement, input, camera and interaction, not manual scene/admission substitutes.
- Movement/interaction, dialogue/script effects, inventory/equipment, travel, combat, loot/trade and quests operate together through the ending.
- Save/load restores relevant world, actors, owners, script/quest state and dates without duplicate rewards or lost effects.
- Rendering/occlusion, UI/input/audio support those routes with reproducible native/port comparisons and observing regressions.
- Each finished slice has both a proven native contract and its port. Whole-project completion additionally requires an integrated build exercising the recovered systems together, not disconnected viewers, parsers, fixtures, screenshots, harnesses or research prototypes. Studying all interesting formats/functions is not completion.
- Coverage and deviations remain explicit: calculated, captured/admitted, PORT_ONLY and unsupported are not interchangeable. Native runtime ownership, protected-input integrity/cleanup and reproducible port launch are demonstrated.

**project_complete:false.** No milestone below is complete as a whole; accepted bounded cycles do not establish whole-game completion.

## Milestone status

As-of basis: C155 CLOSED COMPLETED finalr9; C156 CLOSED COMPLETED finalr5 with six COMPLETED1693–1698. C157 r1 consumed PARTIAL1699–1701 and COMPLETED1702: live Hero owner counts are wired, but the authored before/after branch and fresh-resume consumer are not accepted. Boundary review `reviews/review-RE-C157-r1.md` revises approach in the SAME cycle, r2/G3/N3/review1702, with all four original groups unchanged. Whole-project criteria remain unchanged.

| ID | Integrated outcome | Status | Achieved / remaining | Evidence or provenance |
| --- | --- | --- | --- | --- |
| G1 | Dialogue closes/reopens with owner/world/journal continuity | PARTIAL | Calculated admitted Kotar branches, one Hero grant, dated Journal and retained repeat/close work; native admission/wiring, alternate-branch and general world continuity remain open. | History “Milestone status” G1 (C018/C021): bounded native selected-state/item/close and visible dated Journal observations; owner/world/Journal continuity remains open. |
| G2 | Natural start/movement/actor interaction feeds dialogue/effects | PARTIAL | C155 ordinary CLI commits one sourced calculated Hero grant; inspect/dismiss/open retain it. Transaction/source/refusal/retry and finite execution provenance accepted. Natural fresh identity/admission absent. | Iterations1684–1692; reviews/review-RE-C155-r9.md; C155 finalr9 archive. |
| G3 | Owned item actions, combat and loot/trade | PARTIAL | l10_1 reply7629 commits raw532/1 SWR_1_02_1; C1571702 derives subsequent Hero query counts from live owner rows. No authored count-dependent branch/fresh-resume consumer accepted; general owned-item actions/equipment, native combat, loot and trade are not integrated. | evidence/product-iteration-1702.json; reviews/review-RE-C157-r1.md; C155 finalr9 review. |
| G4 | Travel/quests connect playable areas through ending | PARTIAL | L1_3→L1_2 resource switching exists but discards owner/quest session and lacks a destination actor; C023 blocked and C016 invocation/completion unresolved; no connected route through ending. | History “Milestone status” G4 and “Strategy and major blockers” C023; `reviews/archive/RE-C023/`. |
| G5 | Save/load resumes integrated progression | PARTIAL | C156 explicitly saves/resumes the calculated l10_1 earned Hero owner without replay; transactional restored-owner refusal/retry, same-path packaged-source recovery and distinct reader execution envelope accepted. Native/general world restore absent; C153 remains unaccepted. | Iterations1693–1698; reviews/review-RE-C156-r5.md; C156 finalr5 archives; earlier bounded Kotar/RL_5 proofs unchanged. |
| G6 | Whole-game fidelity and usable presentation | PARTIAL | Bounded fitted UI, Journal/global-map text and dialogue readability exist; native appearance/occlusion/UI/audio parity and whole-game fidelity remain open; C154 contains known window leaks but does not prove blanket background-suite safety. | History G6; STATE Iterations 1408–1410; `reviews/review-RE-C154-r2.md`; `reviews/archive/RE-C154/`. |

Bounded play remains explicitly admitted. Manual scene/camera selection, inferred placement/HUD/slots, calculated seeds and checkpoint/pause policies are PORT_ONLY, not natural native simulation. RL_5 movement and saved-record bindings are not general saved-world restoration. No unrestricted VM, natural equipment/combat/trade, general travel or native save parity is accepted.

C150–C154 remain CLOSED PARTIAL. C155 CLOSED COMPLETED finalr9 with nine canonical COMPLETED1684–1692 stays untouched. C156 CLOSED COMPLETED finalr5 has six COMPLETED1693–1698, final interval1/3 and four unused ceiling starts. Prior revision verdicts remain historical; no native fidelity or whole-subsystem completion follows from these bounded acceptances.

## Current strategy and blockers

**RE-C157 r2 / G3 / N3: reach the authored earned-item predicate through supported actions.** Original baseline1698, review1702, cycle4/10 interval0/3, next1703/review by1705 or actual outcome/material invalidation/protected change/repeated equivalent failure without useful alternatives. Preserve PARTIAL1699–1701 and COMPLETED1702. Same live-owner consumer outcome and all four original groups; no reset/rename/close/reporter. Parent verifies authentic review bridge then verify-revision/revise before1703.

C156 accepted anchor: ordinary writer9532 earns l10_1(210,125)/7629→8390, money812/1000 plus532/1 SWR_1_02_1 flags132/cap1, explicitly saves at dismissed boundary. Distinct reader19296 and same-process load21620 preserve owner/world0/RNG1255958651/committed{} without replay. New probe14836 proves five full refusal state/file pairs with populated restored owners on load and exact callable-before-save-retry. Isolated source bytes restore at SAME path after missing-template812 refusal; distinct reader16440 joins owner/page7807/invalid999/EOF/exit0. Reader wrapper is pinned; pre before Popen/post after communicate and overall maps equal. Schema3 checkpoint remains6dd6303679705fc94de0a0e45f94393fc7afc0abc83193dde75d7d4d1710aa0d; source37bf69c8351556486762399048915d4a03bb83949cd5edbd50a3d162c234b9e0.

Raw probe48880 and reader3076 bytes match retained stream hashes and parent parsed results exactly under explicit UTF8 decoding. Implicit CP1251 audit decoding was a corrected reviewer-only error, not artifact corruption. Tests911 total OK/8 skips are parent reports, not reviewer rerun or911 executed passes. Calculated PORT_ONLY only, no original .sav/native admission/RNG/save/world parity.

Concrete remaining disconnect: `_evaluate` now uses live-owner counts, but no reachable authored page/reply has demonstrated the earned-state change. P370 L5_2(205,45), d370 node1431/1438, tests SWR_1_02_1 presence/equality; initial6905/first replies are not the branch. Trace its complete supported source/state-producer path first, then only necessary explicit PORT_ONLY target handoff preserving owner/overrides, ordinary before→gain→after and strict original-identity fresh resume→same consumer. P551 hits unsupported0x07000002 and >499 cannot distinguish actual64846/1000; zero-money probes are not earned-state acceptance. No synthetic successful graphs, fixture flags, general world/save expansion or guessed command semantics.

Operational bottleneck: repeated shallow/research-only consumer probes before a supported authored route; 1700/1701 revisit the same P551 barrier. R2 groups source reachability and actual state producers with minimal handoff implementation and ordinary consumer proof. Bundle local envelope repairs; reuse accepted C155/C156 persistence/source/fault edges only through matching identities. No new ledger/framework, permanent observer floor, suite-only or provenance-only starts; optimization remains unmeasured.

Deferred and unresolved, **not accepted and not C157 co-targets**:

- **C153 checkpoint:** complete consumed-evaluation identity is not joined; grant census is not all evaluation inputs; checkpoint-file restoration is not required game-source restoration; fault/retry remains in-process rather than the required still-running child; finite consumed-source/session/product pre/post equality is unjoined.
- **C154 verification safety:** known pre-spawn/pre-root containment, isolated refusals, opt-in/STOP selection and eight visible skips are supported. Independent sink-attempt recording, mode/config equality, full discovered-child lifecycle capture and isolated main assertion-failure propagation remain incomplete. TOTAL 880 includes eight skips, not 880 executed passes; no blanket desktop-abstention or live-input recertification.
- **Broader playable spine:** natural fresh identity/admission, native appearance/occlusion, general travel/quest continuity, combat/trade/equipment and native save/world parity remain material gaps. Parked C017/C023 and other exhausted campaigns are not silently reopened or renamed.

Optimization UNMEASURED; no matched performance/cost baseline or benefit asserted. No user-only prerequisite; UA-C023-ATTACH optional/deferred, UA-OMO-VERSION fulfilled. Only operator clears STOP. C156 close/activation/reporting are historical and acknowledged per active evidence; this pending C157 revision alone gates1703. Parent verifies/applies `reviews/transitions/RE-C157-r1-to-r2.json` through verify-revision/revise after authentic specialist completion. Preserve six C156 starts/reports, C155 acknowledgement and all four C157 starts/reports. At10 starts close honestly; LOOP unchanged.

## History index

Newest-first cycle IDs/ranges below locate history, not current direction or uniform acceptance verdicts. All line references are to the byte-preserved initial `docs/AUTONOMOUS_RE_GLOBAL_PLAN_HISTORY.md` snapshot; later prepends will shift them, so use the named headings and cycle-ID search. The history is intentionally heterogeneous and includes appended corrections; selective cycle search plus its final review/archive resolves superseded text.

- **RE-C156 finalr5 CLOSED COMPLETED — C157 r1 selected:** newest history heading; six canonical COMPLETED1693–1698,6/10, final interval1/3; all four original calculated owner-persistence groups accepted. Review reviews/review-RE-C156-r5.md; final plan/full REPORTS/closure/reporter inputs under reviews/archive/RE-C156/; ready genuine-close receipt reviews/transitions/RE-C156-r5-to-RE-C157.receipt.json. C157 r1/G3/N4 baseline/review1698 next1699/by1702 after activation and one verified/acknowledged C156 reporter. C155 finalr9 and its acknowledged reporting stay preserved.
- **RE-C154:** heading “RE-C154 finalr2 CLOSED PARTIAL — RE-C155 r1 selected”; C155’s original selection is historical, current C157 direction is above and factual mode/NEXT belongs to STATE.
- **RE-C153:** “RE-C153 finalr4 CLOSED PARTIAL — RE-C154 r1 selected” (23–34).
- **RE-C152–RE-C150:** r1/revision/final-close headings between “RE-C152 r3 reviewed” and “RE-C150 r1 reviewed” (35–170); final C152 close also in its review/archive.
- **RE-C149–RE-C140:** cycle/revision headings from “RE-C149 finalr2 closed” through “RE-C140 r1 reviewed/closed” (171–302).
- **RE-C139–RE-C120:** cycle/revision headings from “RE-C139 r1 reviewed/closed” through “RE-C120 r1 reviewed/closed” (303–492).
- **RE-C119–RE-C108:** cycle/revision headings and “Prior cycles (RE-C110 and earlier; unchanged by the C111 close)” (493–732).
- **RE-C107–RE-C095:** “RE-C107 closed — RE-C108 active”, “RE-C106 closed — RE-C107 active”, “RE-C105 closed — RE-C106 active” and retained cycle-ID entries; appended “RE-C096 final close → distinct RE-C097”, “RE-C097 final close → distinct RE-C098”, “RE-C098 final close → distinct RE-C099” and later closes (733–858, 2081–2450, 3489–3994).
- **RE-C094–RE-C064:** retained cycle-ID entries under the earlier-history region preceding “Objective and completion criteria” (approximately 1190–2080); final reviews/archives disambiguate revisions.
- **RE-C063–RE-C018:** retained cycle-ID entries, original “Milestone status” and “Strategy and major blockers”; “Historical C057 close → C058 handoff”, “Historical C058 close → C059 handoff” and “Historical/superseded C059 r1 → r2 in-cycle review” retain appended corrections (859–1278, 2451–3488).
- **RE-C017 and earlier / bootstrap:** “Provenance and retained history” (initial line 3305) points to the verbatim pre-correction `reviews/archive/RE-C017/global-plan-before-c017-r2.md` and its hash in `revision1-closure.json`. Consult only for historical context/recovery; no invented early-cycle reconstruction or mandatory archive read.

## Update convention

At each genuine cycle close, reconcile this compact plan’s current strategy, milestone status, completion criteria and concise history index against factual STATE, the completed review and accepted consumer evidence. Preserve stable milestone IDs and honest partial/open limits. Prepend the full dated cycle entry to `docs/AUTONOMOUS_RE_GLOBAL_PLAN_HISTORY.md` (newest first), preserving all existing historical bytes; do not regrow the active plan with cycle prose. Same-cycle strategic revisions update the compact current direction and preserve their full revision record in history/normal revision archives without fabricating a cycle close, resetting accounting or dispatching a closed-cycle reporter.

The compact plan should remain within 20 KB where correctness permits, with completion criteria, milestone status and current strategy accessible within its first 300 lines. History remains on-demand only. Existing strategist ownership, archive-before-reset, immutable review/transition receipts and ready-receipt-last rules still apply; this file split changes no RE budget, status, acceptance, reporting or continuation gate. Historical receipt hashes describe their original snapshots and are not rewritten for this operator-authorized read-path change.
