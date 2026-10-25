from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from automation.host_paths import assert_writable_target, resolve_host_path
from replay import input_play
from scene_render import _appearance_paks

PROJECT = resolve_host_path('project_root', must_exist=True).resolve()
OUT = Path(__file__).resolve().parent
assert OUT.is_dir() and OUT.resolve().is_relative_to(PROJECT)
BASE_HARNESS = PROJECT / 'runs' / 'iteration1215-c054-foreground-process-identity' / 'attempt1' / 'viewer_verify.py'
assert BASE_HARNESS.is_file(), BASE_HARNESS
AUDIO_DIR = PROJECT / 'runs' / 'dplay-audio'


def digest_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def digest_path(path: Path) -> str:
    return digest_bytes(path.read_bytes())


def pin_snapshot():
    source_names = (
        'replay/input_play.py', 'replay/pak_reader.py',
        'replay/dialogue_delivery.py', 'replay/interaction.py',
        'replay/quest_registration.py', 'replay/game_clock.py',
        'replay/cs_dialogue.py', 'replay/dialogue_entry.py',
        'replay/ui_panel.py', 'replay/dare_audio.py',
        'replay/scene_render.py', 'replay/travel.py',
        'automation/goldenctl.py',
    )
    sources = {name: digest_path(PROJECT / name) for name in source_names}
    data = Path(input_play.pak_data_dir()).resolve()
    archives = {path.name: digest_path(path) for path in sorted(data.glob('*.pak'))}
    scripts, _persons = _appearance_paks()
    members = {
        'scripts:Kotar': digest_bytes(scripts.read(input_play._KOTAR_CSCRIPT_RESOURCE)),
        'scripts:zlato_vars': digest_bytes(scripts.read(r'scripts\dialogs_special\zlato_vars.scr')),
    }
    return {
        'project_root': str(PROJECT),
        'run_dir': OUT.relative_to(PROJECT).as_posix(),
        'source_hashes': sources,
        'archive_dir': str(data),
        'archive_hashes': archives,
        'member_hashes': members,
        'builder_sha256': digest_path(OUT / 'build_harness.py'),
        'harness_sha256': digest_path(OUT / 'viewer_verify.py'),
        'pin_script_sha256': digest_path(OUT / 'pin_sources.py'),
        'base_harness_path': BASE_HARNESS.relative_to(PROJECT).as_posix(),
        'base_harness_sha256': digest_path(BASE_HARNESS),
        'audio_output_dirs': sorted(path.name for path in AUDIO_DIR.iterdir())
            if AUDIO_DIR.is_dir() else [],
    }


mode = sys.argv[1] if len(sys.argv) > 1 else 'pre'
if mode == 'pre':
    output = OUT / 'pre-run-pins.json'
    if output.exists():
        raise FileExistsError(output)
    pins = pin_snapshot()
    pins['recorded_utc'] = datetime.now(timezone.utc).isoformat()
    assert_writable_target(output, label='C055 Iteration1217 pre-run pins')
    output.write_text(json.dumps(pins, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'phase': 'pre', 'path': output.relative_to(PROJECT).as_posix(),
                      'pins': pins}, ensure_ascii=False, indent=2))
elif mode == 'post':
    pre_path = OUT / 'pre-run-pins.json'
    pre = json.loads(pre_path.read_text(encoding='utf-8'))
    current = pin_snapshot()
    compared = ('source_hashes', 'archive_hashes', 'member_hashes',
                'builder_sha256', 'harness_sha256', 'pin_script_sha256',
                'base_harness_sha256')
    changes = {key: {'pre': pre[key], 'post': current[key]}
               for key in compared if pre[key] != current[key]}
    current['recorded_utc'] = datetime.now(timezone.utc).isoformat()
    current['pre_run_path'] = pre_path.relative_to(PROJECT).as_posix()
    current['compared_fields'] = list(compared)
    current['unchanged'] = not changes
    current['new_audio_output_dirs'] = sorted(
        set(current['audio_output_dirs']) - set(pre['audio_output_dirs']))
    current['removed_audio_output_dirs'] = sorted(
        set(pre['audio_output_dirs']) - set(current['audio_output_dirs']))
    current['changes'] = changes
    output = OUT / 'post-run-pins.json'
    if output.exists():
        raise FileExistsError(output)
    assert_writable_target(output, label='C055 Iteration1217 post-run pins')
    output.write_text(json.dumps(current, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'phase': 'post', 'path': output.relative_to(PROJECT).as_posix(),
                      'unchanged': current['unchanged'], 'changes': changes,
                      'new_audio_output_dirs': current['new_audio_output_dirs'],
                      'removed_audio_output_dirs': current['removed_audio_output_dirs'],
                      'archive_count': len(current['archive_hashes'])},
                     ensure_ascii=False, indent=2))
    if changes:
        raise SystemExit(2)
else:
    raise SystemExit('usage: pin_sources.py [pre|post]')
