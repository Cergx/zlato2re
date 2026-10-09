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
Arrow keys only nudge the port's debug position. Native movement, interaction
triggers, and dialogue progression remain unsupported. `--smoke` renders the
same scene/dialogue composition, checks visible frame changes, writes
project-local PNGs, and exits without launching GoldenLand.
