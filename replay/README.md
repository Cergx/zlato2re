# Portable replay and validation

This directory must not depend on x86 ABI, Windows headers, Client.dll, or live pointers.

Inputs are immutable JSONL traces described by `TRACE_SCHEMA.md`. The first tool should validate schema, normalize object identity, print phase-7 order, and flag changes in `(resource_id, ordinal, kind, key, entry)` between runs.

Keep renderer work separate. A replay renderer is allowed only after the recorder has produced a stable trace and the object/compositor contract is documented as `PROVEN` or `SUPPORTED`.

## First runnable port slice

From the repository root:

```text
python -m replay.input_play --play
python -m replay.input_play --smoke --output runs/<run-id>/playable-smoke
```

The viewer resolves immutable archives through `automation.host_paths`, opens
`l1_3` at a display-fitting default scale, and renders its resource-backed
actors with the port player sprite. The visible “Show captured Kotar
checkpoint” button (or `D`) cycles two captured type-12 checkpoints; “Quit
viewer” (or `Q`) exits. Text and reply keys come from the captured records and
SDB; this is a checkpoint viewer, not execution of the native dialogue VM.

`python -m replay.input_play --play l93_4` exposes the existing PORT_ONLY
outside-to-placement walk and level-wide text-candidate panel. In either mode,
`V` or “Show inventory preview (PORT_ONLY)” toggles a static `inv_gui.scr`
grid preview. Its 55px slot tiling is STRONG_INFERENCE, not an exact native
divisor proof; item art is shown in a separate sample strip and is not player
inventory. Ownership, equipment, selection, and native item-click semantics
remain UNKNOWN. Arrow input and the `l93_4` movement/proximity/text joins are
PORT_ONLY. The headless `--smoke` remains pinned to record-backed `l1_3`
checkpoints and exits without launching GoldenLand.

For levels with SEF `scr_inv` entries, such as `l6_2`, `--play l6_2` adds a
“Show SEF inventory preview (PORT_ONLY)” button. It renders `trade.scr` object
rectangles and one resource-art state per object, then lists the first SEF-
linked `.inv` rows as raw IDs and numeric tuples. This resource join does not
establish that the person is a merchant or that rows are owned/current stock.
Numeric-field meanings, ownership, selection, price/quantity, and buy/sell
transaction behavior remain UNKNOWN; static art state/compositing is PORT_ONLY.

## Read-only save slots

Every viewer mode exposes “Browse save slots (READ_ONLY / PORT_ONLY)”. It reads
numeric `slot*.sav` files from the configured authoritative game `Saves`
directory through `save_reader.py`, and renders the static button art declared
by `save_load_menu.scr`. The browser shows each filename, its verified
`BT_SCRN` world tag, the count of verified `BT_PNAME` records, and their raw
record names. It does not parse other world/party fields or implement native
slot selection, load, save, timestamps, or mutation.
