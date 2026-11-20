<!-- re-reports {"cycle_id":"RE-C339","revision":1,"review_baseline":2219,"N":4} -->

# Active autonomous RE iteration reports

RE-C339 r1/G5/N4 — Save the authored post-reply Commander state.
Cycle and review baseline 2219; first 2220; review by 2223.
The closed C338 reports are archived verbatim in `reviews/archive/RE-C338/iteration-reports.md`.

<!-- re-start {"iteration": 2220, "iteration_id": "Iteration2220", "cycle_id": "RE-C339", "started_utc": "2026-11-20T23:23:03.605066+00:00"} -->

<!-- re-report {"iteration": 2220, "iteration_id": "Iteration2220", "cycle_id": "RE-C339", "outcome": "completed", "body_sha256": "e4ded1e4575782edb187a1344f3821f4e8cc1aa7b505eb294f8c12bb10ef8f39"} -->
## RE-C339 r1 / iteration 2220 — post-reply Commander persistence

Goal: save and restore the exact cave-side Commander state produced by page7649/reply7651, then continue the authored conversation without replaying an item reward or losing P551.

Implementation: one shared predicate/normalizer accepts exactly Colonel1 or Colonel2 plus the P551 scalar; the live writer, schema22 encoder, schema22 decoder and Journey Save dispatch use it. Identity, RL_5 origin, reached XY, owner multiplicity, resources, no-request/move and scope checks are unchanged; no schema or general admission was added.

Observed: the pinned schema22 opened actual page7649 and offered7651 closed nonreward with no item commands, setting L12=1 and retaining L13=1, owner532×1+812×1000 at2454,1186. The actual Save control wrote a new 2694B schema22 document (SHA `a34e7f5e…`) with the exact entry/direction, target210,125, origin start2400,1125 and walker2454,1186. A structurally valid copy with only committed L12=3.0 refused at the committed-state guard with display/XY/progress/choice/file unchanged. The same panel then Loaded the original scalar2 document and the new scalar1 document, each presenting the exact XY, entry and owner with consumed bytes matching their files. From restored scalar1, Open produced actual page7644 with offers7645/7646; offered7645 closed with no item commands, no owner/request/script-move change and wrote its authored L12=2.

Artifact: `runs/c255-acq-20261120T232513Z-15396-811200/c339-shots/c339-post-reply.json` SHA `ef5ebfa6…`; new document `c339-scalar1.journey` SHA `a34e7f5e…`. Tests: C339 OK 8.001s; C337+C338 regression OK 31.293s.

Limits: PORT_ONLY generated/invoked Tk, same-process GUI only, desktop foreground/pump envelope partial, no separate-process GUI/Restart replay/native parity, 7646 was not consumed and 7650 remains a l10_2-side control; optimization UNMEASURED.
<!-- /re-report -->
