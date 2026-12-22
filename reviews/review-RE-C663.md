# RE-C663 r1 review — close PARTIAL at revision 1, boundary (d)

DISPOSITION: close-partial

Verdict: **PARTIAL boundary (d) is sound as narrowed below.
RE-C663 closes PARTIAL at revision 1 with one counted start
(2980 partial; five interval starts and nine ceiling starts
surrendered at this early bound-park review; review was due
after 2985).** The frozen census rule selected
tg_exit_L1_2_3.scr (asset30) first: pre-fix endpoint (438,1210)
cell (36,134) 0 active px, `feet_entry: false`, CG_dvuhet
13 cells bbox [34,129,37,133] overlapping 12 mask cells,
reachable active closed=0/open=7 (`runs/re-2980/census.json`
screening + `preregistration.json`, frozen before load;
bound controls asset57/42/39/51/49 verified `feet_entry:
true` in the same fresh census). One native session passed
its own gate+hit exact, reproduced the trigger_11 arrival
(309,51) under an owned sampler continuous through every
priced leg, and every leg no-fired: hover, the closed-phase
feet control (hero stopped at the CG south-east corner
(448,1202) cell (37,133)), the representative click, both
delivery-verified door-area clicks (open_at (416,1093),
SDSC (407,1085)) and both unconditional feet clicks — hero
never left (448,1202) after the control leg, no transition,
no clear door-state change in immediate frames. No port
change; the asset30 edge keeps its prior behavior
(exit-select remains the verified route). Successor
**RE-C664** takes the next remaining screened L1_2
pedestrian divergence (asset36 first, the C663 plan's named
fallback). No successor execution in this dispatch.

## Independently checked (2980)

- Selection discriminates: the unchanged port endpoint
  (438,1210) cell (36,134) holds 0 active px with
  `feet_entry: false` (`census.json` selected_detail
  port_plan, `preregistration.json` port_pre_fix) through the
  actual consumers (`travel.native_trigger_domain` /
  `native_trigger_point` / `entry_point`, `walk_exit_plan`),
  while the decoded open layer frees 7 reachable active
  cells. A stale census read cannot fit the native stop:
  the hero walked (439,1209)->(448,1202) cell (37,133) — the
  CG_dvuhet south-east corner cell — and stopped there for
  every later northward target (`drive14.jsonl`
  feetclosed_watch onward, key76 throughout), exactly the
  decoded footprint edge, not the census stand.
- Gate+hit exact: `analysis.json`/evidence gate hero
  (3354,643)/(279,71), hit id22 exact; T11 arrival (309,51)
  pos (3714,463) in `drive14.jsonl`. Sampler owned in-driver
  through ALL legs: 2271 rows, 573.1 s span,
  `gaps_over_1s: []`, `skipped: []`, `asserts_failed: []`,
  no driver exception (`analysis.json` sampler/outcome;
  `arrival_rows: 0` retained — correctly, no arrival
  occurred). This closes the C662 `feet2_skipped` defect:
  both feet clicks were unconditional in-driver legs.
- Decode through the existing consumers (evidence
  occupancy_decode, census selected_detail): CG_dvuhet
  13 cells bbox [34,129,37,133], 12 mask overlap;
  door_dvuhet SEF0, open trigger L1_2_T28_to_open_dvuhet,
  open_at TDSC (416,1093), close_at (380,1083), SDSC static_0
  (407,1085). Binding controls pass: feet-goal cell (37,131)
  blocked closed / free open; census stand (438,1210) cell
  (36,134) free closed; reachable active closed=0/open=7.
  Mask bbox [418,1167,459,1202], 760 active px,
  representative (418,1167); destination entry
  L1_2_3_e_L1_2 (37,34) anchor (450,310).
- Rivals at enforced stands (`drive14.jsonl`): initial stand
  asserted d=1 at (439,1209); hover over the representative
  point >=6 s (screen pt (343,356) delivered) — no fire
  (cursor-only refuted). ONE closed-phase feet control from
  the asserted stand: hero walked to (448,1202), no entry —
  the CG-closed separation before any rep/door-area click.
  Rep click (343,356): no transition, hero unmoved. Door
  click #1 at open_at (416,1093), delivered pt (341,282):
  no transition in a 20 s watch, click-crop diff 0.097,
  message diff 0.0. Feet click #1 unconditional (375,372):
  delivered, no entry. Door click #2 at SDSC (407,1085),
  delivered pt (332,274): no transition in 20 s, click-crop
  diff 0.0. Feet click #2 unconditional: delivered, no
  entry, hero still (448,1202). Legs after the control ran
  from the edge stop (448,1202), d=10 from the census stand
  within the frozen 24 px assert tolerance (correction 3).
  The door panel crops (diffs 2.897/3.75) are NPC-confounded
  and carry no door-state proof either way; the doorway
  sprite is already visually open with an NPC standing in
  it (`door_before.png`), message bars empty in all
  immediate frames.

## Judgement on the assigned questions

1. **Kill criterion met; the excluded panel click does not
   weaken it.** Boundary (d) as frozen (plan decision rule +
   preregistration kill) requires: decoded footprint covers
   every mask-adjacent cell reachable closed (0) AND the
   delivery-verified door-area click(s) — preregistration
   priced both points — produce no transition and no
   door-state change (immediate message+glass frames)
   within 15 s. Both points were delivered (screen receipts
   (341,282)/(332,274) in `drive14.jsonl`), watched 20 s
   under the continuous sampler with hero key76 at
   (448,1202) throughout, glass diffs 0.097/0.0, message
   bars empty: no clear door-state change. The
   frame-estimated panel-centre continuation click (342,332)
   was an extra-plan leg with no delivery receipt; excluding
   it is required honesty, not a gap in the frozen kill —
   including an unverified click could only weaken the
   evidence. It remains an untested-verified rival, carried
   under the reopening condition below.
2. **No named new discriminator justifies an in-cycle
   revision; close-partial.** The three unseparated rivals
   share one defect: none has a decoded binding. (a) The
   doorway NPC: `door_before.png` shows an NPC in the
   doorway, but no actor record/cell/interaction is decoded,
   and the hero already stops at the CG edge cell (37,133)
   before any NPC cell — an NPC click cannot separate
   NPC-blockage from CG-closed with the door never observed
   to open (as at C662, where the sprite likewise stood open
   with an NPC yet the feet click fired through). (b) The
   panel-centre point is frame-estimated, not a decoded
   door-object record, and was already attempted unverified
   in 2980; the "door click at the correct pixel opens it"
   model is itself unproven in this series (C659/C660/C662
   door clicks never demonstrably changed door state), so a
   verified panel click would likely only reproduce the
   same indeterminate door-state readout. (c) "Door already
   open, needs a deeper target" is contradicted as a
   separator: every northward target, feet clicks included
   after both door clicks, stopped at the same CG edge —
   depth of target does not discriminate while the movement
   layer blocks at (37,133). The plan's own reopening
   condition therefore stands unmet: a decoded door-object
   record naming a reachable entry cell/pixel not yet
   clicked natively, or an NPC/deeper-target discriminator
   carrying its own binding control. Revising in-cycle to
   fish for an unbound pixel would append speculative scope
   against the frozen bound-park rule (the C656 boundary-(d)
   precedent: close partial, successor takes another edge);
   RE-C664 instead takes the next remaining screened
   divergence, where reachable-closed cells exist and the
   feet control can separate directly.
3. **No port change is correct.** Boundary (d) keeps the
   selected edge's prior behavior by the frozen decision
   rule. The opened-door PORT_ONLY planning landed at
   C659/C660/C662 was grounded in a native feet-after-door-
   clicks firing to the packaged anchor; here the feet
   clicks after both door clicks did not fire, so no rule
   is bound and any asset30 feet/door planning would be
   fitted without a native counterpart. Exit-select remains
   the verified route for this edge.

## Corrections to the 2980 evidence claims

1. **Door-state wording narrowed.** "Glass crops unchanged"
   overstates door click #1 (click-crop diff 0.097 retained
   in `analysis.json` frame_diffs); the bound statement is
   the evidence verdict's own: no transition and no *clear*
   door-state change in immediate message+glass frames
   (message bars empty, panel diffs NPC-confounded). Door
   message/glass state is indeterminate; the precondition
   is bound functionally by SEF0 + decode + the closed-phase
   no-entry separation, as at C662.
2. **Message-crop diffs carry no text proof.** The retained
   `message_door2: 2.25` frame diff sits over an empty
   message bar in the immediate frame; it is not a
   door-state observation and is not relied on.
3. **Stand scope for later legs.** "Stand asserted d=1"
   holds for hover and the closed-phase control. Rep/door/
   feet legs ran from the CG-edge stop (448,1202), asserted
   d=10 against the census stand within the frozen 24 px
   tolerance (`drive14.jsonl` assert rows ok:true,
   `asserts_failed: []`) — an edge stand priced per branch,
   recorded here so the census-stand wording is not read
   as applying to every leg.

## Why PARTIAL now, and the successor

Every component of the frozen kill fired on retained
artifacts as narrowed: selection by the frozen census rule;
own gate+hit exact; T11 arrival (309,51); CG_dvuhet decode
binding controls pass (reachable closed=0/open=7); rivals
separate by traced position (hover no-fire; closed-phase
feet control stopped at the decoded CG edge; rep and both
door clicks no transition; both unconditional feet clicks
no entry) under a sampler continuous through every priced
leg with zero skipped legs — the sampler defect of 2979 is
closed by construction here. The plan's COMPLETED rule
requires a transition to the packaged anchor under a bound
rule; none occurred, and boundary (d) is the predeclared
outcome for exactly this shape. No further start on this
edge could change the verdict without a new decoded binding
(judgement 2). Successor **RE-C664/G2** binds the next
remaining screened L1_2 pedestrian divergence
(tg_exit_L1_2_6/asset36 first per the C663 plan fallback,
then the remaining catalog), carrying forward: owned
sampler through every priced leg including the feet
completion (no proxy-gated skip), closed-phase feet control
BEFORE any rep/door-area click with immediate message+glass
frames (empty message = indeterminate, never fitted),
per-leg asserted stands priced per branch (edge stop
recorded as such), and pre-priced screen-addressability.

## Carried limits

- Door opener/pixel, doorway-NPC passage blockage, and the
  sprite/CG split (doorway sprite visually open while SEF0
  closed) unseparated; the frame-estimated panel-centre
  click (342,332) attempted but not delivery-verified —
  reopening only on a decoded door-object record naming a
  reachable entry cell/pixel not yet clicked natively, or
  an NPC/deeper-target discriminator with its own binding
  control. Transfer beyond asset30 unproven; no asset30
  port change (exit-select remains the verified route).
- Parked boundaries unchanged: L25_1 global-map entry at
  C656 boundary (d) (exact (1199,1227)-stand replay named
  there); L1_2_10 interior detour target at C653 boundary
  (a) (the tg_exit_L1_2_10 pedestrian edge itself is
  screened in RE-C664 only as a remaining exit candidate —
  the detour walk target stays parked); POISON_DMG factor
  branch PARKED per C648; sheet-effect mechanism gate
  parked after C646; 0x20 status-record branch PARKED per
  C630; Training cross-record stage unobservable per C629;
  tick tail parked after C631; capacity branch PARKED per
  C627; product-level clock-gated template rows PARKED per
  C633; dark_boiling_blood reopening only on an
  independently verified learned source per C650. G2
  remains PARTIAL; G4 remains PARTIAL.
- Optimization: no measured bottleneck; the 2979 driver
  defect (proxy-gated feet skip) is fixed by the 2980
  in-driver unconditional feet legs (2271 rows, 573.1 s,
  zero skips) — carried as the standing driver requirement,
  no separate infrastructure cycle. No user assistance
  required.
