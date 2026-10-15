"""Known no-reply Kotar startup, with identical boundary instrumentation."""
from pathlib import Path
import ast,sys,importlib.util,json,hashlib
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target,resolve_host_path
assert_writable_target(ROOT/'runs/iteration942-dialogue-control-canonical').mkdir(exist_ok=True)
source=ROOT/'runs/iteration940-native-admission/observe.py'
tree=ast.parse(source.read_text(encoding='utf-8'))
# Reuse only validated imports/helpers; replace old experiment body entirely.
body=tree.body[:next(i for i,n in enumerate(tree.body) if isinstance(n,ast.Try))]
for n in ast.walk(ast.Module(body=body,type_ignores=[])):
 if isinstance(n,ast.Constant) and n.value=='runs/iteration940-native-admission':n.value='runs/iteration942-dialogue-control-canonical'
exec(compile(ast.Module(body=body,type_ignores=[]),str(source),'exec'),globals())
spec=importlib.util.spec_from_file_location('iteration942_probe',ROOT/'runs/iteration942-live-boundary/probe.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
controller.STEPS=[('menu','character',768,147),('character','intro',847,724)]
probe=None;obs.update(iteration=942,method='Known startup no-reply Kotar positive control; identical code-restoring native boundaries',memory_access='Read-only data plus reversible code INT3 bytes only')
try:
 save();controller.start();approve('menu');controller.step(1);approve('character');time.sleep(30)
 m=controller.load();pid=m['processes']['goldenland']['pid'];modules=[mo for r in inspect('GoldenLand.exe') if r['pid']==pid for mo in r['modules']]
 probe=mod.Probe(pid,RUN,modules);probe.phase='startup-before-accept';probe.start()
 controller.step(2);probe.phase='normal-dialogue-control';hwnd=foreground()
 from PIL import ImageStat
 obs['panel_samples']=[]
 for delay in (0,2,4,8):
  time.sleep(delay);p=frame(hwnd,'normal-dialogue-'+str(delay));image=controller.Image.open(p).convert('RGB');band=ImageStat.Stat(image.crop((200,655,830,690)).convert('L')).mean[0]
  obs['panel_samples'].append({'screenshot':str(p.relative_to(PROJECT)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'reply_band_mean':band});save()
 assert sum(s['reply_band_mean']>80 for s in obs['panel_samples'])>=3
 obs['status']='ESTABLISHED_NORMAL_DIALOGUE_CONTROL_CAPTURED'
except BaseException as e:obs.update(status='FAILED',error=repr(e))
finally:
 if probe:
  try:probe.close()
  except BaseException as e:obs['probe_cleanup_error']=repr(e)
 save()
 if (RUN/'manifest.json').exists():
  try:controller.cleanup()
  except BaseException as e:obs['cleanup_error']=repr(e)
 obs['remaining_processes']=[r for r in process_rows() if r['name'].casefold() in ('goldenland.exe','dxwnd.exe')];save()
print(json.dumps({k:obs.get(k) for k in ('status','error','probe_cleanup_error','cleanup_error','remaining_processes')},indent=2))
if obs['status']=='FAILED' or obs.get('probe_cleanup_error') or obs.get('cleanup_error') or obs['remaining_processes']:raise SystemExit(1)
