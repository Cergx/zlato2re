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
RUN_DIR = (PROJECT / 'runs' / 'iteration1422-c094-secondary-focus').resolve()
BASE_PATH = PROJECT / 'runs' / 'iteration1421-c094-policy-route' / 'acceptance2.py'
DEST = RUN_DIR / 'acceptance3.py'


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
assert_writable_target(RUN_DIR, label='Iteration1422 C094 output')
if DEST.exists():
    raise RuntimeError('generated acceptance harness already exists; refusing overwrite')
assert_writable_target(DEST, label='Iteration1422 generated Tk harness')
if not BASE_PATH.is_file():
    raise RuntimeError('retained acceptance2 harness is missing')

base_text = BASE_PATH.read_text(encoding='utf-8')
base_hash = sha256_file(BASE_PATH)
text = base_text

text, version_label_count = replace_all_counted(
    text, 'Iteration1421', 'Iteration1422', 'iteration label')
text, iteration_count = replace_all_counted(
    text, "'iteration': 1421,", "'iteration': 1422,", 'iteration number')
text, cycle_count = replace_all_counted(
    text, "'cycle': 'RE-C094 r2/G2'", "'cycle': 'RE-C094 r3/G2'", 'cycle revision')
manifest_count = 1
manifest_iter_count = 1

project_anchor = (
    "PROJECT = Path(resolve_host_path('project_root', must_exist=True)).resolve()\n"
)
reference_constants = (
    "BASE_ACCEPTANCE_REFERENCE = "
    "'runs/iteration1421-c094-policy-route/acceptance2.py'\n"
    "BASE_ACCEPTANCE_SHA256 = '%s'\n"
    "POLICY_ROUTE_REFERENCE = "
    "'runs/iteration1085-zemfira-ally-production-consumer/viewer_verify.py'\n"
    "POLICY_ROUTE_REFERENCE_SHA256 = '%s'\n"
) % (base_hash,
     'e6fd1cb4523fe5d6971a53174866b2b5bc7184901e311c001d886acc5e08a27d')
old_reference_block = (
    "BASE_ACCEPTANCE_REFERENCE = 'runs/iteration1420-c094-keyboard/acceptance.py'\n"
    "BASE_ACCEPTANCE_SHA256 = '536171a1dd87eab9b8745ba324f665d56d3fc5fd0c4c63d4301a38fec42ef459'\n"
    "POLICY_ROUTE_REFERENCE = 'runs/iteration1085-zemfira-ally-production-consumer/viewer_verify.py'\n"
    "POLICY_ROUTE_REFERENCE_SHA256 = 'e6fd1cb4523fe5d6971a53174866b2b5bc7184901e311c001d886acc5e08a27d'\n"
)
text = replace_once(text, old_reference_block, reference_constants,
                   'retained-harness references')

secondary_anchor = (
    "        route['secondary_window'] = {\n"
    "            'kind': 'ordinary app-owned BoilingBlood PORT_ONLY effect preview',\n"
    "            'identity': secondary_identity,\n"
    "            'visible': bool(secondary.winfo_viewable())}\n"
    "        def secondary_probe():\n"
)
secondary_probe_block = """        route['secondary_window'] = {
            'kind': 'ordinary app-owned BoilingBlood PORT_ONLY effect preview',
            'identity': secondary_identity,
            'visible': bool(secondary.winfo_viewable())}
        # Iteration1422: observe the ACTUAL secondary toplevel focus, then probe
        # the CURRENT captured Key handler with that actually focused secondary
        # widget. This is a direct handler probe only; it does not claim Win32
        # delivery to the preview HWND.
        secondary_children = list(secondary.winfo_children())
        close_candidate = None
        for child in secondary_children:
            try:
                if (str(child.winfo_class()).casefold() == 'button'
                        and 'Close spell-effect preview' in str(child.cget('text'))
                        and child.winfo_exists() and child.winfo_viewable()):
                    close_candidate = child
                    break
            except tkinter.TclError:
                continue
        if close_candidate is None:
            raise AssertionError('secondary preview lacks a visible Close button')
        close_candidate.focus_force()
        root.update()
        focused_secondary = root.focus_get()
        if focused_secondary is None:
            raise AssertionError('secondary preview focus request returned no widget')
        focused_secondary_toplevel = focused_secondary.winfo_toplevel()
        if focused_secondary_toplevel is not secondary:
            raise AssertionError('observed focus is not inside the owned secondary preview')
        focused_class = str(focused_secondary.winfo_class()).casefold()
        secondary_focus_identity = {
            'widget_class': str(focused_secondary.winfo_class()),
            'toplevel_title': str(secondary.title()),
            'toplevel_same_object': True,
            'widget_toplevel_hwnd': int(top_hwnd(secondary)),
            'secondary_identity': dict(secondary_identity),
            'primary_target_identity': dict(target_identity),
            'foreground_before_probe': window_identity(int(user32.GetForegroundWindow() or 0)),
            'last_input_tick_before_probe': last_input_time()}
        if top_hwnd(secondary) != secondary_identity['hwnd']:
            raise AssertionError('owned secondary HWND changed after focus')
        if KEY_HANDLER is None:
            raise AssertionError('ordinary Tk Key handler was not captured')
        held_dialogue_digits_probe = closure_nonlocals(KEY_HANDLER).get(
            'held_dialogue_digits')
        if not isinstance(held_dialogue_digits_probe, set):
            raise AssertionError('ordinary key handler held-digit set was not captured')
        dispatch_records_probe = route.setdefault('dispatch_calls', [])
        dispatch_start_probe = len(dispatch_records_probe)
        expected_secondary_page = page_record(current_page())
        expected_secondary_snapshot = stable_semantic_snapshot(ctx)
        held_before_secondary = set(held_dialogue_digits_probe)
        probe_event = types.SimpleNamespace(
            keysym='1', state=0, widget=focused_secondary)
        probe_result = KEY_HANDLER(probe_event)
        root.update()
        route.setdefault('tk_key_events', []).append({
            'kind': 'key', 'keysym': '1', 'state': 0,
            'widget_class': str(focused_secondary.winfo_class()),
            'widget_toplevel': int(top_hwnd(secondary)),
            'delivery_claim': 'direct-current-handler-probe-not-win32'})
        if probe_result is not None:
            raise AssertionError('secondary-focused digit 1 was not refused by focus eligibility')
        if current_page() is None or page_record(current_page()) != expected_secondary_page:
            raise AssertionError('secondary-focused probe changed the current dialogue page')
        if stable_semantic_snapshot(ctx) != expected_secondary_snapshot:
            raise AssertionError('secondary-focused probe changed dialogue/non-clock mover state')
        if set(held_dialogue_digits_probe) != held_before_secondary:
            raise AssertionError('focus-ineligible secondary probe recorded a held digit')
        if len(dispatch_records_probe) != dispatch_start_probe:
            raise AssertionError('secondary-focused probe reached the dispatcher')
        if '1' in held_dialogue_digits_probe:
            raise AssertionError('focus-ineligible secondary probe left a held digit')
        route['secondary_focus_direct_probe'] = {
            'kind': 'direct_handler_probe_not_win32',
            'delivery_claim': (
                'direct current-handler call with the actually focused secondary '
                'widget; no Win32 SendInput was delivered to the preview HWND'),
            'focused_widget': secondary_focus_identity,
            'secondary_identity': dict(secondary_identity),
            'primary_target_identity': dict(target_identity),
            'same_secondary_hwnd': (
                secondary_focus_identity['widget_toplevel_hwnd']
                == secondary_identity['hwnd']
                != target_identity['hwnd']),
            'probe': {'keysym': '1', 'state': 0,
                      'handler_result': probe_result,
                      'handler_identity': id(KEY_HANDLER),
                      'page_unchanged': True,
                      'dialogue_and_mover_fields_except_idle_tick_unchanged': True,
                      'dispatcher_not_called': True,
                      'held_digit_untouched': True},
            'current_page_during_probe': expected_secondary_page}
        def secondary_probe():
"""
text = replace_once(text, secondary_anchor, secondary_probe_block,
                   'secondary-focused direct handler probe')

compile(text, str(DEST), 'exec')
DEST.write_text(text, encoding='utf-8', newline='')
print(json.dumps({
    'generated': DEST.relative_to(PROJECT).as_posix(),
    'sha256': sha256_file(DEST),
    'base_acceptance': BASE_PATH.relative_to(PROJECT).as_posix(),
    'base_acceptance_sha256': base_hash,
    'version_label_replacements': version_label_count,
    'iteration_number_replacements': iteration_count,
    'cycle_revision_replacements': cycle_count,
    'manifest_cycle_replacements': manifest_count,
    'manifest_iteration_replacements': manifest_iter_count,
    'size_bytes': DEST.stat().st_size,
}, ensure_ascii=False, indent=2))
