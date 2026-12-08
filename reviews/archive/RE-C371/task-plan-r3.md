<!-- re-plan {"cycle_id":"RE-C371","revision":3,"status":"active","type":"Window-free native L1_3 fixture admission and ordinary consumer integration with gated native round-trip evidence","global_milestone":"G5","baseline_iteration":2304,"review_baseline":2310,"N":2,"latest_review":"reviews/review-RE-C371-r2.md"} -->
# RE-C371 r3 — Playable native-fixture L1_3 consumer integration

## Outcome and accounting

Keep RE-C371 open and complete a playable, explicitly partial native-fixture
session in the existing ordinary l1_3 terminal. The pinned 2005 post-close
fixture is sufficient input for a bounded PORT_ONLY consumer; it is not
evidence of a native Save/reload pair. Native round-trip acquisition remains
a separate unmet criterion and must not be inferred from port success.

Cycle baseline 2304; starts/reports 2305–2310 remain preserved as six partial
starts (6/10). Review baseline 2310; **N2, starts 2311–2312 maximum**. At the
next review the cycle will count 8/10 starts, leaving two ceiling starts. No
cycle close, REPORTS reset, activation or reporter is authorized by this
revision. Default verifies/applies the revision, aligns STATE, and passes live
STOP/owner/workflow gates before `python tools/re_workflow.py begin --iteration
2311`.

## One integrated outcome

1. **Correct phase and complete consumer prerequisites.** Map
   `Kotar_povtor == 1.0` to `closed_initial`, not `closed_repeat`; the latter
   requires 2.0. Enumerate every variable read by the admitted repeat/close
   path and validate its exact supported value, including
   `L1_Svetlograd_s1_MainQuest == 1.0`. Refuse absent, contradictory or
   ambiguous phase inputs before publication. Never substitute a fresh
   initial page for unsupported native state.
2. **Explicit native-wallet owner projection.** Reuse `save_reader`,
   `dialogue_entry.hero_item_counts`, the technical-name resolver and existing
   item-template path. Preserve saved kind/reference/signed amount, require
   every wallet row to resolve, require exactly one consumer-needed item 1019,
   and join the kind-0x12 total to the named coin count. Do not hardcode the
   fixture's amounts or hash as future identity. Saved flags, stack limits,
   world level, RNG and item extras are not restored: represent them as
   explicitly unavailable in the smallest supported projection, or refuse
   before publication. Never fill them with zero or unrelated fresh values.
   Operations that require those fields, including calculated checkpoint
   save, must refuse with a named reason.
3. **Atomic playable publication.** Add one explicit project-local native-save
   startup to `replay/kotar_terminal.py`, mutually exclusive with checkpoint
   resume. Prepare the projected owner, declared script subset, visibly
   labelled PORT_ONLY session scaffolding, inactive synchronized
   delivery/presentation and source-backed repeat candidate before assigning
   any live session field. An accepted startup begins at `closed_initial` and
   visibly reports native-fixture-derived PORT_ONLY status plus omissions:
   LIFE, actor position, native clock, dialogue page, RNG/world state,
   unlisted variables and unsaved item metadata. A calculated clock or local
   quest buffer is scaffolding only, never restored native state.
4. **Actual ordinary-consumer proof.** Run a distinct foreground-free process
   from the pinned fixture: inspect the saved wallet, explicitly open the
   retained repeat, select its sole source-backed reply, and close at
   `closed_repeat` with `Kotar_povtor == 2.0`. Prove no duplicate grant or
   wallet drift, no checkpoint write, and byte-identical fixture/configured
   inputs. Retain foreign-area, truncated/corrupt, provenance-mismatched,
   missing-or-wrong-required-variable and unresolved-wallet refusals followed
   by a valid retry. No-native-save fresh/checkpoint behavior stays unchanged.

## Observable acceptance

- `--native-save` constructs a usable closed-initial terminal session; a
  validation banner alone is not acceptance. Invalid input returns a named
  refusal before any session is published.
- The consumer installs only the enumerated script subset and saved wallet
  projection. Unsupported native fields are printed/stored as omissions, not
  silently restored or replaced with fabricated values.
- A distinct ordinary terminal process opens the source-backed retained
  repeat and performs its authored continuation/re-entry without wallet
  drift, duplicate grant or checkpoint publication. The native fixture and
  configured inputs remain byte-identical.
- Focused deterministic tests cover phase/prerequisite joins, wallet
  projection, atomic refusal/retry, unavailable-metadata operation refusals,
  the distinct-process consumer and directly affected calculated
  startup/checkpoint paths. No aggregate suite is required.
- Native Save/reload remains accepted only with changed disposable save
  bytes, source-integrity pins and a distinct successful native process/frame.
  It remains `false` in r3; fixture integration cannot establish native parity
  or satisfy the original native round-trip criterion.

## Dependent work and checkpoints

- **2311:** land playable native-fixture startup, the corrected phase and
  required-variable mapping, and the explicit wallet projection with focused
  admission/refusal and unchanged calculated-path checks. Parser-only,
  fixture-only or validation-only work is not a completed start.
- **2312:** run the actual distinct-process native-fixture consumer and
  directly affected regressions; repair any reached consumer defect. Review
  by 2312 and close honestly if the native criterion remains unmet.

## Boundaries and review gates

Window-free ordinary l1_3 consumer only. No native runtime, Tk/desktop input,
foreground re-probe, authoritative/legacy writes, native whole-world restore,
new checkpoint schema, native-derived checkpoint save, Commander-close native
parity, installed quest/Diary, commerce, generic persistence, Vega or
optimization claim. No source-only, anchor-only, report-only or gate-only
start is authorized. Default may repair local harness issues and follow
dependencies within this outcome without review. Early review is only for
achieved outcome, materially invalidated route/scope, necessary protected-file
change, repeated equivalent failures with no useful in-plan alternative, or
an immediate safety stop. User assistance is not required.

Latest review: `reviews/review-RE-C371-r2.md`.
