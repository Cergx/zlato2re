<!-- re-plan {"cycle_id":"RE-C078","revision":4,"status":"active","type":"Explicit calculated clock hold/resume in the existing foreground-free Kotar terminal with enqueue-time Journal dating","global_milestone":"G1","baseline_iteration":1329,"review_baseline":1337,"N":2,"latest_review":"reviews/review-RE-C078-r3.md"} -->

# RE-C078 — Hold and resume the calculated clock in the existing Kotar terminal

## Coherent outcome and accounting

In the EXISTING foreground-free Kotar terminal, ordinary `clock`,
`clock hold`, and `clock resume` commands expose the calculated clock:
status observes without publishing new gameplay state; hold freezes
modeled time through its action; resume restarts it without charging held
elapsed or redating earned rows. Earned source-backed Kotar owner/item/
Journal state while held keeps its enqueue-time dating; after resume the
session continues retained repeat without duplicate items/registrations.

C078r4/G1/N2 FINAL, original baseline1329, review baseline1337; eight COMPLETED starts/reports1330-1337 preserved, none unfinished; first1338, review-by1339; mandatory honest close at10/10.
N3 is one dependent-outcome review interval, not three mandatory microtasks; hard
maximum10 unique starts, including failed/interrupted/research-only work. Review
early only for achieved outcome or protocol material-route/safety criteria.

C077 CLOSED PARTIAL finalr4,1320–1329=10/10,all canonical COMPLETED,acceptance
false/project false; no extension or renamed acceptance. C077's parked load
matrix stays parked. C053 CLOSED PARTIAL stays unchanged; this reuses supported
clock behavior without upgrading it.

## Required reuse and producer/implementation dependencies

Use `replay/kotar_terminal.py`, existing `GameClock.hold_at/start/update`,
`_close`'s shared preparation/drain seam, and the strict active-clock
checkpoint contract. No new clock arithmetic, synthetic date setter, forced
wait command, timer thread, GUI import, native runtime, or whole-world pause
model.

1. Establish the terminal's advancing-action/tick boundaries and held
   save/load semantics before editing. Status observes without publishing
   new gameplay state; any running projection and its sample tick are
   explicit. Hold accounts through its action with hold_at; resume refreshes
   last_tick with start. Publish only after successful computation.
   Duplicate hold/resume and malformed commands preserve state rather than
   silently charging elapsed or resetting a held date.
2. Existing checkpoint semantics stay: held save refuses under the current
   codec, retaining prior bytes/live state; after resume explicit save/fresh
   startup resume retains represented calendar and earned dated rows.
   Existing explicit load can replace a held live session with the
   checkpoint's active clock; document that replacement instead of promising
   hold persistence or changing the schema. Quit/EOF/status/hold/resume
   never autosave.

These are dependent checkpoints, not a prescribed iteration split. Default may
repair local queries/harnesses and follow in-plan dependencies without review.

## Observable intended-consumer acceptance

Create ONE explicit gate→ordinary-command→independent-observation map before
running. Use actual configured source inputs and real stdin/stdout children;
passive snapshots may observe boundaries, not replace run()/dispatch/loader.

- Drive actual configured source choices in one real stdin/stdout child:
  hold, observe separated stable held boundaries, complete a generated earn,
  inspect owner1019 and dated root482/child483, resume and demonstrate
  advancing modeled time plus retained321A without duplicate
  items/registrations or row redating. Observe the entire clock and unrelated
  supported gameplay, not output labels alone; distinguish legitimate running
  tick advancement. Use actual monotonic samples for acceptance, existing
  deterministic clock tests for arithmetic.
- Exercise one real hold/resume computation edge with connection-only
  fail-once withholding, complete old-state preservation, exact callable
  restoration and identical SAME-child ordinary-command retry. Independently
  remove a required source at its configured owned project-copy path for
  actual startup refusal, restore exact SAME-path bytes and run the ordinary
  held-earn route freshly; do not replace the resolver or reset caches.
  Verify the populated copy map and immutable input integrity. Retain unique
  failed attempts.
- ONE finite final product/observer revision joins commands, live
  observations, streams/exits and actual consumed product/observer/admission/
  resource pins before first/after last child. Retain failed attempts without
  overwrite. No fixed check/process quota, general observer framework or
  exhaustive unrelated-input audit.

Unit/suite passes alone are not consumer acceptance. Parent runs relevant checks
after owners finish. Optimization UNMEASURED; no speculative speedup/cost claim.

## Boundaries, transition and continuation

Calculated CAPTURED/ADMITTED/PORT_ONLY only; no native world/save/Load Game,
natural actor admission, movement/camera, GUI/desktop, audio, combat/trade/travel
or general VM expansion. No native game/debugger/input needed for this outcome.
Use existing Python technology and resolved automation.host_paths. Guard every
intentional output inside project_root/outside immutable roots; source/file
interventions ONLY owned project copies, no runtime changes.

No user-only prerequisite/new approval/free-desktop gate. UA-C023-ATTACH remains
optional/dormant; UA-OMO-VERSION fulfilled. STOP/pause/mode/single-primary,
ownership/accounting/protected inputs, selected native driver and specialist
routes unchanged; only operator clears STOP. LOOP unchanged.

Latest review: `reviews/review-RE-C078-r3.md` (revise_approach, r4/G1/N2 FINAL,
review baseline1337, next1338, review-by1339; starts/reports1330-1337
COMPLETED preserved). Verbatim r3 plan and pre-revision reports under
`reviews/archive/RE-C078/`; revision closure and review verification there.
In-cycle revision receipt LAST:
`reviews/transitions/RE-C078-r3-to-r4.json`.

Default verifies the revision receipt with `verify-revision`, aligns factual
Iteration1337/ONE NEXT to C078r4/G1/N2 baseline1329/review1337, 8/10 consumed,
0/2 interval, first1338/by1339, then revises. No REPORTS reset, no activation,
no closed-cycle reporter. Pending review blocks new RE until applied. Reviewer
does not edit STATE/status/RESULTS_RU/product/evidence, apply, dispatch, run
RE/tests/builds or commit.
