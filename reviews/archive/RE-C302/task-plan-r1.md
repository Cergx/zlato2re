<!-- re-plan {"cycle_id":"RE-C302","revision":1,"status":"active","type":"Person-bound graphical trade-request handoff and resource browsing","global_milestone":"G3","baseline_iteration":2165,"review_baseline":2165,"N":3,"latest_review":"reviews/review-RE-C301-r2-close.md"} -->

# RE-C302 r1 — Browse the resource offered by a placed person's trade reply

## Outcome and accounting

The calculated journey should visibly enter the current person's resource
preview when the player accepts the actual authored trade request, and let
the player browse beyond page 1 and inspect one exact row before continuing.
Today `Trade preview` writes only one page to journey status. Keep the label
**read-only inventory RESOURCE (PORT_ONLY)**: no current stock, price, quantity,
buying, selling or ownership is implied by these raw resource rows.

Baseline and review baseline 2165; N3, first 2166, review by 2168 before
2169; hard ceiling 10 unique starts. Latest review:
`reviews/review-RE-C301-r2-close.md`. C301 closed PARTIAL; no C301 or C269
proof finalization under this outcome.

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
3. Refuse one reached person-bound resource load during the same offered
   4293 action. No preview appears or replaces the live offer, and owner
   and progress stay intact. Restore the source and immediately retry the
   same visible offer; the accepted path opens the bound preview and
   permits browsing/return. Terminal preview behavior is unchanged in the
   narrow affected check.

## Dependent work

1. Reuse the C269 exact route and placed-preview producer plus C177/C182/C183
   current resource/page/detail semantics (`PlacedSession._trade_preview`,
   `PlacedTerminalSession.trade_page_bounds`/`trade_page_lines` and
   `print_trade_row`). Read the configured legacy UI only as a lead if
   applicable; do not port its stock or transaction assumptions. Inspect
   session invalidation and the actual reply/handoff publication paths.
2. Integrate one journey-owned preview from the accepted reply. Tie its
   lifetime to the installed preview/session. Prepare rows/detail before
   presentation; source refusal must not publish a partial window or turn
   a still-offered reply into a hidden close. Keep the terminal and
   unrelated fitted SEF art preview contracts intact. Migrate affected
   graphical callers, including C269's old status assertions.
3. Exercise the above through the existing per-effect gated single-panel
   route, with no real audio. Verify the changed visible controls and one
   source refusal/retry, not a broad suite, a fixture-only renderer or C269
   Player/selector proof matrix. Fix relevant local issues within N; do
   not repeat equivalent acquisitions.

## Boundaries and review

PORT_ONLY. No Buy/Sell, stock/price, equipment, new travel rule, new save
profile, native/captured parity, speculative optimization or role/driver
changes. No user-only prerequisite; UA-C023-ATTACH optional/deferred,
UA-OMO-VERSION fulfilled. Preserve STOP/mode/owner and foreground/idle gates.
After verified C302 activation and acknowledged C301 reporting, record a
durable begin before substantive work. Review at N, or early only under the
standard outcome, invalidation, protected-file or repeated-failure gates.
