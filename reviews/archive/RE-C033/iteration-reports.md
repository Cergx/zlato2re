<!-- re-reports {"cycle_id":"RE-C033","revision":2,"review_baseline":1052,"N":3} -->

# Active autonomous RE iteration reports

RE-C033 r2,G2; original baseline1048,review1052,N3 NEW starts,0/3;
cycle4/10 starts1049–1052, four completed reports, no unfinished IDs.
Firstunused1053, pending default verify-revision/revise of
`reviews/transitions/RE-C033-r1-to-r2.json`. No reset or closed-cycle reporter.

Outcome: one registered RL_5 NPC initial dialogue through supported movement,
current-camera target input, modal rejection/close and next movement at scales1/2,
with independently backed source/identity/entry inputs and connection ablation/
restoration. Authored Zemfira initial entry is established; full acceptance pending.

RE-C032 CLOSED PARTIAL at10/10 starts1039–1048; all ten canonical starts/reports
preserved VERBATIM under `reviews/archive/RE-C032/iteration-reports.md` and
final task-plan-r3.md/closure.json. Nine partial/one completed reports, no
unfinished IDs. Native southwest route/arrival and actual scale1/2 in-session
acceptance delivered; both restored1048 runs contain real teardown TclError,
so unqualified callback-clean exit is unmet. Original1048 report unchanged.
Native one-correction arm remains unverified; no C032 extension or renamed route.
Review:`reviews/review-RE-C032-r3.md`. Archives/accounting/preimage hashes and
successor metadata were validated BEFORE this genuine-cycle reset.

Append canonical start/report markers below through `tools/re_workflow.py`.

<!-- re-start {"iteration": 1049, "iteration_id": "Iteration1049", "cycle_id": "RE-C033", "started_utc": "2026-10-21T03:54:36.110873+00:00"} -->

<!-- re-report {"iteration": 1049, "iteration_id": "Iteration1049", "cycle_id": "RE-C033", "outcome": "completed", "body_sha256": "87066c850a2a03f3a39f1c554ae82f3972c1341bb2823110f7ae93d48d613402"} -->
# Iteration1049 — RE-C033 r1 (G2, 1/4) — authored Zemfira dialogue, finite entry inputs, source-calculated initial page

**Outcome: completed.** The plan's first dependent step is closed for one registered RL_5 NPC: the exact authored dialogue, the runtime actor identity and the finite entry inputs of the initial page are established from source, calculated by the port, and independently confirmed by a freshly gated native frame. No reply was selected; the click path integration is the next step.

**The authored dialogue is the engine's own loader input (PROVEN_STATIC).** The level person record `levels\single\l2_2_1\l2_2_1.sef` places person `L2_1.P143_Zemfira` (Земфира, tribe `L2_zemfira`, literary_name 12, position 110 63) with `scr_dialog "zlato_czen_1\l2_1.p143_zemfira.d143.age"`. The Server template `scripts\dialogs\%s.cs` resolves that key to the exact packaged member `scripts\dialogs\zlato_czen_1\l2_1.p143_zemfira.d143.age.cs` (21543 bytes, sha256 `2e624fc8e4b337e8325c7db4d5a3423e46eb4d970f0c86d881c65ba07fdbbccd`, Tier A, 1311 nodes, exact end, zero out-of-range links). This closes the Iteration902/903 open item "scene-directory resolution to the D143 member"; the `ally_sprite.scr` annotation `//L2_1.P143_Zemfira.D143` is only a cross-reference. The runtime actor identity joins through `scripts\persons\l2_1.p143_zemfira.scr`, whose `res_name "L0.P1044_Zemfira"` is the resource of the registered Client type2 entity ID2.

**The missing operator is now proven (PROVEN_STATIC).** Server `FUN_1403A010` case 0 (node+0x3C == 0) evaluates the +0x10 child, returns 1 without reading the +0x14 child when it is nonzero, and otherwise evaluates the +0x14 child: tag 0 is boolean OR with short-circuit (captured decompilation `runs/iteration903-tag2-consumer/query-console.log`). The D143 graph has exactly two tag-0 nodes, each with two tag-2 AND children.

**The finite entry inputs are three variables.** With a fresh dialogue (`LastPhrase` 0) the D143 path reads only `LastPhrase`, `L23_IvlisHome_HelpIvlis` and `L23_zevfira_povtor`; `LastAnswer` is not read on the initial path. The two L23 values come from the configured slot1 RL_5 save's 945 persisted BT_VARS rows: 26.0 and 10.0. Both are also declared in the packaged `scripts\dialogs_special\zlato_vars.scr` (lines 569 and 578), and an archive-wide scan of every configured `.scr`/`.cs`/`.csx` member found the only level writers of `L23_IvlisHome_HelpIvlis` (`l1_2_6/core.scr` = 9, `l52_2/core.scr` = 13) and none for `L23_zevfira_povtor`; the RL_5 level ships no person or core script, so a live RL_5 session keeps the saved values.

**The source-calculated page is D_Say(886) with replies 892, 6645 and 4391**, no state write, 149 graph nodes, ending cleanly; the SDB text is `О чем ты хотел поговорить?`, `Ни о чем. Пойдем дальше.`, `Я хотел, что бы ты подождала меня здесь.`, `Я хотел бы поговорить о твоей манере боя.`. The page is value-selected, not hardcoded: over the ten configured saves the same fresh-entry calculation yields 886 for slot1 only, 14316 (reply 13015) for slots 2/3/6 and 14302 (reply 14303) for slots 0/4/5/7/8/9, and the packaged fresh defaults (0/0) never reach 886. With the saved nonzero `LastPhrase` the graph ends after 127 nodes with no D_Say in every slot, so the observed page also proves the dialogue is entered with a fresh phrase.

**Independent native observation (PROVEN_RUNTIME).** One bounded disposable slot1 run passed seven screenshot-content gates, derived a fresh cursor candidate from the gameplay frame and clicked only after a fresh unique join of Client type2 ID2 (`0x1098a068`) with the unique Server type2 actor key2 (`0x10523ea8`): one move-then-hold of 0.35s, no keyboard, no save, no second click. The pre-click gate frame shows the outdoor scene with no dialogue panel; the post-click frame shows the panel headed `Земфира: О чем ты хотел поговорить?` with exactly those three numbered replies. The runner completed with return code 0 and empty stderr, and process enumeration afterwards found no GoldenLand/DXWnd rows. The run's `execution-manifest.json` inherits the 897 template purpose string, which still says "Server key3"; the executed gate used actor key2.

**Production change.** `replay/dialogue_entry.py` (new) resolves the authored dialogue from the level person record, verifies the person-script `res_name` and the packaged member, builds the entry state from the configured save and calculates the page; `replay/cs_dialogue.py` evaluates the native tag-0 OR arm and admits `L23_zevfira_povtor` as a supported read. `tests/test_zemfira_entry.py` (7 tests) pins the contract and the native page text; two new operator tests in `tests/test_cscript_dialogue_subset.py` pin the OR arm and its short-circuit. RED/GREEN: mutating OR to AND in the evaluator made the operator test fail (222 != 111) and the suite red; restoring the native arm returned it to green. The Zemfira page test is deliberately insensitive to that arm because both tag-0 operands are false on the slot1 path. A pre-existing unrelated suite defect (the committed test file called `_calculated_retained_kotar_repeat` without importing it, so that file was red at HEAD) was repaired with the missing import so the suite could be verified.

**Remaining limits.** The port still does not open the page from a target click; the Zemfira actor visible in the RL_5 scene is a global-map actor and the RL_5 level ships no person record, so the engine dispatch for the global-map actor itself stays unproven (the level person record is the authored loader input for the same person id and the native frame confirms the same graph); the native site that resets `LastPhrase` to 0 is not recovered; reply selection and effects stay unobserved; the `money`, `slava` and `HeroHasParty` predicates remain unsupported, so the other slots' pages still fail closed in the port.

**Next.** Integrate the calculated Zemfira initial page into the RL_5 target interaction through the existing movement and current-camera producers (target → calculated page → explicit dismiss → next movement) with scale1/2 consumer acceptance, without selecting a reply and without opening a page for an actor whose identity or entry inputs are not source-backed; record the native page's own dismiss/reply ordering separately. Evidence: `evidence/product-iteration-1049.json`; run: `runs/iteration1049-zemfira-initial-page/`; analysis: `runs/iteration1049-zemfira-d143-entry/entry-analysis.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 1050, "iteration_id": "Iteration1050", "cycle_id": "RE-C033", "started_utc": "2026-10-21T04:25:33.128109+00:00"} -->

<!-- re-report {"iteration": 1050, "iteration_id": "Iteration1050", "cycle_id": "RE-C033", "outcome": "completed", "body_sha256": "faa11fe037efc1a12957a0d8db8bfb9dc6ad784d321dfa79764a3c6e23702d8f"} -->
# Iteration1050 — RE-C033 r1 (G2, 2/4) — RL_5 Zemfira target opens the calculated page

**Outcome: completed.** The plan's second dependent step is integrated and accepted for one registered RL_5 NPC: a real target click in the RL_5 movement viewer opens the source-calculated Земфира initial page through the existing delivery and presentation producers, ground input is blocked while it is open, an explicit control closes it, and the movement path works again afterwards. Reply selection stays out of scope and the native dispatch of the global-map actor stays unproven.

**The target resolves through the current camera (PROVEN_RUNTIME).** The registered actor's retained native capture position is world `[774,796]` (cell `[64,88]`) with native camera origin `[176,294]` and viewport 1024x720 — exactly the RL_5 movement scenario's world/camera space — so the marker resolves to screen `(598,502)` at the start camera and moves with every camera change. After one `Pan view up` step the same screen point resolves to world `[774,780]` and opens no page. The marker is a labelled PORT_ONLY cross drawn in world coordinates inside the production compositor: it is not a native body, the live actor pose is not tracked, and no native distance, hit geometry or sprite is claimed.

**The page is calculated, not captured (PROVEN_RUNTIME).** The production path delivers keys `[886, 892, 6645, 4391]` with the four exact SDB lines and source `CSCRIPT_CALCULATED`, captured from the production `DialoguePresentation.receive` in both sessions, and the displayed dialogue box is pixel-exact against the same production composition of those lines (998x223 region at scale 1, 499x111 at scale 2).

**The modal and dismiss contract holds.** While the page is open a ground click changed neither the actor position nor the destination and the page stayed open. The dismissal is an explicit labelled PORT_ONLY control, because the native close policy of this dialogue was not recovered; after it, a ground click again commands movement and the actor settles on the requested cell `[71,79]`.

**The viewer teardown is callback-clean now.** The previously recorded teardown race — a queued `movement_tick` calling `focus_force` on a destroyed root — no longer occurs: the tick is cancelled on quit, `refresh()` checks that the root still exists, and the focus request is guarded because a re-entrant `root.update()` inside `refresh` can destroy the root. Both sessions ended through the viewer's own `Quit viewer` control with zero callback exceptions.

**The acceptance found its own defect.** The new overlay initially scaled the dialogue box twice, because the viewer's `dialogue_box` is already expressed in the scaled frame's coordinates; that clipped the third reply at scale 2. The box is now used unchanged, and the scale-2 frame shows all three replies.

**Production.** `replay/input_play.py` gained the target marker, the click routing, the calculated-page delivery, the explicit dismiss control, the dialogue overlay for the RL_5 view and the teardown repairs; `replay/dialogue_entry.py` gained the marker/hit/save-row producers; `tests/test_zemfira_entry.py` grew to 12 tests (marker contract, camera-relative hit, RL_5 entry rows, page assembly, fail-closed cases). The suite is 404 tests OK.

**Acceptance.** Two fresh real-Tk RL_5 sessions at scales 1 and 2 drove the actual viewer through its own widgets and observed the live viewer's movement, state, frame and presentation objects; both ended with 0 errors, 0 failures and 0 callback exceptions. Harness: `runs/iteration1050-zemfira-target/viewer_verify.py`; artifacts: `runs/iteration1050-zemfira-target/scale1/` and `scale2/`.

**Remaining limits.** The engine's own dispatch of the global-map actor to the D143 graph is still not observed natively; the marker uses the retained capture position rather than a tracked live pose; reply selection, reply effects and follow-on dialogue remain unimplemented and unobserved; the dismissal is PORT_ONLY; other slots' pages still fail closed on the unsupported `money` comparison; and the wrong-identity case is covered by the unit-level hit policy rather than by a separate in-session click on a non-target actor.

**Next.** Iteration1051 closes the remaining in-session acceptance gaps for the same path: a wrong-identity/non-target click and a HUD click that must fail closed without opening a page, the page's own ordering against the native contract in one session, and a separate record of the native page's dismiss and reply ordering. Evidence: `evidence/product-iteration-1050.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 1051, "iteration_id": "Iteration1051", "cycle_id": "RE-C033", "started_utc": "2026-10-21T04:52:40.643026+00:00"} -->

<!-- re-report {"iteration": 1051, "iteration_id": "Iteration1051", "cycle_id": "RE-C033", "outcome": "completed", "body_sha256": "1c4a6629a602cfdf216c2a456088abf7db604f29b7b7e8b5bf61e508bf0afddd"} -->
# Iteration1051 — RE-C033 r1 (G2, 3/4) — fail-closed target policy and the native close probe

**Outcome: completed.** No production behaviour changed in this iteration: it is acceptance of the Iteration1050 integration plus a bounded native measurement. The in-session fail-closed policy of the Земфира target path is now accepted at scales 1 and 2, and the native close probe produced a measured negative.

**A click beside the marked actor is not the marked actor.** In both sessions a click 60 px to the right of the marker opened no page and was dispatched as ordinary ground input: the mover accepted the cell and the actor walked to `[69,88]`. The target click remains the only path that opens the page.

**A click in the declared-art HUD band is neither ground input nor a target.** It opened no page and changed neither the destination nor the actor position.

**The calculated page reproduces the native row ORDER.** The delivered lines are asserted against the native frame's recorded order — the prompt `О чем ты хотал поговорить?` followed by the three numbered replies — so the port's page is the native page, not merely the same key set.

**The whole previously accepted path still holds in the same sessions:** the staged ground command moved the actor to `[72,80]`, the target click opened the page with a pixel-exact dialogue box, the ground click while the page was open changed nothing, the PORT_ONLY dismiss control closed the page, the following ground command settled the actor on `[71,79]`, the stale screen point after a camera change opened no page, and the teardown through the viewer's own `Quit viewer` control produced no callback exception.

**The native page does not close on ESC (PROVEN_RUNTIME NEGATIVE).** In the bounded native session the page was opened by the fresh unique Client type2 ID2 / Server actor key2 join, and the frame captured 2.5 s after an injected ESC is pixel-identical to the frame captured right after the click inside the panel region: 0 of 105,084 panel pixels changed, with the four frame-derived text bands (the prompt at x=215 and the three reply rows starting at x=245) unchanged. The 1,143 changed whole-frame pixels (0.15%) are outside the panel, in the animated scene.

**The native reply-row close was not reached.** Of three bounded native attempts, one recorded the ESC negative but aborted its own record on a local path-type bug, one never reached a click because the screenshot-derived actor scan found no qualifying coloured component (the registered actors were outside the proven crop), and one never reached a click because the fresh ID2 identity gate did not pass. The scan was widened to every coloured component for the last attempt; the identity gate was never weakened. The port therefore keeps its explicit labelled PORT_ONLY dismiss control.

**Verification.** Two fresh real-Tk RL_5 sessions at scales 1 and 2, each phase run exactly once, 0 errors, 0 failures, 0 callback exceptions. Native session: `runs/iteration1051-zemfira-dismiss/` with the frames `hover-615-334.png` and `dismiss-after-esc.png`; the two bounded attempts that never reached a click are preserved in `runs/iteration1051-zemfira-dismiss-b/` and `runs/iteration1051-zemfira-dismiss-c/`. The suite is unchanged at 404 tests OK.

**Remaining limits.** The native close policy is still unknown (ESC is excluded by measurement, the reply-row close unobserved); reply selection, reply effects and the follow-on dialogue remain unimplemented and unobserved in both the port and the native game; the engine's own dispatch of the global-map actor to the D143 graph is still not observed natively; the marker still uses the retained capture position rather than a tracked live pose; and the wrong-identity and HUD cases are proven with the port's own camera and placement, not by a native wrong-identity click.

**Next.** Iteration1052, the last start of this review interval, makes one further bounded native attempt at the native close ordering: open the page in a session where the registered actors are adjacent, derive the first numbered reply row from the captured frame, click exactly that row and record whether the panel closes and what follows. If the native close still cannot be observed, the bounded limit is recorded and the interval review is requested. Evidence: `evidence/product-iteration-1051.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 1052, "iteration_id": "Iteration1052", "cycle_id": "RE-C033", "started_utc": "2026-10-21T05:08:15.072284+00:00"} -->

<!-- re-report {"iteration": 1052, "iteration_id": "Iteration1052", "cycle_id": "RE-C033", "outcome": "completed", "body_sha256": "095af4146be3cab317a6747c01ace35ddb3fc29c1ab61c5a86fd02d6b691dfde"} -->
# Iteration1052 — RE-C033 r1 (G2, 4/4) — native close ordering bounded

**Outcome: completed.** The last start of this review interval bounds the native close ordering of the Земфира page. ESC is excluded by measurement in three independent sessions; the native reply-row close is still unobserved after seven diagnosed native attempts. No production behaviour changed.

**ESC is excluded (PROVEN_RUNTIME NEGATIVE, THREE SESSIONS).** In every session where the page was open, the frame captured 2.5 s after an injected ESC differs from the frame captured right after the click by at most 7 grey levels per pixel inside the panel region — 0 of 105,084 / 93,618 / 102,564 panel pixels above a difference of 8 — and the four frame-derived text bands (the prompt at x=231-246 and the three numbered reply rows at x=243-245) are unchanged. The residual whole-frame differences (0.15-0.21%) are outside the panel, in the animated scene.

**The client identity gate is necessary but not sufficient for the native activation.** In the last session the fresh unique Client type2 ID2 / Server type2 actor key2 join passed and the single click was sent, yet no dialogue panel appeared: the click landed on the actor's colour region above the body. A native activation needs a point on the actor itself, not merely the hovered record.

**The reply-row close is still unobserved.** Seven bounded native attempts were made and every failure was diagnosed and fixed in the method: a probe record aborted on a local path-type bug; an actor scan that did not qualify because the registered actors were outside the proven crop; an identity gate that compared a stale baseline pointer while the moving actor's client record is re-created; a probe that used the gated menu click whose step queue was exhausted; a click point taken from the top edge of the colour component; a probe record that crashed on a `Path` in the JSON; and finally a row selection that picked the prompt band instead of the first numbered row. The last two attempts opened the page and left it open, which is exactly what a wrong row produces. Clicking the prompt line also leaves the panel unchanged.

**Consequence.** The port keeps its explicit labelled PORT_ONLY dismiss control, and the native close of this dialogue remains an open item rather than a port limitation. The compiled D143 graph already shows the close branch is reachable through a reply selection, which the port does not implement.

**Verification.** Seven bounded native sessions under `runs/iteration1051-zemfira-dismiss{,-b,-c,-d,-e,-f,-g}/`, each with its own manifest and preserved frames; the panel comparisons and the band detection were recomputed offline from the captured PNGs, so the ESC negative does not depend on the in-session record. The suite is unchanged at 404 tests OK.

**Next.** The mandatory RE-C033 r1 interval review is due before any further start. The open items for the next interval are, in value order: a native session whose click point is derived from the actor's body and whose reply-row selector distinguishes the prompt band from the numbered rows, so the native close ordering can be observed; then, if that stays unobservable, a static reading of the D143 close branch so the port's dismiss control can be tied to the authored close path. Evidence: `evidence/product-iteration-1052.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 1053, "iteration_id": "Iteration1053", "cycle_id": "RE-C033", "started_utc": "2026-10-21T05:31:59.361109+00:00"} -->

<!-- re-report {"iteration": 1053, "iteration_id": "Iteration1053", "cycle_id": "RE-C033", "outcome": "completed", "body_sha256": "3683fd8cb23673225a38b2659bc8838069a45ac4cfda9f35baeca3cb2a626cd8"} -->
# Iteration1053 — RE-C033 r2 (G2, 1/3) — the r2 consumer acceptance

**Outcome: completed.** The r2 acceptance is now evidenced at scales 1 and 2 with no production change. Three harness arms, each a fresh real-Tk RL_5 session driving the actual viewer, all with 0 errors, 0 failures and 0 callback exceptions.

**A successful target entry after an ordinary camera change.** The restored sessions enable the viewer's own `Enable camera follow (PORT_ONLY)` control BEFORE the target click, so the camera moves `[176,294]→[176,342]`. The old screen point `[598,502]` then opens no page, while the correctly transformed target point `[598,454]` opens the source-calculated page — dialogue index `zemfira_initial`, the delivered keys `[886, 892, 6645, 4391]` in the native row order, and a pixel-exact dialogue box. The modal blocks the ground input, the PORT_ONLY dismissal closes the page, the following ground command settles the actor on `[71,79]` under the changed camera, and the teardown through the viewer's own `Quit viewer` control is callback-clean. This closes the r1 gap that the retained runs opened at the start camera and panned only afterwards.

**The target→entry connection is ablated and restored.** In the throwaway ablation arm only the dispatch connection that routes the target input to the entry is disabled; the marker, the entry inputs (`L23_zevfira_povtor` 10.0 still readable), the normal movement, the delivery and the compositor are retained and asserted. The SAME actual target click `[598,454]` then opens no page and delivers no record at both scales, while the click falls through to ordinary ground input and the actor moves — the correct, distinguishable behaviour of a click that is no longer a target.

**The real-caller failed-entry control is distinct from the ablation.** With the entry input itself invalid — the configured-save entry rows replaced in the throwaway execution so `L23_zevfira_povtor` is absent — the ACTUAL caller consumes the target click, fails closed with the visible error `saved variable 'L23_zevfira_povtor' is absent`, opens no page and delivers no record at both scales. The ordinary ground behaviour and the settled resume are unchanged, and no default scalar, page or unrelated state is produced.

**Limits.** The ablation lives in the harness rather than in the production module; the marker/hit/dismiss policy stays PORT_ONLY at the retained capture position; the global-map native dispatch, reply selection and reply effects stay unobserved; the other saves' pages still fail closed on the unsupported `money` predicate; and no dismissal was observed after an injected ESC without a positive keyboard-delivery control.

**Next.** The r2 interval review is the next checkpoint and should be requested as soon as an outcome is achieved — N3 is a ceiling, not a quota. If the cycle continues, the next bounded consumer steps are to tie the labelled PORT_ONLY dismiss control to the authored D143 close branch statically, or to extend the same source-calculated entry contract to a second registered actor. Evidence: `evidence/product-iteration-1053.json`; runs: `runs/iteration1053-zemfira-r2-acceptance/`.
<!-- /re-report -->
