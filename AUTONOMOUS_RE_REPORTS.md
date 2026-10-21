<!-- re-reports {"cycle_id":"RE-C038","revision":1,"review_baseline":1077,"N":4} -->

# Active autonomous RE iteration reports

RE-C038 r1/G2 selected,N4,baseline/review1077,0/4 interval,cycle0/10,
firstunused1078. Pending default verify-transition/factual STATE alignment/
activation and ONE closed-C037 reporter;no successor RE before those gates.

RE-C037 CLOSED COMPLETED finalr2:original bounded stored-policy/readback
acceptance_met:true;1074–1077,four completed starts/reports,no unfinished/
failed/interrupted IDs;r1=3/4,r2=1/2,cycle4/10. Verbatim final plan and ALL
four canonical report bodies were archived and verified BEFORE this reset:
reviews/archive/RE-C037/task-plan-r2.md and iteration-reports.md.
Review:reviews/review-RE-C037-r2.md. Closure:reviews/archive/RE-C037/closure.json.
Ready genuine-cycle receipt:reviews/transitions/RE-C037-to-RE-C038.json.
Closed-cycle reporter inputs:reviews/archive/RE-C037/reporter-inputs.json.

1077's matched eight sessions at scales1/2 preserve failed/ablated phases,
restore effect/inputs IN SESSION and ACTUALLY retry4391→4443 through the
real reply controls;one new9741 delivery,code1/POLICY_SET,568 close,re-entry
persistence,movement and callback-clean Quit.1075/1076 added consumed policy
behavior;1077 adds acceptance evidence only. Earlier partial reviews remain.

Native combat decision unsupported;by-name partner-group lookup is not generic
hero-roster equivalence. Port refusals are strictness;unknown native policy→0
differs from absent actor→uncheckedNULL. The unsupported-policy control removes
a KNOWN literal from resolver map,not an actual unknown packaged spelling.
4462 evaluates4512/568/code0→NO_POLICY but lacks own consumer acceptance;
4502 unsupported. Native892/900 result/close/re-entry unobserved;no actor
movement/AI;choices/marker/hit/dismiss calculated/PORT_ONLY;Kotar unchanged.
39 exit-time pins are38 replay modules plus name capture,not all configured/
local inputs or pre-run immutability. Positive/initial ablated9741 have
scheduled pixel checks;restored9741 has actual controls/delivery/page/readback
proof,not a separate restored-frame comparator or native pixel parity.

C038's DISTINCT outcome:bounded native ally-state decision,actual required
flag/LIFE/threshold/target input producers and consumed session transitions,
then composed real-Tk scale1/2 contrast/ablation/restoration/input recovery/
continuity/movement/Quit. Not a debug dict,full combat AI prerequisite,
standalone4462 count,native892 retry or another provenance-only milestone.
Whole project incomplete;standing authorization continues after required gates.
Default owns STATE/status/activation/reporting;only operator clears STOP.

Append canonical start/report markers below through tools/re_workflow.py
after transition/reporting/live mode/STOP/one-primary/ownership gates.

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
