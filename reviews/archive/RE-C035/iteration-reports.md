<!-- re-reports {"cycle_id":"RE-C035","revision":1,"review_baseline":1061,"N":4} -->

# Active autonomous RE iteration reports

RE-C035 selected r1/G2,baseline/review1061,N4 NEW starts,0/4,cycle0/10,
firstunused1062. No substantive C035 start recorded. Begin/finish append here
only after default verifies/applies the transition and verifies/acknowledges
the ONE required closed-C034 Russian result.

RE-C034 CLOSED PARTIAL finalr3,acceptance_met:false,1054–1061=8/10 starts,
eight completed canonical reports,no unfinished IDs;r1=4/4,r2=2/2,r3=2/3.
Original baseline1053,review1059,N3. Final plan/reports preserved VERBATIM
under reviews/archive/RE-C034/; all earlier revisions/failed attempts retained.
Closed C033's1049–1053 remain separate. C032 historical teardown errors remain.

Calculated892 close/re-entry/topics, reply-only ablation and1060 current-caller
rejection/restoration supported at scales1/2. Native892 result/close/re-entry
and retained-old-session/duplicate-after-successful-close acceptance remain
UNMET. Invalid/stale keys silently return; only unsupported900 shows an error.
Repeated unsupported900 is not after-close duplicate proof.1061 establishes
rejected-refinement NO click; all r3 scan pointers equal baseline, not observed
record recreation. Final record-activation observer has an unexecuted fresh-
identity-gate bypass after accepted refinement: do not reuse unchanged.
1060/1061 add evidence, not production gameplay. Full corrections/limits:
reviews/review-RE-C034-r3.md.

Successor: exact authored899→900 effect, required producers, real session/result/
re-entry and next movement at scales1/2. Semantics unknown; no guessed wait flag,
ignored operation or renamed native892 campaign. PORT_ONLY/admitted labels stay.
Ready receipt: reviews/transitions/RE-C034-to-RE-C035.json.

Append canonical start/report markers below through tools/re_workflow.py.

<!-- re-start {"iteration": 1062, "iteration_id": "Iteration1062", "cycle_id": "RE-C035", "started_utc": "2026-10-21T07:50:45.689603+00:00"} -->

<!-- re-report {"iteration": 1062, "iteration_id": "Iteration1062", "cycle_id": "RE-C035", "outcome": "completed", "body_sha256": "f1709756abebfe07342a223fb96b7a0928771dbf8966981fca445f19df01d521"} -->
# Iteration1062 — RE-C035 r1 (G2, 1/4) — the authored 900 branch recovered exactly

**Outcome: completed.** The plan's first work item for RE-C035 is done: the exact authored 900 path, the native command semantics, the required producers and the resulting entry conditions are recovered. The port production code is unchanged; the integration is the next milestone.

**The authored 900 branch is exactly three steps (proven packaged, D143 member `scripts\dialogs\zlato_czen_1\l2_1.p143_zemfira.d143.age.cs`, sha256 `2e624fc8e4b337e8325c7db4d5a3423e46eb4d970f0c86d881c65ba07fdbbccd`).** Node 314 issues command `0x04000008` with the single string argument `L2_1.P143_Zemfira`; node 318 writes the script variable `L23_zevfira_povtor = 4.0`; node 321 issues `D_CloseDialog(0)`. The branch was walked with the strict evaluator's own control-flow rules, so the visited path is the authored one and not an inferred summary.

**Command `0x04000008` is `RS_RemoveFromHeroPartyName` (proven static, Server.dll).** The registry function `0x14042464` registers the ID `0x04000008` with the name pointer `0x14091ADC` and the handler `0x14041E24` (the push sequence at `0x14042B3B` and `0x14042B50`). The name was read from the authoritative binary through the PE section map, not guessed — so the effect is named from the native registry, not from the reply wording.

**The native handler semantics are recovered (proven static, `0x14041E24`).** The handler validates the argument type through `FUN_14038c6c`, resolves the person by script name through `FUN_1402914c` (the same resolver the `RS_PersonAddItem` handler uses), locates the person's slot through `FUN_14027f7c`, tests the party-membership bitset at `world+0x2568`, reads the party roster array at `world+0x2564` and calls `FUN_14017134` with the person's party index: it removes that person from the hero's party roster.

**The resulting entry conditions are exact (proven packaged + proven static).** After the 900 branch a fresh dialogue entry with `L23_zevfira_povtor = 4.0` produces `D_Say(15090)`, `D_PlaySound('Zemfira\rada_tebja_videt.ogg')` and command `0x04000007` with the same person name. The registry maps `0x04000007` to `RS_AddToHeroPartyName` (name pointer `0x14091AC4`, handler `0x14041D28`), so the authored script removes Земфира from the hero's party and later adds her back — a closed authored loop whose re-entry page consumes the state write.

**The re-entry gate is exact (proven static + admitted save).** The branch is selected by a tag-10 comparison of the script variable `HeroHasParty` against a tag-15 node; the captured native operator table shows that native case `0xf` returns the SECOND child's value, so the gate is `HeroHasParty > 1.0`, and the admitted RL_5 save holds `HeroHasParty = 2.0`, so the branch is reachable with admitted data. The port's evaluator currently rejects this shape.

**The sibling 4391 branch is also recovered (proven packaged).** The 4443 reply issues `D_Say(9741)`, command `0x0400000A` (`RS_AllyCmd`, name pointer `0x14091BB0`, handler `0x14042308`) with `L2_1.P143_Zemfira` and `CMD_ALLY_ALL_TARGET`, and `D_Answer(568)`. The port still fails closed on it; its producer is not recovered.

**Nothing was fabricated and no scope was invented.** No wait flag, no party owner, no result page and no close were guessed; no native reply was observed or claimed; the ESC probe was not repeated.

**Next.** Iteration1063 integrates the recovered contract: the two party commands with their exact argument shape, the `L23_zevfira_povtor` write, the tag-15 comparison operand and the `HeroHasParty` variable, with a bounded party model in which the removal is a real consumed state with admitted membership — followed by the composed real-Tk consumer at scales 1 and 2. Evidence: `evidence/product-iteration-1062.json`; runs: `runs/iteration1062-zemfira-900-command/`.
<!-- /re-report -->

<!-- re-start {"iteration": 1063, "iteration_id": "Iteration1063", "cycle_id": "RE-C035", "started_utc": "2026-10-21T08:00:00.000000+00:00"} -->

<!-- re-report {"iteration": 1063, "iteration_id": "Iteration1063", "cycle_id": "RE-C035", "outcome": "completed", "body_sha256": "316bc3181948def8fa3de5d00ac3536f6c08d51650421ef391762c9a40cf2a5e"} -->
# Iteration1063 — RE-C035 r1 (G2, 2/4) — the authored 900 party branch integrated and accepted

**Outcome: completed.** The authored reply 900 now executes in the real viewer with its party removal, its state write and its close, and the later entry shows the authored re-entry page that consumes the resulting session state. Accepted at scales 1 and 2 with 0 errors, 0 failures and 0 callback exceptions.

**The authored 900 branch now executes in the port (proven runtime, real Tk, scales 1 and 2).** The reply 900 removes `L2_1.P143_Zemfira` from the hero's party, writes `L23_zevfira_povtor = 4.0` and closes the dialogue. The accepted session drove the real controls: the initial page 886, the topic reply 6645, the topic page 899/900, the authored reply 900, its close, the re-entry, the PORT_ONLY dismiss and the resumed movement.

**The re-entry consumes the session state (proven runtime + proven packaged).** After the branch the session holds `L23_zevfira_povtor = 4.0`, and the next entry shows the authored party page 15090 with the reply 15088 and the sound `Zemfira\rada_tebja_videt.ogg`, and adds Земфира back to the party. The contrast is load-bearing: the persisted rows alone (10.0) still select the initial page 886, which is exactly the reseeding the plan forbids.

**The party roster is a real, admitted membership (proven packaged + proven static).** The new `replay/party.py` admits the membership from the packaged level record — in `levels\single\l2_2_1\l2_2_1.sef` `L2_1.P143_Zemfira` is the only person with a `party\` inventory reference, and only six persons across the 261 packaged level records carry one — and applies the two native commands. The accepted session observed the roster emptied by the removal and restored by the add-back.

**The native command result is the party size (proven static).** Both native helpers (the add `0x14016FCC` and the remove `0x14017134`) end with `movl 0xf44(%edi), %eax; negl %eax; addl $0x4, %eax`, where `world+0xf44` is the party roster count, so a party command returns 4 − the party size. The configured RL_5 save holds `HeroHasParty = 2.0`, which is 4 − 2 for the hero and Земфира: the persisted value is the positive control for the admitted membership, while the removal result is 3.0 and the add-back result is 2.0.

**The re-entry gate is exact (proven static).** The native operator table shows that case `0xf` returns the SECOND child's value, so the D143 gate is `HeroHasParty > 1.0`; the port's evaluator now supports that operand shape, and the re-entry writes the native add result 2.0 into `HeroHasParty`.

**Production changes.** `replay/cs_dialogue.py` (the two party commands, the two writes, the tag-15 operand, the ordered party commands in the result), the new `replay/party.py`, `replay/dialogue_entry.py` (the `HeroHasParty` input and the session-state overrides), `replay/input_play.py` (the session state and the party roster, the branch application after the whole branch was calculated, the re-entry that consumes them), the new `tests/test_zemfira_party.py` (9 tests), the new floor in `tests/run_all.py` and a `replay/README.md` section. The suite is 415 tests OK.

**Nothing was fabricated.** No native reply was observed or claimed, the reply rows remain calculated PORT_ONLY choices, the roster does not model the native party formation or the companion's follow behaviour and moves no actor, and the ESC probe was not repeated.

**Next.** Iteration1064 takes the remaining RE-C035 acceptance items and the sibling branch the same graph already names — the 4443 `RS_AllyCmd` path, whose command and arguments are recovered but whose producer is not — and closes the r1 interval with the honest remaining limits. Evidence: `evidence/product-iteration-1063.json`; runs: `runs/iteration1063-zemfira-900-integration/`.
<!-- /re-report -->

<!-- re-start {"iteration": 1064, "iteration_id": "Iteration1064", "cycle_id": "RE-C035", "started_utc": "2026-10-21T08:22:15.447058+00:00"} -->

<!-- re-report {"iteration": 1064, "iteration_id": "Iteration1064", "cycle_id": "RE-C035", "outcome": "completed", "body_sha256": "dcef413da6f8518265cdbc58849d4f7e0eecee2ff657210728346fae42fea1ee"} -->
# Iteration1064 — RE-C035 r1 (G2, 3/4) — the new effect path is discriminated

**Outcome: completed.** The plan's fourth work item is done: the newly integrated effect connection is discriminated by a connection-only ablation, and the negative and duplicate controls of the new path fail closed through the real caller. Accepted at scales 1 and 2 with 0 errors, 0 failures and 0 callback exceptions.

**The effect connection is load-bearing (proven runtime, real Tk, scales 1 and 2).** With ONLY the application of the branch's state writes and party commands disabled in the throwaway execution — the entry, the topic page, the controls, the presentation, the close and the movement all stay — the same 900 input applies NO effect: the party roster keeps Земфира and the session state stays empty, and the later entry falls back to the initial page 886 instead of the authored party page 15090.

**The negative and duplicate controls fail closed through the real caller (proven runtime, real Tk, scales 1 and 2).** A key the current page does not offer (the retained 4391 command used on the topic page 899/900), the still-unsupported sibling branch (the 4443 reply of the authored page 4394, whose `RS_AllyCmd` effect is not modelled — a visible error, no page, no close, no state mutation), the actually retained old callback used after the page was replaced and the dialogue closed, and the repeated input after a successful application used against the LIVE party page 15090: none of them delivered a page, closed the dialogue, applied an effect or corrupted the session state or the party roster. A valid supported action (the authored 900 branch) and the normal movement followed and settled.

**One structural production change was needed for the ablation.** The branch application moved from a nested viewer function to the module-level producer `input_play.apply_zemfira_branch(state, calculated)`, so a throwaway run can ablate ONLY that connection. The behaviour is unchanged: the Iteration1063 acceptance still passes at scale 1, and the suite is 415 tests OK. The production files were not edited by the harness — the ablation is a module-level patch inside the throwaway execution only.

**Nothing was fabricated.** No native reply was observed or claimed, the reply rows remain calculated PORT_ONLY choices, the party roster still models neither the native party formation nor the companion's follow behaviour, and the ESC probe was not repeated.

**Next.** The RE-C035 r1 outcome is achieved, so the r1 interval review is due: it decides whether RE-C035 closes honestly with the 4443 `RS_AllyCmd` branch as the recorded remaining limit, or continues the same cycle with a new finite budget for that branch's producer. Evidence: `evidence/product-iteration-1064.json`; runs: `runs/iteration1064-zemfira-effect-controls/`.
<!-- /re-report -->
