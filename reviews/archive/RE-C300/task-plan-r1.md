<!-- re-plan {"cycle_id":"RE-C300","revision":1,"status":"active","type":"Authored dialogue voice in the calculated journey","global_milestone":"G6","baseline_iteration":2161,"review_baseline":2161,"N":3,"latest_review":"reviews/review-RE-C299-r1-close.md"} -->

# RE-C300 r1 — Play authored Kotar voice in the calculated journey

## Outcome and accounting

When the ordinary calculated Tk journey successfully opens and advances
fresh Kotar dialogue, play the voice lines actually authored for the accepted
views through the existing placed-dialogue audio path. The journey currently
renders these views without dispatching their recorded sound references.
Reuse the packaged voice join and the existing backend; do not change which
pages are offered or when their dialogue effects are committed.

Baseline and review baseline 2161; N3, first 2162, review by 2164 before
2165; hard ceiling 10 unique starts. Latest review:
`reviews/review-RE-C299-r1-close.md`. C299 is closed COMPLETED; this is a new
audible gameplay outcome, not a Journal or Restart proof cycle.

## Consumer acceptance

1. In the ordinary journey panel use actual Kotar Go/Open and the currently
   offered reply to reach fresh opening page16546 and successor12711.
   Each accepted voiced page dispatches its own source-bound `audio_commands`
   once, after the page is published; a silent page or close without a new
   reference dispatches none. Exercise ordinary redrawing with the same
   page open; repaint and readouts must not replay it. Do not hard-code an
   asset inferred solely from a page key.
2. From that panel, retain one real, source-joined worker result showing
   stream progress for a supported authored Kotar line. Join the selected
   view, exact `sounds.pak` member and result of that worker; launch/PID and
   a “requested” status are not playback. Start with the documented fresh
   opening `Kotar\dobroe_utro.ogg`; use a proven progressing line only if
   it is emitted by the actual exercised path. Report real progress or
   early termination honestly; do not claim audibility from cursor results.
   Leave reply controls responsive and prove owned worker/resource cleanup.
3. When a candidate page is refused before publication it must not play.
   When an accepted page's audio cannot start, give a truthful visible
   diagnostic and allow the ordinary reply route to continue. Show the
   authored farewell still installs the known root482/child483 and updates
   the open Journal. Keep terminal behavior and existing foreground-free
   checks free of real audio and desktop side effects.

## Dependent work

1. Bind the current placed view producer (`placed_dialogue`/`placed_session`)
   to the actor-arrival, explicit Open and reply publication in
   `replay/input_play.py`. Reuse `play_placed_audio`, the existing
   `DareAudioBackend`/`sound_map` and evidence1993 (current source-bound
   opening), 805 (voice stream positive), 1607 (older placed consumer) and
   1615/1620 (worker location and short-line limits). Where the configured
   legacy tree already has the subsystem, inspect its concrete route as a
   read-only lead, not an authority.
2. Confirm the configured worker prerequisites and resolve the current
   baseline DLL/cwd dependency before launching: execute only against the
   approved `runtime/disposable/work` game copy, identity checked against
   baseline; put controllable diagnostics under `runs/`. Keep the packaged
   inputs read-only. Bind the bounded voice side effect to accepted dialogue
   actions, outside general panel painting and model evaluation, with
   distinct requested/failed/observed states. No polling loop in the UI,
   parallel player or new archive-name convention.
3. Use one focused, per-effect-gated ordinary-panel acquisition and a
   narrowly scoped no-play/failure check. Verify the actual offered reply,
   worker result and cleanup before broader claims. If the approved work
   route cannot stream the authored line, preserve the exact limiting
   condition and an independent positive control; do not execute the
   baseline DLL or replace a missing result with an assumed success.

## Boundaries and review

PORT_ONLY. No new native Server-to-Client bridge, capture/admission,
volume/mixing/spatialization, interruption policy, world audio or native
voice parity. No user prerequisite; UA-C023-ATTACH optional/deferred,
UA-OMO-VERSION fulfilled. Existing operator-away, foreground/idle, STOP,
ownership and OMP role/driver gates hold. Review after N or an authorized
earlier condition. After verified activation and acknowledged C299
reporting, record the durable begin for 2162 before substantive work.
