"""Register an existing/fresh L1_3 frame; candidate projections are not identity proof."""
import importlib.util
import json
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from automation.host_paths import assert_writable_target, resolve_host_path
from replay.pak_reader import Pak

spec = importlib.util.spec_from_file_location('established_registration', ROOT / '.tmp/analyze_slot8_l1_2_registration.py')
registration = importlib.util.module_from_spec(spec)
spec.loader.exec_module(registration)
registration.correlation_self_check()
registration.ROIS = {'upper_left': (200, 100, 620, 310), 'lower_right': (40, 360, 440, 550)}
registration.SCALE_FACTORS = (0.95, 1.0, 1.05)
frame = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'runs/20261010T001549.949008Z-iter566-slot0-load/screenshots/04-post_load_repeat.png'
output = assert_writable_target(ROOT / 'runs/iteration792-p618-registration' / frame.stem)
output.mkdir(parents=True, exist_ok=True)
image = Image.open(frame).convert('RGB')
levels = Pak(str(resolve_host_path('pak_data_dir', must_exist=True) / 'levels.pak'))
source = registration.load_map(levels, 'l1_3')
rows, candidates = registration.match_level(source, image, 'l1_3')
_, controls = registration.match_level(registration.load_map(levels, 'l1_1'), image, 'l1_1')
best = candidates[0]
control_best = controls[0]['mean_score'] if controls else None
verified = (min(best['roi_scores'].values()) >= .70 and best['origin_error_px'] <= 24
            and (control_best is None or best['mean_score'] >= control_best + .10)
            and all(best[k]['score'] - best[k]['runner_up_score'] >= .05 for k in registration.ROIS)
            and all(best[k]['score'] - best[k]['random_control_max'] >= .10 for k in registration.ROIS))
origin = best['origins'][0]
# 12x9 is the existing person-position candidate, not independently verified for P618.
from replay.sef_text import level_inhabitants
people = level_inhabitants(levels, 'l1_3')
raw_positions = {}
for resource, position, *_ in people:
    if resource.casefold() == 'l1.p618_svet_1zav':
        raw_positions['P618'] = position
    elif resource.casefold() == 'l1_3.p1_kotar':
        raw_positions['Kotar_control'] = position
projected = {key: [round((x*12-origin[0])*best['scale']), round((y*9-origin[1])*best['scale'])]
             for key,(x,y) in raw_positions.items()}
marked = image.copy()
draw = ImageDraw.Draw(marked)
for key,(x,y) in projected.items():
    if 0 <= x < 1024 and 0 <= y < 620:
        draw.ellipse((x-8,y-8,x+8,y+8), outline='red', width=2)
        draw.text((x+10,y), key+' candidate', fill='red')
marked.save(output / 'candidate-projections.png')
result = {'native_frame': str(frame), 'source':'L1_3', 'best':best,
          'negative_control_best':control_best, 'mapping_verified':verified,
          'rois':registration.ROIS, 'scale_sweep':registration.SCALE_FACTORS,
          'candidate_projections':projected,
          'limits':'Registration proves background origin only. Candidate person-unit conversion and visible actor identity require hover/name or runtime readback before any interaction input.',
          'all_candidate_scores':candidates}
(output / 'registration.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps({'output':str(output.relative_to(ROOT)), 'verified':verified,
                  'best':best, 'control':control_best, 'projections':projected},indent=2))
