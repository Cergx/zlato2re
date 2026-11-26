<!-- re-plan {"cycle_id":"RE-C354","revision":1,"status":"active","type":"Paid placed-terminal persistence repair","global_milestone":"G5","baseline_iteration":2244,"review_baseline":2244,"N":3,"latest_review":"reviews/review-RE-C353.md"} -->

# RE-C354 r1 — Restore the ordinary paid P543 journey Save/Load

## Outcome and accounting

The foreground-free **nonwalking** placed terminal can save a closed,
authored P543 payment on the Commander-to-agent route as its documented
schema5 journey, load and continue from that paid state, and resume it
in a distinct terminal process. Do not replay the debit or synthesize
the agent's ledger. This repairs a player-visible save failure, not
another cave proof or a new persistence system.

Cycle/review baseline 2244, interval 0/3, cycle 0/10. First 2245; review
by 2247/before 2248. After verified transition, reporter acknowledgement
and live workflow/ownership/STOP gates, record
`python tools/re_workflow.py begin --iteration 2245` before substantive
work. All C353 starts and reports remain in their archive.

## Necessary reuse and dependent work

1. Follow the actual nonwalking `save` call to
   `PlacedSession._checkpoint_profile()` and `PlacedSession.save()`;
   use the red named cases in `runs/iteration2242-c353/placed-terminal.log`,
   not another broad reproduction. Trace the exact `paid_l10` dispatch
   and the existing schema5 writer and reader. Compare the graphical
   spatial caller in `replay/input_play.py` and its explicit
   `walk_save_paid_l10_position` use. The working spatial paid writer
   is not the nonwalking writer. Do not infer a common cause for
   downstream missing-output cases without the join.
2. Keep the schema5 paid producer in the ordinary nonwalking Save
   route and preserve its existing reader, reconstruction and resource
   checks. Repair the dispatch at the owning boundary; keep spatial
   paid admission/Save/Load, unpaid journeys and unsupported guardian,
   quest/party/open-page guards intact. No dropped script owners,
   fallback write on error, or compatibility shim. When the source
   supports the repair, implement and smoke the actual changed consumer
   in the same iteration; a study/fixture alone is not acceptance.
3. Exercise the bounded data lifecycle via the normal
   `python -m replay.placed_terminal` line consumer: Commander
   `(210,125)` and offered 7629; packaged `travel L10_2` and P543
   `(158,283)`; authored payment chain already consumed by
   `tests/test_placed_terminal.py` and documented in `replay/README.md`.
   Use emitted offers and unique files under the current run, preserving
   raw input/output and post-write bytes. Verify the existing named
   paid regressions and one unaffected producer/reader control; update
   incidental byte-length assertions only where they obscure the
   actual schema/identity/ownership contract. A full matrix is not
   the first check.

## Observable acceptance

- In one held terminal, write the earned unpaid Commander state and the
  earned paid agent state to distinct paths. The paid file is schema5
  at exact `L10_2_e_L10_1` and P543, with Hero `812×995 + 532×1` and
  only the live P543 `MON_1_0_1=5` ledger. The unpaid state has
  `812×1000 + 532×1` and no move ledger. Observe named successful
  writes and compare decoded payload to the live readout; no fixture
  owner assignment or passing on an absent/stale output.
- Load unpaid over paid, then the paid file over unpaid through the
  actual `load` command. Read each restored identity, owner, ledger,
  committed state and adopted path before opening dialogue. Open the
  actual restored P543 page and perform an offered continuation
  without re-earning the payment. Verify one invalid-document or
  open-page Load refusal at the command boundary preserves the live
  target/progress/path and the valid files; retry the valid file in
  the same session. Save As writes and adopts the requested new path
  without changing either original.
- An independent OS process `--resume-checkpoint` consumes the exact
  paid bytes with the documented invocation, uses the actual resumed
  P543 offer, and does not reapply the move. Scoped existing paid
  round-trip/Restart and unaffected-profile regressions pass; no new
  claim for the full suite without executing it.

## Gates and exclusions

PORT_ONLY. No new schema, native or graphical parity, spatial paid
profile expansion, commerce, quest installation, cave finalizer or
unrelated save matrix rewrite. Foreground-free; protect configured
inputs and keep intentional writes project-local. Review at N or
earlier only on achieved outcome, material invalidation, necessary
protected-file change or repeated equivalent failures without a useful
in-plan alternative. No new user prerequisite; `UA-C023-ATTACH`
optional/deferred; `UA-OMO-VERSION` fulfilled.

Latest review: `reviews/review-RE-C353.md`. Default verifies and applies
`reviews/transitions/RE-C353-to-RE-C354.json`, then awaits the single
closed C353 reporter and acknowledges it before 2245.
