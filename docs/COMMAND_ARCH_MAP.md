# Command-stream architecture map (EXE ↔ Client ↔ Server)

Compact map, updated 2026-12-14. Evidence under `evidence/` (3342+ files, validator-clean).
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
| Action queue | FUN_120a44c4: staged kinds 0x15/0x1a, pending stride 0x14 | action-*-20261214 |
| Refresh | FUN_120525bc (330/455) + FUN_120a5f60/FUN_12020fc8/FUN_120039d4/FUN_120a5a14 | client-refresh-subsystem-20261214 |
| Stats/snapshot | FUN_1201fab4 (+0x7c/+0x198, cap), FUN_1201b034 (0x47 dwords →+0x50) | stat-accessor/actor-snapshot-20261214 |
| Id→code | DAT_120f83c0 17 pairs + id0xf→0x29 (FUN_12059dd8/f54) | id-code-table/fallback-*-20261214 |
| Price | FUN_1206e8d0 seller formula; join 280 exact | (client price series) |
| Live traces | 0x14019d24 writer Ilon+0xf54=0x100; 0x14019fc2 CALL 0x1401d598; 0x1401bd41 calc site | runs/mask-source-live, RE_TASKS formula-100 row, product-iteration-2628/2629 |

## Open gaps

- Enemy-AI decision producer: who arms slot12/pair for enemy actors (Client-side, unresolved).
- Types 11–13 closed: eac8 producer + pump cases 0xb/c/d → ServerAPI+0xa0/+0x98/+0x9c (evidence/types1113-closed-20261214.json).
- Refresh tail closed (evidence/refresh-tail-closed-20261214.json); `FUN_120534c8` flags arg at refresh callsite open (minor).
- Mode-flag `this+0x18`→`this+0xc` sync point + `+0x198` bonus-array writer (writer FUN_14008b78 + vtable 0x140928c0 bound; evidence/mode-flag-consumer-20261214.json).
- MHDR surface naming (enum 0..5 decoded spatially, names open).
- Viewer combat triggers (anim-sfx/footstep joins ready, triggers absent in Tk path).
- SampleCreate contract in dare.dll (SampleLoad path works).

## Transition criterion

Subsystem closed when every pump case has a bound producer and consumer and the
input → dispatcher → mailbox → Server path is traced end-to-end. Then move to the
next subsystem per `docs/GLOBAL_AUDIT_2026-12-13.md` roadmap.
