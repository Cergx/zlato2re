from pathlib import Path
import ast
source=Path(__file__).with_name('observe_action.py')
tree=ast.parse(source.read_text(encoding='utf-8'))
changes={'native-slot5-action':'native-slot5-action-bow','iteration937-equipment/native-slot5-action':'iteration937-equipment/native-slot5-action-bow','action-experiment-manifest.json':'action-bow-experiment-manifest.json'}
counts={key:0 for key in changes};purpose_count=0
for node in ast.walk(tree):
 if isinstance(node,ast.Constant) and isinstance(node.value,str):
  if node.value in changes:
   old=node.value;node.value=changes[old];counts[old]+=1
  elif node.value.startswith('Identity-gated selected-party helmet713'):
   node.value='Identity-gated selected-party BOW_1_01_1 ref713 target48:499, corrected from retained native866 provider; right-click then conditional double-click only if unchanged; no save or process writes';purpose_count+=1
assert all(counts.values()) and purpose_count==1,(counts,purpose_count)
exec(compile(ast.fix_missing_locations(tree),str(Path(__file__).resolve()),'exec'),globals())
