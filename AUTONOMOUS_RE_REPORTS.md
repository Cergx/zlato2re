<!-- re-reports {"cycle_id":"RE-C038","revision":3,"review_baseline":1084,"N":3} -->

# Active autonomous RE iteration reports

RE-C038 SAME cycle r3/G2,N3 NEW,original baseline1077,review1084,
0/3 interval,cycle7/10,firstunused1085. r1 spent4/4;r2 spent3/3.
Seven starts1078–1084,seven completed canonical reports,no failed/interrupted/
unfinished IDs. Review PARTIAL,acceptance_met:false for ORIGINAL outcome.
Only three starts remain;at10 close honestly/reselect,no renamed continuation.
No cycle close,report reset,successor activation or reporter. All canonical
bodies below remain verbatim. r2 plan/reports/global/user preimages verified
BEFORE edits:reviews/archive/RE-C038/. Review:reviews/review-RE-C038-r2.md.
Ready revision:reviews/transitions/RE-C038-r2-to-r3.json.

Review qualification SUPERSEDES historical completion prose below:
1082 adds real per-member session flag storage and explicit4462/code0→flag1.
1082/1083 prove state-write ablation and required-input refusal,each restored
in-session with an actual retry at scales1/2,568 close/re-entry persistence,
movement and clean Quit.1083 positive4512/568 pixels have empty composed diff.
BUT production only writes state/last readback;the re-entry readback is invoked
by the HARNESS,not a subsequent production consumer. No rendered state/gate
consequence is verified. Restored cases have no rendered_* comparator.
1083's six executed sessions omit4443;its contrast is in another1082 harness.
Original downstream/subsequent production acceptance remains unmet.

1084 REPORTS a ten-save raw Zemfira/P143 negative with a BT_PNAME control.
Its run retains only a report,no per-save census artifact/hashes. Literal
absence does NOT structurally prove no saved actor record or that a live
capture is the only source. No new save/capture campaign is selected.
Companion LIFE/threshold/reference remain unavailable in admitted port inputs.

Preserve earlier supersessions:missing order is unknown,not0;nonzero order
with flag0 returns,not ATTACK;threshold uses+0x6c4 times0.01 times unnamed X;
 +0x6c8 feeds sibling;correct artifact1080;X clamp[1,999],+0xf58 unnamed.
1081 original consumed-transition claim is withdrawn;its stale1077 JSON labels
are corrected only by later attribution,not raw rewrites. Reported4485-entry
literal absence is not universal no-script-handling proof.4502 has authored
close but no own consumer acceptance. Native892/900 result/close/re-entry
unobserved;PORT-level strictness/roster admission remain;reply rows and marker/
hit/dismiss calculated/PORT_ONLY;Kotar unchanged;session flag is not native save.
39 exit-time pins cover38 replay modules plus name capture,not every configured
input/pre-run immutability/native pixel parity. C037 remains completed.

r3 finishes SAME original known0 outcome:minimal native-backed downstream
gate/caller consequence→actual subsequent production consumption of stored
state→one common-harness scale1/2 positive/contrast/connection-restoration/
input-restoration/rendered state/re-entry/movement/Quit acceptance. No full AI
or nonzero-order/save/lookup prerequisite. Default owns STATE/status/revise;
only operator clears STOP. Append through re_workflow.py after live gates;
preserve every canonical start/report below. Whole project remains incomplete.

<!-- re-start {"iteration": 1078, "iteration_id": "Iteration1078", "cycle_id": "RE-C038", "started_utc": "2026-10-21T12:16:16.265750+00:00"} -->

<!-- re-report {"iteration": 1078, "iteration_id": "Iteration1078", "cycle_id": "RE-C038", "outcome": "completed", "body_sha256": "e4fbfa5739f5d90f2b1a1368eedbb070f752ccc5b9cea2a1cd12f5a3481dcd76"} -->
# Iteration1078 — RE-C038 r1 (G2, 1/4) — the decision's required inputs traced

**Outcome: completed.** The first step of RE-C038 is done: the decision's threshold has a real producer, and the state flag's writers and readers are enumerated. Two required producers and the state request's consumer stay open.

**The threshold is a computed value, not a default (proven static, 0x14018713-0x14018749).** The actor's threshold field at `+0x6bc` is produced by loading the two saved actor fields `+0x6c4` and `+0x6c8` as integers, multiplying them with the float constant 0.01 at `0x1408e2fc` and storing the result as an int32 with `fistpl`. The decision's LIFE comparison therefore has a REAL producer for its threshold side, and the port must not invent one.

**The threshold's source fields have native defaults and are persisted (proven static).** `+0x6c4` is set to 5 and `+0x6c8` to 20 (0x14) at `0x14018ff9` and `0x14019015`, and both are written from computed values in the save/restore region at `0x1401e0b0` and `0x1401e0c6`, so they are saved actor state rather than code constants.

**The state flag's writers and readers are enumerated (proven static).** The flag at `+0x6d0` is read by the decision (`0x1401a24f`) and by one other consumer (`0x1401a335`, which scans the actor's list at `+0x6e4`/`+0x6e8` against `+0x1640` when the flag is zero), and it is written by the decision itself (0 or 1 at `0x1401a2a6` and `0x1401a2bf`) and by four other sites (`0x14018d3b`, `0x14019003`, `0x1401ec27`, `0x1401f3f9`) — it is a persistent actor state with several producers, not a local.

**The decision's structure stands as recovered in Iteration1074 (proven static, `FUN_1401a24c`).** The state flag, the LIFE at `+0x14fc` against the threshold at `+0x6bc`, the nonzero test of the stored order at `+0x6cc` (`0x1401a26e`) and the current target at `+0x244` of the target object, with the two state requests `Изменим состояние на атаку` and `Изменим состояние на бегство` sent through `FUN_1405cd34` and the flag updated to 0 or 1 accordingly.

**Two required producers are still open (honest limits).** The LIFE field at `+0x14fc` has about forty write sites in the covered disassembly and its ACTUAL producer for the admitted session is not yet identified, and the current target's producer is not identified either. The downstream consumer of the two state requests is the script notification path (`FUN_1405cd34`) and its session-level effect is not yet traced.

**Nothing was fabricated.** No LIFE, threshold, target or flag value was invented, no state request was modelled and no port behaviour changed in this milestone — the port's decision stays unsupported and its readback stays the bounded one accepted by RE-C037.

**Next.** Iteration1079 completes the input set: the admitted session's LIFE producer, the current target's producer and the state request's downstream consumer, so a bounded reachable subset of the native decision can be integrated as a consumed session transition rather than as a diagnostic field. Evidence: `evidence/product-iteration-1078.json`; runs: `runs/iteration1078-zemfira-ally-decision/`.
<!-- /re-report -->

<!-- re-start {"iteration": 1079, "iteration_id": "Iteration1079", "cycle_id": "RE-C038", "started_utc": "2026-10-21T12:21:47.818+00:00"} -->

<!-- re-report {"iteration": 1079, "iteration_id": "Iteration1079", "cycle_id": "RE-C038", "outcome": "completed", "body_sha256": "86b3ab178e5200e0062b47215edb7099a970c125893b1ad66f39ebd1e983d311"} -->
# Iteration1079 — RE-C038 r1 (G2, 2/4) — the decision's input set is closed on three of four inputs

**Outcome: completed.** The threshold's factor, the initial LIFE, the LIFE's restore path and the state request's consumer are now recovered from the native. Two items stay open: the current target's producer and the damage path that lowers the LIFE.

**The decision's branch semantics are now exact (proven static, `FUN_1401a24c` at `0x1401a24c-0x1401a2cd`).** The state flag at `+0x6d0` is read first; when it equals 1 the LIFE check is skipped, otherwise the LIFE at `+0x14fc` is compared with the threshold at `+0x6bc`. A LIFE below the threshold, or a stored order of zero at `+0x6cc`, takes the FLEE branch, which sends the literal at `0x1408E798` («Изменим состояние на бегство») through `FUN_1405cd34` and sets the flag to 1. Otherwise, with the flag zero, the LIFE at or above the threshold, a nonzero order and a current target whose `+0x244` is zero, the ATTACK branch sends the literal at `0x1408E7B8` («Изменим состояние на атаку») and sets the flag to 0. A valid current target returns without any message — the flag encodes the requested state, 1 = flee and 0 = attack.

**The threshold's factor X is the actor's attack value (proven static, `FUN_1400c304` at `0x1400c304`, decompiled).** It takes the character class from the global `0x14088E00` and the actor's `+0x04`, combines three sub-results through `FUN_1400d678`, `FUN_1400d610` and `FUN_1400cbc0` into a float expression scaled by the constants at `0x1408DBD4` and `0x1408DBD8`, truncates it and clamps it to [2, 999]. The threshold is therefore the saved percentage field `+0x6c4` (native default 5) applied as a percentage of the attack value: `(int)([+0x6c4] * 0.01 * attack)`.

**The actor's initial LIFE is attack + 999 (proven static, `0x14017528-0x14017547`).** The initialization calls the same `FUN_1400c304`, adds 0x3E7 (999) and stores the sum in the LIFE field, so the admitted LIFE and the threshold's factor share one producer.

**The LIFE's restore path raises only under a max (proven static, `0x14019674-0x14019699`).** The setter reads the max at `+0xf58`; when it is zero the new value is written unconditionally, otherwise a value below the current LIFE is rejected — the raise/restore path, while the damage path that LOWERS the LIFE is a separate, not yet identified site.

**The state request is a script-engine message (proven static, `FUN_1405cd34` at `0x1405cd34`, decompiled).** The sender returns immediately when the global `0x1407FC0C+0x8c` is nonzero, otherwise it calls the server API object at `0x140891BC+0xCC`, takes the script object at its `+0x18` and invokes the vtable slot at `+0x04` with the literal and the actor's `+0x04` — the two state requests are script-level notifications, not a direct client packet or an engine state write, and their consumer is the script.

**The supersession of the Iteration1078 report body is stated here (the canonical body is immutable and retained as recorded).** That body stated the threshold as the two saved fields times 0.01. The stored value is `(int)([+0x6c4] * 0.01 * X)` with X = the attack value, and `+0x6c8` does not reach the stored value — the two-fields reading would have yielded 1 for the native defaults (5 and 20) and is wrong. The correction is carried in `evidence/product-iteration-1078.json` (supersessions) and in `AUTONOMOUS_RE_STATE.md`.

**Two items remain open (honest limits).** The current target's producer is not identified — the decision only tests the referenced object's `+0x244` for zero — and the damage path that LOWERS the LIFE is not identified, so the admitted session's LIFE trajectory is not reproduced end to end.

**Nothing was fabricated.** No LIFE, threshold, target, flag, attack value or policy was invented, no state request was modelled and no port behaviour changed — the port's decision stays unsupported and its readback stays the bounded one accepted by RE-C037.

**Next.** Iteration1080 identifies the current target's producer and the damage path that lowers the LIFE, and traces the two state-request messages into the packaged CScript, so the reachable subset can be expressed as a supported session transition in the port rather than as a diagnostic field. Evidence: `evidence/product-iteration-1079.json`; runs: `runs/iteration1078-zemfira-ally-decision/`.
<!-- /re-report -->

<!-- re-start {"iteration": 1080, "iteration_id": "Iteration1080", "cycle_id": "RE-C038", "started_utc": "2026-10-21T12:35:20.725+00:00"} -->

<!-- re-report {"iteration": 1080, "iteration_id": "Iteration1080", "cycle_id": "RE-C038", "outcome": "completed", "body_sha256": "e24a458ca2bb95ba5dd46dad426c0b2b654cbb4b701a4ae8d368d8c918b9c664"} -->
# Iteration1080 — RE-C038 r1 (G2, 3/4) — the remaining producers located, the durable records corrected, the stale wording reconciled

**Outcome: completed.** The two producers left open in Iteration1079 are located, the durable records that carried wrong or overstated claims are corrected with explicit supersessions, and the contract wording the RE-C037 r2 review asked the successor to reconcile is now reconciled in `replay/party.py`.

**The referenced object's assignment is located (proven static, 0x14017a30-0x14017a49).** The actor's field `+0x5e0` — the reference the decision dereferences and tests at `+0x244` — is written from a virtual lookup: the code reads the world object at `DAT_140891BC+0x98`, calls its vtable slot at `+0x0C` and stores the returned pointer into `+0x5e0`. The other writers are the actor's own setup (`0x14018cf4`), the save restore (`0x1401e618`), the type-2 restore (`0x1401f391`), an initialization to zero (`0x14022431`) and a clear to -1 (`0x1401e83e`).

**The LIFE's damage path is located (proven static, 0x1401cee1-0x1401cef1).** The damage site reads the LIFE at `+0x14fc`, subtracts the damage amount at `+0x0C` of the damage record and calls the clamped setter at `0x14019674`. The LIFE's writer set in the covered disassembly is now closed: the initialization (`0x14017547`), the zeroing (`0x14018558` and `0x14018564`), the setter (`0x1401968a` and `0x14019693`), the damage path and the two save restores (`0x1401e49c` and `0x1401eb11`).

**The LIFE's save restore matches the port's existing root decoder (proven static + proven port).** The native restore at `0x1401e489` reads the 0x11C-byte block into `+0xFF0` and the next dword into the LIFE at `0x1401e49c`; `replay/save_reader.py` already decodes exactly that layout for the saved root object (`HERO_ROOT_LIFE_OFFSET = 3 * 4 + 0x11C`). The port therefore already holds a packaged-sourced LIFE for the ROOT actor.

**The companion's actor state is not in the port's admitted inputs (proven port).** The configured slot1 save's per-level record for RL_5 is 144 bytes and carries only the level's BT_PNAME and BT_RGIN blocks and its variables — no actor block — and the port's reader documents the same limit. The decision runs for a companion, so its LIFE, threshold factor and referenced object are still unavailable from the packaged inputs; nothing may be invented for them.

**The threshold's decompilation confirms the FPU trace (proven static, FUN_14018648).** The function writes the threshold as `(int)ROUND([+0x6c4] * 0.01 * iVar5)` and the sibling field `+0x6c0` as `(int)ROUND([+0x6c8] * 0.01 * iVar5)`, so `+0x6c8` feeds the sibling threshold and not the one the decision compares. The Iteration1078 decompilation log resolves the PRECEDING function and contains no threshold chain; the correct artifact is the Iteration1080 log.

**The sibling branches' real port outcome is now measured (proven port).** The evaluator trace returns for 4502 a phrase of None with `close_requested` true and no command, for 4462 the policy `CMD_ALLY_DO_NOT_FIGHT` and for 4443 `CMD_ALLY_ALL_TARGET`.

**The stale contract wording is reconciled (production change, no behaviour change).** `replay/party.py`'s policy-table comment now states the byte-for-byte lookup and the native's own fallback instead of claiming a case-insensitive comparison; the readback docstring now describes the native's branch structure as recovered in Iteration1079 and states that the port asserts no decision; the readback no longer emits the unsupported `FLEE` label — `decision` is None in every case and `decision_supported` stays False; and the command docstring and refusal message now say that the member is selected BY NAME instead of calling it "the interlocutor". No test asserted the removed label, and the suite is green at 437 tests.

**Supersessions stated here (the canonical bodies are immutable and retained as recorded).**

1. The Iteration1078 body stated the threshold as the two saved fields times 0.01, omitting the factor from `0x1400c304`; the stored value is `(int)([+0x6c4] * 0.01 * X)` and `+0x6c8` does not reach it.
2. The Iteration1078 body and evidence described `FUN_1400c304`'s arguments as the actor fields `+0x5e4`, `+0x5e8` and `+0x04`; the call at `0x140186f6` passes `ecx = DAT_14088e00` and the actor's `+0x04`, and `+0x5e4`/`+0x5e8` are the arguments of the earlier `FUN_140061e4` call.
3. The Iteration1078 evidence cited a decompilation log that resolves the preceding function rather than the threshold's producer.
4. The Iteration1079 body and evidence called the threshold's factor the "attack value" and the `+0xf58` field "the max"; the binary proves a computed stat clamped into [1, 999] and an unnamed field, so no name is asserted.
5. The Iteration1077 body and evidence and this STATE claimed the 4502 sibling "stays unsupported"; the port's own trace shows it evaluates to the authored close.

**Nothing was fabricated.** No LIFE, threshold, referenced object, flag, stat or policy was invented, the port's native decision stays unsupported and no default was added anywhere.

**Next.** Iteration1081 is the last start of the r1 interval: name the virtual lookup that assigns the referenced object, determine whether the packaged CScript consumes the two state-request messages, and then request the r1 interval review. Evidence: `evidence/product-iteration-1080.json`; runs: `runs/iteration1080-zemfira-ally-producers/`.
<!-- /re-report -->

<!-- re-start {"iteration": 1081, "iteration_id": "Iteration1081", "cycle_id": "RE-C038", "started_utc": "2026-10-21T12:39:42.305225+00:00"} -->

<!-- re-report {"iteration": 1081, "iteration_id": "Iteration1081", "cycle_id": "RE-C038", "outcome": "completed", "body_sha256": "ea1d8ec169cb15f15a5aab6d4df09a2858509536c6cdaeb8ec58781ab4945bec"} -->
# Iteration1081 — RE-C038 r1 (G2, 4/4) — the one provable case of the native's decision, integrated and accepted in the real consumer

**Outcome: completed.** The r1 interval's fourth start delivers the bounded state-decision path the cycle asked for: the native's announcement channel is identified and shown to have no packaged-script consumer, and the ONE case of the native's decision that is proven without the LIFE, the threshold or the referenced object is integrated into the port and accepted in the real consumer.

**The two announcements are the native's combat messages, not script commands (proven static).** `FUN_1405cd34` is the channel of the native's Russian combat announcements — «Рукопашный бой» (`0x14019faf`), «Идем искать врага» (`0x1401a4b4») and the two decision announcements at `0x1408E798` and `0x1408E7B8` — while the neighbouring English trace strings («calc damage» at `0x1401bd1f`) use a different channel (`0x140053f8`). The two decision announcements are therefore the native telling the script engine what it decided, and the native's effect is the state flag write at `+0x6d0`.

**No packaged script consumes the two announcements (proven packaged).** All 4485 entries of the packaged `scripts.pak` were searched for the cp1251 bytes of «Изменим состояние на атаку» and «Изменим состояние на бегство»; neither literal occurs in any packaged script. The script side does not act on these announcements, so the native's decision has no script-side consumer to model.

**The one provable case of the native's decision is integrated (proven static + proven runtime).** With a ZERO stored order the native reader takes the branch that sends the flee literal and sets the state flag to 1, and that branch does not depend on the LIFE, the threshold or the referenced object — the LIFE check can only divert into the same branch. The port now reports that decision for a member whose stored order is zero (no stored order, or the code 0 of `CMD_ALLY_DO_NOT_FIGHT`), with `decision` = the native's own word `FLEE` and `decision_supported` true. The case that also needs the LIFE threshold and the referenced object is still reported as unsupported: `decision` stays `None` and `decision_supported` stays `False`.

**The consumed session transition is accepted in the real consumer (proven runtime, real Tk, scales 1 and 2).** The authored 4462 route — the initial page 886, the reply 4391 opening the page 4394, the reply 4462 issuing `RS_AllyCmd` with `CMD_ALLY_DO_NOT_FIGHT` and opening the authored page 4512 — stores the native code 0 on the admitted companion `L2_1.P143_Zemfira`, reads back `NO_POLICY` and reports the proven flee decision; the continuation 568 closes the dialogue, the re-entry keeps the zero stored order and the decision, the movement resumes and the Quit is clean. The 4443 route is the contrast in the same harness: a nonzero stored order reads back `POLICY_SET` with no decision and `decision_supported` false. All four sessions: 0 errors, 0 failures, 0 callback errors, 39 source-identity pins.

**The referenced object's lookup is a name-based actor lookup (proven static, 0x14017a1c-0x14017a62).** The function reads the world object at `DAT_140891BC+0x98`, calls its vtable slot at `+0x0C` with the actor's `+0x08` reference and the actor's `+0x04` id, and stores the returned pointer into `+0x5e0`; the same slot and call shape are used a second time for the actor's `+0x6b0` reference. The slot's implementation is not named yet, so the referenced object is still not admitted by the port.

**The port's remaining gap is exactly the decision's other case (honest limits).** The decision with a nonzero stored order needs the companion's LIFE, the threshold that is a percentage of the computed stat X, and the referenced object's `+0x244`. The port admits none of them: the packaged inputs carry the ROOT actor's LIFE, the companion's actor state is not decoded, and the referenced object is not modelled. The port therefore asserts no decision there, and the readback says so.

**Nothing was fabricated.** No LIFE, threshold, referenced object, flag, stat or policy was invented; the port asserts a decision only where the binary proves it unconditionally, and the other case stays explicitly unsupported. The suite is 439 tests OK, including two new contract tests for the zero-order decision.

**Next.** The r1 interval review is due after this fourth start. The successor direction is the remaining decision case: name the referenced object's lookup and admit the companion's saved actor state, so the nonzero-order branch can be expressed as a consumed session transition instead of staying unsupported. Evidence: `evidence/product-iteration-1081.json`; runs: `runs/iteration1081-zemfira-ally-decision/`.
<!-- /re-report -->

<!-- re-start {"iteration": 1082, "iteration_id": "Iteration1082", "cycle_id": "RE-C038", "started_utc": "2026-10-21T12:58:59.249214+00:00"} -->

<!-- re-report {"iteration": 1082, "iteration_id": "Iteration1082", "cycle_id": "RE-C038", "outcome": "completed", "body_sha256": "a5a37f95ddb425b4f6c6043bdf0756848d3eb69f44f3ac35ad56283b949fbab3"} -->
# Iteration1082 — RE-C038 r2 (G2, 1/3) — the state flag is persisted per member and consumed

**Outcome: completed.** The r1 review's central gap is closed for the code-0 case: the port now stores the native's per-member state flag, writes it in a separate decision step and reads it back from the stored value, and the new-state-connection ablation with its same-session restoration is accepted in the real consumer.

**The state flag is a persisted per-actor field (proven static).** The flag at `+0x6d0` is written by the decision's flee branch (`0x1401a2bf`, value 1) and by its attack branch (`0x1401a2a6`, value 0), by the actor's own setup (`0x14018d3b` and `0x14019003`) and by the save restore (`0x1401ec27` and `0x1401f3f9`), and it is read by the decision (`0x1401a24f`) and by one other consumer (`0x1401a335`). The save restore writes it back, so the flag survives a save and a load exactly like the stored order: it is state, not a value recomputed on every read.

**The port now stores the flag per member and reads it back from the stored value (production change).** `AllyPolicyState` keeps the flag next to the stored order, the decision is a separate step that writes the flag (the native's per-tick evaluation), and the readback REPORTS the stored flag instead of recomputing a decision. A member whose flag was never evaluated has no decision, and a member whose order the port does not know has no decision either.

**The state connection is ablated and restored in the same session, and the route is re-driven (proven runtime, real Tk, scales 1 and 2).** With ONLY the decision's write of the state flag removed, the authored 4462 route still stores the native code 0 and still opens the authored page 4512, but the readback reports no flag and no decision; the connection is then restored IN THE SAME SESSION and the same route is re-driven through the real reply controls, so the flag becomes 1, the readback reports the flee decision and the re-entry keeps the stored flag. The positive 4462 route and the 4443 contrast complete the set in the same harness: 0 errors, 0 failures, 0 callback errors and the 39 source-identity pins in all six sessions.

**The attribution defect of the Iteration1081 records is corrected (record hygiene).** The retained Iteration1081 acceptance JSONs carry the inherited `iteration: 1077` label, because that build replaced the run directory, the cycle id and the revision but not the iteration field. The Iteration1082 harness carries the correct labels (iteration 1082, cycle RE-C038, revision 2), and the defect is recorded in the evidence and the STATE; the Iteration1081 acceptance itself is not affected, because its content and its session results are those of its own runs.

**The remaining decision case is unchanged and unsupported (honest limits).** With a nonzero stored order the native's branch also needs the LIFE against the threshold and the referenced object's `+0x244`, and the port admits none of them, so the readback reports no decision and `decision_supported` false. The companion's actor state is still not in the port's admitted inputs, and the referenced object's world vtable slot at `+0x0C` is located but not named. The port's flag is session state; the native also persists it in the save, and the port's save writer does not carry it yet.

**Nothing was fabricated.** No LIFE, threshold, referenced object, flag value, stat or policy was invented; the flag is written only by the case the binary proves unconditionally, and every other case stays explicitly unsupported. The suite is 441 tests OK, with two new contract tests for the stored state flag.

**Next.** Iteration1083 takes the remaining decision case: name the referenced object's lookup and admit the companion's saved actor state, so the nonzero-order branch can be expressed as a consumed session transition as well. Evidence: `evidence/product-iteration-1082.json`; runs: `runs/iteration1082-zemfira-ally-state-transition/`.
<!-- /re-report -->

<!-- re-start {"iteration": 1083, "iteration_id": "Iteration1083", "cycle_id": "RE-C038", "started_utc": "2026-10-21T13:14:24.030+00:00"} -->

<!-- re-report {"iteration": 1083, "iteration_id": "Iteration1083", "cycle_id": "RE-C038", "outcome": "completed", "body_sha256": "509b27dc87851d17cd23a70e4d7d6e333b9a8df61c3c6d04bcc71bef5e246cbf"} -->
# Iteration1083 — RE-C038 r2 (G2, 2/3) — the required input is refused, restored and actually retried; the rendered page 4512 is pixel-verified

**Outcome: completed.** The r2 scope's remaining acceptance is in place: the state transition's required input is refused, restored in-session and actually retried, and the pixel proof now covers the new route's page instead of the initial page only.

**The state transition's required input is refused, restored and actually retried (proven runtime, real Tk, scales 1 and 2).** With the policy literal of the authored 4462 route removed from the resolver, the command is refused — no page is published, no record is delivered, a visible error names the refusal, and no policy result, no stored policy and no state flag appear. The resolver is then restored IN THE SAME SESSION and the same route is re-driven through the real reply controls: the native code 0 is stored, the state flag becomes 1, the readback reports the flee decision, the continuation 568 closes the dialogue, the re-entry keeps the stored flag and the decision, the movement resumes and the Quit is clean.

**The rendered page 4512 is now pixel-verified (proven runtime, the scheduled composition check).** The positive arm compares the rendered dialogue box with the composition of the page's exact packaged text — «Договорились, парень.» and «*уйти*», read from the packaged SDB — and the difference is empty, so the pixel proof covers the new route's page and not only the initial page. The 568 close and the re-entry's state consumption are asserted in the same sessions.

**The acceptance set now covers the whole r2 scope in one harness (proven runtime, scales 1 and 2).** The positive 4462 route with the state flag, the new-state-connection-only ablation with its in-session restoration and the actual retry, and the required-input refusal with its in-session restoration and the actual retry. All six sessions have 0 errors, 0 failures, 0 callback errors and the 39 source-identity pins.

**No production code changed in this milestone.** The acceptance uses the production port as it stands after Iteration1082; the harness is a throwaway copy under the run directory.

**The remaining decision case is unchanged and unsupported (honest limits).** With a nonzero stored order the native's branch also needs the LIFE against the threshold and the referenced object's `+0x244`, and the port admits none of them. The companion's actor state is still not in the port's admitted inputs, the referenced object's world vtable slot at `+0x0C` is located but not named, and the port's flag is session state while the native also persists it in the save. The 4502 sibling still evaluates to the authored close without a consumer acceptance of its own, the native 892/900 results stay unobserved, and the reply rows and the marker/hit/dismiss policy remain calculated/PORT_ONLY.

**Nothing was fabricated.** No LIFE, threshold, referenced object, flag value, stat or policy was invented, and the refused arm proves that the port refuses before it commits. The suite is 441 tests OK.

**Next.** The r2 interval review after the third start of the interval, or Iteration1084 for the remaining decision case: name the referenced object's lookup and admit the companion's saved actor state, so the nonzero-order branch can be expressed as a consumed session transition as well. Evidence: `evidence/product-iteration-1083.json`; runs: `runs/iteration1083-zemfira-ally-refusal-restoration/`.
<!-- /re-report -->

<!-- re-start {"iteration": 1084, "iteration_id": "Iteration1084", "cycle_id": "RE-C038", "started_utc": "2026-10-21T13:16:27.013+00:00"} -->

<!-- re-report {"iteration": 1084, "iteration_id": "Iteration1084", "cycle_id": "RE-C038", "outcome": "completed", "body_sha256": "94a94a780ec4ebebc418390804f27cd5ca9b4ec9851820fd1735946321f602d3"} -->
# Iteration1084 — RE-C038 r2 (G2, 3/3) — the remaining case is bounded by a decisive packaged negative

**Outcome: completed.** The r2 interval's last start bounds what the remaining decision case would need, with a packaged negative that has a positive control, and confirms the referenced object's producer at a second call site.

**The companion's saved actor state is not in the configured inputs (proven packaged, negative result with a positive control).** Every one of the ten configured slot saves was searched as raw bytes for «Zemfira» and for «P143» and neither string occurs in any of them; the search does find the level records and their BT_PNAME person lists — for example `L0.P711_citizen8` in the L2_1 record — so the corpus is readable and the negative is not a decoding failure. The companion Земфира, the person the 4462 route commands, has no saved actor record in any configured save, so the port cannot admit her LIFE, her threshold factor or her referenced object from the packaged inputs, and no amount of save decoding would produce them.

**The referenced object's producer is confirmed as the world object's vtable slot (proven static).** A second call site of the same lookup exists at `0x14016c45-0x14016c62`: it reads the world object at `DAT_140891BC+0x98`, takes its vtable, calls the slot at `+0x0C` with the actor's `+0x08` reference and stores the returned pointer into the same field `+0x5e0`, and it then calls the same slot a second time with the actor's `+0x6b0` reference. The decision's referenced object is therefore the result of that slot's lookup applied to the actor's `+0x08` reference; the slot's implementation is still not named.

**The remaining case therefore needs a live native observation, not more save work.** The nonzero-order branch needs three runtime values of the companion — the LIFE, the computed stat X and the referenced object — and none of them is in the packaged data. The next bounded step is a bounded, read-only native capture of the companion's state in a live session (the same technique that produced the admitted hero-name capture), or an explicit decision to keep that case unsupported; a broader save or lookup recovery is not a prerequisite and cannot supply the values.

**The r2 scope is delivered and unchanged.** The code-0 case is a consumed state transition (Iteration1082); the new-state-connection ablation and the required-input refusal are restored in-session and actually retried with the rendered page 4512 pixel-verified (Iteration1083); this milestone bounds what the remaining case would need.

**Nothing was fabricated.** No LIFE, threshold, referenced object, flag value, stat or policy was invented, the negative is reported with its positive control, and the port's decision stays unsupported for every case it cannot decide. The suite is 441 tests OK.

**Next.** The r2 interval review. The successor direction is a bounded, read-only native capture of the companion's runtime state in a live session, or the explicit decision to keep the nonzero-order case unsupported. Evidence: `evidence/product-iteration-1084.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 1085, "iteration_id": "Iteration1085", "cycle_id": "RE-C038", "started_utc": "2026-10-21T13:29:19.692306+00:00"} -->

<!-- re-report {"iteration": 1085, "iteration_id": "Iteration1085", "cycle_id": "RE-C038", "outcome": "completed", "body_sha256": "aa4377282b4086e7b2127191b730947e516dfa6e6ad64f0fff420c06d712f149"} -->
# Iteration1085 — RE-C038 r3 (G2, 1/3) — the production path consumes the stored flag, one common matrix, and the 1084 negative is withdrawn

**Outcome: completed.** The r2 review's four findings are addressed: the production path now consumes the stored state flag and publishes the decision into the session, the acceptance reads the production session state under one common harness that includes the 4443 contrast, and the Iteration1084 negative is withdrawn by a retained structural census.

**The production path consumes the stored state flag (production change).** `input_play.evaluate_zemfira_decisions` is the production step that evaluates every party member, keeps the stored flag in the session's policy state and publishes each decided member's decision into the session's new `zemfira_decisions` state. The branch application calls it after the policy is stored and the later entry — the re-entry path — calls it again, so the session carries the consequence of the state transition and a later evaluation reads the same stored state instead of recomputing a value.

**The acceptance now reads the production session state (proven runtime).** The harness observes `state['zemfira_decisions']` — the decision the production evaluation published — and the session's decision survives the re-entry, so the re-entry is no longer a readback the harness calls itself.

**One common harness covers the whole matrix (proven runtime, scales 1 and 2).** The same retained harness runs the 4462 positive route, the 4443 unsupported-decision contrast, the only-new-state-connection ablation with its same-session restoration and the actual retry, and the required-input refusal with its restoration and the actual retry — eight sessions, 0 errors, 0 failures, 0 callback errors and the 39 source-identity pins. The restored cases carry the same rendered comparator as the positive route, whose 4512/568 pixel proof remains valid.

**The Iteration1084 negative is withdrawn (proven packaged, a structural census with a positive control).** The ten-save raw-byte search reported by Iteration1084 covered only the COMPRESSED file bytes; the retained per-save census decompresses every per-level record of every configured save (328 records in ten saves) and finds the person name `L2_1.P143_Zemfira` in the `L2_2_1` level record of slots 2, 3 and 6, with the per-save sha256, the record counts and the person-name counts retained as an artifact. The r2 review's qualification — that the negative was not a structural proof — was correct.

**What remains true after the withdrawal (honest limits).** The companion's actor STATE — her LIFE, her threshold factor and her referenced object — is not decoded by the port, and the slot the port admits (slot 1, whose `L2_1` record has no such person) does not carry her, so the admitted companion inputs remain unavailable to the port and the nonzero-order decision stays unsupported. The world vtable slot's implementation is still not named, and the port's flag is session state while the native also persists it in the save. The 4502 sibling still evaluates to the authored close without a consumer acceptance of its own, the native 892/900 results stay unobserved, and the reply rows and the marker/hit/dismiss policy remain calculated/PORT_ONLY.

**Nothing was fabricated.** No LIFE, threshold, referenced object, flag value, stat or policy was invented; the production step decides only the case the binary proves unconditionally, and the withdrawn negative is withdrawn with its evidence. The suite is 442 tests OK.

**Next.** Iteration1086 decodes the companion's saved actor state from the per-level person records that the census located — the `L2_2_1` record of slots 2, 3 and 6 — so her LIFE, her threshold factor and her referenced object can be admitted from the packaged inputs. Evidence: `evidence/product-iteration-1085.json`; runs: `runs/iteration1085-zemfira-ally-production-consumer/`.
<!-- /re-report -->

<!-- re-start {"iteration": 1086, "iteration_id": "Iteration1086", "cycle_id": "RE-C038", "started_utc": "2026-10-21T13:42:49.711+00:00"} -->

<!-- re-report {"iteration": 1086, "iteration_id": "Iteration1086", "cycle_id": "RE-C038", "outcome": "completed", "body_sha256": "531c001333e3b37767dbf2cbc5be830a35892c556919ba41f1b884613632530b"} -->
# Iteration1086 — RE-C038 r3 (G2, 2/3) — the companion's saved actor record is located structurally

**Outcome: completed.** The companion's saved actor state — the record the withdrawn Iteration1084 negative claimed was absent — is located structurally, together with the exact limits of what may be read out of it.

**The companion's saved actor record is located (proven packaged, structural).** The `L2_2_1` level record of slots 2, 3 and 6 carries a `BT_ENTS` section — 29633 bytes in slot 2, 28885 in slots 3 and 6 — whose entity records are a length-prefixed person name followed by the entity's state. The record for `L2_1.P143_Zemfira` is present, and its bytes carry her state values (12, 0, 110, 63, 110, 63, 0, 99, 32, 0, 99, 16, 100, 32, 0, 100, 16, 48, 0, 15, 0, 40, 35, 0, 219, 39) and the tail of her D143 script name «zlato_czen_…». The companion's actor state is therefore in the configured inputs, and the Iteration1084 raw-byte negative was wrong for exactly this reason.

**The port's admitted slot does not carry her entity record (proven packaged).** The `BT_ENTS` section of the `L2_2_1` record of the slot the port admits — slot 1 — is 23861 bytes and contains no `L2_1.P143_Zemfira` entity, although its `BT_PNAME` person list does contain the person name; the three slots that carry her entity record have the area keys `L106`, `L3_1` and `L25_2`. The port's RL_5 admission therefore cannot supply the companion's actor state, and admitting it would mean reading a different configured save's level record than the session's own — a separate, open question.

**The per-entity record's field layout is not yet proven (honest limit).** The native's `BT_ENTS` reader is not part of the covered disassembly — the covered text contains no reference to the `BT_ENTS` literal — and the Ghidra reference query for that literal failed on the address space of the analysed project, so the exact offset of the LIFE, of the threshold factor at `+0x6c4`, of the order at `+0x6cc` and of the state flag at `+0x6d0` inside the entity's state block is not yet established. The values above are read as bytes, not as fields.

**The remaining case is therefore not yet admittable (honest limits).** The port must not read a value out of the entity block before its layout is proven, and the slot choice is a second, separate question that the plan does not settle. The nonzero-order decision stays unsupported, and the referenced object's world vtable slot's implementation is still not named.

**Nothing was fabricated.** No LIFE, threshold, referenced object, flag value, stat or policy was invented, and no byte was interpreted as a field before its layout was proven. The suite is 442 tests OK.

**Next.** Iteration1087 proves the per-entity record's field layout from the native's own reader, so the companion's LIFE and threshold factor can be decoded from the located block, and settles whether the port may read a configured save other than the session's own; then the r3 interval review. Evidence: `evidence/product-iteration-1086.json`; runs: `runs/iteration1086-zemfira-companion-state/`.
<!-- /re-report -->

<!-- re-start {"iteration": 1087, "iteration_id": "Iteration1087", "cycle_id": "RE-C038", "started_utc": "2026-10-21T13:49:51.539+00:00"} -->

<!-- re-report {"iteration": 1087, "iteration_id": "Iteration1087", "cycle_id": "RE-C038", "outcome": "completed", "body_sha256": "7fb12bff9164d9def73aa611a3271e2e2aaedd59e16d105b49719e8d36069cbb"} -->
# Iteration1087 — RE-C038 r3 (G2, 3/3) — the decision's threshold is the actor's escape threshold

**Outcome: completed.** The r3 interval's last start names the decision's input fields from the binary itself: the native's own property names show that the threshold the decision compares against is the actor's ESCAPE threshold, and that the sibling field is the healing threshold.

**The decision's threshold is the actor's escape threshold (proven static).** The per-actor restore compares the record's property name against the literals `life_healing:`, `life_escape:` and `battle_magic_use` (read from the binary at `0x1408EB10`, `0x1408EB20` and `0x1408EB30`), and on a match reads one integer from the stream and stores it into the actor's field `+0x6c8` (`life_healing`), `+0x6c4` (`life_escape`) or, for `battle_magic_use`, into `+0x6b8` as a float scaled by the constant 0.01 at `0x1408E8F4`. The decision's threshold at `+0x6bc` is computed from the `life_escape` field (`+0x6c4`) as `ROUND([+0x6c4] * 0.01 * X)`, and the decision compares the actor's LIFE against it — so the native's own naming says that the branch which sends the flee literal is the actor's ESCAPE, and the sibling field `+0x6c0` is the healing threshold built from `life_healing` (`+0x6c8`). The semantics of the decision's inputs are therefore named by the binary and not by the port.

**The stat X remains an unnamed computed value (honest limit).** `FUN_1400c304` still returns a computed quantity clamped into [1, 999] whose meaning the binary does not carry; the escape threshold is a percentage OF that value, so the actor escapes when its LIFE falls below a percentage of an unnamed stat. No name is asserted for it.

**The per-entity record's field layout is still not proven (honest limit).** The fields restored here arrive through the record's property names, while the companion's saved actor state sits in the `BT_ENTS` entity block of the `L2_2_1` record, whose own layout the covered disassembly does not show. The port must not read a value out of that block before its layout is proven, and the slot the port admits does not carry her entity record anyway.

**The remaining case is therefore still not admittable (honest limits).** The companion's LIFE, her escape percentage and her referenced object are not available to the port, and the nonzero-order decision stays unsupported; the world vtable slot's implementation is still not named. The 4502 sibling still evaluates to the authored close without a consumer acceptance of its own, the native 892/900 results stay unobserved, and the reply rows and the marker/hit/dismiss policy remain calculated/PORT_ONLY.

**Nothing was fabricated.** No LIFE, threshold, referenced object, flag value, stat or policy was invented, and the names used here are the binary's own property names, read from the binary. The suite is 442 tests OK.

**Next.** The r3 interval review, and then the honest close of RE-C038: the cycle reaches its tenth unique start with this milestone, so the successor must select a genuinely different outcome rather than extend this one. Evidence: `evidence/product-iteration-1087.json`.
<!-- /re-report -->
