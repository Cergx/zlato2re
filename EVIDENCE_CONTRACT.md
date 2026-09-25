# Evidence contract

Every conclusion needs an evidence path:

```text
claim -> function/address range -> trace record -> replay check -> status
```

## Statuses

- `PROVEN`: direct disassembly or reproducible native trace.
- `SUPPORTED`: multiple observations agree, but no direct write/read proof.
- `INFERRED`: useful working model, not a fact.
- `OPEN`: unresolved.
- `REJECTED`: contradicted by a trace.

Never upgrade `INFERRED` to `PROVEN` because a port screenshot looks plausible.

## Stable trace identity

Raw pointers are diagnostic only. Golden comparisons use:

- scene id;
- frame ordinal;
- registration ordinal;
- resource id/name;
- kind;
- comparator key;
- entrypoint;
- normalized object snapshot.

Addresses may be recorded, but must not identify an object across runs.

## Required fixed variables

A frame comparison must record:

- native executable/DLL hash;
- scene and level;
- camera offset;
- viewport size and scale;
- door state;
- actor world positions;
- animation/action/frame indices;
- render frame ordinal;
- output image hash;
- trace file hash.

## Evidence layout

```text
evidence/<fixture>/<run>/metadata.json
evidence/<fixture>/<run>/queue.jsonl
evidence/<fixture>/<run>/objects.jsonl
evidence/<fixture>/<run>/frame.png
evidence/<fixture>/<run>/notes.md
```

Keep raw captures immutable. Derived files must include `derived_from`.
