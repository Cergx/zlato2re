#!/usr/bin/env python3
"""Render immutable static level backgrounds for slot5 scene identity review.

Inputs are resolved from local/host.json through automation.host_paths. The
script only reads configured game archives and writes images/metadata below
runs/iteration790-slot5-scene-id/.
"""
import hashlib
import io
import json
import os
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from PIL import Image, ImageDraw, ImageFont
from automation.host_paths import resolve_host_path
from replay.lvl_reader import Level
from replay.pak_reader import Pak

CANDIDATES = ('L1_1', 'L1_1_4', 'L1_1_1', 'L1_1_3')
OUT = ROOT / 'runs' / 'iteration790-slot5-scene-id'
OUT.mkdir(parents=True, exist_ok=True)
PAK_DIR = Path(resolve_host_path('pak_data_dir', must_exist=True))
PAK_PATH = PAK_DIR / 'levels.pak'
if not PAK_PATH.is_file():
    raise FileNotFoundError(PAK_PATH)

pak = Pak(os.fspath(PAK_PATH))
records = []
panels = []
font = ImageFont.load_default()
archive_keys = {candidate: ('levels\\lvl\\%s.lvl' % candidate.lower(),
                            'levels\\pack\\%s\\bitmaps\\layer.jpg'
                            % candidate.lower())
                for candidate in CANDIDATES}
available = [candidate for candidate in CANDIDATES
             if archive_keys[candidate][0] in pak.by_name]
missing = [candidate for candidate in CANDIDATES
           if archive_keys[candidate][0] not in pak.by_name]
if 'L1_1' not in available:
    raise KeyError('structural save_browser candidate L1_1 has no levels/lvl asset')
for candidate in available:
    lvl_key, image_key = archive_keys[candidate]
    if image_key not in pak.by_name:
        raise KeyError('missing background candidate: %s' % image_key)
    name = candidate.lower()
    lvl_bytes = pak.read(lvl_key)
    layer_bytes = pak.read(image_key)
    lvl = Level(lvl_bytes)
    mpsz = lvl.first('BLK_MPSZ')
    if mpsz is None:
        raise ValueError('%s lacks BLK_MPSZ' % lvl_key)
    expected_size = struct.unpack_from('<2I', mpsz.data, 0)
    source = Image.open(io.BytesIO(layer_bytes)).convert('RGB')
    if source.size != expected_size:
        raise ValueError('%s image dimensions %r != MPSZ %r' %
                         (image_key, source.size, expected_size))

    # Preserve a scaled visual copy only for comparison; never modify archive data.
    scale = 4
    scaled = source.resize((source.width // scale, source.height // scale),
                           Image.Resampling.NEAREST)
    panel = Image.new('RGB', (scaled.width, scaled.height + 22), 'white')
    panel.paste(scaled, (0, 22))
    ImageDraw.Draw(panel).text((6, 5), '%s — static layer.jpg' % candidate,
                               fill='black', font=font)
    panel_path = OUT / ('%s-background-x4.png' % name)
    panel.save(panel_path)
    panels.append((candidate, panel))
    records.append({
        'candidate': candidate,
        'level_key': lvl_key,
        'background_key': image_key,
        'level_sha256': hashlib.sha256(lvl_bytes).hexdigest(),
        'background_sha256': hashlib.sha256(layer_bytes).hexdigest(),
        'mpsz': list(expected_size),
        'archive_image_size': list(source.size),
        'comparison_scale': scale,
        'rendered_panel': str(panel_path.relative_to(ROOT)).replace('\\', '/')
    })

columns = 2
cell_w = max(panel.width for _, panel in panels)
cell_h = max(panel.height for _, panel in panels)
rows = (len(panels) + columns - 1) // columns
collage = Image.new('RGB', (cell_w * columns, cell_h * rows), '#555555')
for index, (candidate, panel) in enumerate(panels):
    x = (index % columns) * cell_w
    y = (index // columns) * cell_h
    collage.paste(panel, (x, y))
collage_path = OUT / 'slot5-level-candidates-collage.png'
collage.save(collage_path)

manifest = {
    'schema': 'zlato2re.slot5-scene-candidates.v1',
    'input_resolution': 'automation.host_paths.resolve_host_path("pak_data_dir", must_exist=True)',
    'archive': 'configured pak_data_dir/levels.pak (read-only)',
    'candidate_source': 'Read-only baseline slot5.sav records from iteration788. The four record names are intersected with actual levels/lvl entries; names without a corresponding .lvl are preserved as missing candidates, not assumed to be level assets.',
    'save_record_candidates': list(CANDIDATES),
    'missing_level_assets': missing,
    'level_assets_rendered': available,
    'native_reference': 'runs/iteration789-slot5-load-03/screenshots/post-load-observe-00.png',
    'candidates': records,
    'collage': str(collage_path.relative_to(ROOT)).replace('\\', '/'),
    'visual_limits': 'These are static layer.jpg backgrounds only. They omit live engine overlays, animated characters, UI, lighting/state changes and camera crop; visual resemblance is not by itself an internal scene-ID proof.'
}
manifest_path = OUT / 'manifest.json'
manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2),
                         encoding='utf-8')
print(json.dumps({'manifest': str(manifest_path.relative_to(ROOT)).replace('\\', '/'),
                  'collage': str(collage_path.relative_to(ROOT)).replace('\\', '/'),
                  'candidates': records}, ensure_ascii=False, indent=2))
