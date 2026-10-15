from pathlib import Path
import ast,sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target
OUT=assert_writable_target(ROOT/'runs/iteration937-equipment')
SOURCE=OUT/'observe.py';tree=ast.parse(SOURCE.read_text(encoding='utf-8'));counts={}
changes={'native-slot5':'native-slot5-action','iteration937-equipment/native-slot5':'iteration937-equipment/native-slot5-action','experiment-manifest.json':'action-experiment-manifest.json'}
for node in ast.walk(tree):
 if isinstance(node,ast.Constant) and isinstance(node.value,str) and node.value in changes:
  old=node.value;node.value=changes[old];counts[old]=counts.get(old,0)+1
 if isinstance(node,ast.Dict):
  for n,key in enumerate(node.keys):
   if isinstance(key,ast.Constant) and key.value=='item_activation_allowed':node.values[n]=ast.Constant(value=True)
   if isinstance(key,ast.Constant) and key.value=='purpose':node.values[n]=ast.Constant(value='Identity-gated selected-party helmet713 unequip/return; right-click then conditional double-click only if unchanged; no save or process writes')
assert counts=={k:1 for k in changes},counts
idx=next(i for i,n in enumerate(tree.body) if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and ast.unparse(n.value.func)=='exec')
extra=ast.parse("action_spec=importlib.util.spec_from_file_location('equipment_action937',OUT/'action.py')\naction_mod=importlib.util.module_from_spec(action_spec)\naction_spec.loader.exec_module(action_mod)\nbaseline_capture=cap.capture_inventory\ncap.capture_inventory=lambda controller,hwnd: action_mod.run(cap,controller,hwnd,baseline_capture)").body
tree.body[idx:idx]=extra
exec(compile(ast.fix_missing_locations(tree),str(Path(__file__).resolve()),'exec'),globals())
