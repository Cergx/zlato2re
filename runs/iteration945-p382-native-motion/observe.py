from pathlib import Path
import ast,sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target
assert_writable_target(Path(__file__))
source=ROOT/'runs/iteration945-p382/observe.py';tree=ast.parse(source.read_text(encoding='utf-8'))
for n in ast.walk(tree):
 if isinstance(n,ast.Constant) and isinstance(n.value,str):n.value=n.value.replace('runs/iteration945-p382','runs/iteration945-p382-native-motion')
exec(compile(ast.fix_missing_locations(tree),str(source),'exec'),globals())
