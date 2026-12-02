<!-- re-reports {"cycle_id":"RE-C492","revision":1,"review_baseline":2631,"N":1,"execution_status":"bounded","authorized_starts":1} -->

# Active autonomous RE iteration reports

RE-C492 r1/G3: one slot0 readiness diagnostic, no attack. Pending verified
activation. Both plan baselines are 2631; 2632 is the only authorized start
and review deadline. No starts or reports yet and none carried over. The
zero-start C491 plan and reports are archived verbatim; no C491 reporter.

<!-- re-start {"iteration": 2632, "iteration_id": "Iteration2632", "cycle_id": "RE-C492", "started_utc": "2026-12-02T00:36:52.358624+00:00"} -->

<!-- re-report {"iteration": 2632, "iteration_id": "Iteration2632", "cycle_id": "RE-C492", "outcome": "partial", "body_sha256": "4f4b917dce1f1bce31fc7479b66631d267a3aeb405c8bbb61e0e5fd902e9b3b7"} -->
# Iteration 2632 — RE-C492 r1/G3 readiness diagnostic

One authorized start (`1/1`, N1). No attack, no input, no INT3, no game code
or data writes, no product change, no retry, no `/loop`.

## Preflight (synthetic, not native acceptance)

Eight isolated 32-bit scenarios against the actual observer binary, one row per
READY check (16 rows: 14 predicate checks, stability, arming):

| case | recorded result |
|---|---|
| full | two identical full passes -> `READY`, all 16 rows pass |
| noworld | first `world`; all 14 dependents `skip`, never pass |
| short | `capacity` outcome `short`, 2 bytes copied, 2 bytes unmapped |
| fail | `capacity` outcome `fail`, 0 bytes, Win32 299 |
| nobit22 | first `bit22` (byte 2, mask 0x40 clear) |
| nobit2 | first `bit2` (byte 0, mask 0x04 clear) |
| nokey | first `src_key` (row key 99 != 22) |
| nolife | first `tgt_life` (0 not > 0) |

Arming readback passed in every case; the entry slot (DR0=`0x1401bd41`) was
installed and cleared on the main thread. `preflight.json` pins sources and
binaries.

## One live observation

Pinned disposable `runtime/disposable/work` launch: DXWnd 13228, owned
GoldenLand.exe 17612, pinned `Server.dll` base `0x14000000`. Observer attached,
armed 27 threads with DR0=`0x1401bd41`, main thread DR7=1 (readback), and ran
959 readiness passes over 150 s. No calculator entry hit; no attack.

Stop reason `timeout`; first unconfirmed condition **`bit22`**, raw row:

    {"check":"bit22","kind":"read","expected":"bit 22 set (byte2 & 0x40)",
     "outcome":"ok","pass":false,"addr":67301178,"value":0,"extra":{"raw":"00"}}

Checks before it passed and the rows after it:

- `world` `0x14088dc4` = `0x041b4230` (nonzero, ok)
- `capacity` `world+0x256c` = 256 (ok)
- `table` `world+0x2564` = `0x041baeb0` (ok)
- `bitmap_struct` `world+0x2568` = `0x03f0ee80`; `bitmap_ptr` = `0x0402ef38` (ok)
- `bit22` byte `0x0402ef3a` = `0x00`; `bit2` byte `0x0402ef38` = `0x00`
- `table[22]` = 0 and `table[2]` = 0; row key/alive/LIFE checks `skip`

The five-value state signature was identical on every pass (`world:capacity:
table:bitmap_struct:bitmap_ptr` = `0x041b4230:256:0x041baeb0:0x03f0ee80:
0x0402ef38`), so no actor-table transition was observed during the window.

## Three distinct facts

- **Load attempt: unconfirmed.** The prompt shown by the observer is not a
  load. No operator acknowledgement file and no attributable runtime evidence
  of a slot0 read were captured.
- **Scene: not confirmed.** No bound scene identity exists in retained
  evidence, and the observed world lacks actors 22 and 2; actor presence is
  necessary only, never sufficient.
- **Capture READY: false.** Arming was verified on the main thread; the first
  unconfirmed READY condition is the source-actor occupancy bit `bit22`.

## Cleanup and limits

Debug registers were cleared with readback on the main thread (`dr0=0`,
`dr7=0`); threads that had already exited could not be reopened (state -1,
recorded, not hidden). No owned game/DXWnd process remained. `slot0.sav`
SHA-256 before/after and the authoritative source all stayed
`6c838fdb6a63f10bf54a4e6843a382313a9a9554a0a0df50c4502d96b41d3438`.

No load completion, scene identity, native combat, admission/parity or
measured optimization is established. The next useful step needs a separately
authorized load/observer pair; this run must not be repeated unchanged.
<!-- /re-report -->
