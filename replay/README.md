# Portable replay and validation

This directory must not depend on x86 ABI, Windows headers, Client.dll, or live pointers.

Inputs are immutable JSONL traces described by `TRACE_SCHEMA.md`. The first tool should validate schema, normalize object identity, print phase-7 order, and flag changes in `(resource_id, ordinal, kind, key, entry)` between runs.

Keep renderer work separate. A replay renderer is allowed only after the recorder has produced a stable trace and the object/compositor contract is documented as `PROVEN` or `SUPPORTED`.
