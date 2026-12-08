# RE-C574 r1/G3 — Partial; RE-C575 stays paused

**Close partial, 1/1 (2673).** The driver refused before launch: it requires the work save, immutable base and retained C520 backup all to match fresh `slot1.sav` (`52ab4d…`). Only work matches; base and backup retain `a52e2e…`. Zero game sessions, launches, input, captures, live directory or save/settings/HKCU writes. This was not a game refusal. [Evidence](../evidence/product-iteration-2673.json).

**Game-confirmed:** Nothing new. The retained [C530](review-RE-C530.md) manual shot consumed one bolt (50→49); it does not bind shot cost/AP or independently identify the hero's turn.

**Offline only:** Capture prepared but unexercised: 32-bit observer self-hit/re-arm, synthetic AP read, bolt/tip templates and negative controls passed the [battery](../runs/iteration2673-c574/offline.log); [build pinned](../runs/iteration2673-c574/build-pins.json). No same-request action/cost/AP/Server branch/bolt join or turn marker; no playable, admitted or PORT_ONLY addition, parity or measured speedup. G3/G4 stay partial; RL_24/P55/Diary stay parked.

**Pause:** One C574 result, then C575 accounting only. No carry-over, retry, relaunch or `/loop`. A separately authorized turn may require work=fresh SLOT, pin base and backup separately, and requalify before spending its own session. No action now.

**Timing:** Work/accounting 25m 16.431s (durable start to canonical report write). Closing-to-ready is separate in the [receipt](transitions/RE-C574-to-RE-C575.json) and excludes activation and reporting.
