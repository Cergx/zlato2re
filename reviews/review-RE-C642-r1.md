# Review RE-C642 r1 - six starts executed (2937-2942, all partial): variants verified, native leg launched but refused by the owner-session gate before any input, observable L4 refs narrowed to 6 and 76, the 2933 props[11] refutation withdrawn, and H_a/H_b both fitting every retained point - keep the cycle open as r2 (revise_approach, N=4 = remaining ceiling): run the prepared discriminator only in the owner session under its fixed table, one census-chosen branch variant only on the v2-base outcome, fix only on a bound rule, r2 review closes the cycle at the hard maximum in every outcome, no port change

**Verdict: ACCEPT 2937-2942 as executed and recorded within their stated
scopes, with qualifications (2937 is a hash/worn-set verification of the
prepared variants, not a native readout; 2938 documents an interface and
starts nothing; 2939's start was recorded late after a launch in a
non-owner session and produced no readout - the refusal is the result,
the lateness is a protocol breach disclosed in the report, counted
normally; 2940's attribution is the port's model, explicitly not a
native per-item readout; 2941 withdraws 2933's props[11] refutation
claim, see below; 2942's discriminator refinement supersedes the r1
plan's branch wording, see "Refinement"). Decide revise_approach:
RE-C642 does NOT close; it stays open as r2 with N=4 (workflow default
min(6, 10-6 counted starts) = the full remaining ceiling), review
baseline 2942, cycle baseline 2936 preserved, starts 2937-2942 preserved
verbatim (all partial, no port change), no reporter, no close. The
outcome is unchanged and unattempted at its decisive leg: the native
discriminator was launched once and refused before any input, so no
readout exists and the probe-plus-branch is not exhausted - closing now
would misstate exhaustion and a successor running the same probe would
be a rename, not a new outcome. Fragmentation is recorded against r1:
two of six starts (2937 verification, 2938 interface documentation)
were preparation for a ready probe, and two more (2940, 2941) were
offline narrowing around a question only a native readout separates;
r2 therefore forbids prep-only and offline-substitute starts - its
first start is the native leg or nothing (pre-begin owner check, below).
The 2933 "props[11] refuted as the universal level word" claim does NOT
stand: 702's row changes no displayed stat in the port either (2940),
so its native absence cannot refute a per-item minimum-level reading;
props[11] as minimum hero level remains VIABLE for the only observable
refs (6: 7, 76: 19, both > 4 and <= 20) - viable, not proven, and every
plan text carrying the universal refutation is corrected in r2.
G3 stays PARTIAL; G4 stays PARTIAL untouched (no calculator/combat
scope).**

## What is actually achieved (2937-2942)

- Iteration 2937 (partial, variant verification): the three prepared
  variants verified byte-for-byte against `runs/re-2936/variants-readback.json` -
  v1-only-702 sha256 ed1c61f5… (worn [702]), v2-only-76 036f3b25… (worn
  [76]), v3-702-76 c6007dc7… (worn [76, 702]). Reviewer accepts the
  recorded hashes as the verification of record; no native load ran.
  `evidence/rl5-c642-variants-verified-20261221.json`.
- Iteration 2938 (partial, interface documentation): the driver
  interface recorded (`tools/_native_menu_input.py` launcher, VK steps
  SPACE/I/ESC/digits/F5, interactive hold up to 1800 s, HKCU/disposable
  cleanup); no L4 fixture exists in the test battery (the L4 readout
  lives only in `runs/re-2801`, full worn set); run order set v3 first,
  then v2 if v3 is base. Nothing was launched. This start is accepted
  as documentation only and is the fragmentation the r2 plan forbids
  repeating. `evidence/rl5-c642-native-leg-prep-20261221.json`.
- Iteration 2939 (partial, refused native leg, start recorded late):
  the disposable run launched (pid 16764, hwnd 5703060,
  GAME_WINDOW_READY) but `game_window` REFUSED all input: owner session
  in `runs/opencode-control/owner.json` is
  01a28f84-f674-74fc-9c10-387bf89ec7d6, executing session was
  01a29631-a674-713f-b973-51fb33ade9af. No input was delivered, the
  gate was not bypassed, the game was closed by WM_CLOSE, the process
  is gone and the initial reset matched baseline
  (`baseline_hashes_match true`). The `begin` marker was appended after
  the launch/refusal/close and disclosed as `recorded_late` with an
  accounting note; the start counts normally and no earlier row was
  rewritten. Reviewer verdict on the breach: disclosed and counted, so
  accounting stands, but launching before `begin` must not recur - r2
  puts the owner-session check before `begin` itself.
  `evidence/rl5-c642-owner-gate-refused-20261221.json`.
- Iteration 2940 (partial, per-item attribution, port model): on the
  crafted L4 save only ref 6 (con +2, dex +1) and ref 76 (index-5 stat
  +2, 7 -> 9) change the seven displayed stats; 233, 155, 236, 702, 922
  contribute nothing there. Joined with the retained native L4 sheet
  (= base (8, 8, 20, 13, 9, 7, 11)), the native applies NEITHER 6 NOR 76
  at L4. Accepted strictly as port-model attribution joined to a
  retained native readout, not as a native per-item measurement.
  `evidence/rl5-c642-per-item-attribution-20261221.json`.
- Iteration 2941 (partial, correction): the 2933 refutation of
  "props[11] = required level" is WITHDRAWN as non-decisive - 702's
  template row changes no displayed stat in the port either (2940), so
  native strength 8 cannot refute the hypothesis. For the only
  observably contributing refs, props[11] (6: 7, 76: 19) both exceed 4
  and are <= 20, fitting L4-excluded and L20-applied. Status: VIABLE,
  NOT proven; 2933's evidence file is marked SUPERSEDED_PART and its
  dump stands. The C641 r2 review's "refuted as the universal level
  word" wording is superseded by this withdrawal for 702 (its 297/381
  backpack counterexamples were brackets from 20 for backpack records
  and do not speak to the worn sheet-effect path - r2 keeps relocation
  and sheet-effect paths separate and does not re-litigate them).
  `evidence/rl5-c642-props11-refutation-withdrawn-20261221.json`.
- Iteration 2942 (partial, rival table): over all retained native
  points - L4 full set applies nothing, L20 fixture applies everything,
  2797 (297 alone, props[11] = 10, L20) applied - H_a (per-item minimum
  hero level = props[11]) and H_b (container-level refusal: one failing
  record drops the whole worn set) BOTH fit every point. No retained
  point has an item with props[11] <= level AND an observable changed
  row. Reviewer confirms the dump behind this: among the 10 dumped
  templates (2933) the only displayed-stat contributors at L4 are 6
  (props[11] = 7) and 76 (19); 702/922/381 have props[11] = 1 but no
  observable L4 row, so no prepared variant separates H_a from H_b by
  itself. `evidence/rl5-c642-rival-table-20261221.json`.

What is NOT achieved: the pre-registered discriminator has produced no
native readout at all - the one launch was refused before input - so
per-item vs container refusal is exactly as open as at 2936, narrowed
only offline (2940 observable refs, 2941 viable H_a). No rule is bound
reproducing the retained brackets over the same produced rows, and no
port change landed (`hero_card.py` `word + level // 4` unchanged,
reviewer-confirmed at the sheet-effect and relocation sites). The
r1 interval's cost is recorded candidly: hashes (2937) and interface
documentation (2938) re-prepared a probe that was already prepared and
registered in 2936, and the refused launch (2939) was attempted from a
session the gate was always going to refuse. None of that is repeated
in r2. No optimization is claimed or needed.

## Refinement (2942) and the r2 leg

2942 correctly notes that the prepared variants alone cannot separate
H_a from H_b in the v2-base outcome: 76 alone showing nothing is
consistent with props[11] = 19 (H_a) and with any other per-item
ineligibility, while 702 (props[11] = 1) has no observable row. The
smallest observation that separates them is a native load of a single
item with props[11] <= 4 AND a changed displayed row. No such item
exists among the 10 dumped templates, so r2's named branch (only on
the v2-base outcome) is: census the templates for exactly that
candidate (props[11] <= 4 with a nonzero single-item port delta at L4
on the crafted save); if one exists, craft exactly that one
alone-variant, predict, and load it once - applied refutes a universal
props[11] minimum-level gate for that item and supports per-item
eligibility judged alone, excluded refutes H_a as the explanation and
leaves container/other-owner-property. If the census finds no
candidate, the branch is exhausted without a new variant and the gate
parks at the r2 close. Every other readout still decides by the 2936
fixed table, unchanged: v3 index-5 stat 9 -> H_a refuted for 76 and
702-poisoning refuted (per-item side); v2 = 9 with v3 = base -> 76
eligible alone, 702 presence drops the set (container side); v2 = base
-> branch above. No fix lands unless the resulting rule reproduces
every retained point it speaks to over the same produced rows (full
L4 set = base, the variant tuples as read, worn 76 from 19, worn 6 in
[5, 10], backpack 297/381 from 20 on their own path, L20 all applied);
if the readouts bind nothing that reproduces all of those, no fix
lands and the cycle closes PARTIAL at the hard maximum.

## Independent check performed

AGENTS.md and the cycle workflow (whole, incl. the "Scope of the next
experiment" section and the in-cycle revision receipt requirements in
`tools/re_workflow.py` verify_revision), STATE header through Iteration
2942 and its sole NEXT (2937-2942 entries), LOOP, GLOBAL_PLAN, the r1
TASK_PLAN (whole incl. close rule), REPORTS 2937-2942 (archived verbatim
to `reviews/archive/RE-C642/iteration-reports-before-revision.md`,
sha256 0f3dc0fb…, byte-identical to the pre-revision active file; final
r1 plan archived to `reviews/archive/RE-C642/task-plan-r1.md`, sha256
cf704b70…), USER_ACTIONS, `reviews/workflow-status.json` (RE-C642,
review pending, agent_id null), `runs/opencode-control/owner.json`
(owner session 01a28f84…, STOP absent, reviewer-confirmed), the C641 r2
review as predecessor, the C641 r1-to-r2 receipt/disposition as format
precedent, and the 2938/2939/2940/2941/2942 evidence records in full
plus the 2933 props dump rows for the 10 templates. Reviewer spot
checks: `replay/hero_card.py` con gates (`word + level // 4` still at
both sites). Limits: the reviewer did not re-run variant hashing, any
save computation, tests, game or builds, and did not re-read the
retained 2801 sheet image; the parent runs checks after the owners
finish.

## Labels

- Native/captured: native L4 sheet = base (8, 8, 20, 13, 9, 7, 11) on
  the crafted full worn set (2801 retained read, carried by
  2932/2940/2941); the 2939 launch reached GAME_WINDOW_READY and was
  refused before input - a delivery refusal, not a readout, and not
  evidence about either rival. Flip brackets stand for their recorded
  scopes (worn 6 from [5, 10], worn 76 from 19, backpack 297/381 from 20).
- Static/calculated: variant hashes/worn sets match the 2936 readback
  record (2937, record of record); per-item attribution at L4 shows
  only refs 6 and 76 change displayed stats in the port (2940);
  props[10] = con word / props[14] = group con need stand from 2933,
  while its props[11] refutation is WITHDRAWN (2941, evidence marked
  SUPERSEDED_PART). UNKNOWN: the L4 exclusion mechanism - H_a
  (props[11] minimum level) and H_b (container refusal) both fit every
  retained point (2942); the prepared loads plus the one census branch
  are the named discriminator. The withdrawn 30->20 premise supports
  nothing.
- Port (calculated): unchanged; the L4 divergence stands measured and
  unbound (port adds con +2 / dex +1 / index-5 +2 where the native
  applies nothing; `hero_card.py:185,262` reviewer-confirmed). No parity
  claimed anywhere in r1. The reader's flags/packed drop (2927) remains
  a recorded structural defect, not presupposed to be the fix.

## G4 and the r2 direction

G4 (travel, combat, quests, ending) remains PARTIAL and untouched by
C642 r1: no calculator/combat scope, and nothing here is G4 progress or
regression. The parked neighbours stand as recorded (0x20 status-record
branch C630; Training cross-record stage C629; tick tail C631;
trigger_11 C628; capacity branch C627, not mixed into this divergence;
product-level clock-gated template rows C633).

RE-C642 r2/G3 (prepared in this dispatch; cycle baseline 2936 preserved,
review baseline 2942, N=4 = full remaining ceiling, first start 2943,
review due after 2946 or earlier on acceptance/boundary; the r2 review
closes the cycle in every outcome at the hard maximum of ten): (0)
pre-begin gate - verify STOP absent and executing session id equals
`owner.json` session_id BEFORE `begin`; on mismatch do not begin, do
not launch, consume no start, and leave the transfer as the one named
external dependency (no gate bypass, no launcher-step evasion);
(1) in the owner session, re-verify variant hashes inside the first
load's start (not a separate start) and run the prepared loads in the
fixed order v3-702-76, then v2-only-76 iff v3 reads base, recording
full seven-stat tuples; v1-only-702 only if 702's native visibility
decides the fix; (2) only on the v2-base outcome, the one census-chosen
branch variant above; (3) only on a bound rule reproducing all retained
points, fix the implicated site with consumer acceptance (L4 base
tuple, L19 tuple where the rule speaks, L20 inclusion control, base
slot1 unchanged, save-corpus case). No prep-only starts, no offline
substitutes while the owner-session leg is pending, no new rival
families beyond H_a/H_b and the named branch, no formula fits.
Runtime scope derives afresh from AGENTS.md and the live STATE mode at
begin; no inherited launch cap.

## User assistance

The native leg must execute in the owner session recorded in
`runs/opencode-control/owner.json` (01a28f84…). If the executing
session is that session, no operator action is required. If it is not,
ownership transfer to the executing session is a genuine user-only
prerequisite for the r2 native leg - recorded in USER_ACTIONS, and no
RE start is consumed while it is unresolved (pre-begin check, above).
Optional user actions do not block the revision itself, and
`UA-C023-ATTACH` remains deferred and optional.
