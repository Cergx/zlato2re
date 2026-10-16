# Bounded native P382 equipment-request observation

From the repository root, with a **new** run ID:

```text
python tools/observe_p382_equipment_request.py --run-id iteration946-p382-request-02
```

The runner performs ordinary native input and passive memory sampling. It does not
supply actor/script/item state, invoke dialogue functions, arm a debugger, select
another reply, or infer rewards. `--run-id` is its only experiment parameter.
An existing run manifest/observation is not overwritten.

## Prerequisites

- Standing authorization and live `USER_AWAY_RUNTIME_ALLOWED` mode; Windows x64
  running the configured WOW64 game. Do not run while the user owns the desktop.
- Ignored `local/host.json` resolves project, immutable inputs and disposable
  runtime through `automation.host_paths`. Prepared project-local base/work copies
  must satisfy the existing lifecycle checks. Never launch from protected roots.
- No preexisting GoldenLand/DXWnd process. The existing controller refuses that
  case; it must not terminate a foreign process to make the experiment possible.
- Preserve the committed Iteration945 navigation sources and reference image:
  `runs/iteration945-p382-native-motion/drive.py`,
  `runs/iteration945-p382/drive.py`, and
  `runs/iteration945-p382-native-motion/screenshots/p382-final-dialogue.png`.
- Existing dependencies are reused, not replaced: Iteration940 slot0 observer and
  settled hold; Iteration901 passive identity reader; controller under
  `runs/20261009T141408.749362Z-input-object-7c9a13f2/`; Iteration934 numeric-registry
  sampler; Iteration885 direct-bitmap owner/item sampler; current native menu and
  lifecycle tooling. The plan records the direct source hashes.

## Exact action and gates

1. Reuse the established menu/slot0 route: holds at `(770,235)`, `(210,130)`,
   `(618,693)`, with owned-foreground and screenshot-content gates.
2. Resolve the unique Server actor named `Hero` at key22 and exact
   `L1_2.P382_Weaponary_Leader` at key1, joined to occupied Client ID1.
3. Reuse successful Iteration945 navigation: native relative mouse motion plus
   exact viewport boundary `(0,300)` when the target is off the left side;
   0.25-second hover and 0.10-second recenter. Record actual camera changes, up to
   30 steps. This combination worked; necessity of either component alone was
   **not** isolated. Do not repeat camera diagnosis as a new milestone.
4. Derive only a candidate from current Client/camera coordinates. Scan locally
   until native hit pointer equals the exact current Client ID1 object. Recheck
   identity and foreground. The actor click is a settled 0.35-second hold with
   pointer equality immediately before, during and before release.
5. Observe at most45 seconds of progressing native approach, stopping earlier on
   12 unchanged quarter-second polls (about3 seconds plus sampling time) without
   dialogue. Require active dialogue/caller22.
6. Capture named slots and both current/equipment owner handles for Hero22,
   P382key1 and P618key5. Owner keys resolve through the native owner map;
   owner slots are registry indices guarded by **direct** bitmap pointers. Keep
   raw item bytes, stability, kind, reference and signed amount. An unresolved
   owner is not reported as an empty inventory.
7. Immediately revalidate the initial dialogue against the committed native text
   crop `(208,523,720,588)`: 1024×768 client, mean absolute luma difference <2 and
   changed-over8 fraction <0.03. Require the same active generation/script/caller
   before and after the pre-input snapshot. Named `LastPhrase` is **not** the
   currently displayed phrase: Iteration946 found0 while this panel was open.
8. Send exactly one normal move-then-hold at `(440,574)`, 6 relative moves,
   0.35-second hold, on visible row2:
   `Да. Могу ли я получить какое-нибудь вооружение?` (exact SDB text2036).
   This text match is not a captured Type12 reply-ID record.
9. Capture resulting screenshots, dialogue context, named values and owner/items
   after1 second and again4 seconds later, plus sampling time. Send no subsequent
   reply. Sampling timestamps preserve the actual interval.

## Outputs and cleanup

All controllable outputs stay under `runs/<run-id>/`: full `console.log`,
`request-plan.json`, `request-observation.json`, navigation/identity observations,
PNG screenshots, runtime manifest and changed game/DXWnd artifacts. Console output
is one short status/path record. `OBSERVED` means the one input and capture
completed, not that a particular quest/item effect occurred.

The inherited `finally` cleanup preserves changed runtime artifacts before reset,
closes only verified owned processes, restores HKCU, resets disposable work and
checks baseline hashes. Require `CLEANED`, empty cleanup errors/remaining processes,
`hkcu_restored=true`, baseline match and `external_writes=false`. No instrumentation
is installed by this runner. If two materially equivalent attempts fail, stop and
change method; do not extend timing or rediscover the admitted route.

Detailed outcomes and remaining semantic limits: `evidence/product-iteration-946.json`.
The first attempt's unsupported LastPhrase guard failed before any reply input;
its exact source and complete logs remain in `runs/iteration946-p382-request/`.
