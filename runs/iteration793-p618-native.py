"""Slot0 load -> one camera input -> candidate hover, never actor click."""
import ctypes as C
import ctypes.wintypes as W
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from automation.host_paths import assert_writable_target
RUN = assert_writable_target(ROOT/'runs/iteration793-p618-native-01')
RUN.mkdir(exist_ok=False)
(RUN/'screenshots').mkdir()
(RUN/'diagnostics').mkdir()
os.environ['ZLATO2RE_RUN_DIR'] = str(RUN)
spec = importlib.util.spec_from_file_location('native_controller',ROOT/'runs/20261009T141408.749362Z-input-object-7c9a13f2/controller.py')
controller = importlib.util.module_from_spec(spec)
spec.loader.exec_module(controller)
controller.STEPS = [('menu','load_menu',770,235), ('load_menu','slot0_selected',210,130), ('slot0_selected','loaded_candidate',618,693)]
controller.STAGE_GATES.update({
    'load_menu':{'min_colors':1800,'min_content':.70,'reference':None},
    'slot0_selected':{'min_colors':1800,'min_content':.70,'reference':None},
    'loaded_candidate':{'min_colors':1000,'min_content':.40,'reference':None}})
LOAD_REF = ROOT/'runs/iteration789-slot5-load-02/screenshots/step-001-load_menu.png'
WORLD_REF = ROOT/'runs/20261010T001549.949008Z-iter566-slot0-load/screenshots/04-post_load_repeat.png'

def approve(stage,proof):
    manifest = controller.load()
    record = manifest['screenshots'][-1]
    if manifest['last_stage'] != stage or record.get('gate') != 'PASS':
        raise RuntimeError('stage approval refused: '+stage)
    manifest['stage_visually_confirmed'] = True
    manifest['visual_confirmation'] = {'stage':stage,'method':'calibrated image positive/negative gates','proof':proof}
    controller.save(manifest)

def foreground():
    manifest = controller.load()
    hwnd = int(controller.current_window(manifest)['hwnd'])
    if not controller.focus(hwnd):
        raise RuntimeError('owned game foreground acquisition failed')
    user32 = C.WinDLL('user32',use_last_error=True)
    user32.GetForegroundWindow.restype = W.HWND
    if int(user32.GetForegroundWindow() or 0) != hwnd:
        raise RuntimeError('owned game is not foreground')
    return hwnd

def capture(hwnd,name):
    path = RUN/'screenshots'/name
    controller.driver._grab(hwnd).save(path)
    return path

try:
    controller.start()
    approve('menu',{'distinct_colors_min':1800})
    controller.step(1)
    manifest = controller.load()
    path = ROOT/manifest['steps'][-1]['post_screenshot']
    mad = controller.gray_mad(Image.open(path).convert('RGB'),LOAD_REF)
    if mad is None or mad > 20:
        raise RuntimeError('load-menu positive reference failed: '+str(mad))
    approve('load_menu',{'reference':str(LOAD_REF),'gray_mad':mad})
    controller.step(2)
    manifest = controller.load()
    image = Image.open(ROOT/manifest['steps'][-1]['post_screenshot']).convert('RGB')
    def border(y):
        return sum(g>r*1.15 and g>b*1.1 and g>80 for r,g,b in [image.getpixel((x,y)) for x in range(60,367)])
    green = border(170)
    wrong = border(610)
    dark = sum(max(pixel)<80 for pixel in image.crop((60,99,367,177)).getdata())
    if green<250 or wrong>50 or dark<100:
        raise RuntimeError('slot0 row gate failed: '+repr((green,wrong,dark)))
    approve('slot0_selected',{'slot0_border':green,'slot5_negative_border':wrong,'populated_text_dark_pixels':dark})
    controller.step(3)
    hwnd = foreground()
    time.sleep(5)
    before = capture(hwnd,'pre-pan-world.png')
    mad = controller.gray_mad(Image.open(before).convert('RGB'),WORLD_REF)
    if mad is None or mad > 12:
        raise RuntimeError('independent slot0 world image gate failed: '+str(mad))
    manifest = controller.load()
    manifest['world_reference_gate']={'reference':str(WORLD_REF),'gray_mad':mad,'max_gray_mad':12}
    controller.save(manifest)
    hwnd = foreground()
    key_input = controller.driver._send_scan('DOWN')
    time.sleep(4)
    after = capture(hwnd,'post-down-world.png')
    manifest = controller.load()
    manifest['camera_probe']={'input':key_input,'before':controller.relative(before),'after':controller.relative(after),'actor_clicks':0}
    controller.save(manifest)
    result = subprocess.run([sys.executable,str(ROOT/'runs/iteration792-p618-registration.py'),str(after)],cwd=ROOT,capture_output=True,text=True,timeout=90)
    (RUN/'diagnostics/registration-command.txt').write_text(result.stdout+'\n'+result.stderr,encoding='utf-8')
    if result.returncode:
        raise RuntimeError('post-pan registration command failed')
    alignment = json.loads((ROOT/'runs/iteration792-p618-registration'/after.stem/'registration.json').read_text())
    manifest = controller.load()
    manifest['post_pan_registration'] = alignment
    x,y = alignment['candidate_projections']['P618']
    if alignment['mapping_verified'] and 40<=x<984 and 40<=y<600:
        # Hover above the hypothesized feet. No button press; identity still
        # requires visual review of the resulting native status label.
        hwnd = foreground()
        hover = controller.driver._hover(hwnd,x,y-25,seconds=2)
        hovered = capture(hwnd,'p618-candidate-hover.png')
        manifest['candidate_hover']={'input':hover,'frame':controller.relative(hovered),'identity':'UNRESOLVED until native label is visually read','actor_clicks':0}
    else:
        manifest['candidate_hover']={'performed':False,'reason':'candidate outside world or registration gate failed','actor_clicks':0}
    controller.save(manifest)
except Exception as exc:
    if (RUN/'manifest.json').is_file():
        manifest=controller.load()
        manifest['probe_error']=repr(exc)
        controller.save(manifest)
    raise
finally:
    if (RUN/'manifest.json').is_file():
        controller.cleanup()
