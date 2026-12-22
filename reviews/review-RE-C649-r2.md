# Review RE-C649 r2 - starts 2962-2963 completed the offline spellbook audit (entry id 0 bound to dark_boiling_blood, dword 42 refuted as the learned mask, fix correctly withheld without a bound source) but both native legs are recorded DELIVERY FAILURES at window activation (60 owner-checked focus refusals; AllowSetForegroundWindow false because the grant can only come from the foreground process, Orca HWND 66556), so the memory-list cast method was never reached; one material method remains untried - direct posted-message delivery to the verified GX HWND, the retained probe's foreground-loss fallback that evidence shows was never exercised in postmessage mode - so revise in-cycle to r3 (N=1, start 2964) with that named discriminator, no close yet, port unchanged

**Verdict: ACCEPT 2962 and 2963 as executed and recorded (both
partial; both native legs delivery failures, not evidence about
the pair or the learned state). The offline audit's withholding
of a spellbook fix was correct. Decide revise_approach:
RE-C649 stays open as r3 (cycle baseline 2960 preserved, review
baseline 2963, N=1, counted starts 2961-2963 preserved verbatim;
first and only start 2964, review due after 2964 in every
outcome). Closing PARTIAL now is rejected, but narrowly: the
r2 decision rule closes on a second delivery failure "unless a
further material method change is recorded with a named
discriminator", and exactly one such change survives scrutiny
(below). A second start repeating the foreground chain in any
form is rejected: 2962 (10 refusals, plain chain, watcher,
minimize attempts) and 2963 (AllowSetForegroundWindow probe,
60 s/60 refusals, full window diagnostics) between them exhaust
the foreground-request family under this desktop state, and
repeating it would pass identically whether the entry is
learned or not - it observes nothing about the cast. The port
is unchanged by 2962, 2963 and this review: no product code
changed, no pin landed, and `known_spells` remains knowingly
wrong for slot1 until a bound source exists (a carried defect,
recorded, not concealed).

## What 2962-2963 actually established

- Offline audit (2962, completed): the spellbook name map is
  joined exactly - entry id 0 lit «Кипящая кровь» is
  dark_boiling_blood, and every other lit name the audit probed
  has a unique dark counterpart (`runs/re-2962/spellbook-audit.json`).
  Sheet dword 42 is refuted as the learned mask on the same
  seed point as r1: slot1 dword 42 = 8195 = bits {0,1,13},
  while id 2 dark_death_mirror (lit «Зеркало боли») was cast
  natively by this hero in capture71 and has no bit. The census
  across slots (0, 8195, 3, 3, 0, 0, 3, 0, 0) established no
  replacement learned-list source in port-held save state.
- Focus root cause (2963, diagnosed, not merely observed): the
  updated standard launcher ran directly, AllowSetForegroundWindow
  for the verified game pid returned FALSE, and all 60
  owner-checked requests over 60 s were refused with the
  foreground unchanged on the Orca window (HWND 66556). The
  GX-Class startup window is a normal top-level window (style
  0x14cf0000, exstyle 0x100 = WS_EX_WINDOWEDGE only, owner 0,
  client 1024x768) - no NOACTIVATE, no owner - so the refusal
  is the documented Windows rule, not a window quirk: a
  foreground grant can only be issued by the process that
  currently owns the foreground, and the launcher chain holds
  none while Orca does. The operator-verified foreground
  recovery covers a window that LOST focus; this window was
  never foreground. Both starts sent no global unlock keys
  (the ALT-unlock workaround expressly not used), delivered
  no input, closed and reset the tree verified.
- What neither start reached: the game never activated, so
  the book was never opened on the memory-list method, no
  learned list was read, no cast ran, and no EP/AP/LIFE pair
  exists. The two delivery failures are pre-method failures;
  they say nothing about whether slot1 Cergx (or any reachable
  hero) has dark_boiling_blood learned. The r1 ambiguity
  (not-learned vs wrong source/shape) is therefore exactly as
  open as at the r1 review, with the audit now excluding the
  dword-42 source leg of it offline.

## The remaining material method (reviewer check)

The assignment asks whether any method remains that needs no
global key, no unrelated-window change and no operator-held
foreground. One does, and it is in the project's own retained
tooling: `tools/_native_weather_breakpoint_probe.py` defines
`post_click(hwnd, x, y)` (PostMessageW WM_LBUTTONDOWN/UP with
client-coordinate LPARAM) and its `physical_click` falls back
to `post_click` precisely when the GX window cannot be made
foreground ('postmessage' mode, lines 84-94). The reviewer
checked whether that fallback was ever exercised to a result:
`evidence/native-lvl-binary-blocks.json` records the
foreground-resilient rerun as "Both scripted clicks completed
in physical mode with focus remaining on the GoldenLand
window" - i.e. in both exercised runs the foreground branch
succeeded and the postmessage branch never ran. The 2962
attempt list (harness retries, minimizing the foreground
holder, no-click launch, external watcher, plain
AttachThreadInput chain, inspection run) likewise contains no
posted-message delivery to the GX HWND, and 2963 tried only
the foreground-grant family. A stale output, an unchanged
input or a different field order cannot pass the proposed
2964 discriminator spuriously: posted startup/menu clicks
either advance the verified GX window through the launcher's
own distinct-color/content gates and screenshots while
GetForegroundWindow never equals the GX HWND, or they do not.

Posted-message delivery is also the only candidate that
satisfies every standing constraint at once: messages are
addressed to the single owner-verified HWND, so they cannot
land in the operator's Orca window (the hazard the
foreground gate exists to prevent for global SendInput);
they need no global unlock key, no minimizing/closing of
unrelated windows, no SPI/security-policy change and no
elevation. The fail-closed gate for global input routes
(SendInput/mouse_event/SetCursorPos while not foreground)
stays exactly as it is - 2964 simply does not use those
routes. Whether the DXWnd-hosted client acts on posted mouse
messages without activation (window-procedure handling vs
DirectInput polling) is genuinely unknown; that unknown is
the discriminator, observable in the launch leg before any
cast is attempted.

Rejected alternatives, for the record: repeating
SetForegroundWindow/AttachThreadInput/AllowSetForegroundWindow
(2962+2963, exhausted); global unlock keys (operator
instruction and workflow prohibition); minimizing or closing
the Orca/Chrome holders or otherwise changing unrelated
windows (2962 attempt 2 already showed the foreground merely
passes to the next operator window, and it is excluded);
waiting for an operator-held foreground or an idle desktop
(the Codex-held-launch precedent works only because that
process held foreground itself - an external dependency, not
a method this start can execute; it is recorded below as the
reopening condition, not scheduled); launching through a
foreground process, scheduled tasks or services (privilege
bypass/persistence, forbidden); UI Automation against the
custom GX class (no automation pattern evidenced - not a
supported route). A memory-only learned-list read without
input could settle learned/not-learned but cannot bind the
EP/AP/LIFE pair, which is the cycle's observable; bundled
behind the
posted-delivery discriminator it costs nothing extra.

## The audit's withheld fix: correct

The r2 plan permits a `known_spells` fix "only on a bound
source: RED before through the known_spells consumer (slot1
list must include dark_death_mirror and match the native
eight), GREEN after; if no bound source exists, no fix and
no invented mask". The audit bound the refutation but no
replacement source in port-held save state, so withholding
was the plan-compliant outcome; the rival fix-without-source
(a reordered/invented mask fitted to one slot) was correctly
rejected by the decision rule recorded in the evidence. The
consequence is carried openly: `replay/spellbook.py`
`known_spells` still returns the wrong list for slot1, and
the port is unchanged. In 2964 a native memory-state list,
if read, bounds the native source shape; a port fix still
requires that source to be derivable from port-held save
state - a runtime list alone does not authorize one.

## Independent check performed

AGENTS.md and the cycle workflow (Scope of the next
experiment, original-runtime evidence trigger, review
decisions, in-cycle revision protocol, machine-readable
headers) read for this revision; STATE header through its
sole NEXT (Iteration: 2963, 2962/2963 done lines); the two
appended r2 reports in AUTONOMOUS_RE_REPORTS.md (2962
partial, 2963 partial) verbatim, now archived to
`reviews/archive/RE-C649/iteration-reports-before-revision-r3.md`
and the final r2 plan to `reviews/archive/RE-C649/task-plan-r2.md`
(both byte-identical by cmp; hashes in the revision
disposition); both r2 evidence files; `runs/re-2962/spellbook-audit.json`
(name map, dword-42 census, six recorded attempts);
`runs/20261222T110000.016361Z-input-3df67695/manifest.json`
(allow_set_foreground_window false, startup-window style,
ForegroundRefused error); the r1 review, r2 plan (decision
rule, bundled legs), r1-to-r2 revision receipt/disposition
as precedent; the actual consumers/producers:
`replay/spellbook.py` known_spells (dword-42 join),
`automation/game_command.py` request_game_focus/wait_for_focus
and `automation/lifecycle.py` focus (AttachThreadInput chain),
`tools/_native_weather_breakpoint_probe.py` post_click/
physical_click postmessage branch, and
`evidence/native-lvl-binary-blocks.json` (both exercised runs
physical mode). `re_workflow.py status` at review start:
RE-C649 revision 2, N=3, counted [2961, 2962, 2963],
starts_since_review 2, unfinished [], decision execute -
accounting unchanged by this review (no begin/finish, no
status edit; the ready revision receipt is applied
mechanically by default). Owner record names session
01a29631-a674-713f-b973-51fb33ade9af; STOP absent (both
verified). Limits: the reviewer did not launch the game,
post any message, or run tests/builds (the strategist does
not; 2962-2963 changed no code or tests, and the parent runs
checks after the owners finish). Whether posted messages
move this DXWnd client is unproven either way - that is
2964's named observation, not a claim of this review.

## Labels

- PROVEN_STATIC (recorded scope): the entry name map (id 0 =
  dark_boiling_blood) and the dword-42 refutation from the
  2962 audit; the focus root cause from the 2963 diagnostics
  (grant only from the current foreground process; GX window
  a normal top-level window).
- Calculated/port (unchanged): the pre-registered pair
  ((13,20); delta 25% of LIFE) and the fight-level
  simulate_battle execution already exist as tests; no
  staged native-bound pin exists, and known_spells remains
  wrong for slot1 pending a bound source.
- UNKNOWN: whether posted messages advance this client
  without activation; whether any reachable hero has
  dark_boiling_blood in the native learned list; the native
  EP/AP/LIFE pair. All three are 2964's single-start
  decision tree, in that order.

## The r3 revision (prepared in this dispatch)

Same outcome, materially changed delivery, N=1 (review due
after 2964 in every outcome). (0) Pre-begin owner gate as
inherited (owner.json session 01a29631... at review time;
mismatch consumes no start). (1) One bundled start 2964:
launch the owned disposable game through the standard
launcher's process/HWND verification, but deliver NO global
input (no SendInput, mouse_event or SetCursorPos) and take
no foreground prerequisite; instead post WM_MOUSEMOVE /
WM_LBUTTONDOWN / WM_LBUTTONUP directly to the verified GX
HWND only (retained post_click pattern), re-verifying pid/
HWND/owner before each post and recording GetForegroundWindow
around the posts. Discriminator first: posted startup-center
and main-menu clicks must advance the window through the
launcher's distinct-color/content gates with screenshot
change while the foreground never becomes the GX HWND. (2)
If the discriminator passes, the same start continues on the
r2 plan unchanged: load slot1 Cergx (the audit found no
port-held candidate with the entry learned; recorded before
loading), read the book's memory-state learned list (entry
ids, capture71 server-row structure); cast dark_boiling_blood
only if id 0 is listed (posted hover verified by screenshot,
capture71 hit-pointer gate, adjacent pre/post EP/AP/LIFE
reads, no navigation between reads, WM_CLOSE, verified
reset); if the list proves the entry unlearned for the
loaded hero, no cast - the bound not-learned park. (3) On a
bound pair, stage-by-stage join and staged simulate_battle
acceptance by max_rounds truncation in the same start
(refusal-before, priced (13,20), per-cast debit, LIFE write
99->74, no appended record), non-change controls intact
(dark_death_mirror chain pin, natr_acid_cloud, C631 tick
points); on no pair, no pin and no fixture re-pin; a
spellbook fix only on a bound port-held source as in r2.
Safety stops: if a post changes the foreground, the HWND
owner changes, or the window stops verifying, stop posting,
record, close and reset - no global keys, no unrelated-window
changes, no elevation, no SPI changes at any point. (4) The
r3 review closes the cycle in every outcome: COMPLETED on a
bound pair plus staged acceptance; PARTIAL on discriminator
failure ("posted messages do not advance the GX window
without activation while the foreground is held elsewhere"),
on the bound not-learned park, or on any delivery failure -
with the exact missing observable named (a native EP/AP/LIFE
pair for dark_boiling_blood from a hero that has it learned).
Reopening after a discriminator failure needs new evidence:
an operator-foreground/idle-desktop standard-launcher
session, or a demonstrated posted-message-accepting route -
not another identical retry. No return to the POISON_DMG
factor (C648 parked); sheet-effect gate, 0x20 branch,
capacity branch and clock-gated rows stay parked and
unmixed. Runtime scope derives afresh from AGENTS.md and
the live STATE mode at begin; no inherited launch cap.

## User assistance

Сейчас помощь пользователя не требуется. Owner session as
corrected and STOP absent were verified; the 2964 posted-
message leg needs no operator action and no foreground, so
an operator-held desktop does not block it - that is the
point of the method change. UA-C023-ATTACH remains deferred
and optional; USER_ACTIONS is left byte-unchanged by this
revision per the assignment's prohibition (its C649 block
already records that no user help is needed), as are
GLOBAL_PLAN and LOOP (hashes carried in the receipt; the
GLOBAL_PLAN r2 paragraph's "review due after 2964" remains
correct on the due iteration).
