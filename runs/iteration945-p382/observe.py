from pathlib import Path
import ast,sys,importlib.util,json
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import resolve_host_path,assert_writable_target
RUN=assert_writable_target(resolve_host_path('project_root')/'runs/iteration945-p382');assert not (RUN/'manifest.json').exists()
spec=importlib.util.spec_from_file_location('p382drive',RUN/'drive.py');drive=importlib.util.module_from_spec(spec);spec.loader.exec_module(drive)
source=ROOT/'runs/iteration940-native-admission/observe.py';tree=ast.parse(source.read_text(encoding='utf-8'))
for n in ast.walk(tree):
 if isinstance(n,ast.Constant) and n.value=='runs/iteration940-native-admission':n.value='runs/iteration945-p382'
 if isinstance(n,ast.Constant) and n.value=='L1.P618_Svet_1Zav':n.value='L1_2.P382_Weaponary_Leader'
settled_source=ROOT/'runs/iteration940-settled-admission/observe.py';fn=next(n for n in ast.parse(settled_source.read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef) and n.name=='settled_click')
for n in ast.walk(fn):
 if isinstance(n,ast.Name) and n.id=='ns':n.id='settled_namespace'
settled_namespace=globals();exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),str(settled_source),'exec'),globals())
main=next(n for n in tree.body if isinstance(n,ast.Try));idx=next(i for i,n in enumerate(main.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Subscript) and ast.unparse(t)=="obs['target']" for t in n.targets));assert ast.unparse(main.body[idx+1])=='save()'
main.body[idx+2:]=ast.parse('drive.navigate(globals())').body
main.finalbody[:0]=ast.parse("obs['iteration']=945\nobs['method']='Bounded native camera navigation to exact P382 plus associated zero-traversal hold and native approach; no debugger or memory writes' ").body
assert_writable_target(RUN/'plan.json').write_text(json.dumps({'missing_contract':'Normal P382 approach and dialogue admission in the current native world','reused':'944 P382key1 component candidate;940 menu/slot0 gates;942 settled identity hold','scope':'Camera-only hover then fresh projected candidate hit scan; at most one P382 hold; no reply selection','controls':'Exact Hero22 selected-source and target key1/vtable/names, foreground, native ID hit at pre-down/held/pre-release, native movement/context and screenshot surface','stop':'30 camera steps or first failed identity/path gate; after input45s progressing native approach or3s stationary no-dialogue','pivot':'If projection fails use native cursor-world/current camera association; after two equivalent failures pivot to implementation-ready spine subset, not P618'},indent=2),encoding='utf-8')
exec(compile(ast.fix_missing_locations(tree),str(source),'exec'),globals())
