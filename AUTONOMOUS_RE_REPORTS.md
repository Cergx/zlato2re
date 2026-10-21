<!-- re-reports {"cycle_id":"RE-C037","revision":2,"review_baseline":1076,"N":2} -->

# Active autonomous RE iteration reports

RE-C037 r2/G2 OPEN,original baseline1073,review1076,N2 NEW starts,0/2
interval,cycle3/10,firstunused1077. Preserve ALL three canonical starts/
completed reports1074–1076 below;no unfinished,failed or interrupted IDs.
r1 consumed3/4 and is REVIEWED PARTIAL,acceptance_met:false,not closed.
No report reset,cycle rename,activation or closed-cycle reporter.

Supported1076: real-Tk positive4443→9741/568/code1/POLICY_SET,568 close/
re-entry persistence;matched ablation displays the page but reads NO_POLICY;
both refused controls preserve state/roster/policy with no success delivery.
All eight runs at scales1/2 resume movement and invoke callback-clean Quit.
MISSING ORIGINAL RECOVERY: ablation never restores its effect in-session;
wrong-actor and policy-connection arms restore inputs but only reopen886,
never retry4391→4443 or deliver9741/read recovered policy. Clean exit and
error clearing on reopen do not prove the restored command. Prior report
claims remain verbatim historical records,qualified by the r1 review.

Correct actor semantics: native by-name selection within partner's group;
byte-exact policy table,unknown policy→0. Hero roster is admitted narrower
scope,not general native group equivalence. Port refusals are PORT-level
strictness;unknown native policy fallback is NOT the NULL actor failure.
Native decision unsupported;code0 reads NO_POLICY.4462 evaluates4512/568/
DO_NOT_FIGHT but lacks its own real consumer acceptance. No actor-motion/AI
or native892/900 result/close/re-entry upgrade. Reply/marker/hit/dismiss
remain calculated/PORT_ONLY;Kotar captured playback unchanged.

39 exit-time pins are38 replay modules plus name capture,not every local
or configured input/pre-run immutability. Scheduled composed pixels are
not native parity/independent desktop readback. C036/C035 completed,C034
partial and all prior closures/reporting remain unchanged;project incomplete.

Verbatim pre-r2 plan/reports/global/user preimages verified BEFORE edits:
reviews/archive/RE-C037/. revision1-closure.json says cycle_closed:false.
Review:reviews/review-RE-C037-r1.md. Ready REVISION receipt:
reviews/transitions/RE-C037-r1-to-r2.json. Parent verifies metadata and
verify-revision,aligns factual STATE/sole NEXT,then applies revise,NOT activate.
No new reporter. Re-read live gates;begin1077 once toward ORIGINAL composed
positive/ablation→restore→actual retry/both refused→restore→actual retry at
scales1/2,scheduled9741/568,actual readback,568 close/re-entry,movement/Quit.
Review on acceptance or by2 NEW starts. Standing authorization continues.

Append canonical start/report markers below through tools/re_workflow.py ONLY
after required revision/live mode/STOP/one-primary/ownership gates.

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

<!-- re-start {"iteration": 1075, "iteration_id": "Iteration1075", "cycle_id": "RE-C037", "started_utc": "2026-10-21T11:05:00.000000+00:00"} -->

<!-- re-report {"iteration": 1075, "iteration_id": "Iteration1075", "cycle_id": "RE-C037", "outcome": "completed", "body_sha256": "e98733372afa9154b625d6c9fe47c84dbd051bcebe9d0e6b77955848238c38fc"} -->
# Iteration1075 — RE-C037 r1 (G2, 2/4) — the authored 4443 ally-policy effect integrated

**Outcome: completed.** The authored 4443 branch now executes with its real effect instead of being rejected at the argument-count guard: the policy code is stored on the correct admitted companion and read back by a bounded reader. The real-Tk consumer acceptance is the next step.

**The authored 4443 branch now evaluates with its real effect (proven packaged + proven runtime, production path).** The reply 4391 opens the page 4394 with its replies 4443/4462/4502, and the reply 4443 now produces the page 9741 with the reply 568, the policy command (`0x0400000A`, the person `L2_1.P143_Zemfira`, the policy `CMD_ALLY_ALL_TARGET`) and no close. Before this milestone the branch was rejected at the evaluator's argument-count guard BEFORE the command, so the effect was discarded.

**The policy is stored on the correct admitted companion (proven runtime).** The native joins the CURRENT INTERLOCUTOR, requires the party membership and writes the code to the person's order field; the port applies the policy to the dialogue's interlocutor (`L2_1.P143_Zemfira`, the admitted roster member) and refuses it when that actor is not in the party — the native's membership condition — and the name argument does not redirect the effect, exactly as in the native.

**The policy table is the native table (proven static + proven runtime).** The six `CMD_ALLY_*` names map to the native codes 0..5 with a case-insensitive comparison, and an unknown name is UNSUPPORTED in the port instead of silently applying `CMD_ALLY_DO_NOT_FIGHT`, which the native's fallback would do.

**The bounded reader reads the policy back and does not simulate the decision (proven runtime + unit tests).** The stored policy, its name and its code are read back per member, a member without one reads back as `NO_POLICY`, and the native's decision — which needs the actor's LIFE threshold and the current target — is reported as unsupported with that limit recorded. No attack, damage, formation, follow behaviour or target selection is simulated.

**The state write and the continuation are preserved.** The 4443 branch writes no state and requests no close, so the authored continuation 9741/568 is delivered and the dialogue continues, unlike the 892 close branch.

**Nothing was fabricated.** No policy value, no default LIFE, no display label, no global fallback and no combat behaviour was invented, the global argument limit was NOT raised, the raw SDB text and the C036 expansion are unchanged, and the strict rejection of unsupported shapes stays. The suite is 435 tests OK with 8 new tests in `tests/test_ally_policy.py`.

**Next.** Iteration1076 is the real-Tk consumer acceptance of the 4391 → 4394 → 4443 route at scales 1 and 2: the scheduled 9741 and 568 controls with the correct raw and presented text, the policy stored on the correct admitted companion and the reader's result, the source-supported continuation and the re-entry preserving it, the resumed movement and the clean Quit — followed by the effect-only ablation with its restoration and the wrong-actor and unsupported-policy controls through the actual caller, on one retained harness/production/input revision. Evidence: `evidence/product-iteration-1075.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 1076, "iteration_id": "Iteration1076", "cycle_id": "RE-C037", "started_utc": "2026-10-21T11:23:09.890013+00:00"} -->

<!-- re-report {"iteration": 1076, "iteration_id": "Iteration1076", "cycle_id": "RE-C037", "outcome": "completed", "body_sha256": "e5d2e7ca00cc40dd8a57e2b15ab13c1597571d0001e03b5d2e7f6e3cc08c46f3"} -->
# Iteration1076 — RE-C037 r1 (G2, 3/4) — the authored 4443 ally-policy effect accepted in the real consumer

**Outcome: completed.** The authored 4443 branch now runs in the real viewer with its real effect, and that effect is discriminated by an effect-only ablation and by two refused-input controls at scales 1 and 2.

**The real consumer executes the authored 4443 route with its effect (proven runtime, real Tk, scales 1 and 2).** The initial page 886, the reply 4391 opens the authored page 4394 (`Конечно. Что ты хотал?`), the reply 4443 opens the authored page 9741 (`Хорошо, я так и сделаю.`) with the reply 568 (`*уйти*`), and the policy is stored on the correct admitted companion with the reader's result — the person `L2_1.P143_Zemfira`, the native policy code 1, the policy name `CMD_ALLY_ALL_TARGET` and the readback `POLICY_SET`. The scheduled 9741 and 568 rows are verified on the RENDERED surface with an empty difference.

**The authored continuation and the re-entry preserve the effect (proven runtime, scales 1 and 2).** The continuation 568 closes the dialogue as the graph requires, the re-entry shows the initial page again (the 4443 branch writes no state) and the stored policy is still read back as `POLICY_SET` after the re-entry. The route ends with the resumed movement and the clean Quit.

**The effect connection is load-bearing and the reader discriminates it (proven runtime, scales 1 and 2).** With ONLY the command→policy application removed, the page 9741 is still delivered and still renders the authored rows, but no policy is stored and the reader reads `NO_POLICY` — the reader distinguishes the ablated execution from the restored one, which is the acceptance oracle the plan requires.

**The refused inputs fail honestly (proven runtime, scales 1 and 2).** With the named actor outside the admitted roster, and with the packaged policy name not one of the native literals, the command is refused — the page 9741 is NOT published, no record is delivered, a visible error names the refusal, and the session state, the party roster and the stored policy are untouched. The refused page is then dismissed and the supported route is restored in the same session, so no stale state is left behind.

**The acceptance artifacts belong to this milestone** (iteration 1076, cycle RE-C037, revision 1) with the complete 39-path import closure pinned.

**Nothing was fabricated.** No attack, damage, formation, follow behaviour or target selection is simulated, the native's decision stays unsupported and is reported as such, the port's refusals are PORT-level strictness (the native writes to a NULL record), and the reply rows and the marker/hit/dismiss policy remain calculated/PORT_ONLY.

**Next.** The r1 interval review is due: it decides whether RE-C037 closes with the honest remaining limits — the native decision is not simulated, the native's search scope is the partner's own group list while the port's admitted roster is the hero's party (they coincide for this branch), the refusals are port-level strictness, the native 892/900 results, closure and re-entry stay unobserved, the 4462 and 4502 siblings stay unsupported, the party roster moves no actor — or whether the same cycle continues with a new finite budget for the native decision, the 4462 sibling or the party scope. Evidence: `evidence/product-iteration-1076.json`; runs: `runs/iteration1076-zemfira-ally-acceptance/`.
<!-- /re-report -->

<!-- re-start {"iteration": 1077, "iteration_id": "Iteration1077", "cycle_id": "RE-C037", "started_utc": "2026-10-21T11:54:32.002454+00:00"} -->

<!-- re-report {"iteration": 1077, "iteration_id": "Iteration1077", "cycle_id": "RE-C037", "outcome": "completed", "body_sha256": "6e46b0fe578836fb4f8624f9f0f94de3298d639b21dd5282be72768ec6a29a71"} -->
# Iteration1077 — RE-C037 r2 (G2, 1/2) — the composed restoration and retry acceptance finished

**Outcome: completed.** The half of the acceptance the r1 review found missing is now in place: every refused or ablated arm restores its input or effect in-session and the same route is retried through the actual reply controls.

**The effect-only ablation is now matched by an in-session restoration (proven runtime, real Tk, scales 1 and 2).** With ONLY the command→policy application removed the page 9741 is delivered and the reader reads `NO_POLICY`; the effect connection is then restored in the SAME session, the route 4391 → 4443 is retried through the real reply controls, and the reader reads `POLICY_SET` again with the native code 1 on `L2_1.P143_Zemfira`.

**Both refused inputs are now restored and retried (proven runtime, scales 1 and 2).** With the named actor outside the admitted roster, and with the packaged policy name not one of the native literals, the command is refused — the page 9741 is not published, no record is delivered, a visible error names the refusal, and the session state, the party roster and the stored policy are untouched. The input is then restored in the same session (the roster resp. the native policy table) and the same route is retried: the page 9741 is published and the policy is stored on the correct admitted companion with the native code 1.

**The restored route completes the authored continuation (proven runtime, scales 1 and 2).** After the restored 9741 the continuation 568 closes the dialogue as the graph requires, the re-entry shows the initial page again and the restored policy is still read back as `POLICY_SET`; all eight sessions end with the resumed movement and the clean Quit, 0 errors and 0 failures.

**The acceptance artifacts belong to this milestone** (iteration 1077, cycle RE-C037, revision 2) with the complete 39-path import closure pinned and the native helper artifact's disassembly sha256 recorded.

**Nothing was fabricated.** No attack, damage, formation, follow behaviour or target selection is simulated, the native's decision stays unsupported and is reported as such, the port's refusals remain PORT-level strictness, the 4462 sibling still has no consumer acceptance of its own, and the reply rows and the marker/hit/dismiss policy remain calculated/PORT_ONLY.

**Next.** The r2 interval review is due: it decides whether RE-C037 closes with the honest remaining limits — the native combat decisions stay unsupported, the admitted roster scope stays explicit, the 4462 sibling evaluates but has no consumer acceptance of its own, the native 892/900 results, closure and re-entry stay unobserved, the 4502 sibling stays unsupported, the party roster moves no actor — or whether the same cycle continues with its last start for the bounded native-state decision work with recovered input producers, which the r1 review named as the preferred direction after genuine closure. Evidence: `evidence/product-iteration-1077.json`; runs: `runs/iteration1077-zemfira-ally-restoration/`.
<!-- /re-report -->
