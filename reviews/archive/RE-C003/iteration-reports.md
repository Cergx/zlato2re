<!-- re-reports {"cycle_id":"RE-C003","review_baseline":949} -->

# Active autonomous RE iteration reports

RE-C003 starts after factual Iteration949. No substantive iteration has started
in this cycle. Strategic review and results reporting are workflow operations,
not gameplay RE iterations.

RE-C002 revision1 is superseded with partial native progress, G1 unmet and no new
port gameplay. Its verbatim final plan and complete Iteration948/949 reports are
preserved under `reviews/archive/RE-C002/`, with closure metadata there and review
at `reviews/review-RE-C002.md`. Archives were read and byte/hash verified before
this reset. Earlier RE-C001 corrected sources remain immutable in its archive.

Default appends durable starts and one final report per iteration through
`tools/re_workflow.py`; only slow archives/resets this file after verified archives.
This header becomes active only after verified transition activation.

<!-- re-start {"iteration": 950, "iteration_id": "Iteration950", "cycle_id": "RE-C003", "started_utc": "2026-10-16T09:25:03.623731+00:00"} -->

<!-- re-report {"iteration": 950, "iteration_id": "Iteration950", "cycle_id": "RE-C003", "outcome": "research-only", "body_sha256": "a11f85a11f7a4e1c0143daac14c97147baa148a451ce87d7b3a7760e9ae688dc"} -->
Iteration950 / RE-C003 — intended outcome: offline reconcile Iteration949 with the 941/942/945 admission controls and choose a discriminating observer. Actual result: the 949 saved snapshots show Hero ID22 at raw positions (3354,643), then (3473,596) with Client action dword 5 at +1s, then (3510,607) with dword 0 at +5s; Kotar stayed (3414,616), dialogue remained absent, and named/context/owner brackets were unchanged. This is a temporal post-input movement/action-field change, not proof that the click hit Kotar or that the dword means actor admission. The earliest unobserved edge is hit pointer at button delivery and its mapping to selected-source/action state. Reuse Iter940 settled-click pointer samples and the Iter945 read-only Hero route/interaction/queue sampler; their P618/P382 controls are distinct positive controls, not Kotar-repeat evidence. No code, native runtime, or instrumentation changed. Evidence: `evidence/product-iteration-950.json`; prior data hashes and exact controls are linked there. Next: one gated diagnostic only if live hit pointer equals the unique Kotar client pointer. Usage/time unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 951, "iteration_id": "Iteration951", "cycle_id": "RE-C003", "started_utc": "2026-10-16T09:39:43.398766+00:00"} -->

<!-- re-report {"iteration": 951, "iteration_id": "Iteration951", "cycle_id": "RE-C003", "outcome": "partial", "body_sha256": "612897520c9226011b882b66abfede3af7ff1f090031cd07e7ce041ffac0840b"} -->
Iteration 951 — cycle RE-C003. Intended: use the established native route and same-sample Kotar ID2 hit-pointer gate to observe one ordinary post-farewell admission and its immediate named/item-owner state.

Result: one settled click was sent only after owner+0x418 equaled Kotar Client ID2; one down/up, no cursor movement. Native screenshot `runs/iteration951-kotar-admission/attempt-1/repeat-after-250ms.png` visibly shows “Верховный Жрец Котар: Не задерживайся здесь.” and the unselected reply “1. Да, учитель...”. Dialogue remained visible at 250ms, 1s and 5s with active context/caller22. LastPhrase 15151→0 and LastAnswer 13699→0 (raw type word1); Kotar_povtor=1, MainQuest=1, GetWeapon=0. Hero action/position/queue samples remained stable; raw interaction target=2. Equipment owner stayed empty and current-owner items were unchanged. Dynamic selected-source row is still unobserved. No reply, bow, arrows, reward, item transfer or port gameplay was implemented.

Reusable invocation: `python runs/iteration951-kotar-admission/run_admission.py`; exact gates/prerequisites are in product evidence and runner. Dry validation and run completed; disposable baseline matched/reset, HKCU restored, external_writes=false, no cleanup errors/game artifacts, no instrumentation. Next: immediate slow review for the smallest supported re-entry behavior and its unresolved script/evaluator dependency. Native run span 210s; total iteration time unavailable.
<!-- /re-report -->
