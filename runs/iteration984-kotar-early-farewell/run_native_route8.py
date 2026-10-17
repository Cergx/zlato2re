from __future__ import annotations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = ROOT / "runs" / "iteration984-kotar-early-farewell" / "run_native_route6.py"
source = TEMPLATE.read_text(encoding="utf-8")
source, n = source.replace("iteration984-kotar-early-farewell-attempt6", "iteration984-kotar-early-farewell-attempt8"), source.count("iteration984-kotar-early-farewell-attempt6")
assert n >= 1
source, n = source.replace('(0x3B2F, 0x3AAD, "terminal_reply_0x3583", "0x3583")', '(0x52, 0x3AAD, "terminal_reply_0x3583", "0x3583")', 1), source.count('(0x3B2F, 0x3AAD, "terminal_reply_0x3583", "0x3583")')
assert n == 1
source, n = source.replace('((330, 700), "kotar-terminal-0x3583")', '((330, 650), "kotar-terminal-0x3583")', 1), source.count('((330, 700), "kotar-terminal-0x3583")')
assert n == 1
source = source.replace('"LastPhrase 0x3B2F / answer 0x3AAD / terminal reply 0x3583"]', '"LastPhrase 0x52 / answer 0x3AAD / visible farewell row; numeric result verified after click"]')
ns = globals().copy()
ns.update({"__name__": "__main__", "__file__": str(Path(__file__).resolve())})
exec(compile(source, str(TEMPLATE), "exec"), ns)
