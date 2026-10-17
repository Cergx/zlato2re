from __future__ import annotations
from pathlib import Path

BASE = Path(__file__).resolve().with_name("run_native_journal.py")
source = BASE.read_text(encoding="utf-8")
old = '"iteration986-kotar-journal-attempt1"'
new = '"iteration986-kotar-journal-attempt2"'
if source.count(old) != 2:
    raise RuntimeError(f"expected two run-component references, got {source.count(old)}")
source = source.replace(old, new)
namespace = {"__name__": "__main__", "__file__": str(Path(__file__).resolve())}
exec(compile(source, str(BASE), "exec"), namespace)
