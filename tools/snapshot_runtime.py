#!/usr/bin/env python3
"""Snapshot hashes for the native runtime and selected save fixtures."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from automation.host_paths import assert_writable_target, project_relative, resolve_host_path

ORIGINAL = resolve_host_path("authoritative_zlato2", must_exist=True)
DXWND = resolve_host_path("authoritative_zlato22", must_exist=True)
DXWND_RUNTIME = resolve_host_path("authoritative_dxwnd", must_exist=True)


def digest(path: Path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return {"path": project_relative(path), "size": path.stat().st_size, "sha256": h.hexdigest()}


def collect(root: Path, names):
    result = {}
    for name in names:
        path = root / name
        if path.is_file():
            result[name] = digest(path)
    return result


payload = {
    "generated_by": "tools/snapshot_runtime.py",
    "original": {
        "source_key": "authoritative_zlato2",
        "root": project_relative(ORIGINAL),
        "files": collect(ORIGINAL, ["GoldenLand.exe", "Client.dll", "Server.dll", "dare.dll", "protect.dll"]),
        "saves": collect(ORIGINAL / "Saves", sorted(p.name for p in (ORIGINAL / "Saves").glob("*"))),
    },
    "dxwnd": {
        "source_key": "authoritative_zlato22",
        "root": project_relative(DXWND),
        "files": collect(DXWND, ["GoldenLand.exe", "Client.dll", "Server.dll", "dare.dll", "protect.dll", "version.dll", "dxwnd.ini"]),
        "saves": collect(DXWND / "Saves", sorted(p.name for p in (DXWND / "Saves").glob("*"))),
    },
    "dxwnd_runtime": {
        "source_key": "authoritative_dxwnd",
        "root": project_relative(DXWND_RUNTIME),
        "files": collect(DXWND_RUNTIME, ["dxwnd.exe", "version.dll", "dxwnd.ini"]),
    },
}
output_arg = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "runtime/inventory.json"
output = assert_writable_target(output_arg, label="runtime inventory output")
output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"wrote {output}")
