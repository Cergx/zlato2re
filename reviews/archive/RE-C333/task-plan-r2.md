<!-- re-plan {"cycle_id":"RE-C333","revision":2,"status":"active","type":"Placed excursion persistence","global_milestone":"G5","baseline_iteration":2211,"review_baseline":2212,"N":1,"latest_review":"reviews/review-RE-C333-r1.md"} -->

# RE-C333 r2 — Enforce exact Hero rows on the closed l10_5 visit

## Outcome and accounting

Let a player pause after the placed P551 reply and resume the same closed l10_5
visit, with earned Commander progress intact and the authored return usable.
The end state is ordinary playable persistence, not an exported fixture or a
new proof run of C332. The r1 earned route works in generated/invoked Tk.
This revision fixes a profile-scope defect, not a new feature: a duplicate
valid owner row passes the current set comparison. Cycle baseline 2211;
review baseline 2212, N1. Next and review by 2213 before 2214. Preserve the
completed 2212 start/report; hard max ten unique starts including failures.
Durably begin before substantive work.

## Dependent work

1. Start from the retained 2212 earned schema20 document. Check both the Save
   path and exact profile encoder/decoder in `replay/placed_checkpoint.py`.
   `_l10_5_owner` discards multiplicity via a set, while `_decode_owner_block`
   preserves every decoded row. A duplicate valid `812×1000` row therefore
   need not fail the current guard. Require exactly one `532×1` and one
   `812×1000` row in either order on encode/decode. Keep item-template checks,
   atomic writer, selected-payload handoff and authored entry/clear-XY checks.
   Use one profile invariant rather than another drifting precheck. Do not
   change other owner schemas or silently coalesce rows.
2. Fit one ordinary Journey run to verify this correction and the existing
   playable scope. Use a project-local copy of the real document with only a
   valid owner row duplicated. Exercise the writer guard with a focused
   non-desktop boundary check; the mutated file must fail for owner
   multiplicity, not entry, parsing, resource identity or a harness skip.
   Reuse the demonstrated earned route and omit the old C331/C332 Take faults.
3. Before launching, gate root/Toplevel creation, focus, widget actions,
   waiting/pumping and target-window capture. Bind target HWND/PID and
   foreground where each effect requires it; stop at first input/foreground
   loss. Use one fitted current-consumer check, not a full suite or broader
   proof/harness rewrite. Background codec checks may proceed if desktop is
   unavailable, but do not count a skip as UI acceptance.

## Intended consumer acceptance

- Earn Commander, take the exact outward edge and close P551's offered 568 in
  l10_5. Use `Save journey` there. Observe the new file at the selected path
  with exact entry/XY, origin, owner and both scalars; no open page. Establish
  a visibly different live state by ordinary play (e.g. take the authored
  return before Load). Load the saved file on the held panel and observe the
  restored l10_5 map, actor/exit controls and exact progress before any action.
- Start a separate actual graphical `--resume-checkpoint` invocation from the
  same earned file and observe the equivalent first Commander Journey state.
  On both restored routes use the live `tg_exit_L10_1.scr` row and ordinary
  Take to `L10_1_e_L10_5` at `(174,1282)`; verify the owner and both scalars
  carry through without regrant or loss. A hand-created document, a direct
  deserialize alone or a UI label with no installed scene is not acceptance.
- Exercise one reached preparation failure on held Load of the real file.
  Require a visible refusal, unchanged inspected live state/selection/frame
  and file bytes, then immediate same-file Load retry. Reject a wrong exact
  entry under this profile; keep existing l10_2/returned profile semantics.
- New distinguishing case: a schema20 copy with two individually valid
  `812×1000` rows must refuse held Load with no live inventory or view
  change. Compare owner/scalars, level/entry/XY, visible exit selection
  and installed frame, and valid/invalid file bytes before/after. Then
  Load the unmodified earned file on that same panel and take the live
  return. Keep the existing valid separate graphical-reader/return case
  in the fitted run and label in-process argv invocation as such. For the
  preparation fault above, compare the visible selection before any pump
  can hide a publication change. Prove no duplicate row is serialized by
  the schema20 writer path; do not add a second profile or a general checker.
  No broad fault matrix and no replay of the C331/C332 Take faults.

## Limits and review

- PORT_ONLY; no arbitrary l10_5 saves, open dialogue save, second return save
  profile, new quest/equipment effects, D551, lost entrance, native world/save
  parity or captured/admitted promotion. Do not reopen C323/C324 proof gaps.
- Follow STOP/mode/ownership and immutable input boundaries. Gate live
  desktop work before root/Toplevel creation, focus transfer, actions,
  waits/pumps and capture; verify target HWND/PID and foreground at applicable
  effect boundaries, and abort on user activity or loss of the verified
  target. A skip is not UI acceptance. Keep generated Tk, physical input and
  native evidence separate.
- Repair local methods in-cycle. Review at N or earlier only on achieved
  outcome, material invalidation, necessary protected-file change or repeated
  equivalent failure with no useful alternative. No user prerequisite;
  UA-C023-ATTACH optional/deferred, UA-OMO-VERSION fulfilled.

Latest review: `reviews/review-RE-C333-r1.md`. Verify specialist execution,
then `verify-revision` and `revise` using
`reviews/transitions/RE-C333-r1-to-r2.json`. No cycle activation, report
reset or reporter. Recheck the live gates before beginning 2213.
