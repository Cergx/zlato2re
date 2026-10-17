from __future__ import annotations
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = Path(__file__).resolve().with_name("run_native_journal.py")
suffix = os.environ.get("ITER986_ATTEMPT", "")
if not re.fullmatch(r"[a-z0-9-]{1,32}", suffix):
    raise SystemExit("Set ITER986_ATTEMPT to a fresh lowercase run suffix (for example: attempt3).")
component = f"iteration986-kotar-journal-{suffix}"
target = ROOT / "runs" / component
if target.exists():
    raise SystemExit(f"Refusing to reuse existing run output: {target}")
source = BASE.read_text(encoding="utf-8")
old = '"iteration986-kotar-journal-attempt1"'
if source.count(old) != 2:
    raise RuntimeError(f"expected two run-component references, got {source.count(old)}")
source = source.replace(old, repr(component))
namespace = {"__name__": "__main__", "__file__": str(Path(__file__).resolve())}
exec(compile(source, str(BASE), "exec"), namespace)
