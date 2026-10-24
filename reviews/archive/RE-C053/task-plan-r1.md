<!-- re-plan {"cycle_id":"RE-C053","revision":1,"status":"active","type":"calculated clock hold/resume integration","global_milestone":"G1","baseline_iteration":1199,"review_baseline":1199,"N":4,"latest_review":"reviews/review-RE-C052-r3.md"} -->

# RE-C053 — Explicit calculated-calendar pause/resume in ordinary L1_3

## Coherent outcome and accounting

Expose an accessible, explicitly labelled calculated-clock hold/resume action
and live calendar/status in the existing ordinary L1_3 player. Connect the
existing native-derived GameClock.stop/start/update semantics to the actual
session and enqueue-time quest dating. Running→held→running must freeze the
eight public calendar words while monotonic time advances, then resume without
charging the held interval. This is clock-only control, NOT native whole-game
pause, a keyboard feature, an automatic dialogue pause or a C052 continuation.

C053r1/G1,N4,baseline/review1199,zero starts;first unused1200,review by1203
or a standing early criterion. Four is a maximum,not a quota. Count every
unique substantive begin,including failed/interrupted/research-only work;
hard cycle maximum10. No new RE until authentic review/transition activation
and ONE closed-C052 reporter are verified and acknowledged by default.

C052 CLOSED PARTIAL finalr3/G6,1190–1199=10/10,all ten PARTIAL reports,
no unfinished/failed/interrupted/research-only iteration IDs. Original
baseline1189,final review1196/N3,intervals4+3+3;acceptance_met:false.
Finalr3 plan/all ten starts/reports archived verbatim before reset. The original
joined BOTH-scale Journal keyboard/focus/recovery/continuation/clean-exit matrix
is unmet.1197 scale1 active-dialogue refusal is supported;HUD delivery cause
UNKNOWN,not a refuted path or proven product regression.1198/1199 added no
viewer run or production change. No C052r4,renamed Journal matrix,input-delivery
diagnostic campaign or retrospective acceptance. C051/C048/C047 stay completed
within their own limits;older partial campaigns stay partial. Project incomplete.

## Concrete anchors and necessary reuse

- replay/game_clock.py: GameClock.snapshot returns eight public calendar words;
  stop returns inactive;update/advance do nothing while inactive;start(tick_ms)
  reactivates and rebases last_tick. Reuse this immutable model,not a second
  clock or calendar implementation.
- evidence/product-iteration-926.json and retained runs/iteration926-integration/
  native_clock_oracle.py/native-clock-oracle.json/verify.py record default-rate,
  startup,calendar/tick and stop/start-baseline contracts and independent
  native-byte/model comparisons. This is native-derived arithmetic,NOT native
  user-pause dispatch,automatic modal pause or live scheduling parity. Verify
  which retained oracle paths remain executable before reuse;repair local
  query/API drift without reopening broad native input research.
- replay/input_play.py: actual game_clock session state,clock_tick polling,
  clock update immediately before calculated Kotar quest enqueue,live diary
  consumer,clock.active checkpoint predicate and resource-scene invalidation.
  Audit every affected caller before editing;do not bypass checkpoint admission.
- Existing ordinary admitted Kotar progression supplies the real owner,
  deferred requests and earned dated diary;product926 and1194 provide independent
  content/date references. No seeded roots,manually assigned calendar words,
  captured date as implementation input or fresh-clock substitution on resume.

The decision to expose clock-only controls,wording,placement,poll cadence and
continued UI/event-turn processing are PORT_ONLY. Do not call this native Pause
or freeze world movement,AI,audio,dialogue or request delivery by implication.
No native user-pause contract is needed to expose this independently supported
calculated subset honestly. A later full simulation-pause capability is separate.

## Dependent work and checkpoints

1. **Close the required clock/caller contract,then implement when ready.**
   Reuse existing stop/start oracle and trace live polling,enqueue,checkpoint
   and scene invalidation. Specify pause-boundary accounting: charge running
   elapsed up to the actual hold action,then stop;resume rebases the same clock
   at the current monotonic tick before its next update. Repeated hold/resume
   must not recreate a clock,duplicate an after callback or charge paused time.
   Preserve current default-rate/calendar quirks rather than normalizing them.
2. **Integrate one ordinary consumer.**
   Add/extend the existing accessible primary controls with explicit calculated
   clock status and hold/resume. Actual controls read/write the same session
   clock consumed by ordinary enqueue;no second loop,synthetic elapsed source,
   keyboard binding or generic action framework. Unsupported/no-live-session
   controls are disabled/refused,not supplied a default clock. Keep checkpoint
   admission disabled while inactive;ordinary supported resume restores its
   prior eligibility without broadening the checkpoint contract. Scene change
   must invalidate the clock controls along with the existing session,not leave
   a stale timer/status pretending the old session continues.
3. **Verify the actual intended consumer on one finite final revision.**
   In real Tk mainloops at fitted scales1/2,use actual pointer actions on the
   ordinary visible controls,not button.invoke/direct callback calls. Observe
   running calendar advance;hold;multiple natural polling turns with monotonic
   elapsed and unchanged eight words;resume;advance without a held-time jump;
   a second hold/resume cycle. Retain elapsed intervals and independent
   expected-clock calculation/native-derived oracle comparisons;asserting only
   active=False or a label string does not prove held time was excluded.
   Through ordinary admitted Kotar choices while the calculated clock is held,
   produce the earned diary and verify enqueue used the held date and normal
   event-turn processing still delivered the requests. Resume must not re-date
   those records. Independently compare packaged text/retained date references;
   snapshot script/owner/items/RNG/quest/diary/delivery and camera fields around
   hold/resume alone. Expected progression effects are compared separately,
   not wrongly asserted absent. No clock/date injection to force a date boundary.
4. **Prove causal connection and required-input refusal,not just appearance.**
   Separately disconnect ONLY the hold-control→clock-stop connection in a
   retained observing arm:actual control input must fail the frozen-calendar
   criterion while ordinary event-loop polling remains alive. Restore the exact
   connection and retry through the same visible control in the SAME session.
   Do not replace the whole dispatcher,timer or GameClock model. At the actual
   live-session producer,exercise ordinary resource-scene invalidation and prove
   clock controls/status refuse/disable without recreating the previous clock
   or changing old earned records. Recover through existing supported ordinary
   L1_3 initialization,using a fresh viewer session if that is the only supported
   route;do not invent in-place world restore or construct a clock in the harness.
   Verify ordinary Journal read-only access and supported dialogue continuation;
   do NOT import C052's unresolved keyboard/focus matrix. Finish BOTH scales
   with visible Quit,normal mainloop return,destroyed root,zero callback errors
   and verified owned-input/cursor/foreground cleanup.

## Observable acceptance and limits

Completed requires the integrated ordinary user capability and the finite
BOTH-scale causal/required-live-input/ordinary-continuation proof above.
Retained clock arithmetic alone,fixture dates,label changes,synthetic input,
test callback echoes or a harness-only stop are intermediate,not completion.
Calendar words and monotonic ticks must be recorded distinctly. A normal
event-loop delay is not native scheduling parity;do not claim full simulation
pause or a CPU/time/cost improvement. Comparative optimization is unmeasured.

Keep one retained recipe with distinct scale/arm/attempt outputs,actual input
and realized widget receipts,finite relevant code/source pins before/after and
live state comparisons. Observe actual Tk pointer delivery before attributing
an input failure;1197's missing receipt is a method lesson,not a C053 work item.
Do not rerun successful consumer paths merely to repair summary formatting.
Preserve every failed attempt and separate-finalizer limitation.

After implementation,update replay/README.md with exact clock-only behavior,
controls,source reuse and PORT_ONLY limits. Permanent tests only for plausible
consumer-visible clock boundary/non-mutation/refusal/recovery invariants;actual
consumer proof remains required. No general harness or new scheduler.

## Boundaries, review and safety

No C052 completion effort,Journal shortcut/focus/event-delivery repair,new HUD
action,tooltip or keyboard system. No native whole-game pause/input hunt,
speed controls,calendar rewrite,save/world restore or renderer/audio changes.
No reopening C050 money/actor,C049 trade,C039 weight,C040 effective attributes,
C042 checkpoint acceptance,C044/C046 movement,C045 removal,C023 travel,
C024 voice,C020 terrain or C029 appearance. C012/C013/P382 remain paused.
Whole-game completion,natural startup/player identity and global parity stay open.

Review by1203/four new starts,or early ONLY on achieved outcome,materially
invalidated route/scope,necessary protected-file change or repeated equivalent
failures with no useful in-plan alternative. Default may repair local probes,
follow actual required producers and change methods within this outcome;
no review per local obstacle. Preserve cycle identity/all starts/reports on
revision;at ten total starts close honestly and select distinct useful work.

Resolve paths through automation.host_paths;guard every mutation. Immutable
inputs untouched;runtime changes only disposable/work,controlled outputs runs/.
Matching skills and live STOP/mode/sole-primary/accounting gates apply. No
blind input,UAC bypass,new driver or permission gate. Only operator clears STOP.
LOOP remains unchanged:stable policy is not stale. UA-C023-ATTACH optional/
dormant;UA-OMO-VERSION fulfilled;no user-only prerequisite.

## Transition and parent handoff

Review:reviews/review-RE-C052-r3.md;decision:close_partial.
Final C052 inputs/closure:reviews/archive/RE-C052/;all ten1190–1199 bodies
verbatim,prior revision artifacts immutable. Recovery:
reviews/transitions/RE-C052-to-RE-C053.pre-transition.json.
Ready genuine-cycle receipt LAST:reviews/transitions/RE-C052-to-RE-C053.json.
Closed-C052 reporter inputs:reviews/archive/RE-C052/reporter-inputs.json.

Default verifies actual bridge role/identity/success/usage/nonempty result,
records authentic agent_id,verify-transition,aligns factual STATE/sole NEXT
without changing Iteration1199/history/lessons,then activate. Dispatch ONE
existing @task closed-C052 reporter with fresh parent-clock recorded_utc;
verify unique complete result/bridge and acknowledge reporting BEFORE1200.
Then re-read common gates and use only the selected existing native driver.
Reviewer does not activate,acknowledge,edit STATE/status/RESULTS_RU/evidence/
implementation/LOOP,run RE/runtime/tests/builds,spawn agents,stage or commit.
