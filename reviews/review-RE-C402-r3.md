# RE-C402 r3 review — close PARTIAL; integrate the reached L3_3 scene into play

**CLOSED PARTIAL (PORT_ONLY).** Cycle baseline 2428; final review baseline 2430, r3 N=1. Three canonical partial starts/reports 2429–2431 count (3/10); final interval 2431 (1/1). No failed, interrupted or unfinished starts. R1/r2 remain superseded, not separate closes. The seven unused ceiling starts do not transfer.

## What plays now

The production Tk test under mocked mainloop earns `podstrekatel_povtor=3.0`, returns from L3_2 to movable L3_1 at `L3_1_e_L3_2 (194,64,3)`, invokes the same onward widget, refuses on the injected L3_3 SEF `OSError`, retries that widget and installs a distinct movable L3_3 Player at `L3_3_e_L3_1 (157,38,5)`. The installed context and one legal `Player.step` are observed; committed `3.0` survives and evaluated `4.0` is not committed (`tests/test_c395_destination_context.py:53–210`; `replay/travel.py:406–446`; `replay/input_play.py:4597–4780`). This is a useful bounded port passage, not native trigger dispatch, landing, actor identity or graphical parity.

## First unmet predicate

No action-scoped consumed-byte trace joins the onward widget to the trigger resource, destination LVL, lightmap, earlier SEF population read and mandatory entry read, with a live refusal/retry frame pair.

- `failing_l33_sef` intercepts **every** matching `Pak.read` while patched (`tests/test_c395_destination_context.py:176–187`). The population consumer reads the same member before `travel.entry_point`; its exception handling can swallow that first failure (`replay/travel.py:190–197`; `replay/scene_render.py` population path). The test does not count consumers or prove the earlier read returned normally. Narrowing the key isolated the member, not the entry-reader attempt.
- `travel_reads` still hashes two extra reads after staging (`replay/travel.py:436–441`) and is published only after adoption (`replay/input_play.py:4676–4688`). It contains no lightmap or entry-SEF digest and does not identify bytes actually returned to the consumers.
- The refusal assertions use cached install controls and observer count, not an immediate live scene/entry/frame sample (`tests/test_c395_destination_context.py:173–195`). The generic product catch echoes the exception text (`replay/input_play.py:4658–4664`); it does not originate the exact edge/member diagnostic. No title/status/rendered-frame assertion is present. `evidence/product-iteration-2431.json` explicitly retains the missing separate rendered-frame comparison.

Three starts have narrowed the same proof tail without closing it. Close C402 honestly rather than spend another interval repeating provenance work. Do not make that unmet tail a prerequisite for using the reached L3_3 scene. Iteration2431 records C395 1 OK/20.587s, C400 OS child 1 OK/30.182s and validator 0 over 2760; no checks rerun in review. Commit `9ac5055693`. Optimization UNMEASURED. Native T38 provider `+0x08`, controlled Client Player, C400/C401 proof tails and native/captured/graphical parity remain parked.

## Successor and default handoff

RE-C403 r1/G2/N3 integrates the reached destination into play: from the actual `L3_3_e_L3_1` Player, follow a bounded packaged walkability path to the already pinned `l3_1.p333_shantagist1` placement at `(173,152)`, open its authored page through the production control, choose reply4649 and observe exactly one tribe-relation close. Reuse `walk_admission._search_path/_goal` and the existing C147 anchors; no teleport, chosen start coordinates, new general pathfinder or native claim. Baseline/review baseline 2431; next 2432; review by 2434.

Default verifies the specialist receipt/result and binds the run ID; verifies `reviews/transitions/RE-C402-to-RE-C403.json`, aligns STATE/NEXT and activates. Dispatch and acknowledge one C402 reporter using `reviews/archive/RE-C402/reporter-inputs.json` and a fresh parent-clock `recorded_utc` before begin2432. Keep `Iteration: 2431`, mode/STOP/owner/roles, searchable STATE and all three immutable partial finish bodies. Record C402 CLOSED PARTIAL at 3/10, `acceptance_met:false`, `project_complete:false`. Sole Current NEXT after reporting: **RE-C403 r1/G2/N3 (baseline/review baseline2431; next2432, review by2434): walk from the actual L3_3 entry to P333, open the authored page and consume reply4649 through the production viewer. PORT_ONLY.**
