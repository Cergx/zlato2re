"""One proven settled P618 input, observing only the missing downstream transition."""
from pathlib import Path
import ast,sys,importlib.util,json,hashlib
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target,resolve_host_path
RUN=assert_writable_target(resolve_host_path('project_root')/'runs/iteration943-downstream')
assert not (RUN/'manifest.json').exists()
spec=importlib.util.spec_from_file_location('downstream943',RUN/'probe.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
probe=None
source=ROOT/'runs/iteration940-native-admission/observe.py';tree=ast.parse(source.read_text(encoding='utf-8'))
for n in ast.walk(tree):
 if isinstance(n,ast.Constant) and n.value=='runs/iteration940-native-admission':n.value='runs/iteration943-downstream'
 if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=='_move_and_click' and {k.arg for k in n.keywords}=={'hold','steps'}:n.func=ast.Name(id='settled_click',ctx=ast.Load())
settled_source=ROOT/'runs/iteration940-settled-admission/observe.py'
settled=next(n for n in ast.parse(settled_source.read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef) and n.name=='settled_click')
for n in ast.walk(settled):
 if isinstance(n,ast.Name) and n.id=='ns':n.id='settled_namespace'
settled_namespace=globals();exec(compile(ast.fix_missing_locations(ast.Module(body=[settled],type_ignores=[])),str(settled_source),'exec'),globals())
snapshot_fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='snapshot');snapshot_fn.body[:0]=ast.parse("if probe is not None:probe.phase=label").body
main=next(n for n in tree.body if isinstance(n,ast.Try))
i=next(i for i,n in enumerate(main.body) if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and ast.unparse(n.value.func)=='controller.driver._hover')
main.body[i:i]=ast.parse("probe=mod.Probe(initial['pid'],RUN,[m for r in inspect('GoldenLand.exe') if r['pid']==initial['pid'] for m in r['modules']]);probe.start()").body
main.finalbody[:0]=ast.parse("if probe is not None:\n try:probe.close()\n except BaseException as e:obs['probe_cleanup_error']=repr(e)\nobs['iteration']=943\nobs['memory_access']='Read-only data and exact restored INT3 code probes; no state forcing'\nobs['method']='Reuse942 immediate associated hit and zero-traversal settled hold; observe downstream branch/action state' ").body
tree.body+=ast.parse("if obs.get('probe_cleanup_error'):raise RuntimeError(obs['probe_cleanup_error'])").body
assert_writable_target(RUN/'plan.json').write_text(json.dumps({'missing_contract':'First real downstream branch/action gate after exact Hero22 to P618 actor virtual entry','control':'942 settled hit identity and established Kotar startup visual control','stop':'One exact actor click; unchanged 4s/12s observation, no extended waits, no direct invocation or state patch','pivot':'If downstream fails, follow the captured first branch/gate statically instead of retrying gesture','source_sha256':hashlib.sha256(source.read_bytes()).hexdigest()},indent=2),encoding='utf-8')
exec(compile(ast.fix_missing_locations(tree),str(source),'exec'),globals())
