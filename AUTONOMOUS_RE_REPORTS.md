<!-- re-reports {"cycle_id":"RE-C037","revision":1,"review_baseline":1073,"N":4} -->

# Active autonomous RE iteration reports

RE-C037 r1/G2,baseline/review1073,N4 NEW starts,0/4 interval,cycle0/10,
firstunused1074. Coherent outcome: source-backed Zemfira4443 RS_AllyCmd
targeting-policy effect plus actual required actor/policy setter AND consumed
reader through authored9741/568 continuation and intended real-Tk consumer.
No discarded effect,made-up debug flag or full combat AI prerequisite.

RE-C036 CLOSED COMPLETED finalr5/G2,acceptance_met:true for its ORIGINAL
bounded HeroName source/value-to-render contract.1065–1073=9/10 unique starts,
nine completed canonical reports,no unfinished/failed/interrupted IDs.
r1=4/4,r2=2/3,r3=1/3,r4=1/3,r5=1/2,N2,review1072.1073's eight-session
positive/raw-ablation/missing/foreign recovery matrix at scales1/2 retains
the actual helper and full900→15090→movement→observed callback-clean Quit.
Cergx remains ADMITTED RL_5/slot1;no natural identity/native reply/AI upgrade.
39 exit-time pins cover38 replay modules plus capture,not every local module/
configured input or a proven pre-run immutable snapshot. Scheduled composed
pixels are not native parity/independent desktop readback.1073 adds evidence,
not new gameplay;C036 integration was1069/1070.

FINAL C036r5 task plan and all nine canonical start/report bodies preserved
VERBATIM with hashes under reviews/archive/RE-C036/ BEFORE this reset:
task-plan-r5.md,iteration-reports.md,closure.json. Prior revisions/partial
reviews and contradicted original claims remain historical,not rewritten.
Review:reviews/review-RE-C036-r5.md. Closed-cycle ready receipt:
reviews/transitions/RE-C036-to-RE-C037.json.

Parent verifies specialist/provider metadata and verify-transition,aligns
factual STATE/sole NEXT preserving1073/all lessons/history,then activates.
Dispatch ONE fresh existing @task re-results-reporter AFTER activation with
reviews/archive/RE-C036/reporter-inputs.json;verify unique complete Russian
cycle_result and acknowledge reported --cycle RE-C036 before C037 RE.
Do not apply revise/re-review this completed state/repeat older reporting.
Reporting failure stays pending;no retry spin. Standing authorization continues.

C035 completed,C034 partial and all earlier closures/results remain unchanged.
Native892/900 results/close/re-entry unobserved;4443/4462 currently unsupported;
roster moves no actor;reply rows and marker/hit/dismiss calculated/PORT_ONLY.
Native table setter/general identity/value tokens remain unsupported.
Kotar's unrelated captured-name playback is untouched. Whole project incomplete.

Append canonical start/report markers below through tools/re_workflow.py ONLY
after required transition/reporting/live mode/STOP/one-primary/ownership gates.

<!-- re-start {"iteration": 1074, "iteration_id": "Iteration1074", "cycle_id": "RE-C037", "started_utc": "2026-10-21T10:52:45.008845+00:00"} -->

<!-- re-report {"iteration": 1074, "iteration_id": "Iteration1074", "cycle_id": "RE-C037", "outcome": "completed", "body_sha256": "92dbce0167ee7fe0636b0ff8f19ebb83d247a71c136f4ef9c204b83e4617c58a"} -->
# Iteration1074 — RE-C037 r1 (G2, 1/4) — the 4443 ally-policy effect and its actual reader recovered

**Outcome: completed.** The authored 4443 branch's effect and the native code that reads it are recovered exactly, so the integration can model only the proven subset. The production code is unchanged.

**The setter is exact (proven static, Server.dll `FUN_14042308`).** The handler validates the two string arguments (`FUN_14038c6c`), resolves the CURRENT INTERLOCUTOR's slot through `FUN_14027f7c`, requires the slot to be inside the party roster (`world+0x256c`) and the party-membership bitset (`world+0x2568`) to be set, resolves the person record through `FUN_14016c88` and writes the policy code to `person+0x6cc`. The person-name argument is validated but the actor join is the interlocutor, not a name lookup.

**The policy table is exact (proven static, `FUN_140421a8`).** A case-insensitive chain over the `CMD_ALLY_*` names maps `CMD_ALLY_DO_NOT_FIGHT` to 0, `CMD_ALLY_ALL_TARGET` to 1, `CMD_ALLY_WEAK_TARGET` to 2, `CMD_ALLY_HERO_DANGER` to 3, `CMD_ALLY_HERO_TARGET` to 4 and `CMD_ALLY_NOT_HERO_TARGET` to 5, and an unknown name yields 0 — so the D143 4443 branch stores 1 for its `CMD_ALLY_ALL_TARGET` argument.

**The reader is recovered (proven static, `FUN_1401a24c`).** The actor's stored policy (`+0x6cc`) is read together with a state flag (`+0x6d0`), the actor's LIFE (`+0x14fc`) against a threshold (`+0x6bc`) and the current target (`+0x244` of the target object): with a policy and a target the policy is acted upon, with a policy and NO target the message `Изменим состояние на атаку` (change the state to ATTACK) is sent and the flag cleared, and with no policy or a LIFE below the threshold `Изменим состояние на бегство` (change the state to FLEE) is sent and the flag set. The stored value is therefore a COMBAT-STATE policy and the reader is the actor's own state decision.

**The authored path is confirmed against the packaged trace.** The D143 4443 branch is `D_Say(9741)`, command `0x0400000A` with `L2_1.P143_Zemfira` and `CMD_ALLY_ALL_TARGET`, and `D_Answer(568)`; the port still rejects that branch at the evaluator's argument-count guard BEFORE the command, so no effect is applied yet.

**The reader's readback depends on an admitted input (honest limit).** The reader consults the actor's LIFE and its threshold and the current target, so a bounded readback needs an admitted policy value and an admitted actor state; the port must not invent a default policy or a default LIFE.

**Nothing was fabricated.** No policy value, no flag, no combat behaviour and no page was invented, the production code is unchanged, the strict rejection of unsupported shapes is untouched, and the Ghidra queries ran read-only against the disposable project.

**Next.** Iteration1075 integrates the proven subset: command `0x0400000A` with its two-string argument shape, the policy-name mapping, the application to the correct admitted companion through the existing party and session contracts, and a bounded reader mirroring the native decision — without simulating attack, damage, formations or target selection, and with honest failure for a missing actor, a missing admitted input or an unknown policy. Evidence: `evidence/product-iteration-1074.json`; runs: `runs/iteration1074-zemfira-ally-effect/`.
<!-- /re-report -->
