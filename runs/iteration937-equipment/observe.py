from pathlib import Path
import sys,ast,json,hashlib,importlib.util
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target,resolve_host_path
assert ROOT==resolve_host_path('project_root').resolve()
OUT=assert_writable_target(ROOT/'runs/iteration937-equipment');RUN_TARGET=assert_writable_target(OUT/'native-slot5')
assert not (RUN_TARGET/'manifest.json').exists(),'never reuse an owned run'
SOURCE=ROOT/'runs/iteration789-slot5-load-auto.py';tree=ast.parse(SOURCE.read_text(encoding='utf-8'))
spec=importlib.util.spec_from_file_location('equipment_capture937',OUT/'capture.py');cap=importlib.util.module_from_spec(spec);spec.loader.exec_module(cap)
changes={}
for node in ast.walk(tree):
 if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='ROOT' for t in node.targets):node.value=ast.parse('Path(__file__).resolve().parents[2]',mode='eval').body;changes['root']=1
 if isinstance(node,ast.Constant) and node.value=='iteration789-slot5-load-03':node.value='iteration937-equipment/native-slot5';changes['output']=changes.get('output',0)+1
for n,node in enumerate(tree.body):
 if isinstance(node,ast.Expr) and isinstance(node.value,ast.Call) and ast.unparse(node.value.func)=='spec.loader.exec_module':
  tree.body[n+1:n+1]=ast.parse('controller.focus=cap.iteration885_focus_target').body;changes['focus']=1;break
assert isinstance(tree.body[-1],ast.Try)
tree.body[-1].body.append(ast.Expr(value=ast.Call(func=ast.Attribute(value=ast.Name(id='cap',ctx=ast.Load()),attr='capture_inventory',ctx=ast.Load()),args=[ast.Name(id='controller',ctx=ast.Load()),ast.Name(id='hwnd',ctx=ast.Load())],keywords=[])))
assert changes=={'root':1,'output':1,'focus':1},changes
manifest={'iteration':937,'purpose':'Select native-confirmed slot5 and join selected-party actor and owners to inventory UI, no item activation in this baseline phase','argv':[sys.executable,str(Path(__file__).resolve())],'cwd':str(Path.cwd()),'shell':False,'timeout_seconds':420,'source':str(SOURCE.relative_to(ROOT)),'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'observer_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'capture_sha256':hashlib.sha256((OUT/'capture.py').read_bytes()).hexdigest(),'runtime_work':str(resolve_host_path('runtime_work')),'run_target':str(RUN_TARGET),'instrumentation':'NONE; ReadProcessMemory only','item_activation_allowed':False}
assert_writable_target(OUT/'experiment-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
exec(compile(ast.fix_missing_locations(tree),str(Path(__file__).resolve()),'exec'),globals())
