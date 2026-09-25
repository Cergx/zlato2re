#!/usr/bin/env python3
"""Snapshot hashes for the native runtime and selected save fixtures."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = Path(r"E:\Games\zlato2")
DXWND = Path(r"E:\Games\zlato22")


def digest(path: Path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return {"path": str(path), "size": path.stat().st_size, "sha256": h.hexdigest()}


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
        "root": str(ORIGINAL),
        "files": collect(ORIGINAL, ["GoldenLand.exe", "Client.dll", "Server.dll", "dare.dll", "protect.dll"]),
        "saves": collect(ORIGINAL / "Saves", sorted(p.name for p in (ORIGINAL / "Saves").glob("*"))),
    },
    "dxwnd": {
        "root": str(DXWND),
        "files": collect(DXWND, ["GoldenLand.exe", "Client.dll", "Server.dll", "dare.dll", "protect.dll", "version.dll", "dxwnd.ini"]),
        "saves": collect(DXWND / "Saves", sorted(p.name for p in (DXWND / "Saves").glob("*"))),
    },
}
output = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "runtime/inventory.json"
output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"wrote {output}")
