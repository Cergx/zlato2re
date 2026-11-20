<!-- re-plan {"cycle_id":"RE-C336","revision":2,"status":"active","type":"Connected Journey travel integration","global_milestone":"G4","baseline_iteration":2215,"review_baseline":2216,"N":1,"latest_review":"reviews/review-RE-C336-r1.md"} -->

# RE-C336 r2 — Choose an active cave-exit endpoint before walking

## Outcome and accounting

Leave the resumed l21_2 cave by moving the Player into the active
authored exit mask, then carry the Journey through l10_5 to l10_1.
Iteration2216 demonstrated that exact path, but only validates the
mask after walking and applies that rule to unrelated scheduled exits.
Complete the same outcome by making mask membership a planning input
for this edge and preserving other exits' behavior. Cycle baseline
2215, review baseline 2216; N1, next and review by 2217. One completed
start is already counted; hard maximum ten unique starts. Begin durably.

## Dependent work

1. Bind just `l21_2/tg_exit_L10_5.scr/L10_5/L10_5_e_L21_2`.
   Reuse C334's `runs/iteration2214-c334/preflight.json`: `trigger_4.csx`,
   client-map rectangle `[1030,3126,339,116]`, representative `(1125,3128)`,
   landing cell `(42,48)`, direction 4. Use the earned schema21 document
   `runs/c255-acq-20261120T221954Z-22096-782300/c335-shots/c335-cave.journey`
   (SHA-256 `99b4282bf22de690aad73ea2a39ab75c76d7b4c4616ad3076a75dbe906e60a84`)
   from `(1182,3046)`. Reuse the ordinary exit resolver and resolve the
   exact packaged mask once for candidate generation. Use existing
   point-policy semantics and ordered bounded cardinal search; an
   endpoint must be both an active mask pixel and Player-footprint clear.
   Keep no-route, bounded search limit and source read failure distinct.
2. Bind the chosen endpoint to the actual arrived XY. For this exact
   scheduled edge, retain live row and mask revalidation, refusal before
   travel, and use the actual Player XY for handoff. Preserve pre-C336
   scheduled handoff behavior for all other exits and leave **Take** and
   point-selected map actions unchanged. No per-anchor mask decode, wider
   mask, snap, new admission, schema change or instant Take fallback.
3. Establish a fail-closed acquisition method **before** any new
   desktop run. Gate each root/Toplevel, focus, input, pump and
   capture; verify owned HWND/PID before focus/effect, foreground
   where relevant and idle/user-activity at the required boundaries.
   Use target-window capture if capturing pixels. Do not reuse the
   C334/C335 lift/focus/pump-before-check helper or rectangle capture
   as target isolation. If the gate denies, continue background-safe
   source/consumer work without desktop effects; no skip or loader
   substitute counts as graphical acceptance.

## Intended consumer acceptance

- A distinguishing planner control must present a clear, reachable
  off-mask anchor that outranks a clear, reachable hit by footprint-only
  ranking. The cave planner must exclude the miss before search/handoff,
  not walk to it and refuse late. Exercise the exact packaged mask on
  the earned route; a small deterministic fixture may isolate the
  ranking distinction, but does not substitute for the packaged consumer.
- From the pinned resume, use **Approach selected exit** on the live
  cave row. Join positive movement, the chosen active/clear endpoint,
  the actual arrived Player point read at the handoff boundary and the
  one `L10_5_e_L21_2` install at `(510,436)`. Retain the same-row reached
  arrival refusal, source endpoint/selection/progress and same-Approach
  retry without Take substitution. Distinguish an arrived non-hit from
  a representative hit at the consumer boundary; `(0,0)` queried
  separately is not that control.
- Preserve ordinary scheduled l1_2→l1_1 with its existing representative
  handoff semantics (prior arrived XY differs). Check that this policy
  is not changed by the cave selector/guard; no replay of the full
  Guardian route. Keep the live l10_5→l10_1 onward Take to
  `L10_1_e_L10_5` `(174,1282)` with exact `532×1`, `812×1000` and both
  earned scalars. Reuse r1's retained positive onward record where its
  contract is untouched; no repeat of C332 play or C335 persistence.
  Exercise the changed behavior and its intended consumer, not a suite.

## Limits and review

- PORT_ONLY movement-to-exit integration, not native trigger timing
  or collision parity, arbitrary travel, a generic footprint/trigger
  policy, new actor/quest behavior or checkpoint coverage. If the
  source-supported route cannot reach a clear hit, preserve the
  decisive bounded blocker; do not promote explicit Take instead.
- Review at N or early on achieved outcome, material invalidation,
  necessary protected-file change, or repeated equivalent failures
  with no useful in-plan alternative. Repair local methods in-cycle.
- No user prerequisite; `UA-C023-ATTACH` optional/deferred,
  `UA-OMO-VERSION` fulfilled. Honor STOP, mode, owner and protected inputs.

Latest review: `reviews/review-RE-C336-r1.md`. Verify specialist
execution and `reviews/transitions/RE-C336-r1-to-r2.json`, then use
`verify-revision` and `revise`. Preserve all reports; no closed-cycle
activation or reporter. Align STATE/NEXT before beginning 2217.
