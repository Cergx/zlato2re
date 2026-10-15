from pathlib import Path
import ast,sys,importlib.util,json
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target,resolve_host_path
RUN=assert_writable_target(resolve_host_path('project_root')/'runs/iteration944-terrain');assert not (RUN/'manifest.json').exists()
spec=importlib.util.spec_from_file_location('terrain944',RUN/'capture.py');capture_module=importlib.util.module_from_spec(spec);spec.loader.exec_module(capture_module)
source=ROOT/'runs/iteration940-native-admission/observe.py';tree=ast.parse(source.read_text(encoding='utf-8'))
for n in ast.walk(tree):
 if isinstance(n,ast.Constant) and n.value=='runs/iteration940-native-admission':n.value='runs/iteration944-terrain'
 if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='_move_and_click' and {k.arg for k in n.keywords}=={'hold','steps'}:n.func=ast.Name(id='settled_click',ctx=ast.Load())
settled_source=ROOT/'runs/iteration940-settled-admission/observe.py';fn=next(n for n in ast.parse(settled_source.read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef) and n.name=='settled_click')
for n in ast.walk(fn):
 if isinstance(n,ast.Name) and n.id=='ns':n.id='settled_namespace'
settled_namespace=globals();exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),str(settled_source),'exec'),globals())
snapshot_fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='snapshot');i=next(i for i,n in enumerate(snapshot_fn.body) if isinstance(n,ast.Return));snapshot_fn.body[i:i]=ast.parse('capture_module.capture(globals(),s,label)').body
main=next(n for n in tree.body if isinstance(n,ast.Try));main.finalbody[:0]=ast.parse("obs['iteration']=944\nobs['method']='Same identity-gated settled hold with passive full terrain/occupancy capture; no debugger or memory writes'\nobs['memory_access']='ReadProcessMemory only' ").body
assert_writable_target(RUN/'plan.json').write_text(json.dumps({'missing_contract':'Terrain disconnection versus registered occupancy after native frontier exhaustion','pivot':'Read-only full terrain and occupancy, no breakpoint rearming and no alternate gesture','native_input':'Reuse942 one associated settled hold','control':'Exact host terrain vtable method and complete loaded bytes; dimensions join; source and target terrain cells; raw grid rebuild','limits':'No collision or door identity inferred from image; no changed actor, flags, quest or grant state'},indent=2),encoding='utf-8')
exec(compile(ast.fix_missing_locations(tree),str(source),'exec'),globals())
