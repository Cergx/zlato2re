# RE-C413 r2 final review — CLOSED PARTIAL; select closed P333 persistence

**Decision: `close_partial` → RE-C414 r1/G5/N3.** C413 baseline2452; r1 preserved start2453 and r2 adds2454. Both canonical reports are `partial` and count (2/10; final r2 interval1/2). No failed, interrupted or unfinished start remains. `acceptance_met:false`; G2/G5 and `project_complete:false`. The eight unused ceiling starts do not transfer. One C413 reporter is required after verified C414 activation.

## Actual behavior and retained proof

- `walk_travel` now refuses the exact L3_1→L3_3 edge unless `area_key` is L3_1, validates `L3_3_e_L3_1(157,38,5)`, stages the destination scene/Player and checks its footprint before `travel_to` installs it (`replay/placed_terminal.py:3956–4001`). The recorded no-area child selects RL_5 and refuses before travel; the explicit L3_1 child travels to `(157,38,5)`, walks 91 ordinary steps and reaches P333.
- The accepted child plays page1283→reply10721→544→reply10725, whose ordinary close output commits `result=0` and `shantazhist_povtor=3.0`; re-open publishes4648 and reply4649 closes with one `set-tribes-relation` record. The retained stdout contains exactly one relation record on each of the two closes. The first close's `inspect` records the committed map, empty requests/script owners, `party:null`, `last_reply:10725`, inactive delivery and full slot3 source identity.
- `runs/iteration2454-c413/manifest.json` retains both argv/PID/return-code pairs, commands, both complete streams and four product/test hashes. Those hashes match current files. Recorded check, not rerun: `python -m unittest tests.test_c413_ordinary_walk_p333` — 1 OK4.677s; assignment records commit `c2818a9e9d`. This review ran no test, build, game, debugger, input or capture.

This is calculated PORT_ONLY terminal behavior. No native actor admission, movement, timing, audio, RNG, captured/graphical parity or physical input was observed. Optimization UNMEASURED; no user action.

## First unmet predicate

**The required refusal/dialogue state join is absent.** The test sends one wrong script and one wrong-area command, but retains no pre/post-refusal `inspect` projections and no wrong-entry, ambiguous-source, blocked-footprint or Restart evidence. Its accepted stream has only one `inspect`, after the first close; there is no initial, pre-travel, post-travel/pre-walk, post-walk/pre-open or final-close projection. Therefore unrelated declared-state preservation and the complete before/after acceptance contract are not observed, even though static ordering supports pre-install refusal.

## Remaining acceptance gaps and corrections

- `tests/test_c413_ordinary_walk_p333.py:15–19,35–51` hardcodes command ordinals and expected page/reply literals. It does not parse emitted `Choices` lines or close records. Manifest `observed.entry/walk_steps/pages/replies/effect/source_identity` are test literals (`:69–74`), not parsed child observations; the full stdout independently supports the narrower facts above.
- The relation assertion is `count(...) >= 2` (`:49`), not exactly one on the final close. Two total records are correct because reply4649 runs after both closes; “exactly one relation” is supportable per close only.
- The new admission checks duplicate part of `exact_l31_l33_handoff`; they do not call its packaged trigger-domain/source-point validation (`replay/travel.py:409–446`). The plan's shared-validator requirement remains unmet. No new pathfinder was added.
- The manifest omits structured state pairs, walker start/end fields, resource/stream hashes and a complete product hash set. Evidence2454 and the immutable finish body remain unchanged; their “joins both children, refusals, commands, streams and hashes” wording is narrowed to the fields actually present.
- R1's default-RL_5 miss is repaired. R1's archive, revision receipt and report2453 remain historical and unchanged.

## Operational finding and distinct successor

C407–C412 fragmented one source-consumer proof across six cycles; C413 r1→r2 then spent another interval on the same artifact tail. Close at the useful earned playable behavior and park its remaining proof tail. Do not rename that tail as C414.

**RE-C414 r1/G5/N3** adds new behavior: persist the closed L3_3/P333 state and resume it without automatic page/effect publication. Current walker Save accepts only named commander/journey/companion/farewell contexts (`replay/placed_terminal.py:3421–3450,1460–1501`), and `placed_checkpoint.py` has no P333/L3_3 profile. Schema28 is the next unused number.

1. **2455 — exact schema28 codec/writer.** Bind the closed identity `l3_3`, target `(173,152)`, `area_key=L3_1`, seed12345, exact incoming entry and slot3 source identity; observed committed map `shantazhist_povtor=3.0/result=0.0`; exact current-owner population (the recorded P333 path is owner-free unless an item consumer earns one), script owners, requests, party/policy/Diary; exact walker `(2010,1318)`, declared origin and 12px lattice; packaged session/evaluation/resource pins. Refuse open-page, wrong-context and malformed state; never fabricate an owner. Reuse atomic write/staged install patterns; leave every existing schema unchanged.
2. **2456 — ordinary held/fresh readers and continuation.** Earn the state through the real C413 child, Save, alter live state, held-Load, then use a distinct fresh argv reader. Restore page-free at the exact walked XY with no automatic close/effect. Deliberately reopen4648 and choose the emitted4649 ordinal once; prove one relation record and no duplicate owner/request/progression mutation. Wrong identity/entry/source/owner/position documents must refuse with complete live-state/file preservation and valid retry.
3. **2457 — reached defect only, otherwise early review.** Repair only a defect reached by those ordinary consumers and rerun directly affected checkpoint/terminal/dialogue checks. Do not manufacture a third start or reopen C413's refusal artifact.

Acceptance is ordinary-terminal PORT_ONLY only. No production Tk writer, OS pointer, foreground/capture, native parity, open-page Save, generalized world save, persistent tribe-state model, new route planner, P55/Vega/Konal, quest/Diary installation, commerce, combat or optimization claim. C407/C411/C412/C413 proof tails and native parity stay parked. No user action.

## Default handoff and reporting

Keep `Iteration:2454`, mode, STOP, owner, roles, searchable STATE, both immutable finish bodies and all C413 archives. Record **RE-C413 final r2 CLOSED PARTIAL at2/10 (PORT_ONLY)**: exact L3_1 context/entry refusal and the ordinary 91-step P333 page1283→544→close/reopen4648→reply4649 lifecycle are retained. First missing predicate: no complete refusal/dialogue before/after declared-state join; hardcoded observed fields, missing blocked/Restart controls and bypassed shared source-domain validation prevent COMPLETED.

Independently verify the specialist bridge receipt/result and bind its run ID. Run `python tools/re_workflow.py verify-transition --receipt reviews/transitions/RE-C413-to-RE-C414.json`, align factual STATE/NEXT without rewriting owner files, then `activate`. Dispatch and acknowledge one C413 reporter from `reviews/archive/RE-C413/reporter-inputs.json` with a fresh parent-clock `recorded_utc` before begin2455. Preserve starts/reports2453–2454; the eight unused C413 ceiling starts do not transfer. Sole Current NEXT after verified transition and acknowledged reporting: **RE-C414 r1/G5/N3 — next2455, review by2457: add exact schema28 closed L3_3/P333 persistence and prove ordinary held/fresh page-free restore plus deliberate no-duplicate continuation. PORT_ONLY.**
