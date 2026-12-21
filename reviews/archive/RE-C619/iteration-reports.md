<!-- re-reports {"cycle_id":"RE-C619","revision":3,"review_baseline":2804,"N":4} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2799, "iteration_id": "Iteration2799", "cycle_id": "RE-C619", "started_utc": "2026-12-21T04:42:39.808022+00:00"} -->

<!-- re-report {"iteration": 2799, "iteration_id": "Iteration2799", "cycle_id": "RE-C619", "outcome": "completed", "body_sha256": "46229c624938bb624c70351ed613494fc13e2f04eb3ec24ac6d7eadaf04aab51"} -->
## Iteration2799 (RE-C619 r1/G3): offline population census and pre-registration

- 24 saves scanned (base slots, skirmish fixtures, retained resaves); one
  truncated trade copy excluded (world overruns file). Backpack populations:
  con failing 11 (5 informative), con passing 14 (4), dex failing 3 (0),
  dex passing 2 (0), attention failing 2 (0), other/no-req 1525 (165).
- Leg (a) passing backpack wearable: DECIDED by retained data (base slot1 has
  124 passing records with 10 informative rows; its native sheet equals
  worn-only).
- Leg (b) failing non-constitution record: NOT OBSERVABLE (all dex/att records
  are sheet-vacuous; no template rows for their kinds).
- Leg (c) multiple failing records: LIVE - runs/re-2788-resave-con1.sav has
  three failing con records; pre-registered: fitted reading predicts
  (8, 5, 20, 14, 9, 9, 11) with 297/381 gated and 265 kept; no-gate reading
  predicts intelligence 11, dexterity 22.
- Next start: one native load of that save, sheet before any save.
- evidence/rl5-c619-backpack-population-census-20261221.json,
  runs/re-2799/preregistration.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2800, "iteration_id": "Iteration2800", "cycle_id": "RE-C619", "started_utc": "2026-12-21T04:46:29.932829+00:00"} -->

<!-- re-report {"iteration": 2800, "iteration_id": "Iteration2800", "cycle_id": "RE-C619", "outcome": "completed", "body_sha256": "7968fbab501d65b866007505b6f57f58bcc0a9f223e97f651ed7588948d0db7f"} -->
## Iteration2800 (RE-C619 r1/G3): one native load of the multi-fail save

- Loaded runs/re-2788-resave-con1.sav from slot8 (picker page II row 2, preview
  clock 21:14 11.09.1125 = the file's clock, area RL_5); sheet captured before any
  save: strength 8, constitution 3, dexterity 20, attention 14, wisdom 9,
  intelligence 9, luck 11.
- Pre-registered fitted reading (constitution 5, 265 kept) REFUTED; no-gate reading
  (intelligence 11, dexterity 22) REFUTED; worn-only matches but is refuted by the
  2797 probe. Fitting reading: failing backpack records are also subject to the
  sheet-effect gate (own con word + level//4), regardless of class.
- Correction: effect_source_mods(..., level) with _con_word; load_hero_effect_mods
  passes the level. Port now: multi-fail (8, 3, 20, 14, 9, 9, 11) = native;
  control resave int 11 / con 12; base unchanged.
- Targeted battery 116 tests OK; runtime reset verified (baseline_hashes_match
  true, runner exit 0).
- Open: additivity of two failing records that both pass the gate is unmeasured.
- evidence/rl5-c619-multi-fail-gate-native-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2801, "iteration_id": "Iteration2801", "cycle_id": "RE-C619", "started_utc": "2026-12-21T04:56:34.337276+00:00"} -->

<!-- re-report {"iteration": 2801, "iteration_id": "Iteration2801", "cycle_id": "RE-C619", "outcome": "completed", "body_sha256": "bf194db5b6afe56dcede616e193fcf58256e512abe0bf496189688c7a303273e"} -->
## Iteration2801 (RE-C619 r1/G3): additivity leg - refuted, gate model contradicted

- Crafted runs/re-2801-crafted-level4.sav (con 8, xp 900 = level 4) so 297 and 381
  both fail their group requirement and pass the gate arithmetic; pre-registered
  four readings (runs/re-2801/preregistration.json), loaded from slot8 after
  verifying the preview clock, sheet captured before any save.
- Native sheet: Сила 8, Телосложение 8, Ловкость 20, Внимание 13, Мудрость 7,
  Интеллект 9, Удача 11. Additive reading REFUTED; single-record readings
  REFUTED; worn-only matches for con/dex/int but is refuted by the 2797 probe.
- Gate with level//4 CONTRADICTED: 297's 7 + 1 <= displayed 10 yet excluded. A
  level-independent 12 fits all three native points but is an inference.
- New open signal: attention 13 / wisdom 7 below the port's worn-only 14 / 9 -
  worn effects 8 and 11 did not apply at this level; no current rule explains it.
- No port change in this iteration: no rule is validated across the points.
- evidence/rl5-c619-additivity-leg-refuted-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2802, "iteration_id": "Iteration2802", "cycle_id": "RE-C619", "started_utc": "2026-12-21T05:08:25.324329+00:00"} -->

<!-- re-report {"iteration": 2802, "iteration_id": "Iteration2802", "cycle_id": "RE-C619", "outcome": "completed", "body_sha256": "a5838ef7fc5e9255ca52e8b54310972419031b3eac88356637114d3b1dfee77d"} -->
## Iteration2802 (RE-C619 r2/G3): offline gate binding and L1 pre-registration

- Tabulated every record-level native point: bag 297 applied at 2796/2797,
  265/297/381 not at 2800, 297/381 not at 2801; worn 6/76 applied at level 20,
  not at 2801 level 4.
- Bag side: word+level//4 REFUTED (2801); group need REFUTED (297 at 2796);
  word+5, displayed>=12 and need-level//4 all fit.
- Worn side: every con-word candidate REFUTED - ref 76 (word 3) applied at
  displayed 10 at level 20 and not at displayed 10 at level 4; ref 6 (word 13)
  applied at displayed 12. A level-scoped mechanism is indicated but is refuted
  on the bag side; its threshold is unbounded between 5 and 20.
- Crafted runs/re-2802-crafted-L1.sav (con 11, level 4) and pre-registered its
  four expected tuples (runs/re-2802/preregistration.json) to separate the bag
  gate and the worn level question in one load.
- evidence/rl5-c619-gate-binding-offline-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2803, "iteration_id": "Iteration2803", "cycle_id": "RE-C619", "started_utc": "2026-12-21T05:11:19.716579+00:00"} -->

<!-- re-report {"iteration": 2803, "iteration_id": "Iteration2803", "cycle_id": "RE-C619", "outcome": "completed", "body_sha256": "5018cf432c5e006407d9e3875ef9f2d587918cb50c185ca2ba1ddabce94ef509"} -->
## Iteration2803 (RE-C619 r2/G3): the L1 separating native load

- Loaded runs/re-2802-crafted-L1.sav from slot8 (page II row 2, preview clock
  21:14 11.09.1125); sheet before any save: Сила 8, Телосложение 11, Ловкость 20,
  Внимание 13, Мудрость 7, Интеллект 9, Удача 11.
- Exactly the pre-registered "worn excluded, word+5 or displayed>=12" tuple.
  need-level//4 REFUTED (381: dex 22 predicted, 20 read); worn-applied readings
  REFUTED (con 13, att 14, wis 9 predicted).
- Worn 6/76 excluded again at level 4 (second level-4 point): the level-scoped
  mechanism repeats; its threshold remains between 5 and 20.
- Bag gate narrowed to word+5 vs displayed>=12 (indistinguishable so far).
- Port unchanged: no bag candidate is discriminated and the worn mechanism is
  unbound (as the r1 review directed).
- evidence/rl5-c619-l1-native-load-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2804, "iteration_id": "Iteration2804", "cycle_id": "RE-C619", "started_utc": "2026-12-21T05:17:56.962355+00:00"} -->

<!-- re-report {"iteration": 2804, "iteration_id": "Iteration2804", "cycle_id": "RE-C619", "outcome": "completed", "body_sha256": "1a7f2aa2e10dd96895a219b25cd10e4c7212beea6945b1cf06f89e74682ac853"} -->
## Iteration2804 (RE-C619 r2/G3): the level-10 split load

- Loaded runs/re-2804-crafted-L10.sav (con 10, level 10) from slot8 (page II row 2,
  preview clock verified); sheet before any save: Сила 8, Телосложение 12,
  Ловкость 20, Внимание 14, Мудрость 7, Интеллект 9, Удача 11.
- Ref 6 (saved rows con+2, attention+1) applied; ref 76 (template wisdom+2) did not;
  bag record 297 did not at displayed 12. At level 20 and displayed 12 all three
  contributed (2796 control, port pixel-matched).
- Both pre-registered single-threshold readings REFUTED: a single level threshold
  cannot explain the split. Per-record gating (per-item level requirements) is the
  indicated shape, but no such field is exposed by the parsed item stats.
- No port change; the mechanism is unbound. The r2 review is due (four starts
  since 2801).
- evidence/rl5-c619-l10-split-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2805, "iteration_id": "Iteration2805", "cycle_id": "RE-C619", "started_utc": "2026-12-21T05:27:41.361584+00:00"} -->

<!-- re-report {"iteration": 2805, "iteration_id": "Iteration2805", "cycle_id": "RE-C619", "outcome": "completed", "body_sha256": "471793dc0bd2966fcc5e7666de38f05fab90ff0865c54e046f7a23fbcf8b3a76"} -->
## Iteration2805 (RE-C619 r3/G3): raw-record field hunt - negative; L15 pre-registered

- Field hunt (runs/re-2805/field_hunt.py) over the raw 0xc0 records of refs
  6/76/265/297/381: no dword position brackets the observed thresholds
  (6 in [5,10], 76 and 297 in [11,20]). Negative within the tested scope only
  (dword-aligned small ints in the fixed record part; sub-dword and template-side
  fields untested).
- Separator enumeration (level-20 zone): no informative record has word+5 != 12
  with a failing setting - word+5 and displayed>=12 stay indistinguishable.
- r3 fallback pre-registered: runs/re-2805-crafted-L15.sav (con 10, level 15) with
  four expected tuples narrowing req(76)/req(297) to [11,15] or [16,20]
  (runs/re-2805/preregistration.json).
- evidence/rl5-c619-field-hunt-negative-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2806, "iteration_id": "Iteration2806", "cycle_id": "RE-C619", "started_utc": "2026-12-21T05:28:47.723416+00:00"} -->

<!-- re-report {"iteration": 2806, "iteration_id": "Iteration2806", "cycle_id": "RE-C619", "outcome": "completed", "body_sha256": "ffd5e81432d74987792840263b68913683d02ba3f3c8525f179f0dd3808892ab"} -->
## Iteration2806 (RE-C619 r3/G3): the level-15 narrowing load

- Loaded runs/re-2805-crafted-L15.sav (con 10, level 15) from slot8 (page II
  row 2, preview clock verified); sheet before any save: Сила 8, Телосложение 12,
  Ловкость 20, Внимание 14, Мудрость 7, Интеллект 9, Удача 11.
- Exactly the pre-registered "both thresholds > 15" tuple: ref 6 applied,
  refs 76 and 297 did not.
- Brackets now: req(6) in [5, 10]; req(76), req(297) in [16, 20].
- No port change; the mechanism stays unbound. The r3 review is due after 2808.
- evidence/rl5-c619-l15-native-load-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2807, "iteration_id": "Iteration2807", "cycle_id": "RE-C619", "started_utc": "2026-12-21T05:34:14.313330+00:00"} -->

<!-- re-report {"iteration": 2807, "iteration_id": "Iteration2807", "cycle_id": "RE-C619", "outcome": "completed", "body_sha256": "66fae46817248d78419f78c45874f98cdcc56c0853bc65a7af6a48ea94d5108f"} -->
## Iteration2807 (RE-C619 r3/G3): the level-18 load

- Loaded runs/re-2807-crafted-L18.sav (con 10, level 18) from slot8 (page II
  row 2, preview clock verified); sheet before any save: Сила 8, Телосложение 12,
  Ловкость 20, Внимание 14, Мудрость 7, Интеллект 9, Удача 11.
- Exactly the pre-registered "both thresholds > 18" tuple: 6 applied,
  76 and 297 did not.
- Brackets: req(6) in [5, 10]; req(76), req(297) in [19, 20].
- No port change. The r3 review is due after 2808.
- evidence/rl5-c619-l18-native-load-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2808, "iteration_id": "Iteration2808", "cycle_id": "RE-C619", "started_utc": "2026-12-21T05:39:55.352227+00:00"} -->

<!-- re-report {"iteration": 2808, "iteration_id": "Iteration2808", "cycle_id": "RE-C619", "outcome": "completed", "body_sha256": "2243a22e11bb4868b985943a38d1afc26959f6b7edb4a434299d1fdcfb812d8e"} -->
## Iteration2808 (RE-C619 r3/G3): the level-19 load closes the brackets

- Loaded runs/re-2808-crafted-L19.sav (con 10, level 19) from slot8 (page II
  row 2, preview clock verified); sheet before any save: Сила 8, Телосложение 12,
  Ловкость 20, Внимание 14, Мудрость 9, Интеллект 9, Удача 11.
- Exactly the pre-registered "76 <= 19, 297 > 19" tuple.
- Closed: req(76) = 19, req(297) = 20 (from the level-18 exclusions and the
  level-19 readout); req(6) remains in [5, 10].
- No port change; the mechanism stays unbound as a field. The r3 review is due.
- evidence/rl5-c619-l19-native-load-20261221.json.
<!-- /re-report -->
