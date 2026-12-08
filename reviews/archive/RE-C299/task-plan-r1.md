<!-- re-plan {"cycle_id":"RE-C299","revision":1,"status":"active","type":"Readable calculated journey Journal","global_milestone":"G6","baseline_iteration":2160,"review_baseline":2160,"N":3,"latest_review":"reviews/review-RE-C298-r4-close.md"} -->

# RE-C299 r1 — Keep the calculated journey Journal readable during play

## Outcome and accounting

Make the actual calculated Tk journey's Journal a persistent, scrollable,
read-only view of the same session's installed diary. Today `journey_text`
writes the Journal into the same status label that `prepare_journey_panel`
and motion/status actions replace; the existing scrollbar does not keep
the Journal available. Preserve movement feedback and let the player consult
quests without losing the journey or seeing stale progress after a reset.

Baseline and review baseline 2160; N3, first 2161, review by 2163 before
2164; hard ceiling 10 unique starts. Latest review:
`reviews/review-RE-C298-r4-close.md`. C298 is closed PARTIAL; this cycle does
not revisit its Restart proof.

## Consumer acceptance

1. The ordinary journey Journal action opens one non-modal, scrollable,
   read-only surface owned by that journey window. It shows readable
   localized title, description and date for the live installed diary and a
   clear empty state without using the journey status label. The same action
   raises/reuses the open surface, which may be closed and reopened. Closing the
   journey also closes its Journal. No quest advancement or file write on viewing.
2. In the real journey panel, stopped Load of the earned C285 schema16 shows
   root482/child483 localized text and date 11.05.1124. Leave the Journal open
   while the actual selected exit Approach advances the Player and the motion
   status updates; the Journal remains readable with the same earned rows.
   Stop before handoff. Successful ordinary Restart with the Journal open
   shows the fresh empty state, with no stale title/date. Load, travel or a
   dialogue close must not leave an open Journal showing obsolete committed
   rows; update when the installed diary changes, not on every motion frame.
3. In the fresh same-panel session, go to actual Kotar, consume current
   offered replies through the authored farewell, and show the newly earned
   title, description and date in the open Journal. Compare the displayed
   content with installed rows and bind the known root/child to that close,
   not pending request text or hardcoded fixture content. The held checkpoint
   stays byte-identical; movement, dialogue and menu/status controls remain
   usable alongside the Journal. Observe the real window contents, not just
   backing data or label echoes.

## Dependent work

1. Bind the journey button `journey_text('journal')`, the shared session's
   `calculated_diary`/`calculated_diary_rows` and successful publication
   boundaries; reuse the existing Tk quest-window/read-only text pattern in
   `replay/input_play.py`. Use the configured legacy implementation only as a
   read-only lead where it already has this subsystem. Keep the root viewer's
   quest authority and this journey's installed diary distinct. Use the held
   `runs/c255-acq-20261117T211611Z-17660-201400/exit-marker-shots/c285-moving-exit.journey`
   (`af8bf549abf2e796af74f029b3a0bda1253ad73c7e5359717c098d417b10cd8d`),
   plus the existing calculated Kotar farewell producer.
2. Replace the Journal status route with a journey-owned view. Read directly
   from the installed session; do not parse the terminal's technical output,
   rerun CScript, install a second quest ledger, change checkpoint codecs, or
   introduce a polling loop. Keep existing terminal diary and Inventory
   behavior. Reuse the current Tk lifetime and commit boundaries.
3. Exercise a focused, gated actual-panel load/move/stop/fresh/earn route and
   inspect the Journal plus the still-operable journey. Retain observed
   content at the contrasting boundaries and one useful view capture. No
   unrelated suite or repeated fault/proof campaign. If an integration
   assumption fails, isolate the user-visible consequence before adding code.

## Boundaries and review

PORT_ONLY. No native Journal layout/quest progression, captured admission,
renderer parity, new quest effect or checkpoint profile. No user prerequisite;
UA-C023-ATTACH optional/deferred, UA-OMO-VERSION fulfilled. Existing operator
away/foreground/idle, STOP, ownership and OMP role/driver gates hold; protected
inputs stay immutable. Review after N or an authorized earlier condition,
not after every local issue. After verified activation and acknowledged C298
reporting, record the durable begin for 2161 before substantive work.
