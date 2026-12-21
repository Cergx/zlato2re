# Review RE-C617 r1 - stop-rule closure; cycle closure (2796; 1 of 3 starts used)

**Verdict: ACCEPT 2796 and the r1 stop-rule outcome. Close
RE-C617 PARTIAL at one start; select RE-C618 (G3) for the
sheet effect-source correction below. The r1 question is
decided as far as its pre-registered route can decide it: the
native sheet's effect aggregation does not read the current
worn group, so the sheet-effect fingerprint cannot
discriminate load-time from save-pack relocation, and trigger
time closes as a named boundary exactly as the r1 plan's stop
rule prescribed. No port change was indicated for timing, and
none was made. The remaining two r1 starts were contingent on
the fingerprint discriminating; they are unspent, not owed.
G3 stays PARTIAL: trigger time, the exemplar-based class
model (packer code not recovered), and classes 9/15/17 and
header 8 beyond 918 stay open.**

## What is actually achieved (r1 interval)

- Iteration 2796 (completed): the membership control was
  pre-registered before any load (`runs/re-2796/preregistration.json`):
  load the retained native menu-save of the dword-8 load
  (`runs/re-2783/resave-dword8.sav`, 68a0f74f; RAW groups 297
  in the backpack / 381 worn, 9/125) as slot10, verified by
  its preview, and capture the sheet immediately after load
  before any save. group_follow predicted intelligence 9;
  the independent-source hypothesis predicted 11. Observed:
  intelligence 11, dexterity 20, constitution 12, AC 12,
  LIFE 67, AP 34/36, resists 22/19/17, weight 48.2/46.2 -
  frame e5a2e90e differing from the original dword-8 frame
  (3c13d23a, 297 worn at sheet time) only in 7 corner pixels.
  So 297's effect row applies although 297 sits in the
  backpack in the loaded file: the sheet effect list ignores
  worn-group membership, the fingerprint cannot discriminate
  timing, and the stop rule fired. No port change; the
  load-time relocation of the worn/backpack lists still
  matches both measured end readouts.
  `evidence/rl5-c617-sheet-group-independence-20261221.json`

## Independent check performed

I re-read the 2796 evidence record, the pre-registration, the
r1 plan, REPORTS, workflow status, the STATE records for 2796
and NEXT, and the port's sheet path in `replay/hero_card.py`,
`replay/save_reader.py` and `replay/input_play.py`. Two
findings from my own reads:

- **The port prediction is code-derived, and it holds.**
  `load_hero_worn_mods` reads only file group 2, and
  `hero_card` aggregates sheet totals over that set through
  the effect gate (`_gated_worn_mods`); 297 in the backpack
  group of the control file therefore contributes nothing,
  so the port sheet for this control would show intelligence
  9 (`read_save_state`'s `saved_effect_totals` uses the same
  worn-group set). The worn/backpack lists are a separate
  path (`load_hero_inventory` relocation) and match the
  native file groups. This was not run as a port execution in
  2796 - the evidence record says "would show" - so the
  successor's acceptance must execute the consumer, not
  repeat the prediction. The consequence is nevertheless
  consumer-visible and confirmed as a mechanism: on
  group-relocated records the port's loaded sheet/totals
  under-report effects relative to the native sheet (11 vs 9
  here).
- **Timing is closed, the effect source is not.** 2796 proves
  only that the aggregation source is not the current worn
  group. It does not distinguish all owned records, a
  per-record field/flag, or another container - the evidence
  record names all three and identifies none. Any successor
  fix that simply aggregates the backpack wholesale would
  overclaim: ordinary backpack records on the base saves
  must be checked against their retained native sheets
  before that reading is adopted.

## Qualifications

- One control load, one record (297), one frame pair. The
  values are identical and the frame differs in 7 corner
  pixels, which is strong for non-discrimination on this
  load; it measures no other record, class or container.
- Trigger time inside load remains a named boundary, now by
  stop rule rather than pending decision: in-memory worn
  membership between load and save stays unobserved (UI route
  bounded out 2786, static route negative 2790, sheet route
  non-discriminating 2796). Neither the successor nor any
  later plan re-opens it on these routes as-is.
- Carried boundaries are unchanged: the class model stays
  exemplar-based (11/12/13/14 constitution, 3/4 dexterity,
  5 attention; packer code unrecovered), classes 9/15/17 and
  header 8 beyond the single 918 exemplar stay unmeasured,
  and the companion bindings are read from no field.
- Crafted sheet values are artificial, not admitted game
  states. PORT_ONLY value-level verification on the port
  side. No user action was ever required.

## Cycle disposition

RE-C617 closes PARTIAL (G3). One start consumed (2796,
completed); no failed, interrupted or unfinished iteration.
The stop-rule branch the plan pre-declared is the achieved
outcome, and the recorded successor consequence - the port
sheet's under-reporting on group-relocated records - is a
different outcome (a port correction), not remaining r1
timing work. It therefore gets its own cycle rather than a
same-cycle rename: the r2 starts were contingent budget for
a discrimination that did not occur. Closure archives
preserve the final r1 plan and the full reports verbatim.

## Next coherent outcome (RE-C618, G3, N=3, baseline 2796)

Identify the native sheet effect list's source and correct
the port's loaded sheet/totals for group-relocated records
in one bounded pass - offline discrimination first, a
pre-registered native pair only if the retained records
cannot decide it, port correction adopted only as far as
the discrimination indicates, and the saved-view consumer
exercised in the same pass:

1. **Offline census first.** Compare the 297 record (full
   0xc0 record and extras) across the crafted dword-8
   original (worn), the native resave (backpack after native
   packing) and corpus saves where 297 sits in the backpack
   without native packing, naming any field that
   distinguishes them. In parallel, check the retained
   native sheets (base saves and resaves) against worn-only
   and all-owned predictions from the existing readers,
   naming the population (saves and records passing the
   effect gate) beside every count. Expected sheet values
   under each source hypothesis are pre-registered before
   any new native load.
2. **Discriminating native pair, only if the census leaves
   a live ambiguity.** The retained control (native-packed
   297 in the backpack: intelligence 11, 2796) against a
   crafted save with 297 placed in the backpack by file
   edit alone, record bytes otherwise identical, sheet
   captured after load before any save. All-owned or
   flag-based readings make opposite predictions here only
   as the census defines them; both are stated before the
   load. No debugger/memory escalation, no repeated static
   search (2790 stands), no renewed UI hunt (2786 stands),
   and trigger time is not re-opened.
3. **Correct only what is decided.** Aggregate the port's
   sheet-effect input (`hero_card` totals/effective stats
   and `read_save_state`'s `saved_effect_totals`, the same
   set for every consumer) from the discriminated source,
   effect-gate filtered, scope-limited to the measured
   evidence - no special-casing of reference 297. The
   file-group worn/backpack lists and the load-time list
   relocation stay unchanged: end readouts match native.
   Acceptance executes the consumer: the saved view on a
   working copy of the control resave shows the native
   sheet values (intelligence 11) with totals equal to an
   independent `hero_card` call and the priority input
   equal to the same call, at both window sizes;
   `test_save_corpus`, `test_hero_card` and `saved_gate`
   stay green, with base-save native sheets still matching.

Stop rule: if no file-visible source separates the readings
(census fields identical where outcomes differ, or the pair
contradicts every stated hypothesis), record the blocker
verbatim, make no port change, and close the effect source
as a named boundary. N=3 is the shorter bounded interval
for this concrete risk - the timing question already burned
three routes (2786, 2790, 2796), so the source question gets
one census, one pair and one correction pass, with early
review on acceptance or on the stop-rule blocker. Runtime
scope derives afresh from AGENTS.md and the live STATE mode
at begin under standing authorization; the session counts
in the plan are estimates, not authorization.

## User assistance

None required. UA-C023-ATTACH remains deferred and optional.
