#!/usr/bin/env python3
"""Extract exactly the address ranges declared by tools/address-manifest.json."""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from automation.host_paths import (
    assert_writable_target,
    is_within,
    project_relative,
    resolve_host_path,
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "evidence/client-disassembly-ranges.json")
    args = parser.parse_args()
    manifest = json.loads((ROOT / "tools/address-manifest.json").read_text(encoding="utf-8"))
    source_spec = manifest["disassembly"]
    source_root = resolve_host_path(source_spec["host_path_key"], must_exist=True)
    source = (source_root / source_spec["relative_path"]).resolve()
    if not is_within(source, source_root):
        raise SystemExit(f"disassembly input escapes configured {source_spec['host_path_key']}: {source}")
    if not source.is_file():
        raise SystemExit(f"disassembly input does not exist: {source}")
    address_re = re.compile(r"^([0-9a-fA-F]+):")
    lines = source.read_text(encoding="utf-8", errors="replace").splitlines()
    indexed = []
    for number, line in enumerate(lines, 1):
        match = address_re.match(line.strip())
        if match:
            indexed.append((int(match.group(1), 16), number, line))

    ranges = []
    for item in manifest["ranges"]:
        start = int(item["start"], 16)
        end = int(item["end"], 16)
        containing = [(address, number, line) for address, number, line in indexed if address <= start]
        extracted_start = containing[-1][0] if containing else start
        selected = [(address, number, line) for address, number, line in indexed
                    if extracted_start <= address < end]
        if not selected:
            raise SystemExit(f"missing instructions for {item['name']}: {item['start']}-{item['end']}")
        ranges.append({
            **item,
            "requested_start": item["start"],
            "requested_end": item["end"],
            "extracted_start": f"0x{selected[0][0]:x}",
            "boundary_mismatch": selected[0][0] != start,
            "source": project_relative(source),
            "line_start": selected[0][1],
            "line_end": selected[-1][1],
            "instructions": len(selected),
            "text": "\n".join(line for _, _, line in selected),
        })
    output = assert_writable_target(args.output, label="disassembly-range output")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps({"schema": "zlato2re.disassembly-ranges.v1", "ranges": ranges},
                   ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"wrote {output} ({len(ranges)} ranges)")


if __name__ == "__main__":
    main()
