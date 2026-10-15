"""Reuse940 identity gates, adding break-time samples before any actor input."""
from pathlib import Path
import ast,sys,hashlib,importlib.util,json
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target,resolve_host_path
RUN=assert_writable_target(resolve_host_path('project_root')/'runs/iteration942-live-boundary-canonical')
RUN.mkdir(exist_ok=True)
spec=importlib.util.spec_from_file_location('iteration942_probe',ROOT/'runs/iteration942-live-boundary/probe.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
probe=None
source=ROOT/'runs/iteration940-native-admission/observe.py'
tree=ast.parse(source.read_text(encoding='utf-8'));changed=0
for n in ast.walk(tree):
 if isinstance(n,ast.Constant) and n.value=='runs/iteration940-native-admission':n.value='runs/iteration942-live-boundary-canonical';changed+=1
assert changed==1
# Extend snapshot phase labeling without altering memory/identity procedure.
fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='snapshot')
fn.body[:0]=ast.parse("if probe is not None: probe.phase=label").body
main=next(n for n in tree.body if isinstance(n,ast.Try))
i=next(i for i,n in enumerate(main.body) if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and ast.unparse(n.value.func)=='controller.driver._hover')
main.body[i:i]=ast.parse("probe=mod.Probe(initial['pid'],RUN,[m for r in inspect('GoldenLand.exe') if r['pid']==initial['pid'] for m in r['modules']]);probe.start();time.sleep(1)").body
# A one-second pre-gesture slice proves current gates before the existing gesture.
i=next(i for i,n in enumerate(main.body) if isinstance(n,ast.If) and ast.unparse(n.test)=='point is None')
branch=main.body[i].orelse
j=next(j for j,n in enumerate(branch) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='record' for t in n.targets))
branch[j:j]=ast.parse("probe.phase='P618-click';time.sleep(1)").body
main.finalbody[:0]=ast.parse("if probe is not None:\n try: probe.close()\n except BaseException as e: obs['probe_cleanup_error']=repr(e)\nobs['iteration']=942\nobs['method']='940 identity-gated click with new concrete native breakpoint boundaries; no third uninstrumented retry' ").body
# Fail loud on incomplete instrumentation cleanup after the owned runtime cleanup.
tree.body+=ast.parse("if obs.get('probe_cleanup_error'):raise RuntimeError(obs['probe_cleanup_error'])").body
ast.fix_missing_locations(tree)
assert_writable_target(RUN/'observer-adaptation.json').write_text(json.dumps({'source':str(source.relative_to(ROOT)),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'scope':'Observe preproducer gates, actual descriptor, host invocation, selected source and Server/action boundaries; at most one P618 actor click; declared pivot is known startup dialogue control, then first missing branch tracing.'},indent=2),encoding='utf-8')
exec(compile(tree,str(source),'exec'),globals())
