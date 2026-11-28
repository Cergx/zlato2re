<!-- re-plan {"cycle_id":"RE-C371","revision":1,"status":"active","type":"Native L1_3 Save/Load round-trip contract and bounded port startup reader","global_milestone":"G5","baseline_iteration":2304,"review_baseline":2304,"N":4,"latest_review":"reviews/review-RE-C370.md"} -->
# RE-C371 r1 — Native L1_3 Save/Load contract and bounded port reader

## Outcome and accounting

Prove one native L1_3 Save/Load round trip in the disposable runtime, then
expose only the proven saved fields through the existing ordinary l1_3 port
consumer. This is a native-contract acquisition and bounded integration outcome,
not a continuation of C370's exhausted schema25 graphical acceptance.

Cycle baseline 2304; review baseline 2304; **N4, starts 2305–2308 maximum**.
Review at N or earlier only for achieved outcome, materially invalidated route,
necessary protected-file change, repeated equivalent failures without a useful
in-plan alternative, or an immediate safety stop. Default passes live
STOP/owner/workflow gates before `python tools/re_workflow.py begin --iteration
2305`.

## One integrated outcome

1. **Bind the existing native load/write route.** Reuse the proven slot0 native
   load run, current save reader/browser, disposable lifecycle and foreground
   gates. Reconcile the exact slot0 bytes, BT_SCRN/BT_PNAME identity and the
   stable L1_3 frame before selecting a free disposable save slot. Bind the
   visible save-menu selection to the actual writer and reload path; do not
   infer a file write from a menu transition.
2. **Earn and reload one native save.** Under a fresh operator-away/foreground/
   idle gate, save the stable L1_3 state to a free disposable slot, verify the
   file hash/size change and source integrity, then load it in a distinct native
   process and capture the restored scene. If the gate refuses, deliver no
   input and continue the background reader/writer work; record the runtime
   criterion unmet rather than substituting a port Save.
3. **Decode the declared saved-state subset.** From the earned file and native
   before/after observations, bind only scene identity, player/hero fields,
   dialogue/quest state and other values actually needed by the ordinary l1_3
   consumer. Use known-positive controls and writer/reader joins. Unknown bytes
   remain opaque; no guessed offsets, full-world claim or generic save decoder.
4. **Integrate the proven subset.** Add a bounded native-slot reader to the
   existing ordinary l1_3 consumer, preserving current behavior when no native
   slot is selected. Refuse ambiguous/foreign/truncated input before install.
   Verify the earned fixture through that consumer and retain a focused
   regression for accepted and refused documents.

## Observable acceptance

- Native evidence pins disposable source hashes, the unchanged authoritative
  baseline, selected slot, before/after save bytes, visible menu/frame identity
  and process identities. A new save is proven by changed bytes plus a distinct
  successful native reload, not by UI text alone.
- The decoded subset is explicitly enumerated and independently checked
  against the native writer/reader and before/after runtime state. Unsupported
  world, actor, RNG or inventory fields remain named omissions.
- The ordinary l1_3 port consumer reads the earned native slot into only the
  proven fields, reports its PORT_ONLY/partial-native boundary, and preserves
  state on invalid input. Existing calculated checkpoint profiles remain
  unchanged.
- Focused tests cover the native fixture reader, declared field joins and
  invalid-slot refusal, plus the directly affected l1_3 consumer. No aggregate
  suite is required.

## Dependent work and checkpoints

- **2305:** reconcile slot0/native load evidence, bind save-menu writer and
  reload path, and identify the free disposable slot. Background-safe unless a
  fresh runtime gate passes.
- **2306:** earn and independently reload the native save, or record the gate
  refusal and finish the static writer/reader binding without input.
- **2307:** decode the exact declared subset with positive controls and native
  before/after joins; stop before unsupported fields.
- **2308:** implement and verify the bounded ordinary l1_3 reader, or repair a
  reached consumer defect. Review and close honestly at the interval boundary.

## Boundaries

Disposable native runtime and existing calculated l1_3 consumer only. No
authoritative/legacy writes, native whole-world restore, new checkpoint schema,
Commander-close native parity, installed quest/Diary, commerce, generic save
support, Vega or optimization claim. Native parity is not inferred from port
success. User assistance is not required; a desktop-gate refusal does not block
the background work.

Latest review: `reviews/review-RE-C370.md`.
