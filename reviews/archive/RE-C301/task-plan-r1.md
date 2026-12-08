<!-- re-plan {"cycle_id":"RE-C301","revision":1,"status":"active","type":"Live carried-item browsing in the calculated journey","global_milestone":"G3","baseline_iteration":2163,"review_baseline":2163,"N":3,"latest_review":"reviews/review-RE-C300-r2-close.md"} -->

# RE-C301 r1 — Browse carried items in the calculated journey

## Outcome and accounting

Let the player browse the installed calculated Hero owner's carried items
and inspect an actual owned item without losing either readout when
movement or dialogue updates the journey status. `Inventory`, `List items`
and `Item detail` currently write into that shared status. The calculated
journey, not the main scene viewer or configured save counts, owns the rows.

Baseline and review baseline 2163; N3, first 2164, review by 2166 before
2167; hard ceiling 10 unique starts. Latest review:
`reviews/review-RE-C300-r2-close.md`. C300 is closed PARTIAL. This outcome
is new inventory interaction, not a repeat of Journal or audio proof.

## Consumer acceptance

1. The ordinary calculated Tk journey opens one owned, non-modal read-only
   carried-item view. Its rows show the live owner's packaged names,
   amounts and existing carried total; unavailable ownership is not shown
   as a zero-filled inventory. Selecting a visible exact owned row shows
   its existing packaged detail without editing the owner or requiring a
   technical identifier typed into the motion panel. Missing or ambiguous
   rows remain explicit refusals, never first-match substitutions.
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
   is unchanged. Verify with a focused gated panel route, no real audio,
   and only the affected foreground-free checks.

## Dependent work

1. Bind the `PlacedTerminalSession` owner/packaged row, carry and exact
   detail readers to the graphical journey. Reuse their refusal and
   multiplicity semantics instead of scraping the status label or adding
   a second resolver. Inspect any relevant configured legacy UI only
   as a read-only lead. Reuse the existing C285 reader, C299 journey
   consumer, and C235/C244 earned Kotar owner.
2. Add the owned Inventory action and selection in the journey. Migrate
   equivalent graphical row/detail callers to the view rather than
   keeping competing status displays. Prepare detail before presentation.
   Refresh on installed owner changes without resolving resources on
   every movement tick; a readout failure must not turn accepted movement,
   dialogue or Load into a refusal. Invalidate stale selection on a changed
   owner and release the view with its parent.
3. Verify actual rendered rows, detail, refusal/retry and owner change
   through the real callbacks. Use the already-supported finite route and
   checkpoint, not a fixture-only inventory or a broad suite. Local
   implementation or harness fixes remain in plan. Review early only on
   achieved outcome, materially invalidated route, required protected
   change or exhausted equivalent routes under the standard rules.

## Boundaries and review

PORT_ONLY. No equipment/use, item transfer, combat, commerce, native
inventory layout/parity, new checkpoint profile, route expansion or
audio-proof finalizer. No user prerequisite; UA-C023-ATTACH optional and
deferred; UA-OMO-VERSION fulfilled. Preserve current mode, STOP, owner,
foreground/idle gates, role routes and sole OMP driver. After verified
activation and acknowledged C300 reporting, record the durable begin for
2164 before substantive work.
