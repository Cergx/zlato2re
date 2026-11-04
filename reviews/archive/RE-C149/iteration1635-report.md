# Iteration1635 — RE-C149 r1 (the live viewer runs; the walk is the blocker)

Intended: capture the live status line for an effect-carrying close.

Actual — a **PARTIAL** with one real regression found and fixed:

1. **Regression (found by launching the real viewer).** `state['audio_backend']` and the placed quest
   surface were written at line ~801, but `state = {...}` is created at line 859, so `--play` raised
   `UnboundLocalError: cannot access local variable 'state'`. The `--slice` path had masked it since
   1623. Both blocks moved after the dict; `--slice` re-run clean and the suite is 803 OK.
2. **Live status captured.** `runs/iteration1635-c149/live_status_capture.py` runs the real viewer
   (`input_play.main(['--play','l93_4','--scale','4'])`) with `tkinter.Tk.mainloop` intercepted,
   injects keys with `root.event_generate('<Key>', keysym=…)`, reads the live status label and writes
   `status.json` plus a 507 KB `window.png`. The captured line is
   **`placed dialogue: nobody is placed within reach of (89, 150)`** — from the running window, not
   from a model.
3. **Walk blocked, reason pinned.** 258 arrow presses moved the player only a few cells because the
   dispatcher ignores keys while `state['walking']` (`elif state['walking']: return`), so presses sent
   during an animation are dropped. Two windows (24 s and 48 s) both ended with the player still far
   from the guardian at (103,122).

Next: a settle-aware walk — press, wait for `walking` to clear, press again — then `p`, then `2`
(reply 568, which closes with `soul_povtor = 2.0`) and read the named status.
