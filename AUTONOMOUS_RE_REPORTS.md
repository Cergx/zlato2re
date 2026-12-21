<!-- re-reports {"cycle_id":"RE-C619","revision":1,"review_baseline":2798,"N":3} -->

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
