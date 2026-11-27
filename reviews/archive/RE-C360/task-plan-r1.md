<!-- re-plan {"cycle_id":"RE-C360","revision":1,"status":"active","type":"Graphical Journey consumer for repaid P552 schema24","global_milestone":"G5","baseline_iteration":2252,"review_baseline":2252,"N":3,"latest_review":"reviews/review-RE-C359.md"} -->

# RE-C360 r1 — Resume Ketil's repaid visit in the graphical Journey

## Outcome and accounting

Make the production calculated Journey panel consume C359's already earned
schema24 closed P552 repayment as a nonwalking `l10_2(247,129)` session.
The player can Load the same file through the visible panel or a fresh
`--resume-checkpoint` launch, see the source-backed 16934 `[16935]` offer,
answer it without another grant, and Save the closed result through the
existing strict codec. This is new graphical playback and persistence,
not a new repayment producer, codec/schema or native-save claim.

Cycle/review baseline 2252; interval 0/3, cycle 0/10. First 2253,
review by 2255/before 2256. After verified transition activation and
C359 reporting, recheck workflow, STOP and ownership and durably record
`python tools/re_workflow.py begin --iteration 2253` before substantive work.

## Required inputs and dependent work

1. Reuse `evidence/product-iteration-2252.json` and the ordinary earned
   `runs/iteration2252-c359/repaid.json` as the input, not a hand-built
   schema24 state. If that retained file is absent, regenerate it through
   the existing ordinary paid C354/C356/C357 route into a check-local path.
   Keep schema24, its strict domain and the CLI behavior unchanged.
2. Follow both production resume-profile recognizers in
   `replay/input_play.py` (`play` and `main`) and the Journey-panel opener.
   They currently admit walking profiles but omit `DEBT_REPAID_PROFILE`.
   Add that profile to the existing dispatch and create one explicit
   nonwalking `l10_2` Journey context using `PlacedTerminalSession` with
   `allow_tk=True`. Do not call `walk_enable`, move the scene/player or
   invent a second persistence path. Preserve all existing profile/context
   behavior.
3. Drive the real panel under the established foreground/input gates.
   A fresh production `--resume-checkpoint` launch must open the source-backed
   page; use one actual reply click followed by a fresh page/state check.
   In a held panel, start from a different ordinary live state, Load the
   same earned file, then use the visible Save/Load controls at a closed
   boundary. Reuse the panel's existing rollback and atomic writer; do not
   substitute direct decoder calls or synthetic Tk events for acceptance.

## Observable acceptance

- Fresh graphical startup reconstructs the exact packaged entry and restores
  `L11_Turbern=1.0`, `Kredit=3.0`, Hero `812×1495 + 532×1`, sole P543
  `MON_1_0_1=5` and the ordered `L10_money` request pair. The visible panel
  publishes source-backed 16934 `[16935]`; one real reply selection closes
  without another owner/scalar/request delta. Retain a frame or pixel proof
  of the actual page and the post-reply closed state.
- Held visible Load replaces a different live owner/committed snapshot with
  the same exact state and publishes the same offer. A distinct graphical
  process resumes the same document with the same result. Saved and paid
  input bytes remain unchanged; neither restore regrants the 500 coins.
- Closed-boundary Save through the Journey panel writes the same strict
  schema24 profile to a new project-local file. Save with 16934 open writes
  no replacement. Reached wrong-entry and wrong-request Loads preserve the
  current panel, selected path and file bytes; a valid retry on that same
  panel works. Existing walk-writer exclusion and non-journey receiver
  refusal stay intact.
- Exercise the actual changed production path with focused checks and the
  existing affected terminal/Tk coverage. A green decoder-only test is not
  intended-consumer acceptance. No permanent regression may require an
  ignored prior run.

## Boundaries and review

PORT_ONLY calculated Journey only. No new paid/debt branch, graphical earning
from an unloaded start, schema widening, walking repayment, scene/actor
repositioning, native/captured parity, creditor report-back, installed
Diary/quest VM, commerce, P251 or Vega/Konal. Keep C354 schema5, P551 schema9,
spatial profiles and C359 CLI behavior compatible. Follow a concrete
source/caller dependency within this target; review at N, achieved scope or
documented material invalidation. No user prerequisite; UA-C023-ATTACH
optional, UA-OMO-VERSION fulfilled.

Latest review: `reviews/review-RE-C359.md`. Verify and activate
`reviews/transitions/RE-C359-to-RE-C360.json`, then verify and acknowledge
the one C359 reporter before 2253.
