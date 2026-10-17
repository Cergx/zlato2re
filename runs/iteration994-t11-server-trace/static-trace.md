# Iteration994 — authored T11 Server registration and event dispatch

Cycle RE-C023 revision2, G4, 6/8 starts including this iteration. Static-only milestone; no GoldenLand launch, input, instrumentation, production edits, or port behavior.

## Source to Server trigger object

The exact authored `l1_3.sef` record and TDSC row are pinned by `evidence/product-iteration-843.json` and `evidence/native-l1-3-tdsc-exit-descriptor-20260915.json`: `literary_name=L1_3_T11_exit_to_L1_2`, `script_name=tg_exit_L1_2.scr`, active and transition; exact TDSC tuple `[5,11,-1,2933,21]`. Use this corrected tuple; older field labels in the 2026-09-15 artifact are superseded by product843's parser/host-offset proof.

Targeted Server.dll Ghidra trace recovered the text trigger parser and object initializer:

- `FUN_14023aa0` parses the trigger section. It copies `literary_name` to object `+0x48`, `script_name` to `+0x174`, `inv_name` to `+0x27c`, and `cells_name` to `+0x384`. `is_active`, `is_visible`, and `is_transition` set bits `0x100`, `0x200`, and `0x400` in object `+0x14` only when their parsed boolean is true. The parser calls `FUN_14023180`.
- `FUN_14023180` resolves the trigger by the string at `this+0x4c` via the Server resource-interface vtable `+0x0c`; `-1` follows the `Can't find trigger` exception path. It obtains the expanded TDSC record by vtable `+0x1c`, the descriptor table via `+0x34`, and stores `table + record[+0x110]*200` at object `+0x170`; the expanded record pointer is stored at `+0x16c`. It then passes the trigger script string at `this+0x178` to `FUN_14022e28`.
- `FUN_14022e28` constructs `%s\\scripts\\%s`, parses the script's named event handlers, and maps `OnLeave`→event0, `OnHover`→event1, `OnClick`→event2, `OnEnter`→event3. The `OnHover` branch calls `FUN_1402308c(this, scriptContext, 1)`. Existing exact packaged-script evidence says `tg_exit_L1_2.scr` uses `WD_LoadArea("L1_2","L1_2_e_L1_3")` on OnHover and has empty OnClick.

## Eligibility boundary

`FUN_14033f84` iterates the Server object's registry and tests object kind `(object+0x14)&0x3e == 4`, then calls `FUN_14022de4`. That predicate returns false when `object+0x150 != 0`; otherwise it checks bit `0x10` of the expanded-record dword at `object+0x158+0x110`. `FUN_14015eb0` uses this scan to gate scheduled paths. This is a Server type-4 eligibility-like predicate, **not** evidence of cursor hit, OnHover delivery, or that T11 passes it. The active/visible/transition flag writes are recovered, but their live T11 consumers are not.

This Server trigger path is distinct from Client.dll factory types and the sampled type-0x20 paired-door objects; the latter remain only T13–T16 samples from `product-iteration-993.json`. No Client descriptor/mask or screen-coordinate join to Server T11 was established.

## Queries and limits

Read-only Ghidra Server project-copy query logs and manifests are preserved under:
`runs/iteration994-t11-hover-xref/`, `iteration994-t11-hover-parser/`, `iteration994-t11-hover-callers/`, `iteration994-t11-trigger-owner/`, `iteration994-t11-trigger-callers/`, `iteration994-t11-trigger-callsite-a/`, `iteration994-t11-trigger-callsite-b/`, `iteration994-t11-eligibility-check/`, `iteration994-t11-eligibility-caller/`, `iteration994-t11-eligibility-site/`, `iteration994-t11-trigger-scan-consumer/`.

The Server OnHover literal was mapped from string file offset `0x8357c` through the verified `.data1` section (`raw 0x80000`, RVA `0x8c000`) to VA `0x1408f57c`; `GlobalDataRefs.java` found two direct refs in `FUN_14022e28`. Every read-only project-copy runner reported query marker passed, project hashes unchanged, owned-process cleanup verified.

Remaining: prove live T11 object/active flags and descriptor, identify the actual Client hit target/projection/mask, observe a supported source→destination transition, then sample selected-Hero and destination consumers. No transition input was sent and no gameplay behavior is claimed.