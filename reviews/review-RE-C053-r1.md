# RE-C053 r1 interval review — revise approach, cycle remains open

## Verdict and accounting

Original acceptance is **unmet**. Keep RE-C053/G1 open as r2, decision
`revise_approach`, N=3, review baseline1203, original baseline1199.
All four starts1200–1203 have canonical PARTIAL reports; no unfinished,
failed, interrupted or research-only iteration IDs. First unused1204;
review by1206 or a standing early criterion. Four of the hard ten starts
are consumed; six remain, not a reset. No cycle closure or reporter.

## Supported behavior and evidence limits

1200/1201 audited existing callers without production changes.1202 added
`GameClock.hold_at(now)` and visible fitted ordinary L1_3 clock controls.
`toggle_calculated_clock` updates through the hold boundary then stops;
resume rebases via start(now). The existing50ms timer and session clock
remain the single production path. Read-only source inspection supports
inactive checkpoint gating and unavailable controls after session invalidation;
it does not prove those recovery paths were exercised.

Retained scale1-attempt4 and1203 scale2 result.json plus held.png show
visible PORT_ONLY held status, real Win32 pointer receipts, eight stable
held words, timer dispatch and resume-boundary snapshot preservation.
Both record two hold/resume command pairs. Scale1 reports foreground/cursor
restoration; scale2 explicitly reports `foreground_restored:false` despite
root destruction, cursor restoration and zero callback errors. The report's
Orca PID17128 observation is not a proven cause. Do not kill or manipulate
that unrelated process or infer a product regression.

**Independent recipe inspection narrows the reports' mainloop claim.**
`clock_controls_smoke.py:102–347,350–359` replaces `Tk.mainloop` outright;
it never calls saved `old_mainloop`. `pump()` manually calls root.update()
and sleeps. These are real Tk widgets and OS input with dispatched callbacks,
NOT evidence of a normal original Tk.mainloop returning. Preserve reports
verbatim and append this correction in factual STATE. Root destruction is
supported; original-mainloop return remains unverified at BOTH scales.

The recipe's second held check compares `second_hold.snapshot()` on the
same saved immutable value, not the current session clock after polling.
That check cannot detect replacement/advance of live state. First-hold live
state identity/freeze checks are useful, but callback count starts before
the hold click and includes pre-hold dispatch. Retain these observations
without promoting the count8 to eight strictly held callbacks. Command
receipts contain calendar/active state, not monotonic action ticks, so
held-time exclusion has no independent quantitative runtime comparison.
`same clock` means the same session/value lineage, not Python object identity
across hold/resume: the immutable model deliberately returns replacements.

Focused7 clock/11 registration and528 full-suite passes are reported by1202;
this review did not rerun them. The new boundary regression covers model
behavior, not the missing real-consumer matrix. No held-diary enqueue,
scene invalidation/recovery, ordinary Journal/dialogue continuation,
control-to-stop-only ablation/restoration, complete unrelated-state snapshots,
or independent oracle comparison is demonstrated by these two runs.

## Executable decision and necessary reuse

Retain the original outcome and every acceptance criterion; revise verification,
not the native contract. Use three dependent milestones, not one query per start:

1. Repair the retained recipe to schedule finite phases with after callbacks
   INSIDE the saved real mainloop. Record action/poll monotonic ticks separately
   from all eight calendar words; compare against the independent retained926
   native-byte oracle/expected arithmetic using measured running intervals.
   Check the CURRENT session state after both held intervals. Verify owned-input,
   pre-run foreground identity and restoration with receipts and bounded safe
   cleanup; retain1203 failure. If foreground restoration cannot safely succeed,
   preserve the limitation rather than pretending root destruction is enough.
2. Compose real ordinary admitted Kotar progression while held with the actual
   enqueue consumer, delivery drain, earned diary and packaged/retained native
   date/text comparison. Compare hold/resume-alone state separately from expected
   progression changes. No injected date/clock/owner/diary or fresh-clock resume.
3. Execute the final finite pinned BOTH-scale matrix: separate connection-only
   stop ablation, exact restoration and same-session ordinary retry; ordinary
   resource-scene invalidation, disabled/refused stale controls and supported
   recovery (fresh ordinary viewer if required); Journal and admitted dialogue
   continuation; visible Quit, original-mainloop return, destroyed roots, zero
   callback errors and verified cursor/foreground/input cleanup. Repair actual
   missing implementation/caller behavior within scope if observation finds it.

Combine these when ready; N is a maximum, not a quota. Do not rerun good paths
solely to repair prose. Retained926 oracle files exist, but current executability
was not tested here; repair local API/path drift within the same outcome.
Scene invalidation intentionally clears current diary/session. Compare retained
pre-invalidation immutable earned records for no mutation; do not demand unsupported
world persistence or showing the old diary in an invalidated/fresh session.

## Operational assessment and boundaries

Two audit-only starts and separate scale smoke runs left integration consumers
untouched. The bottleneck is recipe composition/evidence validity and safe cleanup,
not a missing native pause command. Manual nested event pumping plus incomplete
live-state checks obscured the intended consumer proof. Use the existing recipe
and existing scheduler; no new framework, input campaign or native runtime hunt.
Optimization baseline/comparison is **unmeasured**; no CPU/time/cost improvement.

Controls, layout, polling and hold-action accounting are PORT_ONLY; arithmetic is
native-derived default-rate behavior. No whole-game pause, native scheduling,
keyboard/focus parity, player identity, save/world restore or end-to-end completion.
C052 stays closed PARTIAL; do not import or reopen its Journal matrix. Stable LOOP
and policy need no edit. Optional UA-C023-ATTACH stays dormant; UA-OMO-VERSION is
fulfilled. No user-only prerequisite; no model-route change or new permission gate.

## Owner handoff

Superseded plan and all four reports archived verbatim under
`reviews/archive/RE-C053/`; revision1-closure declares cycle_closed:false.
Ready receipt: `reviews/transitions/RE-C053-r1-to-r2.json` (written last).
REPORTS changes only its first metadata line; all remaining bytes stay verbatim.

Default verifies actual bridge role/identity/success/usage/result, records authentic
agent_id, runs verify-revision, aligns STATE and applies revise (NOT activate).
No reset, closed-cycle reporter, or second primary. Keep Iteration1203 high-water
and all four PARTIAL reports. Replace stale sole Current NEXT (currently1201/2-of4)
with r2/G1,N3,review1203,4/10 consumed,first1204/reviewby1206 and the composed
real-mainloop held-diary/causal/invalidation/continuation proof above. Append the
manual-update/immutable-second-hold corrections; do not rewrite historical reports.
Parent runs workflow checks after owner completion. This review launches no game,
probe, test, build, formatter or child, and performs no staging/commit or activation.
