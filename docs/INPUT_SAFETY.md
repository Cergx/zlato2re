# Input safety: the two boundaries every real-input path uses

Every real Windows input in this project goes through **two** fail-closed checks. A run that skips
either is a bug, not a variant.

## 1. Control records — `automation/control_state.py`

`read_control_state(root=None)` reads `runs/opencode-control/STOP` and `owner.json`;
`require_control_ready(state)` raises `ControlRefused` unless all of these hold:

| condition | verdict |
|---|---|
| `STOP` marker exists | refuse (always, regardless of the owner) |
| `owner.json` missing | refuse — an unknown owner is not the same as no owner |
| `owner.json` unreadable | refuse |
| `owner.status != 'active'` | refuse |
| readable, active owner | admit |

## 2. Window identity — `automation/input_gate.py`

`require_foreground(hwnd, owner_pid=None, what='input', user32=None)` raises `ForegroundRefused`
unless `GetForegroundWindow()` is `hwnd` and, when `owner_pid` is given, `GetWindowThreadProcessId`
reports that PID. `automation/render_capture.py` uses it for its click and screenshot-hotkey paths,
and `tools/viewer_input_consumer.py` uses it for every key.

## The consumer: `tools/viewer_input_consumer.py`

```
python tools/viewer_input_consumer.py refuse   [--out DIR]   # not foreground -> 0 delivered
python tools/viewer_input_consumer.py admit    [--out DIR]   # admitted -> keys delivered
python tools/viewer_input_consumer.py viewer   [--intervene] [--out DIR]
```

* `refuse` and `admit` act on a plain Tk window and exist to exercise the gate itself.
* `--control-root PROJECT` reads the control records from a **project-local fixture** project root
  (its `runs/opencode-control`) instead of the live one, so refusal behaviour is testable offline. It
  refuses `PROJECT` whose control directory IS the live one, and anything outside the project root.
* `viewer` drives the **real** replay viewer (`--play l93_4 --scale 2`), re-reads the control records
  **before every press**, latches on the first refusal, and captures `viewer-before.png` /
  `viewer-after_walk.png` from the same run.
* `--intervene` steals the foreground after two presses to prove the latch: the next press refuses and
  everything after it is suppressed (recorded as `suppressed after latch: …`).

Each mode writes `gate-<mode>.json` with `keys_requested` and `keys_delivered` **separately**, so a
refusal is proven by the absence of delivery rather than by a later inspection. `viewer` also records
`positions`, `control_rereads`, `screenshots` and `viewer_returned`.

## Measured evidence (not just rules)

| claim | measurement | iteration |
|---|---|---|
| not-foreground refuses with no input | 3 requested, **0 delivered**, 3 refusals | 1649/1652 |
| wrong owner on a live window refuses | `HWND owner is PID 22340, expected 22341` | 1651/1652 |
| mid-run intervention latches | third press refused, fourth suppressed (`keys_requested` 3, not 4) | 1652 |
| short movement is visible | frames differ over (419,674)-(1085,1026), 9582 changed pixels | 1653 |
| visible exit | `alive_after: false`, `viewer_returned: true` | 1652 |
| control refusals | STOP / missing owner / unreadable owner / inactive owner all refused | 1650 |

## Test scope: the live-desktop cases skip, they do not pass

`tests/test_viewer_input_consumer.py` has two kinds of case.

* **Offline** (always run, no Tk window): five control-fixture cases through
  `--control-root` — missing record, unreadable record, inactive owner, `STOP` marker, and the two
  substitutions the switch itself refuses. Each asserts the named refusal **and** that the record has
  no `hwnd`/`pid`, i.e. the refusal happened before any window existed.
* **Live desktop** (six cases: the counters, the admitted run, the viewer drive, the intervention latch,
  the eligibility-return latch): gated on `ZLATO2RE_LIVE_DESKTOP=1` and skipped **before** the child is
  spawned. A skip is not a pass.

The desktop abstention is measured, not assumed: `runs/iteration1679-c154/desktop_admission.py` runs
this module and the real `tests/run_all.py` child with `ZLATO2RE_LIVE_DESKTOP` removed and a failing
`sitecustomize` sink that makes `tkinter.Tk`/`Toplevel`, `SetForegroundWindow`, `keybd_event`,
`SendInput` and `BlockInput` raise. The run passes with six named skips, so no window and no input call
happened, and the pinned control/product bytes are unchanged.

`tests/test_save_r2_legs.py` also gates its two Treeview cases the same way: `setUpClass` no longer
creates a root, and `_root()` builds one only inside an opted-in case (a withdrawn root is still a
window). Its pure-data refusal matrix still runs everywhere.

`tests/run_all.py` reports skipped cases in its own output (`<file>  N tests  OK  M SKIPPED` plus a
`SKIPPED  skipped=D (file:M, …)` line), so a green total cannot hide live-desktop cases that never ran.

The sink is installed through `sys.meta_path`, so `tkinter`/`PIL.ImageGrab` are patched **after** their
module executes and only if the process really imports them — importing them in `sitecustomize` would
make every child look like a Tk process, and several tools refuse that by design (measured: four modules
failed for exactly that reason before the fix).

## Not claimed

The real `STOP` marker is operator-only, so no run has set it: the boundary is proven by the executed
refusal probe over throwaway control directories and by the unit tests, not by a live STOP. The viewer
here is the PORT viewer, not the native game.
