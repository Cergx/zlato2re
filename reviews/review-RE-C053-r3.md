# RE-C053 final r3 review — close PARTIAL at the hard ceiling

## Executable verdict and immutable accounting

Decision: **close_partial**, `acceptance_met:false`, `cycle_closed:true`.
The clock capability works in the retained consumer matrix; the original plan's
complete evidence/cleanup contract is not satisfied. This is not a product
regression finding. No r4, extra start or renamed clock-acceptance campaign.

Original baseline1199; final review baseline1206/N3; intervals4+3+3.
All ten unique starts1200–1209 have canonical reports:1200–1208 PARTIAL,
1209 COMPLETED. No failed, interrupted, research-only or unfinished iteration
IDs. Failed harness attempts are separate from these iteration outcomes.
Iteration1209's report and its COMPLETED marker remain verbatim. Its assertion
that the entire cycle acceptance is supported is qualified by this review;
iteration completion and independent cycle acceptance are different verdicts.
Project incomplete. Close now at10/10, not an extension or a user-only blocker.

## Independently checked real behavior

Inspected final retry manifest, comparator and builder, live observing recipe,
all four route records, canonical report and first-attempt failure note. Hash
verification covers46 referenced event/Journal screenshots, six finite production
pins, harness and builder; the recorded pins match current files. Selected
held-clock, earned-Journal and invalidated-scene screenshots were viewed.
No game, Tk session, debugger, RE, tests or build was launched by this reviewer.

- Realized scales1/2 are1024x768 and512x384. The recipe schedules finite phases
  inside the saved original Tk.mainloop; pointer actions use visible realized
  widgets and Win32 mouse down/up, not invoke/direct action calls. The observing
  clock-command wrapper calls the original production command.
- Only `GameClock.hold_at` is disconnected. One actual Hold call per scale leaves
  the live clock active; eight words advance while existing timer IDs change.
  The exact method is restored in finally and identity-checked; the same session's
  same visible control then holds the clock. Three first-held and six later-held
  observer samples per scale contain monotonic times, changing timer IDs and
  stable CURRENT eight-word snapshots. These are observer samples, not a count
  of directly instrumented clock_tick invocations.
- Actual resume rebases last_tick without changing the held boundary; resumed
  time advances and the second hold/resume succeeds. The13 explicitly compared
  fields cover script state, owner/items/RNG, item count/money, quest/diary,
  delivery, presentation and camera. They are unchanged around clock-only
  actions; ordinary progression effects are not incorrectly asserted absent.
- The retained comparator runs the original Server.dll instructions through the
  Iteration926 Unicorn oracle. Starting snapshots are calibrated separately;
  measured active tick deltas1101/450ms at scale1 and1092/467ms at scale2
  predict both hold endpoints exactly. Initial event monotonic stamps occur
  after their clock's last_tick, so1101/1092ms must not be presented as the
  host-monotonic event-to-action duration. This is arithmetic over measured
  clock ticks, not an independent startup-state or live scheduling proof.
- While held, ordinary supported Kotar replies deliver earned root482/child483,
  pending0, dated1124/5/11 from the same session clock. Resume does not re-date
  it. Actual J opens/reopens the Journal; retained packaged text and native986
  date/title/description agree after the known SDB trailing-space normalization.
- Actual packaged resource travel loads l1_2, retires clock/quest/diary, stops
  the old timer and disables/unpublishes clock controls. Physical stale-button
  input does not recreate the session. Retained immutable old records/clock
  words remain unchanged. Separate ordinary fresh L1_3 initialization supplies
  a distinct running clock and empty diary/Journal; admitted dialogue continues
  through0x3551/0x31AD/0x31B4 to page0x52. No in-place restore or persistence.
- All four route records show visible Quit, original-mainloop return, destroyed
  root, empty error list, restored cursor and equal pre/post foreground HWND
  197738. These observed results stand, with the identity limit below.

## Why unchanged original acceptance is still unmet

1. Archived final plan lines136–139 require exact pre-run HWND/**process identity**
   and bounded restoration receipts. All four final route records contain HWNDs
   only. Recursive field inspection finds foreground_before/after/at_mainloop/
   restored, no PID/process identity. Recipe lines165–167,883–920 and989–1022
   obtain/restore GetForegroundWindow handles but never bind them to a process.
   Equal HWNDs and zero errors do not establish the specifically required
   HWND/process join or protect against handle reuse. No harmful restoration is
   alleged. Current HWND inspection cannot reconstruct historical identity.
2. Archived final plan lines163–165 require finite relevant source pins
   **before/after** execution. Recipe lines1142–1151 compute its six production,
   harness/base/builder digests only after all sessions. They match current
   files, but neither the aggregate nor route records contains execution-time
   pre-run pins. This is not evidence that source changed; it is missing the
   named pre/post proof. A reviewer-created post hoc digest is not a pre-run pin.

These are bounded acceptance gaps, not a global negative about the implementation.
Do not weaken the archived criteria, retrofit historical receipts, rewrite1209,
or spend another C053 start to fill them. Default should append the qualification
to factual STATE while retaining all observed behavioral successes.

## Failed attempts, scope and operational assessment

The first1209 full UI attempt retains four route manifests and screenshots, but
its aggregate finalizer looks for build_harness.py while its builder is named
build_final_matrix.py. It produced neither aggregate nor native-clock comparison.
The corrected full retry is isolated and succeeds; aggregate prior_attempts:[]
is not the full attempt history. The report/failure note explicitly disclose it.
1208 admits overwritten retry artifacts; do not claim those absent images survived.
1203 foreground failure and r1 manual-update/saved-object corrections remain facts.

Controls, wording, layout,50ms poll, event-turn policy and scene presentation are
PORT_ONLY. Native-derived clock arithmetic and native-referenced diary content
are not native whole-game pause, cadence/input parity, actor placement, natural
startup/player identity, world travel or save/cross-session persistence. C052
stays closed PARTIAL; C053's J observations do not complete its joined matrix.

One implementation start1202 and six later starts1204–1209 without production
changes are operational workload proxies: observation/finalization dominated.
Serial actual-input runs repaired the prior overlapping-window method. No
comparative CPU/time/token/cost benefit was measured; optimization unmeasured.
Do not start an instrumentation-polishing cycle to chase the two missing receipts.

## Distinct successor and handoff

Select **RE-C054 r1/G1**, type `explicit initial-dialogue dismissal integration`,
N3, baseline/review1209, zero starts, first1210, review by1212 or standing early
criterion. Outcome: an explicitly PORT_ONLY visible action can dismiss ONLY the
unanswered admitted initial Kotar page and re-enter that same source-calculated
initial conversation without selecting a reply, granting items, queuing quests
or falsely marking farewell complete. Later pages, completed/repeat sessions and
invalidated scenes must refuse it. This is a new ordinary user action, not C053
receipt repair, C052 input acceptance, native cancellation or general dialogue VM.

Necessary reuse is concrete: input_play.start_kotar_dialogue and strict initial
entry, DialogueDelivery/page/close and existing presentation clearing, explicit
Zemfira dismissal precedent, existing owner/queue/calendar. Do not call the earned
receive_calculated_close path or map dismissal to closed_initial. Audit the real
initial-entry effects and required source before implementation; if safe re-entry
cannot be supported, surface that exact dependency instead of copying captured
state or rolling back arbitrary world changes. Actual two-scale cancel/re-enter/
ordinary progression plus isolated close-edge and actual-input refusal/recovery
proof belongs to this coherent cycle. No native close-input hunt is required to
expose this honestly labelled calculated policy.

Archives precede reset: finalr3 task plan/all ten reports verbatim plus closure
under reviews/archive/RE-C053/. Prior revisions stay immutable. Recovery:
reviews/transitions/RE-C053-to-RE-C054.pre-transition.json. Ready receipt LAST:
reviews/transitions/RE-C053-to-RE-C054.json. Closed-C053 reporter inputs:
reviews/archive/RE-C053/reporter-inputs.json.

Default verifies authentic bridge role/definition/success/actual usage/result,
records real agent_id, verifies transition, aligns factual STATE/sole NEXT at1209,
then activates. Complete ONE fresh existing re-results-reporter @task for closed
C053, with fresh parent-clock recorded_utc, and verify/acknowledge before1210.
Recommended NEXT: execute C054's required-input/initial-entry lifecycle audit then
explicit first-page-only dismiss/re-entry integration and actual consumer proof;
retain C053 PARTIAL qualification and all canonical outcomes/limits. No user-only
blocker. UA-C023-ATTACH optional/dormant; UA-OMO-VERSION fulfilled. LOOP unchanged.
Only operator clears STOP. No status/STATE/RESULTS_RU/evidence/implementation edits,
activation/acknowledgment, agents, driver, staging or commit by this reviewer.
