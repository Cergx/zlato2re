<!-- re-reports {"cycle_id":"RE-C041","revision":2,"review_baseline":1109,"N":3} -->

# Active autonomous RE iteration reports

RE-C041r2/G2,N3 NEW,baseline1107,review1109,0/3 interval,cycle2/10,
firstunused1110,review by1112/standing early criteria. SAME composed authored
4502 cancel outcome; r1 PARTIAL,acceptance_met:false,cycle OPEN.
Preserve both completed canonical starts/reports1108/1109 verbatim below.
Real close/stored-policy/movement and eight clean Tk sessions supported;
post4502 actor re-entry,close-connection ablation/restoration,real source
refusal/restoration/retry and full retained consumer proof remain unmet.
Calculated/admitted/PORT_ONLY,NOT native AI/reply parity or C040 continuation.

RE-C040 CLOSED PARTIAL finalr3/G3,acceptance_met:false,1098–1107=10/10 unique
starts;ten finalized canonical reports(nine completed,1107 partial),no unfinished/
failed/interrupted IDs;r1=4/4,r2=3/3,r3=3/3,baseline1097,final review1104/N3.
Stored ROOT sheet live-arbitrated70/71 and published8/11/20;real-loader
stored-sheet refusal/restoration supported with final review qualifications.
Proxy inputs captured/model computes8/15;native_values:null,effective pair
NOT PUBLISHED. Native output,complete actor/source/lifecycle admission and
original scheduled realized-scale composed effective acceptance remain unmet.
No capacity/20.1 inference,r4 or renamed native-output/acceptance campaign.
Native892/900 result/close/re-entry unobserved;reply rows and marker/hit/dismiss
calculated/PORT_ONLY. C038/C039 and all prior closures unchanged;project incomplete.

Verbatim final C040r3 plan and ALL ten start/report bodies archived and
byte/hash/accounting-verified BEFORE this reset:
reviews/archive/RE-C040/task-plan-r3.md
reviews/archive/RE-C040/iteration-reports.md
reviews/archive/RE-C040/closure.json
Pre-close global/actions and prior revision archives remain immutable there.
Final review:reviews/review-RE-C040-r3.md qualifies canonical historical claims,
including1105 full admission,1106 observed creation failure and1107 same-actor
recipe/unfinished-count assertions. Canonical archived bodies are NOT rewritten.

Review:reviews/review-RE-C041-r1.md. Verbatim r1 pre-revision plan/reports and
pre-edit global/actions are preserved at reviews/archive/RE-C041/;revision
closure declares cycle_closed:false. No report reset or closed-cycle reporter.
Parent verifies completed specialist/provider metadata and ready receipt
reviews/transitions/RE-C041-r1-to-r2.json via verify-revision,aligns factual
STATE/sole NEXT preserving1109/history/lessons,then revise/status,NOT activate.
C040 reporting already acknowledged;historical closures/receipts unchanged.
No substantive1110 before application/live STATE/plan/status/mode/STOP/
one-primary/ownership gates;only operator clears STOP. No new approval gate.
Canonical bodies retain their historical claims;the review explicitly qualifies
their full-acceptance,identical-close-ablation and required-source assertions.
Append durable starts/reports through tools/re_workflow.py after these gates.

<!-- re-start {"iteration": 1108, "iteration_id": "Iteration1108", "cycle_id": "RE-C041", "started_utc": "2026-10-22T03:47:29.024264+00:00"} -->

<!-- re-report {"iteration": 1108, "iteration_id": "Iteration1108", "cycle_id": "RE-C041", "outcome": "completed", "body_sha256": "f58af0b8d060597ca7de39742d2d68b1b61b916f0f77be43b4be3573f4e37b45"} -->
# Iteration1108 - the authored 4502 cancel gets its consumer acceptance (RE-C041 r1)

**Outcome: the 4502 sibling now has a consumer acceptance of its own.** The history of RE-C037/RE-C038 repeated that the
4502 sibling "still evaluates to the authored close without a consumer acceptance of its own" (Iterations 1081-1084); that
is closed here.

## What was done

The authored route was first traced through the port's own evaluator over the packaged D143 member and the configured RL_5
save rows: 886 -> the reply 4391 -> the page 4394 with the replies 4443/4462/4502; the reply 4443 returns the page 9741 with
the reply 568 AND the policy command 0x0400000A (`L2_1.P143_Zemfira`, `CMD_ALLY_ALL_TARGET`) - the actual order; the reply
568 closes that page with no command at all; the reply 4502 returns `close_requested True` and nothing else - no state write,
no policy, party, item or deferred command.

A real Tk viewer harness (`runs/iteration1108-ally-cancel/viewer_verify.py`, built by patching the retained RE-C037 ally
harness) then drove the COMPOSED route through the production viewer path - `open_zemfira_dialogue`,
`select_calculated_zemfira_choice`, `close_calculated_zemfira_dialogue` - so the session state overrides carried:

1. the order is established with the 4443 branch (POLICY_SET, the native code 1, the authored policy name, the admitted
   companion);
2. the authored 568 closes that page;
3. the ORDINARY re-entry shows a page - the harness records the page it actually showed ([886, 892, 6645, 4391] in the
   observed run) and takes the cancel from THAT page, because the D143 root selects its party page by `L23_zevfira_povtor`
   and the 4443 branch writes no state;
4. the reply 4502 (the authored cancel, row text "Ничего, я передумал.") closes the dialogue with an empty state and no
   party command;
5. the readback is taken from the STORED policy, recomputed after the close (`state['zemfira_policies'].readback(...)`) -
   `state['zemfira_policy_result']` is refreshed only by a policy-carrying branch and still holds the 4443 result, so it is
   recorded separately as the vacuity guard;
6. the world movement resumes and settles on the cell [71, 79].

**Result: the actual prior order survives the authored cancel** - the stored policy still reads POLICY_SET with the code 1,
the authored policy name and the admitted companion after the close.

## The discriminating contrast

The initially unconfigured-order case is the contrast: the same cancel taken from the page 4394 without the 4443 order ever
being applied leaves NO policy state at all (the readback is absent, because the cancel carries no policy command and
`apply_zemfira_branch` therefore never creates one), while the composed arm reads POLICY_SET. The order, not the close, is
what the readback reports. The close paths (`close_calculated_zemfira_dialogue`, `dismiss_zemfira_dialogue`) touch neither
the policy state nor the session state, so a close-only ablation would be identical BY CONSTRUCTION and could not exclude a
clear-on-close alternative - that alternative is excluded structurally by the code, not by an ablation, and is reported as
such.

## Acceptance

Four arms, all clean (0 errors, 0 failures, 0 callback exceptions), and the realized scale is measured from the session's own
output (the composed canvas 1024x768 at the requested scale 1, 512x384 at the requested scale 2):

| arm | scale | realized scale | canvas | clean |
|---|---|---|---|---|
| ally-4502 (the composed route) | 1 | 1 | 1024x768 | yes |
| ally-4502 | 2 | 2 | 512x384 | yes |
| ally-4502-noorder (the contrast) | 1 | 1 | 1024x768 | yes |
| ally-4502-noorder | 2 | 2 | 512x384 | yes |

## Limits

The reply rows remain calculated PORT_ONLY choices: the native reply selection, the native close and the native re-entry
were never observed, so this is a calculated composition and not native parity. The port's native ally DECISION stays
unsupported (the readback reports POLICY_SET with decision None and the decision_limit). The order preservation is a property
of the port's code path, not a native observation. The native 892/900 results, the native closure and the native re-entry stay
unobserved; the marker/hit/dismiss policy remains PORT_ONLY; the whole project is NOT complete.

## Next

The interval continues: the next start must add the real required-input refusal/restoration with an actual same-session retry
to this composed cancel route, and the matched close-only ablation must be reported as identical by construction rather than
as an exclusion.
<!-- /re-report -->

<!-- re-start {"iteration": 1109, "iteration_id": "Iteration1109", "cycle_id": "RE-C041", "started_utc": "2026-10-22T07:32:34.795684+00:00"} -->

<!-- re-report {"iteration": 1109, "iteration_id": "Iteration1109", "cycle_id": "RE-C041", "outcome": "completed", "body_sha256": "135165f6cbc8729f418272cb7a2a8f0a4c3a3c0d9342450cf1ec602e8b2360a6"} -->
# Iteration1109 - a refused required input no longer costs the order (RE-C041 r1)

**Outcome: the composed cancel route now survives a real required-input refusal.** The refused input is restored in-session
and the SAME route is retried through the real reply controls, so the order is established, cancelled and read back in ONE
session.

## What was done

The retained RE-C037 ally harness was patched so the two arms that refuse a REQUIRED INPUT finish the whole composed route
after the restoration:

* **ally-wrong-actor** - the named actor is outside the admitted roster, so the 4443 command is REFUSED: the visible error is
  "the ally policy target 'L2_1.P143_Zemfira' is not in the party", no order is stored and the roster is empty. The roster is
  then RESTORED in-session and the same route is retried through the real reply controls.
* **ally-unsupported-policy** - the policy name is replaced by a value that is not a native literal, so the command is
  REFUSED; the native policy table is RESTORED in-session and the same route is retried.

In both arms the retried route runs to its end: the order is established (POLICY_SET, the native code 1, the authored policy
name, the admitted companion), the authored 568 closes that page, the ordinary re-entry shows the page it actually showed
([886, 892, 6645, 4391]), the authored cancel 4502 closes the dialogue with an empty state and no party command, and the
readback taken from the STORED policy after the close STILL reads POLICY_SET with the code 1 - the order survives the cancel
even in the restored-and-retried session. The world movement resumes and settles on the cell [71, 79].

## The close-only contrast

The close paths (`close_calculated_zemfira_dialogue`, `dismiss_zemfira_dialogue`) touch neither the policy state nor the
session state, so a close-only ablation would be identical to the composed arm BY CONSTRUCTION and cannot be reported as
excluding a clear-on-close alternative. The discriminating contrast is the unconfigured-order case (the green
`ally-4502-noorder` arm of Iteration1108), where the same cancel leaves NO policy state at all: the order, not the close, is
what the readback reports.

## Acceptance

Four arms, all clean (0 errors, 0 failures, 0 callback exceptions), with the realized scale measured from the session's own
output (the composed canvas 1024x768 at the requested scale 1, 512x384 at the requested scale 2):

| arm | scale | realized scale | canvas | refused | restored | after the cancel | resumed cell |
|---|---|---|---|---|---|---|---|
| ally-wrong-actor | 1 | 1 | 1024x768 | refused, no order | POLICY_SET | POLICY_SET (code 1) | [71, 79] |
| ally-wrong-actor | 2 | 2 | 512x384 | refused, no order | POLICY_SET | POLICY_SET (code 1) | [71, 79] |
| ally-unsupported-policy | 1 | 1 | 1024x768 | refused, no order | POLICY_SET | POLICY_SET (code 1) | [71, 79] |
| ally-unsupported-policy | 2 | 2 | 512x384 | refused, no order | POLICY_SET | POLICY_SET (code 1) | [71, 79] |

## Limits

The reply rows remain calculated PORT_ONLY choices: the native reply selection, the native close and the native re-entry were
never observed, so this is a calculated composition and not native parity. The port's native ally DECISION stays unsupported.
The order preservation after the cancel is a property of the port's code path, not a native observation. The native 892/900
results, the native closure and the native re-entry stay unobserved; the marker/hit/dismiss policy remains PORT_ONLY; the
whole project is NOT complete.

## Next

The interval's third start (1110) is the last of RE-C041 r1: it must complete the interval's acceptance set and close the
interval, or the r1 review must be requested.
<!-- /re-report -->

<!-- re-start {"iteration": 1110, "iteration_id": "Iteration1110", "cycle_id": "RE-C041", "started_utc": "2026-10-22T07:48:46.567346+00:00"} -->

<!-- re-report {"iteration": 1110, "iteration_id": "Iteration1110", "cycle_id": "RE-C041", "outcome": "completed", "body_sha256": "e44bbdc3e6a7045b499c17a1bbdcc7d32cabe97f775bd4032823a7a7a1f4a797"} -->
# Iteration1110 - the r1 review's four gates are closed (RE-C041 r2)

**Outcome: the r1 review's gates are closed by measurement, not by assertion.** The review found the original acceptance unmet
on four counts; this iteration closes each of them in one real Tk session per arm, at the realized scales 1/2.

## 1. The readback is observed in a POST-CANCEL ordinary actor re-entry

The route is now: order (4443) -> the authored 568 close -> re-entry #1 (the cancel is taken from the page that re-entry
actually showed, [886, 892, 6645, 4391]) -> the authored cancel 4502 -> the close -> **re-entry #2** (the marker click, the page
it shows: [886, 892, 6645, 4391]) -> **the policy readback observed IN that re-entry** -> the dismissal -> the world movement,
which resumes and settles on the cell [71, 79]. The readback taken in the session right after the close is no longer the
observation; the post-cancel re-entry reads POLICY_SET with the native code 1 and the authored policy name.

## 2. The cancel-to-close connection is ablated and restored in-session

The port's close path ends in `interaction.DialoguePresentation.receive`, so the ablation removes the presentation's CLEAR
for that execution. The close then cannot complete: the page stays open and the port shows its own visible error ("calculated
Земфира close header did not clear the presentation"). The established order's readback is **UNCHANGED** - identical **BY
CONSTRUCTION**, because the close touches neither the policy state nor the session state; this does **not** exclude a
clear-on-close alternative. The connection is restored in-session and the **same route is retried** to its end, where the
cancel closes the dialogue and the post-cancel re-entry reads the order back.

## 3. The required PACKAGED SOURCE is refused after an order exists, and restored

The packaged source is the configured RL_5 entry rows read through the port's own loader. It is broken for the post-cancel
re-entry, so the re-entry fails closed with the port's own visible error ("saved variable 'L23_zevfira_povtor' is absent") and
publishes no page, while the **established order survives**. The packaged source is restored in-session and the **same
re-entry is retried**, opening the page and reading the order back. The authoritative saves are not touched.

## 4. The phase frames, the preservation comparison and the acquisition-time pins

Each arm retains the frames of the page 4394 with the 4502 row, the world after the cancel, the post-cancel re-entry, the
refused re-entry and the ablated close. The session invariants are compared across the route, the input pins are recorded at
acquisition time (both re-entries' marker coordinates and the page each showed), and the packaged dialogue member's digest
**as read** (sha256 `1b3157142f5a0cf29f131853aaf83019f01a9c9b29847f9b1fe13a31cb98ace0`) is recorded next to the patched
harness's hash and the retained base harness's hash
(`c1936138253e4f21db0fa11af4c9bf00baef0cb55e1ab276f5ed55611ef4ae2a`).

## Acceptance

Six arms, all clean (0 errors, 0 failures, 0 callback exceptions), the realized scale measured from the session's own output
(the composed canvas 1024x768 at scale 1, 512x384 at scale 2):

| arm | scale | post-cancel re-entry | readback | ablation / refusal | resumed cell |
|---|---|---|---|---|---|
| ally-4502-post | 1 | [886, 892, 6645, 4391] | POLICY_SET (code 1) | - | [71, 79] |
| ally-4502-post | 2 | [886, 892, 6645,  4391] | POLICY_SET (code 1) | - | [71, 79] |
| ally-4502-close-ablation | 1 | [886, 892, 6645, 4391] | POLICY_SET (code 1) | the clear removed once; the order unchanged; the connection restored | [71, 79] |
| ally-4502-close-ablation | 2 | [886, 892, 6645, 4391] | POLICY_SET (code 1) | as above | [71, 79] |
| ally-4502-source-refusal | 1 | [886, 892, 6645, 4391] | POLICY_SET (code 1) | the packaged source refused ("L23_zevfira_povtor is absent"); the order survived; the source restored | [71, 79] |
| ally-4502-source-refusal | 2 | [886, 892, 6645, 4391] | POLICY_SET (code 1) | as above | [71, 79] |

## Limits

The reply rows remain calculated PORT_ONLY choices: the native reply selection, the native close and the native re-entry were
never observed, so this is a calculated composition and not native parity. The port's native ally DECISION stays unsupported.
The order's survival across the cancel is a property of the port's code path, not a native observation, and the clear-on-close
alternative is excluded structurally by the code rather than by the ablation. The native 892/900 results, the native closure and
the native re-entry stay unobserved; the marker/hit/dismiss policy remains PORT_ONLY; the whole project is NOT complete.

## Next

The r2 interval continues: the next start (1111) closes the remaining review qualifications that are not per-run observations
- the session-invariant comparison (the original owner/items/quests/diary/RNG invariants) and the explicit comparison of the
presentation and the modal-input behaviour between the composed arm and the ablated arm - and the interval's third start (1112)
closes it or the r2 review is requested.
<!-- /re-report -->

<!-- re-start {"iteration": 1111, "iteration_id": "Iteration1111", "cycle_id": "RE-C041", "started_utc": "2026-10-22T08:30:25.012119+00:00"} -->

<!-- re-report {"iteration": 1111, "iteration_id": "Iteration1111", "cycle_id": "RE-C041", "outcome": "completed", "body_sha256": "83cab997e2da3d02e23d3595a50ca2aa39e1f951f6b1ace462564e24f52fe64c"} -->
# Iteration1111 - the r1 review's preservation item is closed by measurement (RE-C041 r2)

**Outcome: the preservation item is closed, and the misattributed input pin is corrected.** Three corrections and one addition,
all measured in the same production viewer path and the same real Tk event loop as Iteration1110.

## 1. The input pin is the authored member of the dialogue the route reads

The member digested **as read** is now the port's own constant `dialogue_entry.ZEMFIRA_DIALOGUE_MEMBER` -
`scripts\dialogs\zlato_czen_1\l2_1.p143_zemfira.d143.age.cs`, sha256
`2e624fc8e4b337e8325c7db4d5a3423e46eb4d970f0c86d881c65ba07fdbbccd` - the very bytes the cancel leg reads. The independent
recomputation from the immutable `scripts.pak` confirms it. The Iteration1110 evidence's digest belonged to the **zaletny
leader's** member; that evidence is corrected in place (the report body is frozen and retained as recorded) and the
misattribution is stated there.

## 2. An empty session state is no longer conflated with None

`world_state` now tests the session state with `is not None` and records `session_state_is_empty`. The observed session state
after the cancel is the **empty mapping `{}`** - previously it was reported as `None`, which made "no session state" and "an
empty session state" indistinguishable.

## 3. The configured save is unchanged across the session

The configured RL_5 save (`Saves\slot1.sav`, 495544 bytes) has sha256
`a52e2e801870c332ad8eb397e4138a15345a644d9e168846db0c4de2bc4a528c` both **before** the session and **after** it, in all six
arms. The save is a read-only authoritative input, so the unchanged digest is the preservation proof for the save-side state
the session does not model.

## 4. The composed and the ablated arms are compared, not inferred

Both arms delivered nine records. The ablated arm's own observation is the presentation and the modal input: with the
presentation's clear removed the close cannot complete, the page **stays open** with the port's visible error, and the ground
input is then ordinary input again - while the order's readback is unchanged in both arms. The presentation and the
modal-input behaviour are therefore **compared**, not inferred from policy equality.

## Acceptance

Six arms, all clean (0 errors, 0 failures, 0 callback exceptions): `ally-4502-post`, `ally-4502-close-ablation` and
`ally-4502-source-refusal` at the realized scales 1/2. In every arm the post-cancel re-entry showed `[886, 892, 6645, 4391]`
and the readback observed **in** that re-entry was `POLICY_SET` with the native code 1, and the movement resumed and settled on
the cell `[71, 79]`.

## Limits

The port does not **model** the save-side owner/items/quests/diary/RNG invariants in its session state: their preservation is
proven by the configured save's unchanged digest, not by a session-level comparison, because the session carries no such state
to compare. The comparison that is performed covers the party roster, the session state, the world position, the camera and the
delivery records. The reply rows remain calculated PORT_ONLY choices; the native reply selection, the native close and the native
re-entry were never observed; the port's native ally DECISION stays unsupported; the order's survival across the cancel is a
property of the port's code path, not a native observation; the native 892/900 results, the native closure and the native
re-entry stay unobserved; the marker/hit/dismiss policy remains PORT_ONLY; the whole project is NOT complete.

## Next

The r2 interval's third start (1112) closes the interval honestly - the composed cancel route, the post-cancel re-entry, the
cancel-to-close ablation with its in-session restoration, the required packaged-source refusal with its in-session restoration
and the preservation proof are all accepted - or the r2 review is requested.
<!-- /re-report -->

<!-- re-start {"iteration": 1112, "iteration_id": "Iteration1112", "cycle_id": "RE-C041", "started_utc": "2026-10-22T13:14:39.574940+00:00"} -->

<!-- re-report {"iteration": 1112, "iteration_id": "Iteration1112", "cycle_id": "RE-C041", "outcome": "completed", "body_sha256": "5e0f708614588aa612619f4fe824083953fde23b07832976d87a0d41ee0bb2ea"} -->
# Iteration1112 - the packaged bytes are refused, and the port's fail-closed contract is repaired (RE-C041 r2)

**Outcome: the required packaged source is now refused at the package reader itself, and the refusal exposed a real defect in
the port, which is repaired and covered by a regression test.**

## The defect the refusal exposed

`zemfira_graph`'s own docstring promises to "Parse the exact packaged dialogue graph, or fail closed" - but an unreadable
member made `cs_reader.read_cs` raise **`CsError`**, which is **not** a `ValueError`. It therefore escaped the callers'
`except ValueError` and aborted the session as a Tk callback error instead of producing the visible error. The repair
translates the reader's `CsError` into the port's own `DialogueEntryError` ("the packaged dialogue graph could not be read:
..."), which *is* a `ValueError`, so the existing handlers fail closed with the visible error and no mutation. A new regression
test in `tests/test_zemfira_entry.py` asserts that an unreadable packaged member raises `DialogueEntryError` and that the
refusal is catchable as a `ValueError`.

## The refusal itself

With the **package reader** (`pak_reader.Pak.read`) returning unreadable bytes for Земфира's authored member
(`scripts\dialogs\zlato_czen_1\l2_1.p143_zemfira.d143.age.cs`) for the post-cancel re-entry only, the port's own guard fires:
the re-entry fails closed with the port's visible error ("the packaged dialogue graph could not be read: header_word_0
544501614 != size 19"), publishes no page and mutates nothing. The refusal is the port's own refusal of bytes it cannot parse -
not an invented error. The **established order survives** the refused re-entry (the stored policy still reads `POLICY_SET`), the
reader is **restored in-session**, and the **same re-entry is retried**: it opens the page `[886, 892, 6645, 4391]`, reads the
order back *in that re-entry*, and the world movement resumes and settles on the cell `[71, 79]`.

## Acceptance

| arm | scale | result |
|---|---|---|
| ally-4502-pak-refusal | 1 | clean - the bytes refused once, the order survived, the reader restored, the retry read the order back, the movement resumed |
| ally-4502-pak-refusal | 2 | clean - as above |
| ally-4502-post (control) | 1 | clean - the composed route is unaffected by the repair |

All arms: 0 errors, 0 failures, 0 callback exceptions. The configured save's digest is identical before and after every session,
and the packaged member's digest as read is Земфира's own member (sha256 `2e624fc8…`), with the retained base harness's hash
recorded next to the patched harness's.

## Limits

The port does not **model** the save-side owner/items/quests/diary/RNG invariants in its session state: their preservation is
proven by the configured save's unchanged digest, not by a session-level comparison. The reply rows remain calculated PORT_ONLY
choices - the native reply selection, the native close and the native re-entry were never observed. The port's native ally
DECISION stays unsupported. The order's survival across the cancel is a property of the port's code path, not a native
observation, and the clear-on-close alternative is excluded structurally by the code rather than by the ablation. The native
892/900 results, the native closure and the native re-entry stay unobserved; the marker/hit/dismiss policy remains PORT_ONLY;
the whole project is NOT complete.

## Next

The r2 interval is spent (1110, 1111, 1112 - three of the three budgeted starts), so the r2 review is requested. The interval's
delivered outcome: the composed cancel route, the post-cancel re-entry observation, the cancel-to-close ablation with its
in-session restoration, the required packaged-source refusal at both the entry-rows and the package-reader level with their
in-session restorations, the preservation proof, and the repaired fail-closed contract.
<!-- /re-report -->
