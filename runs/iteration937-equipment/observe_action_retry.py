from pathlib import Path
import ast
source=Path(__file__).with_name('observe_action.py')
tree=ast.parse(source.read_text(encoding='utf-8'))
changes={'native-slot5-action':'native-slot5-action-dwell','iteration937-equipment/native-slot5-action':'iteration937-equipment/native-slot5-action-dwell','action-experiment-manifest.json':'action-dwell-experiment-manifest.json'}
counts={key:0 for key in changes}
for node in ast.walk(tree):
 if isinstance(node,ast.Constant) and isinstance(node.value,str) and node.value in changes:
  old=node.value;node.value=changes[old];counts[old]+=1
assert all(counts.values()),counts
exec(compile(ast.fix_missing_locations(tree),str(Path(__file__).resolve()),'exec'),globals())
