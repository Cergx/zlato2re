<!-- re-plan {"cycle_id":"RE-C077","revision":4,"status":"active","type":"Atomic in-process Kotar checkpoint load with owner and Journal continuity","global_milestone":"G5","baseline_iteration":1319,"review_baseline":1327,"N":2,"latest_review":"reviews/review-RE-C077-r3.md"} -->

# RE-C077 — Load a settled Kotar checkpoint into the existing live terminal

## Coherent outcome and accounting

In the EXISTING foreground-free Kotar terminal, an explicit ordinary `load`
replaces a progressed settled closed session from its configured checkpoint path,
then continues owner/item inspection, dated Journal and supported source repeat
progression in the SAME stdin/stdout process. Fully prepare and verify privately;
failed preparation preserves the complete old live state, identities, configured
destination and retained good checkpoint bytes. Exact restoration permits the
SAME ordinary command to retry in the SAME process.

C077r4/G5/N2, original baseline1319, review baseline1327; eight COMPLETED
starts/reports1320-1327 preserved, none unfinished; first1328, review-by1329.
N2 is the FINAL interval maximum: the cycle then stands at most10/10 and must
close honestly; no further extension. Review early only for achieved outcome
or protocol material-route/safety criteria.

C076 CLOSED COMPLETED finalr5,1310–1319=10/10,all canonical COMPLETED,acceptance
true/project false; no extension or renamed acceptance. C065's accepted Kotar
startup resume is reuse, NOT this live replacement capability. C058 restart,
C062 movement and all other parked outcomes stay parked; no retroactive upgrade.

## Required reuse and producer/implementation dependencies

Use `replay/kotar_terminal.py`, strict `kotar_checkpoint.py`, its existing
KotarSessionCheckpoint and actual `_kotar_checkpoint_resource_blobs`, configured
PAKs/name anchors, current-owner inventory, quest/diary registrations, GameClock,
DialogueDelivery and calculated Kotar close/repeat seam. No parallel codec,
consumer, seeded wallet/item/quest fixture or GUI import.

1. Establish the COMPLETE existing persisted-to-live contract before editing:
   format/schema/profile/resources; owner binding and owned records; script
   state; quest/diary roots/children, notifications/pending state; calendar and
   codec-defined fresh process-local tick/delivery/presentation/admission phase.
   Inventory every live field replaced versus intentionally retained. Preserve
   represented calendar, do not substitute a fresh game clock or duplicate the
   earned1019/dated Journal482. Current `_restore` incrementally assigns fields;
   reusing it directly on the live object is not atomic preparation.
2. Privately load/decode/admit a complete replacement with the existing codec.
   Resource identity must use current actual configured inputs, not stale Pak
   objects retained from startup. Share startup-resume and explicit-load
   preparation/publication where practical, migrating affected callers cleanly.
   Complete fallible work BEFORE publication; do not rely on rollback, mutate
   live owner/quests/diary during preparation, nest main(), reset private caches
   or replace the whole resolver. Use ordinary load with no path argument,
   configured destination unchanged, and existing closed/settled eligibility.
3. Integrate help/command dispatch and README contract. Quit/EOF/inspect/journal/
   load never save; only explicit save writes. No native Load Game claim.
   Existing source standard/early-farewell routes, retained321A repeat, owned
   inspection, save/startup resume and invalid-choice behavior must remain.
   Add deterministic observing regressions only for actual consumer-visible
   replacement/refusal/duplicate boundaries, not wording/wiring/source text.

These are dependent checkpoints, not a prescribed iteration split. Default may
repair local queries/harnesses and follow in-plan dependencies without review.

## Observable intended-consumer acceptance

Create ONE explicit gate→ordinary-command→independent-observation map before
running. Use actual configured source inputs and real stdin/stdout children;
passive snapshots may observe boundaries, not replace run()/dispatch/loader.

- Reach supported `closed_initial` via generated source choices with owner
  item1019/1, dated Journal482/child483 and real script state. Save explicitly.
  Progress to `closed_repeat` via retained321A; ordinary load must replace that
  progressed live session with the saved `closed_initial`, including owner,
  script, quest/diary/calendar values and closed presentation/admission state.
  Immediately inspect owned1019 and Journal, replay321A once, and verify no
  duplicate item, registrations or rows. Load again while already closed and
  continue; also prove loading a saved `closed_repeat` refuses a further repeat
  without state change. Source-distinct early-farewell continuation stays usable.
- Join every represented field to writer snapshot→exact saved document→loaded
  snapshot; separately assert intentionally fresh/rebased locals and retained
  configured destination. Assert immediate FULL snapshots/strong-held identity
  tokens around refusals, not printer substrings or selected fields alone.
  Calendar compares at observed save/load boundaries; name any legitimate tick
  advancement rather than weakening unrelated invariants. If a fresh reader is
  used, persist continued bytes BEFORE it overwrites the configured path.
- Reach ONE actual post-decode/pre-publication preparation edge with a fail-once
  connection-only fault. Observe unchanged complete old owner/script/quest/diary/
  clock/delivery/phase state, identities/destination and good bytes; restore the
  EXACT callable, retry identical ordinary load in SAME child, continue source
  repeat/inspection. No fault before the relevant producer or fake loader.
- Independently remove a required source at its real configured project-copy
  path AFTER live-session establishment, keep the actual resource producer
  connected, observe real load refusal/complete preservation, restore byte-exact
  SAME path, retry identical ordinary load SAME child and continue. Pin a
  populated expected copy map and verify all copied bytes; immutable originals
  untouched. Do not rely on startup failure alone or an isfile assertion.
- At the configured checkpoint path exercise missing, corrupt/truncated,
  wrong-resource and incompatible/contradictory candidates. Preserve retained
  good bytes and complete live state on refusal, restore exact SAME-path bytes
  and retry in the same loop. Active-page/malformed load with an existing good
  file refuse without state/file mutation. No alternate bytes provider.
- ONE finite final product/observer revision joins the above ordinary paths:
  argv/PIDs/stdin/stdout/stderr/exits, full boundary/lifecycle observations,
  execution pre-FIRST/post-LAST finite consumed-code/config/resource/observer
  pins, and independently observed runner AND finalizer exits/stream hashes.
  Retain failed attempts without overwrite. No fixed check/process quota,
  general observer framework or exhaustive unrelated-input audit.
- r2 completion gates (verified r1 review `reviews/review-RE-C077-r1.md`):
  fully prepared publication instead of incremental `_restore`; complete
  state/identity observations and saved-document-to-live joins; explicit
  `closed_repeat` load/repeat refusal with standard-route coverage; successful
  same-loop retry after EACH invalid-file restoration; actual Kotar
  admission-input pins and retained attempts; corrected observer provenance.
- r3 completion gates (verified r2 review `reviews/review-RE-C077-r2.md`):
  join LOADED LIVE snapshots to saved documents (not documents alone);
  a genuinely contradictory but decodable candidate; a NEW final
  ordinary-loop envelope on the repaired product proving complete
  preservation, route coverage, and actual admission-input pins.
- r4 FINAL gates (verified r3 review `reviews/review-RE-C077-r3.md`,
  close-or-stop at10/10): complete live-state joins/preservation on every
  route; a preparation-edge (not apply-entry) fault; immediate per-case
  retries; missing ordinary routes; corrected admission-input pins.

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

Latest review: `reviews/review-RE-C077-r3.md` (revise_approach, r4/G5/N2,
review baseline1327, next1328, review-by1329; starts/reports1320-1327
COMPLETED preserved). Verbatim r3 plan and pre-revision reports under
`reviews/archive/RE-C077/`; revision closure and review verification there.
In-cycle revision receipt LAST:
`reviews/transitions/RE-C077-r3-to-r4.json`.

Default verifies the revision receipt with `verify-revision`, aligns factual
Iteration1327/ONE NEXT to C077r4/G5/N2 baseline1319/review1327, 8/10 consumed,
0/2 interval, first1328/by1329, then revises. No REPORTS reset, no activation,
no closed-cycle reporter. Pending review blocks new RE until applied. Reviewer
does not edit STATE/status/RESULTS_RU/product/evidence, apply, dispatch, run
RE/tests/builds or commit.
