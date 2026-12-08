<!-- re-plan {"cycle_id":"RE-C307","revision":1,"status":"active","type":"Calculated journey nearby dialogue admission","global_milestone":"G1","baseline_iteration":2174,"review_baseline":2174,"N":3,"latest_review":"reviews/review-RE-C306-r1-close.md"} -->

# RE-C307 r1 — Keep nearby interaction usable when its first frame is refused

## Outcome and accounting

The calculated Journey's **Open / nearest speaker** button and panel Return
action share `journey_open_or_choose`. The callback invokes `walk_go` and
`walk_open`, then `render_journey_panel` catches a compose exception without
rolling back the opened page. A refused first frame can leave a hidden live
page that blocks Step and causes a repeat Open to skip `walk_open`. Show the
refusal without admitting an invisible conversation; the same nearby action
can then open a usable authored page.

Cycle and review baseline 2174; N3, first 2175, review by 2177 before 2178.
Latest review: `reviews/review-RE-C306-r1-close.md`.

## Consumer acceptance

1. Enter the actual calculated Journey launcher at fresh `l1_3`. Use the
   already-in-reach packaged Kotar placement (spawn 3354,643; actor284,68)
   and actual **Open / nearest speaker**. At the first-page compose, restore
   the exact callable and refuse once after a real opening. On the old
   implementation distinguish an invisible live page from a domain refusal
   or an already visible open page.
2. On the repaired implementation, repeat the same reached refusal. The
   installed closed frame and absence of reply controls remain; no hidden
   live view or delivery, changed walker position on this in-reach route, or
   leaked entry effects (owner/committed values, requests/diary, party/policy).
   Refusal is visible. Without Restart, invoke the same button on the same
   panel. Observe a new domain open for the same packaged speaker, published
   page16546 and live controls, and invoke its offered 13649 to page12711.
3. On the same supported fresh route without a fault, the existing Return
   binding admits the same nearby page and offered play. Distinguish a gated
   generated Tk event from physical input; a direct callback invocation is
   not proof of key admission.

## Dependent work

1. Bind the callback through packaged nearest placement, `walk_go`,
   `walk_open`/`select_speaker`, and first `prepare_journey_panel` compose.
   Reuse the existing fresh route and one-shot restore-before-raise pattern;
   capture the old hidden-page consequence at the real button.
2. Repair that publication boundary in the shared nearby callback, restoring
   the pre-open state if the first frame refuses. Account for entry-page
   effects in `PlacedSession.open`; dismissal alone is not a rollback of an
   effectful open. Reuse the existing transition state where it fits.
3. Verify same-panel retry and authored play at the real caller and Return
   on the repaired viewer; record the supported scope in usage notes. No
   full-suite or proof-only replay. Optimization UNMEASURED.

## Boundaries and review

PORT_ONLY calculated nearby interaction. No change to native/captured
admission, dialogue graph data, C294 scheduled Go or C306 Dismiss semantics.
Do not add a movement path or expand nearest range. Do not infer general
publication atomicity, native parity, or side-effect coverage beyond the
observed projection and inspected rollback. No protected input change.
Use existing away/idle/foreground gates for desktop work, abort on activity;
while attended use only background-safe work. UA-C023-ATTACH remains
optional/deferred and UA-OMO-VERSION fulfilled.

After verified C307 activation, C306 reporter acknowledgement and live
STOP/owner/workflow preflight, `begin --iteration 2175` before substantive
work. Review on achieved outcome, material route invalidation, or by 2177
before another start.
