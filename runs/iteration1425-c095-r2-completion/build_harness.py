from pathlib import Path
import hashlib
import json
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


from automation.host_paths import (
    assert_writable_target, immutable_input_roots, is_within,
    resolve_host_path,
)

PROJECT = Path(resolve_host_path('project_root', must_exist=True)).resolve()
RUN_DIR = (PROJECT / 'runs' / 'iteration1425-c095-r2-completion').resolve()
BASE_PATH = PROJECT / 'runs' / 'iteration1423-c095-live-readout' / 'acceptance.py'
DEST = RUN_DIR / 'acceptance.py'


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def replace_once(text, old, new, label):
    count = text.count(old)
    if count != 1:
        raise RuntimeError('%s anchor count is %d, expected exactly 1' % (label, count))
    return text.replace(old, new, 1)


def replace_all_counted(text, old, new, label):
    count = text.count(old)
    if count < 1:
        raise RuntimeError('%s marker is absent' % label)
    return text.replace(old, new), count


if PROJECT != Path(__file__).resolve().parents[2]:
    raise RuntimeError('builder is not under the configured project_root')
if any(is_within(RUN_DIR, root) for root in immutable_input_roots().values()):
    raise RuntimeError('iteration output overlaps an immutable input root')
RUN_DIR.mkdir(parents=True, exist_ok=True)
assert_writable_target(RUN_DIR, label='Iteration1425 C095 output')
if DEST.exists():
    raise RuntimeError('generated acceptance harness already exists; refusing overwrite')
assert_writable_target(DEST, label='Iteration1425 generated Tk harness')
if not BASE_PATH.is_file():
    raise RuntimeError('retained 1423 acceptance harness is missing')

base_text = BASE_PATH.read_text(encoding='utf-8')
base_hash = sha256_file(BASE_PATH)
text = base_text

text, version_label_count = replace_all_counted(
    text, 'Iteration1423', 'Iteration1425', 'iteration label')
text, iteration_count = replace_all_counted(
    text, "'iteration': 1423,", "'iteration': 1425,", 'iteration number')
text, cycle_count = replace_all_counted(
    text, "'cycle': 'RE-C095 r1/G2'", "'cycle': 'RE-C095 r2/G2'",
    'cycle revision')

old_reference_block = (
    "BASE_ACCEPTANCE_REFERENCE = 'runs/iteration1422-c094-secondary-focus/acceptance3.py'\n"
    "BASE_ACCEPTANCE_SHA256 = '63ad5c9b67f83d0ef4644ebf8edeab65c3820e741cf26c6e26e4ad8857126628'\n"
)
new_reference_block = (
    "BASE_ACCEPTANCE_REFERENCE = "
    "'runs/iteration1423-c095-live-readout/acceptance.py'\n"
    "BASE_ACCEPTANCE_SHA256 = '%s'\n"
) % base_hash
text = replace_once(text, old_reference_block, new_reference_block,
                   'retained-harness references')

# Gap 1 (group1): actual startup branch is policies=None, so require the new
# explicit flag absence/not-evaluated text on the ACTUAL widget.
startup_anchor = """        if ('present' not in initial_live['live_text']
                or 'stored order: unavailable (no live policy state)'
                not in initial_live['live_text']
                or 'not code 0' not in initial_live['live_text']):
            raise AssertionError('initial live readout is not present/unavailable/not-code-0: %r'
                                 % (initial_live['live_text'],))"""
startup_replacement = """        if ('present' not in initial_live['live_text']
                or 'stored order: unavailable (no live policy state)'
                not in initial_live['live_text']
                or 'not code 0' not in initial_live['live_text']
                or 'flag=absent (not evaluated)' not in initial_live['live_text']):
            raise AssertionError('initial live readout omits explicit startup flag absence: %r'
                                 % (initial_live['live_text'],))"""
text = replace_once(text, startup_anchor, startup_replacement,
                   'startup flag assertion')

# Gap 2 (group3): reorder Save->Load->Restart into Save->Restart->Load so the
# Load arm must show fresh unknown -> saved code1/flag1 contrast. A stale
# pre-Load display can no longer pass.
load_anchor = """        load_button_ctl = ctx['load_button']
        if str(load_button_ctl.cget('state')) != 'normal':
            raise AssertionError('ordinary Load control is not enabled at the reunion boundary')
        click_button(load_button_ctl, 'ordinary-load-reunion-branch-slot1')
        wait_for(lambda: current_page() is None,
                 'ordinary load returns to closed boundary')
        live_after_load = live_companion_readout('live-after-load-publication')
        if live_after_load['live_text'] != saved_live_text:
            raise AssertionError('live display does not match the consumed saved document: %r != %r'
                                 % (live_after_load['live_text'], saved_live_text))"""
load_replacement = """        restart_button_ctl = None
        for button in BUTTONS:
            try:
                if (button.winfo_exists()
                        and 'Restart calculated RL_5 scenario' in str(button.cget('text'))
                        and str(button.cget('state')) == 'normal'):
                    restart_button_ctl = button
                    break
            except tkinter.TclError:
                continue
        if restart_button_ctl is None:
            raise AssertionError('ordinary Restart control is not enabled at the reunion boundary')
        click_button(restart_button_ctl, 'ordinary-restart-before-load')
        wait_for(lambda: current_page() is None,
                 'ordinary restart returns to closed boundary')
        live_after_restart_first = live_companion_readout('live-after-restart-before-load')
        if ('stored order: unavailable (no live policy state)' not in live_after_restart_first['live_text']
                or 'flag=absent (not evaluated)' not in live_after_restart_first['live_text']):
            raise AssertionError('restart-first readout is not fresh unknown order/flag: %r'
                                 % (live_after_restart_first['live_text'],))
        load_button_ctl = ctx['load_button']
        if str(load_button_ctl.cget('state')) != 'normal':
            raise AssertionError('ordinary Load control is not enabled after restart')
        click_button(load_button_ctl, 'ordinary-load-saved-branch-after-restart')
        wait_for(lambda: current_page() is None,
                 'ordinary load returns to closed boundary')
        live_after_load = live_companion_readout('live-after-load-publication')
        if live_after_load['live_text'] != saved_live_text:
            raise AssertionError('live display does not match the consumed saved document: %r != %r'
                                 % (live_after_load['live_text'], saved_live_text))
        if ('code 1 (CMD_ALLY_ALL_TARGET)' not in live_after_load['live_text']
                or 'flag=1' not in live_after_load['live_text']):
            raise AssertionError('load did not restore saved code1/flag1 contrast: %r'
                                 % (live_after_load['live_text'],))
        if live_after_load['live_text'] == live_after_restart_first['live_text']:
            raise AssertionError('Load arm shows no fresh->saved contrast; stale display would pass')"""
text = replace_once(text, load_anchor, load_replacement,
                   'restart-first discriminating load')

# Gap 2b: after the discriminating Load, drop the old trailing Restart block
# (Restart already ran before Load) and record the contrast row.
restart_anchor = """        restart_button_ctl = None
        for button in BUTTONS:
            try:
                if (button.winfo_exists()
                        and 'Restart calculated RL_5 scenario' in str(button.cget('text'))
                        and str(button.cget('state')) == 'normal'):
                    restart_button_ctl = button
                    break
            except tkinter.TclError:
                continue
        if restart_button_ctl is None:
            raise AssertionError('ordinary Restart control is not enabled at the reunion boundary')
        click_button(restart_button_ctl, 'ordinary-restart-fresh-session')
        wait_for(lambda: current_page() is None,
                 'ordinary restart returns to closed boundary')
        live_after_restart = live_companion_readout('live-after-restart-publication')
        if ('present (1 companion(s)' not in live_after_restart['live_text']
                or 'stored order: unavailable (no live policy state)'
                not in live_after_restart['live_text']):
            raise AssertionError('restart live readout is not the configured fresh session: %r'
                                 % (live_after_restart['live_text'],))
        route['load_restart_publication'] = {
            'saved_document_live_text': saved_live_text,
            'live_after_load': live_after_load['live_text'],
            'live_after_restart': live_after_restart['live_text'],
            'reunion_live_snapshot': reunion_live_snapshot}"""
restart_replacement = """        route['load_restart_publication'] = {
            'saved_document_live_text': saved_live_text,
            'live_after_restart_first': live_after_restart_first['live_text'],
            'live_after_load': live_after_load['live_text'],
            'fresh_to_saved_contrast': True,
            'reunion_live_snapshot': reunion_live_snapshot}"""
text = replace_once(text, restart_anchor, restart_replacement,
                   'contrast record replaces trailing restart')
# The base already carries the publication-aware outer gate (1423 re-baseline
# semantics); only retarget its expected paths to this run tag.
text = replace_once(
    text, "runs/iteration1423-c095-live-readout/attempt1/viewer-scale%d/checkpoint.json",
    "runs/iteration1425-c095-r2-completion/attempt1/viewer-scale%d/checkpoint.json",
    'r2 run-tag in outer gate')
text = replace_once(
    text, "runs/iteration1423-c095-live-readout/attempt1/viewer-scale%d/checkpoint-slot2.json",
    "runs/iteration1425-c095-r2-completion/attempt1/viewer-scale%d/checkpoint-slot2.json",
    'r2 run-tag in outer gate slot2')

compile(text, str(DEST), 'exec')
DEST.write_text(text, encoding='utf-8', newline='')
print(json.dumps({
    'generated': DEST.relative_to(PROJECT).as_posix(),
    'sha256': sha256_file(DEST),
    'base_acceptance': BASE_PATH.relative_to(PROJECT).as_posix(),
    'version_label_replacements': version_label_count,
    'iteration_number_replacements': iteration_count,
    'cycle_revision_replacements': cycle_count,
    'size_bytes': DEST.stat().st_size,
}, ensure_ascii=False, indent=2))
