<!-- re-reports {"cycle_id":"RE-C308","revision":1,"review_baseline":2175,"N":3} -->

# Active autonomous RE iteration reports

RE-C308 r1/G1/N3 — Calculated journey effectful scheduled reunion;
cycle and review baseline 2175, first 2176, review by 2178 before 2179.

<!-- re-start {"iteration": 2176, "iteration_id": "Iteration2176", "cycle_id": "RE-C308", "started_utc": "2026-11-19T20:28:44.185422+00:00"} -->
<!-- late-begin: substantive iteration work preceded this durable start marker -->

<!-- re-report {"iteration": 2176, "iteration_id": "Iteration2176", "cycle_id": "RE-C308", "outcome": "completed", "body_sha256": "b30dbe433e5733acc3e2413d5b7e58d53fd2a4bbfc8e4c68710fdae37311786b"} -->
# Iteration2176 — Scheduled reunion keeps its effects and arrival frame

`journey_finish_actor` now snapshots the transition before `walk_open`. If the opened reunion page's first frame refuses, it restores the view/delivery and authored party/result/committed/policy state while retaining the reached walker and last arrival image; it no longer dismisses a hidden page. The same Go then performs a new domain open.

Pre-fix, the post-open reunion compose refusal left `roster=[Zemfira]`, result2, `HeroHasParty=2` and `L23_zevfira_povtor=4` with no live view and changed progress (SHA `ca7187e5…`). Post-fix, the same fault retained empty roster, result3, code0/flag1, `povtor=4`, no live view, no reply controls, no `actor_opened`, no pending timer, and unchanged arrival XY/image. Retrying the same Go without Restart, Load or reselection published page15090 with one Zemfira, result2 and HeroHasParty2; offered15088 closed with `L23_zevfira_povtor=10` and roster still one Zemfira.

Artifact `c308-reunion.json` SHA `2f5c7e7f…`; run OK17.969s. PORT_ONLY; C268 route. Optimization UNMEASURED.

Late accounting disclosure: substantive C308 work began before the durable `re-start` marker for2176; the start was recorded late after the successful run, and the work is counted normally.
<!-- /re-report -->
