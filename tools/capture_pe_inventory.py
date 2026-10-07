#!/usr/bin/env python3
"""Capture complete PE headers/imports/exports and ASCII/UTF-16 strings."""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from automation.host_paths import assert_writable_target, project_relative, resolve_host_path

MODULES = {
    "original": resolve_host_path("authoritative_zlato2", must_exist=True),
    "dxwnd": resolve_host_path("authoritative_zlato22", must_exist=True),
}
NAMES = ["GoldenLand.exe", "Client.dll", "Server.dll", "dare.dll", "protect.dll", "version.dll"]


def run(command):
    try:
        result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
    except OSError as exc:
        return {"command": command, "returncode": None, "stdout": "", "stderr": str(exc)}
    return {"command": command, "returncode": result.returncode, "stdout": result.stdout, "stderr": result.stderr}


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return {"path": project_relative(path), "size": path.stat().st_size, "sha256": h.hexdigest()}


def utf16le_strings(path):
    data = path.read_bytes()
    found = set()

    def expected(char):
        codepoint = ord(char)
        return 0x20 <= codepoint <= 0x7E or 0xA0 <= codepoint <= 0x24F or 0x400 <= codepoint <= 0x52F

    for alignment in (0, 1):
        run = []
        for offset in range(alignment, len(data) - 1, 2):
            char = chr(int.from_bytes(data[offset:offset + 2], "little"))
            if expected(char):
                run.append(char)
            else:
                if len(run) >= 4:
                    found.add("".join(run))
                run = []
        if len(run) >= 4:
            found.add("".join(run))
    strings = sorted(found)
    return {
        "method": "python raw UTF-16LE aligned runs, ASCII/Latin/Cyrillic ranges, min_length=4",
        "returncode": 0,
        "stdout": "\n".join(strings) + ("\n" if strings else ""),
        "stderr": "",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "evidence/pe-inventory.json")
    args = parser.parse_args()
    readobj = shutil.which("llvm-readobj") or "llvm-readobj"
    strings = shutil.which("llvm-strings") or "llvm-strings"
    result = {
        "schema": "zlato2re.pe-inventory.v1",
        "tools": {"readobj": readobj, "strings": strings, "utf16": "built-in Python fallback"},
        "modules": {},
    }
    for runtime, root in MODULES.items():
        for name in NAMES:
            path = root / name
            record = {
                "runtime": runtime,
                "name": name,
                "source": project_relative(path),
                "exists": path.is_file(),
            }
            if path.is_file():
                record["file"] = digest(path)
                record["pe"] = run([readobj, "--file-headers", "--sections", "--coff-imports", "--coff-exports", str(path)])
                record["strings_ascii"] = run([strings, str(path)])
                record["strings_utf16le"] = utf16le_strings(path)
            result["modules"][f"{runtime}:{name}"] = record
    output = assert_writable_target(args.output, label="PE inventory output")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {output}")


if __name__ == "__main__":
    main()
