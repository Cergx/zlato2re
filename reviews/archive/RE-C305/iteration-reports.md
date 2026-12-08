<!-- re-reports {"cycle_id":"RE-C305","revision":2,"review_baseline":2172,"N":2} -->

# Active autonomous RE iteration reports

RE-C305 r2/G2/N2 — Calculated journey launcher re-entry;
cycle baseline 2171, review baseline 2172, first 2173, review by 2174 before 2175.

<!-- re-start {"iteration": 2172, "iteration_id": "Iteration2172", "cycle_id": "RE-C305", "started_utc": "2026-11-19T16:33:04.235929+00:00"} -->

<!-- re-report {"iteration": 2172, "iteration_id": "Iteration2172", "cycle_id": "RE-C305", "outcome": "completed", "body_sha256": "88ba000377691ef8940ae89f0129452fb5b05c053335da4185d7ac25356111ad"} -->
# Iteration2172 — Launcher re-entry and first-frame recovery

The journey window's own Destroy now cancels its pending motion, closes its owned views and releases only that window's launcher slot; the launcher can create a new receiver after an ordinary close. Opening the journey now runs the first actual `prepare_journey_panel`; a compose refusal destroys the half-open window, shows `Calculated journey refused: …` at the launcher and leaves the slot free for immediate retry.

Pre-fix, closing a live `l1_2` exit Approach correctly removed the timer and window but the same launcher button reopened zero panels (`c305-prefix.json` SHA `0e8def50…`). Post-fix, the old panel/children were gone and the pending timer did not advance after1.5s; the held bytes were unchanged. The same launcher produced one fresh `l1_3` panel at3354,643 with no loaded view, Inventory or Journal; Kotar page16546 and its offered reply worked, and opening again while live created no second Toplevel. A one-shot first compose refusal showed the launcher diagnostic with no Toplevel; retry produced a fresh playable `l1_3`/3354,643 and Kotar16546.

Artifact `c305-reentry.json` SHA `1d0d868c…`; run OK30.619s. PORT_ONLY; close exercised through the actual Toplevel destroy action. Optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2173, "iteration_id": "Iteration2173", "cycle_id": "RE-C305", "started_utc": "2026-11-19T16:54:25.264968+00:00"} -->

<!-- re-report {"iteration": 2173, "iteration_id": "Iteration2173", "cycle_id": "RE-C305", "outcome": "completed", "body_sha256": "8f6ff4646e97afd6d39558e000ce595f90c1850199d396af38d260f631eaa3f9"} -->
# Iteration2173 — Panel-scoped marker history

Closing a journey panel now also resets its marker `markers`, `marker_level`, `stale_marker_boxes`, `last_exit` and actor/exit selections. A fresh reopened `l1_3` therefore cannot reject ground input because of old `l1_2` marker boxes. The focused test clicked an exposed point inside an old `tg_exit_L1_1.scr` marker box after reopening; the visible result was ordinary `Journey ground` input, not the stale-exit refusal.

The same run retained one fresh `l1_3`/3354,643 panel with no old Inventory/Journal, fresh Kotar page16546 and offered reply, no second receiver while live, first-compose refusal reported with slot released, retry fresh and playable, cancelled old timer with no advance, and unchanged checkpoint bytes.

Artifact `c305-reentry.json` SHA `c36ede4b…`; run OK30.111s. PORT_ONLY; close exercised through the Toplevel destroy action. Optimization UNMEASURED.
<!-- /re-report -->
