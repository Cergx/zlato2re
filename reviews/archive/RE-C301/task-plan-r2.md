<!-- re-plan {"cycle_id":"RE-C301","revision":2,"status":"active","type":"Live carried-item browsing in the calculated journey","global_milestone":"G3","baseline_iteration":2163,"review_baseline":2164,"N":1,"latest_review":"reviews/review-RE-C301-r1.md"} -->

# RE-C301 r2 — Finish the calculated journey carried-inventory cutover

## Outcome and accounting

Let the player browse the installed calculated Hero owner's carried items
and inspect an actual owned item without losing either readout when
movement or dialogue updates the journey status. R1 moved `Inventory` into
an owned live window, but `List items`, `Item detail` and their technical
selector still offer the competing status-based path. Remove that path
and migrate its consumers to the owned window. The calculated journey,
not the main scene viewer or configured save counts, owns the rows.

Baseline 2163, review baseline 2164; completed 2164 remains counted (1/10).
N1: start 2165 and review by 2165 before 2166. Latest review:
`reviews/review-RE-C301-r1.md`. C301 stays open; C300 is closed PARTIAL.

## Consumer acceptance

1. The ordinary calculated Tk journey opens one owned, non-modal read-only
   carried-item view. Its rows show the live owner's packaged names,
   amounts and existing carried total; unavailable ownership is not shown
   as a zero-filled inventory. Selecting a visible exact owned row shows
   its existing packaged detail without editing the owner or requiring a
   technical identifier typed into the motion panel. Missing or ambiguous
   rows remain explicit refusals, never first-match substitutions.
   The old status list, detail buttons and technical selector are no longer
   offered in the calculated journey.
2. Reuse the held C285 l1_2 checkpoint and actual selected exit movement
   from C299. At a presented positive step, the same open inventory view
   retains the correct carried rows and selected detail while the journey
   status advances. Stop before handoff. With the view still open, Restart
   shows unavailable fresh ownership and no stale details; an offered
   Kotar farewell earns exactly one kind25/ref1019 bracelet. The already-open
   view shows the earned row and allows it to be inspected. Journal root482/
   child483 remains usable.
3. A reached item-detail source refusal does not publish partial detail,
   change the current owner, or stop a playable journey. Restore the source
   and immediately retry the same still-owned selection. The held
   checkpoint stays byte-identical; terminal item and inventory behavior
   is unchanged. Use the gated panel route without real audio and the
   narrow affected checks. Reach the packaged detail source, rather than
   substituting an exception for the whole detail reader.

## Dependent work

1. Use the r1 owned view and shared owner/row/carry/detail readers. Remove
   the old status callbacks and their item-entry plumbing. Migrate all
   affected graphical cases, including the earned bracelet and loaded paid
   sword. Preserve their exact detail, owner and presentation checks; do
   not substitute name-only matches for quantity or source-backed detail.
   Leave legitimate Entry keyboard-isolation coverage on a surviving Entry.
2. Keep the C285 Load/move/Stop/Restart/Kotar and Journal continuity checks.
   Observe exact row and total on the widgets and inspect the visible row.
   Use the existing reached `packaged_item_description` refusal at selection
   in the owned window; preserve the usable journey and retry the same
   selection after restoration. Keep the held checkpoint bytes unchanged.
3. Verify the cutover through the ordinary journey and only the affected
   focused checks permitted by current desktop gates. Review once at 2165;
   no extension for missing proof alone.

## Boundaries and review

PORT_ONLY. No equipment/use, item transfer, combat, commerce, native
inventory layout/parity, new checkpoint profile, route expansion or
audio-proof finalizer. No user prerequisite; UA-C023-ATTACH optional and
deferred; UA-OMO-VERSION fulfilled. Preserve current mode, STOP, owner,
foreground/idle gates, role routes and sole OMP driver. Apply the verified
in-cycle revision, then record a durable begin for 2165 before substantive
work. No REPORTS reset, successor activation or reporter for this revision.
