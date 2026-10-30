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
RUN_DIR = (PROJECT / 'runs' / 'iteration1423-c095-live-readout').resolve()
BASE_PATH = (PROJECT / 'runs' / 'iteration1422-c094-secondary-focus'
             / 'acceptance3.py')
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
assert_writable_target(RUN_DIR, label='Iteration1423 C095 output')
if DEST.exists():
    raise RuntimeError('generated acceptance harness already exists; refusing overwrite')
assert_writable_target(DEST, label='Iteration1423 generated Tk harness')
if not BASE_PATH.is_file():
    raise RuntimeError('retained acceptance3 harness is missing')

base_text = BASE_PATH.read_text(encoding='utf-8')
base_hash = sha256_file(BASE_PATH)
text = base_text

text, version_label_count = replace_all_counted(
    text, 'Iteration1422', 'Iteration1423', 'iteration label')
text, iteration_count = replace_all_counted(
    text, "'iteration': 1422,", "'iteration': 1423,", 'iteration number')
text, cycle_count = replace_all_counted(
    text, "'cycle': 'RE-C094 r3/G2'", "'cycle': 'RE-C095 r1/G2'",
    'cycle revision')

old_reference_block = (
    "BASE_ACCEPTANCE_REFERENCE = 'runs/iteration1421-c094-policy-route/acceptance2.py'\n"
    "BASE_ACCEPTANCE_SHA256 = '43e4bdc3fe0356149a4df6b24386c8250ebf02377a08a9bdbeb894d15edfbea7'\n"
)
new_reference_block = (
    "BASE_ACCEPTANCE_REFERENCE = "
    "'runs/iteration1422-c094-secondary-focus/acceptance3.py'\n"
    "BASE_ACCEPTANCE_SHA256 = '%s'\n"
) % base_hash
text = replace_once(text, old_reference_block, new_reference_block,
                   'retained-harness references')

# 1. Capture the live label widget by its LIVE/PORT_ONLY text: the label is
# a play() local, not in the Load closure, so find it among live widgets.
context_anchor = """    checkpoint_closure = closure_nonlocals(checkpoint_refresh)
"""
context_replacement = """    checkpoint_closure = closure_nonlocals(checkpoint_refresh)
    live_companion_label = None
    for widget in root.winfo_children():
        for candidate in (widget,) + tuple(widget.winfo_children()):
            try:
                if (str(candidate.winfo_class()) == 'Label'
                        and 'LIVE companion/order (PORT_ONLY'
                        in str(candidate.cget('text'))):
                    live_companion_label = candidate
                    break
            except tkinter.TclError:
                continue
        if live_companion_label is not None:
            break
    if live_companion_label is None:
        for label in LABELS:
            try:
                if ('LIVE companion/order (PORT_ONLY'
                        in str(label.cget('text'))):
                    live_companion_label = label
                    break
            except tkinter.TclError:
                continue
"""
text = replace_once(text, context_anchor, context_replacement,
                   'live label context capture')
ctx_anchor = """            'scene': scene, 'checkpoint_closure': checkpoint_closure}"""
ctx_replacement = (
    "            'scene': scene, 'checkpoint_closure': checkpoint_closure,\n"
    "            'live_companion_order_label': live_companion_label}")
text = replace_once(text, ctx_anchor, ctx_replacement,
                   'live label context return')
# Track all Labels the same way Buttons are tracked, so the live readout
# label (a play() local) is capturable without touching product code.
text = replace_once(
    text, "BUTTONS = []\n",
    "BUTTONS = []\nLABELS = []\n",
    'label registry declaration')
text = replace_once(
    text, "ORIGINAL_BUTTON_INIT = tkinter.Button.__init__\n",
    ("ORIGINAL_BUTTON_INIT = tkinter.Button.__init__\n"
     "ORIGINAL_LABEL_INIT = tkinter.Label.__init__\n"),
    'label original declaration')
text = replace_once(
    text, """def capture_button_init(self, *args, **kwargs):
    command = kwargs.get('command')
    ORIGINAL_BUTTON_INIT(self, *args, **kwargs)
    BUTTONS.append(self)
    if command is not None:
        BUTTON_COMMANDS[id(self)] = command
""",
    """def capture_button_init(self, *args, **kwargs):
    command = kwargs.get('command')
    ORIGINAL_BUTTON_INIT(self, *args, **kwargs)
    BUTTONS.append(self)
    if command is not None:
        BUTTON_COMMANDS[id(self)] = command


def capture_label_init(self, *args, **kwargs):
    ORIGINAL_LABEL_INIT(self, *args, **kwargs)
    LABELS.append(self)
""",
    'label capture helper')
text = replace_once(
    text, "    tkinter.Button.__init__ = capture_button_init\n",
    ("    tkinter.Button.__init__ = capture_button_init\n"
     "    tkinter.Label.__init__ = capture_label_init\n"),
    'label capture install')
text = replace_once(
    text, "        tkinter.Button.__init__ = ORIGINAL_BUTTON_INIT\n",
    ("        tkinter.Button.__init__ = ORIGINAL_BUTTON_INIT\n"
     "        tkinter.Label.__init__ = ORIGINAL_LABEL_INIT\n"),
    'label capture restore')
# 2. Live readout observer: read the visible label text and join it to the
# named-member stored state, without mutating anything.
helper_anchor = """    def current_page():
        return ctx['state'].get('dialogue_page')
"""
helper_replacement = """    def current_page():
        return ctx['state'].get('dialogue_page')

    def live_companion_readout(label):
        widget = ctx.get('live_companion_order_label')
        if widget is None or not widget.winfo_exists():
            raise AssertionError('%s: live companion/order label is missing'
                                 % label)
        if not widget.winfo_viewable():
            raise AssertionError('%s: live companion/order label is not visible'
                                 % label)
        try:
            text = str(widget.cget('text'))
        except tkinter.TclError:
            raise AssertionError('%s: live label text is unreadable' % label)
        if 'LIVE companion/order (PORT_ONLY' not in text:
            raise AssertionError('%s: live label lost its LIVE/PORT_ONLY identity: %r'
                                 % (label, text))
        stored = ctx['state'].get('zemfira_policies')
        expected = input_play._live_companion_order_text(
            ctx['state'].get('hero_party_members'), stored)
        if text != expected:
            raise AssertionError('%s: live label differs from stored state: %r != %r'
                                 % (label, text, expected))
        row = {'action': label, 'live_text': text,
               'hero_party_members': normalize(ctx['state'].get('hero_party_members')),
               'stored_readback': normalize(
                   stored.readback('L2_1.P143_Zemfira') if stored is not None else None)}
        route.setdefault('live_readouts', []).append(row)
        screenshot(label)
        return row

    def live_companion_refresh_is_read_only(label):
        before = stable_semantic_snapshot(ctx)
        before_text = live_companion_readout(label + '-before')['live_text']
        ctx['refresh']()
        root.update()
        after = stable_semantic_snapshot(ctx)
        after_text = live_companion_readout(label + '-after')['live_text']
        if before != after:
            raise AssertionError('%s: ordinary refresh mutated session/mover state'
                                 % label)
        if before_text != after_text:
            raise AssertionError('%s: refresh changed the live text without a state change'
                                 % label)
        route.setdefault('live_readouts', []).append(
            {'action': label + '-read-only', 'read_only': True})
"""
text = replace_once(text, helper_anchor, helper_replacement,
                   'live readout observer helpers')

# 3. Initial readout: admitted Zemfira present, order unknown (never code 0).
initial_anchor = """        route['initial_page'] = page_record(page)
        route['initial_choice_rows'] = initial_rows
        screenshot('initial-current-page-and-numbered-hints')
"""
initial_replacement = """        route['initial_page'] = page_record(page)
        route['initial_choice_rows'] = initial_rows
        screenshot('initial-current-page-and-numbered-hints')
        initial_live = live_companion_readout('live-initial-unknown-order')
        if ('present' not in initial_live['live_text']
                or 'stored order: unavailable (no live policy state)'
                not in initial_live['live_text']
                or 'not code 0' not in initial_live['live_text']):
            raise AssertionError('initial live readout is not present/unavailable/not-code-0: %r'
                                 % (initial_live['live_text'],))
        if tuple(ctx['holder'].get('display_size', ())) != expected_size:
            raise AssertionError('live label changed the fitted scene dimensions')
"""
text = replace_once(text, initial_anchor, initial_replacement,
                   'initial live readout assertion')

# 4. After each authored branch, join the rendered LIVE text to the stored
# readback (code0 then code1 incl. retained flag1).
code0_anchor = """        screenshot('authored-policy-code0-acknowledgement-page')
"""
code0_replacement = """        screenshot('authored-policy-code0-acknowledgement-page')
        live0 = live_companion_readout('live-code0-readout')
        if ('code 0 (CMD_ALLY_DO_NOT_FIGHT)' not in live0['live_text']
                or 'flag=1' not in live0['live_text']
                or 'stored flee branch (calculated)' not in live0['live_text']):
            raise AssertionError('code-0 live readout differs from stored readback: %r'
                                 % (live0['live_text'],))
        live_companion_refresh_is_read_only('live-code0-refresh-read-only')
"""
text = replace_once(text, code0_anchor, code0_replacement,
                   'code0 live readout join')
code1_anchor = """        screenshot('authored-policy-code1-acknowledgement-page')
"""
code1_replacement = """        screenshot('authored-policy-code1-acknowledgement-page')
        live1 = live_companion_readout('live-code1-readout')
        if ('code 1 (CMD_ALLY_ALL_TARGET)' not in live1['live_text']
                or 'flag=1' not in live1['live_text']
                or 'AI consequence unsupported' not in live1['live_text']):
            raise AssertionError('code-1 live readout differs from stored readback: %r'
                                 % (live1['live_text'],))
"""
text = replace_once(text, code1_anchor, code1_replacement,
                   'code1 live readout join')

# 5. Removal/reunion: 6645->900 removes Zemfira (live absent, retained order
# is not an active member); legitimate 15090 reunion restores membership.
orders_anchor = """        route['orders_route'] = {
"""
orders_replacement = """        live_removed = live_companion_readout('live-removed-absent')
        if ('absent (0 companion(s): none)' not in live_removed['live_text']
                or 'retained stored order is not an active member'
                not in live_removed['live_text']):
            raise AssertionError('removed live readout still claims an active member: %r'
                                 % (live_removed['live_text'],))
        if tuple(state.get('hero_party_members', ())) != ():
            raise AssertionError('removed roster is not empty')
        route['orders_route'] = {
"""
text = replace_once(text, orders_anchor, orders_replacement,
                   'removal live readout assertion')
reentry_anchor = """        page = open_marker('reentry-dialogue-after-walk')
"""
reentry_replacement = """        page = open_marker('reentry-dialogue-after-walk')
        live_reunion = live_companion_readout('live-reunion-present')
        if 'present (1 companion(s)' not in live_reunion['live_text']:
            raise AssertionError('reunion live readout missed the restored member: %r'
                                 % (live_reunion['live_text'],))
        if tuple(state.get('hero_party_members', ())) != ('L2_1.P143_Zemfira',):
            raise AssertionError('reunion roster holds a duplicate or wrong member')
"""
text = replace_once(text, reentry_anchor, reentry_replacement,
                   'reunion live readout assertion')

# 6+7. Publication round-trip FIRST, then the display-projection edge, then
# the slot/checkpoint snapshot: the ordinary Save intentionally creates the
# run-local checkpoint file, so the pre/post invariant must bracket the
# publication rather than assume continued absence.
pub_anchor = """        wait_for(lambda: current_page() is None, 'post-walk dialogue dismissal')
"""
pub_replacement = """        wait_for(lambda: current_page() is None, 'post-walk dialogue dismissal')
        page = open_marker('publication-reunion-reentry')
        live_reunion_open = live_companion_readout('live-reunion-open-present')
        if 'present (1 companion(s)' not in live_reunion_open['live_text']:
            raise AssertionError('reunion live readout missed the restored member: %r'
                                 % (live_reunion_open['live_text'],))
        dismiss_reunion_page = find_button_by_text('Close calculated Земфира page')
        click_button(dismiss_reunion_page, 'pointer-dismiss-reunion-page')
        wait_for(lambda: current_page() is None,
                 'reunion page dismissal')
        live_reunion = live_companion_readout('live-reunion-present')
        reunion_live_snapshot = {
            'live_text': live_reunion['live_text'],
            'hero_party_members': normalize(state.get('hero_party_members')),
            'stored_readback': normalize(optional_policy_readback())}
        save_button = find_button_by_text('Save RL_5 slot 1 (PORT_ONLY)')
        if str(save_button.cget('state')) != 'normal':
            raise AssertionError('ordinary Save control is not enabled at the reunion boundary')
        click_button(save_button, 'ordinary-save-reunion-branch-slot1')
        root.update()
        from rl5_checkpoint import load_checkpoint as _load_saved_document
        saved_document = _load_saved_document(
            Path(route['run_dir']) / 'checkpoint.json',
            lambda: input_play._rl5_checkpoint_resource_blobs(
                closure_nonlocals(ctx['load_command']).get('native_snapshot_id')))
        saved_live_text = input_play._live_companion_order_text(
            tuple(saved_document.party_members),
            __import__('party').AllyPolicyState(
                dict(saved_document.policies),
                dict(saved_document.policy_flags)))
        load_button_ctl = ctx['load_button']
        if str(load_button_ctl.cget('state')) != 'normal':
            raise AssertionError('ordinary Load control is not enabled at the reunion boundary')
        click_button(load_button_ctl, 'ordinary-load-reunion-branch-slot1')
        wait_for(lambda: current_page() is None,
                 'ordinary load returns to closed boundary')
        live_after_load = live_companion_readout('live-after-load-publication')
        if live_after_load['live_text'] != saved_live_text:
            raise AssertionError('live display does not match the consumed saved document: %r != %r'
                                 % (live_after_load['live_text'], saved_live_text))
        restart_button_ctl = None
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
            'reunion_live_snapshot': reunion_live_snapshot}
        # The ordinary Save above intentionally created the run-local
        # checkpoint file. Re-baseline the slot/checkpoint invariant here so
        # the final comparison proves Load/Restart left it unchanged rather
        # than demanding continued absence.
        route['selected_checkpoint_state_before_input'] = slot_checkpoint_snapshot()
        live_before_edge = live_companion_readout('live-before-display-edge')
        before_edge_snapshot = stable_semantic_snapshot(ctx)
        original_live_text = input_play._live_companion_order_text

        def broken_live_text(_members, _policies):
            raise ValueError('C095 display-projection fault (observer only)')

        input_play._live_companion_order_text = broken_live_text
        try:
            ctx['refresh']()
            root.update()
            broken_text = str(ctx['live_companion_order_label'].cget('text'))
            if 'unavailable' not in broken_text or 'failed closed' not in broken_text:
                raise AssertionError('display-projection fault did not fail closed visibly: %r'
                                     % (broken_text,))
            if stable_semantic_snapshot(ctx) != before_edge_snapshot:
                raise AssertionError('display-projection fault mutated session/mover state')
            route.setdefault('live_readouts', []).append(
                {'action': 'display-projection-fault', 'failed_closed': True,
                 'visible_text': broken_text})
        finally:
            input_play._live_companion_order_text = original_live_text
        if input_play._live_companion_order_text is not original_live_text:
            raise AssertionError('live projection callable was not restored exactly')
        ctx['refresh']()
        root.update()
        live_after_edge = live_companion_readout('live-after-display-edge-recovery')
        if live_after_edge['live_text'] != live_before_edge['live_text']:
            raise AssertionError('same ordinary refresh did not recover CURRENT live text')
        if stable_semantic_snapshot(ctx) != before_edge_snapshot:
            raise AssertionError('display-edge recovery changed session/mover state')
        route.setdefault('live_readouts', []).append(
            {'action': 'display-projection-recovery',
             'callable_restored_exactly': True, 'current_text_recovered': True})
"""
text = replace_once(text, pub_anchor, pub_replacement,
                   'load/restart publication round-trip + display-projection edge')
# The ordinary Save in the publication round-trip intentionally creates the
# run-local checkpoint file. The outer byte gate must compare against the
# post-publication snapshot the scenario recorded, not continued absence.
text = replace_once(
    text, """            route['checkpoint_files_after_viewer'] = checkpoint_pair_snapshot(run_dir)
            route['checkpoint_files_unchanged'] = (
                route['checkpoint_files_before_viewer']
                == route['checkpoint_files_after_viewer'])""",
    """            route['checkpoint_files_after_viewer'] = checkpoint_pair_snapshot(run_dir)
            publication_snapshot = (route.get('selected_checkpoint_state_after_input')
                                    or {}).get('checkpoint_slots')
            if isinstance(publication_snapshot, dict):
                expected_outer = {
                    'viewer_slot_1': {
                        'project_path': 'runs/iteration1423-c095-live-readout/attempt1/viewer-scale%d/checkpoint.json'
                                        % scale,
                        'exists': publication_snapshot.get('1', {}).get('exists'),
                        'size': publication_snapshot.get('1', {}).get('size'),
                        'sha256': publication_snapshot.get('1', {}).get('sha256')},
                    'viewer_slot_2': {
                        'project_path': 'runs/iteration1423-c095-live-readout/attempt1/viewer-scale%d/checkpoint-slot2.json'
                                        % scale,
                        'exists': publication_snapshot.get('2', {}).get('exists'),
                        'size': publication_snapshot.get('2', {}).get('size'),
                        'sha256': publication_snapshot.get('2', {}).get('sha256')},
                    'shared_default_slot_1': route['checkpoint_files_before_viewer'][
                        'shared_default_slot_1'],
                    'shared_default_slot_2': route['checkpoint_files_before_viewer'][
                        'shared_default_slot_2']}
                route['checkpoint_files_unchanged'] = (
                    route['checkpoint_files_after_viewer'] == expected_outer)
            else:
                route['checkpoint_files_unchanged'] = (
                    route['checkpoint_files_before_viewer']
                    == route['checkpoint_files_after_viewer'])""",
    'publication-aware outer checkpoint gate')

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
