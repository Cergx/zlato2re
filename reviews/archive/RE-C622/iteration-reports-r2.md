<!-- re-reports {"cycle_id":"RE-C622","revision":2,"review_baseline":2824,"N":4} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2819, "iteration_id": "Iteration2819", "cycle_id": "RE-C622", "started_utc": "2026-12-21T06:27:31.500791+00:00"} -->

<!-- re-report {"iteration": 2819, "iteration_id": "Iteration2819", "cycle_id": "RE-C622", "outcome": "completed", "body_sha256": "12a1ae0e02b0e4799fb0349d7a871d0e866265bac5e44f64cb7f41deb141a283"} -->
## Iteration2819 (RE-C622 r1/G3): runtime capture pre-registered

- Contract from the 2814 listing: at FUN_14007fb0 entry ECX = the sheet object,
  [ESP] = cached base value, [ESP+4] = modifier id.
- Pre-registered capture (runs/re-2819/preregistration.json): id, base value,
  sheet +0x2c/+0x30/+0x3c, +0x44 array, +0x48 count, +0x4c mask, up to 32 records
  of stride 0x14; saves L20 (base slot1), L4 (re-2801), L19 (re-2808); id filter
  {7, 8, 11}; expected reads recorded (if +0x2c is the level the three saves
  differ by exactly those values).
- Known traps: single-use attach (guest may die after detach), hot point (filter
  and hit cap), never terminate the observer.
- No load, no attach, no port change.
- evidence/rl5-c622-capture-preregistration-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2820, "iteration_id": "Iteration2820", "cycle_id": "RE-C622", "started_utc": "2026-12-21T06:28:28.172048+00:00"} -->

<!-- re-report {"iteration": 2820, "iteration_id": "Iteration2820", "cycle_id": "RE-C622", "outcome": "completed", "body_sha256": "5cb4ca919236d29a2ac3245bd401bdd448b0ed625595eaf8424fda08cac7003b"} -->
## Iteration2820 (RE-C622 r1/G3): custom-point observer built

- runs/re-2820/ObservePump.cs patched from runs/verify-0x100-live/Observe.cs:
  PumpAddr armed from the first points-file line, INSTALL arm uses it in short
  mode, a PUMP hit branch dumps id [ESP+8], base [ESP+4], ECX and the sheet
  object's +0x2c/+0x30/+0x3c/+0x44/+0x48/+0x4c plus up to 32 stride-0x14 records,
  and a PUMP_RET branch after the one-byte step-over (entry: PUSH EBP).
- Built: runs/re-2820/ObservePump.exe (51.0K, csc x86).
- Points line for the entry: 14007fb0 558BEC6AFF68.
- Correction recorded: at the callee entry [ESP] is the return address, the base
  float is at [ESP+4] and the id at [ESP+8] (the 2819 pre-registration superseded).
- No load, no attach, no port change.
- evidence/rl5-c622-observer-built-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2821, "iteration_id": "Iteration2821", "cycle_id": "RE-C622", "started_utc": "2026-12-21T06:31:15.768306+00:00"} -->

<!-- re-report {"iteration": 2821, "iteration_id": "Iteration2821", "cycle_id": "RE-C622", "outcome": "completed", "body_sha256": "691e0ec518912a703350fce730a34b27a9afd73047150de659973876561bb2d7"} -->
## Iteration2821 (RE-C622 r1/G3): first runtime capture at the manager entry

- Built the point (runs/re-2821/points.txt) and attached runs/re-2820/ObservePump.exe
  to base slot1 with the sheet open: 4832 PUMP hits, clean DETACHED/END.
- Per hit: sheet object +0x2c = 20 (the hero level at L20 [direct read]),
  +0x30 = 57 (uninterpreted), +0x3c = 1.0f, count 30 records, records shaped
  id:amount:flags:window:extra (e.g. 7:2:65:0:0, 9:2:65:0:0, 28:-10:65:0:-1).
- Base value = the requested stat's sheet dword (strength 8.0 for id 6,
  constitution 11.0 for id 7).
- First attach aborted on the stock calculator check (patched to skip for the
  custom point); that guest died afterwards (single-use hazard). Second launch:
  clean capture, guest died after detach as recorded.
- Next: the L4 and L19 captures and the record join. No port change.
- evidence/rl5-c622-first-runtime-capture-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2822, "iteration_id": "Iteration2822", "cycle_id": "RE-C622", "started_utc": "2026-12-21T06:44:20.639445+00:00"} -->

<!-- re-report {"iteration": 2822, "iteration_id": "Iteration2822", "cycle_id": "RE-C622", "outcome": "completed", "body_sha256": "3084f48ac923fd4dc9a35bf405b7cd84e99b2dd781339e95ba0513eb862c4394"} -->
## Iteration2822 (RE-C622 r1/G3): L4 capture refutes the level reading

- Loaded runs/re-2801-crafted-level4.sav from slot8 (preview clock verified) and
  captured at the manager entry (4670 PUMP hits).
- L4: +0x2c = 21, +0x30 = 20, +0x3c ~0.9f (L20 was 20/57/1.0f): clock/phase state,
  NOT the level - the 2821 reading of +0x2c as the level is REFUTED.
- Record count 20 at L4 vs 30 at L20; the L4 list lacks exactly the id 7/8/9/10
  rows (the gated items' effects) and shares the rest.
- Conclusion: the level-dependent exclusion happens at list POPULATION (the
  appender), per item. The appender is still unlocated.
- The observer dir was reused so the L20 raw log was overwritten (values kept in
  the 2821 evidence); guest died after detach as recorded; runtime reset.
- No port change.
- evidence/rl5-c622-l4-capture-refutes-level-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2823, "iteration_id": "Iteration2823", "cycle_id": "RE-C622", "started_utc": "2026-12-21T06:51:53.245415+00:00"} -->

<!-- re-report {"iteration": 2823, "iteration_id": "Iteration2823", "cycle_id": "RE-C622", "outcome": "completed", "body_sha256": "887c687fa39e1326d67e976bfa00650cc29d7da9a915456f16bef8f42b92f761"} -->
## Iteration2823 (RE-C622 r1/G3): L19 capture - the population reproduces the thresholds

- Loaded runs/re-2808-crafted-L19.sav from slot8 (preview clock verified); fresh
  observer dir (no reuse); 4621 PUMP hits.
- L19 record list (count 20) contains 7:2, 8:1 (ref 6) and 11:2 (ref 76) but not
  9:2 (297). With L4 (all four absent) and L20 (count 30, 9:2 present) the
  inferred per-record thresholds are reproduced directly in the list population.
- +0x2c/+0x30/+0x3c = 21/20/~0.9 at both L4 and L19 (same save clock) vs
  20/57/1.0 at L20 - the operands follow the clock, not the level.
- Entries beyond the live count read stale array data.
- The appender stays unlocated; no port change.
- evidence/rl5-c622-l19-capture-population-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2824, "iteration_id": "Iteration2824", "cycle_id": "RE-C622", "started_utc": "2026-12-21T06:59:16.035505+00:00"} -->

<!-- re-report {"iteration": 2824, "iteration_id": "Iteration2824", "cycle_id": "RE-C622", "outcome": "completed", "body_sha256": "f0d45d513f2a4e0d7d476462f04f0c567fc7a4e0ce0bf4ffbab1153e63c2c07b"} -->
## Iteration2824 (RE-C622 r1/G3): the record join

- runs/re-2824/join.py joins the L19 captured list against the save's worn and
  backpack item rows (saved rows; template rows for kinds 15/17).
- Result after fixing a sign error (captured dwords are unsigned): 13
  worn-explained, 4 both (same id:amount on worn and bag items), 1 real-but-
  neither (15:50 = ref 76's template row dropped by the port's (flags & 63) == 1
  filter), 2 stale entries. No captured record is uniquely explained by a
  backpack item at L19.
- The exclusion mechanism and the appender stay unlocated; the 15:50 divergence
  changes no sheet value. No port change.
- evidence/rl5-c622-record-join-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2825, "iteration_id": "Iteration2825", "cycle_id": "RE-C622", "started_utc": "2026-12-21T07:04:54.367478+00:00"} -->

<!-- re-report {"iteration": 2825, "iteration_id": "Iteration2825", "cycle_id": "RE-C622", "outcome": "completed", "body_sha256": "8a11ae95706832ca523ca3d61c96386e4b7df73b7131a02575654051ac030a6a"} -->
## Iteration2825 (RE-C622 r2/G3): writer-watch mode built

- runs/re-2820/ObservePump.cs extended: PUMP_WATCH_FIELD env, at the first entry
  hit bind watchAddr = ECX + field, note PUMPWATCH_BOUND, re-arm slot 1 as a
  dword write watchpoint, dump the writer PC and new value as PUMPWRITE; the
  mask-watch actor identity check applies only when watchActor != 0.
- Rebuilt runs/re-2820/ObservePump.exe (52736 bytes).
- Pre-registered (runs/re-2825/preregistration.json): field +0x48 first; a write
  to the watched dword must produce a PUMPWRITE line (positive control); no
  line in the window is a completed-negative writer-watch.
- No game run in this iteration; the live control follows.
- evidence/rl5-c622-writer-watch-built-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2826, "iteration_id": "Iteration2826", "cycle_id": "RE-C622", "started_utc": "2026-12-21T07:05:45.379662+00:00"} -->

<!-- re-report {"iteration": 2826, "iteration_id": "Iteration2826", "cycle_id": "RE-C622", "outcome": "completed", "body_sha256": "b464cca93be4444ec3758e7abffbb8a3854dcd0f5047ad27136c04ab25e53f5c"} -->
## Iteration2826 (RE-C622 r2/G3): writer-watch control FAILED (not a negative)

- L4 load with PUMP_WATCH_FIELD=72: 4517 PUMP hits, one MASKWATCH_BOUND, zero
  PUMPWATCH_BOUND, zero PUMPWRITE.
- Cause: the stock mask-watch bound watchAddr (actor+0xf54) before the first
  entry hit, so the pump-field bind guarded by watchAddr==0 never ran. Nothing
  can be said about writers of the record count.
- Fix: bind whenever watchAddr != obj+WatchField; observer rebuilt (52736 bytes).
- Guest died after detach (known hazard); runtime reset by the runner.
- evidence/rl5-c622-writer-watch-control-failed-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2827, "iteration_id": "Iteration2827", "cycle_id": "RE-C622", "started_utc": "2026-12-21T07:12:46.910934+00:00"} -->

<!-- re-report {"iteration": 2827, "iteration_id": "Iteration2827", "cycle_id": "RE-C622", "outcome": "completed", "body_sha256": "8903d22b3388aa55959d078de513b6612366190f9d3fbd13aa79ca5c75115a11"} -->
## Iteration2827 (RE-C622 r2/G3): writer-watch completed-negative on +0x48

- Fixed-bind rerun on L4: PUMPWATCH_BOUND at 66965552 and the ARM line shows slot 1
  armed as a 4-byte write watch (dr7 0xD00014) - the watchpoint state is correct.
- No PUMPWRITE line in the eight-second sheet window: the record count is not
  written while the sheet is displayed; the population happens at load or outside
  the attach window.
- The writer is not identified. To catch a load-time population the observer
  must attach before the load - the next bounded step.
- No port change.
- evidence/rl5-c622-writer-watch-completed-negative-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2828, "iteration_id": "Iteration2828", "cycle_id": "RE-C622", "started_utc": "2026-12-21T07:20:05.651942+00:00"} -->

<!-- re-report {"iteration": 2828, "iteration_id": "Iteration2828", "cycle_id": "RE-C622", "outcome": "completed", "body_sha256": "36aad16e5bfefda5b91abe66b09443819c3e4bd26dc117a27c1bdfd405f9c2cb"} -->
## Iteration2828 (RE-C622 r2/G3): in-process mutation attempt - inconclusive

- Attached the observer in the background with PUMP_WATCH_FIELD=72 (watch bound at
  67162160), then performed the documented held drag onto the empty lower worn
  cell on the L4 load.
- The drag was accepted by the input path but the inventory frame is unchanged
  (no equip, attributes identical) and no PUMPWRITE followed - the count never
  changed, so nothing new is known about the writer (paired/cursed items refuse
  removal per the drag skill).
- The writer stays unidentified; the r2 review is due after this start. No port
  change.
- evidence/rl5-c622-writer-watch-drag-inconclusive-20261221.json.
<!-- /re-report -->
