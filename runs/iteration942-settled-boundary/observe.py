"""Material pivot: no pointer traversal or stale one-second pre-press wait."""
from pathlib import Path
import ast,sys
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target,resolve_host_path
assert_writable_target(ROOT/'runs/iteration942-settled-boundary-fixed')
source=ROOT/'runs/iteration942-live-boundary/observe.py'
outer=ast.parse(source.read_text(encoding='utf-8'))
for n in ast.walk(outer):
 if isinstance(n,ast.Constant) and isinstance(n.value,str):
  n.value=n.value.replace('runs/iteration942-live-boundary-canonical','runs/iteration942-settled-boundary-fixed')
  if n.value=="probe.phase='P618-click';time.sleep(1)":n.value="probe.phase='P618-settled-click'"
# Only the native target gesture has explicit hold/steps kwargs; floor reveal stays unchanged.
extra=ast.parse('''
settled_source=ROOT/'runs/iteration940-settled-admission/observe.py'
settled_tree=ast.parse(settled_source.read_text(encoding='utf-8'))
settled_fn=next(n for n in settled_tree.body if isinstance(n,ast.FunctionDef) and n.name=='settled_click')
for node in ast.walk(settled_fn):
 if isinstance(node,ast.Name) and node.id=='ns':node.id='settled_namespace'
settled_namespace=globals()
ast.fix_missing_locations(settled_fn)
exec(compile(ast.Module(body=[settled_fn],type_ignores=[]),str(settled_source),'exec'),settled_namespace)
changed_target=0
for n in ast.walk(tree):
 if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='_move_and_click' and {k.arg for k in n.keywords}=={'hold','steps'}:
  n.func=ast.Name(id='settled_click',ctx=ast.Load());changed_target+=1
assert changed_target==1
obs_node=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='obs' for t in n.targets))
obs_index=tree.body.index(obs_node)
tree.body[obs_index+1:obs_index+1]=ast.parse("obs['memory_access']='Read-only data plus exact reversible INT3 code probes';obs['pivot']='Immediate associated hit check and zero cursor traversal before settled hold'").body
ast.fix_missing_locations(tree)
''').body
i=next(i for i,n in enumerate(outer.body) if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Name) and n.value.func.id=='exec')
outer.body[i:i]=extra
exec(compile(ast.fix_missing_locations(outer),str(source),'exec'),globals())
