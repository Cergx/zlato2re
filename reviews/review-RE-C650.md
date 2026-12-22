# RE-C650 r1 review — bound park (a) accepted; close PARTIAL, spellbook correction stands

Verdict: **ACCEPT 2965 as executed and recorded; close RE-C650 PARTIAL at revision 1
(branch (a), bound not-learned park) with one counted start; five interval starts and
nine ceiling starts surrendered at this early boundary review.** The spellbook
correction landed and is consumer-verified, but it does not complete the cycle
outcome: no native EP/AP/LIFE pair was bound (no hero has the entry learned), so no
cast was attempted and no staged `simulate_battle` acceptance landed. That is exactly
the r1 plan's fixed decision rule for PARTIAL (a).

## Independent verification (decisive claims re-checked against raw artifacts)

- **Writer bind (PROVEN_STATIC).** `evidence/native-server-full-disassembly-20260916.txt`
  lines 29143-29175: `14016dd8` loads the registry entry, reads school from
  entry+0x118 (`14016df7`) and bit shift from entry+0x4cc0 (`14016dfd`), computes
  `actor+0x10a0+2*school`, tests `1<<bit`, then ORs and stores the WORD
  (`14016e4e`). The six WORDs at actor+0x10a0 are therefore the learned-set writer,
  not an inference from capture71 pool fields.
- **Live registry.** `runs/re-2965/registry.json` (sha256 b2ccdf09…, re-hashed here,
  matches `evidence/rl5-c650-learned-20261222.json`): 97 tech entries;
  `dark_boiling_blood [0,5,7]`, `dark_death_mirror [2,5,0]`. 78 distinct
  (school 0..5, bit 0..12) cover ids 0..77; 19 sentinels excluded.
- **Bin vs sheets (recomputed here).** `darklate-1.bin` (5392 bytes) at +0x10a0 reads
  WORDs (72, 563, 483, 787, 152, 43); slot1 sheet dwords 44-46 in
  `runs/re-2965/sheets.json` derive exactly the same six WORDs. The reviewer's
  recomputation matches; a stale or field-permuted output would have to coincide on
  all ten sheet hashes and all ten joins.
- **All ten joins, positive control.** `runs/re-2965/join.json` (sha256 12e019d3…,
  re-hashed): DARK word (school 5) bit 7 absent in all ten slots; bit 0 present on
  slots 1 and 2 only. `dark_death_mirror` (id 2, bit 0) is the positive control — it
  was cast natively in capture71 — so the read path demonstrably detects a learned
  dark entry when present. `sweep.py` asserts a unique server row per save matching
  sheet dwords 0..42 and 44..46 and `not sheet[46] & (1<<23)` (school-5 bit 7);
  `step.py` writes fresh per-load bins and reads actor+0xff0 sheets. Slot1 = 25 ids,
  slot2 = 9, slots 3/6 = 3, rest empty; id 0 in none.
- **Delivery.** Launcher manifest
  `runs/20261222T122417.461334Z-input-222fd333/manifest.json`: content gate 13.782 s,
  menu gate 17.021 s, foreground allowed on the verified owned GX window (PID 8932,
  HWND 465700206), not a 3.2 s startup-black decision; not a Popen change from 2964.
  `launch.log`: WM_CLOSE, window closed, reset verified, baseline hashes match.
- **Spellbook fix, RED→GREEN.** `runs/re-2965/red.json`: old `known_spells` gave
  [0,1,13] vs native 25 for slot1. `replay/spellbook.py` now reads sheet dwords 44-46
  as six school WORDs through `_SCHOOL_SPELLS` (ascending SDB order — port-only,
  explicitly not a claim about native UI slot order). `tests/test_spellbook.py`
  (log `runs/re-2965/spellbook.log`, 4 tests OK) pins all ten native books and the
  mask-bit semantics; `test_saved_spell_selector`
  (`tests/test_skirmish_viewer_path.py:10251-10294`, log `runs/re-2965/viewer.log`,
  6 tests OK incl. both window sizes) verifies the saved selector and that
  `dark_boiling_blood` is not in slot1's expected list.
- **Synthetic mechanics quarantined.** The five existing Training cast scenarios now
  run through `_cast_scenario`, which builds an explicit synthetic temporary book
  (dwords 44/45/46 set by hand) and is documented as never representing the saved
  hero's spells. They are mechanics tests only, not a native pair — recorded limit,
  not a defect.

## Limits stated plainly

- The derived list is in stable ascending SDB order (port-only). Native book tab/UI
  slot order was not read and is not claimed; the book/darklate frames show the book
  open but no icon identification was performed (by design — the entry is absent).
- No native cast, no EP/AP/LIFE pair, no combat pin. The pre-registered (13,20) and
  25%-of-LIFE predictions remain untested port-side predictions.
- "Every reachable hero" = all ten saved slots read in the one session. A hero who
  could learn the entry later (learning mechanic) is not excluded; reopening requires
  an independently verified learned source (a hero demonstrably holding bit 7), per
  the evidence decision line.

## Why close, not revise

The r1 decision rule was fixed before the first start: branch (a) is a named PARTIAL
outcome, and early review on a bound park was pre-declared (plan Work item 4). An
in-cycle revision would have nothing to discriminate — the same observation in any
other reachable hero is already exhausted (all ten read, positive control present).
Successor comparison: (i) reopen boiling_blood via a crafted bit-7 save — rejected:
no independently verified learned source, and it would silently re-pin a synthetic
state as the missing native observable; (ii) stat-training mode-0 bank
(`replay/stat_training.py`) — rejected: the module itself records mode 0 as
unreachable in the shipped image (sole direct callers use mode=1), so no native
observation can discriminate it; (iii) a different learned entry's full
cast→effect→pool-write chain through its real combat consumer — chosen: slot1's
bound list now names 25 learned entries, the standard route is proven, and a fresh
cast supplies a new distinguishing observation with a named consumer.

## Successor RE-C651/G4 (distinct deliverable)

One coherent outcome: take exactly one entry from slot1's now-bound learned list —
admitted, not already chain-pinned (mirror, C647), not parked (POISON_DMG factor,
C648; boiling_blood, this cycle), not tick-pinned (C631 controls) — through its real
combat consumer with a pre-registered fresh native cast (or a retained native sample
with the same observables, joined stage-by-stage), landing the staged consumer
acceptance on the bound pair. Decision tree, alternatives, non-change controls and
stops are in the active plan. N=6 (workflow default), review baseline 2965, first
start 2966. G4 remains PARTIAL. Carried parked boundaries unchanged (POISON_DMG per
C648; sheet-effect gate per C646; 0x20 branch per C630; Training cross-record stage
per C629; tick tail after C631; trigger_11 per C628; capacity branch per C627;
clock-gated rows per C633). Optional user help is not required; UA-C023-ATTACH
remains deferred.

## Optimization

One 499.98 s launcher session read all ten slots (staged identical bytes, fresh
loads) — no repeated launch per hero was needed; the sweep asserted uniqueness
in-session. No speculative optimization is proposed; the bottleneck in C649 was
delivery refusal, resolved by route choice (standard foreground-allowed launcher),
already measured in 2965's manifest gates (13.782 s / 17.021 s).
