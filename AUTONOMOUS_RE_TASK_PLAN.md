<!-- re-plan {"cycle_id":"RE-C343","revision":1,"status":"active","type":"Playable palace approach and dialogue","global_milestone":"G4","baseline_iteration":2223,"review_baseline":2223,"N":4,"latest_review":"reviews/review-RE-C342.md"} -->

# RE-C343 r1 — Walk into the palace from the paid Journey

## Outcome and accounting

Carry the earned paid Journey through the exact `l10_2 → l10_2_1` handoff,
walk to and play one placed palace dialogue, then return to `l10_2` with the
carried progress intact apart from any sourced reply effect. This is a new
walking destination, not support for another save profile. Baseline/review
baseline 2223, N4, first 2224, review by 2227 before any 2228 start; hard
maximum 10 unique starts. Begin durably; count failed/interrupted starts.

## Dependencies and work

1. Reuse `runs/c255-acq-20261121T000948Z-13404-338000/c342-shots/c342-paid2.journey`
   (`81e689c3ec07cbd5dcaf9615ede0c13ee38d1e2a1d055ec8dd483ba2cb47192d`).
   Establish ordinary `--walk --resume-checkpoint` on that exact Commander
   context or use the already supported held Journey Load if the desktop gate
   passes. Do not synthesize owner/state or rerun the cave/payment prefix.
   Use the existing `l10_1`/`tg_exit_L10_2.scr` edge. C194's retained
   `runs/iteration1911-c194/canonical/child.out:58–62,85–92` binds the
   nonwalking route: `l10_2`/`tg_exit_L10_2_1.scr` to `L10_2_1_e_L10_2`
   `(152,304)` direction 0, then `l10_2_1`/`tg_exit_L10_2.scr` to
   `L10_2_e_L10_2_1` `(38,64)` direction 5. This does not prove a walking
   handoff. Capture the actual current walk refusal before changing it.
2. Through existing packaged resolvers, bind both live exit rows, mask
   points, exact `.sef` entries, configured `.lvl`/lightmap and clear
   Player center landings. Bind one reachable single-player palace speaker
   and one offered reply using live placement, dialogue member and the
   current carried state. Inspect P253 guard first; P251/P252 are bounded
   alternatives only if actual placements, paths and supported replies
   resolve. `evidence/pak-content-manifest-20261004.json:3907–3927` gives
   member leads, not placed admission. Retain the source digests and exact
   failed dependency if any; no guessed fallback geometry or dialogue.
3. If those inputs close, admit only
   `('l10_2', 'tg_exit_L10_2_1.scr', 'l10_2_1')` through the shared walk
   listing/transition gate. Reuse staged scene/Player installation and
   existing interaction. The exact reverse targets already-supported
   `l10_2`; prove it, don't broaden the allowlist. No new world/save schema,
   generic portal, actor injection, route-wide refactor or additional edge.
   Local resolver, guard or harness repairs within this outcome do not
   require another review.

## Intended consumer acceptance

- In one ordinary `placed_terminal.py --walk` lifecycle (or compliant held
  Tk Journey), restore the earned paid state, use the current source exits
  and the exact mask-gated forward action (`exit-select` with a resolved
  active point or actual equivalent Journey Take). Observe the new scene,
  exact entry/facing and computed clear Player XY; do not substitute C194's
  nonwalking `travel` receipt, force a position, or call a private installer.
- Walk positive legal steps in the destination to the resolved speaker.
  Open and consume an actual offered reply; compare live owner (`532×1`,
  `812×995`), sole P543 recipient5, Colonel/P551, requests and source bytes
  across travel and compare the reply's actual authorized delta separately.
  Return via the live `tg_exit_L10_2.scr` row to exact `L10_2_e_L10_2_1`
  and show working destination walking. No replay of P543 payment.
- Observe one reached destination-preparation refusal while attempting the
  new edge, followed by the identical action succeeding on the same
  receiver. Compare the source scene/walker, entry/XY, page, carried state
  and selected source; retain the exact input bytes. If preflight fails at
  a necessary asset, geometry or script dependency, retain a controlled
  exact blocker with a known working edge control rather than a fake map,
  unchecked admission or fixture-only completion.

## Limits and review

- PORT_ONLY. No native/captured admission, trigger/landing parity,
  native quest or general palace progression. Terminal acceptance does
  not assert graphical/physical-input coverage.
- Stay background-safe by default. Do not run the C342 Tk helper. If
  exercising the Journey UI, pass live STOP/owner/away/idle gates before
  root/child creation; bind target HWND/PID/foreground/focus before
  effects/actions and pumps, abort immediately on real activity, and
  capture only the target. If refused, continue background checks and
  record GUI unverified. No user prerequisite; `UA-C023-ATTACH`
  optional/deferred, `UA-OMO-VERSION` fulfilled.
- Review at N or early only on achieved outcome, material route/scope
  invalidation, protected-file change or equivalent failures with no
  useful in-plan alternative. STOP/mode/owner/roles unchanged.

Latest review: `reviews/review-RE-C342.md`. Verify specialist execution and
`reviews/transitions/RE-C342-to-RE-C343.json`, align factual STATE and
activate; await one verified C342 closed-cycle reporter before 2224.
