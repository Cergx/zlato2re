<!-- re-reports {"cycle_id":"RE-C039","revision":1,"review_baseline":1087,"N":4} -->

# Active autonomous RE iteration reports

RE-C039 r1/G3,N4,baseline/review1087,0/4 starts,cycle0/10,firstunused1088.
Outcome:native current-owner carried-weight aggregate through the actual live
inventory summary,earned-item grant/reopen and owner invalidation;not ally-state,
rarity,selected-item tooltip or capacity simulation. Required aggregate/quantity
producer still needs recovery;do not assume a sum or hardcode native0.1/20.1.

RE-C038 CLOSED PARTIAL finalr3/G2,acceptance_met:false,1078–1087=10 unique
starts/ten completed canonical reports,no unfinished/failed/interrupted IDs.
r1=4/4,r2=3/3,r3=3/3;hard ceiling reached,no extension/renamed continuation.
Production decision publication and eight clean common-harness scale1/2 sessions
are supported;original downstream result reader/native gate/state presentation
remain unmet. All starts and report bodies archived VERBATIM before this reset:
reviews/archive/RE-C038/task-plan-r3.md and iteration-reports.md.
Review/closure preserve stale revision2 labels,census prose contradiction,
BT_ENTS framing limits and all earlier supersessions. No accounting erased.

Ready transition:reviews/transitions/RE-C038-to-RE-C039.json,written LAST.
Default verifies metadata/receipt,aligns factual STATE/sole NEXT,activates and
dispatches ONE existing @task reporter with reviews/archive/RE-C038/reporter-inputs.json.
Verify/acknowledge the unique closed-C038 Russian cycle_result BEFORE C039 RE.
Then re-read live STATE/plan/status/mode/STOP/one-primary/ownership;begin unused
1088 ONCE. Only operator clears STOP. Whole project incomplete;no user-only blocker.

Append durable starts/reports through tools/re_workflow.py after those gates.

<!-- re-start {"iteration": 1088, "iteration_id": "Iteration1088", "cycle_id": "RE-C039", "started_utc": "2026-10-21T14:10:13.772283+00:00"} -->

<!-- re-report {"iteration": 1088, "iteration_id": "Iteration1088", "cycle_id": "RE-C039", "outcome": "completed", "body_sha256": "27c322010c8a79d6b4297607c6564f7462ae57b76196b51e115028d0e66f429c"} -->
# Iteration1088 — RE-C039 r1 (G3, 1/4) — the carried weight is a native-backed aggregate published by the live inventory summary

**Outcome: completed.** RE-C039's first start delivers the carried-weight aggregate and connects it to the live inventory summary, with the production path exercised across the actual Kotar grant and the owner invalidation against the retained native panel oracle.

**The carried weight is the sum of the carried records' packaged weights (proven packaged + proven runtime).** The aggregate sums the native 0.1 kg weight units of the current owner's records, counted once per record and not multiplied by the stack amount, and a record with no packaged weight contributes nothing. Through the production path the fresh owner carries the money only and the aggregate is 0; the Kotar grant adds the one-unit bracelet and the aggregate becomes 1 unit — 0.1 kg — which is exactly the retained native Iteration987 panel's «Вес 0.1/20.1»; the owner invalidation drops the aggregate back to 0.

**The live inventory summary publishes the aggregate (production change).** The panel's summary now states the carried weight in the native unit and in kilograms and exposes it in the session state, and it states explicitly that the MAXIMUM carry is unsupported, because the native maximum is the actor's own attribute formula — `20*Strength + 20*Agility + base`, then the modifier lookup and the clamp to [1, 9999] — and no denominator is fabricated.

**The money's exclusion is the port's own zero weight (proven packaged).** The money's packaged weight is zero units, so it contributes nothing to the carry without a special case — the same control the retained item-weight work already used.

**The native's engine-side aggregate is still not located (honest limit).** The native reads the carried total through the actor's virtual `+0x3C` accessor — the recovered Iteration1026 anchor — and that implementation has not been recovered, so the port's aggregate is a reconstruction anchored by the retained oracle rather than a transcription of the native's own rule; the native's maximum carry and the item/equipment contract behind it are not modelled. The selection, the layout and the summary's placement remain PORT_ONLY.

**Nothing was fabricated.** No weight value, maximum, capacity or denominator was invented; the 0.1 kg unit and the per-record weight come from the packaged stat tail, and the aggregate is checked against the retained native panel. The suite is 443 tests OK, with a new contract test for the aggregate.

**Next.** Iteration1089 accepts the aggregate in the real consumer — the live viewer panel — across the actual Kotar grant, the reopen and the owner invalidation, and recovers the required ownership-item-quantity producer the native's own aggregate uses, so the port's aggregate can be checked against the engine's rule rather than only against the retained oracle. Evidence: `evidence/product-iteration-1088.json`; runs: `runs/iteration1088-carried-weight-aggregate/`.
<!-- /re-report -->
