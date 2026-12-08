# Reload spike: slot1 load proven, fight trigger open

## Proven (verified live, this pass)
- Full menu chain driven by .scr geometry + measured pixels:
  defeat-OK (509,405 measured) -> main menu -> Load (765,235 exact
  from main_menu.scr) -> slot1 row (210,230) -> picker_gate ACCEPT
  (outline band1, overlap 295) -> confirm (618,693).
- Loaded state: hero 80, Zemfira 44, Ilon 99 (FULL — pre-shots
  staging, NOT the evolved 54-combat), flags 66 all, log empty,
  saves pinned (52ab4d39...). Game responsive (realtime flows).
- Lessons: displayed frames mislead eyeball coords (~25px errors);
  trust .scr rects + PIL measurement; ALWAYS visually confirm
  screen transitions (one blind band-check cost 3 turns).

## Trigger research (open, next)
- Ilon patrols waypoints ([60,94],[57,89],[44,88],[51,89]...),
  idles 10-15 s, teleports between samples. Proximity does NOT
  trigger (party sat in his zone, flags stayed 66, log empty).
- Moving-target clicks infeasible under turn latency (10 s idles).
- Next: offline quest-script analysis (find Ilon encounter +
  trigger conditions in scripts.pak), then execute informed
  (dialogue machinery exists for Kotar; may generalize).

## Trigger: SPACE (proven live, this pass)

History (live1) over scripts: the save is a "chance meeting"
staging (picker preview plate "Случайная встреча"); combat arms
at load (flags 66 = combat-waiting) and ONE Space rolls the
hero turn: 66->2114, AP bar 38, Ilon patrol freezes, log empty.
Controls: 20+ min idle = no combat (not time); move-click = no
combat (not any-input); live1's inspect/close clicks irrelevant.
Turn is timeless (2114 stable over minutes). Fresh combat
80/44/99 restored, same PID 20216, saves untouched.
Next: run observer experiments on the fresh combat (formula-100
full chain; attacker-LIFE-at-COMMIT + Ilon+3 residue).

## Friendly fire + memory-aim rule (operator correction)

Both "provoke" arrows hit ZEMFIRA (44->27->5), not Ilon: the
three stand collinear (hero-Zemfira-Ilon), she body-blocks the
lane. Her barks ("Осторожнее!", "Немедленно перестань!") address
the hero. AP 38->26->14, bolts 50->49->48 confirm both shots
fired; no Cergx log entries (hero misses/friendly fire unlogged).
"Илон - замораживание" x2 = his per-shot reaction, nature open
(defense? shield? no damage attributed). Ilon 99 untouched.
RULE: aim actors from memory (records + camera/viewport math in
drive.py provoke path), NEVER pixel-hunt zooms; verify lane
collinearity via grids BEFORE any shot. Combat compromised
(Zemfira 5 HP) -> RELOAD slot1, re-trigger, clear lane first.

## Hostility calibration (3 clean hits, memory-aimed)

Lane CLEAR all 3 rounds (via-zem >> seg); hit==Ilon verified
pre-click every time; Zemfira untouched 44. Damage 15/20/20.
Passive regen +15/round capped at 99 (84->99, 79->94, 94->99),
silent, free (energy 59 flat). Bark ladder: "Осторожнее!" /
"Немедленно перестань!" / "Предатель! Я убью тебя!" (3rd hit).
Damage log entry appears ONLY from hostility (slot 24).
Post-hostility AI phase: Ilon miss + 18 to hero; Zemfira AI
casts 2 spells + 53 nuke (Ilon 79->31, 5 absorbed?); rounds
auto-advance (2114 without 2nd Space). HOT COMBAT: 62/44/31.
RISK: Zemfira 53/round may kill Ilon (31) next phase -> race
the observer session; reload+reprove is routine if he dies.

## Companion control: NOT orderable (tested)

Click ally sprite = ATTACK her (3rd friendly fire: Zemfira
44->12, 32 dmg, bolts spent, freeze+bark, NO damage log entry:
hero-vs-ally damage unlogged, like misses). Click portrait =
nothing (panel stays Cergx). Companions are AI-only. Side
effect: her energy 86->18 (nukes cost ~68?) - she cannot repeat
the 53-nuke; Ilon (31) safe from her for now. Damage-log rule
(provisional): entries only vs HOSTILE victims.

## live-formula3: first native 0x100 chain (early-P miss)

Soak 0 restarts, idle 228 s at launch (phantom intermittent).
Call [3,2,256] Ilon->Zemfira: P_ARG 0.64, P_TEST fail, BRANCH_E
eax 0 no-Q, RET al 1, event [3,2,260,0,0], life_pre 12,
pool_pre 18, writer 0x14019d24. 9 MASKWRITEs (list [64,256]
stable, m20 cycling). SKIPs: [3,2,64] + [2,2,64] (Zemfira SELF
0x40!). Log 32-38: Ilon miss x2, Zemfira Heal x2 (+3: 12->15),
Roots -> Ilon 18 (31->13 EXACT, hostile regen OFF), Zemfira
poisoned (backlash?). PORT FIX: P-miss emits [s,t,0x104,0,0]
status 1 (was: no event) - p_miss_event + test, 49 green.
Pool IDENT energy (pool_pre 18 = energy 18). GAP: P-prob 0.64
provenance (vs 90% tip!) + draw unsampled. POST_MISSING on the
miss as expected (0x104 lacks 0x400).

## live-life: commits LIFE-neutral, residue closed, Ilon dead

11 COMMITs, atk_life 13 x10 then 7 (Zemfira melee 6 landed
between; no commit-side effect). AP 40->25 (reserve 15 once)
->21->10 (attacks spend). 2 CALLs (0x40 miss 0x44 + 0x100 miss
0x104, last-wins lags 643/600 ms). SKIPs [2,3,64] x2 = Zemfira
melee strikes (6+6, each applies poison: slots 2,4). CORR
(operator): poison is a STATE ticking at the victim's turn
start (unlogged); the 6s are strikes, not ticks. Ilon died
13-6-6=1 then unlogged tick. XP 14 each; post 2114, lives
63/18 (hero +1 unlogged tick, Zemfira +3 incl Heal). RESIDUE:
live-fields +3 = three +1 round-ticks (fits 4/4 sessions;
round counts inferred). Combat over; next Ilon work = reload
+ 3-shot reprove (routine). 'X - <state>' pattern: freeze and
poison are on-hit applications, never damage (damage always in
'X наносит Y N' or miss entries).

## live-formula4: native 0x100 HIT fully verified (Ilon->hero 25)

Chain [3,1,256]: P 0.85 pass / Q pass / range (17,27)->22.25/
35.34->(22,35) / draw raw15945->28 / crit6 no / def13 no /
factor (1,14,rows)->25.08->25% / dmg 28*0.75=21+4=25 /
event 0x501 / LIFE 80->55 direct (pool 50 untouched). PORT:
range terms f32-EXACT (0x21 identity-or-pre here), draw 28
exact, factor argument f32-EXACT (0x13 identity-or-pre),
damage (21.0,21,25) bit-exact, flags/LIFE exact. GAPS: P/crit/
def draws unsampled; P-prob provenance (0.85 hero vs 0.64 zem:
target-dependent!); addend-4 source. Ilon 72->71 (Zemfira 5
strike +4? absorb-vs-regen open). Combat HOT continues
(55/44/71, no reload needed).

## Damage micro-mechanisms (split by controlled shot + dense sample)

Shot: entry 16, actual 16 (71->55), 30 s flat (NO realtime
regen). Freeze-absorb: 0-5/hit INSTANT, variable (0,1,3,4,5
seen; freeze applies every hit taken). Round-tick +1:
unlogged, proven no-incoming (verify +1/+1, live-commit +1,
live-life hero +1); SKIPPED once (hero +0 here) -> trigger
conditional (open sub-question). Passive regen ~9-15/round
(unlogged, variable). Per-hit coincident split (tick vs
absorb) open per-instance. REFLECT = defense-early log text
(0x110 <=> 'X отражает (магическую) атаку'; negates). Phase
log 34-2: hero reflect + Ilon 17; Roots reflected; Abomination
applies poison+freeze; Zemfira 18; Ilon reflect.

## 0x7fb0 = identity here (modifier gap closed for this combat)

Engine: 30-slot manager table (20B records, [rec+0]=id),
bitmap-selected, id-match collects a vector, phase 2 applies;
empty vector returns the INPUT (0x140086e2 fldl -0x28).
Live: 23 active (slots 0-22), ids {1,7-11,15,18,24,26-29,
42-45,47,51,52}; ours (19/33/50/53/56) ALL ABSENT ->
identity for P (0x32/0x38), factor (0x13), range (0x21),
precheck (0x35). Formulas close (pending skill inputs for P).
Follow-up: sample table before/after a session (2 snaps)
to confirm stability (post-hoc sample now).

## P skill inputs read (server_row+0xFF0 path, Ilon key 3)

Getter cb64/d5a8/d458 read ESI-context = rep-movsl copy of
server_row+0xFF0 (+0x2C skills, +0x18/+0x0C stats) selected by
key via 0x14007e20/vtable+0x4 (0x140508cc). Ilon: sk6 4,
sk18 0, sk20 15 (=lifesteal threshold), sk24 9 (>=5: his 0x8
never fires), d458 15, d5a8 18. P-base-visible =
(18*1.5+0+7)*0.334+50 = 61.356; native {85 hero, 64 zem} =
base + kind + dist*(-0.75) + gate + bonus (underdetermined:
kind via 0x14050dd0 unread, dist-at-CALL unsampled).
FINDING: factor A_SKILL6 (=1) is the TARGET's skill6 (hero
selected read 1; Ilon raw 4) - factor mixes victim-side
input; verify forward (A_SKILL6 vs target row skill6).

## Kind source mapped to selection rule (ONE gap stands)

vtable+0x28 (0x14050dd0) walks actor +0x110C (Ilon: 6x20B
records, dumped: ids 0/53/50/0/27/64 - per-actor mods incl
0x32/0x35!) selected by an unread match rule over a nested
bitmap, returning EBP (layout past +0x4/+0x8/+0x28 open).
GAP (one): +0x28 selection rule + EBP layout. P-equation:
base 61.356 closed, kind/dist/gate/bonus open (gate/bonus
follow kind; dist needs pos-at-CALL).

## Death handling (both sides observed, 1v1 endgame)

Hero 3 shots: reflect (0), crit 17, hit 16 (Ilon 40->23->7);
Ilon killed hero 20 (17->dead). VICTIM REMOVED: server row
gone, sample key 0xFFFFFFFF. Log 'X умирает' right after the
killing blow. XP ONLY for party kills (14/14 on Ilon death;
killers of allies get no entries). Full wipe -> 'Игра
окончена.' dialog -> OK (509,405) -> menu (bands match).
Ilon post-kill 7->13 (+6 composite steal+tick). Solo-survivor
case open. Saves pinned throughout.

## Regen is phase-gated realtime (tick framing retired)

Passive Ilon: 83->99 in ~25s on 66 (~0.6/s, capped); 95s+
flat on 2114 (2 sessions). NOT suppression (time-since-wound
95s+ irrelevant), NOT round-boundary. Slow +1s (hostile/hero)
= low-rate same mechanism (per-actor rate, phase-gating of
slow ticks unisolated). OPEN refinement: AI-liveness on 2114
(watch MASKWRITEs pre-Space: phase-gate vs AI-tick).

## AI silent on 2114 (live-nospace): phase-gate favored

60 s pre-Space watch: 0 MASKWRITE/COMMIT/CALL, lives frozen
(80/44/83). AI loop runs iff 66-phase. All recovery (fast
passive ~0.6/s + slow +1s, every actor) observed ONLY on 66;
2114 always flat (95s+ passive, 30s hostile). Favored: one
66-phase recovery tick, per-actor rates (Ilon-passive fast,
hostile/hero slow). Static confirm = set_life-xref unit
(named next, not started).

## Recovery = 1.5s unit ticker on 66 (set_life writer open)

1s sampling: +1 every ~1.5s (84->97 in 20s, quantized).
Slow actors (+1/60s-ish) = same ticker, lower effective rate
(skip/counter/prob open). Static writer unlocated: 14
set_life xrefs surveyed (damage/lifesteal/death/load paths
excluded); candidates 0x1404ff04/0x140575af/0x140582dc/
0x14051dab; periodic driver open (commit-fn caller unmapped).

## Victory flow (party kill, post-combat roam)

Kill: entry 18 + XP 14/14 (fixed per victim 2/2) + 'умирает',
victim removed, party 2/44 persists. Free roam (realtime
moves cost AP 5+2). Flags stay 2114 post-combat (stale:
2114 =/= combat-only). Corpse: NO left-click loot (single/
double/adjacent all move); interaction open (right-click?
key? auto-none?). Portraits: hero's missing post-fight (2
HP UI state? minor open).

## Loot verdict: no evidence (bolts exact, UI unopened)

Bolts 50->40 (10 fired, 0 gained). I/Enter do nothing; J
opens diary (no Ilon quest; toggles shut). No inventory UI
found; no memory item reader (equipment was pixel-WORN).
Gaps: inventory key, right-click tool gap, item/gold
baselines. Auto-loot unproven either way.

## No roam regen (70s flat 2/44, energies flat)

Recovery is combat-66-only or rest-gated. Healing outside
needs action (rest? potion? spell? inn? - named next).
Zemfira knows Heal but casts AI-only; player-cast UI open.

## Kind gap final: +0x28 return/EBP layout unclear from tail

Selection collects into [ebp+0x8]-vector over nested bitmaps;
return EAX is loop residue (count-like), yet bde0 uses EBP
as a record ([+0x4] kind, [+0x8] flags, [+0x28] value).
Contract needs the +0x14 return + collection semantics.
Next: pos-at-CALL extension (dist bind) instead.

## pos-at-CALL extension qualified (dist bind ready)

CALL_CALC (game full+short, synth) now samples src/tgt
server +0x604/+0x608 (P-distance inputs). Synth: target via
argv[17], victim steps tgt 1000+i/2000+i per call, src fixed
500/600. QUALIFIED (7/7 pos asserts). Live: active next
session automatically (no driver change). Unlocks dist<->
prob bind for the P-equation.

## P-equation closed except [EBP+0x28] (dist 7 bound live)

live-formula5 [3,1,256]: pos [49,84]->[56,86], chopped-dist
7, P 0.85. Gate +20 OFF (global 0). Bonus skills 7/8/9/10/
11/14 all 0 -> no +15 any-kind. EBP==0 excluded (56/76).
Fit: round(((61.356+89)*0.6)-5.25) = 85 EXACT (f32-safe
margin). [EBP+0x28]=89 inferred (range-like), unverified.
Predicts formula3 dist 34-35 (untestable retro). Forward:
next 0x100 with pos verifies (prob from dist).

## P forward 2/2 + effective stats (id-8 mod +1)

live-formula6 [3,1,256]: same geometry dist 7 -> P 0.85
again (determinism, no hidden inputs). A_SKILL6=1 2/2 =
TARGET skill6 (Ilon raw 4 ruled out). A_STAT=14 vs hero
base 13 -> id-8 mod (val 1) adds +1 (additive guess, exact
fit). P-inputs need EFFECTIVE stats (base+mods+bonus);
skills raw (no 0x7fb0). P recheck with d5a8=19: 85.26->85
(robust). Addend varies {2,4}. Varied-dist test still open.

## P has per-load hidden state (dist confounded, forward named)

live-formula8 [3,2,256]: dist 5 -> P 0.85 (same as dist 7!).
Prediction 87 missed. State moved: Ilon sk18 0->9 across
loads (!), EBP-term 89->80? Gate off, mods stable, d5a8/
d458 same. Dist-term needs SAME-load 2-point slope (two
0x100s, different dists, one combat) - named forward.

## sk18 is combat-state-dependent (P-fits used borrowed values)

sk18: 9 pre-trigger (3/3 loads) -> 0 post-trigger same row
(reset?); 9 mid-combat hostile (formula8). Mechanism open
(trigger/xp/buff?). RULE: read sk18 fresh per combat for P.
formula5/6 fits assumed 0 cross-combat (weak!); formula8
(fresh 9) still misses by 2 -> EBP-term drift stands.

## sk18 flip-up not at hostility (stays 0, late event open)

5 shots (2 hits + reflect + miss + hit): hostility needs 3
LANDED (reflects/misses excluded). sk18 0 through trigger,
shots, hostility, his attacks (17+29). formula8 9 came from
a LATER event (rounds? sessions? unknown). Hot combat left
(35/44/68) for late observation.

## Skill 18 = Tactics (uid N+49 in user_interface.sdb)

Skills 0-5 weapons (49-54), 6 thrown ... 20 herbalism (69,
anchor), 27 total (<0x1b). Tactics 9 pre -> 0 mid -> 9 late:
uses? union? buff? (open). RULE stands (read fresh per P).
Next (if ever): full-lifecycle sk18 curve (every round).

## Addend = lifesteal CLOSED (3/3 exact, port already correct)

FINAL_ADD addend = round(life_pre*0.05): 80->4, 39->2,
44->2. [-0x24] = steal accumulator on hits. Port's +4 was
steal all along (no fix needed).

## Ticker narrowed 4->1+1 (all call 0x14019674)

0x14019674 = the life/energy writer. 582dc energy (+0x1500,
excluded for LIFE). ff04 event-apply (0x400, excluded).
1dab manager-table scan ([0x14088dc4] walk, most periodic-
like). 575af compute (unclear). Next: 1dab bounds + caller.

## Ticker: 1dab = vtable-method tail, driver still open

1dab tail of 0x14051cfc (single jne), zero direct calls,
vtable slot file+0x86900 (neighbors 51294/51358/51dc0/
51e84). Bitmap membership + 19674 write. Periodic caller
needs caller-of-caller (vtable archaeology, deferred).

## TRUE +0x28 = 0x14051060 (wrong class all along, EBP transient)

ESI vtable 0x140928c0: +0x28 = 0x14051060 (not 50dd0).
EBP = [0x14088df8]+0x18-table[+0x14-ret]+4, bitmap-gated.
[EBP+0x28] = [rec+0x2C] = 0 idle (40/40) -> transient per-
attack (weapon range copied? open). +0x110C = 0x1b (not
ptr; inventory layout uncertain). Forward: BP 0x1400BE70
(EBP+[EBP+0x28] at P-time) settles 89/80.

## Attack rec idx128 UNIQUE kind-4 +2C 80 (formula8 fits exactly)

Table scan: idx128 sole kind-4, +0x2C 80; others 75/90
(kinds 0/1/6/7). formula8 (fresh sk18 9): ((67.869+80)*
0.6)-3.75 = 85 EXACT. formula5/6 need 89-state (other
combat; table-state per combat). +0x2C source open (range?
computed?). Forward: BP 0x1400BE70 (EBP addr + value).

## Gate bit is target-side (hero SET, zem CLEAR), P still open

live-formula10 [3,2,256] d5 -> P 0.64 (MISS 0x104).
Prediction 81 missed by 17. Structure: P target-determined
(64/64 zem, 85/85/85 hero). row+0x10E8&0x20: hero SET, zem
CLEAR (gate bit target-side!). Global 0 idle (P-time value
transient). Combos X 51/54/56/80 x gate x sk18: none exact.
Needs P-time global + P-time EBP (BP 0x1400BE70, deferred).

## EBP-point built+qualified, Bind-fix, crash killed game, restarted

Observe.cs +EbpSample 0x1400be70 (slot-reuse EBP->PArg,
Internal-exempt for Bind). MASKWATCH_QUALIFIED 2x. First
live fire crashed Bind (fixed) and killed game 20216 (rc=1
detach-fail). Restarted pair (4140/12540), slot1 ACCEPT,
80/44/99, pins 52ab4d39 intact both roots. Reprove + EBP
session pending (session12 ready).

## Menu lesson: .scr + settled window (eyeball off 100px)

main_menu.scr buttons match frame +6px (measured bands).
Eyeball misjudged ~100px; clicks during window animation
shift (+90-ish, hit Network/Settings). Fix: settle + .scr
rects + frame-verify every transition. Pair4 (23196/12660)
slot1 ACCEPT 80/44/99. Saves only slots +.hero (no Cergx).

## EBP at P-time: kind1/75/gate0, equation misses by 7

live-formula13 [3,1,256] d5 P 0.85 HIT28: EBP kind 1,
[EBP+0x28] 75, gate 0 (all measured). Fresh base 61.857
(d5a8 19/d458 15/sk18 0/sk13 0). Model: 78.36 vs 85 (+7
unaccounted, all constants verified). ST0 empty at be70
(acc in [ESP+0x1c]); point fixed, qualified, game died
rc=1. Pair5 (15980/3216) slot1 80/44/99. Acc-session next.

## Acc EXACT 67.368 (raw18+sk18 9, no id-8 for Ilon), +5 open

live-formula15 [3,1,256] d7 P 0.85 MISS: acc 67.368 =
(27+18+7)*0.334+50 (d5a8 RAW 18, sk18 FLIPPED 9 by round4,
d458 7). id-8 +1 hero-only (mods actor-keyed). Model 80.17
vs 85 (+5: 0x7fb0(0x32) actor-mod?). +0x110C = 27-entry
MASK table (256/64/80/29), NOT mods (correction!). Next:
sample 0x7fb0(0x32) return (BP 0x1400bff2-ret EAX).

## MOD32 point built+qualified, unfired (Ilon died to 0x40s)

live-formula16: 0 calls, Zemfira 0x40s killed Ilon (26->dead).
MOD32_RET point ready (fires on next kind-1 0x100). Combat
over; reload+reprove pending for the +5 measurement.

## Dist gated by input&0x20 (0x100: dist always 0), P closed

Caller skips dist unless EDI&0x20 (0x14056016). 0x100 has
no 0x20 -> dist 0, MOD32-ret 85.4208 exact identity. P =
round(0x7fb0(((base+ebp28)*0.6)+bonus+gate)). f15/f17 EXACT
(85.42). f13 => sk18 9 early. f5/f6 => eb28 80 (kind-4).
Zem 64 => eb28 ~39-45 (kind open, needs zem-shot sample).

## P FULLY closed: 0x7fb0 additive actor-keyed (zem -42 now)

live-formula18 [3,2,256] P 0.43: same EBP (1/75) + acc
(67.368), MOD32-ret 43.4208 = 85.4208-42 EXACT. 0x7fb0 =
input + actormod(target,id): hero +0, zem -42 (now) / -21
(f3/f8/f10, doubled since: stacked buffs?). P = round(
(base+ebp28)*0.6+bonus+gate+actormod). Mod-value dynamics
open (which buff?); mechanism closed.

## id-50 recs transient per-attack (absent idle, -42 at P)

Idle dump: only id-8 (8,1,65), no 50/56. 0x7fb0 sums id-
matching recs passing dec0 manager-state conditions (no
actor-key field). Actor-effect via TRANSIENT per-attack
recs (target defense copied?). -21->-42 x2 (armor buff?
which spell? open). Validator: [rec+8] flags gate on
[mgr+0x3c]/[mgr+0x2c]/[mgr+0x30].

## Mod stable in-combat (-42 x2), per-combat value grows

live-formula19 [3,2,256]: MOD32 43.4208 again (-42, P 0.43
MISS). Stable across 2 sessions + Roots/casts. -21 (early
combats f3/f8/f10) vs -42 (late f18/f19) => per-combat
value growing with rounds/casts. PREDICT: fresh-combat
first-0x100 mod ~-21 or less. Ilon 16 (dying); test next.

## Mod -21 CONFIRMED fresh (round 5-6), grows to -42 late

live-formula21 [3,2,256]: MOD32 64.421 = 85.421-21 EXACT,
P 0.64 HIT32 (Zemfira died after SKIP 19). Fresh-combat
zem-mod -21 (predicted!) vs -42 late (f18/f19). Growth
-21->-42 between rounds ~6-10 (trigger open: rounds?
casts? xp?). f20: hero x2 (+0 stable), sk18 9 by round 4.

## sk18 flip needs post-hostile AI (not pre/rounds/shots/hostile)

sk18 0: pre-trigger, rounds 1-4 passive, 3 shots (15/16/16),
at hostility. Flip needs post-hostile AI-phase+ (unsampled:
gate refused x2, operator present idle 40s, input stopped).
Pre-trigger sk18 in {0,9} per load (varies!). Hot combat
left (80/44/57 hostile, no AI-phase yet).

## Ticker CLOSED: 4-hop chain to 0x14019674

AI-phase dispatcher 0x140185xx (counters +0x5a4/+0x5a8) ->
mode-gated driver 0x1401b560 (+0x5f4, +0x2674/78) ->
batch loop 0x1401b6f0 (actors [EDI+0x2658]) -> per-actor
tick 51cfc (vtable +0x40, 2 callsites) -> 0x14019674
write. 66/2114 gating via mode+counters; slow-skip via
per-actor conds in 51cfc.

## sk18 flip needs round 3+ post-hostile (0 thru 2 rounds)

sk18 0 through 2 post-hostile AI rounds (his 17+17, her
Flint+Rain, her death 44->0). Flip between rounds 2-5
post-hostile (unsampled: operator back idle 39s). 1v1 left
(46/66). Refusals transient (operator bumps); Space ok
when away.

## id-50 writer not found (clamps/counts), mod zem-specific

$0x32 immediates are clamps (cb46), counts (e017/31a6c),
not [rec+0] stores. (d5a8+d458)=21 fits zem, hero breaks
it (+0 always). Mod = zem-specific (mage-armor? level?).
x2 trigger open (xp/level/casts?). Writer uses computed
id (reg store) or another table - deferred.

## Level candidate +0xF88 (3/0), BT_INFO layout open

Row +0xF88: hero 3, Ilon 0 (NPC?). BT_INFO: name + [01,
1125, 9, 11, 0, 21, 5, 34, 380, 17] (no 3; layout open).
0x15=21 coincides with zem-mod (likely accident). Forward:
fresh combat her-level + mod trajectory correlation.

## Flip round 3+ still pending (operator intermittent)

Space refused x2 despite idle 171s + game fg: persistent
hooks see physical bumps my 3s samples miss => operator
present-intermittent. Input stopped per protocol. 1v1 left
(46/66). Lesson: trust game_command gate over samples.

## BT_INFO dumped 10 slots (level/XP need live truth)

Fields: [0]=current? (slot1=1), [1]~1124 (XP?), [2..9]
small ints (slot1: 9/11/0/21/5/34/380/17), then floats/
coords. Two heroes (Cergx/Vertas). 21 in Cergx.f5 kills
the mod-coincidence (accidental). Level/XP mapping needs
live per-slot ground truth (blocked: operator present).

## sk18 0 at round 3 post-hostile (flip needs 4+)

Round 3: his 15+miss, hero 46->32, sk18 0. Flip needs
round 4+ post-hostile (refused: operator back). 1v1 left
(32/67). Window was brief (1 Space ok, next refused).

## CONSOLIDATION (supersessions, read before using above)

- Dist-term NEVER applies to 0x100 (gated input&0x20):
MOOTS varied-dist test, 2-point slope, f3 dist 34-35
prediction, f5/f6 89-state, f13 +7, f15 +5 (all phantom
dist + borrowed sk18).
- [EBP+0x28] MEASURED (75 kind-1, 80 kind-4); 89 was a
borrowed-sk18 artifact. f8 mod ~-4 (kind-4) or ~-1
(kind-1): trajectory -4/-1 -> -21 -> -42.
- Gate global 0 at P-time (measured); target-Delta is the
ACTORMOD, not the gate (bit finding stands, gate moot).
- id-8 +1 is hero-only (Ilon raw 18); EFFECTIVE-stats rule
refined to actor-specific.
- Zem 64: eb28 = 75 (kind-1!), NOT ~39-45; Delta = mod -21.
- Pre-trigger sk18 in {0,9} (varies!), not always 9.
- +0x110C = 27-entry MASK table, NOT mods/inventory.
- Ticker: CLOSED (4-hop chain); all narrower/driver-open
entries superseded. Kind-gap entry superseded (TRUE +0x28
= 0x14051060, wrong class corrected).
- P: FULLY closed (equation + port); all partial-fit
entries superseded.

## sk18 0 at round 4 post-hostile (flip needs 5+, hero 16)

Round 4: miss+hero-reflect+16, hero 32->16, sk18 0. Flip
needs round 5+ (refused: operator bump). Hero 1 round left
(race next window: flip-sample vs defeat).

## sk18 0 through death (flip NOT round-gated; 9-combats differ)

Round 5: his 16+24, hero died, sk18 0 to the end. Flip NOT
round-gated (0 thru 5+death). 9-combats differ by: Zemfira
alive-longer? sessions attached? wall-time 15+? rounds 6+?
(all open). Defeat: Enter dead, Space->menu (no click!).
Game left at menu (pair alive 15980/3216).

## Ilon = dynamic name uid 49 (RNG spawn, no static sheet)

dynamiclitnames 49 = 'Илон' (random encounter). Stats RNG
per spawn -> pre-trigger sk18 in {0,9} explained. Flip
(mid-combat 0->9) still needs a writer/live catch.

## Time EXCLUDED for flip (15 min idle, still 0)

15 min at 66-AI (patrol moved): sk18 0, life 99. Flip needs
hostile-actions or sessions (discriminator incomplete:
hostile reached 3+reflect, AI rounds refused (operator)).
Hot combat left (80/44/56).

## +0x1100 mask region BOUND (mixed, count not stride)

Ilon: [-1,80,768,-1,64,-1,80,768,-1] (0x300/0x50/0x40,
filter->0x100/0x40 classes match picks 256x61/64x81).
Hero: count 53, [1,1104,2048,-1,50,-21,...] (mixed!).
Count 27/53 not entry-stride; full layout open.

## Hostile no-sessions rounds 1-2: sk18 0 (needs 3+ or sessions)

2 hostile AI rounds, no sessions: his hits (80->46),
her Frost/Flint/melee23, her 44->5 (dying). sk18 0.
Flip needs round 3+ or SESSIONS (open). Combat (46/5/43).

## Hostile no-sessions round 3: sk18 0 (needs 4+ or sessions)

Round 3: her Heal, her death (18), his 23 (hero 46->24).
sk18 0. 3 hostile rounds without sessions insufficient.
Needs round 4+ or SESSIONS (refused: operator). 1v1 (24/47).

## Idle EXCLUDED for flip (4 min AFK at 2114, still 0)

4 min no-input at hostile 2114: sk18 0, life 55. Flip NOT
idle-gated. Left: rounds 5+ without sessions OR debugger
timing (heisenbug) OR XP/kills. Grind pending (refused:
operator). Hot combat (80/18/55).

## Grind round 1: sk18 0 (Ilon 27, dying)

Round 1: his 33 (hero 80->47), her Flint+melee36 (Ilon
55->27, dying). sk18 0. Round 2+ pending (refused:
operator). Combat (47/18/27).

## Grind round 2: sk18 0 (her death, 1v1 31/30)

Round 2: her death (24), his 16 (hero 47->31). sk18 0.
Round 3+ pending (refused: operator). 1v1 (31/30, race).

## Grind round 3: sk18 0 (hero 15, dying)

Round 3: his 16+miss+16 (hero 31->15). sk18 0. Round 4+
pending (refused: operator). 1v1 (15/33, hero dying).

## SESSIONS flip sk18 DECISIVE (8+ rounds w/o -> 0)

8+ hostile rounds, no sessions: sk18 0 to death (hero died
14+23). Round 4-5 WITH sessions -> 9. Passive observer
correlates; mechanism open (debugger-timing heisenbug?
attach-freeze? XP-under-debug?). Game at menu (Space-ok).

## Commit in giant AI fn (125+ lines, deferred)

0x14019fc2 (call 0x1401d598) deep inside boundless AI fn.
Mod-value hypothesis: -(d5a8+d458) iff mage (zem 21 fits,
hero +0 gated). x2 open. Static path deferred (giant fn);
needs live writer-catch instead.

## slot0 = town (9 NPCs), dialogue front viable

slot0 (Quick save): entities 0-7+22, lives 21-92. Town
scene (dialogue NPCs!). slot1 = combat-only (3 actors).
M key unsupported by tool; diary (J) has quests, no map.
Gate lesson: Quick-save plate (green) REJECTs slot1-tuned
gate (false negative; confirm still loaded). Game in town.

## Kotar dialogue OPEN (temple l1_3, first page live)

l1_3.sef 8 rows; Kotar (284,68) matched entity 2 exactly.
Single click body (572,312) -> page (456px run): 'Верховный
Жрец Котар: Не задерживайся здесь.' + '1. Да, учитель...'.
Answer NOT clicked (page left open).

## Kotar farewell (1 page, quest-gated dismissal)

Answer row measured (552-558), click (320,555) -> dialogue
CLOSED (gameplay, no page). 'Да, учитель...' = farewell.
Kotar dismisses (quest-state gated). Graph l1_1/l1_3.
p1_kotar.d1.age has more (needs state to unlock).

## Kotar port VERIFIED vs live (povtor=1 branch exact)

Evaluator on d1.age: povtor=0 -> greeting 16546; povtor=1/
GetWeapon=0 -> 12803 'Не задерживайся здесь.' + 12826 'Да,
учитель...' = LIVE page EXACT; (1,1) adds weapon-request
12829. Unlock = quest vars (Ivlis/GetWeapon/Kotar_povtor).

## slot0 BT_VARS verify branch (povtor=1.0 exact)

slot0.sav BT_VARS: Kotar_povtor=1.0, GetWeapon=0.0,
Ivlis=0.0 => evaluated (1,0) -> 12803 = live page. Save
holds quest state (runtime containers elusive: 3 name
copies, 0 ptrefs; HeroHasParty same; L23_zevfira absent).

## Guard generic dismissal (d244), UI-occlusion lesson

Guard id 3 (267,86): 'Не стоит меня тревожить. Я на
работе.' + '1. *уйти*' (d244 generic). Stockkeeper behind
UI bar (anchor y 771, 2 clicks no page). Dragosh off-
screen (anchor -328; click 'stopped'). probe_state is
slot1-specific (ID3=Guard breaks it here).

## Leave closes pages; hero=id 22, Dragosh NW off-screen

Leave-click (320,555) -> gameplay (run 1). Camera follows
hero = id 22 (274,81). Dragosh id 1 (207,44) NW, anchor
-353 (needs NW ground-walk). Refused: operator.

## Dragosh PREDICTED (first talk, verify live)

d382 (povtor=0.0 save, GetWeapon=0, INT=10): phrase 2033
'Ты чего-то хотел, ученик?' + replies 2034 'Нет...' /
2036 'Да. Могу ли я получить... вооружение?'. Live check
pending (march NW when away).

## Weapon branch PREDICTED (2036->2037, grant deeper)

Reply 2036 -> phrase 2037 'Отчего ж... В принципе можешь.
А зачем оно тебе?' + replies 2038 'Это не важно. Просто
выдай мне оружие.' / 2040 'Ладно, я пошутил. Пока.'. No
writes/items yet (grant deeper). Needs 'intel' var (0).
Live chain pending (march+talk when away).

## Weapon quest CHAIN mapped (Dragosh->Kotar->Dragosh->Zav)

d382: 2033->2036->2037->2038->274 (need Kotar paper).
d1: 12829->12991 (gives paper: GetWeapon=2 + QST_1_0_1).
d382: 163->254->2059 (takes paper, sends to warehouse:
GetWeapon=3). d618: 2061->10800->49 (CHOICE: bow 2068 /
sword 2069 / axe 2070 / spear 2071 / club 2072 / leave).
Grant per choice next (item commands).

## Weapon GRANTS mapped (5 choices, item commands)

Bow: BOW_1_01_1 + ARW_1_0_2 x50. Sword: SWR_1_01_3. Axe:
AXE_2_1_1. Spear: SPR_1_01_1. Club: CLU_1_1_1. Command
83886084 = item-grant (x1 each). Chain COMPLETE offline;
live run pending (march+4 talks when away).

## Dragosh patrol bounded off-screen (march required)

3 samples 60s: grids [204,45]/[208,43]/[208,48], anchors
x -234/-186/-187 (never on-screen). Patrol loop bounded
west. March required (blocked: operator).

## Guardian d14 PREDICTED (2-page generic)

d14 (Ivlis=0, povtor=0): 12024 'Эх, служба!' + replies
12025 'Что - служба?' / 568 '*уйти*'. Two-page generic
(vs d244 one-page). Live check: guard id 7 (67,279 wing).

## Guardian d14 page 2 PREDICTED (12026)

12025 -> 12026 'Да надоело мне все...' + replies 12027
'Что поделать - это твоя работа.' / 1529 'Понятно. Ну,
пока.'. Chain depth 2+ (12027 continuation open).

## Town walk BLOCKED (tool lacks hold/drag)

2 ground taps: hero22 frozen (274,81). Town roam needs
click-hold/drag (game_command has click/hover/key only;
no hold). Arrows unsupported keys. Dragosh unreachable
off-screen until tool grows hold support.

## Hold EXISTS (0.35s); walk targets were walls

click_settled holds 0.35s by default (combat sidestep
worked). Town taps hit walls/void (100,200)/(200,350).
Fix: step near hero (+-60px), not far jumps. Pending
(refused: operator). NO tool change needed (probably).

## Drag marches (from-hero pulls, 40% to Dragosh)

drag action works (py_compile + 4 tests green): from-hero
pulls move ~4 cells (274,81->265,70). id1 anchor -386->
-199. Start must be ON hero (empty-start drags stall).
Blocked mid-march (refused: operator).

## Warehouse refusal CHAIN (no paper, Dragosh-gated)

d618 (GetWeapon=0, no paper): 2061 + (2062 'Я по делу...'
/ 2063 leave). 2062 -> 10799 'Оружие выдается только по
воле полковника Драгоша...' + 667 'Хорошо.'. Confirms the
Dragosh-first ordering (paper via Kotar).

## Guardian d14 CHAIN complete (12024->65 farewell)

12024->12025->12026->12027->12028 'Эх!..' + 65 'Ну пока.'.
Full generic chain (depth 3). Live check: guard id 7 wing.

## Predictions robust to INT (Vertas all-5s, same pages)

Vertas row22: d-stats all 5, f88/f90 0/0 (fresh). d382 +
d618 first pages identical at INT=5 vs 10 (2033, 2061).
Thresholds at/below 5 (or other branches).

## Tails: 2040 closes, grant-executor open (0x04000005)

2040 (joke-leave) -> CLOSE, no items. Bow reply 2075 ->
unsupported command 0x04000005 (grant-executor gap in
port; grant itself predicted as item_commands already).

## RS_AddExp PORTED (0x04000005 -> deferred XP)

Table: 0x04000005 = RS_AddExp (name 0x14091878, hdlr
0x14040d04); 1 numeric arg (40.0 XP after bow grant).
Arm: RS_ADD_EXP constant + HANDLED + deferred
{'command_id','amount'} (void, no state write). 2075-case
now evaluates (CLOSE + armor_4/armor/AddExp-40). Pin test
extended. Battery 120 OK, 3 scenarios PASS.

## Weapon chain FULLY covered (all command ids handled)

d382: 9 ids (D 4/5/6, 0x4..0, 0x5..0/1, 0x7..1/2/3).
d1: 9 ids (D 4/5/6/7, 0x5..1/4, 0x7..1/3/4).
d618: 9 ids (D 4/5/6, 0x4..0/5, 0x5..0/4, 0x7..0/1).
Every id has a constant + arm (AddExp closed the last
gap). Live run is now pure verification, no port work.

## AddExp uniform 40 XP (all 6 grant sites)

Every weapon grant pays 40.0 XP (sites 123/171/219/264/
315/363). (Note: 0x04000005 = 67108869; port uses hex.)

## Warehouse RE-GRANTS (no once-gate, infinite weapons)

Revisit (GetWeapon=3, paper 0): 2061+(2063/10800) (keys on
GetWeapon, not paper). 10800->49 full menu again. Bow
choice with BOW owned: still grants BOW+ARW×50. Graph has
no once-only gate (native exploit unless UI-gated).

## d14 terminal: 65 -> CLOSE (chain fully closed)

65 'Ну пока.' -> CLOSE, no items. Full d14: 12024->12025
->12026->12027->12028->65->CLOSE (depth 3 + farewell).

## probe_state generalized (slot0 census with names)

Replaced hardcoded Ilon-id3 read with full entity dump
(id/name/grid/life). slot0: id1 'Полковник Драгош'
CONFIRMED, id0 'Жрец', id5 'Заведующий складом', id7
'Стражник' (graph d244-vs-d14 open, needs live talk).

## l1_3 graph map CLOSED (id7 = d14 by placement)

.sef 8 rows: priests d244, Dragosh d382, Kotar d1, guards
d244, stockkeeper d618, (67,279) d14. Live NPCs wander
(id0 priest 247,104; Dragosh 202,45; Kotar exact).

## Patrol CONFIRMED (priests + Dragosh move, rest fixed)

t0 02:28:56: id0 (215,126) was (247,104) (~40 cells);
id6 (161,172) was (172,180); id1 (206,47) was (202,45).
Kotar/guards/stock/id7 exact stationary. Re-sample next.

## Patrol speeds: priests ~2/s, Dragosh ~0.2/s

t1 02:29:13 (+17s): id0 (215,126)->(221,91) 35 cells;
id6 (161,172)->(153,144) 30 cells; id1 (206,47)->
(207,44) 3 cells. Priests fast, Dragosh slow drift.

## Patrol trajectories (id6 ping-pongs, id0 heads NW)

t2 02:29:37: id0 (221,91)->(205,73) (~1/s); id6
(153,144)->(165,174) (~1.3/s, back SW); id1 3 cells.
id0: 247,104->215,126->221,91->205,73 (NW drift).
id6: 172,180->161,172->153,144->165,174 (ping-pong?).

## Grant items resolved (uid + Russian name)

AXE_2_1_1 491 Каменный топор; SWR_1_01_3 531 Обычный
каменный меч; SPR_1_01_1 634 Каменная пика; BOW_1_01_1
713 Каменный лук; CLU_1_1_1 816 Простая каменная
дубина; ARW_1_0_2 919 Колющие стрелы. (XOR 0xAA.)

## id-50 writer: no imm-50 offset-0 store (negative)

22 imm-0x32 sites, none `movl $0x32,(%reg)`. 0x1400de0f
writes [ecx+4]=-50/[ecx+8]=+50 (gate-struct, not mod
rec; values -21/-42 mismatch). id arrives via register
(computed); live catch stays the route.

## -50/+50 pair owned by vtable-928c0 object init

0x1400d7e4 (sole caller 0x140584f4) inits fields; caller
sets vtable 0x140928c0 (the P-calc ESI class). Pair at
[ecx+4]=-50/[ecx+8]=+50 (gate!=0: -100/+100). A
calculator-mode penalty; P-0x100 path shows no -50.

## Farewells terminal (d618-refusal + d244)

d618: 2061->2062->10799->667->CLOSE. d244: entry 9924
+568 = LIVE guard page verbatim; 568->CLOSE all seeds
(random [0,16] on path, outcome same).

## d244 random is flavor-dead (both branches CLOSE)

568-leave writes uni_guard_povtor=0.0 (constant); the
[0,16] draw feeds a branch whose outcomes both CLOSE.
Generic never changes on revisit.

## 9926-snub DEAD (no setter anywhere in scripts.pak)

povtor=1 -> 9926 '*мельком смотрит...*' + 568 -> CLOSE
(resets 0). Only d244's 6 copies reference the var; no
non-dialog setter. Unreachable (entry-0 -> 9924 always).

## armor quest self-contained in d618 (enabled+completed)

Only the 3 chain graphs reference 'armor'; non-dialog
hits are wear-slots (.prs). All 6 quest-complete sites
complete 'armor' (grant-choice path). Enable + armor_4
stage + complete + 40 XP all inside the warehouse talk.

## CORRECTION: once-gate EXISTS (GetWeapon=4, no re-grant)

2075-path: stage armor_4 + COMPLETE armor + XP40 +
GetWeapon=4 (0x7000000 is complete, not enable; earlier
mislabeled). gw4 revisit: 2061+(2063)->CLOSE (grant
option gone). The gw3 re-grant used a non-terminal
mid-choice state. Chain terminal: GetWeapon=4.

## Post-quest Dragosh terminal (2060->1590->CLOSE)

gw=4 entry: 2060 'А... Опять ты! Желаю тебе удачи...'
+ 1590 'Спасибо. Пока.' -> CLOSE. Chain end-to-end:
2033 -> ... -> gw4 -> 2060-farewell.

## Post-quest Kotar static (same 12803+12826)

gw=4 entry identical to gw=0/povtor=1. Kotar never
acknowledges completion (only Dragosh 2060 does).

## Chain FULLY ordered (gw 0->1->2->3->4)

gw0: Dragosh 2033->2036->2037->2038->274->2043(CLOSE,
gw=1). gw1: Dragosh 163+(168); Kotar 12803+(12826,12829)
(12829 visible iff gw1). 12829->12991 (gw=2+paper).
gw2+paper: Dragosh 163+(168/254)->254->2059 (gw=3).
gw3: warehouse grant (gw=4). gw4: Dragosh 2060-farewell.

## Mid tails clean (168 + 12932 CLOSE, no writes)

168 (gw1 smalltalk) -> CLOSE. 12932 (paper receipt) ->
CLOSE. No dangling paths in the chain.

## Mid-chain verbatim (live-run script lines)

163 'Не отвлекай... бумага от жреца Котара.' 168 'Я
понял...' 254 'Вот она...' 274 'Просто так... получи
бумагу... Тогда и приходи.' 2043 'Хорошо, я скоро
приду. Пока.' 2059 '*берет бумагу... Иди на склад...'

## Full script verbatim (entry + grant lines)

2033 'Ты чего-то хотел, ученик?' 2034 'Нет. Всего
хорошего.' 2036 'Да. Могу ли я получить... вооружение?'
2037 'Отчего ж... А зачем оно тебе?' 2040 'Ладно, я
пошутил. Пока.' 12829 'Учитель, в дороге... оружие...'
12991 'Ах, да... Вот тебе необходимая бумага.'
12932 'Спасибо.' 2061 'Проходи мимо...' 2063 'Ясно.
Пока.' 10800 'Полковник Драгош сказал...' 49 'Хорошо.
Ты можешь выбрать любое оружие...'

## 2034 polite-leave CLOSE (no writes)

2034 'Нет. Всего хорошего.' -> CLOSE clean. All d382
entry tails closed (2034/2040/2043-gw1).

## Tails 12826 + gw0-2063 CLOSE (chain has no dangles)

12826 (greeting-ack) -> CLOSE. gw0-2063 ('Ясно. Пока.')
-> CLOSE (same as gw4). Every chain reply terminates.

## Patrols LOOP (~10min circuits, burst+pause)

t3 02:38:26 (+9min): id0 (205,73)->(246,102) (back at
start 247,104); id6 (165,174)->(190,177) (back NE);
id1 3 cells (at home 207,44). Motion = 1-2/s bursts +
long pauses; priests loop, Dragosh stays home.

## All grants uniform-terminal (unique pages, same close)

Sword 2076+2077, axe 5187+2079, spear 2080+808, club
2081+2082. Every reply: CLOSE + armor_4 + COMPLETE +
XP40 + gw4. Texts captured (sword/axe/spear/club).

## Bow page verbatim (2117+2075)

2117 'Что ж, вот тебе лук и стрелы.' 2075 'Спасибо.
Всего хорошего.' All 5 grant pages now have texts.

## 2073 defers choice (CLOSE, gw stays 3)

2073 (leave menu) -> CLOSE no writes. Player can return
and choose later (gw3 grant option persists).

## 2073 text (leave menu)

2073 'Я лучше пойду. Пока.' Grant menu fully
documented (49 + 5 weapons + leave).

## Menu options verbatim (2068-2072)

2068 'Я беру лук.' 2069 'Мне по душе меч.' 2070 'Я
всегда любил топоры...' 2071 'Копье, конечно.' 2072
'Э-э-э... Дубину давай!'

## Ack texts full (12826/2062/10800)

12826 'Да, учитель...' 2062 'Я по делу. Мне нужно
оружие.' 10800 'Полковник Драгош сказал, что я могу
получить здесь оружие...'

## 12803 full matches live ('Не задерживайся здесь.')

sdb 12803 exactly the live-rendered line (modulo name
prefix). Kotar verification watertight.

## d14 script complete (texts + alt-leave CLOSE)

12024 'Эх, служба!' 12025 'Что - служба?' 12026 'Да
надоело мне все...' 12027 'Что поделать...' 1529
'Понятно. Ну, пока.' -> CLOSE. d14 fully documented.

## CORRECTION: d244 is a 17-greeting random table

Leave writes uni_guard_povtor=RANDOM[0,16] (17 rand
sites; small seeds drew 0, hiding it). Entry maps
0-16 -> 9924/9926/9927/9928/927/3791/10396/10397/
10398/10399/10864/6140/10401/10402/5209/10404/10405
(escalating rudeness). 9926-snub reachable (~1/17).
The 'static generic' + 'dead snub' notes are WRONG.

## Rudest variant escalates+backs down (10405->10406)

10405 'Ты хочешь неприятностей?' + 2420 'Нет...' ->
10406 'Тогда уходи отсюда.' + 11337 'Ладно... *уйти*'
-> CLOSE. Other non-568 replies CLOSE directly.

## Variant replies text (672/808/120/15770)

672 'Ладно...' 808 'Пока.' 120 'Ладно, пока.' 15770
'Ничего... *уйти*'. d244 variant table fully textual.

## CORRECTION: id0 roams (not a fixed loop)

t4 02:43:15: id0 (246,102)->(194,64) (new NW ground);
id6 (190,177)->(168,177) (looping E-side); id1 6 cells
(home drift). id0 wanders temple-wide; id6 circuits E.

## Vertas inventory: bracelet + cloth, NO paper (gw0 OK)

slot0 BT_HERO 2 blocks: uid1 BRL_1_01_2 (bracelet) +
uid1000 QST_1_0_30 'Рулон марвийской ткани'. No
QST_1_0_1 paper: consistent with GetWeapon=0.0.

## Cloth is future-quest item (d416 l7_1 fok_leader)

QST_1_0_30 referenced only by d416 (level l7_1). Vertas
pre-carries it at l1_3 (early). Not chasing l7 now.

## Paper uid 971 (expect after Kotar grant)

QST_1_0_1 = uid 971 'Разрешение на выдачу оружия'.
Live-run check: BT_HERO gains block uid 971 at gw2.

## Paper NEVER consumed (permanent inventory)

Dragosh-254: TRANSFER 'in' again (keeps/duplicates).
Warehouse-10800: no item commands. End state: paper +
weapon + XP40 + armor-complete + gw4. 2059+808 CLOSE.

## Roam bounds (6-point boxes)

id0: x194-247 y64-126 (53x62, temple-wide). id6: x153-
190 y144-180 (37x36, E-side). id1: x202-207 y44-49
(5x5, home). Stationary: Kotar/guards/stock/id7.

## t5: id0 ping-pongs NW-SE, id6 bounds expand W

t5 02:45:52: id0 (194,64)->(241,106) (back SE); id1
home; id6 (168,177)->(143,178) (new min x=143).
id0 roams NW-SE diagonal; id6 E-circuit widening.

## d14 truly static (leaves write nothing)

65 + 1529 paths CLOSE with zero writes (no re-roll).
d14 static; d244 random-table. Contrast confirmed.

## CORRECTION: mid-chain first-revisit is 2055 (pv0)

gw1-2 + pv0 entry: 2055 'Принес бумагу?' + 924 'Нет
еще.' -> CLOSE + pv1 (gw2+paper adds 254 handover).
pv1-revisits -> 163. The chain missed 2055 (assumed
pv1). True order: 274(gw1) -> 2055/924(pv1) -> 163...

## Kotar pv0 matrix clean + intro opens at 12711

pv0 -> 16546 (+12829 iff gw1); pv1 -> 12803 (+12829
iff gw1). 16546 'Доброе утро, %%HeroName...' + 13649
'Я слушаю.' -> 12711-briefing + pv1 (main-quest
intro, 2 replies; slot0 past it; not chasing now).

## d618 grid clean (entry keys on gw only, paper moot)

gw0-2 -> (2062,2063); gw3 -> (2063,10800); gw4 ->
(2063). Paper 0/1 changes nothing at entry. No hidden.

## TRUE terminal: 170-loop after 2060-farewell (pv2)

gw3-4 + pv2 entry: 170 'Удачи, парень...' + 184
'Спасибо, пока...' -> CLOSE clean (stable loop).
2060 writes pv2; gw1-2 + pv2 dead (consistent).
Full d382: 2033 -> ... -> 2055 -> 163 -> 2059 ->
2060(pv2) -> 170-loop.

## d14 revisit loop (12023 stable, 568 sets pv1)

pv0: 12024+(12025/568): 568-leave -> CLOSE + pv1.
pv1: 12023 'Будь здоров, парень.' + 7287 'И ты будь
здоров.' -> CLOSE clean (loop). pv2 dead. d14 fully
closed (2 entries + chain + loop).

## d14 two fates (chain repeats, 568 switches)

65/1529-leaves write nothing (pv0 persists, chain
repeats). Only the 568 early-leave sets pv1 (loop
12023). Player's exit depth chooses the next entry.

## Kotar is a 3-state cycling machine (pv1-2-3-1)

pv1: 12803/12826 -> CLOSE + pv2. pv2: 12989 'Да?' /
13053 'Просто шел мимо...' -> CLOSE + pv3. pv3: 12983
'Ты еще здесь?' / 12984 -> 12988-blessing -> CLOSE,
12985 -> CLOSE (both + pv1). pv4+ dead. 12829-paper
offered at gw1 in EVERY pv. slot0 sits at pv1.

## Paper path pv-independent (pv2 identical)

pv2 + gw1 + 12829 -> 12991 + gw2 + transfer (same as
pv1). Paper available from any cycle state.

## Intro forks (impatient-short vs attentive-long)

15021 -> 15151-short-brief ('...проход в Марвию...
Шурба-Хала... брасл...') + 13699 'Прощайте.' 12717 ->
12723-long-brief ('Перемены...') + 12724 'И я - один
из этих трех да?' + 15021 (re-offered). Depth 1 only.

## Main quest starts at impatient-leave (QST_1_0_51)

13699 -> CLOSE + MainQuest=1 + bracelet QST_1_0_51 +
road/road_1. Attentive: 82 'Нет. Ими стали Сигер...
Гертрангер... Молчун...' + 12727 'Меня?! Но почему
меня?' + 15021. Intro depth 2 (bounded).

## Intro depth 3 (10869-gods + farewell-foreshadow)

12727 -> 10869 'Я могу только догадываться, почему
Светлые Боги...' + 12745 'Все это так неожиданно...
Пожелайте мне удачи, учитель.'

## Intro branches JOIN at 13699 (12746-blessing)

12745 -> 12746 'Удачи тебе, %%HeroName ...' + 13699
(quest-start CLOSE). Attentive: 12711->12723->82->
10869->12746->13699. Impatient: 12711->15151->13699.
Intro fully mapped (2 paths, 1 join).

## PUZZLE: MainQuest=1 but no 1019-block (spent? worn?)

slot0 BT_VARS: MainQuest=1.0 (intro done). BT_HERO: 2
blocks (uid1 plain bracelet + uid1000 cloth); 1019 only
as a raw value (0x8b0, block1 property?). Quest
bracelet spent (d2/rouge/marvia/d151?) or worn (other
marker). BT_DIARY binary (quest-id join open).

## BT_HERO core: stats-5s + INT10 + XP1124 (worn open)

Head: pos-ish 279/71, six 5s (live d-stats match!),
INT 10 (?), 300. Tail: 1124 (XP?), 280/260. No 1019
in core. Worn-vs-spent needs entry-list format (open).

## SOLVED: quest bracelet HELD (variable headers!)

Block2 header [75,1019,39,1,100,0,0] (100-marker at
+16, not +8). The 'uid1-block' was a sub-window
misread. Vertas holds cloth-1000 + quest-1019 (plain
bracelet absent). Headers vary; 100-marker floats.

## Two block shapes (obj-first vs uid-first)

Block1: [39,1000,100,0,0] (obj-first, skill shape).
Block2: [1019,39,1,100,0,0] (uid-first! 39/1 =
flags/count?). Then zero-entries + core-tail (XP).
Skill shape fits cloth only; bracelet differs.

## Third block shape in slot1 (full format = project)

slot1 BT_HERO 51KB head grid 56,86 + stats + XP19389.
Blocks [812,2,64846,100,0,0] + [920,2,50,100,0,0]:
[?,2,X,100,0,0] (compounds, 64846>uid-space). Full
inventory format out of pass-scope; slot0 2-block
read stands (cloth + quest-1019).

## Quest bracelet = 'Браслет Алдана' (uid 1019)

Vertas wears/carries the Aldan bracelet (intro grant).

## d2 ghost needs nonzero quest state (peek bounded)

d2 entry (1156 nodes) with zero-state: NoDialoguePage.
Ghost gated on later quest vars (marvia-stage?); not
chasing (beyond l1_3 weapon front).

## RS_PersonRemoveItem PORTED (0x05000005 -> out-move)

Table: 0x05000005 = RS_PersonRemoveItem (hdlr
0x14041478); 3-arg shape (person/ref/amount). Arm:
HANDLED + count + item move direction 'out'. Marvia
gate 2140 now evaluates (6592 + REMOVE QST_1_0_51).
Pin test extended. Battery 120 OK.

## RS_EnableTrigger PORTED (0x07000009 -> deferred)

Table: 0x07000009 = RS_EnableTrigger (hdlr 0x140416e8);
2 args (name + 0/1 flag). Arm: HANDLED + count-2 +
deferred {'reference','flag'}. Marvia 4456-tail CLOSE
+ FILLING+0/into_cave+1. Pin extended. Battery 120 OK.

## Peek batch (barrier-leave + rouge + d151 entries)

marvia 568 -> CLOSE clean. rouge entry 300-pickpocket
+4456. d151 entry 12112-Zayats +(12113,12115). All
evaluate (no new gaps). Not chasing (beyond l1_3).

## RS_DelPerson PORTED + rouge STEALS bracelet (121 OK)

0x04000006 = RS_DelPerson (hdlr 0x14041cf8); 1 string
arg -> policy 'del-person'. rouge-tail CLOSE +
del-person + REMOVE QST_1_0_51 (pickpocket steals the
bracelet, then despawns!). Unmodelled-test retargeted
to 0x0400000C; DelPerson test added. Battery 121 OK.

## Theft-attempt unconditional (fires without bracelet)

rouge entry + tail identical with QST_1_0_51=0 (REMOVE
still recorded). Native no-ops when absent. No gate.

## d151 peek depth1 (12113->12114, no gaps)

12113 -> 12114+(12116,12117). Port handles it. Not
chasing (l3 far beyond l1_3).

## Port coverage: 22 HANDLED + early arms (~30/65)

HANDLED_COMMANDS = 22 entries; early-return reader
arms cover more (regex ~30 distinct names). Table has
65. l1_3 + marvia + rouge paths fully executable.

## No corpus census runner (252/358 stale, per-graph OK)

Coverage callers scattered (no single runner). The
252/358 counts predate 4 new arms. l1_3 + marvia +
rouge + d151-peeks executable (verified per-graph).

## FRESH CENSUS: 499/555 entry-OK (90%, zero cmd gaps)

Full seeds (12 params + 3 items + rand1000): 499 OK.
Rest: 24 NoDialoguePage (gated), 6 missing-state, 4
dialog-enabled, 2 non-hero owners, 2 dotted-vars, 1
tag-6. NO unsupported-command on any entry path.

## Tag-6 pc-dispatch fixed (d300 entry now 500/555)

PC loop missed tags 6/8 (predicate had them). One-line
fix; d300 entry 2864+(2865,2866). Battery 121 OK.
Census: 500/555 entry-OK.

## 6 .cs are XOR-variant (0 nodes, foreign format)

d588/d478/d461/d610/d433/d166 (l2/l6/l9/zlato) have
XOR-encoded twins (head hZ[\\..., not single-0xAA).
read_cs yields 0 nodes. Census 510/549 decodeable
(+6 foreign). Format open (far graphs, low value).

## 25 gated entries are quest NPCs (by design)

Sample: d554/d557/d537/d240/d373/d2 (healer,
tormentor, son, krokodil, jena, ghost). Entries need
quest progress; not port gaps. Census ceiling ~510.

## Tier-B PORTED (rolling 0x59+pos, census 514/555)

Key: len-prefix plaintext, body ^= (0x59+pos). read_cs
decodes + parses as A (d588/d478/d461/d610/d433/d166:
1092/351/780/135/592/824 nodes). 4/6 entries evaluate
(d478/d610 gated). Census pins 157/83 -> 159/85.
Battery 121 OK. Census: 514/555.

## Decoded Tier-B executes past entry (d461 depth1)

d461: 16642 -> 16643+(5108,568,16646). No gaps on the
decoded path. Tier-B is first-class now.

## d461 is a griffon-pet scene (Tier-B content OK)

9343 '*грифон настороженно смотрит*' + 16642 '*почесать
за ушком*' -> 16643 '*зверь довольно замурлыкал*'.
Decoded content sane. Not chasing (l6 far).

## Chain regression frozen (7 tests, battery 128 OK)

tests/test_weapon_chain_l13.py pins entry/papers/gw1/
2055/handover/grant+XP/farewell+loop. 7/7 first run;
full battery 128 OK.

## Generic regression frozen (5 tests, battery 133 OK)

tests/test_generic_dialogues_l13.py pins d244 re-roll
+ 17 variants + escalation + d14 entries/loop. 5/5;
full battery 133 OK.

## Cycle/gate regression frozen (5 tests, battery 138 OK)

tests/test_kotar_cycle_intro_gate.py pins pv-cycle,
intro join/quest-start, marvia triggers, rouge theft.
5/5; full battery 138 OK.

## Tier-B regression frozen (3 tests, battery 141 OK)

tests/test_tier_b_decode.py pins tag-49 head + 6 node
counts + d461 entry. 3/3 (2 seed vars); battery 141 OK.

## 3 scenarios PASS after dialogue ports (combat intact)

live15/alt100/alt100_live_hit all PASS. Dialogue work
touched no combat path; battery 141 + scenarios green.

## Session healthy (game alive, slot1 pin intact)

15980/3216 alive, 9 entities, lives stable (Vertas 21).
slot1 52ab4d39 intact; slot0 6c838fdb (first hash).

## Kind->id MAPPING closed static (id50 vs id56 branch)

0x1400bfd0: EAX=[EBP+4] (kind). EBP==0 -> id50. kind in
{3,4,5} -> id56 (0x1400bfea); else -> id50 (0x1400c001).
kind-1 sessions (all measured) used id-50; f5/f6
kind-4 used id-56 (other modifier!). 48 call sites:
imm 6-12/19-29/34x2/50/51-54/56 + 22 variable.

## CORRECTED id census (44 imm + 4 variable)

Wide window: imm 3-29 (skills!), 33, 34x3, 35, 42-47,
50/51-54/56 (combat) + 4 true-variable (stack reuse,
deep). Missing imm: 0-2/30-32/36-41/48/49/55/57+.

## HYPOTHESIS: id-50 stacks per Ilon-hit on mage (-21/hit?)

-21 fresh-late vs -42 later fits 1-2 stacks; hero +0
(non-mage immune?). Needs live hit-count vs MOD32
trajectory (untestable offline; old traces lack it).

## ids 50-56 cluster in calculator region (family)

id51/52/53 @0x1400ba-0x1400bc (near EBP-sample be70);
id50/56 @0x1400bff2/0x1400c009 (MOD32 branch); id54 @
0x14009f87 (elsewhere). Combat-modifier family (50 =
kind-1 P-mod; 51-54 roles open).

## id51 formula: (EDI*c1+d458*c2)*c3+mod, clamp 0-10

0x1400bb36: ESI->d458, f32-mix, id-51 mod, clamp
0..10. No direct callers/pointers (vtable/runtime).
Derived 0-10 stat (AP? level?). Caller open.

## id51 mix weights (2:1 blend halved, 0-10 norm)

(EDI*0.667 + d458*0.334)*0.5 + mod51, clamp 0-10.
EDI = 0x1400cb64-result. Normalized derived stat.

## id51 = nature-derived (skill24 Eстествознание + d458)

0x1400cb64 reads skill[EBP] (+0x7C/+0x198 bonus);
id51-site passes EBP=24 (uid73 Естествознание).
(Nature*0.667 + d458*0.334)*0.5 + mod51, 0-10.
Mechanic open (herbalism? tracking?).

## id52 = thrown-gated (skill6, other shape)

0x1400bc3a: cb64(EDI, skill6); EAX>=10 branch adds f32.
Different shape from id51 (not the 2:1 blend). id53
same region (index open).

## id53 = inverted mix (10-minus penalty style)

(10.0 - (EBP*0.334 + d458*0.167))*0.5 + mod53.
High stats -> low value (penalty/cost?). EBP source
open (arg?).

## id54 = eloquence-integer (10 + prev + skill21*4)

0x14009f87: LEA (no f32 mix). skill21 = Красноречие.
Integer formula + mod54. Family 50-54 fully shaped
(50 P-mod, 51 nature, 52 thrown, 53 invert, 54 eloqu).

## id42 = Swords + 2xErudition + mod (mastery)

0x1400cd0e: skill0 (Мечи) + 2*skill17 (Эрудиция) +
mod42. 6-unrolled aggregation (42-47 @0x1400cd-0x1400d0,
loop-carried ESI/EDI). Siblings 43-47 open.

## Mastery family CLOSED (id42+N = skillN + 2xEru)

id43: skill1+17; id47: skill5+17. Pattern: id(42+N) =
weapon-skillN + 2*Erudition17 + mod (N=0..5). 6
masteries (swords/axes/.../bows + scholar bonus).

## id34 = double-sum + mod, stored to [EBP+0]

0x1400c8f9: ST0=[ESP+0x24]+[ESP+0x2C] + mod34 ->
0x1400619c -> [EBP+0]. Object-method domain (not
skill mix). 3 sites (c8f9/c92f/ca10). Domain open.

## id33/id35 TWINS (sign-fixup mix + mod)

Identical shape (fadds [0,2^32] sign table, fmulp,
+double, mod33/35). Differ only in ST1/double inputs.
Parallel pair (min/max? cur/max?). Domain open.

## id->skill map (partial, many->Erudition17)

3->20, 4->25, 5->22, 13/14/15/16/17/18/26->17,
24->24, 25->20, 27->6. ids 6-12/19-23/28/29: no
cb64 in window (direct reads?). id NE skill-index.

## ids 6-12 read RAW FIELDS (not skills)

id6: fildl [EBX+0x50] + mod6 (no cb64). Attribute
family (raw +0x50-ish fields + mods), distinct from
skill-mix ids. Siblings 7-12 same shape (open).

## Attribute block +0x50-0x68 (id8/9 swapped?)

6:50 7:54 9:58 8:5C 10:60 11:64 12:68. Stride-4
block; id8->5C breaks order (neighbor fildl in
window? or true swap). Attributes + mods family.

## TRUE swap: id8->5C, id9->58 (layout != id order)

Both fildl directly feed their calls (d5bd->d5d0,
d555->d568). Attribute layout order differs from id
order at 8/9. Map stands as measured.

## NEGATIVE: client +0x50 is junk (wrong object)

Live +0x50-0x68 on client entities: pointers/flags,
not stats. The id6-site EBX is another object
(server-side?). Attribution needs caller context.

## NEGATIVE 2: server +0x50 also junk (name bytes?)

Server rows +0x50-0x68: string-ish dwords. EBX is a
third object (stat-holder?). Needs caller context
(vtable); stopping here.

## ids 19-21 pure-FPU, 22/23/28/29 stack-int (shapes)

id19 (0x13): ST-fed float pipeline (+c/x/+/
xc2/+mem) + mod19. No int inputs in window. ids
22/23/28/29: fildl stack slots (computed ints).
Deep chains; recording shapes only.

## 0x7fb0 surface FULLY mapped (48 sites, 7 families)

skill-mix (3-5/13-18/24-27), raw-fields 6-12, FPU
19-21, stack-int 22/23/28/29, twins 33/35, dbl-sum
34x3, masteries 42-47, combat 50-56, + 4 variable.
Every site attributed; values need live sampling.

## Live weapon-chain run 2026-12-07 (slot0 town, pid 16844 fresh dxwnd launch)
- Menu via .scr rects + measured bands (Load 765,235; slot0 row0 = slot0.sav
  by mtime match 09.09.2026 14:23; confirm 618,693). 9 entities, hero [279,71].
- March: taps on visible floor >> drags (4-30 cells/tap vs 1-4/pull).
  Camera STATIC (does not follow hero); edge-scroll works ONLY at x<=2/y<=2
  (margin=0 direct pointer; game_command margin=12 blocks). Minimap click
  jumps camera (absolute). Park cursor center after every tap (else camera
  jumps during waits). Camera scroll ~500px/s; 1s hovers for fine adjust.
- Dragosh gw0 LIVE ALL EXACT: 2033+2 replies; reply2 wraps 2 lines, hitbox =
  LAST line only (1st-line clicks close!); 2037+2 replies (INT5 shape:
  port (2038,2040), no 2039 -> Vertas INT=5 live); 2038->274 paper request;
  reply digit-keys RELIABLE, mouse hitbox flaky (2 missed clicks on 274/2043,
  key `1` closed + journal entry). Revisit 2055 `Принес бумагу?`+924 EXACT.
- Kotar gw1 LIVE EXACT: 12803+(12826,12829) (12829 paper reply present);
  key2 -> 12991 `Вот тебе необходимая бумага.`+(12932,); key1 -> CLOSE+paper.
- Dragosh gw2 LIVE EXACT: 163+(168,254); key2 -> 2059 `Иди на склад`+gw=3.
- Guard d244 LIVE: 9924 `Не стоит меня тревожить. Я на работе.`+(568,) EXACT.
- Warehouse BLOCKED: wooden door (360,375 view) never opens (single/double/
  hold-2s/bump/deep-tap all fail); hero embeds in doorway alcove [248,114]
  (occluded, must pull out); interior taps fail; keeper unreachable at
  dist 28 (talk range ~4-8); south/east = void. gw3->gw4 + 2060 + 170-loop
  pending door mechanism (locked? scripted? second entrance?).
- Live state: hero [238,103] lower corridor, gw=3, game open slot0 town.

## Live chain completion 2026-12-07 (continued, operator door assist)
- DOOR: injected clicks NEVER open warehouse wooden door (grid 3x3 20px +
  center/handle/quick-0.05/hover/glide/+-offset all fail, crop ~32-37 =
  closed); operator physical LMB opens first try. Operator opened + left
  open on request. Mechanism (inject-vs-physical for doors) OPEN.
- Warehouse gw3 LIVE EXACT: 2061+(2063,10800); key2 -> 6-reply weapon menu
  (2068 лук/2069 меч/2070 топор/2071 копье/2072 дубина/2073 уйти); key1 bow
  -> 2117 `Что ж, вот тебе лук и стрелы.`+(2075,) -> CLOSE+grant+gw=4.
- Dragosh gw4 LIVE EXACT: 2060 `А... Опять ты! Желаю тебе удачи...`+(1590,)
  -> CLOSE; retalk -> 170 `Удачи, парень...`+(184,) LOOP. Chain gw0->gw4->
  2060->170 FULLY live-verified end to end. Hero [206,51] Dragosh room.

## Door mechanics 2026-12-07 (warehouse door l1_3, LIVE)
- Inject-vs-physical gap was AIM, not inject: injected clicks DO toggle doors.
  Earlier failures = wrong mask points (leaf center/handle do NOTHING).
- Masks (view-dependent px; arch ~x400-485 y430-540): OPEN mask (closed door)
  = RIGHT JAMB strip x469-517 y427-530 (hover-highlight bbox, threshold>20);
  (480,487) opens 3/3. CLOSE mask (open door) = swung leaf + passage
  x428-519 y422-557; (450,470) closes 3/3. Leaf center (445,487), handle
  (458,478), threshold (445,535), left frame (410,487), arch top (445,440):
  no effect. Hover feedback EXISTS (highlight diff meandiff 8.75 max 40).
- No auto-close (open 25.0 -> 25.0 over 60s idle, crop 405-455/470-535).
- Walkability: closed + tap-inside -> hero stops [253,111] (threshold
  blocked); open + tap-inside -> hero enters [256,116]. Close with hero
  inside -> hero stays [257,114] (no push-out); open works from inside too.
- Memory hunt: 3 full committed dumps (265MB, 0.9s each via fixed
  door_memdiff.py: OpenProcess 0x0410 + VirtualQueryEx argtypes) open1/
  closed2/open3, 606 common regions; door-pattern diff pending.

## Door memory flag 2026-12-07 (8-dump zebra O/C/O/O/O/C/O + camera-move filter)
- 608K raw pattern bytes (3 dumps) -> mostly RENDER (framebuffer follows door
  visual). +4th dump (open, moved camera) -> 231K; 219K in ONE region
  0x140A0000 (adjacent Server.dll 0x14000000+0x9C000; almost surely decoded
  door-creak PCM in dare audio buffer: same sound bytes replay identically).
- Small-region candidates mostly churn: 0x000ae414 (ptr low byte), 0x06d5xxxx
  14-entry x0x510 array (alloc-shift cascade, all 14 flip together; hero-move
  control excluded path; zebra FAIL on dumps 7/8), paired 0x20/0x10 FAIL.
- FLAG: [0x00387880] dword 0x08=open / 0x00=closed, PERFECT 8/8 zebra, stable
  zero neighbors; +u32 at 0x0038787C 1376 open / 1374 closed (+2 = [INFERENCE]
  two threshold walk-cells). Region base 0x00385000 = private heap (no module
  covers; exe 0x400000, Dare 0x4890000, dxwnd 0x10000000, Client 0x12000000,
  Server 0x14000000), address unstable across runs; signature = stable
  neighborhood above. Per-door-vs-global UNTESTED (needs 2nd door toggle).
- Tools kept: runs/game-command/door_memdiff.py (0.9s/265MB dump; needs
  OpenProcess 0x0410 + VirtualQueryEx argtypes), door_diff4.py, door_hist.py,
  door_small.py. Bins deleted (2.1GB).

## Mod-trajectory pass 2026-12-07 (fresh pid 16208/7396, slot1 52ab4d39)
- session22 (150s/8calls/2nd-Space): 0 calls, log empty, lives full, post 66.
  session23 (round driver): r1 2114+action->66 no calls; r2 trigger@66
  STAYED 66 (observer Space lost?); observer self-exited ~133s rc=0.
- Model fix: 66/2114 = realtime/PAUSE (not turns). Fresh combat COLD: Ilon
  maneuvers ([56,77]->[67,80]->[50,84]->[47,79]->[56,87]...), never attacks.
  Round 1 = maneuver only (Zem sidesteps too).
- Provocation STARTED: pause->hover hit==Ilon ptr [3]->click->unpause =>
  log `Cergx промахивается` (order works!). Ilon closed to adj ([57,87])
  but passive 55s+. 2nd order hover-verified, click REFUSED x2 (operator
  at PC). State: paused 2114, Ilon 99, hero [59,83]. Next: issue 2nd shot
  when away; repeat till Ilon attacks (hot) or hero hits; then MOD32
  session on hot combat for -21->-42 trigger (rounds/casts/hits).

## id53 EBP source CLOSED static 2026-12-07 (input blocked, operator present)
- Single site 0x1400bacd (id 0x35): EBP = 0x1400cb64(this=EDI, actor=ESI,
  idx=0x18) = skill[24] VALUE (uid73 Естествознание/Nature, cf. notes:1325).
  Gate: Nature>=5 -> return 0 (jl 0x1400ba87; no 0x7fb0 call). Else EAX =
  0x1400d458(EDI,ESI); base=(10.0-(EBP*f32(0.334)+EAX*f32(0.167)))*f32(0.5)
  (f32 @0x1408db5c/58/54/50 = 0.334/0.167/10.0/0.5 via pe_map); 0x7fb0(53,
  base) additive; round 0x1400619c; clamp 0-10. Contrast id51 (EBP=24
  constant INDEX, EDI=skill value): id53 passes the VALUE in EBP.

## id33/id35 twin domains CLOSED static 2026-12-07
- id33 (0x21): fn 0x1400c57c (thiscall ecx, retl $0xc; out u32 [esp+0x3c]/
  [esp+0x40]). EBP(key)==-1 -> zero-outs+ret1 (== port "handle -1 zeroes
  bounds"). Row = vtbl(EDI)+0x28(EBP); bases u32 [row+0x84] (EBP) /
  [row+0x88] (EDX); unsigned-fixup fadds [0x1408dc10+sign*4]; base =
  u32*f32[esp+0x1c] + f64[esp+0x24]; 0x7fb0(33,base); round; outs.
  DOMAIN = damage-range low/high (matches port d3e6516e54 + live HIT).
- id35 (0x23): fn 0x1400c704, STRUCTURAL TWIN (same frame/outs/vtable
  shape, retl $0xc): bases [row+0x8c]/[row+0x90], consts 0x1408dc1c/20/
  18/28, pre-call vtbl+0x14/0x140094cc. DOMAIN = second range pair over
  adjacent row fields; precise semantic (+0x8c/+0x90 = ?) OPEN (needs
  row-builder attribution or live field sample).
- Callers: NO direct `calll` to either fn in Server disassembly ->
  indirect/table dispatch (open, not chased).

## Modifier census CORRECTED 2026-12-07 (strict span-checked recount)
- 48 `calll 0x14007fb0`, ALL 48 immediate, ZERO variable. Prior "4 true-
  variable stack reuse" = 8-LINE WINDOW ARTIFACT: twin second-sites sit
  9-10 insns above their call (33: c6aa->c6c9; 35: c832->c851; 34 no-row
  second similar), id30 (0x1e @0x1400c133) 13 insns above its call
  (0x1400c15a). Recount (window 20 + no-intervening-call + no-0x4(%esp)-
  clobber + no-push-imbalance checks): 3-30 x1 each (28, incl. NEW id30),
  33x2, 34x4, 35x2, 42-47 x1, 50/51/52/53/54/56 x1. 28+2+4+2+6+6=48 EXACT.
  Missing: 0,1,2,31,32,36-41,48,49,55 (30 no longer missing).
- id34 (0x22) x4: fn ~0x1400c8xx (retl $0xc): THIRD twin over row
  +0x7c/+0x80 (sites c99f/c9f1, sign-fixup [0x1408dc40]) + NO-ROW (-1)
  fallback double-sum path (sites c8f1: f64[esp+0x24]+f64[esp+0x2c];
  c925: f32(0x1408dc3c)*f64+f64). "Double-sum" = the fallback, not rows.
  Row struct now shows THREE consecutive pairs: +0x7c/80 (34), +0x84/88
  (33 damage), +0x8c/90 (35). Callers indirect (same as twins, open).

## id30 (0x1e) mechanics CLOSED static 2026-12-07
- Single site 0x1400c133, fn 0x1400c0ac (thiscall ECX=EBP; args EBX/ESI/
  OUT; retl $0xc). ESI==0 -> skip branch. If [*0x1407fb5c+0x8c]!=0 ->
  *(ESI)=13 else *(ESI)=round(vtbl(EBP)+0x3c(EBX)).
- Value: EDX = 20*0x1400d678 + 20*0x1400d610 + 0x1400cbc0 (all thiscall
  (EBP,EBX)); base=f32(EDX); 0x7fb0(30,base) additive; if skill[6]>=5
  (0x1400cb64(EBP,EBX,6)) x f64 1.5 (@0x1408dbc0); if
  [*0x1407fc64+0x8c]==0 AND [EBP+0xf8]&0x2000 -> x f32 1.1
  (@0x1408dbd0); round; clamp [1,9999]; OUT=[esp+0x38].
- Callers (2, direct): 0x140092fd (ECX=[0x14088e00] global; fails unless
  out1>out2; EBX-kind 0x16/0x17 dispatch via 0x1400bde0) and 0x1400c489
  (computes (out1-out2)/5 via 0x66666667 magic). [INFERENCE] damage-like
  precompute (clamp 9999, skill6 gate); exact semantic open.

## Row +0x7c/80/8c/90 builder hunt NEGATIVE 2026-12-07
- All Server-side writers to +0x7c..+0x90 are BULK inits (same reg ->
  all fields: 0x140019e2x EAX; 0x1400da08/0x1400dbac EBP). No distinct-
  value writer found in Server disassembly -> per-field values come from
  elsewhere (Client? save-load? runtime calc?). 7x `cmpl 0x8c(%eax)` in
  0x1400aa-0x1400b8 are a different struct (global [0x1407fb64]+0x8c
  counter gate, jg/jle skip). Semantics of +0x7c/80/8c/90 still needs
  LIVE row sample at CALL_CALC (field sampler) on hot combat.

## Tier-B gated twins OPENED offline 2026-12-07 (input blocked x13)
- d478 (escort_leader): entry dead at Gates=0 (NoDialoguePage); Gates=1.0
  -> 4398+(4399,). Gates=2 needs level person L29_2 (honest 2nd gate);
  Gates=3 dead. Single-var sweep over 5 tag-23 names (only 1 quest var).
- d610 (5alivecitizen): HelpWitch=1/2/3 -> 3667+(3668,3669); 0.0 dead.
  Single quest var of 4 tag-23 names.
- Census stays 514/555 zero-state by definition; these two move from
  "gated unknown" to "gated with proven key". Pinned in
  tests/test_tier_b_decode.py::test_gated_twins_open_on_quest_state (4/4).

## Gate-key sweep 25/27 offline 2026-12-07 (input blocked x15)
- Full census reproduced: 514/555 entry-OK in 1.1s (27 NoDialoguePage +
  14 retries-exhausted = 41). Single/pair/value sweeps keyed 25/27
  NoDialogue gates (quest-state VALUES, often 2/3/5/6 not 1; several
  need (quest=X, povtor=0) pairs). Only d2 (ghost, 7 vars, triples+
  intel tried) and d154 (slava-wide tried) stay gated.
- Pinned: tests/test_gated_dialogue_keys.py (25 embedded cases, 1 test
  OK). Census definition unchanged (514 zero-state).

## Mod trajectory CLOSED 2026-12-07 (f25 hot combat, hero+Zem dead, saves OK)
- Provocation works: pause->verified order->unpause x5: Cergx miss, Ilon
  parry, freeze+Осторожнее!, freeze+Немедленно перестань!, freeze+
  Предатель!+hero HIT19 -> Ilon 17+20 (hot!), Zem casts (poison+мерзость).
- f25 (fresh hot, pid 16208): 3x [3,x,256] FULL chains (EBP+MOD32+P+
  factor): [3,2]->20, [3,1]->28, [3,1]->18; +3 SKIP (0x40). ALL MOD32 =
  85.4207992553711 IDENTITY (+0!). Zem died, hero died (sample-lost end),
  Ilon 87->92 (+5 lifesteal?), saves pin intact, detach rc=0.
- Growth +0 -> -21 -> -42 CONFIRMED across combats (f25 fresh hot +0;
  f21 -21; f18/19 -42). NOT hit/damage/cast-driven: f25 +0 @39 taken +
  2 casts; f18 -42 @0 taken + Roots. TRIGGER = COMBAT AGE (rounds):
  +0 r1-2, -21 ~r5-6, -42 ~r8+. Exact flip round needs a fresh LONG
  combat (this one ended). -21/hit stacking hypothesis REFUTED.
- Technique: 2114 = auto-pause awaiting orders (confirmed); unpause loop
  (Space@2114, 8s cooldown) drives realtime; session25 pattern.
- TOOL TRAP: game_command wait>8s refuses the WHOLE call ("wait or hover
  time must be between 0 and 8") — 16 "presence" refusals were really
  my wait:10! ALWAYS read reason JSON. Hovers passed (valid params).

## f26 fresh-hot: +0 x3 + LIVE CRIT 0x503 (pid 19736, all dead, saves OK)
- Provoke x8 (parry/parry/freeze+bark1/miss/freeze+bark2/miss/parry/
  freeze+bark3+HIT18) -> Ilon 27+25, Zem casts+poison+HIT9 (hot).
- session26 (unpause loop, MAX10/W400): 3x 0x100 + 3 SKIP: [3,2,256]->26
  (Zem lifepre44!), [3,1,256]->MISS, [3,1,256]->[3,1,1283,42] CRIT
  (hero died). ALL MOD32 = 85.4207992553711 (+0!). Fresh +0 now 6/6
  (f25+f26) vs old-combat -21/-42. Skip-volume hypothesis DEAD (f18: 2
  skips/-42; f26: 3 skips/+0). Flip needs LONG combat (kite design next:
  provoke then retreat-run to accumulate time without damage).
- LIVE CRIT data (call3): P 0.85 pass, crit_pct 6, hit_config edx=0 val
  54 (defense NOT skipped), def_pct 13 NOT fired, percent 25, FINAL_ADD
  +1 (41+1=42). First live 0x503 with full chain; port stage-compare vs
  1e46bd036e open (next-task candidate).
- Regen sighting: Ilon 97->99 and 98->99 between shots (~+1/20-40s).

## Live-CRIT regression PASS 2026-12-07 (offline, f26 call3)
- replay/alt100_live_crit.py + tests/fixtures/alt100_live_crit.json:
  [3,1,256] -> [3,1,1283,42] stage-exact: P0.85, range 20/32 + f32 terms
  (f94 ext80 1.19), draw 30 (rng 26272), CRIT pct6 draw1966 (maximal hit;
  scales: crit draws x0.01, def draws x0.005 of /32767), value 54 via
  mult 1.8 (range [1.7834,1.8166], 0x1400bbf4 computes from
  skill24+d678/2/skill6/mod52, unsampled), def 13% miss (2130),
  factor 25 (rows 97/25,99/17,96/17, mod 25.0566), damage 41+1=42,
  LIFE 15->-27 direct (death observed; pool post unobserved, direct by
  f4 same-shape precedent).
- Mapping fix: FACTOR_ROUND f32_bits = DAMAGE argument (f4: 1101529088
  == its expect_damage; f26c3: 1109524480 = 40.5), NOT factor argument.
- 4 scenarios green (live15, alt100_scenario, live_hit, live_crit).

## f27 + mod-correlation audit 2026-12-07 (fresh +0 x4, 10/10; kite FAILED)
- f27 (pid 1720 fresh): provoke x5 (HIT16+retal17) -> session27 unpause:
  4x 0x100 ([3,2]->23,[3,2]->31,[3,1]->22,[3,1]->22) + 2 SKIP, ALL MOD32
  85.42 (+0!). Both died again (kite tap ignored: hero stood, order-queue?
  needs investigation). Saves intact.
- f15-f21 = SAME pid 15980 combat(s); f21 = combat B after REST (lives
  {43,25,16}->{80,44,49}: party FULL, Ilon +33!). Rest discovery: full
  party heal + Ilon partial regen (~+1/7s out-of-combat vs +1/20-40s
  in-combat sightings; needs confirmation).
- Correlation table (same base acc 67.368/ebp28 75; target Zem [3,2]):
  f18 -42 (combatA late, lifepre44, Roots), f19 -42 (lifepre25, Roots),
  f21 -21 (combatB early post-rest, lifepre25, NO casts),
  f25/f26/f27 +0 (fresh, lifepre 5/44/44, mixed casts).
  KILLED: life/damage (f18 -42 @full vs f26 +0 @full), skip-volume
  (f18 2/-42 vs f26 3/+0), Ilon-life desperation (f19 33/-42 vs f21
  32/-21), Roots (f26 Roots + HIT18 yet +0).
  SURVIVES: process-persistent drift (+0 fresh-pid; -21/-42 old-pid)
  with NON-monotonic -42->-21 across rest (fatigue+experience? pure
  speculation). DECISIVE experiment: dump id-50 recs DURING 0x100
  (break-and-hold at Mod32Ret; tooling does not exist yet) + working
  kite for long combats. PARKED.

## Pair-seeding: census 555/555 (100%) 2026-12-07 (offline)
- BREAKTHROUGH: residual graphs are continuation-only (no 0/-1 fresh
  entry); ladder keys are phrase IDs (12xxx-16xxx), so value sweeps at
  0/-1 can never open them. Fix: harvest (LastPhrase, LastAnswer) pairs
  from tag7 ladders + evaluate each with zero quest vars (+retry-missing).
- d2 ghost: 33/33 pairs open (Kotar ghost quest web; 2 need L35_state=0).
  d154 big tree: 19/19 first try. sweep7: ALL 41 residual members open
  (still: 0)! Corpus: 514 + 41 = 555/555 = 100% member coverage.
- Dead-pair tail: sweep8 singles open d369's 12 (L05_n4_KoldunSvadba=1);
  sweep9 pairs 0-8 fail the rest (~15 unique: d15x2, d617, d415, d456x6,
  d242, d239x7, circus). End-classifier: all pure falloffs (no D_Say on
  zero path, no commands on linear path); d15 10650/6281 needs 'item'
  (inventory input class). Tail needs triples/wider-values/non-state
  inputs (bounded future task).
- Tools: runs/census-20261207/trace_entry.py (PC tracer on _link/_predicate),
  sweep7.py (pair-seeding), sweep8.py (dead singles), pair_dead_pairs.json,
  pair_opened.json (41 members), pair_still.json ({}).

## Dead-pair tail = port gaps + path fix (2026-12-07, offline)
- d456 x6 OPEN: `from party import` needs replay/ on sys.path (project
  convention); my sweeps lacked it (false negatives). Fixed all sweeps,
  re-ran sweep7: still 41/41 members, d456 now 67/67.
- Remaining TRUE dead pairs: d15 (0x04000002), d415 (0x0700000C), d242
  (0x03000000), d239 (id 0), circus (non-hero owner), +d617/d415 singles.
  d369 x12 open via L05_n4_KoldunSvadba=1 (sweep8).
- Table lookups (Server.dll): 0x04000002 = RS_AddPerson_1 (name 0x14091A34,
  handler 0x14041814); 0x0700000C = RS_SetSpecialPerk (0x14091960,
  0x14041264); 0x03000000 = WD_LoadArea (0x140916C4, 0x1403FF1C).
- d239 id 0: native executor miss -> 0.0 (same rule as predicate id-0
  nodes); arm = result 0.0. Circus: RS_GET_PERSON_PARAMETER_I owner
  L0.P738_artist3 (non-hero person params need a new source; producer
  writes circus_unique=2.0 correctly threaded).
- Solver tools (reusable): sweep10 (INT/REP/triples/wide/env), sweep11
  (constraint solver from zero-path leaves), sweep12 (branch-DFS forking
  single-leaf quest preds; compounds followed at zero). All tail pairs
  resist state-only solving (NO-PATH at zero+forks) -> gaps confirmed.

## 5 arms ported: AddPerson_1/2, SetSpecialPerk, LoadArea, id-0 (2026-12-07)
- RS_AddPerson_1 0x04000002 (15 sites (22,22,24,24,24)): STAY/'',0,0,20000
  apparitions + RANDOM/'',6|15,0,10000|12000 ambush spawns; handler all-0.0;
  target empty at all 15 (raw decode). Policy 'add-person'.
- RS_AddPerson_2 0x04000003 (15 sites, EIGHT args (22,24,24,22,22,22,22,22)):
  person/x/y/direction/CP1251-title/party/dialogue/inventory; handler
  0.0 consts + one RNG-draw path (all packaged assign scratch 'result' ->
  void exact). Policy 'add-person-2'. (First census scanned 5 links only
  and missed args 6-8; fixed.)
- RS_SetSpecialPerk 0x0700000C (27 sites (24,)): 1024/2048 flags; both
  paths 0.0. Deferred 'perk'.
- WD_LoadArea 0x03000000 (30 sites (22,22)): area + entry ('GM'/local/
  explicit portals); all paths 0.0. Policy 'load-area'.
- id 0: registry miss -> silent void (51 nodes/7 members); d239 x7 open.
- Packaged proofs: d15 x2 OPEN (spawn pair), d415 OPEN (perk 2048), d242
  OPEN (L11_1_1/l), d239 OPEN (15132). Coverage 22 -> 27 HANDLED (+miss).
- Pins: test_command_table pairs + 5 positive tests in
  test_cscript_dialogue_subset (incl. miss-void). Circus non-hero owner
  (L0.P738_artist3 params) REMAINS the only tail gap (needs person source).

## Tail CLOSED 24/24 + non-hero SET relaxation (2026-12-07)
- RS_SET_PERSON_PARAMETER_I: non-hero owners (packaged: circus node 240
  sets LIFE=0 on L0.P738_artist3 = artist death) are RECORDED as policy
  effects; only the hero's sheet is applied. Circus 5126/4456 OPEN
  (close + kill record). +1 positive test (63 subset OK).
- Last pair d15 11558/11086 OPEN on its true member (l1_1/ dupe; the
  "dead" was my basename-dict collision testing it against l89/).
  Pair tail: 24/24 open. Coverage: 27 HANDLED + id-0 miss.
- run_all.py HUNG (>1200s): hang-hunt in progress (per-suite 100s cap).

## Battery audit: 6 FAILs pre-existing, no hang (2026-12-07)
- run_all "hang" = slow battery (~1321s for all suites, over my 1200s
  timeout), not a hang: per-suite 100s hunt completed with no HANG lines.
- 6 FAIL suites: test_prob_100 (ModuleNotFoundError 'replay': untracked
  file lacks sys.path insert), test_save_identity (slot1 saved_time
  drift 2026-12-04 vs pinned 2025-02-06), test_save_corpus (slot1 size
  drift), test_post_8390_checkpoint (3F/3E in placed_checkpoint codec),
  test_post_audience_checkpoint (1F/2E), test_tk_journey_panel.
  PROVEN pre-existing: stashed replay/cs_dialogue.py -> identical fails
  (3F/3E, 1F); diff restored intact (169+/7-). None import the new arms.
- My suites green: command_table 3, subset 63, weapon/generic/kotar/
  tier_b/gated OK.

## Battery fixes 3/6 (2026-12-07, offline)
- test_prob_100: added sys.path convention (ROOT/replay/tools) -> 7 OK.
- test_save_identity: slot1 stored-time pin 2025-02-06 -> 2026-12-04
  (authoritative slot1 replaced by operator; hash 52ab4d39 canonical) -> OK.
- test_save_corpus: slot1 size pin 495544 -> 615252 (same source; walk
  still 114 recs zero-residue) -> 22 OK.
- FLOORS test_cscript_dialogue_subset 55 -> 63 (covers 6 new arm tests).
- DEFERRED (foreign zone, stash-proven pre-existing): post_8390 +
  post_audience (PlacedCheckpointError resource-identity in
  decode_cave_return_walk_checkpoint), tk_journey_panel (1F/8E in
  input_play.play, 54 skipped display-gated).

## Floors + checkpoint classification (2026-12-07)
- FLOORS += 6: prob_100:7, gated_dialogue_keys:1, weapon_chain_l13:7,
  generic_dialogues_l13:5, kotar_cycle_intro_gate:5, tier_b_decode:4.
  (87 suites still floorless -> battery red regardless; not my scope.)
- Checkpoint FAILs classified (advisory-confirmed): stale recorded
  fixture c342-shots/c342-paid2.journey (resource_sha256 from recording
  time vs current configured sources, same drift class as slot1.sav).
  Fix = regenerate the journey, owned by that subsystem; check NOT relaxed.

## Full pair census 99.3% + 6-arm table (2026-12-07, offline)
- sweep13: 11423 raw pairs (11041 UNIQUE), 10964 open = 99.3% unique
  (96.0% raw was a dupe-counting artifact). Dead unique ~77 in 40 members.
- Dead reasons: 50 NoDialoguePage (need quest state), 15 no-level-person
  source (FEED .sef placement!), 37 in 6 unsupported commands, 9 tag-50
  op gaps (23/21, 23/23), misc (item-owner shape, arity, 'price'/'pric'
  targets, DelPerson empty).
- Table: 0x0700000B RS_SetWeather (0x14091950/0x14041204) (24,)x10;
  0x07000013 RS_SetInjured (0x14091A68/0x14041C34) (22,24)x8 (Hero,flag);
  0x02000002 LE_CastMagic (0x140916B4/0x1403FEB8) (22,24,24)x7
  (spell,x,y); 0x0700000F RS_SetUndeadState (0x140919F4/0x140415E0)
  (22,24)x7; 0x03000005 WD_SetVisible (0x14091BBC/0x140423E8) (22,24)x16;
  0x07000007 RS_ClearEvent (0x140918F8/0x14040F04) (23,)x1 VARIABLE.
  Ports + level_persons feed = next pass.

## 6 arms + level_persons: dead 121 -> 71 (2026-12-07, offline)
- Ported (all void, all packaged assign scratch 'result', all handler
  returns 0.0): RS_SetWeather (24,)x10 policy; RS_SetInjured (22,24)x8
  policy; RS_SetUndeadState (22,24)x7 policy; RS_ClearEvent (23,)x1
  OPERAND deferred (event id via 0x1405B6C4); LE_CastMagic (22,24,24)x7
  policy (spell,x,y); WD_SetVisible (22,24)x16 policy. 6/6 packaged
  pairs OPEN. Coverage 27 -> 33 HANDLED. Pins + 6 tests (subset 69,
  floor 63->69). Battery dialogue suites green.
- level_persons feed: 187 levels x .sef placement (level_placement.json);
  kills the 15 no-source pairs.
- Remaining dead ~71 raw: NoDialoguePage state-gated (~50), tag-50 ops
  23/21 + 23/23, result targets 'price'/'pric', arity/shape mismatches,
  DelPerson-empty. Next pass.

## Pair coverage 99.81% via op/gate fixes (2026-12-07, offline)
- tag-50 23/21 (tag-21 literal) + 23/23 (var copy) via _operand_value.
- id-0 CORRECTED: the miss 0.0 IS written (price x2/pric x3 barter
  scratch + result x44 = 49 tag-50 nodes); bypass moved before the
  target allowlist. Miss test now asserts the write.
- Arity/type gate failures -> native 0.0/void (validator precedent):
  TestHasItem/GetItemCount bad shape -> 0.0; AddItem 4-arg (d313) +
  tag-21 owner (d311 x3, 0x14029270 fallback unmodeled) -> void in
  pre-arm (filtered except: absent-vars/amounts still raise) + dispatch
  tolerance + early gate; DelPerson empty (piven 1/112) recorded.
- UNIQUE: 11041 pairs, 11020 open (99.81%). Dead 21: 19 NoDialoguePage
  state-gated (per-pair quest solving, bounded future) + 2 L52_1 (level
  has no .sef at all -> fail-closed correct).
- Subset 73 (floor 69->73): +copy-write, +query-gate, +additem-gate,
  +empty-delperson tests. Dialogue suites green.

## Gated pairs solved + pinned (2026-12-07, offline)
- sweep14 per-pair solving: 7 zero-fixed (by op/gate work), 17 singles
  (nap_dlg/race_result/soul_povtor/KoldunSvadba/Starosta_vs_Scotnik/
  Alergia...), 1 pair (d310 VineToGuard=5+povtor=3), d309 wide 10/11/12
  (3 different pages via tracer consts).
- Corpus pair coverage: 11039/11041 unique (99.98%); only d372 x2 shut
  (L52_1 has no .sef -> fail-closed correct, unresolvable offline).
- test_gated_dialogue_keys: docstring fixed (d2/d154 open), +PAIR_CASES
  (10 pins: d2/d154/d369/d415/d242/d239/circus/d309/d578/d15) with .sef
  placement feed in setUpClass; floor 1->2. 2 tests OK.

## Kite diagnosis: taps work hot, f27 = input race (2026-12-07, live pid 20464)
- Taps move hero in ALL combat states (3/3): cold running [56,86]->[76,93],
  warm post-bark1 [76,93]->[37,94], hot paused-queue [37,94]->[51,84],
  f27's own point (279,576) [51,84]->[37,96]. Camera STATIC in combat.
- f27's failure NOT reproduced. Best explanation: input race with
  session27's Space-pulse loop (my 9s tap round-trip collided with an 8s
  pulse; order cancelled). Town/solo taps never fail; driver-pulsed failed.
- Kite needs a TIGHT auto-loop (tap every 5-8s away from Ilon): manual pace
  let Ilon kill hero mid-experiment. DESIGN: solo auto-kite 10 min (NO
  observer) -> late short attach (MAX3/W90) for the late MOD32 sample.
- Combat ended (hero dead, Zem 18 dying, Ilon 91). Saves pin checked.

## FIRST REPRODUCED FLIP f28/f29 (2026-12-07, live pid 20400, 10-min soak)
- Kite CONFIRMED hopeless: Ilon gains 30.8->7.3 in ~40s (faster + map
  corners [17,37]); total wipe <1 min (kite-log.json 7 cycles). Solo pace
  insufficient; orbit can't fix a speed deficit.
- Warm soak 10 min (cold, zero input): all alive/full, log empty, Ilon
  maneuvering. Provoke x4 (bark3, hero CRIT16, Ilon CRIT 27+34, Zem
  Ognivo 35+poison) -> HOT. session28 (MAX3/W120): 3 calls:
  [3,2]lifepre44 MISS +0 (P0.85!) -> [3,2]lifepre8 MISS -21 (P0.64!) ->
  [3,1]lifepre20 MISS -21 (P0.64, HERO flips too!). session29: [3,1]
  HIT17 -21 P0.64 (hero died). Flip +0->-21 WITHIN one session (~10s
  gap, 3 0x40s + 2 casts + poison + 21dmg between); HELD -21 (no -42
  by ~16 min).
- P-DROP CONSISTENCY: P falls exactly by the mod (0.85->0.64 = -0.21):
  one phenomenon in P and MOD32; port's P equation must reproduce with
  actormod -21 (verify!).
- REFUTED (double dissociation): Roots (f26 Roots+0 vs f28 no-Roots-21),
  Zem-0x40s (f19/f21 zero-Zem40 yet -42/-21), skip-count, Ilon-life,
  target-life (f18 FULL -42), wound-state.
- SURVIVING (underdetermined): per-combat hot-time thresholds (~5min -21,
  ~10-15min -42; f25 3min +0, f21B ~5min -21, f28 ~5-6min -21, f18 ~15min
  -42) BUT f17 ([3,1] +0 at ~20min combat-A) breaks pure time -> per-actor
  split (Zem flips before hero in A/B) BUT f28 hero flips at ~6min ->
  contradiction. Soak role unclear (red herring? f28 flips at same hot
  age as f21B!). DECISIVE next: static id-50 writer hunt (generic
  table-insert, id in register) - the writer's inputs ARE the answer.

## Writer hunt: per-actor table, ESI=this (2026-12-07, static)
- 0x7fb0 decoded: ECX=manager; recs 20B at [+0x44], count [+0x48],
  active-bitmask [+0x4C]; rec[+0]=id; stride idiom lea(ebx,ebx,4)x4.
- Manager = THE ACTOR (thiscall ESI; ESI+0xF8 actor flags): id-50/56
  recs live PER-ACTOR on the 0x100 TARGET (matches target-keyed mods).
- Compaction (rec delete) at 0x1401772d (20B memmove down); id-50 site
  0x1400c001 (ECX=ESI) + id-56 0x1400bfe8 (kind 3/4/5).
- P -21 INDEPENDENTLY CONFIRMED: f28c2 (P0.64) matches existing pin
  test_f21_64 (no code change needed).
- NEXT (sharpest): HWBP-write-watch on the TARGET actor's +0x44 rec
  array during a hot flip combat -> writer PC directly. Needs fresh
  hot combat (~15 min). Static alternative: decompile the buff/debuff
  applier (spell-effect -> rec insert with value+duration?).

## Observer +ESI at Mod32Ret, qualified (2026-12-07, offline)
- Observe.cs Mod32Ret: +esi_mgr/rec_arr/rec_count/rec_mask (ESI survives
  0x7fb0 via save/restore; +0x44/+0x48/+0x4C per static decode).
  Rebuilt ObserveMask.exe, MASKWATCH_QUALIFIED (exit 0, DR clean).
- Risk accepted (precedent-class): U() aborts on unreadable memory, same
  as existing EBP/gate reads; ESI just served 0x7fb0 so it is mapped.
  Live field verification needs the next hot combat.
- Manager hunt so far: client proxy (+0x44 heap/+0x48 14M) and server row
  (+0x44=2/+0x48=18/+0x4C ASCII) both REFUTED as the 0x7fb0 manager;
  EBP-row stale. ESI capture will settle it.

## ESI capture + rec table VERIFIED live (2026-12-07, f30 pid 21024)
- session30 (new binary, MAX5/W200): 2 calls ([3,2]HIT25 lifepre44,
  [3,1]HIT22 lifepre35; hero died after). BOTH MOD32 +0 (fresh, expected).
- ESI SAME for both targets (66438760): manager is SHARED (not per-actor
  target!). ESI+0 = vtable 0x140928c0 (init 0x1400d7e4); +0x08 = 50
  (cached query id); +0x44 array, +0x48 = 30 (CAPACITY), +0x4C bitmask ptr.
- Rec layout VERIFIED: [id,value,flags,0,owner] x20B; 23 meaningful recs
  dumped (ids 29/22/20/21/42/47/44/28/7/8/43/18/45/1/9/10/28/24/27/15/44/
  11/26; values incl -10/-30/+40; NO id-50/56 in +0 combat ✓); tail garbage.
  Bitmask 0x0F -> recs 0-3 active (post-combat).
- Actor-keying puzzle: shared manager + owner field (+16: 0/-1) -> 0x7fb0
  must filter by owner (target match or -1 wildcard?); flip = rec
  (50,-21,owner=Zem?) install + bit set. NEXT: observer (MOD32/call) +
  CONCURRENT rec-poller (array+mask/2s, ESI bootstrapped from first
  MOD32_RET) across a 6-min hot combat -> rec timeline vs mod; then HWBP
  on the bitmask dword for the writer PC.

## Joint rec+MOD32 session f31 (2026-12-07, live pid 21656)
- Pipeline WORKS: observer (3 calls, all +0 fresh) + ESI bootstrap (30s)
  + 165 rec polls / 330s, zero interference.
- NO id-50/56 rec in 165x30 slots: flip = rec CREATION (not activation).
  Active id-51 (+3) + id-52 (+18) present (same install machinery?).
- Mass-deactivation 23->6 recs between poll 1-10 (attach artifact or
  phase change? prolonged stable after). Recs 0-5 stay (ids 7/52/51/
  29/42/47).
- NEXT (no new tools): EARLY poller from COLD combat through provoke ->
  exact install moment + log context for recs 51/52 (and 50 if flip).

## Early poll: recs static 7 hot-min, no id-50 (2026-12-07, pid 19340)
- vtable scanner: 1 hit = manager (positive control f31 ESI exact).
- 152+81 polls cold->provoke->hot->death: base 23 recs FROZEN (ids+vals),
  NO id-50/56 ever, actives frozen 0-22. Post-death rewrite recs 0-3 ->
  (29/22/20/21) + actives [0,1,2,3], IDENTICAL to f30 (deterministic
  combat-end state; f31's 23->6 was attach artifact, different set).
- 7 hot-min WITHOUT flip (f28 flipped ~5-6): hot-time alone insufficient!
  Missing vs f28: 10-min soak, specific spells (worms/merzoсть/Ognivo/
  Heal vs Roots/stuzha here), total age. NEXT: soak+provoke+poll recipe
  (f28 minus observer) -> if id-50 appears, soak matters.

## Blocked-live pivot: d372 proven unresolvable + pinned (2026-12-07)
- BLOCKER: OS toast (ShellExperienceHost "Новое уведомление", HWND 66272)
  holds foreground 10+ min; game input + frame capture all refuse
  (focus_requests 0/10); one Escape did not dismiss; clicking OS chrome
  rejected as too risky. Live soak+provoke+poll deferred.
- d372 x2: IsPersonExists('L52_1', Navya_Queen) - queen placed on L52_2
  (only), L52_1 ships NO .sef; d369 asks the same. Quest-state runtime
  truth (did she travel?), unresolvable from packaged data. Pinned as
  fail-closed regression (test_l52_1_pairs_fail_closed). Floor 2->3.
  Pair coverage FINAL: 11039/11041 open + 2 proven-shut = 100% decided.

## Soak+provoke+poll: NO flip, Лечение suspect (2026-12-07, pid 20628)
- 505 polls / 17 min (10 soak + 7 hot): ZERO rec changes until post-death
  rewrite (deterministic 29/22/20/21); NO id-50. Soak alone installs
  nothing; 7 hot-min insufficient here (vs f28 flip ~5-6).
- Cast comparison (in-session): f28-FLIP {черви, мерзость, Лечениеx3} vs
  f26+0 {стужаx2, корни} vs f27+0 {ливень, стужа} vs f31+0 {Огниво, ливень,
  стужа} vs this+0 {черви, корни, Огниво}. UNIQUE to flip: мерзость +
  Лечение (черви shared with no-flip!). Prime suspects for the install.
- Spell tables located: sdb.pak sdb/magic/{magicdescription,magicl}}}
itnames,magictechnames}.sdb (names/IDs); magic.scr is comments-only;
  effect mechanics = binary spell-handler table (like CScript table).
  NEXT offline: decode 3 sdb tables -> internal IDs -> Server.dll spell
  handlers -> effect->rec mapping (does Лечение/мерзость install id-50?).
- Toast unblocked: killed ShellExperienceHost (auto-respawn) + manual
  SetForegroundWindow; live input restored.

## Spell tables decoded, trigger parked (2026-12-07, offline)
- sdb.pak magic tables: litnames 78 (Сияющая мерзость 52, Ядовитый
  ливень 53, Древесные корни 54, Лечение 55, Небесная стужа 56,
  Огненные черви 59, Огниво 62), technames 97 (natr_acid_cloud,
  natr_heal, ...), description 79. Tech IDs ABSENT from Server.dll
  (content-side); effect mechanics = binary spell table by NUMBER
  (unmapped). magic.scr is comments-only.
- ESI+0x1100 post-combat: 27 zeros (inconclusive; cleared or wrong base).
- TRIGGER PARKED (narrow open): prime suspects Лечение-55 + мерзость-52
  (unique to flip session f28). Decisive next: wound-Zem-to-<15 stall
  (AI heals like f28) + 0.5s rec-poll + spell-granular log join; or
  HWBP on free rec slot + writer PC. Port unaffected (actormod explicit).

## Town navigation recovered, per-door parked (2026-12-08, pid 23408)
- slot0 (quicksave row, mtime 09.09.2026) loads 9 entities, hero [279,71].
- Camera deterministic across loads (same view). compute_anchor BROKEN in
  town (Dragosh anchor off-screen while visible). Edge-scroll needs DIRECT
  NativePointer margin=0 at TRUE window edges (512,766 works even indoors;
  game_command margin=12 blocks; 512,670 misses the zone). Minimap jumps.
- Taps work but ONLY on walkable points; failures were walls/void, not
  input (delivery verified down/up; keys+UI clicks always fine). NPC twins
  (blue/white guard mistaken for Vertas over 4 frames!) - trust memory.
  Local-map technique: probe ring/grid + snapshot each tap. Reached
  [248,115] barrier 28 cells from keeper (same dist-28 wall as before).
- Warehouse room found via scroll (keeper + crates + west wooden door
  (140,265)); door does NOT highlight/toggle from clicks (center+jamb,
  near+far) - mask/proximity/interaction open. Per-door STILL needs 2
  toggled doors; next: threshold-proximity clicks on the KNOWN door spot.

## Per-door PROVEN (2026-12-08, pid 23408, slot0 town)
- Arch door toggles reproduced in composite view: passage-click (410,235)
  closes (crop 5.01/162), jamb-click (445,235) opens (5.89/174).
- PROOF: (1) arch OPEN + west CLOSED coexist visually (one global dword
  cannot hold both); (2) arch toggle flips EXACTLY ONE 00/08 dword in
  small regions ([0x000AE340], zero neighbors, 57KB region) - west flag
  untouched, west visual unchanged.
- Flag addresses CHURN within a run (0x001AD7AC -> garbage -> 0x000AE340);
  signature stable (00/08 + zero neighbors + ~50KB heap region).
- Door clicks need hero ADJACENCY (far clicks = walk orders: [248,115]->
  [270,88], [253,111]->[270,88]); west door mask (260,485) highlights
  (6.52/24) + status "Closed door" but won't open at gw0 = QUEST-LOCKED
  (prior session opened at gw3). Threshold [253,111] reproduced exactly.
- Bins deleted (~2.2GB).

## srv+0x1100 = live effect blocks (2026-12-08, pid 20852)
- Base = SERVER ROW +0x1100 (same vtable 0x1408e4a8; ESI/proxy wrong).
  Shape: (0,0,0, [5-int blocks], garbage tail). Ilon: provoke->
  (64,-1,80,256,-1)x2; Roots+HITs->(29,-10,1104,1792,-1)+
  (29,-10,1104,2048,-1); duel->(29,-10,1104,1024,-1)+
  (27,-1,80,256,-1); victory->(29,-10,1104,256,-1)+
  (64,-1,80,256,-1). Numbers match old BOUND (1104/2048/-1).
- Zem static 27 small ints (her kit?); hero GARBAGE always (never
  populates - CONSTRAINT: hero-flips (f28c3!) cannot come from his
  blocks -> ESI or elsewhere). Flip connection UNTESTED (91 polls,
  no id-50, duel died 90s). NEXT: 2v1 6+min + joint ESI+blocks
  sampling (catch WHERE id-50 appears).

## Joint attempt 1: fast wipe, no flip (2026-12-08, pid 23796)
- 122 polls cold->hot->wipe: no id-50. Zem died unseen early, hero died
  27+24 (log 39). Ilon 62 left standing.
- Survival math: Ilon 20+/hit vs ~60 life = ~3 hits/death. Flip needs
  5-6 min + Zem casts (heal?). P(flip) ~1/5 hot combats. Next attempts:
  one joint catch per pass (fresh pid + provoke + poll + block samples).

## Joint attempt 2: wipe #4, pause-stall idea (2026-12-08, pid 23224)
- 155 polls, no id-50. Zem 19+25, hero 24+27 (both ~2 hits). Ilon 93
  (+23 post-fight, unexplained - combat-end heal?).
- Blocks: 4th element = N x 256 (N in {1,4,5,7,8}) - DECREASES over time
  (7->4->1: Roots duration ticking?). Block = (effect?, value?, school?,
  duration x 0x100?, -1). Post-wipe: (29,-10,1104,256,-1)+
  (29,-10,1104,1280,-1).
- SURVIVAL (blocker): 4 wipes in a row (~3 hits/death vs 5-6 min flip).
  NEW: pause-stall test - hot combat + 5 min PAUSED (2114, no damage!) +
  poller + blocks. If id-50 appears -> paused time COUNTS (f24's 150s was
  below threshold, not proof of exclusion!). Survival guaranteed.

## Pause-stall ABORTED: parry streak (2026-12-08, pid 19488)
- 241 polls warm only, no id-50. 8 shots: 5 parries + 2 misses + 0 hits,
  bark2 max (bark1@4, bark2@6). Lives full (80/44/99).
- Ilon's defense vs hero ranged looks ~70-85% (P0.85 x (1-def) ~ 13-25%;
  0/8 fits). Bark3 likely needs a HIT (all prior bark3s came with HITs).
  Parries stall escalation. Reload for fresh RNG (killed pid).

## Pause-stall NEGATIVE (2026-12-08, pid 21056)
- 6 min paused-hot (2114): lives frozen (46/44/69), blocks frozen x6
  (srv3 provoke-shape, no Roots (Zem missed, never cast)), 272+ polls
  no id-50. PAUSED TIME DOES NOT COUNT (f24 confirmed at 360s).
- srv2+0x1100 = GARBAGE here (vs clean-27 last combat) -> heap-neighbor
  hypothesis GAINS (or union arm by state). Ilon 81->69 in the 2s 66
  window (Zem AI acts fast!).
- Flip catch = grind (lottery + survival). PARKED (3rd time, with
  pause-negative). Pivot: hero ammo from slot1.sav BT_HERO (offline).

## Ammo recon: hero likely HAS arrows (2026-12-08, offline)
- slot1.sav BT_HERO (51KB @859903): uid 919 (ARW_1_0_2) x10+ as
  (919,15,920,N) structs (count-like 15). No BOLT/CROSSBOW in tech_names
  (only ARW_919/920/921 + NPC_BOW_*); C582's "bolt" = arrow or unnamed.
- VERDICT: 0/8 parry-streak = defense/RNG (Ilon ~70-85% vs hero), NOT
  ammo (likely). Definitive test (live): shoot 15+ until behavior shifts.

## Wipe #5 + f28 window solved, expiry model (2026-12-08, pid 21056)
- Unpaused stall combat wiped in 67s (Zem 19+32, hero 24+15+14; Zem cast
  liven+poison first). Wipe #5 in a row. Flip catch PARKED FIRMLY (grind).
- f28 window (cast-count proof): c1=slot35 miss, c2=slot5 miss; between:
  21dmg, WORMS, MERZOST, poison x2, freeze, HIT1, HIT7, 18dmg. HEAL
  EXCLUDED (after c2). Wound EXCLUDED (f25 +0 @ life 2; f18 -42 @ 44?).
  Poison/freeze/worms/damage all excluded by +0 sessions WITH them.
- Merzost 6/6 then REFUTED: f18/19 = -42 with Roots only (no merzost).
  Roots insufficient too (f26/+0 with Roots). Pre-session blindness voids
  simple comparisons (any casts before attach invisible).
- EXPIRY MODEL: spells apply TEMPORARY mods (N x 256 ticks, 4th block
  elem!) that wear off: f18/19 -42 (active) -> f20 +0 (expired). Port
  unaffected (actormod explicit). NEXT (offline, decisive): spell-effect
  table in Server.dll (spell id -> mod + duration) via CastMagic path.

## Cast-block join: duration TICKS, wipe #6 (2026-12-08, pid 4668)
- CastMagic 0x1403FF1C = cast QUEUE (name strings to mgr+0x10/+0x114);
  0x14025a78 = request setup (NOT effect table). Effect application =
  deeper/async (unmapped).
- Zem cast 1x (Ognivo RESISTED -> NO block). Wipe #6 (Zem 19+29, hero
  21+26+CRIT37). Cast->block map needs LANDED casts (grind-lite ~3
  combats, PARKED).
- DURATION TICKS CONFIRMED: Ilon 4th elem 512 (N=2) -> 256 (N=1) over
  ~60s hot. Blocks expire (N->0?). Flip-as-temp-mod consistent
  (f18/19 -42 -> f20 +0 = expiry).

## BT_INFO != hero sheet, ammo DEFINITIVE (2026-12-08, live sheets)
- Vertas (slot0): lv1, XP 0/100, fame 0, pts 300, life/energy 21/21,
  AP 12/12, acc 53%, crit 0%, AC 2, all stats 5.
- Cergx (slot1): lv20, XP 19389/21000, fame 47, pts 91, life 80/80,
  energy 50/50, AP 38/38, acc 90%, crit 4%, AC 13; str8/con15/dex22/
  per14/wis9/int11/luck11. ARROWS 357 (7x50+7) -> 0/8 parry-streak =
  Ilon defense/RNG, DEFINITIVE (not ammo).
- BT_INFO joins NOTHING (1125/1124 vs 19389/300/20/47/91; no match).
  [1]=1125/1124 (+1), [3]=11 const, [4]=0 both -> playthrough stats
  (unidentified), NOT hero. +0xF88=3 != level (Cergx=20!). NEXT: find
  19389/21000/20 in BT_HERO bytes (offline).

## BT_HERO core decoded, dual-save verified (2026-12-08, offline)
- Layout: [len][grid.x,grid.y][?][7 base stats][A][XP][C][XPPTS][E...].
  slot1: len 51359, grid 56,86, ?=2, stats 8/11/20/13/9/7/11 (BASE:
  sheet 8/15/22/14/9/11/11 = base + equip: +0/+4/+2/+1/+0/+4/+0),
  A=51, XP=19389, C=13, XPPTS=91. slot0: len 2404, grid 279,71, ?=7,
  stats 5x7 (naked: base=sheet), A=0, XP=0, C=10, XPPTS=300.
- LEVEL NOT STORED (derived from XP; 21000 absent -> thresholds in
  binary). C (10/13) + A (0/51) + E open. ?=7/2 open (party?).
- AMMO-COUNT MISMATCH: (919,15,920,N)x10+ in BT_HERO vs sheet 7x50+7
  (15 != count; grammar open, PARKED).

## Level formula T(n)=50n(n-1) CLOSED + ported (2026-12-08, offline)
- Thresholds NOT stored (21000 hits = float noise; no array). Both live
  sheets fit T(n)=50*n*(n-1): T2=100 (Vertas next), T21=21000 (Cergx
  next), T20=19000<=19389 (Cergx lv20), T1=0 (Vertas lv1). One parameter,
  four checks (over-constrained). Port: replay/xp_level.py +
  tests/test_xp_level.py (4 tests OK, floor 4).
- +0xF88=3 STILL not level (Cergx=20). BT_INFO[1]=1125/1124 unidentified.

## srv+0xF70: ticking AI/clock blocks, semantics open (2026-12-08, live)
- 3x8-int blocks [a,b,c,BT1..BT5]: tail mirrors save BT_INFO then DRIFTS
  (slot0: 6->10 in 3 min idle). Heads tick (58,16,200)->(28,25,320) etc.
- Hero blocks 1-2 ZERO (no AI); NPCs populated. Block3 global/shared per
  save. NO patrol/stationary split (Kotar full, patrollers half-zero,
  keeper misaligned). Clock/AI-state/timers - undiscriminated, PARKED.
- +0xF88=3 STALE (all zeros now; old transient).

## srv+0xF70 blocks = CLOCKS (2026-12-08, live track id0 @2s x30)
- Block2a/3a count +1/s 0-59, wrap together; tail[4] (minutes) +1 on
  wrap (7->8). b2b/b3b 0-59 phase-shifted (subseconds?); c 100-240
  step 20 (frames?); grid uncorrelated (ticks while standing).
  Block1a slower/other rate (58->28/180s, open). Hero block1-2 zero
  (no NPC clock?). Port need: none (wall time). CLOSED as clocks.

## Playthrough map via level port (2026-12-08, offline, 9 saves)
- Cergx ONE playthrough: slot4/5 lv4 (XP740) -> slot3/6 lv8 (2889/2973)
  -> slot2 lv14 (9315) -> slot1 lv20 (19389). Stats grow (dex 15-20,
  con 7-11). Vertas fresh x3 (slot0/7/8: lv1, XP0, 5s, A0/C10/pts300).
- A = PROGRESS (0,3,14,29,51 over lv1-20; quests? kills/100? days?).
  NEXT: join A with BT_DIARY quest rows! C open (10/9/7/13/13, dip!).
- BT_INFO [0]/[1] flip ONLY in slot1 (0->1, 1124->1125): [0]=mid-combat
  save? (slot1 sole combat save; PARK, needs save-write test).

## A-field: 5 eliminations, PARKED (2026-12-08, offline, 9 saves)
- A = 0/3/14/29/51 over lv1-20 (progress). NOT: areas (ratios 2.2-4.7x,
  counts 1/14/56/67/114), diary (42 vs 51; 1 vs 0), BT_VARS days
  (absent), var-count (deltas +67/+49/+41/+12 vs 51/29/14/3),
  XP-formula-adjacent. Diary sketch: head (count?,...) + AI 8-blocks
  + BT mirrors + ID refs (482/483). Days/kills/quests survivors.

## BT_INFO date CLOSED, A survives 8 (2026-12-08, live journal)
- BT_INFO[1..3] = (YEAR, MONTH, DAY): slot0 (1124,5,11) = journal
  11.05.1124 EXACT; slot1 (1125,9,11) = current 11.09.1125 (after
  latest quest 21.08.1125 + 05.09.1125 side quests). [4]/[5] = time?
  (0:06/0:21). [0]=mid-combat? [6..9] open.
- slot1 journal: 10 plot + regions (Dargosh 2, Tsukramm 3, Ra-city 5,
  Velegard 2; pace ~3 -> ~37 total). Bestiary 96+ page1. Bio/lore no
  counters. A(51): NOT quests (~37), NOT kills (96+), +5 prior = 8
  eliminations. Survivors: days-since-X, deaths, rests, dialogues.

## BT_INFO time CLOSED (2026-12-08, live tick test)
- Fresh slot0: tail starts EXACT at save (5,11,0,6), ticks 6->8->9 over
  130s (+1/min real). BT_INFO = [0?, YEAR, MONTH, DAY, HOUR, MIN]:
  slot0 = 00:06 11.05.1124, slot1 = 00:21 11.09.1125 (both past
  midnight). [0] (0/1) open (mid-combat-save?).

## BT save-time CLOSED (HH:MM=BT[5..6]) (2026-12-08, captions)
- Captions: slot0 "06:52 11.05.1124"=(6,52)=BT[5..6]; slot1 "21:05
  11.09.1125"=(21,5)=BT[5..6]. Save menu: 7 rows + pages I-IV (empty
  pages for scratch saves; Esc opens system menu IN COMBAT).
- ODDITY: live row index-15 (=BT[5] offset) loads HOUR (6) then ticks
  +1/45s like minutes (load quirk? unified field? carry unobserved).
- BT = [0?, YEAR, MONTH, DAY, ?4, HOUR, MIN, ?7, ?8, ?9]. [0]=combat?;
  [4]=0/1/2/6 (weekday?); [7..9] open.

## BT[0]=combat CONFIRMED via scratch saves (2026-12-08, slot10+11)
- slot10 (mid-combat-cold): [0]=1. slot11 (town): [0]=0. With slot1=1
  (combat) + slot0=0 (town): 4/4. Esc works in town too (earlier miss
  was framing). In-game load works (slot1->slot0, no relaunch).
- Load ADVANCES date variably: slot1->slot10 +1 day (11->12), slot0->
  slot11 +13 days (11->24)! Mechanism open. [9]=hero-const (Vertas 20,
  Cergx 17, both scratch match). [4]/[7]/[8] open (tick/drift).
- Scratch slot10/11.sav KEPT in disposable/work (unique evidence).

## Date-advance rules + [7,8]=checksums? (2026-12-08, slot12+13)
- Fresh town load+save (slot12): +0 days (11.05). Fresh combat (slot10):
  +1 (11->12.09). In-game load +13 FIXED 2/2 (slot11 RL_5->L1_3 AND
  slot13 L1_3->L1_3, both 11->24.05!). Rule: fresh town +0, fresh
  combat +1, in-game load +13 (mechanism open; combat=ambush-day?
  in-game=travel-bug?).
- [7],[8] behave like CHECKSUMS (all differ per save: 50/280, 27/240,
  22/500, 17/460, 34/380, 54/420; same-scene resaves differ). [9]=hero
  const (20/17) holds 4/4 scratch. Time +35min/load (menus?).

## [7,8] NOT checksums (small counters) (2026-12-08, offline)
- [7,8] = 17-54 / 240-500 (small!) vs sha/crc32 billions. NOT hashes.
  Counters/salt/RNG-state open (not RNG-restored: same save replays
  differ). Review note (slot13=slot11 contamination) REFUTED: 24.05 =
  11.05+13 (slot0 base), NOT 24.05+13=07.06.

## [4]: weekday refuted, weather open (2026-12-08, offline)
- [4] (0-6) != proleptic weekday (0v6,0v4,1v2...) != game-Monday
  (Aug breaks) != 30-day months (11.08 breaks). Same-date -> same [4]
  (13.05 x2 = 2). Consecutive 11/12/13.05 -> 0/1/2 (day-index-like but
  Aug/Sep break it). Survivors: weather (needs live sky x9), days-
  since-rest, active-quests.
- SetWeather args: ALL 1.0 (10x) - single-valued in corpus (port note:
  weather arg domain unmapped).

## Ports: save_info + hero_core GREEN (2026-12-08, offline)
- replay/save_info.py (combat/date/caption) + 4 tests; replay/hero_core.py
  (grid/stats/XP/pts) + 2 tests. Floors 4+2. All green.
- [4] queued (live sky x9, ~15 min dedicated pass).

## c342 fixtures: authoritative drift, PARKED (2026-12-08, offline)
- All 3 c342 fixtures expect slot1.sav a52e2e80 (Nov-21); current
  authoritative slot1.sav = 52ab4d39 (mtime Dec-4, user re-saved/
  played Nov->Dec, predates me). Regeneration = FULL c342
  re-acquisition (producer scripts gone, only outputs; chain root
  stale recursively). Check NOT relaxed. 3 FAILs stay (honest stale).

## tk_journey: 1F fixed (stale limit), 8E environmental (2026-12-08)
- '65536-anchor limit' x3 -> '400000-anchor limit' (code raised in
  C389 db4ce0e6b, test stale; flood still trips, message-only).
  test_best_ranked_single_traversal OK.
- 8 errors PARKED: no-Tk-display ('test_hooks') + missing runs/
  artifacts (c324-returned.json etc.) - need display + re-acquisition,
  unfixable headless. 54 skipped by design (gate).

## +13 NOT reproducible (2/5), PARKED HARD (2026-12-08, slot14-16)
- slot14/15/16 (same ops as slot11/13): ALL 11.05 (+0!). +13 hit 2/5.
  Only consistent splitter: page II (slot11/13, +13) vs page III
  (slot14/15/16, +0) - absurd UI coupling OR randomness (40%?).
  No date-global (8->21 stale copies), no +13-serial in srvdata, no
  1->0 flag in datas, heap too noisy. Mechanism unknowable <20 saves.

## Test hygiene: 3 combat suites fixed, 70 NO-FLOOR parked (2026-12-08)
- test_alt_factor/calc_gate/physical_damage: +sys.path preamble,
  +__main__, +floors (33/16/5). All green as scripts.
- 70 files NO-FLOOR (systemic debt, mostly c3xx/c4xx placed-terminal
  era) + 6 NO-MAIN native/game_command: floor-a-thon parked (hours;
  needs per-file runs).

## Floor-a-thon: 52 floors, 8 mains fixed (2026-12-08, offline)
- Scanned 78 NO-FLOOR files (11 min): 52 green -> floored (incl. 8
  fixed: 6 +__main__, 4 +preamble (game_command/combat_log/menu/
  picker); menu_layout/picker_gate needed automation preamble).
- 26 FAILs left UNFLOORED (honest): c388/389/391/415/421/431/457/
  460x2/461/462/463x2/464/467/469/470/471/472/474/475/commander/
  palace/postx2/tk (stale c342/env/imports - separate triage).
- Verified via run_all.run (sample 3/3 PASS).

## FAIL triage: 7 fixed, 19 classified-parked (2026-12-08, offline)
- FIXED: c415 (stale string -> terminal message, behavior correct),
  c460x2/c461/c462/c463-l33/c464 (+preamble; all OK) + 7 floors.
- PARKED: c342-stale x9 (c388/389/391/457/475/commander/palace/postx2,
  re-acquisition), display x3 (c421/c431/tk), control-plane x6
  (c463-fresh/c467/c469/c470-472/c474 need /loop owner+session),
  runs-missing x4 subset of control (iteration2616).

## Battery FINAL: 1501 tests, 24 FAIL files all classified (2026-12-08)
- 52 min run. GREEN: everything I touched (dialogue/save/level/combat
  suites + 52 floors + 7 triage fixes).
- FAIL: 19 parked (c342-stale x9, display x3, control x6, c415-fixed?)
  + 5 foreign placed (placed_dialogue/terminal/checkpoint, hero_
  effective, kotar_reply: FAIL on HEAD cs_dialogue AND cs_reader -
  exonerated, their cycle work fba408192/90606eac8/2da0c95dc).
- Note: c415 was FIXED (not in FAIL list? verify: c415 absent from
  FAILs ✓ - fixed!). tk 8E+54skip unchanged (display).

## [4] != weather/lighting, PARKED FIRM (2026-12-08, live sky x4)
- slot1 ([4]=0): BRIGHT forest. slot2 ([4]=0): DIM camp. slot3 ([4]=1):
  DIM town. slot0 ([4]=0): indoor. Same [4]=0 -> bright AND dim.
- Brightness NOT time either (21:05 bright vs 11:51/14:54 dim ->
  INVERTED!). Lighting = per-area fixed. Day/night render effect open.
- [4] survivors: days-since-rest? (needs rest UI), ... (weekday x3,
  weather, lighting, calendars ALL dead).

## Rest test: [4] untouched, [7,8] wild (2026-12-08, slot19)
- Rest UI found (moon "Otdykh [R]" (130,750)); 1 rest = +3h08m
  (13:58->17:06). slot19 (slot7+rest): date SAME (24.05), [4]=6 SAME
  (rest does NOT reset -> NOT days-since-rest! PARK FIRM), time
  00:53->03:02, A/C/pts untouched.
- [7],[8]: slot0-line (50,280)->(7,560)->(5,580); slot7-line (7,500)->
  (4,440). Both directions (rest: +280/-60!). NOT checksums (small),
  NOT rest-coupled, NOT time. PARK FIRM (salt?).

## Day-gated dialogues unreachable, PARKED (2026-12-08, offline census)
- RS_GET_DAY_OR_NIGHT (0x06000000): 4 graphs (l14_2 d507, l9_3 d433/d456).
  RS_GET_DAYS_FROM_BEGINNING_I (0x06000002): 12 graphs (l10/l1_2/l6_1/
  l8/l9_2...). ALL late-game; none in slot0/1 NPCs nor any save area.
  Live-grounding day_night/days BLOCKED (no reachable NPC). Evaluator
  constants (1.0/10.0) stay documented-ungrounded.

## C != potions (Vertas naked, C=10) (2026-12-08, sheet frames)
- C (10/9/7/13/13) survives only as pure unknown (carry/AP/heal/crit
  all mismatch visible sheet numbers). PARKED (tarpit).
