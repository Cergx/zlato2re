# Iteration1213 — PARTIAL

Cycle: RE-C054 r2/G1. Begin: 2026-10-25T08:06:00.497707+00:00. Acceptance remains false; this iteration did not modify production code or tests.

## Attempt 1: retained real-Tk harness

Run: `python runs/iteration1213-c054-dialogue-dismissal-acceptance/viewer_verify.py`.

The fresh harness repaired the 1212 observing oracle: it deep-copied gameplay signatures, removed guessed initial `owner_ref1019_count==1` / wallet assertions, used actual initial values, captured pre-Start and post-page baselines, and gated subsequent actions against saved snapshots. It reached the actual initial Kotar page at scale1 after a real mouse Start click. The visible screenshot is `viewer-scale1/initial-kotar-before-dismissal.png` (SHA-256 `b3569317d1750039e23ee1ed0737608044746e9bd09552d522d7a1b2ef981537`). The session manifest records page keys `0x40A2,0x3551`, initial page index0, visible lines “Доброе утро, Вертас. Слушай меня внимательно. То, что я тебе сейчас сообщу, полностью изменит твою жизнь.” / “Я слушаю.”, selectable reply `0x3551` still unselected, no gameplay page commands, ref812 amount1000, `owner_ref1019_count=0`, money1000, empty quests/diary, world level0 and RNG state3357800067.

Before dismissal, the retained callback observer looked up the destroyed Start button and raised `AssertionError: live UI button not found: Start admitted Kotar`. No dismissal, reply, re-entry, or later acceptance phase ran. The original callback-error teardown emitted Tk `invalid command name ... clock_tick`; this is exceptional teardown, not clean-exit evidence. The mainloop returned and the root was destroyed; cursor restored to `[708,574]` and foreground HWND `197738` restoration was observed. A later `tasklist` query had no matching rows for PIDs16216/13696; this is only a bounded process check, not proof of audio cancellation/completion. The DARE worker was PID16216.

Source/archive/input pins before and after were unchanged (`unchanged:true`; 16 archive inputs), and the audio output directory set remained `d1f7ceb7aeda49a4827349b4c61f47d6`. The actual session manifest and screenshot are retained in this run directory.

## Attempt 2: bootstrap-only harness correction

Fresh artifacts are preserved under `attempt2/`. The corrected observer uses the existing `start_command` closure after Start destroys/replaces its widget and cancels active clock/movement callbacks on exceptional teardown. Its harness SHA-256 is `301516d59fd5938d0b2dc6ef40fcdd878a22fa3aedafbd9a8e66c86ff93e5c51`; it was based on attempt1 harness SHA-256 `b3888401d091ddb8efe04985920b75c248a620d7047dbf0c76a2e074c83542bb`.

`python -m py_compile` passed for the attempt2 builder, viewer, and pin script. The actual run command failed before UI launch with `ModuleNotFoundError: No module named 'automation'`: the nested script's `Path(__file__).resolve().parents[2]` resolves to `runs/`, not the project root. Pre/post pins remain unchanged (`archive_count:16`, `new_audio_output_dirs:[]`, no removals). No UI, input, audio or game process was started in attempt2. This is a runner-root bootstrap failure, not a product result.

## Outcome and next work

Iteration1213 is PARTIAL. This preserves the initial-page observation and diagnoses both harness failures; it does not satisfy dismissal/re-entry or any complete C054 acceptance. No third rebuild/retry was made in this iteration. C054 remains PARTIAL, original acceptance unmet, and the whole project is not complete. Preserve both attempts and continue the active r2 acceptance at unused Iteration1214 with a distinct safe method for the nested runner-root issue; retain all prior artifacts and accounting. Review remains due by Iteration1215. No historical report or plan was rewritten.