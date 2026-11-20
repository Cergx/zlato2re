<!-- re-plan {"cycle_id":"RE-C325","revision":1,"status":"active","type":"Live graphical party continuity","global_milestone":"G1","baseline_iteration":2202,"review_baseline":2202,"N":3,"latest_review":"reviews/review-RE-C324.md"} -->

# RE-C325 r1 — Keep Party visible while the journey continues

## Outcome and accounting

On the existing calculated companion Journey, the Party control opens one
nonmodal, read-only view of the **installed** session. The player can see
who is present, which order is in effect and which order is only retained,
without replacing movement, dialogue or travel status. The view stays
open and updates through actual authored changes and packaged travel.

`replay/input_play.py:5690–5702` currently prints one snapshot into the
shared status. `PlacedSession.party_readout` and `PlacedTerminalSession.print_party`
already distinguish current, empty and unavailable rosters, retain inactive
orders and expose the last authored result. The gap is graphical lifetime
and synchronization, not new party rules.

Baseline/review baseline 2202; N3, next 2203, review by 2205 before 2206.
Durably begin before substantive work. Hard cycle ceiling ten unique starts.

## Intended consumer acceptance

1. Start the ordinary explicit `l2_2_1` companion Journey. Use the real
   Party button and observe one readable window owned by that panel. Select
   Zemfira and use offered `4391 → 4462 → 568` to earn code0/flag1.
   A movement or dialogue status update must leave the same Party window and
   the correct current order readable while the main status progresses.
2. Exercise actual offered removal `6645 → 900` and reunion through Go
   opening `15090`, then offered `15088`. Observe the same view without
   reopening: empty available roster and inactive retained code0/flag1
   after removal (result3); one current Zemfira and result2 after the
   authored add-back, before selecting 15088. Continue through offered
   `4391 → 4443 → 568` and see code1/flag1 on the same live roster.
   Read visible contents; no model-only proxy or direct state injection.
3. Take the current packaged `l2_2_1 → l2_1` exit: the same view reports
   unavailable roster, not zero companions or an active Zemfira, and shows
   the retained order as inactive. Take the packaged reverse exit; observe
   the restored current roster and retained order after re-admission.
   Restart uses the existing admitted origin and clears the earned order
   and stale result in the still-open view. Verify explicit dismissal does
   not reopen it on the next ordinary publication, reactivation uses one
   current view, and parent close disposes it.

## Dependent work and boundaries

- Bind one current offered route using C268/C308 and the packaged C269
  excursion. Reuse the existing `party_readout`/`print_party` consumer and
  Journey-owned Journal/Inventory lifetime pattern. Do not reconstruct the
  roster, add a second policy store, or change terminal/save contracts.
- Cut the existing Party button over; no legacy status-dump twin. Update
  from committed publications and when explicitly opened, not prepared
  candidates. Do not add polling, resource reads on movement ticks, a generic
  view framework, or a new error/fault matrix. Migrate affected focused
  assertions from status to the actual window.
- Verify one held route with direct widget content/identity and one readable
  frame of the changed surface; no reruns of C268/C269/C308 proofs or C321–C324
  snapshot tests. Combine producer binding and implementation when useful.
- PORT_ONLY admitted companion context; no natural recruitment, physical
  input, native/captured parity, AI/combat, commerce, or new progression rules.
  Protected inputs read-only. Check STOP/ownership/mode before work; gate
  operator-away/foreground/idle before root and each applicable child,
  focus, selection, action or capture effect; recheck HWND/PID and activity
  after pumps and abort on user activity. An attended skip is not acceptance;
  continue background-safe source/product work where useful.
- Early review only for achieved outcome, materially invalidated route,
  necessary protected-file change, or repeated equivalent failures without
  useful in-plan alternative. No new user prerequisite. UA-C023-ATTACH
  optional/deferred; UA-OMO-VERSION fulfilled. STOP/mode/owner/roles unchanged.

Latest review: `reviews/review-RE-C324.md`. Default verifies bridge and
transition, aligns STATE, activates and acknowledges one verified C324
reporter before the durable begin of 2203.
