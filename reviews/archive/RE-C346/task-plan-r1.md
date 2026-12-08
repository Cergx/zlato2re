<!-- re-plan {"cycle_id":"RE-C346","revision":1,"status":"active","type":"Royal exchange item-showing response","global_milestone":"G4","baseline_iteration":2226,"review_baseline":2226,"N":4,"latest_review":"reviews/review-RE-C345.md"} -->

# RE-C346 r1 — Play the King's response to the Hero showing carried items

## Outcome and accounting

Take P251's actual item-showing offer 13504 from the earned amulet-request
state. Deliver its first authored response and play the next offered action
using the real Hero owner. If a different owner state is required to reach
the exchange response, bind and use one actual item producer. C345's reopen
is input, not acceptance. Baseline/review baseline 2226; N4, first 2227,
review by 2230 before starting 2231. Hard maximum ten unique substantive
starts, including failed, research-only and interrupted starts.

## Dependencies and work

1. Reuse the earned file pinned in
   `runs/iteration2226-c345/c345-amulet.json`
   (`81e689c3ec07cbd5dcaf9615ede0c13ee38d1e2a1d055ec8dd483ba2cb47192d`).
   Start the ordinary `python -m replay.placed_terminal --walk --resume-checkpoint <paid2>`;
   use the recorded l10_2 and exact palace-mask route, then the live P251
   offers through 13497 → 9015 → 13499 and `open`. At page 13503, record
   the actual 13504/13505 offer mapping and live owner before taking 13504.
   Retain the first reached result or refusal, not a standalone evaluator probe.
2. Bind 13504's executed nodes and operands in
   `scripts\dialogs\scen1\l10_2_1.p251_king.d251.age.cs` with existing package
   and CScript readers. Name the exact item/owner predicate, response and
   effect if present; do not infer a transfer from the reply text. Reuse the
   existing live-owner/effect consumer for supported calls. Bind any new
   handler, input and output before porting the minimum required behavior.
3. If paid2 lacks a qualifying item and a distinct positive outcome depends
   on it, follow one evidenced authored producer through to live Hero
   ownership before reusing the exchange offer. Page 9015 names Konal in
   Vega; `evidence/native-globalmap-mappings.json` maps Vega to L14_1 with
   L14_2/L14_3. Neither fact identifies a usable entry, item, producer or
   route. Consult applicable legacy code read-only as a lead; verify any
   required placement, entry and reader against substantive sources. If no
   supportable producer/route can be bound, retain the exact missing input
   and play the paid-owner outcome and 13505 control; close partial if the
   distinguishing positive remains unavailable. Do not expand into a
   world-map implementation or a standalone producer census.
4. Complete the actual 13504 consequence and next offered action in the held
   loop; join the published response and any effects to the real owner and
   request ledger. Test only a reached, newly changed preparation boundary
   if implementation is needed; preserve the offer and owner on refusal and
   retry the identical action without duplication.

## Intended consumer acceptance

- Ordinary offered 13504, authored result visible and first continuation
  played. Compare the earned paid owner to the source-bound requirement and
  contrast against 13505. If the source defines an ownership-dependent
  alternate result, show the discriminating state from its actual producer
  and play the corresponding offer; report the exact missing source or
  consumer if unavailable, without treating the control as the positive.
- Record live before/after Hero rows, sole P543 recipient, Colonel/P551,
  L06 and ordered requests. Attribute only observed authored changes, leave
  paid2 byte-identical, and preserve the separate 13484 → 13500 behavior.
  No forced page, injected eligibility/ownership, grant, guessed item ID,
  save profile, quest installation or claim of an exchange not executed.

## Limits and review

- PORT_ONLY unless independent original-runtime evidence exists. Default
  background-safe; no desktop launch/foreground/input/capture without the
  live STOP/owner/away/idle and target-window gates. Authoritative/legacy
  roots remain read-only. No general quest, commerce or native-parity claim.
- Review at N or early on achieved outcome, materially invalid route/scope,
  protected-file requirement or equivalent failures with no useful in-plan
  alternative. No user-only prerequisite. Optional `UA-C023-ATTACH` deferred,
  `UA-OMO-VERSION` fulfilled; STOP/mode/owner/roles unchanged.

Latest review: `reviews/review-RE-C345.md`. Verify specialist execution and
`reviews/transitions/RE-C345-to-RE-C346.json`, align STATE and activate;
await one verified C345 closed-cycle reporter before beginning 2227.
