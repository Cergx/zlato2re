# RE-C492 r1/G3 final review — close partial at 1/1

**Decision: `close_partial` → RE-C493 r1/G3/N1, paused administrative handoff.** C492 was the single authorized slot0 readiness diagnostic (both baselines 2631, N1, sole start and review deadline 2632). Iteration 2632 finished `partial` (body sha `4f4b917d...`); no starts carry over. C491 stays a zero-start administrative supersede without reporter. One verified C492 reporter is required after C493 activation; C493 has no reporter.

## Verified behavior and limits

The eight-case synthetic preflight against the actual observer binary passed: full→READY; noworld→first `world` with 14 dependent `skip`s; short→`capacity` outcome `short`, 2 bytes; fail→`capacity` outcome `fail`, Win32 299, 0 bytes; nobit22/nobit2/nokey/nolife each stop at their predicate. 16 rows per pass, arming readback in every case. Synthetic qualification only, not native acceptance.

One pinned disposable launch (`runtime/disposable/work`): DXWnd 13228, game 17612, `Server.dll` base `0x14000000`, 27 threads armed (main DR0=`0x1401bd41`, DR7=1 with readback), 959 readiness passes over 150 s, no calculator entry hit, stop `timeout`. First unconfirmed READY condition `bit22`: byte `0x0402ef3a` (`addr` 67301178) = `0x00`. Passing before it: world `0x041b4230`, capacity 256, table `0x041baeb0`, bitmap_struct `0x03f0ee80`, bitmap_ptr `0x0402ef38`. `bit2` byte also `0x00`; `table[22]=table[2]=0`; the five-value state signature never changed, so no actor-table transition was observed.

Three facts stay distinct: load attempt `unconfirmed` (observer prompt only, no operator acknowledgement, no attributable runtime evidence of a slot0 read); scene `confirmed:false` (`identity_bound:false`); capture READY false. Cleanup verified: main-thread DRs cleared with readback, exited threads recorded state -1, no owned processes remained, `slot0.sav` and authoritative source both `6c838fdb...`. No retry, no product change, no `/loop`.

## Why partial, and what a follow-up would need

The diagnostic answered C490's open question at the gate level — the blocker is the source-actor occupancy bit, not an unidentified condition — but with an unconfirmed load and no scene identity, slot-load completion versus an unloaded-but-present world cannot be distinguished. No native combat, admission/parity or measured optimization. This run must not be repeated unchanged. A separately authorized follow-up would need attributable load evidence (a logged slot0 read) or an operator-acknowledged load before observation; it is not scheduled, and no second launch is authorized here.

Evidence: `evidence/product-iteration-2632.json`; report `runs/iteration2632-c492/iteration-report.md`; analysis `runs/iteration2632-c492/live/analysis.json`; preflight `runs/iteration2632-c492/preflight.json`.

## Default handoff

Independently verify and bind the specialist result to the pending C492 review, verify `reviews/transitions/RE-C492-to-RE-C493.json`, align STATE and activate the C493 handoff. Expect `activated` with pending C492 reporting. Dispatch exactly one verified `@task` C492 reporter using `reviews/archive/RE-C492/reporter-inputs.json` with freshly sampled parent-clock `recorded_utc`; acknowledge it, then remain paused. No C493 reporter, new start, second launch or `/loop`.
