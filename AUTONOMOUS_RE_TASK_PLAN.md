<!-- re-plan {"cycle_id":"RE-C321","revision":1,"status":"active","type":"Consistent calculated Journey checkpoint restore","global_milestone":"G5","baseline_iteration":2195,"review_baseline":2195,"N":3,"latest_review":"reviews/review-RE-C320-r2-close.md"} -->

# RE-C321 r1 — Load and resume one exact Journey checkpoint

## Outcome and accounting

One calculated Journey Load or graphical resume dispatches and installs
the same bounded checkpoint snapshot. If the path is replaced after that
read, the action restores the document it read, not a later document; a
separate action may read the replacement. No new checkpoint profile,
normalization, migration, travel edge or native/world-save claim.

Held `journey_load` reads the path for profile selection, then the selected
`walk_load_*` method reads the path again. Graphical resume also reads it in
`main`, `play` and `open_journey_panel` before installation. This is a
source-proven split read, not yet an observed failure. Same-profile saves
with different earned stopped positions can reveal silent wrong-position
restore without relying on corrupt bytes or an unsupported identity.

Baseline/review baseline 2195; N3, first 2196, review by 2198 before 2199.
Ten unique starts maximum, including failed/research-only/interrupted work.
Record a durable begin before substantive work, not after acquisition.

## Intended consumer acceptance

1. Earn and write valid, distinguishable schema15 A and B through real
   Journey Save after Kotar’s farewell, at two different reachable stopped
   positions. Retain file/identity/earned progress and pin both positions.
   On old product after the real first bounded read returns A, replace the
   project-local test path with the exact B bytes before the next product
   read. Record the actual read order and wrong-position install or actual
   refusal from ordinary `Load journey`; do not synthesize a loader result.
2. Fixed held Load uses the bytes returned by its only product checkpoint
   read from profile selection through strict decode and install. With the
   same replacement, it presents A, not B, page-free and stopped; the same
   button/path on a separate invocation reads and installs B. Observe
   saved identity/XY, retained earned owner/requests/diary and one bracelet;
   consume actual packaged Take and offered Priest 5224→568. Keep open-page
   refusal before the first read and ensure bad input does not replace the
   installed panel. No waiting/retry or read-on-error fallback.
3. The real `--play l1_3 --resume-checkpoint` path binds classification,
   appropriate mode selection, first Journey panel and its loader to one
   bounded snapshot. The replacement leaves the first panel on A and a
   later fresh invocation reads B. Compare product-returned bytes/position,
   not a harness-only pre-read. Preserve existing direct path readers and
   profile/identity/entry/source/footprint guards. Check the finite schema15
   route and affected dispatch/direct branches narrowly, not a profile matrix.

## Dependent work and boundaries

- Trace both actual entrypoints to each selected installer and the separate
  non-Journey readers. Produce A/B and observe the pre-fix consequence in
  the held path. Use one-shot replacement of a disposable test path after
  a real product read, never a packaged or authoritative file.
- Reuse the existing bounded reader and strict decoders: carry the
  already-read bytes with their original path through each existing
  calculated Journey dispatch to its installer; keep terminal path-based
  behavior, startup-specific admission and non-Journey resume policy.
  No new save abstraction or global cache; no reuse between actions.
- Verify both intended consumers, immediate refusal/retry where required
  for a changed boundary, and offered continuation. Reuse the existing
  scenario/harness and retained C320 work, not separate C320 proof runs.
  Record reads per action; no speedup claim without comparable measurements.
- PORT_ONLY. Use project-local outputs, protected inputs read-only, live
  STOP/owner/mode checks, and pre-root away/foreground/idle gates for Tk.
  Verify foreground HWND/PID and unchanged input tick after each pump before
  delivery or capture. If attended, skip before opening a window; work on
  background-safe prerequisites without treating the skip as acceptance.
- Early review only on achieved outcome, materially invalidated route,
  necessary protected-file change or repeated equivalent failures without
  useful in-plan alternatives. No user prerequisite; UA-C023-ATTACH
  optional/deferred, UA-OMO-VERSION fulfilled. STOP/mode/owner/roles unchanged.

Latest review: `reviews/review-RE-C320-r2-close.md`. Default verifies the
specialist/transition, aligns factual STATE, activates and awaits one C320
reporter acknowledgement before the durable begin of 2196.
