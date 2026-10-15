"""Observe the now-measured queue collapse, not another gesture hypothesis."""
from pathlib import Path
import ast,sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target
assert_writable_target(Path(__file__))
source=ROOT/'runs/iteration943-consumer/probe.py';tree=ast.parse(source.read_text(encoding='utf-8'))
for n in ast.walk(tree):
 if isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value.startswith('(0x14017aa4,'):
  n.value='(0x14017aa4,0x14017f72,0x1401f8ec,0x1401f902,0x14021bc8,0x1401f517,0x1401f4a3,0x1401f6bc,0x1404410c)'
exec(compile(ast.fix_missing_locations(tree),str(source),'exec'),globals())
