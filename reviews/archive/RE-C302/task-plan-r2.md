<!-- re-plan {"cycle_id":"RE-C302","revision":2,"status":"active","type":"Person-bound graphical trade-request handoff and resource browsing","global_milestone":"G3","baseline_iteration":2165,"review_baseline":2166,"N":1,"latest_review":"reviews/review-RE-C302-r1.md"} -->

# RE-C302 r2 — Keep the offered trade preview usable through paging and dismissal

## Outcome and accounting

The calculated journey should visibly enter the current person's resource
preview when the player accepts the actual authored trade request, and let
the player browse beyond page 1 and inspect one exact row before continuing.
R1 now opens the distinct owned window on P55's actual offer. An out-of-range
page leaves stale detail and disables page stepping; a successful panel refresh
can reopen a window the player dismissed. Fix these two defects in that same
consumer. Keep the label
**read-only inventory RESOURCE (PORT_ONLY)**: no current stock, price, quantity,
buying, selling or ownership is implied by these raw resource rows.

Cycle baseline 2165, review baseline 2166. Preserve the one completed
2166 start/report and its late-begin disclosure (cycle 1/10). N1, first and
review by 2167 before 2168; hard ceiling 10 unique starts. Latest review:
`reviews/review-RE-C302-r1.md`. No C301 or C269 proof finalization.

## Consumer acceptance

1. In one ordinary calculated Tk journey, take the existing C269 route
   `l2_2_1` → `l2_1`; Go to exact `L2_1.P55_Korchma_Trader1`, reach page
   11654 and invoke offered reply4293. After accepted publication, one
   owned non-modal preview visibly opens from that offer. It identifies the
   placed person and the bound `inv009_armor_trader` resource, separately
   from journey status and the Hero's carried inventory. No first-SEF row
   substitution, no preloaded preview fixture.
2. Use the visible page and row controls: page 1 reports rows1–20 of417;
   page 21 reports rows401–417. Select visible global row417 and verify
   `MAT_1_15_1`/reference436 with its exact packaged name/description and
   raw tuple. Selection follows the row ordinal, never first match by
   repeated technical ID. Browsing and dismissing the preview do not change
   the current Hero owner, party policy or source rows. A re-open action,
   if offered, only raises/reopens the same current preview; no competing
   status readout. Follow the existing return to `l2_2_1` and play an
   offered Zemfira reply; no stale P55 rows or preview on return or Restart.
   From selected row417, refuse out-of-range page22 inside the preview
   without replacing page21, its selected row or detail; Previous/Next must
   still work. After closing the preview, a successful same-level step with
   the same preview installed must leave the window closed; the explicit
   button reopens it without writing a competing status readout.
3. Refuse one reached person-bound resource load during the same offered
   4293 action. No preview appears or replaces the live offer, and owner
   and progress stay intact. Restore the source and immediately retry the
   same visible offer; the accepted path opens the bound preview and
   permits browsing/return. Terminal preview behavior is unchanged in the
   narrow affected check.

## Dependent work

1. Trace the two source-inspected defects from the visible controls to
   `render_journey_trade_page`/`trade_page_bounds` and
   `close_journey_trade_preview`/`sync_journey_trade_preview`; reuse the
   accepted r1 binding and C269 route. Keep installed preview identity
   distinct from whether its window is currently open.
2. Repair refusal before replacing visible page/selection/detail and make
   dismissal persist while the installed request is unchanged. Explicit
   reopen still works; a newly accepted preview still opens automatically.
   Keep the terminal and unrelated fitted SEF art preview contracts intact.
3. Extend the existing gated r1 ordinary panel case: visible person/resource,
   page22 refusal from row417, working page controls, successful nontrade
   refresh after window close and then explicit reopen. Retain the existing
   source refusal/retry and Zemfira return/Restart steps and use no real
   audio. Run only that changed route and the existing narrow terminal
   offered-trade paging/exact-row checks; no suite or proof-only iteration.

## Boundaries and review

PORT_ONLY. No Buy/Sell, stock/price, equipment, new travel rule, new save
profile, native/captured parity, speculative optimization or role/driver
changes. No user-only prerequisite; UA-C023-ATTACH optional/deferred,
UA-OMO-VERSION fulfilled. Preserve STOP/mode/owner and foreground/idle gates.
After verified r2 revision application, record `begin --iteration 2167`
before substantive work. Review at N or under the standard early-review
gates. There is no closed-cycle reporter for this revision.
