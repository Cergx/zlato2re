<!-- re-reports {"cycle_id":"RE-C017","revision":3,"review_baseline":965,"N":8} -->

# Active autonomous RE iteration reports

RE-C017 revision3, G2, baseline/review baseline965, total N=8 maximum unique starts including failures/interruption: the same actor-reference→admitted-open→required-input producers→actual existing dialogue consumer outcome. Mandatory r2 review explicitly extends N4→8; all starts966–969 and their reports below remain verbatim. Counted4/8, at most four more starts970–973 after default verifies the revision and resolves pending review; checkpoints are dependent work, not one-query tasks.

C016 revision1 closed partial at Iteration965, 1/1; its canonical iteration outcome remains research-only. No gameplay or native behavior was added. Exact final plan/reports/closure are preserved under `reviews/archive/RE-C016/`; detailed acceptance/corrections: `reviews/review-RE-C016.md`. C015 remains completed and C014 partial.

C017 remains open; no report reset or cycle close. Replaced r2 plan/pre-r3 reports/global are byte-exact under `reviews/archive/RE-C017/`; `revision2-closure.json` records superseded revision, cycle_closed:false, starts966–969 and partial full-outcome progress. Latest review/receipt: `reviews/review-RE-C017-r2.md`, `reviews/transitions/RE-C017-r3-review.json`. Revision1 remains superseded-before-iteration with0 starts. Historical C016→C017 activation remains unchanged and C016 reporting acknowledged. No closed-cycle activation or reporter for this revision. No RE iteration is started by this review.

Only default appends canonical starts/outcomes; only slow archives/resets reports.

<!-- re-start {"iteration": 966, "iteration_id": "Iteration966", "cycle_id": "RE-C017", "started_utc": "2026-10-16T22:10:01.153429+00:00"} -->

<!-- re-report {"iteration": 966, "iteration_id": "Iteration966", "cycle_id": "RE-C017", "outcome": "partial", "body_sha256": "c73a3b3bbab97efc5f71fba5c310d4d45e53a650e198f2b2515fb1cc2143d297"} -->
Iteration966 | RE-C017 r2. Intended outcome: connect L1_3 Kotar's declared dialogue reference and guarded caller to the existing strict consumer. Result: one placed SEF actor's scr_dialog matched the core.scr RS_IsPersonExistsI guard and RS_StartDialog target/key, resolving to the exact Kotar CScript; the port loader now fails closed on mismatches. The actual Tk consumer calculated initial generation1, phrase 0x40A2/reply 0x3551 via explicit Start admitted Kotar. This is PROVEN_STATIC source association and PORT_ONLY admission, not observed native trigger firing, placement, natural interaction or actor identity. No reply/equipment effect was tested. Verification: 21 strict CScript tests and 9 checkpoint tests pass; screenshot inspected, own Quit clean. Evidence: evidence/product-iteration-966.json and runs/iteration966-actor-trigger-binding/gui/. Next: trace only the exact core.scr load/runner edge into existing dispatcher evidence. Usage/time unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 967, "iteration_id": "Iteration967", "cycle_id": "RE-C017", "started_utc": "2026-10-17T01:30:27.659478+00:00"} -->

<!-- re-report {"iteration": 967, "iteration_id": "Iteration967", "cycle_id": "RE-C017", "outcome": "research-only", "body_sha256": "0e86e15471699b77e2eb440db5e151fccf725650c6cf8940399ef1bfa4822fda"} -->
Iteration967 | RE-C017 rev2 | research-only. Intended outcome: determine whether the existing L1_3 core-script load/post-load path directly reaches its guarded `RS_StartDialog` entry. Reused Iteration966's static source binding and products862/861. A bounded read-only decompile confirms the generic map transition parses `%s\\scripts\\core.scr` into server state, then `FUN_14034d3c` iterates loaded records and forwards each `+0x5e0` field through opaque host callback slot `DAT_140891bc+0x98`. That callback body does not directly read the parsed core pointer or call `RS_StartDialog`/OpenDialog; indirect downstream execution remains unresolved. `%s` selection and actual L1_3 gate evaluation are unproven. No production behavior or native observation added; explicit port Start remains PORT_ONLY. Verified using `tools/ghidra/run_readonly_project_copy.py --run-id iteration967-core-script-dispatch --project-name srv_p3 --script-name DispatchDump.java --address 0x14034d3c`; positive result and disposable-project/process cleanup recorded in `runs/iteration967-core-script-dispatch/`. Evidence: `evidence/product-iteration-967.json`. Next: Iteration968 trace the parsed core object's actual consumer and determine whether any reachable runner evaluates this L1_3 entry and dispatches the existing dialogue bridge. Measured usage/time unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 968, "iteration_id": "Iteration968", "cycle_id": "RE-C017", "started_utc": "2026-10-17T01:39:48.817874+00:00"} -->

<!-- re-report {"iteration": 968, "iteration_id": "Iteration968", "cycle_id": "RE-C017", "outcome": "research-only", "body_sha256": "05c60fb3371ad87abbc774ef16c96a0e4dd9be5fd6332a4c2d7ff379c4a58a0c"} -->
Iteration968 | RE-C017 r2/G2 | research-only

Intended: trace consumers of the parsed generic core-script object and determine whether the L1_3 guarded RS_StartDialog call reaches the registered OpenDialog path.

Result: the corrected block-bounded scan of 142237 executable-block instruction addresses found ten unique +0x1a64/+0x1a48 operand candidates. FUN_1402542c sends the parsed context through FUN_14038904 → FUN_1403d944 → FUN_1403a010 under its guards. Separately, RS_StartDialog registers to FUN_14041ff0, which calls FUN_140441d8's guarded `scripts\\dialogs\\%s.cs` load/open path. The VM-to-handler bridge, generic `%s` map/path value, exact L1_3 selection, gate producers and admitted consumer edge remain unproven. No gameplay or production behavior added; existing presentation remains explicitly PORT_ONLY.

Verification/evidence: product record `evidence/product-iteration-968.json`; final read-only query output `runs/iteration968-core-field-owner-bounded/` plus linked logs; query hashes unchanged and cleanup verified. No native runtime used. Next: trace only the named-call registry path and map/path provider in Iter969; review is due before any Iter970. Usage/time unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 969, "iteration_id": "Iteration969", "cycle_id": "RE-C017", "started_utc": "2026-10-17T02:04:27.694419+00:00"} -->

<!-- re-report {"iteration": 969, "iteration_id": "Iteration969", "cycle_id": "RE-C017", "outcome": "research-only", "body_sha256": "767119b1ce6b5182aed59be9d8da43200ca80bb2549e6a53d2e5499d7e781500"} -->
Iteration969 — RE-C017 r2/G2. Outcome: trace generic core-script node execution toward registered `RS_StartDialog`; integrate only if supported. Result: research-only. `FUN_14038904` forwards the context/environment to `FUN_1403d944`, which walks statement nodes and invokes `FUN_1403a010`. Evaluator operation `0x17` calls the shared context's virtual slot `+0x0c` with the node payload; the object's constructor installs `PTR_LAB_1408c410`, but the slot implementation and whether it resolves named callables remain unknown. Prior evidence proves the separate `RS_StartDialog` registration/guarded dialogue consumer, not a VM-to-handler bridge. No port behavior or production change. All five targeted read-only Ghidra runs passed their query/positive-control and cleanup checks; no native runtime. Evidence: `evidence/product-iteration-969.json` and `runs/iteration969-*/query-console.log`. Blocker: identify the context virtual-slot semantics and bridge to the registered handler. Next: mandatory C017 strategic review before future RE; state that N=4 is exhausted. Usage/time unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 970, "iteration_id": "Iteration970", "cycle_id": "RE-C017", "started_utc": "2026-10-17T02:22:22.245261+00:00"} -->

<!-- re-report {"iteration": 970, "iteration_id": "Iteration970", "cycle_id": "RE-C017", "outcome": "research-only", "body_sha256": "4c36d00ca07cc93a912b5909670dc11a27c20046b660ea36d18b04b2f03f3a7c"} -->
Iteration970 — RE-C017 r3/G2. Intended: resolve interpreter context slot +0x0c and trace source call-node/name/arguments to registered RS_StartDialog; integrate only a supported route. Result: research-only; no gameplay or production behavior. Static evidence identifies slot +0x0c target FUN_1400220c as context-map value lookup (including a default fallback), not callable dispatch. Evaluator operation 0x30 uses a numeric registry ID via FUN_14039888 and prepares node arguments through FUN_14038fa8; prior Iteration968 maps RS_StartDialog ID 0x3000004 to its handler. The source-token-to-operation/ID edge remains unproven; L1_3 path selection, gate producers and strict consumer are not connected. Evidence: evidence/product-iteration-970.json and the linked runs/iteration970-* logs. Final read-only Ghidra runs passed positive controls with unchanged project hashes and cleanup verified; Python runner py_compile passed. No native runtime. Next: trace only source call-node construction into operation 0x30, reusing these findings. Usage/time unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 971, "iteration_id": "Iteration971", "cycle_id": "RE-C017", "started_utc": "2026-10-17T02:37:19.838397+00:00"} -->

<!-- re-report {"iteration": 971, "iteration_id": "Iteration971", "cycle_id": "RE-C017", "outcome": "research-only", "body_sha256": "5b92c4620c6eb33dcd6af490551280b6f781a3f8bdb29d9c1858a4f2593a806d"} -->
Iteration971 | RE-C017 r3/G2. Intended: trace source API identifier and argument nodes to evaluator op0x30 and numeric registry ID; integrate only if supported through the strict consumer. Result: research-only, no gameplay or production behavior. `FUN_1403b2dc` routes parenthesized calls to `FUN_140398fc`, which looks up the name in `DAT_14088de0`, parses up to nine expression argument nodes, and constructs op0x30 with that ID. Reused registration evidence maps `RS_StartDialog` to `0x3000004`/`FUN_14041ff0`; Iter970 proves op0x30 numeric dispatch. This is static component composition, not proof L1_3's standalone statement is selected/executed or its gate values reach the strict consumer. All 12 bounded read-only Ghidra runs passed positive controls and cleanup/hash checks. Evidence: `evidence/product-iteration-971.json`, `runs/iteration971-*`. No runtime used; usage/time unavailable.
<!-- /re-report -->

Correction (Iteration971; original report retained): “up to nine” was too definite. The decompilation shows a nine-dword local argument array, but this bounded read did not establish a count clamp or safe maximum. See `evidence/product-iteration-971.json` for the corrected finding.

<!-- re-start {"iteration": 972, "iteration_id": "Iteration972", "cycle_id": "RE-C017", "started_utc": "2026-10-17T02:50:40.003060+00:00"} -->

<!-- re-report {"iteration": 972, "iteration_id": "Iteration972", "cycle_id": "RE-C017", "outcome": "research-only", "body_sha256": "f4f0887267f50d08985b08c29ea74543dec0233c1b103ffbea01f0fc93b13dab"} -->
Iteration972 — RE-C017 r3/G2. Intended: trace L1_3 standalone `RS_StartDialog` from generic core loading and text statement parsing to op0x30; integrate only if a strict consumer route is supported.

Result: research-only; no executable or production change. `FUN_140311d8` uses an unresolved indirect method at +0x58 from the pointer loaded at `DAT_14088e30`, formats `%s\\scripts\\core.scr`, and passes the resulting buffer/size to `FUN_14038958`; neither the selector’s value nor L1_3 path selection was established. `FUN_14038958` chooses `FUN_1403d9d8` text parsing or `FUN_1403e020` serialized parsing. The recovered text-dispatch decompilation and Iteration971 expression-caller census establish no direct bare-call-to-op0x30 route in this text parser; this does not refute alternate routes. The `FUN_14034d3c` record callback at `DAT_140891bc+0x98` remains unresolved.

Both read-only Ghidra queries passed positive-control, source-hash and cleanup checks. Evidence: `evidence/product-iteration-972.json`; raw runs: `runs/iteration972-core-source-parser/` and `runs/iteration972-core-path-callback/`; reused Iterations966/967/970/971. No game runtime. Usage/time unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 973, "iteration_id": "Iteration973", "cycle_id": "RE-C017", "started_utc": "2026-10-17T03:03:59.706224+00:00"} -->

<!-- re-report {"iteration": 973, "iteration_id": "Iteration973", "cycle_id": "RE-C017", "outcome": "research-only", "body_sha256": "829996f0f096ea4c435b72ea102a548b543e1c091206528ec46f37cac9899805"} -->
Iteration973 — RE-C017 r3/G2. Intended: trace the FUN_14034d3c record callback at DAT_140891bc+0x98 toward an actual consumer; integrate only if supported.

Result: research-only; no gameplay or production behavior. FUN_1405cbf0 (`GetServerAPI`) stores its first argument in DAT_140891bc. FUN_14034d3c calls an indirect function at offset +0x98 relative to that caller-supplied pointer, passing each entry+0x5e0. A targeted xref query found 200 references to the global, including the callback site, but none to the fixed image address +0x98; the image dwords are zero. This supports a runtime-supplied interface field, not its target or semantics. No edge to parsed-core execution, RS_StartDialog, state producers or strict consumer was proved.

Added a narrow read-only callback-field query to the existing project-copy runner. Both Ghidra queries passed positive-control, source-hash and cleanup checks. Evidence: `evidence/product-iteration-973.json`; raw runs `runs/iteration973-core-callback-provider-refs/` and `runs/iteration973-core-callback-getter/`. No game runtime; usage/time unavailable. C017 reached N=8; mandatory slow review next.
<!-- /re-report -->
