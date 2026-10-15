from pathlib import Path
import ast,sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target
assert_writable_target(Path(__file__))
source=ROOT/'runs/iteration943-downstream/observe.py';tree=ast.parse(source.read_text(encoding='utf-8'))
for n in ast.walk(tree):
 if isinstance(n,ast.Constant) and isinstance(n.value,str):
  n.value=n.value.replace('runs/iteration943-downstream','runs/iteration944-path-result').replace("obs['iteration']=943","obs['iteration']=944").replace('observe downstream branch/action state','observe path-search request/result and cancellation producer')
exec(compile(ast.fix_missing_locations(tree),str(source),'exec'),globals())
