<!-- re-plan {"cycle_id":"RE-C335","revision":1,"status":"active","type":"Connected Journey checkpoint","global_milestone":"G5","baseline_iteration":2214,"review_baseline":2214,"N":4,"latest_review":"reviews/review-RE-C334.md"} -->

# RE-C335 r1 — Save and resume exploration inside l21_2

## Outcome and accounting

Save an actual reached cave position after walking from `L21_2_e_L10_5`.
Restore it from a different live state and from the ordinary Commander
graphical launcher, then continue via the live return to l10_5. Preserve
the earned Commander reward, wallet and P551 contact. The new outcome is
continuing a cave visit after leaving it or closing the launcher, not
repeating the C334 travel-only proof. Cycle and review baseline 2214;
N4, next 2215, review by 2218 before 2219. Begin durably before substantive
work; ten unique starts is the hard ceiling, including failed starts.

## Dependent work

1. Bind the new writer/reader contract to the closed earned C334 arrival:
   `l10_5/tg_exit_L21_2.scr/l21_2`, `L21_2_e_L10_5` cell `(95,338)`,
   direction 0, origin Commander `l10_1@(210,125)`. Reuse the C333
   schema20 input `6d5445e7e1f262427574d98c4366289a9edef2fc0b8f0c9bb728eab41d9046a2`
   at `runs/c255-acq-20261120T215302Z-19904-723200/commander-progression-shots/c333-l10_5.journey`
   and `runs/iteration2214-c334/preflight.json`. Use ordinary resume/Take
   to reach the cave, then a real map action to a safe non-entry
   position; the retained three-step endpoint is a lead, not a fixed
   saved XY. Trace the source-inspected Save fallback to its actual
   refusal once; do not replay earlier Commander/P551, injected Take
   faults or C333 Save/Load acceptance.
2. Add the single bounded closed cave checkpoint contract through the
   existing atomic writer, validated payload readers, resource identity
   and staged scene/frame publication. Reuse the exact owner-occurrence
   and scalar validation where their semantics match. Bind the exact
   installed entry and footprint-clear position, Commander origin,
   live scene resources and the carried state; refuse wrong geometry,
   foreign origin and unsupported state instead of substituting an
   entry. Keep schema20 bytes and semantics compatible. Use the same
   validated payload through profile dispatch, held install and
   Commander graphical startup; hook up profile routing wherever it
   advertises support, without admitting unrelated launchers. No
   generic schema engine or per-edge save matrix.
3. Verify the fitted Journey controls only after using a fail-closed
   acquisition route. Gate before each root/Toplevel, focus, action,
   wait/pump and capture; identify owned HWND/PID before focus or
   effect, verify foreground at relevant boundaries and stop on input
   or target loss. Do not carry over C334's force-focus/pump before
   validation or desktop-rectangle capture as a target-window guarantee.
   Background packaged work can proceed if desktop gates deny; a skip
   is not consumer acceptance.

## Intended consumer acceptance

- From the earned arrival, finish a nonzero cave walk and use **Save
  journey** to a new project-local path. The file records the actual
  stopped XY, exact authored cave entry and Commander origin, exactly
  `532×1` and `812×1000`, `L12_Colonel_povtor=1.0` and
  `L13_female1_povtor=1.0`. No seeded state or direct encoder fixture
  for the positive path.
- Leave the cave through `tg_exit_L10_5.scr` to the already supported
  `L10_5_e_L21_2`; held **Load journey** of the earned cave file installs
  the saved non-entry XY, cave map, current controls, closed state and
  progress. A separate graphical Commander invocation with ordinary
  `--resume-checkpoint` consumes the same document and publishes the
  same cave state, then takes the live reciprocal row with progress
  intact. Bind consumed bytes to the writer and distinguish same-process
  GUI invocation from separate-process verification.
- In the held consumer, decline one modified copy whose cave entry does
  not match the packaged edge; establish that the identity check, not a
  missing file or parser failure, is reached. Join live frame, selection,
  inspected state and both files before/after refusal; load the untouched
  earned file from the same panel. Exercise only changed contracts; do
  not run a broad suite without an observed regression that warrants it.

## Limits and review

- PORT_ONLY; no arbitrary cave admission, new level edge, l10_5
  return-side save profile, general world save, native/captured parity,
  D551 or quest/AI claim. If the exact source or footprint fails, keep
  the concrete refusal; no substitute geometry or proof-only finalizer.
- Review at N or early on achieved outcome, material invalidation,
  necessary protected-file change, or repeated equivalent failure with
  no useful in-plan alternative. Repair local methods in-cycle.
- No user prerequisite; `UA-C023-ATTACH` remains optional/deferred and
  `UA-OMO-VERSION` fulfilled. Honor STOP, mode, ownership and immutable
  inputs.

Latest review: `reviews/review-RE-C334.md`. Verify specialist execution
and `reviews/transitions/RE-C334-to-RE-C335.json`, align STATE, activate
and acknowledge one verified C334 reporter before beginning 2215.
