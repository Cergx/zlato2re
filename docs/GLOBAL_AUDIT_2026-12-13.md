# Global audit — GoldenLand 2 RE/port state (2026-12-13)

Scoped audit: FULL_GAME_SCOPE.md, docs/RE_TASKS.md (68 confirmed / 8 in-work /
7 deferred / 3 verified / 2 partial rows), replay/ (113 modules), tests/
(220 files; suite green by segments, honest skips), live-session evidence.
History is preserved in the board and evidence/; this document only adds
the map, contradictions, and forward queue. It does not edit the board.

## Subsystem map

Legend: **C** confirmed vs original · **P** partial/approximate ·
**U** unknown · gates = blockers.

| Subsystem | State | Evidence / limits |
|---|---|---|
| World & levels | C | SEF/TDSC/SDSC readers, tile_grid (MHDR 24B), scene_render, travel graph (l1_3→l1_2 map). P: sublevel parent binding per-edge; L25 routes deferred (board). |
| Movement | C/P | native + ground movement, walk admission for exact packaged edges (business-as-usual per-edge). P: long-tail edges admitted one at a time. |
| Interaction & dialogue | C | cs_reader Tier-A/B decode, 555-graph census, placed corpus 1224 pages, placed terminal/session/checkpoints (schemas to 34). P: effect-block writer HWBP deferred; native driving mouse-only rules. |
| Quests & diary | C/P | quest tables/registration, diary graph 182 edges, blocks walk-EXACT, XP awards 334 sites. P: diary bitmap writer semantics (C362 partial). |
| Script system (CScript) | C | Command table census (65 entries) from Server.dll registration idiom; evaluator arms corpus-pinned. |
| Combat calculator | C | Full staged chain (0x100/0x40/0x80, crit/def, range/factor resolvers, spawn chain) verified vs live fixtures (hit 25, crit 42); slice adapter live-verified vs memory dump; end-to-end save→strike test. U: native RNG draw values unsampled (boundary draws in fixtures); selector 0x34 fresh-PID link deferred. |
| Combat sheet bounds | C/P | LIFE/ENERGY/AP/capacity/magic+element resists are native Server getters (c304/c3b0/c458/c0ac/d0a8–d350/ccb8–d000), wired in hero_card + slice fighter + kotar load. P: AC + physical resists empirical (fit all live sheets; getters not in mapped clusters); crit deviations slot2–5 (per-save intrinsic, unlocated). |
| Death contract | P | LIFE<1 branch → clamped pool-set aa18 proven statically; wrapper+0xf50 = persons.scr `reputation_delta` (mostly 0; ≤4 LIFE edge on 13 pirate/bandit templates). |
| AI / companions | P | Companion orders/policy in placed_session; scripted combat sim (Ilon/Zemfira). U: general enemy AI not ported; actor state at rest in-work (board). |
| Magic | P/U | Spellbook bitmask d42 ported; spell reference catalog only (spells.py 37 lines, spell_fx 86). U: casting execution mechanics largely undiscovered. |
| Items & trade | C/P | .itm stats, merchant registry + generation, trade snapshots/panel routes (Gryn/P662/P707 live), shop oracle prices. P: general merchant generation beyond pinned templates. |
| Character growth | P/U | Hero card native bounds; save_editor; effective stats. U: level-up training (FUN_1400aabc family, bonus bank) mapped statically, not ported — no consumer yet. |
| Saves & checkpoints | C | BT_* readers, NativeSave editor, checkpoint schemas 15–34 with fresh-PID proofs. P: writer parity only via checkpoint docs. |
| Time & rest | C | BT_INFO game clock → dialogue day/night; rest deadline callback + 120s tick quantization measured live. |
| UI / viewer | C/P | input_play (12k lines) + Tk placed terminal (6.4k) functional; tests gated (62 honest skips background). P: audio backend wiring in viewer. |
| Graphics & animation | C/P | Static render (compositor, tile grid, exits) exact; entity presentation 429 lines. P: animation fidelity spot-checked, not census-verified. |
| Audio | P | dare.dll playback probed (cursor semantics, ~2s abort threshold); sound_map. P: in-game playback wiring incomplete. |

## Instruction contradictions found

1. **STATE NEXT is stale.** AUTONOMOUS_RE_STATE.md says
   "PAUSED — historical RE-C594 0x100 live check", while its own header
   grants CONTINUOUS_PROJECT_WORK_ALLOWED and AGENTS.md supersedes
   operator-away gates. The PAUSED line is history, not a freeze.
2. **Task budget ≠ global blocker.** `runs/task-ilon-retaliation/budget.json`
   (runs 15/15, shots 5/5) gates only that task's `drive.run()`; it does not
   bound other tasks. New capture work needs its own budget record, not
   edits to the exhausted one. (drive.run() was re-pinned to HEAD
   2026-12-13: build-pins regenerated, preflight green.)
3. **Away-gate vs standing authorization.** drive.py's `check()` still calls
   `require_away()`; AGENTS.md supersedes run-local away gates for game
   actions (per-action focus gates remain). Session scripts written after
   this audit should follow the AGENTS pattern (session.py already patched
   that way, untracked).
4. **FULL_GAME_SCOPE launcher section is outdated.** It mandates
   `runtime/launcher/start-dxwnd.cmd`, but all verified live work launches
   `dxwnd.exe` with the private profile via `tools/_native_menu_input.py`
   after `automation.disposable` prepare/reset. Practice wins; scope text
   updated with a pointer (below).

## Roadmap (priority order)

P0 — decisions/discovery with unblocking value:
1. **Native draw capture** (0x100 P/crit/def draws): FORMALLY CLOSED
   2026-12-15 by the accepted alternative (ebd7d8364a): every draw site
   in the 0x100 chain is an explicit input to the ported stages, no PRNG
   runs between boundary and break, p_roll fail-closed; stage arithmetic
   verified vs live outcomes (25/42 dmg). Reopen only with a same-call
   trace carrying native draw values under a new task budget.
2. **Magic casting mechanics**: PARTIALLY CLOSED 2026-12-15 — player
   cast EP/AP debit bound live (FUN_140265b4; s54/s55 data-WP) and
   poison tick ported with live trajectory (attempt71); remaining:
   full spellbook cast→effect→pool-write chain per spell entry.
3. **Level-up training port** (FUN_1400aabc family): port when a consumer
   (progression UI or save editor training) is scoped. Criterion: exact
   cost-curve tests vs decompiled loops + asm spot-checks.

P1 — correctness tails:
4. AC / physical-resist native getters: CLOSED 2026-12-15 — native
   getters FUN_1201f7a0 (AC) / FUN_1201d244 (resist) ported in hero_card
   with structural proofs; empirical fits retired.
5. Crit deviation field (slot2–5): crit getter FUN_1201e384 ported;
   per-slot deviation field semantics remain unbound (core scan negative).
6. placed_terminal subprocess perf: CLOSED by measurement 2026-12-13
   (suite 84.8s < 120s target, commit 551386ef3). The 496s figure once
   cited here was unattributed at birth (audit a7f6b2e2c names no
   producing run; correction ff485508d7). Dec15 suite: 62.4s after
   walk_sdb/producer_rows memoization (8a6e014d3a). Do not cite 496s.

P2 — breadth business-as-usual:
7. Per-edge walk admissions, merchant template qualifications, sublevel
   bindings — each closes with its own pin test (existing pattern).
8. Enemy-AI general port; animation census; viewer audio wiring.

Self-replenishment rule: every completed probe either (a) adds a board row
with a falsifiable criterion, or (b) records an explicit rejection with
evidence. No orphan findings.

## Tooling improvements (ranked by leverage)

1. **Parallel suite sharding** in run_all.py (per-file subprocesses are
   independent): full battery ~35 min sequential → target <10 min.
2. **Batch Ghidra DispatchDump**: one headless run, many addresses
   (~9 s/probe today → ~1 s amortized).
3. **Cross-process Pak cache** for Tk-child tests (digest-keyed files in
   runs/) — removes repeated pak parsing in subprocesses.
4. **Corpus memoization pattern** (done for sdb/sef/grants): apply to
   cs_reader.read_cs by content hash for session-heavy suites.
5. **Live-session preset**: cold-launch script encoding the verified
   recipe (launch → slot8 swap during hold → picker → combat → shot),
   replacing manual multi-tool choreography.

## Verification anchors

Suite green by segments (2026-12-13): a–d 437, p–r 190 + placed_terminal
219 + placed_dialogue 38, s–z 427; honest skips 62+. Known accepted
residues: death-LIFE ≤4 edge (13 templates), crit deviations slot2–5,
empirical AC/physical resists, unsampled RNG draws.
