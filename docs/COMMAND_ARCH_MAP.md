# Command-stream architecture map (EXE ↔ Client ↔ Server)

Compact map, updated 2026-12-14. Evidence under `evidence/` (3429+ files, validator-clean).
Full pre-compaction Current NEXT history: `docs/archive/CURRENT_NEXT_history_to_2026-12-14.md`.

## Flow

```mermaid
flowchart LR
  UI["Player input / enemy actors"] --> CD["Client dispatcher<br/>FUN_1205625c"]
  CD --> MB["Client mailbox<br/>FUN_120c7358 quad+0x424"]
  MB --> EXE["EXE pump FUN_00415e88<br/>host+0x11c stream<br/>drainer FUN_004178b0"]
  EXE --> SA["ServerAPI vtable<br/>0x14092ea0 (+0xc NULL stub)"]
  SA --> SD["Server dispatcher<br/>selector FUN_140294a0"]
  SD --> SLOT["actor vtable slots<br/>type2 0x1408e4a8 [0..13]"]
  SLOT --> ATK["slot12 FUN_1401bbcc<br/>-> calculator FUN_14055c58"]
  SD --> APPL["targeted applier FUN_140265b4<br/>kinds 0x8-0xb: range/afford/debit"]
  APPL --> RES["resolver FUN_14019b84 cast branch<br/>mask 0x200 -> enqueue 0xc"]
  SD --> REST["rest kind16 caseD_10<br/>-> FUN_14016d98 reset+mirror"]
  SD --> Q["pending queue slot+0x74"]
  Q --> DR["drain FUN_1402bfd4"]
  TICK["frame tick FUN_00415d14<br/>rings FUN_00416854 poller FUN_00414f04"] --> EXE
  REF["refresh FUN_120525bc<br/>Client carried-state rebuild"] --> CD
```

## Established links

| Link | Binding | Evidence |
|---|---|---|
| Second pump | FUN_004100ec ParseServerMessage cases 1..0x20 (Server->Client, ClientAPI receivers); case0xf=FUN_0041069c | parse-server-message-map-20261214 |
| Pump cases | FUN_00415e88 host+0x11c stream, full case table | pump-branch-table-20261214 |
| Emitters | types 2/4/5/7/8/0xf/0x12/0x1f/0x20/29/30 | delta-*/api-slot*-20261214 |
| Type3 producer | mailbox FUN_120c7358, 39 sites / 20 Client fns | type3-producers-20261214 |
| ServerAPI | vtable 0x14092ea0, all slots incl. +0xc NULL stub | api-slot*-20261214 |
| Type2 slots | vtable 0x1408e4a8 [0..13] | type2-vtable-map-20261214 |
| Attack chain | slot12 FUN_1401bbcc sole caller of FUN_14055c58 (0x1401bd41/0x1401be01) | calculator-sole-caller-20261214 |
| Tick negative | FUN_14027494 issues no attacks (census) | tick-no-attack-issuance-20261214 |
| Ring merge | FUN_00418dc4 phases A/B, terminators, grow FUN_0041bb6c | ring-merge-*-20261214 |
| Client dispatcher | FUN_1205625c 698 lines full; mailbox types 4/5/6/7/0xc/0x12 | dispatcher-*-20261214 |
| Target resolution | FUN_1204bf94 (0x4f): hero 0x10/0x12, field 0x13, table 0x18-0x20, lists +0x194/+0x198/+0x19c | opcode4f-*-20261214 |
| Sorted lists | FUN_120034d0/FUN_12003a1c/FUN_120035b0/FUN_12003600 {count+0,entries+4,stride8} | sorted-search/list-*-20261214 |
| Registry | dispatch FUN_1203f6c8 (+0x98→vcall+0x6c), kind FUN_12044478 (rec+0xc0), lookup FUN_1203fbd4 | registry-*-20261214, kind-getter-20261214 |
| Action queue | FUN_120a44c4: staged kinds 0x15/0x1a, pending stride 0x14; callers = dispatcher msg0x43/0x4b + 3 panel msg0x4b handlers (kinds {0x13,0x14,0x15,0x1a} via FUN_120976a8 gate), player-only — no Client AI producer | action-*-20261214, action-enqueue-callers-census-20261214 |
| Stance select | FUN_12054a20 modes 0-4 -> mgr+0x68 {1:1,2:3,3:0,4:2}; dispatcher slot-walk stride 0x40 (msg0x41 mode4) + FUN_1205b30c digit keys 0x31-0x35 skill-gated (18/22/25 via FUN_1201fab4); FUN_12044498 clears panel +0x98/+0xa8/+0xac | action-enqueue-callers-census-20261214 |
| Refresh | FUN_120525bc (455/455 complete) + FUN_120a5f60/FUN_12020fc8/FUN_120039d4/FUN_120a5a14 | client-refresh-subsystem-20261214, refresh-tail-closed-20261214, client-refresh-close-20261214 |
| Stats/snapshot | FUN_1201fab4 (+0x7c/+0x198, cap), FUN_1201b034 (0x47 dwords →+0x50) | stat-accessor/actor-snapshot-20261214 |
| Id→code | DAT_120f83c0 17 pairs + id0xf→0x29 (FUN_12059dd8/f54) | id-code-table/fallback-*-20261214 |
| Price | FUN_1206e8d0 seller formula; join 280 exact | (client price series) |
| Live traces | 0x14019d24 writer Ilon+0xf54=0x100; 0x14019fc2 CALL 0x1401d598; 0x1401bd41 calc site | runs/mask-source-live, RE_TASKS formula-100 row, product-iteration-2628/2629 |
| Cast chain | dispatcher kinds 0x8-0xb -> applier FUN_140265b4 (sub 8/a point, 9 actor, 0xb priced debit); commit sites: resolver FUN_14019b84 (mask 0x200, flag +0x698; AI-only — sole caller tick FUN_1401c0f8) + self-cast FUN_1401a15c; enqueue FUN_1401d750 code 0xc; EP setter = calculator slot+0x44 FUN_14051dc0 (table 0x140928c0 idx17) | host-dispatch-kinds8-b-applier, applier-subkind-semantics, cast-enqueue-segment-closed, cast-commit-sites-census, client-ui-kind-cast-scoped-20261215 |
| Rest chain | kind16 caseD_10 -> FUN_14016d98 (cancel FUN_140173ec + ring clear + queue +0x2990=0 + mirror FUN_140182f4 snapshots/maxima) | rest-begin-chain-bound-20261214 |
| Mode/gates | mode +0x18 consumer = FUN_14007fb0 guard (0 -> identity); bonus gate +0xc construction flavor: Client ctor FUN_120b3784 =1, Server FUN_140584f4 =0; writers Client FUN_1201f8b8 ledger / Server FUN_1400b3ac scalar | mode-consumer-07fb0-found, client-derived-ctor-gate1, gate-c1-class-hunt-closed (20261214) |
| Viewer triggers | footstep (MHDR enum, inference-flagged) + demo battle button (presentation actions + DARE sfx), live click smoke PASS | footstep-trigger-wired, tk-battle-trigger-wired, tk-battle-click-smoke-pass (20261214) |

## Open gaps

- Enemy-AI arming CORRECTED (evidence/enemy-ai-arming-closed-20261214.json): tick FUN_1401c0f8 AI-branch only (vslot+0x14!=0, +0x2658>0, +0x6d0==0) -> target FUN_1401ab74 -> resolver FUN_14019b84 RNG weapon pick (+0x67c list -> +0xf54 @14019d24/1401a0ec) -> FUN_1401d598 override-or-keep (0x100/0x40/0x80, else RNG kept) + ring enqueue FUN_1401f854(+0x2788); cast branch separate (+0xf54=0x200, FUN_1401d750 0xc). Player path separate (UI/packet).
- Types 11–13 closed: eac8 producer + pump cases 0xb/c/d → ServerAPI+0xa0/+0x98/+0x9c (evidence/types1113-closed-20261214.json).
- Refresh tail closed (evidence/refresh-tail-closed-20261214.json); `FUN_120534c8` keep-mask arg HARDWIRED 0 at both sole callsites — purge phase dead from refresh, compaction identity (evidence/refresh-flags-semantics-20261214.json CORRECTED).
- MHDR surface naming: enum->name code join censused negative in all modules; enum+8 accepted inference (evidence/enum-slot-census-negative-20261214.json).
- Client UI->kind selection for casts (scoped 20261215: player entry = applier kinds 8-b; EP setter slot bound; remaining live links = spell-arming click packet + host pricing caller via FUN_14051dc0 entry ret-address).
- SampleCreate contract bound (evidence/samplecreate-contract-bound-20261214.json): native FUN_120c0e78 kinds 0/1/2, flags 0x20000|param bits; port mode-0 file route measured-equivalent.

## Transition criterion

Subsystem closed when every pump case has a bound producer and consumer and the
input → dispatcher → mailbox → Server path is traced end-to-end. Then move to the
next subsystem per `docs/GLOBAL_AUDIT_2026-12-13.md` roadmap.
