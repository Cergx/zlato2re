# Iteration1406 — C086 shared-generation contract and joined terminal acceptance

Outcome: COMPLETED. Start4/10; r2 interval1/3. All five C086r2 consumer gates passed; request early review before Iteration1407.

The existing terminal now uses the shared initial-dismissal/reentry predicates and `DialoguePresentation.receive`/clear contract. Ordinary reply, close, and retained-repeat transitions keep delivery/cache/mirror generations synchronized. An earlier joined attempt exposed stale IDs on reply/close/repeat; fixed before final acceptance and covered by a permanent regression.

An ordinary spawned child (PID17952) invoked `replay.kotar_terminal.main` with finite stdin/stdout in one process. Joined acceptance passed22/22: two same-owner/source reentry cycles, refusals, exact shared `dismiss_port_only` ConnectionError restoration and same-command retry with unchanged full snapshot, generated farewell, item1019×1, dated Journal482, retained321A close without duplicates, synchronized IDs at every boundary, unchanged finite pins, exit0, and no autosave. `python -B tests/test_kotar_terminal_checkpoint.py`:49 tests OK, including the new generation regression. README contract updated.

Calculated PORT_ONLY terminal behavior only; no game launch or native dialogue/cancellation/audio claim. Evidence: `evidence/product-iteration-1406.json`, ledger `C086_ITER1406_JOINED_ACCEPTANCE`, `runs/iteration1406-c086-joined/`. Project remains incomplete. Next: verified early `re-strategist @slow` review; continue under its executable decision.
