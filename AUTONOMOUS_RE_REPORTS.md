<!-- re-reports {"cycle_id":"RE-C625","revision":1,"review_baseline":2837,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2838, "iteration_id": "Iteration2838", "cycle_id": "RE-C625", "started_utc": "2026-12-21T10:26:16.037389+00:00"} -->

<!-- re-report {"iteration": 2838, "iteration_id": "Iteration2838", "cycle_id": "RE-C625", "outcome": "research-only", "body_sha256": "420065e07e81553f2b9fd99220a42dbb5591e94a4e83fa3e3d09c021d18d0b17"} -->
RE-C625 r1/G3 static stage (no load): capacity x1.1 input = actor+0xf8 bit 0x2000 AND settings[0x1407fc64]+0x8c == 0; x1.5 = sheet skill6 >= 5; AP FUN_1400c458 term = trunc((carried-capacity)/10) suppressed by arg2 (the native max/current split); actor+0x1500/+0x1504 = max/current refresh at 0x14017552. Next: pre-registered sheet read sampling the flag and the gate beside capacity. evidence/rl5-c625-capacity-ap-static-20261221.json
<!-- /re-report -->

<!-- re-start {"iteration": 2839, "iteration_id": "Iteration2839", "cycle_id": "RE-C625", "started_utc": "2026-12-21T10:39:57.546409+00:00"} -->

<!-- re-report {"iteration": 2839, "iteration_id": "Iteration2839", "cycle_id": "RE-C625", "outcome": "completed", "body_sha256": "fff375a1e9652e9297388b67e53eb551956698b7dcae8414b5e812ea6a3ea6bf"} -->
Consumer wiring for the landed AP split: replay/input_play.py's saved hero summary now carries action_points beside action_points_max and the owner view displays 'AP <max> cur <pool>'. tests/test_skirmish_viewer_path.py TrainingWearHiddenWindowTest.test_saved_sheet_summary_in_the_owner_view passes with a new needle on the pool value (OK, 19 s).
<!-- /re-report -->

<!-- re-start {"iteration": 2840, "iteration_id": "Iteration2840", "cycle_id": "RE-C625", "started_utc": "2026-12-21T10:42:49.830605+00:00"} -->

<!-- re-report {"iteration": 2840, "iteration_id": "Iteration2840", "cycle_id": "RE-C625", "outcome": "partial", "body_sha256": "1660277811e76b1a963af16eca49ecd394895525c1634b32446a92c68daeaadc"} -->
One native load of crafted-dword7 with read-only sampling (47 samples): the hero actor's +0x1504 AP current moves 38 -> 32 exactly after the SPACE press (32 = the x1.1 capacity prediction, sheet current 32), while actor+0xf8 bit 0x2000 stays 0 and the settings gate stays 0 in every sample. So the capacity branch is combat-context dependent, the flag's object identity is not joined yet, and the 2837 constant-38 was a pre-combat state (superseded). +0x1500 reads ENERGY max for this class (2838 class-crossing corrected). Work-tree reset verified; evidence/rl5-c625-native-flag-sample-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2841, "iteration_id": "Iteration2841", "cycle_id": "RE-C625", "started_utc": "2026-12-21T10:52:49.309437+00:00"} -->

<!-- re-report {"iteration": 2841, "iteration_id": "Iteration2841", "cycle_id": "RE-C625", "outcome": "partial", "body_sha256": "6b9c2effd205a3fd13b2f1bb48281376154dca29a69b69f858e0e5b40a8994f6"} -->
Fast native sampling (728 samples at ~0.1 s, crafted-dword7, one SPACE press): actor+0xf8 bit 0x2000 never flips, AP current 38 -> 32 exactly at the press (x1.1 value), AP max 36 absent from the actor window. So the capacity x1.1 input is the sheet object's combat-context state, not a save field of the actor; the port's out-of-combat sheet surfaces match the no-flag rule exactly (Vertas 20.1, slot2 41.4) and combat_sim does not consume action_points. The x1.1 branch is recorded as a named context boundary, no port fit. Reset verified; evidence/rl5-c625-fast-flag-no-flip-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2842, "iteration_id": "Iteration2842", "cycle_id": "RE-C625", "started_utc": "2026-12-21T10:58:49.117922+00:00"} -->

<!-- re-report {"iteration": 2842, "iteration_id": "Iteration2842", "cycle_id": "RE-C625", "outcome": "partial", "body_sha256": "ea336b469ab3da17e989a6e90b3a9c23eaaca6fcc36d189ca3a787e7d9a7ccb8"} -->
Native AP-debit session (942 samples at 0.1 s, crafted-dword7): actor+0x1504 is the spendable current AP - turn start 38 -> 32 (the x1.1 term-included value), then one ground click spent 11 AP in ten movement debits (steps of 1, one of 2), and the next turn transition reset it to 32. The actor's 0x2000 flag never flips (two sessions). The runtime identity leg is met with a measured movement debit (no cast was attempted); the debit is not an a-priori known cost. Reset verified; evidence/rl5-c625-runtime-ap-debit-20261221.json.
<!-- /re-report -->
