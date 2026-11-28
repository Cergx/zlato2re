# RE-C371 r2 interval review — EXTEND BUDGET, cycle remains open (PORT_ONLY)

**Decision: `extend_budget` → RE-C371 r3/G5/N2.** Keep cycle RE-C371 and baseline 2304. All six canonical starts/reports 2305–2310 remain `partial` and count (6/10; interval 2309–2310 is 2/2). None failed, interrupted or remains unfinished. Review baseline becomes 2310; N2 permits starts 2311–2312, leaving two ceiling starts after that interval. No cycle closure, REPORTS reset, activation or reporter is authorized.

## Actual behavior and limits

- `replay/kotar_terminal.py::main` handles `--native-save` by calling `read_native_l1_3_state`, printing a validation-only result and returning. It never constructs `KotarTerminalSession`; no native-derived page, owner or script state reaches the ordinary consumer.
- The path validates the pinned fixture's BT_SCRN/L1_3 identity, three declared variables, wallet and `Kotar_povtor == 1.0`, and names omissions. Focused tests cover truncation, provenance mismatch, a missing required variable and valid retry. Parent-recorded results are 55 affected tests OK in 52.736 s at 2309 and 50 OK in 52.831 s at 2310; this review did not rerun them.
- Pinned 2005 remains reader-proven static input: L1_3, current LIFE 21, wallet `812×1000 + 1019×1`, 878 variables. It is not an earned Save/reload pair. No playable native-fixture session, native round trip, graphical proof, native parity or optimization measurement exists.
- **Correction required before publication:** `Kotar_povtor == 1.0` is the `closed_initial` boundary in `kotar_checkpoint.prepare_live_fields` and `_kotar_checkpoint_ready`; `closed_repeat` requires 2.0. The current validator's `closed_repeat` label for 1.0 is wrong. `_calculated_retained_kotar_repeat` additionally requires `L1_Svetlograd_s1_MainQuest == 1.0`, but that variable is absent from `_NATIVE_L1_3_VARIABLES`; current validation does not prove the repeat's full prerequisite set.
- `save_reader.load_hero_wallet` proves only kind/reference/signed amount. `CurrentItem` also carries flags/stack limit and `CurrentInventory` carries world level/RNG. Those native fields are not restored by this reader. Do not silently substitute zero or fresh calculated values; use an explicit partial-native projection with unavailable fields, or refuse before publication.

## Operational finding and next interval

R2 again stopped at validation instead of the declared playable consumer. Another parser-only, refusal-only, report-only or desktop-gate start is not useful. Two foreground failures are recorded (2306 and 2310); the next interval is window-free and must not re-probe the desktop. User assistance is not required.

R3 completes the same outcome with one implementation start and one actual-consumer start:

1. **2311 — publish a real native-fixture session.** Correct the phase mapping; enumerate every variable read by the admitted repeat/close path, including `L1_Svetlograd_s1_MainQuest`; validate exact supported values. Build an atomic, explicitly partial native-wallet owner projection through the existing technical-name/item path, preserving kind/reference/signed amount and bracelet/money counts. Unknown RNG/world/item metadata must stay unavailable and block operations that require them, including calculated checkpoint save. Prepare the closed delivery/presentation and source-backed repeat candidate before publishing any session. No-native-save fresh/checkpoint paths remain unchanged.
2. **2312 — prove the ordinary consumer.** In a distinct foreground-free process, start from pinned 2005 at `closed_initial`, inspect the saved wallet, explicitly open the retained repeat, select its sole source-backed reply, and close at `closed_repeat` with `Kotar_povtor == 2.0`, no duplicate grant and no wallet drift. Prove fixture/configured-input bytes remain unchanged and no checkpoint is written. Retain malformed/foreign/truncated/provenance/missing-or-wrong-required-variable/unresolved-wallet refusals followed by a valid retry, plus directly affected calculated-path regressions.

An accepted startup must print its native-fixture-derived PORT_ONLY boundary and name LIFE, actor position, native clock, dialogue page, RNG/world state, unlisted variables and other unsaved metadata as omissions. A calculated session clock or local quest buffer may be used only as visibly labelled PORT_ONLY scaffolding, never as restored native state.

## Acceptance and boundaries

- The new path must produce a usable closed-initial session and one authored repeat continuation, not a validation banner. Invalid input must fail before session publication.
- Native Save/reload remains `false`; no native runtime or Tk/desktop work is authorized in r3. Fixture integration cannot establish native parity or satisfy the original native round-trip criterion. At the next review, close honestly as partial if that criterion remains unmet, or use only a concrete newly supported route—not another gate-only start.
- No native whole-world restore, new checkpoint schema, generic persistence, installed quest/Diary, commerce, Commander-close parity, Vega or optimization claim. Early review remains limited to achieved outcome, material invalidation, protected-file necessity, repeated equivalent failure with no useful alternative, or immediate safety stop.

## Default handoff

Keep `Iteration: 2310`, mode, STOP, ownership, role mappings, all six starts/reports and searchable STATE history. Record **RE-C371 r2 interval complete; r3 extend_budget, 6/10 preserved, N2**: validation-only native admission accepted; phase label and repeat-prerequisite gaps identified; playable native-fixture consumer and native round trip remain open. Do not rewrite immutable report/evidence prose.

After independently verifying the strategist bridge and binding its run ID, run `verify-revision` with `reviews/transitions/RE-C371-r2-to-r3.json`, align STATE, then `revise`. Do not use `activate`, reset REPORTS or dispatch a reporter. Sole NEXT: **RE-C371 r3/G5/N2 — next 2311, review by 2312: publish a real native-fixture L1_3 closed-initial terminal session with corrected phase/required variables and an explicit wallet projection; then prove the authored repeat in a distinct window-free process. Native Save/reload remains unmet; PORT_ONLY.** Recheck live STOP/owner/workflow gates before beginning 2311.
