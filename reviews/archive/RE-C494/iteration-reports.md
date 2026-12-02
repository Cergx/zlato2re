<!-- re-reports {"cycle_id":"RE-C494","revision":1,"review_baseline":2632,"N":1,"execution_status":"bounded","authorized_starts":1} -->

# Active autonomous RE iteration reports

RE-C494 r1/G3: one ack-bound slot0 session, at most one manual strike.
Pending verified activation. Both plan baselines are 2632; 2633 is the
only authorized start and review deadline. No starts or reports yet and
none carried over. The zero-start C493 plan and reports are archived
verbatim; no C493 reporter.

<!-- re-start {"iteration": 2633, "iteration_id": "Iteration2633", "cycle_id": "RE-C494", "started_utc": "2026-12-02T01:07:06.830291+00:00"} -->

<!-- re-report {"iteration": 2633, "iteration_id": "Iteration2633", "cycle_id": "RE-C494", "outcome": "partial", "body_sha256": "3971166e1649ec15ef738d5f77c366dacef1103adff0df9e431381efa97f1a46"} -->
# Iteration 2633 — RE-C494 r1/G3, one acknowledged session

One authorized start (`1/1`, N1). One launch, one manual Quick Save load, one
manual strike. No retry, no synthetic input, no INT3, no game writes, no
product change, no `/loop`.

## Preflight (synthetic, not native acceptance)

Ten isolated 32-bit cases against the actual Phase A binary: full `READY` with
an attack signal; `world`/`bit22`/`bit2`/`src_key`/`tgt_life` per-predicate
stops; dependent checks `skip` after a null world; `short` read (2 bytes) and
`fail` read (0 bytes, Win32 299) distinguished. Two live-like cases proved the
acknowledgement gate: a matching nonce produced `LOAD_ACK`, `SCENE_SNAPSHOT`,
no readiness rows before the acknowledgement, and the distinct `ATTACK_ALLOWED`
signal; a wrong nonce was rejected (`ACK_REJECTED`), produced no scene snapshot
and did not start readiness. Phase B is the C490 binary pinned at
`f3e713120d29520a8d3b5abe5f9387a085144eea597c6c5170e6ee2aa48e637c`.

## Signals kept separate

- `LOAD_ALLOWED` at 01:09:05Z, nonce `d39ca9cef3a31852`, 17 threads armed.
- Operator loaded the Quick Save and confirmed hero and Kotar; the bound
  acknowledgement was written at 01:09:58.86Z and consumed at `ack_ms=53513`.
- `SCENE_SNAPSHOT` at acknowledgement: world `0x03fd4230`, capacity 256,
  table `0x03fdaeb0`, bitmap struct `0x03d2ee80`, bitmap `0x03e4ef38`,
  32-byte occupancy `FFFF7F00…` (bits 0–22 set), row 22 key 22 flags 66,
  row 2 key 2 flags 66 LIFE 92.
- The READY window (90 s) started only at the acknowledgement; no readiness
  rows were emitted before it.
- `ATTACK_ALLOWED` at 01:09:59.28Z after two identical full passes
  (signature `66929200:256:66956976:284067672:277395008:22:66:2:66:92:…`;
  all 16 checks pass, main thread entry slot armed at `0x1401bd41`).

## One Strike

Phase B attached in the same live session (PID 10604), armed and reported
`ready.json` with the same world/table/source/target pointers; the attack
signal was written only then. One ordinary attack was performed.

Captured points: `CALL_CALC` and `RET_CALC` only (tid 10280, frame 1765748,
buffer 1765800, target `0x1088b640`). `RET_CALC` returned
`[22, 2, 68, 0, 0]` (`0x44`, magnitude 0); `DRAW_BEGIN` was never reached, so
no RNG draw, no factor and no pre-add operands exist. The operator confirmed
the character missed. `expected_magnitude` is null, `match` is null,
`normal_event` is false (`0x400` absent), `missing_or_unsupported:
missing DRAW_BEGIN`. The consumer was not armed because the pre-OR point was
not reached; its absence is not evidence about damage.

This is the documented zero-magnitude/miss shape, not a damage roll. The
missing arithmetic inputs from C490 remain unobserved and no forecast could be
compared with `event[3]`. No second strike was attempted or allowed.

## Cleanup and limits

Debug registers were cleared with readback on the main thread (`dr0=0`,
`dr7=0`); one already-exited thread could not be reopened (state -1).
No owned game/DXWnd process remained. `slot0.sav` SHA-256 before/after and the
authoritative source stayed
`6c838fdb6a63f10bf54a4e6843a382313a9a9554a0a0df50c4502d96b41d3438`.

No damage arithmetic, admission, parity or optimisation is established. A
future attempt needs a separately authorized session whose strike actually
reaches the draw path; this session must not be repeated unchanged.
<!-- /re-report -->
