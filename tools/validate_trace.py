#!/usr/bin/env python3
import json
import sys

SCHEMA = "zlato2re.trace.v1"
REQUIRED = {
    "metadata": {"run", "fixture", "binary_sha256", "camera", "viewport", "door_state", "frame"},
    "registration": {"ordinal", "resource_id", "kind", "raw_pointer", "object_size", "snapshot"},
    "compare": {"left_ordinal", "right_ordinal", "left_kind", "right_kind", "left_key", "right_key", "result", "source"},
    "dispatch": {"phase", "ordinal", "kind", "entry", "args", "snapshot"},
    "object_window": {"ordinal", "base", "offset", "bytes", "fields"},
    "blit": {"caller", "entry", "mode", "ordinal", "resource_id", "source_rect", "dest_rect", "flags"},
}

if len(sys.argv) != 2:
    raise SystemExit("usage: validate_trace.py <trace.jsonl>")

counts = {}
with open(sys.argv[1], encoding="utf-8") as stream:
    for line_no, line in enumerate(stream, 1):
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            raise SystemExit(f"line {line_no}: invalid JSON: {exc}")
        if record.get("schema") != SCHEMA:
            raise SystemExit(f"line {line_no}: wrong schema")
        kind = record.get("type")
        if kind not in REQUIRED:
            raise SystemExit(f"line {line_no}: unknown record type {kind!r}")
        missing = REQUIRED[kind] - record.keys()
        if missing:
            raise SystemExit(f"line {line_no}: missing {sorted(missing)}")
        counts[kind] = counts.get(kind, 0) + 1

for required_type in REQUIRED:
    if not counts.get(required_type):
        raise SystemExit(f"missing record type {required_type}")

print("trace valid:", ", ".join(f"{key}={counts[key]}" for key in sorted(counts)))
