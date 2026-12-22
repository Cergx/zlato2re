<!-- re-plan {"cycle_id":"RE-C649","revision":3,"status":"active","type":"product integration: take the factor-free dark_boiling_blood cast (IDSPEC_HEALTH_CURRENT, no factor_pct input) through its real combat consumer - bind its EP/AP debit and target LIFE delta from one pre-registered fresh native cast delivered by direct posted messages to the verified GX HWND (no foreground prerequisite, no global input), slot from the native book memory-state learned list, then land staged simulate_battle(hero_spell='dark_boiling_blood') acceptance by max_rounds truncation, or prove the pair not bindable (posted delivery does not advance the window, or no reachable hero has the entry learned) and park with join tables","global_milestone":"G4","baseline_iteration":2960,"review_baseline":2963,"N":1,"latest_review":"reviews/review-RE-C649-r2.md"} -->
# RE-C649/G4 r3 - The factor-free cast completes through its real combat consumer: posted-message delivery to the verified window, bind the slot producer natively, then dark_boiling_blood's debit/delta pair

[Review C649 r2](reviews/review-RE-C649-r2.md) · [C649 r2-to-r3 revision disposition](reviews/archive/RE-C649/revision-r2-to-r3.json) · [C649 r2 final plan](reviews/archive/RE-C649/task-plan-r2.md) · [C649 r1 review](reviews/review-RE-C649-r1.md) · [2962 audit + focus failure](evidence/rl5-c649-r2-offline-audit-and-focus-blocked-20261222.json) · [2963 focus-grant diagnostics](evidence/rl5-c649-r2-native-focus-grant-refused-20261222.json) · [2961 census/cast failure](evidence/rl5-c649-r1-boiling-blood-census-and-cast-failure-20261222.json) · [Cast end-to-end live](evidence/magic-cast-endtoend-live-20261215.json) · [Spell identity](evidence/cast-spell-identity-20261213.json) · [Spellbook](replay/spellbook.py) · [Spells](replay/spells.py) · [Magic entries](replay/magic_entries.py) · [Combat sim](replay/combat_sim.py)

**RE-C649 r2 executed starts 2962-2963 (both partial) and
stays open as r3 (revise_approach; cycle baseline 2960
preserved, review baseline 2963, N=1, counted starts
2961-2963 preserved verbatim; only start 2964, review due
after 2964 in every outcome): 2962 completed the offline
spellbook audit - entry id 0 lit «Кипящая кровь» =
dark_boiling_blood exactly (every probed lit name with a
unique dark counterpart) and sheet dword 42 refuted as the
learned mask (slot1 8195 = bits {0,1,13}; id 2
dark_death_mirror cast natively in capture71 yet bitless);
no spellbook fix, correctly, because the plan allows one
only on a bound source and the audit established none in
port-held save state. Both native legs are DELIVERY
FAILURES before window activation, not evidence: 2962 ten
owner-checked focus refusals (foreground on Orca HWND
66556; another window took foreground under the same
chain); 2963 the updated standard launcher recorded
allow_set_foreground_window FALSE and 60 refusals over
60 s with full diagnostics (GX-Class a normal top-level
window, style 0x14cf0000, exstyle 0x100, no owner - the
grant can only come from the current foreground process).
No global keys, no wrapper, no input, trees reset verified,
no pin, no product change; the port is unchanged and
known_spells remains knowingly wrong for slot1 pending a
bound source. The memory-list cast method was never
reached, so learned/not-learned and the pair stay exactly
as open as at the r1 review. Closing PARTIAL now is
rejected under the r2 plan's own exception (a further
recorded material method change with a named
discriminator): direct posted-message delivery to the
verified GX HWND - the retained probe's foreground-loss
fallback (tools/_native_weather_breakpoint_probe.py
post_click), which evidence shows was never exercised in
postmessage mode (both recorded runs completed clicks in
physical mode), and which needs no global key, no
unrelated-window change and no operator-held foreground.
Carried parked boundaries unchanged: POISON_DMG factor
branch PARKED per C648 (no return in any outcome);
sheet-effect mechanism gate parked per C646; 0x20
status-record branch PARKED per C630; Training cross-record
stage unobservable per C629 (consumer tick assertion landed
in C631); tick tail parked after C631; trigger_11 PARKED
per C628; capacity branch PARKED per C627, not mixed in;
product-level clock-gated template rows PARKED per C633.
G3 remains PARTIAL; G4 remains PARTIAL (connected
progression and ending open).

## Outcome

Make the dark_boiling_blood cast complete through its real
combat consumer with a natively bound debit/delta pair, on
a slot identified from the native learned list, delivered
without foreground - or prove the pair not bindable under
that delivery (posted messages do not advance the verified
window) or from any reachable hero that has the entry
learned (bound not-learned park), and park the entry with
the join tables. One coherent outcome; no prep-only starts
(the single start 2964 bundles posted-delivery
discriminator, one native session on the memory-list
method, join and consumer acceptance, or the bound park);
no invented values (the staged pin's expected EP/AP/delta
must be the bound native pair, not carried fixture values);
no other entry in scope (dark_death_mirror stays parked
per C648 except as the audit's seed control; natr_acid_cloud's
resolver pin and the C631 tick points are non-change
controls); placement path, sheet-effect inclusion
(`hero_card`) and the capacity branch are untouched and
never conflated with the cast chain.

- **Pre-begin gate (consumes no start).** Before `begin`,
  re-read STATE mode, STOP, owner and workflow status, and
  confirm the executing session id equals the corrected
  `session_id` in `runs/opencode-control/owner.json`
  (01a29631-a674-713f-b973-51fb33ade9af at review time). On
  mismatch: do not `begin`, do not launch, consume no
  start; the ownership transfer is the one named external
  dependency and work pauses at the pending gate. Runtime
  scope derives afresh from AGENTS.md and the live STATE
  mode at begin; no inherited launch cap or offline-only
  limit is carried as policy.
- **Posted-delivery leg (2964, first, decides the branch).**
  Launch the owned disposable game through the standard
  launcher's owned-process/HWND verification only. Deliver
  NO global input: no SendInput, no mouse_event, no
  SetCursorPos, and no foreground prerequisite - the
  fail-closed foreground gate for global routes stays
  unchanged and is simply not used. Instead post
  WM_MOUSEMOVE / WM_LBUTTONDOWN / WM_LBUTTONUP (PostMessageW,
  client-coordinate LPARAM, the retained post_click pattern
  of tools/_native_weather_breakpoint_probe.py) addressed
  only to the verified GX HWND, re-verifying pid, HWND and
  owner before each post and recording GetForegroundWindow
  immediately before and after the post sequence.
  Discriminator: posted startup-center clicks and main-menu
  clicks advance the verified window through the launcher's
  distinct-color/content gates with screenshot change, while
  the foreground never becomes the GX HWND. If the window
  does not advance under posted clicks, the leg records
  that discriminator result (screenshots before/after,
  foreground log, message return values) as a delivery
  failure and the start ends there - no cast is attempted
  and no second delivery family is tried in the same start.
  Safety stops: if a post changes the foreground, the HWND
  owner/pid changes, or the window stops verifying, stop
  posting immediately, record, WM_CLOSE, verified reset.
  No global unlock keys, no minimizing/closing unrelated
  windows, no SPISETFOREGROUNDLOCKTIMEOUT or other
  security-policy change, no elevation, no scheduled
  task/service, at any point.
- **Session hero (decided offline, carried from 2962).**
  The 2962 audit found no candidate in port-held save state
  with dark_boiling_blood in a bound learned list (the
  dword-42 source being refuted), so the session loads
  slot1 Cergx, whose native memory-state list the session
  read will settle - recorded here before loading, per the
  r2 plan's branch (iv). The r1 census stands as recorded
  (empty over found families; s29/s52 absent-by-name limit
  carried, not reopened).
- **Pre-registration (carried from r1, unchanged).**
  Predicted pair at the bound inputs (intel 11, skill17 1,
  school_skill 1, hero pools 50/38, scale 1.13): priced
  EP13/AP20; delta = 25% of the target's current LIFE (20
  at LIFE 80, 25 at LIFE 99 -> 74); staged simulate_battle
  prediction (casts rounds 1-3 debiting EP 50->37->24->11
  with per-turn AP recompute; round 4 EP 11 < 13 refuses
  and falls back to arrows). Rivals: priced-arm reading
  (bound by the fresh native pair); fixture-wrong reading
  (resolver pin values are carried fixtures - correct only
  to a bound native pair, never to a fit); refusal-is-correct
  (already falsified at fight level by
  test_hero_spell_boiling_blood, kept as the refusal-before
  control); not-learned reading (native memory list lacks
  the entry for the loaded hero - the bound park outcome,
  with the spellbook audit as the landed correction);
  posted-delivery-refused reading (the client does not act
  on posted mouse messages without activation - the
  discriminator-failure outcome, closing PARTIAL).
- **Native cast leg (same start, only past the
  discriminator, only on the memory-list method).** Exactly
  one fresh cast, slot identified from the book's
  memory-state learned list (entry ids read from the native
  server-row/book structure the capture71 drivers use),
  never by icon-pixel name probing: book -> dark tab ->
  the memory-list boiling-blood slot -> CAST -> posted
  hover verified by screenshot -> posted click on Ilon
  (hit pointer equal to Ilon's placement pointer, the
  capture71 gate), adjacent pre/post reads of hero EP/AP
  and Ilon LIFE with NO navigation between the reads (the
  capture71/72 first-cast AP excess in C647 is the
  contamination failure mode). Owner session only per the
  pre-begin gate; WM_CLOSE; verified reset with baseline
  hashes matching. If the memory list proves the entry
  unlearned for the loaded hero, no cast is attempted: the
  missing observable is then a hero that has the entry
  learned, named exactly, and the entry parks. Two reads of
  one cast are not two casts.
- **Consumer acceptance leg (same bundled start).** On a
  bound pair: join stage-by-stage against the fresh native
  observables, then land the staged pin through
  `simulate_battle(hero_spell='dark_boiling_blood')` by
  max_rounds truncation: refusal-before (hero EP < 13
  falls back to arrows), priced cost (13, 20), per-cast
  debit with AP turn recompute, target LIFE write at 25%
  of current LIFE (first cast 99->74), pools in the result,
  and no appended effect record (the HEALTH_CURRENT arm is
  a pool write, not a record append) - each stage asserted
  separately. RED before any consumer fix is recorded
  through the intended consumer whenever a fix is
  implicated; GREEN after, with test_magic_entries,
  test_magic_cost and test_combat_sim green and the
  dark_death_mirror chain pin, natr_acid_cloud pin and
  C631 tick points unchanged as non-change controls. Fix
  only the implicated site on a bound divergence; if the
  consumer already reproduces the bound pair, the staged
  pin itself is the acceptance (the C631 shape) and no
  product code changes. A spellbook fix only on a bound
  source derivable from port-held save state (RED before
  through known_spells: slot1 list must include
  dark_death_mirror and match the native list; GREEN after);
  a runtime memory list alone does not authorize one. On
  the not-learned or discriminator-failure outcome: no pin,
  no fixture re-pin, no product change.
- **Decision rule (fixed before the start).** The r3
  review closes the cycle in every outcome. COMPLETED iff
  the debit/delta pair is bound by the fresh native cast on
  the posted-delivery + memory-list method AND the staged
  simulate_battle acceptance passes against the bound
  values with non-change controls intact (a refuted
  pre-registered prediction corrected to the bound pair
  still completes if the staged acceptance then passes;
  silently re-pinning fixture values does not). PARTIAL
  otherwise, with exactly one named boundary: (a) posted
  messages do not advance the verified GX window without
  activation while the foreground is held elsewhere
  (discriminator result recorded; missing observable = a
  native session in which the cast can be delivered, e.g.
  an operator-foreground/idle-desktop standard-launcher
  session - named as the reopening condition, not
  scheduled); (b) the memory list bounds the entry as not
  learned for the loaded hero (missing observable = a
  native EP/AP/LIFE pair from a hero that has
  dark_boiling_blood learned); (c) any other delivery
  failure on the new method. No further start on this
  outcome after 2964 in any outcome; no second cast on
  icon-name probing; no return to the POISON_DMG factor.

## Work

1. Pre-begin gate (above) before the start: owner session
   confirmed before `begin`; mismatch consumes no start
   and launches nothing.
2. The single bundled start 2964: owned launch with
   verified-window checks; posted-delivery discriminator
   (startup/menu advance under posted clicks with
   foreground never the GX HWND); on pass, load slot1
   Cergx, memory-state learned-list read, one cast only if
   id 0 is listed, adjacent reads, stage-by-stage native
   join, staged simulate_battle acceptance or the bound
   not-learned park, non-change controls, WM_CLOSE,
   verified reset. On discriminator failure, record and
   end the start at the boundary. Script/harness fixes for
   the posted-delivery leg live inside this start.
3. Review after 2964 in every outcome (N=1); the review
   closes the cycle COMPLETED or PARTIAL per the decision
   rule. Unused ceiling starts are surrendered at the
   close. N=1 is deliberate: the discriminator decides
   within the launch leg, so no contingency start earns
   its keep, and a third identical delivery failure would
   observe nothing new.
