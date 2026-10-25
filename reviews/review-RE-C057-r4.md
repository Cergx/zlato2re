# RE-C057 r4 — ordinary fitted details navigation accepted

## Verdict and decision

**decision: close_completed; acceptance_met: true; cycle_closed: true; project_complete: false.**
Close C057 finalr4/G6 after five unique starts1231–1235, all canonically
COMPLETED milestones, no unfinished IDs. Original baseline1230; final interval
review1234/N3 consumed one start, two unused; five of ten cycle starts unused.
An achieved-outcome review is justified. Do not spend the unused budget on
another proof pass or reopen C056. Successor: RE-C058r1/G1,N4,baseline/review1235,
first unused1236,review by1239: an explicit PORT_ONLY fresh admitted Kotar
scenario restart at supported settled closed boundaries, without restarting the
viewer. This is a new user action, not native New Game, C054 dismissal,
checkpoint restore, or C056 owner/HUD acceptance repair.

Explicitly read AGENTS.md and docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md. Inspected
STATE/sole NEXT, LOOP, plans/reports/status, r3 review/receipt, product1235,
retained observer, both full parsed manifests and pin populations, negative
control receipt, screenshots, event/error/audio logs and prior failure hashes.
Assigned `python tools/re_workflow.py status` returned review_pending for this
achieved outcome, reporting:null; default owns the pending agent_id/application.
The assignment's earlier no-pending snapshot is superseded by that live status.
No new RE start, runtime, test, build, agent, driver or git operation was run.

## Independent retained-artifact assessment

Primary inputs:
- `evidence/product-iteration-1235.json`.
- `runs/iteration1235-c057-previewer-identity/observe_viewer.py`.
- `runs/iteration1235-c057-previewer-identity/attempt1/scale1/run.json` and
  `attempt1/scale2/run.json`, each with inputs-before/after.json and PNGs.
- `runs/iteration1235-c057-previewer-identity/unresolved-identity-negative-control.json`.

The final observer hashes exactly to
`6404e04650a896f02123d42df95169d8b43af9529737e7d870659606a6c6ed17`.
Both execution-time pin populations include that exact source. Runs were serial:
scale1 2026-10-25T21:37:34.854919Z–21:38:37.291459Z;
scale2 21:38:52.218519Z–21:39:14.041835Z. Both manifests PASS with no harness or
Tk callback errors. There are 59 manifest-referenced PNGs per scale; all118
hashes independently verify. Each pre/post pin pair is byte-identical and both
scales have identical populations:16 configured archives and75 source entries.
A current finite-population rehash before owner edits matched all16 archives
and74 sources; only the expected post-run factual STATE differs. This is not
an exhaustive filesystem/import audit and does not repin execution history.

### The original pre-viewer identity gap is closed

Observer218–247 resolves full HWND/PID/TID/name/parent/image identity immediately
with the original HWND/cursor and records a capture phase/time BEFORE
input_play.main1113 constructs the viewer. The saved baseline is never replaced.
Mainloop1007–1016 compares a fresh identity against it; cleanup1070ff revalidates
immediately before SetForegroundWindow and compares the actual restored identity.
All three comparisons match the same original identity at BOTH scales:
HWND8063446, PID6120, TID16632, Orca.exe, parent9480, recorded executable path.
Capture times21:37:34.854999Z/21:38:52.218614Z precede their mainloop checks
21:37:37.727511Z/21:38:54.422120Z. The pre-restore checks are
21:38:37.165847Z/21:39:13.991910Z. This is Orca, not GoldenLand.

The unresolved-baseline gate1111–1112 precedes input_play.main. The retained
controlled negative receipt reports the expected observer FAIL/refusal, no call
to the instrumented main entry, no viewer/input/image, equal before/after pins
and clean audio bookkeeping. This proves a controlled refusal branch, not a
naturally unresolvable host process. Its temporary modified source is not a
third accepted observer and was not rerun by this reviewer. No claim of universal
PID-reuse immunity or process creation-time validation is made.

### Original ordinary consumer route is supported, not merely yview assertions

Each route uses17 guarded real widget clicks, including visible Start and Quit,
one scene-wheel negative control, six actual scrollbar-trough clicks, and real
details-wheel input (231 scale1;30 scale2). There are also two guarded native
nonclient maximize/restore clicks per scale. All17 widget rectangles/points fit
the recorded clipped root/screen/canvas bounds. Observer319–365 verifies the
foreground target HWND, owning PID, actual cursor and Tk hit widget before input;
scrollbar code522–558 verifies its trough hit and observed movement. No thumb
drag was needed or is claimed. Scene wheel does not move the details pane.

Visible Start admits the nonempty unanswered calculated initial Kotar page,
keys16546/13649, active generation1 delivery. Ordinary scrolling exposes the
preview control, money1000/one-record summary, kind0x12/reference812/amount1000
row and supported read-only detail. The exact event sequence has two
close→reopen cycles total, one before pan and one after actual HWND
shrink/refit/restoration. Extra selections of the same row are not extra cycles.
Normal input returns to the fully visible close control after content growth
and shrink. Screenshots show actual summary/row/detail over successive positions,
not just nonempty text properties or partial box intersection.

Visually inspected whole-client initial page, summaries, row/end-of-summary,
selected details, resized view and visible-Quit frames. The post-reflow sequence
exposes the explanatory ending, including saved-wallet separation. Sequential
readability is the accepted rule; simultaneous visibility of every label is not.
MAL-Sync notifications cover right-side portions of some desktop-backed captures.
The needed values, row/detail and explanatory text are available over the
sequence; do not claim every capture or every pre-pan label is unobscured.
The observer's inherited small-bottom-clip heuristic alone is not acceptance.

Nine deep access snapshots per scale equal the initial snapshot: owner/binding/
record identities and values, script, quest, diary, current page, presentation and
active delivery. RNG state3357800067 is retained within the modeled page; this
is not an independent live/native RNG audit. Expected camera differences and
ordinary calculated clock advancement are separate, not frozen-object invariants.
Pan418,313→434,313 at scale1;209,157→225,157 at scale2. Actual HWND shrink refits
990×743→810×608 and495×371→322×242, then restores the original maximized fits.
Scale2 restores its prepared taller normal geometry, not its originally remembered
short normal rectangle. Scale1's transient normal rectangle extends below the
desktop. Arbitrary small-window dialogue fit is not required or certified.

Visible Quit produces the normal done transition, saved original mainloop return,
destroyed root, restored original cursor and matching foreground identity.
Audio logs contain one returncode0 worker per scale, no remaining owned worker,
no new audio directory and cleanup_passed:true. PowerShell progress CLIXML in
worker stderr is retained; zero callback/harness errors does not mean byte-empty
stderr. Observed worker cleanup is not native audio cancellation or audible parity.

## History, limits and strategic consequence

All five canonical report bodies independently match their marker SHA256.
The six Iteration1233 failure manifests match the hashes in
`reviews/archive/RE-C057/revision3-verification.json`; attempt1 still records
foreground restoration false. All six remain FAIL, including attempts5/6 scale2.
The earlier concurrent Iteration1232 scale2 failure remains failed. r3 archives,
review and receipt hashes verify. Earlier accepted milestones are not rewritten;
1233's source-hash correction and1234's qualified capture-order claim stand.

1232's fitted Configure/refit production repair is useful PORT_ONLY behavior.
1235 changes only observation; no new production code, native game/DXWnd run,
formal suite or native item/player/actor semantics. C056 remains CLOSED PARTIAL;
C054/C055 completed and every other parked verdict unchanged. Whole project is
incomplete. No speedup or optimization benefit is measured. Five starts and
repeated observer corrections expose a provenance/composition workload, not CPU
cost; do not create a new framework or another navigation-proof campaign.

C058 reuses the actual fresh bootstrap producers at input_play700–733,
initial-world declarations4189ff, current delivery/presentation epochs, quest
queue/diary, single clock timer, existing Start/choice/Journal/owner consumers
and scene/quit invalidation. Initial construction currently makes a fresh owner,
clock, quest and diary; ordinary Start3387ff deliberately reuses the current
session. A distinct labelled restart action at a settled closed L1_3 boundary
can therefore add repeatable scenario play without pretending dismissal or
retained repeat resets progression. Required preparation must precede mutation;
failure must preserve the earned session. No native restart inference, general
world reset, save/load, HUD causal/source matrix or fresh appearance hunt.

## Closure, application and STATE alignment

Final r4 plan and ALL five start/report bodies archived VERBATIM before reset:
`reviews/archive/RE-C057/task-plan-r4.md`, `iteration-reports.md`.
Closure reconciles the plan's stale four-start snapshot against1231–1235, rather
than editing history. Recovery:
`reviews/transitions/RE-C057-to-RE-C058.pre-transition.json`.
Verification: `reviews/archive/RE-C057/pre-reset-verification.json`.
Reporter inputs: `reviews/archive/RE-C057/reporter-inputs.json`.
Ready genuine-cycle transition LAST:
`reviews/transitions/RE-C057-to-RE-C058.json`.

Default verifies the actual bridge role/definition/success/usage/nonempty result,
binds the real agent_id under status ownership, verifies the transition, aligns
STATE and activates C058. Only then dispatch ONE fresh existing @task
re-results-reporter for closed C057, supply a parent-clock recorded_utc, verify
its unique complete Russian result and acknowledge before1236. No duplicate
review or reporter for old superseded revisions. Existing authorization remains;
no new permission gate. Common STOP/mode/owner/accounting gates remain unchanged.

STATE recommendation:retain high-water1235 and canonical COMPLETED milestones;
record C057 CLOSED COMPLETED finalr4/G6,acceptance_met:true,5/10,original
baseline1230,final review1234/N3,unused interval2/cycle5,qualified PORT_ONLY
navigation and immutable pre-viewer identity proof. Sole NEXT: verify/apply this
C057→C058 transition, complete required closed-C057 reporting, then C058r1/G1,N4
at1236 with the bounded settled-boundary restart action and real consumer proof.
No STATE/status/RESULTS_RU/evidence/implementation/LOOP edits by reviewer.
UA-C023-ATTACH stays optional/dormant;UA-OMO-VERSION fulfilled. No user-only blocker.
