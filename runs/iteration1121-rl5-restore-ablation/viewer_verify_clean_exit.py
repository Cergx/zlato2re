"""Actual-Tk acceptance of the RE-C033 r2 consumer route for the RL_5 Земфира target.

Three arms, each in a fresh real-Tk RL_5 session driven through the real
viewer (`input_play.main(['--play', 'rl_5', ...])`):

  restored      the supported path: stage by ground commands, CHANGE THE CAMERA
                (ordinary follow) BEFORE the target click, reject the stale
                screen point, open the source-calculated page at the correctly
                transformed target point, block modal input, dismiss through the
                PORT_ONLY control, then command and settle the next movement
                with the changed camera, and quit callback-clean.
  ablation      the SAME session with ONLY the target->entry dispatch
                connection removed in this throwaway execution (the marker,
                the entry inputs, the movement, the delivery and the compositor
                stay). The same actual target click must no longer open,
                deliver or display the page, while the ground behaviour is
                unchanged.
  failed-entry  the restored path with the ACTUAL caller fed an invalid entry
                input (the configured-save entry rows are replaced in this
                throwaway execution only). The target click must fail closed:
                no page, no delivery, no default scalar and no unrelated state
                mutation.

  topic900     the authored party loop: open the calculated page 886, select
                the topic reply 6645, select the authored reply 900, check its
                close, the party removal and the L23_zevfira_povtor write,
                then re-open the target and check that the SESSION state -
                not the persisted rows - selects the authored party page
                15090 with its sound and the add-back to the party.

  effect-ablation
                the SAME authored 900 loop with ONLY the newly integrated
                effect connection removed in this throwaway execution: the
                application of the branch's state writes and party commands
                is disabled, while the entry, the topic page, the controls,
                the presentation, the close and the movement stay. The 900
                input must not apply the effect: the session state and the
                party roster stay unchanged and the later entry shows the
                initial page again.
  effect-controls
                the negative and duplicate controls of the new path through
                the REAL caller: a key the current page does not offer, the
                still-unsupported sibling branch, the actually retained old
                callback after the page was replaced and closed, and the
                repeated input after a successful application. None may
                deliver, close, apply an effect or corrupt the state.

The production files are never edited by this harness. Every expectation is
checked; a violated expectation is a failure, not a note.
"""
import argparse
import hashlib
import struct

PACKAGED_DIALOGUE_MEMBER = chr(92).join(
    ('scripts', 'dialogs', 'l2_1',
     'l2_1.p362_zaletny_leader.d362.age.cs'))
import re
import json
import os
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay')]
sys.setrecursionlimit(20000)
import tkinter  # noqa: E402

from PIL import Image, ImageChops  # noqa: E402

from automation.host_paths import immutable_input_roots, resolve_host_path  # noqa: E402
# Import the sibling modules the way the viewer does, so the harness and the
# running viewer share ONE module object.
import input_play  # noqa: E402
import host_data as _host_data  # noqa: E402
from pak_reader import Pak as _Pak  # noqa: E402
import interaction  # noqa: E402
import dialogue_entry  # noqa: E402

SNAPSHOT_ID = 'iteration1046-southwest-detour-command'
CHECKPOINT_PATH = os.path.join(
    'runs', 'iteration1121-rl5-restore-ablation', 'checkpoint.json')
TARGET_WORLD = (774, 796)
CAMERA_ORIGIN = (176, 294)
START_SCREEN = (TARGET_WORLD[0] - CAMERA_ORIGIN[0],
                TARGET_WORLD[1] - CAMERA_ORIGIN[1])
STAGE_CELL = (72, 80)
RESUME_CELL = (71, 79)
CHECKPOINT_CELL = (59, 83)
EXPECTED_KEYS = [886, 892, 6645, 4391]
# The visible row ORDER of the native frame, transcribed from
# runs/iteration1049-zemfira-initial-page/zoom-replies.png.
NATIVE_ROWS = [
    'О чем ты хотел поговорить?',
    'Ни о чем. Пойдем дальше.',
    'Я хотел, что бы ты подождала меня здесь.',
    'Я хотел бы поговорить о твоей манере боя.',
]
ARMS = ('restored', 'ablation', 'failed-entry', 'topic900',
        'effect-ablation', 'effect-controls', 'expansion-ablation',
        'expansion-controls', 'expansion-wrong-context', 'composed',
        'ally', 'ally-ablation', 'ally-wrong-actor',
        'ally-unsupported-policy', 'ally-4502', 'ally-4502-noorder',
        'ally-4502-post', 'ally-4502-close-ablation',
        'ally-4502-source-refusal',
        'checkpoint-write', 'checkpoint-resume',
        'checkpoint-write-unconfigured', 'checkpoint-resume-unconfigured',
        'checkpoint-resume-ablated')


def closure_values(function):
    """The captured values of a function's closure cells."""
    values = []
    for cell in (getattr(function, '__closure__', None) or ()):
        try:
            values.append(cell.cell_contents)
        except ValueError:
            continue
    return values


def find_closure(function, predicate):
    for value in closure_values(function):
        try:
            if predicate(value):
                return value
        except Exception:
            continue
    return None


def _import_closure(entry):
    """Every local module the given replay modules import, transitively."""
    import importlib.util
    seen = set()
    queue = list(entry)
    while queue:
        name = queue.pop()
        if name in seen:
            continue
        seen.add(name)
        path = ROOT / name
        if not path.is_file():
            continue
        text = path.read_text(encoding='utf-8', errors='replace')
        for match in re.finditer(
                r'^\s*(?:from\s+([A-Za-z_][A-Za-z0-9_]*)|import\s+([A-Za-z_][A-Za-z0-9_]*))',
                text, re.M):
            module = match.group(1) or match.group(2)
            candidate = 'replay/%s.py' % module
            if (ROOT / candidate).is_file() and candidate not in seen:
                queue.append(candidate)
    return sorted(seen)


def source_identity():
    """SHA-256 of the COMPLETE dependency set this run depends on.

    The closure is the transitive local import closure of the route's modules
    plus the admitted capture, so every module the route can execute is
    pinned, not only the six that were named before.
    """
    entry = ['replay/input_play.py', 'replay/dialogue_entry.py',
             'replay/cs_dialogue.py', 'replay/interaction.py',
             'replay/dialogue_delivery.py', 'replay/ground_movement.py',
             'replay/dialogue_text.py', 'replay/party.py']
    files = list(_import_closure(entry))
    files.append('evidence/rl5-hero-name-capture.json')
    return {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
            for name in sorted(files)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--scale', type=int, required=True)
    parser.add_argument('--run-tag', required=True)
    parser.add_argument('--arm',
                        choices=('restored', 'rejection', 'topic900',
                                 'effect-ablation', 'effect-controls',
                                 'expansion-ablation', 'expansion-controls',
                                 'expansion-wrong-context', 'composed',
                                 'ally', 'ally-ablation',
                                 'ally-wrong-actor',
                                 'ally-unsupported-policy',
                                 'ally-4502', 'ally-4502-noorder',
                                 'ally-4502-post',
                                 'ally-4502-close-ablation',
                                 'ally-4502-source-refusal',
                                 'checkpoint-write', 'checkpoint-resume',
        'checkpoint-write-unconfigured', 'checkpoint-resume-unconfigured',
        'checkpoint-resume-ablated'),
                        default='restored')
    args = parser.parse_args()
    scale = args.scale
    arm = args.arm
    assert scale >= 1

    out = ROOT / 'runs' / 'iteration1121-rl5-restore-ablation' / args.run_tag
    project = resolve_host_path('project_root').resolve()
    assert out.resolve().is_relative_to(project)
    for name, protected in immutable_input_roots().items():
        protected = protected.resolve()
        assert out.resolve() != protected and protected not in out.resolve().parents, name
    out.mkdir(parents=True, exist_ok=True)
    acquisition_source_identity = source_identity()
    acquisition_harness_sha256 = hashlib.sha256(
        Path(__file__).read_bytes()).hexdigest()
    checkpoint_payload_at_start = None
    checkpoint_document_at_start = None
    if arm in ('checkpoint-resume', 'checkpoint-resume-unconfigured',
               'checkpoint-resume-ablated'):
        checkpoint_payload_at_start = Path(CHECKPOINT_PATH).read_bytes()
        checkpoint_document_at_start = json.loads(
            checkpoint_payload_at_start.decode('utf-8'))
        (out / 'checkpoint-read-before-launch.json').write_bytes(
            checkpoint_payload_at_start)

    buttons, labels, commands, errors, failures = [], [], [], [], []
    delivered_pages = []
    counters = {'phase': 'start', 'callback_errors': [], 'arm': arm}

    old_button_init = tkinter.Button.__init__
    old_label_init = tkinter.Label.__init__
    if arm == 'checkpoint-resume-ablated':
        # The RESTORE-ONLY ablation removes the complete movement-state
        # application while retaining checkpoint parsing and UI controls.
        import ground_movement as _ground_movement
        counters['original_restore_position'] =             _ground_movement.GroundMovement.restore_position

        def no_restore_position(self, world_position, float_world, camera,
                                heading, camera_follow_enabled):
            counters['restore_application_removed'] = True
            return self.controlled.world_position

        _ground_movement.GroundMovement.restore_position = no_restore_position

    old_mainloop = tkinter.Tk.mainloop
    old_receive = interaction.DialoguePresentation.receive
    original_entry_rows = dialogue_entry.configured_area_save_rows
    original_target_hit = dialogue_entry.zemfira_target_hit

    def capture_button(self, *a, **kw):
        old_button_init(self, *a, **kw)
        buttons.append(self)
        commands.append(kw.get('command'))

    def capture_label(self, *a, **kw):
        old_label_init(self, *a, **kw)
        labels.append(self)

    def capture_receive(self, record, resolve_content):
        if counters.get('ablate_close_clear'):
            # The cancel-to-close connection: the presentation's CLEAR is
            # removed for this execution, so the close cannot complete.
            phrase, count = struct.unpack_from('<III', record)[1:3]
            if phrase == 0 and count == 0:
                counters['close_clear_ablated'] = \
                    counters.get('close_clear_ablated', 0) + 1
                return 'CLEARED_BLOCKED'
        result = old_receive(self, record, resolve_content)
        try:
            content = self.content
            delivered_pages.append({
                'result': result,
                'content': (None if content is None else {
                    'keys': list(content.get('keys', ())),
                    'lines': list(content.get('lines', ())),
                    'speaker': content.get('speaker'),
                    'source': content.get('source'),
                }),
            })
        except Exception as exc:  # pragma: no cover - observation only
            delivered_pages.append({'result': result, 'error': str(exc)})
        return result

    tkinter.Button.__init__ = capture_button
    tkinter.Label.__init__ = capture_label
    interaction.DialoguePresentation.receive = capture_receive

    def live_button(prefix):
        for button in buttons:
            try:
                if button.winfo_exists() and str(button.cget('text')).startswith(prefix):
                    return button
            except tkinter.TclError:
                pass
        raise AssertionError('live button not found: ' + prefix)

    def expect(condition, message):
        if not condition:
            failures.append(message)

    def mainloop(root, *a, **kw):
        counters['mainloop_calls'] = counters.get('mainloop_calls', 0) + 1
        root.geometry('+12+12')
        root.update()
        pan_button = live_button('Pan view up')
        pan_command = commands[buttons.index(pan_button)]
        pan_viewport = find_closure(
            pan_command, lambda v: getattr(v, '__name__', '') == 'pan_viewport')
        refresh = find_closure(
            pan_viewport, lambda v: getattr(v, '__name__', '') == 'refresh')
        movement = find_closure(
            pan_viewport, lambda v: hasattr(v, 'command_screen')
            and hasattr(v, 'controlled'))
        holder = find_closure(
            refresh, lambda v: isinstance(v, dict) and 'frame' in v)
        scene = find_closure(
            refresh, lambda v: hasattr(v, 'lightmap_bytes') and hasattr(v, 'persons'))
        sprite = find_closure(
            refresh, lambda v: isinstance(v, Image.Image))
        state = find_closure(
            refresh, lambda v: isinstance(v, dict)
            and 'dialogue_index' in v and 'zemfira_page' in v)
        entity_presentation = find_closure(
            refresh, lambda v: hasattr(v, 'frame') and hasattr(v, 'describe'))
        assert movement is not None and holder is not None and scene is not None
        assert state is not None, 'the live viewer state was not found'
        label = None
        for candidate in labels:
            try:
                if candidate.winfo_exists() and str(candidate.cget('image')):
                    label = candidate
                    break
            except tkinter.TclError:
                continue
        assert label is not None, 'the live image label was not found'
        expect_w = 1024 // scale
        expect(label.winfo_width() == expect_w,
               'the viewer width %r is not %d' % (label.winfo_width(), expect_w))

        def report_callback_exception(exc_type, exc_value, exc_tb):
            text = ''.join(traceback.format_exception(exc_type, exc_value, exc_tb))
            counters['callback_errors'].append({'phase': counters['phase'],
                                                'traceback': text})

        root.report_callback_exception = report_callback_exception

        # ---- the two throwaway arms -------------------------------------
        if arm == 'ablation':
            # Remove ONLY the target->entry dispatch connection in this
            # throwaway execution: the hit routing that connects the target
            # input to the entry is disabled. The marker, the entry inputs,
            # the normal movement, the delivery and the compositor stay, and
            # the production files are untouched.
            dialogue_entry.zemfira_target_hit = lambda *a, **k: False
            counters['ablation'] = (
                'target->entry dispatch connection removed (hit routing '
                'disabled in this execution only)')
            # The retained parts must still be present.
            expect(state['zemfira_target'] is not None,
                   'the target marker was removed by the ablation')
            rows = dialogue_entry.configured_area_save_rows('RL_5')
            expect(rows.get('L23_zevfira_povtor') == 10.0,
                   'the entry inputs were removed by the ablation')
        elif arm == 'effect-ablation':
            # Remove ONLY the newly integrated effect connection in this
            # throwaway execution: the application of the branch's state
            # writes and party commands. The entry, the topic page, the
            # controls, the presentation, the close and the movement stay,
            # and the production files are untouched.
            input_play.apply_zemfira_branch = lambda state, calculated: None
            counters['ablation'] = (
                'the branch effect connection removed (the state writes and '
                'the party commands are not applied in this execution only)')
        elif arm == 'composed':
            counters['ablation'] = 'none: the positive arm keeps every part'
        elif arm == 'ally-ablation':
            # Remove ONLY the command->policy application in this throwaway
            # execution: the graph, the text, the controls, the roster and the
            # ordinary movement stay, and the production files are untouched.
            import party as _party
            counters['original_apply_policy'] = _party.apply_policy_command

            def no_policy(members, policies, policy_name, person=None):
                return policies, policies.readback(person)
            _party.apply_policy_command = no_policy
            counters['ablation'] = (
                'the command->policy application removed (no policy is '
                'stored in this execution only)')
        elif arm == 'ally-wrong-actor':
            # The admitted roster does not contain the named actor, so the
            # command must be refused. The roster is emptied in the first
            # phase, because the viewer's setup has already run by then.
            counters['controls'] = 'the named actor is not in the party'
        elif arm == 'ally-unsupported-policy':
            # The packaged policy name is not one of the native literals.
            import party as _party
            counters['original_policy_codes'] = _party.POLICY_CODES
            _party.POLICY_CODES = {
                name: code for name, code in _party.POLICY_CODES.items()
                if name != 'CMD_ALLY_ALL_TARGET'}
            counters['controls'] = 'the policy name is not a native literal'
        elif arm == 'expansion-ablation':
            # Remove ONLY the token-expansion connection in this throwaway
            # execution: the presented text keeps the raw packaged token.
            input_play._expand_zemfira_lines = (
                lambda source_lines, *a, **kw: list(source_lines))
            counters['ablation'] = (
                'the token-expansion connection removed (the raw packaged '
                'token stays in the presented text)')
        elif arm == 'expansion-controls':
            # The ADMITTED CAPTURE is made unavailable in this throwaway
            # execution only; the page must fail closed.
            import dialogue_text as _dialogue_text

            def missing_capture(area_key, slot=1, repo_root=None):
                raise _dialogue_text.AdmittedCaptureError(
                    'the admitted hero name capture is unavailable')
            counters['original_loader'] = _dialogue_text.load_admitted_hero_name
            _dialogue_text.load_admitted_hero_name = missing_capture
            counters['controls'] = 'the admitted capture is unavailable'
        elif arm == 'expansion-wrong-context':
            # A capture of ANOTHER session is returned in this throwaway
            # execution only; the viewer must refuse it.
            import dialogue_text as _dialogue_text

            def foreign_capture(area_key, slot=1, repo_root=None):
                return {'hero_name': 'Вертас', 'area_key': 'L1_3', 'slot': 1,
                        'source': 'foreign capture'}
            counters['original_loader'] = _dialogue_text.load_admitted_hero_name
            _dialogue_text.load_admitted_hero_name = foreign_capture
            counters['controls'] = 'the admitted capture is of another session'
        elif arm == 'effect-controls':
            counters['ablation'] = 'none: the controls arm keeps every '
            counters['controls'] = 'negative and duplicate controls'
        elif arm == 'failed-entry':
            # The ACTUAL caller is fed an invalid entry input in this
            # throwaway execution only; the authoritative saves are untouched.
            def broken_entry_rows(area_key='RL_5'):
                rows = dict(original_entry_rows(area_key))
                rows.pop('L23_zevfira_povtor', None)
                return rows
            dialogue_entry.configured_area_save_rows = broken_entry_rows
            counters['failed_entry_patch'] = 'L23_zevfira_povtor removed'

        def guarded(fn):
            def run():
                name = getattr(fn, '__name__', '?')
                runs = counters.setdefault('phase_runs', {})
                runs[name] = runs.get(name, 0) + 1
                # The controls arm opens the target twice BY DESIGN: once
                # after the unsupported branch and once after the 900 close.
                repeatable = (arm in ('effect-controls',
                                      'ally-4502-post',
                                      'ally-4502-close-ablation',
                                      'ally-4502-source-refusal')
                              and name in ('reopen_target', 'after_reopen',
                                           'reopen_target2', 'after_reopen2',
                                           'select_4502'))                     or (arm in ('ally-ablation', 'ally-wrong-actor',
                                'ally-unsupported-policy')
                        and name in ('reopen_target', 'after_reopen',
                                     'reopen_target2', 'after_reopen2'))
                if not name.startswith('settle_') and not repeatable:
                    expect(runs[name] == 1,
                           'phase %s ran %d times' % (name, runs[name]))
                try:
                    fn()
                except Exception:
                    text = traceback.format_exc()
                    errors.append(text)
                    print('PHASE %s FAILED\n%s' % (name, text), flush=True)
                    # Never leave the Tk loop running: end the session so the
                    # result is still written.
                    def end_session():
                        counters['phase'] = 'finish'
                        try:
                            root.destroy()
                        except tkinter.TclError:
                            pass
                    root.after(100, guarded(end_session))
            return run

        def step(fn, delay=120):
            root.after(delay, guarded(fn))

        def settle_then(next_phase, budget=[60]):
            def probe():
                if movement.moving and budget[0] > 0:
                    budget[0] -= 1
                    root.after(100, guarded(probe))
                    return
                counters['settle_budget_left'] = budget[0]
                step(next_phase, 50)
            probe.__name__ = 'settle_probe'
            root.after(100, guarded(probe))

        def click_image(x, y):
            label.event_generate('<Button-1>', x=int(x // scale),
                                 y=int(y // scale))
            root.update()

        def cell_screen(cell):
            from ground_movement import CELL_SIZE
            camera = movement.camera
            return (cell[0] * CELL_SIZE[0] + 6 - camera[0],
                    cell[1] * CELL_SIZE[1] + 4 - camera[1])

        def target_screen():
            return [TARGET_WORLD[0] - movement.camera[0],
                    TARGET_WORLD[1] - movement.camera[1]]

        def world_state():
            return {
                'world': list(movement.controlled.world_position),
                'cell': [movement.controlled.x // 12, movement.controlled.y // 9],
                'camera': list(movement.camera),
                'destination': (list(movement.destination)
                                if movement.destination else None),
                'page_open': state['zemfira_page'] is not None,
                'dialogue_index': state['dialogue_index'],
                'dialogue_error': state['dialogue_error'],
                'page_keys': (list(state['zemfira_page']['keys'])
                              if state['zemfira_page'] else None),
                'session_state': (dict(state['zemfira_session_state'])
                                  if state['zemfira_session_state'] else None),
                'party_members': (list(state['hero_party_members'])
                                  if state['hero_party_members'] is not None
                                  else None),
            }

        def frame():
            return holder.get('frame')

        def save_phase_frame(name):
            """The phase-specific frame of the session's own output."""
            image = frame()
            if image is None:
                return
            try:
                image.save(str(out / ('phase-%s.png' % name)))
            except Exception as exc:  # pragma: no cover - observation only
                counters.setdefault('frame_errors', []).append(
                    '%s: %s' % (name, exc))

        frame_width = 1024 // scale
        frame_height = 768 // scale
        dialogue_box = (12, 12, max(24, min(1010, frame_width - 12)),
                        max(50, min(235, frame_height - 12)))

        TOPIC_ROWS = ['Как скажешь, Cergx . Только возвращайся, ладно?',
                      'Я не надолго.']
        TOPIC_SOURCE_ROWS = ['Как скажешь, %%HeroName . Только возвращайся, ладно?',
                             'Я не надолго.']

        def expected_topic_frame(rows):
            base = input_play.compose_movement_view(
                scene, movement, sprite, scale=scale,
                presentation=entity_presentation,
                target_markers=((state['zemfira_target'],)
                                if state['zemfira_target'] else ()))
            base = input_play.overlay_dialogue(
                base, rows, box=dialogue_box, speaker='Земфира')
            return input_play._overlay_static_hud(base, static_hud_layer())

        def check_rendered_topic(rows, label):
            """The topic page's dialoguE box must match the rendered rows."""
            current = frame()
            expected = expected_topic_frame(rows)
            diff = ImageChops.difference(
                current.crop(dialogue_box[:2] + (
                    min(dialogue_box[2], current.width),
                    min(dialogue_box[3], current.height))),
                expected.crop(dialogue_box[:2] + (
                    min(dialogue_box[2], expected.width),
                    min(dialogue_box[3], expected.height))))
            bbox = diff.getbbox()
            counters['rendered_' + label] = {
                'rows': list(rows), 'diff_bbox': bbox,
            }
            expect(bbox is None,
                   'the rendered topic dialoguE box differs from the expected '
                   'rows: %r' % (bbox,))

        def expected_page_frame():
            base = input_play.compose_movement_view(
                scene, movement, sprite, scale=scale,
                presentation=entity_presentation,
                target_markers=((state['zemfira_target'],)
                                if state['zemfira_target'] else ()))
            base = input_play.overlay_dialogue(
                base, NATIVE_ROWS, box=dialogue_box, speaker='Земфира')
            return input_play._overlay_static_hud(base, static_hud_layer())

        def static_hud_layer():
            return find_closure(
                refresh, lambda v: isinstance(v, Image.Image) and v is not sprite)

        def stage():
            counters['phase'] = 'stage'
            if arm in ('checkpoint-resume', 'checkpoint-resume-unconfigured',
                       'checkpoint-resume-ablated'):
                # The PUBLISHED movement state in this fresh process.
                restored = {
                    'world': list(movement.controlled.world_position),
                    'float_world': list(movement.controlled.float_world),
                    'cell': list(movement.current_cell),
                    'camera': list(movement.camera),
                    'heading': movement.heading,
                    'camera_follow_enabled': movement.camera_follow_enabled,
                    'party_members': list(state['hero_party_members'] or ()),
                    'session_overrides': dict(
                        state['zemfira_session_state'] or {}),
                }
                stored = state.get('zemfira_policies') or None
                readback = stored.readback('L2_1.P143_Zemfira') if stored else None
                restored['policy_readback'] = readback
                counters['restored_state'] = restored
                if arm == 'checkpoint-resume-ablated':
                    expected = checkpoint_document_at_start
                    expect(expected is not None,
                           'ablation did not parse the checkpoint bytes')
                    expect(counters.get('restore_application_removed') is True,
                           'restore-only application was not removed')
                    ablation_comparison = {}
                    for saved, live in (
                            ('world_position', 'world'),
                            ('float_world', 'float_world'),
                            ('cell', 'cell'), ('camera', 'camera'),
                            ('heading', 'heading'),
                            ('camera_follow_enabled',
                             'camera_follow_enabled')):
                        actual = restored[live]
                        wanted = expected[saved]
                        ablation_comparison[live] = {
                            'saved': wanted, 'live': actual,
                            'different': actual != wanted}
                        expect(actual != wanted,
                               'restore ablation still applied saved %s'
                               % saved)
                    counters['restore_ablation_comparison'] = (
                        ablation_comparison)
                    initial_frame = frame()
                    expect(initial_frame is not None,
                           'ablation initial canvas frame is unavailable')
                    if initial_frame is not None:
                        initial_frame.save(
                            out / 'checkpoint-ablation-before-stage.png')
                    step(quit_viewer, 250)
                    return
                if checkpoint_document_at_start is not None:
                    counters['checkpoint_read_before_launch'] = {
                        'bytes': len(checkpoint_payload_at_start),
                        'sha256': hashlib.sha256(
                            checkpoint_payload_at_start).hexdigest()}
                    if arm in ('checkpoint-resume',
                               'checkpoint-resume-unconfigured'):
                        expected = checkpoint_document_at_start
                        for saved, live in (
                                ('world_position', 'world'),
                                ('float_world', 'float_world'),
                                ('cell', 'cell'), ('camera', 'camera'),
                                ('heading', 'heading'),
                                ('camera_follow_enabled',
                                 'camera_follow_enabled'),
                                ('party_members', 'party_members'),
                                ('session_overrides', 'session_overrides')):
                            expect(restored[live] == expected[saved],
                                   'restored %s differs from prelaunch bytes'
                                   % saved)
                labelling = []
                for label in labels:
                    try:
                        if label.winfo_exists():
                            labelling.append(str(label.cget('text')))
                    except tkinter.TclError:
                        pass
                counters['checkpoint_labelling'] = [
                    text for text in labelling
                    if 'checkpoint' in text.lower() or 'RL_5 session' in text]
                expect(any('Resumed a calculated RL_5 session (PORT_ONLY)'
                           in text for text in labelling),
                       'the restored session is not labelled as a PORT_ONLY '
                       'restore: %r' % (counters['checkpoint_labelling'],))
                expect(any('not a native save' in text
                           for text in labelling),
                       'the restored session does not disclaim the native '
                       'save: %r' % (counters['checkpoint_labelling'],))
                expect(restored['party_members'] == ['L2_1.P143_Zemfira'],
                       'the restored roster is not the admitted one: %r'
                       % (restored['party_members'],))
                if arm == 'checkpoint-resume':
                    expect(readback is not None
                           and readback.get('readback') == 'POLICY_SET'
                           and readback.get('policy_code') == 1,
                           'the restored policy is not the stored authored one: %r'
                           % (readback,))
                elif arm == 'checkpoint-resume-unconfigured':
                    expect(not checkpoint_document_at_start['policies']
                           and not checkpoint_document_at_start['policy_flags'],
                           'the no-policy checkpoint contains authored state')
                    expect(readback is not None
                           and readback.get('readback') == 'NO_POLICY',
                           'the unconfigured session gained a policy: %r'
                           % (readback,))
                if arm in ('checkpoint-resume',
                           'checkpoint-resume-unconfigured'):
                    frame().save(out / 'checkpoint-restored-before-stage.png')
            if arm == 'ally-wrong-actor':
                # The admitted roster of THIS execution does not contain
                # the named actor: the policy command must be refused.
                state['hero_party_members'] = ()
                counters['wrong_actor_roster'] = list(
                    state['hero_party_members'] or ())
            counters['phase'] = 'stage'
            counters['before_stage'] = world_state()
            click_image(*cell_screen(STAGE_CELL))
            settle_then(camera_change)

        def camera_change():
            # An ordinary follow/pan BEFORE the target click: the retained
            # runs opened at the start camera and panned only afterwards.
            counters['phase'] = 'camera-change'
            counters['camera_before'] = list(movement.camera)
            keep_restored_follow = (
                arm in ('checkpoint-resume', 'checkpoint-resume-unconfigured')
                and movement.camera_follow_enabled)
            if keep_restored_follow:
                follow_button = live_button(
                    'Disable camera follow (PORT_ONLY)')
                counters['restored_follow_button'] = str(
                    follow_button.cget('text'))
            else:
                live_button('Enable camera follow (PORT_ONLY)').invoke()
            root.update()
            counters['camera_after'] = list(movement.camera)
            if keep_restored_follow:
                expect(counters['camera_after'] == counters['camera_before'],
                       'the restored camera changed before the target click: '
                       '%r -> %r' % (counters['camera_before'],
                                     counters['camera_after']))
            else:
                expect(counters['camera_after'] != counters['camera_before'],
                       'the camera did not change before the target click')
            step(stale_point, 250)

        def stale_point():
            counters['phase'] = 'stale-point'
            counters['stale_point'] = list(START_SCREEN)
            counters['current_target_point'] = target_screen()
            expect(counters['stale_point'] != counters['current_target_point'],
                   'the stale point and the transformed point are identical')
            counters['before_stale'] = world_state()
            click_image(*counters['stale_point'])
            settle_then(after_stale)

        def after_stale():
            counters['phase'] = 'after-stale'
            counters['after_stale'] = world_state()
            expect(not counters['after_stale']['page_open'],
                   'the stale screen point opened a page')
            step(target_click, 200)

        def target_click():
            counters['phase'] = 'target-click'
            counters['target_point'] = target_screen()
            click_image(*counters['target_point'])
            step(after_target, 500)

        def after_target():
            counters['phase'] = 'after-target'
            counters['after_target'] = world_state()
            displayed = [row for row in delivered_pages
                         if row.get('result') == 'DISPLAYED']
            if arm in ('restored', 'rejection', 'topic900', 'effect-ablation',
                       'effect-controls', 'expansion-ablation',
                       'expansion-controls', 'expansion-wrong-context',
                       'composed') or arm.startswith('ally')                     or arm.startswith('checkpoint'):
                expect(counters['after_target']['page_open'],
                       'the transformed target click did not open a page: %r'
                       % counters['after_target'])
                expect(len(displayed) == 1,
                       'expected one delivered page, got %d' % len(displayed))
                if displayed:
                    content = displayed[0]['content'] or {}
                    expect(content.get('keys') == EXPECTED_KEYS,
                           'delivered keys %r are not %r'
                           % (content.get('keys'), EXPECTED_KEYS))
                    expect(content.get('lines') == NATIVE_ROWS,
                           'the delivered row order %r is not the native order'
                           % (content.get('lines'),))
                current = frame()
                if current is not None:
                    current.save(out / 'page-open.png')
                    expected = expected_page_frame()
                    diff = ImageChops.difference(
                        current.crop(dialogue_box[:2] + (
                            min(dialogue_box[2], current.width),
                            min(dialogue_box[3], current.height))),
                        expected.crop(dialogue_box[:2] + (
                            min(dialogue_box[2], expected.width),
                            min(dialogue_box[3], expected.height))))
                    counters['page_pixel_exact'] = diff.getbbox() is None
                    expect(diff.getbbox() is None,
                           'the displayed dialogue box is not the composition of '
                           'the delivered page: %r' % (list(diff.getbbox() or []),))
            else:
                expect(not counters['after_target']['page_open'],
                       'the target click opened a page in the %s arm' % arm)
                expect(not displayed,
                       'the target click delivered a page in the %s arm' % arm)
                counters['dialogue_error_after_failed_entry'] = \
                    counters['after_target']['dialogue_error']
                if arm == 'failed-entry':
                    expect(counters['after_target']['dialogue_error'],
                           'the failed entry input produced no visible error')
            if arm == 'rejection':
                step(reject_invalid, 250)
            elif arm == 'topic900':
                step(select_topic900, 250)
            elif arm == 'expansion-ablation':
                step(select_topic900, 250)
            elif arm in ('expansion-controls', 'expansion-wrong-context',
                         'composed'):
                step(select_topic900, 250)
            elif arm.startswith('ally') or arm.startswith('checkpoint'):
                step(select_4391, 250)
            elif arm in ('effect-ablation', 'effect-controls'):
                step(effect_chain, 250)
            else:
                step(select_reply, 250)

        def reply_control(key_hex=None):
            """The reply button and the REAL caller it invokes.

            Without a key the CURRENT page's first calculated reply row is
            used; with a key that exact row is selected.
            """
            for index, candidate in enumerate(buttons):
                try:
                    if not candidate.winfo_exists():
                        continue
                    text = str(candidate.cget('text'))
                    if not text.startswith('Choose calculated PORT_ONLY'):
                        continue
                    if key_hex is None or key_hex in text:
                        return candidate, commands[index]
                except tkinter.TclError:
                    pass
            counters['button_texts'] = [
                str(b.cget('text'))[:80] for b in buttons if b.winfo_exists()]
            raise AssertionError('the calculated 892 reply control was not found')

        def select_reply():
            counters['phase'] = 'select-reply'
            button, caller = reply_control()
            counters['reply_button_text'] = str(button.cget('text'))[:120]
            counters['deliveries_before_reply'] = len(delivered_pages)
            button.invoke()
            step(after_reply, 400)

        def reject(key, label, next_phase):
            """Send one rejected key through the REAL caller and check it."""
            counters['phase'] = 'reject-' + label
            _button, caller = reply_control()
            before = world_state()
            counters['deliveries_before_reject'] = len(delivered_pages)
            caller(key)
            after = world_state()
            counters['reject_' + label] = {
                'key': key,
                'before': before,
                'after': after,
                'deliveries': len(delivered_pages),
            }
            expect(after['page_open'] == before['page_open'],
                   'the %s reply changed the page state' % label)
            expect(len(delivered_pages) == counters['deliveries_before_reject'],
                   'the %s reply delivered a record' % label)
            expect(state['zemfira_closed_reply'] is None,
                   'the %s reply recorded a close' % label)
            expect(after['world'] == before['world'],
                   'the %s reply moved the actor' % label)
            step(next_phase, 250)

        def effect_chain():
            """The first step of the effect arms."""
            counters['phase'] = 'effect-chain'
            if arm == 'effect-controls':
                step(control_unsupported_branch, 250)
            else:
                step(select_topic900, 250)

        def control_wrong_page():
            """A key the CURRENT page does not offer must be rejected.

            The command is the retained 4391 command of the initial page; the
            current page is the topic page 899/900, which does not offer it.
            """
            counters['phase'] = 'control-wrong-page'
            before = world_state()
            counters['deliveries_before_wrong_page'] = len(delivered_pages)
            counters['retained_4391_caller'](4391)
            after = world_state()
            counters['control_wrong_page'] = {
                'before': before, 'after': after,
                'deliveries': len(delivered_pages),
            }
            expect(after['page_open'] == before['page_open'],
                   'the wrong-page reply changed the page state')
            expect(after['page_keys'] == before['page_keys'],
                   'the wrong-page reply changed the page')
            expect(after['page_keys'] == [899, 900],
                   'the wrong-page control did not run on the topic page: %r'
                   % (after['page_keys'],))
            expect(len(delivered_pages) == counters['deliveries_before_wrong_page'],
                   'the wrong-page reply delivered a record')
            expect(state['zemfira_closed_reply'] is None,
                   'the wrong-page reply recorded a close')
            expect(after['session_state'] == before['session_state'],
                   'the wrong-page reply mutated the session state')
            expect(after['party_members'] == before['party_members'],
                   'the wrong-page reply mutated the party roster')
            counters['button_texts_after_wrong_page'] = [
                str(b.cget('text'))[:80] for b in buttons if b.winfo_exists()]
            step(select_reply900, 250)

        def control_unsupported_branch():
            """The still-unsupported sibling branch must fail closed."""
            counters['phase'] = 'control-unsupported-branch'
            button, caller = reply_control('0x1127')
            counters['retained_4391_caller'] = caller
            counters['deliveries_before_unsupported'] = len(delivered_pages)
            before = world_state()
            button.invoke()
            step(after_unsupported_branch, 400)

        def after_unsupported_branch():
            counters['phase'] = 'after-unsupported-branch'
            counters['after_unsupported_branch'] = world_state()
            expect(counters['after_unsupported_branch']['page_keys']
                   == [4394, 4443, 4462, 4502],
                   'the 4391 reply did not open the authored page 4394: %r'
                   % (counters['after_unsupported_branch']['page_keys'],))
            step(control_unsupported_effect, 250)

        def control_unsupported_effect():
            """The RS_AllyCmd branch is not supported and must fail closed."""
            counters['phase'] = 'control-unsupported-effect'
            _button, caller = reply_control('0x115B')
            before = world_state()
            counters['deliveries_before_unsupported_effect'] = len(delivered_pages)
            caller(4443)
            after = world_state()
            counters['control_unsupported_effect'] = {
                'before': before, 'after': after,
                'deliveries': len(delivered_pages),
            }
            expect(after['dialogue_error'] is not None,
                   'the unsupported branch produced no visible error')
            expect(len(delivered_pages) == counters['deliveries_before_unsupported_effect'],
                   'the unsupported branch delivered a record')
            expect(state['zemfira_closed_reply'] is None,
                   'the unsupported branch recorded a close')
            expect(after['session_state'] == before['session_state'],
                   'the unsupported branch mutated the session state')
            expect(after['party_members'] == before['party_members'],
                   'the unsupported branch mutated the party roster')
            step(dismiss_unsupported, 250)

        def dismiss_unsupported():
            """Leave the unsupported branch's page and return to the target."""
            counters['phase'] = 'dismiss-unsupported'
            live_button('Close calculated Земфира page').invoke()
            step(after_dismiss_unsupported, 300)

        def after_dismiss_unsupported():
            counters['phase'] = 'after-dismiss-unsupported'
            counters['after_dismiss_unsupported'] = world_state()
            expect(not counters['after_dismiss_unsupported']['page_open'],
                   'the unsupported branch page was not dismissed')
            step(reopen_target, 250)

        def after_reopen_unsupported():
            counters['phase'] = 'after-reopen-unsupported'
            counters['after_reopen_unsupported'] = world_state()
            expect(counters['after_reopen_unsupported']['page_keys']
                   == [886, 892, 6645, 4391],
                   'the re-entry after the unsupported branch is not the '
                   'initial page: %r'
                   % (counters['after_reopen_unsupported']['page_keys'],))
            expect(counters['after_reopen_unsupported']['session_state'] is None,
                   'the unsupported branch left a session state: %r'
                   % (counters['after_reopen_unsupported']['session_state'],))
            step(select_topic900, 250)

        def restore_capture_wrong_context():
            # The RESTORATION of the wrong-context arm: the real loader is
            # back, and the topic reply is retried.
            counters['phase'] = 'restore-capture-wrong-context'
            import dialogue_text as _dialogue_text
            _dialogue_text.load_admitted_hero_name = counters['original_loader']
            step(retry_topic, 250)

        def retry_topic():
            # The POST-REJECTION RETRY: the topic reply is sent again after
            # the capture was restored, and the topic page must be recovered.
            counters['phase'] = 'retry-topic'
            button, caller = reply_control('0x19F5')
            counters['deliveries_before_retry'] = len(delivered_pages)
            button.invoke()
            step(after_retry, 400)

        def after_retry():
            counters['phase'] = 'after-retry'
            counters['after_retry'] = world_state()
            expect(counters['after_retry']['page_keys'] == [899, 900],
                   'the retried topic reply did not recover the topic page: %r'
                   % (counters['after_retry']['page_keys'],))
            expect(counters['after_retry']['dialogue_error'] is None,
                   'the retried topic reply left an error: %r'
                   % (counters['after_retry']['dialogue_error'],))
            page = state['zemfira_page'] or {}
            counters['topic_presented_lines'] = list(page.get('lines', ()))
            counters['topic_source_lines'] = list(page.get('source_lines', ()))
            expect(counters['topic_presented_lines'] == TOPIC_ROWS,
                   'the retried topic page did not present the expanded text: %r'
                   % (counters['topic_presented_lines'],))
            check_rendered_topic(TOPIC_ROWS, 'expanded')
            step(select_reply900, 250)

        def restore_capture():
            # The RESTORATION: the admitted capture is available again, so
            # the same input expands and the page is published.
            counters['phase'] = 'restore-capture'
            import dialogue_text as _dialogue_text
            _dialogue_text.load_admitted_hero_name = counters['original_loader']
            step(retry_topic, 250)

        ALLY_ROWS = ['Хорошо, я так и сделаю.', '*уйти*']

        def check_rendered_ally(rows, label):
            """The 9741 dialoguE box must match the rendered rows."""
            current = frame()
            expected = expected_topic_frame(rows)
            diff = ImageChops.difference(
                current.crop(dialogue_box[:2] + (
                    min(dialogue_box[2], current.width),
                    min(dialogue_box[3], current.height))),
                expected.crop(dialogue_box[:2] + (
                    min(dialogue_box[2], expected.width),
                    min(dialogue_box[3], expected.height))))
            bbox = diff.getbbox()
            counters['rendered_' + label] = {'rows': list(rows), 'diff_bbox': bbox}
            expect(bbox is None,
                   'the rendered 9741 dialoguE box differs from the expected '
                   'rows: %r' % (bbox,))

        def select_4391():
            """The authored reply 4391 of the initial page."""
            counters['phase'] = 'select-4391'
            button, caller = reply_control('0x1127')
            counters['reply4391_button_text'] = str(button.cget('text'))[:120]
            counters['deliveries_before_4391'] = len(delivered_pages)
            button.invoke()
            step(after_4391, 400)

        def after_4391():
            counters['phase'] = 'after-4391'
            counters['after_4391'] = world_state()
            expect(counters['after_4391']['page_keys'] == [4394, 4443, 4462, 4502],
                   'the 4391 reply did not open the authored page 4394: %r'
                   % (counters['after_4391']['page_keys'],))
            expect(len(delivered_pages) == counters['deliveries_before_4391'] + 1,
                   'the 4391 reply did not deliver exactly one page')
            if arm == 'checkpoint-write-unconfigured':
                # The UNCONFIGURED-order case: the topic is opened, but no
                # order is ever established.
                step(dismiss, 250)
                return
            if arm == 'ally-4502-noorder':
                # The initially unconfigured-order case: no 4443 branch is
                # ever applied, so there is no order to preserve.
                step(select_4502, 250)
                return
            if arm == 'checkpoint-resume-unconfigured':
                step(select_4443, 250)
                return
            if arm == 'checkpoint-resume':
                step(select_4462, 250)
                return
            step(select_4443, 250)

        def select_4462():
            """The NEW authored order after the restore: the 4462 branch.

            It stores the DO_NOT_FIGHT code 0, so the readback shows the
            RESTORED policy updated rather than a diagnostic copy.
            """
            counters['phase'] = 'select-4462'
            button, caller = reply_control('0x116E')
            counters['reply4462_button_text'] = str(button.cget('text'))[:120]
            counters['deliveries_before_4462'] = len(delivered_pages)
            button.invoke()
            step(after_4462, 400)

        def after_4462():
            counters['phase'] = 'after-4462'
            counters['after_4462'] = world_state()
            expect(counters['after_4462']['page_keys'] is not None,
                   'the new order did not open its page: %r'
                   % (counters['after_4462'],))
            stored = state.get('zemfira_policies') or None
            readback = stored.readback('L2_1.P143_Zemfira') if stored else None
            counters['policy_after_new_order'] = readback
            expect(readback is not None
                   and readback.get('policy_code') == 0,
                   'the new order did not update the restored policy: %r'
                   % (readback,))
            expect(readback.get('policy_name') == 'CMD_ALLY_DO_NOT_FIGHT',
                   'the new order did not store the authored policy name: %r'
                   % (readback,))
            step(dismiss, 250)

        def select_4443():
            """The authored reply 4443 of the page 4394."""
            counters['phase'] = 'select-4443'
            counters['before_4443'] = world_state()
            button, caller = reply_control('0x115B')
            counters['reply4443_button_text'] = str(button.cget('text'))[:120]
            counters['deliveries_before_4443'] = len(delivered_pages)
            button.invoke()
            step(after_4443, 400)

        def after_4443():
            counters['phase'] = 'after-4443'
            counters['after_4443'] = world_state()
            page = state['zemfira_page'] or {}
            counters['ally_presented_lines'] = list(page.get('lines', ()))
            counters['ally_source_lines'] = list(page.get('source_lines', ()))
            counters['ally_policy_result'] = state.get('zemfira_policy_result')
            if arm in ('ally-wrong-actor', 'ally-unsupported-policy'):
                # The refused command: no page, no delivery, no mutation.
                expect(counters['after_4443']['page_keys']
                       == [4394, 4443, 4462, 4502],
                       'the refused command published a page: %r'
                       % (counters['after_4443']['page_keys'],))
                expect(len(delivered_pages)
                       == counters['deliveries_before_4443'],
                       'the refused command delivered a record')
                expect(counters['after_4443']['dialogue_error'],
                       'the refused command produced no visible error')
                expect(counters['after_4443']['session_state'] is None,
                       'the refused command mutated the session state')
                expect(counters['after_4443']['party_members']
                       == list(counters['before_4443']['party_members'] or ()),
                       'the refused command mutated the party roster')
                expect(not state.get('zemfira_policy_result'),
                       'the refused command stored a policy')
                step(dismiss_refused, 250)
                return
            expect(counters['after_4443']['page_keys'] == [9741, 568],
                   'the 4443 reply did not open the authored page 9741: %r'
                   % (counters['after_4443']['page_keys'],))
            expect(counters['ally_presented_lines'] == ALLY_ROWS,
                   'the presented 9741 text %r is not the authored text'
                   % (counters['ally_presented_lines'],))
            check_rendered_ally(ALLY_ROWS, 'ally')
            result = counters['ally_policy_result'] or {}
            counters['ally_policy_result'] = dict(result)
            if arm == 'ally-ablation':
                expect(result.get('readback') == 'NO_POLICY',
                       'the ablated run stored a policy: %r' % (result,))
                expect(result.get('policy_code') is None,
                       'the ablated run has a policy code: %r' % (result,))
                # The matched RESTORATION: the effect connection comes back
                # in-session and the same route is retried.
                counters['phase'] = 'dismiss-ablated'
                live_button('Close calculated Земфира page').invoke()
                step(after_dismiss_ablated, 300)
                return
            else:
                expect(result.get('readback') == 'POLICY_SET',
                       'the policy was not stored on the admitted companion: %r'
                       % (result,))
                expect(result.get('policy_code') == 1,
                       'the stored policy code is not the native 1: %r' % (result,))
                expect(result.get('person') == 'L2_1.P143_Zemfira',
                       'the policy was stored on the wrong companion: %r'
                       % (result,))
                expect(result.get('policy_name') == 'CMD_ALLY_ALL_TARGET',
                       'the stored policy name is not the authored one: %r'
                       % (result,))
            step(select_568, 250)

        def after_dismiss_ablated():
            counters['phase'] = 'after-dismiss-ablated'
            counters['after_dismiss_ablated'] = world_state()
            expect(not counters['after_dismiss_ablated']['page_open'],
                   'the ablated page was not dismissed')
            step(restore_route, 250)

        def select_568():
            """The authored continuation 568 of the page 9741."""
            counters['phase'] = 'select-568'
            button, caller = reply_control('0x0238')
            counters['deliveries_before_568'] = len(delivered_pages)
            button.invoke()
            step(after_568, 400)

        def after_568():
            counters['phase'] = 'after-568'
            counters['after_568'] = world_state()
            expect(not counters['after_568']['page_open'],
                   'the authored continuation 568 did not close the page')
            expect(state['zemfira_closed_reply'] is not None,
                   'the close was not recorded')
            if arm == 'checkpoint-write-unconfigured':
                step(dismiss, 250)
                return
            if arm == 'checkpoint-write':
                step(move_to_checkpoint_state, 250)
                return
            step(reopen_target, 250)

        def move_to_checkpoint_state():
            counters['phase'] = 'move-to-checkpoint-state'
            click_image(*cell_screen(CHECKPOINT_CELL))
            settle_then(after_checkpoint_move)

        def after_checkpoint_move():
            counters['checkpoint_pre_save_state'] = {
                'world': list(movement.controlled.world_position),
                'float_world': list(movement.controlled.float_world),
                'cell': list(movement.current_cell),
                'camera': list(movement.camera),
                'heading': movement.heading,
                'camera_follow_enabled': movement.camera_follow_enabled}
            expect(movement.current_cell == CHECKPOINT_CELL,
                   'checkpoint movement did not settle on (59,83)')
            expect(movement.heading == 4,
                   'checkpoint movement did not produce settled heading 4')
            expect(movement.camera_follow_enabled,
                   'checkpoint movement lost camera-follow mode')
            frame().save(out / 'checkpoint-pre-save-settled.png')
            step(save_checkpoint_control, 250)

        def save_checkpoint_control():
            """Write the checkpoint through the ORDINARY control."""
            counters['phase'] = 'save-checkpoint-control'
            counters['checkpoint_ready_diagnostics'] = {
                'page_open': state['zemfira_page'] is not None,
                'moving': movement.moving,
                'route': list(movement.route),
                'scene_changed': state['scene_changed'],
                'roster': list(state['hero_party_members'] or ()),
                'dialogue_index': state['dialogue_index'],
            }
            button = None
            for candidate in buttons:
                try:
                    if (candidate.winfo_exists()
                            and 'RL_5' in str(candidate.cget('text'))):
                        button = candidate
                        break
                except tkinter.TclError:
                    pass
            texts = []
            for candidate in buttons:
                try:
                    if candidate.winfo_exists():
                        text = str(candidate.cget('text'))
                        if 'RL_5' in text:
                            texts.append(text[:80])
                except tkinter.TclError:
                    pass
            counters['rl5_button_texts'] = texts
            expect(button is not None,
                   'the RL_5 checkpoint control is missing: %r'
                   % (counters['rl5_button_texts'],))
            if button is None:
                return
            counters['checkpoint_button_text'] = str(button.cget('text'))[:120]
            counters['checkpoint_button_state'] = str(button.cget('state'))
            expect(counters['checkpoint_button_state'] == 'normal',
                   'the checkpoint control is not enabled at the settled '
                   'boundary: %r' % (counters['checkpoint_button_state'],))
            button.invoke()
            step(after_checkpoint_control, 400)

        def after_checkpoint_control():
            counters['phase'] = 'after-checkpoint-control'
            counters['after_checkpoint_control'] = world_state()
            expect(os.path.isfile(CHECKPOINT_PATH),
                   'the checkpoint file was not written')
            if os.path.isfile(CHECKPOINT_PATH):
                with open(CHECKPOINT_PATH, 'rb') as stream:
                    checkpoint_payload = stream.read()
                checkpoint_document = json.loads(
                    checkpoint_payload.decode('utf-8'))
                counters['checkpoint_bytes'] = len(checkpoint_payload)
                counters['checkpoint_sha256'] = hashlib.sha256(
                    checkpoint_payload).hexdigest()
                counters['checkpoint_written_state'] = {
                    'world': list(movement.controlled.world_position),
                    'float_world': list(movement.controlled.float_world),
                    'cell': list(movement.current_cell),
                    'camera': list(movement.camera),
                    'heading': movement.heading,
                    'camera_follow_enabled': movement.camera_follow_enabled}
                for saved, live in (
                        ('world_position', 'world'),
                        ('float_world', 'float_world'),
                        ('cell', 'cell'), ('camera', 'camera'),
                        ('heading', 'heading'),
                        ('camera_follow_enabled',
                         'camera_follow_enabled')):
                    expect(checkpoint_document[saved] ==
                           counters['checkpoint_written_state'][live],
                           'writer checkpoint %s differs from live state'
                           % saved)
            step(quit_viewer, 300)

        def after_reopen_restored():
            counters['phase'] = 'after-reopen-restored'
            counters['after_reopen_restored'] = world_state()
            step(modal_click, 250)

        def select_4391_restored():
            """The RETRY of the route after the restoration."""
            counters['phase'] = 'select-4391-restored'
            button, caller = reply_control('0x1127')
            counters['deliveries_before_4391_restored'] = len(delivered_pages)
            button.invoke()
            step(after_4391_restored, 400)

        def after_4391_restored():
            counters['phase'] = 'after-4391-restored'
            counters['after_4391_restored'] = world_state()
            expect(counters['after_4391_restored']['page_keys']
                   == [4394, 4443, 4462, 4502],
                   'the retried 4391 reply did not open the page 4394: %r'
                   % (counters['after_4391_restored']['page_keys'],))
            step(select_4443_restored, 250)

        def select_4443_restored():
            counters['phase'] = 'select-4443-restored'
            button, caller = reply_control('0x115B')
            counters['deliveries_before_4443_restored'] = len(delivered_pages)
            button.invoke()
            step(after_4443_restored, 400)

        def after_4443_restored():
            counters['phase'] = 'after-4443-restored'
            counters['after_4443_restored'] = world_state()
            expect(counters['after_4443_restored']['page_keys'] == [9741, 568],
                   'the retried 4443 reply did not open the page 9741: %r'
                   % (counters['after_4443_restored']['page_keys'],))
            result = state.get('zemfira_policy_result') or {}
            counters['policy_after_restore'] = dict(result)
            expect(result.get('readback') == 'POLICY_SET',
                   'the restored route did not apply the policy: %r' % (result,))
            expect(result.get('policy_code') == 1,
                   'the restored policy code is not the native 1: %r' % (result,))
            expect(result.get('person') == 'L2_1.P143_Zemfira',
                   'the restored policy is on the wrong companion: %r' % (result,))
            step(select_568, 250)

        def select_4502():
            """The authored cancel 4502 of the page 4394.

            4502 is the authored close: it carries no policy command, no
            party command, no item command and no state write, so it
            cannot clear the order that the 4443 branch established.
            """
            counters['phase'] = 'select-4502'
            counters['before_4502'] = world_state()
            button, caller = reply_control('0x1196')
            counters['reply4502_button_text'] = str(button.cget('text'))[:120]
            counters['deliveries_before_4502'] = len(delivered_pages)
            if arm == 'ally-4502-close-ablation' and not counters.get(
                    'ablate_close_clear') and not counters.get(
                        'restored_close_connection'):
                # The first cancel is the ABLATED one: the presentation's
                # clear is removed, so the close cannot complete.
                counters['ablate_close_clear'] = True
                counters['ablated_cancel_attempt'] = True
                button.invoke()
                step(after_ablated_close, 400)
                return
            button.invoke()
            step(after_4502, 400)

        def after_4502():
            counters['phase'] = 'after-4502'
            counters['after_4502'] = world_state()
            save_phase_frame('after-4502')
            expect(not counters['after_4502']['page_open'],
                   'the authored cancel 4502 did not close the page')
            closed = state['zemfira_closed_reply'] or {}
            counters['closed_reply_4502'] = dict(closed)
            expect(closed.get('selected_reply_key') == 4502,
                   'the close was not the authored 4502: %r' % (closed,))
            expect(not closed.get('state_writes')
                   and not closed.get('party_commands'),
                   'the authored cancel carried a state or party command: %r'
                   % (closed,))
            # The READBACK is taken from the STORED policy, recomputed after
            # the close. state['zemfira_policy_result'] is only refreshed by
            # a policy-carrying branch, so it is the 4443 result and must
            # not be used as the source of this assertion.
            stored = state.get('zemfira_policies') or None
            readback = stored.readback('L2_1.P143_Zemfira') if stored else None
            counters['policy_after_cancel'] = readback
            counters['stale_policy_result'] = dict(
                state.get('zemfira_policy_result') or {})
            if arm == 'ally-4502-noorder':
                # The unconfigured-order case: the authored cancel carries no
                # policy command, so apply_zemfira_branch never creates a
                # policy state at all - there is NO order to preserve.
                expect(readback is None
                       or readback.get('readback') == 'NO_POLICY',
                       'the unconfigured-order case stored a policy: %r'
                       % (readback,))
                counters['no_order_readback'] = (
                    'NO_POLICY_STATE' if readback is None else 'NO_POLICY')
            else:
                expect(readback is not None
                       and readback.get('readback') == 'POLICY_SET',
                       'the cancel did not preserve the order: %r'
                       % (readback,))
                expect(readback.get('policy_code') == 1,
                       'the preserved policy code is not the native 1: %r'
                       % (readback,))
                expect(readback.get('policy_name') == 'CMD_ALLY_ALL_TARGET',
                       'the preserved policy name is not the authored one: %r'
                       % (readback,))
                expect(readback.get('person') == 'L2_1.P143_Zemfira',
                       'the preserved policy is on the wrong companion: %r'
                       % (readback,))
            if arm in ('ally-4502-post', 'ally-4502-close-ablation',
                       'ally-4502-source-refusal'):
                # The POST-cancel ordinary actor re-entry: the policy
                # readback is observed IN that re-entry, not in the session
                # right after the close.
                step(reopen_target2, 250)
                return
            step(modal_click, 250)

        def select_4391_cancel():
            """Reopen the order topic on the page the re-entry showed."""
            counters['phase'] = 'select-4391-cancel'
            button, caller = reply_control('0x1127')
            counters['deliveries_before_4391_cancel'] = len(delivered_pages)
            button.invoke()
            step(after_4391_cancel, 400)

        def after_4391_cancel():
            counters['phase'] = 'after-4391-cancel'
            counters['after_4391_cancel'] = world_state()
            save_phase_frame('after-4391-cancel')
            expect(counters['after_4391_cancel']['page_keys']
                   == [4394, 4443, 4462, 4502],
                   'the reopened topic is not the authored page 4394: %r'
                   % (counters['after_4391_cancel']['page_keys'],))
            step(select_4502, 250)

        def reopen_target2():
            """The ORDINARY actor re-entry AFTER the authored cancel."""
            counters['phase'] = 'reopen-target2'
            if (arm == 'ally-4502-source-refusal'
                    and not counters.get('restored_packaged_source')):
                # The REQUIRED PACKAGED SOURCE is broken for this re-entry,
                # after the order was established and the cancel closed.
                counters['broken_packaged_source'] = 'L23_zevfira_povtor removed'
                def broken_entry_rows(area_key='RL_5'):
                    rows = dict(original_entry_rows(area_key))
                    rows.pop('L23_zevfira_povtor', None)
                    return rows
                dialogue_entry.configured_area_save_rows = broken_entry_rows
                counters['reopen_point2'] = target_screen()
                click_image(*counters['reopen_point2'])
                step(after_reopen2_refused, 500)
                return
            counters['reopen_point2'] = target_screen()
            click_image(*counters['reopen_point2'])
            step(after_reopen2, 500)

        def after_reopen2():
            counters['phase'] = 'after-reopen2'
            counters['after_reopen2'] = world_state()
            save_phase_frame('after-reopen2')
            expect(counters['after_reopen2']['page_open'],
                   'the post-cancel re-entry did not open a page: %r'
                   % (counters['after_reopen2'],))
            counters['post_cancel_reentry_page_keys'] = \
                counters['after_reopen2']['page_keys']
            counters['post_cancel_reentry_page_keys'] = \
                counters['after_reopen2']['page_keys']
            # The readback observed IN the post-cancel re-entry: the
            # stored policy, recomputed now.
            stored = state.get('zemfira_policies') or None
            readback = stored.readback('L2_1.P143_Zemfira') if stored else None
            counters['policy_after_post_cancel_reentry'] = readback
            expect(readback is not None
                   and readback.get('readback') == 'POLICY_SET',
                   'the post-cancel re-entry did not consume the retained '
                   'policy: %r' % (readback,))
            expect(readback.get('policy_code') == 1,
                   'the retained policy code is not the native 1: %r'
                   % (readback,))
            expect(readback.get('policy_name') == 'CMD_ALLY_ALL_TARGET',
                   'the retained policy name is not the authored one: %r'
                   % (readback,))
            step(dismiss, 250)

        def after_reopen2_refused():
            counters['phase'] = 'after-reopen2-refused'
            counters['after_reopen2_refused'] = world_state()
            save_phase_frame('after-reopen2-refused')
            expect(not counters['after_reopen2_refused']['page_open'],
                   'the refused re-entry published a page: %r'
                   % (counters['after_reopen2_refused'],))
            expect(counters['after_reopen2_refused']['dialogue_error'],
                   'the refused re-entry produced no visible error')
            # The established order survives the refused re-entry.
            stored = state.get('zemfira_policies') or None
            readback = stored.readback('L2_1.P143_Zemfira') if stored else None
            counters['policy_after_refused_reentry'] = readback
            expect(readback is not None
                   and readback.get('readback') == 'POLICY_SET',
                   'the refused re-entry lost the established order: %r'
                   % (readback,))
            step(restore_packaged_source, 250)

        def restore_packaged_source():
            """Restore the REQUIRED PACKAGED SOURCE and retry the route."""
            counters['phase'] = 'restore-packaged-source'
            dialogue_entry.configured_area_save_rows = original_entry_rows
            counters['restored_packaged_source'] = True
            step(reopen_target2, 250)

        def ablate_cancel_close():
            """Remove the cancel-to-close connection for this execution.

            The port's close path ends in the presentation's receive, so the
            presentation's CLEAR is what is removed: the close cannot
            complete, the page stays open and the port shows the visible
            error. The established order is untouched - IDENTICAL BY
            CONSTRUCTION, because the close touches neither the policy state
            nor the session state.
            """
            counters['phase'] = 'ablate-cancel-close'
            counters['ablate_close_clear'] = True
            step(select_4502, 250)

        def after_ablated_close():
            counters['phase'] = 'after-ablated-close'
            counters['after_ablated_close'] = world_state()
            save_phase_frame('after-ablated-close')
            expect(counters['after_ablated_close']['page_open'],
                   'the ablated close cleared the page anyway: %r'
                   % (counters['after_ablated_close'],))
            expect(counters['after_ablated_close']['dialogue_error'],
                   'the ablated close produced no visible error')
            # The order's readback is UNCHANGED. This is identical by
            # construction - the close touches neither the policy state nor
            # the session state - and it does NOT exclude a clear-on-close
            # alternative.
            stored = state.get('zemfira_policies') or None
            readback = stored.readback('L2_1.P143_Zemfira') if stored else None
            counters['policy_after_ablated_close'] = readback
            counters['order_unchanged_by_ablated_close'] = (
                readback is not None
                and readback.get('readback') == 'POLICY_SET'
                and readback.get('policy_code') == 1)
            expect(counters['order_unchanged_by_ablated_close'],
                   'the ablated close changed the order: %r' % (readback,))
            step(restore_close_connection, 250)

        def restore_close_connection():
            """Restore the close connection in-session and retry the route."""
            counters['phase'] = 'restore-close-connection'
            counters['ablate_close_clear'] = False
            counters['restored_close_connection'] = True
            step(select_4502, 250)

        def break_packaged_source():
            """Break the REQUIRED PACKAGED SOURCE for the re-entry.

            The packaged source is the configured RL_5 entry rows, read
            through the port's own loader; the loader is given rows without
            the entry input the D143 root needs, so the re-entry fails
            closed with a visible error and no page. The authoritative
            saves are not touched.
            """
            counters['phase'] = 'break-packaged-source'
            def broken_entry_rows(area_key='RL_5'):
                rows = dict(original_entry_rows(area_key))
                rows.pop('L23_zevfira_povtor', None)
                return rows
            dialogue_entry.configured_area_save_rows = broken_entry_rows
            counters['broken_packaged_source'] = 'L23_zevfira_povtor removed'
            step(reopen_target2, 250)

        def restore_route():
            """Restore the input or the effect, then RETRY the route.

            The restoration is only proven by retrying the same route
            through the real reply controls and seeing the authored page
            9741 with the effect applied.
            """
            counters['phase'] = 'restore-route'
            counters['restored_route'] = True
            import party as _party
            if arm == 'ally-wrong-actor':
                state['hero_party_members'] = ('L2_1.P143_Zemfira',)
                counters['restored_roster'] = list(
                    state['hero_party_members'] or ())
            elif arm == 'ally-unsupported-policy':
                _party.POLICY_CODES = counters['original_policy_codes']
                counters['restored_policy_codes'] = sorted(_party.POLICY_CODES)
            else:
                _party.apply_policy_command = counters['original_apply_policy']
                counters['restored_effect'] = True
            step(reopen_target, 250)

        def dismiss_refused():
            # The refused command left the page 4394 on screen; the
            # PORT_ONLY dismiss closes it before the restoration.
            counters['phase'] = 'dismiss-refused'
            live_button('Close calculated Земфира page').invoke()
            step(after_dismiss_refused, 300)

        def after_dismiss_refused():
            counters['phase'] = 'after-dismiss-refused'
            counters['after_dismiss_refused'] = world_state()
            expect(not counters['after_dismiss_refused']['page_open'],
                   'the refused page was not dismissed')
            step(restore_route, 250)

        def restore_ally():
            # The RESTORATION of the refused arms: the original input is
            # back, so the same reply is applied and the page is published.
            counters['phase'] = 'restore-ally'
            import party as _party
            if arm == 'ally-wrong-actor':
                state['hero_party_members'] = ('L2_1.P143_Zemfira',)
            else:
                _party.POLICY_CODES = counters['original_policy_codes']
            step(reopen_target, 250)

        def select_topic900():
            """The authored topic reply 6645 of the initial page."""
            counters['phase'] = 'select-topic900'
            button, caller = reply_control('0x19F5')
            counters['topic_button_text'] = str(button.cget('text'))[:120]
            counters['deliveries_before_topic'] = len(delivered_pages)
            button.invoke()
            step(after_topic900, 400)

        def after_topic900():
            counters['phase'] = 'after-topic900'
            counters['after_topic900'] = world_state()
            if arm not in ('expansion-controls', 'expansion-wrong-context'):
                expect(counters['after_topic900']['page_keys'] == [899, 900],
                       'the topic page keys %r are not the authored [899, 900]'
                       % (counters['after_topic900']['page_keys'],))
                # The RENDERED surface: the scheduled dialoguE box must show
                # the expanded text, not only the page and delivery records.
                if arm == 'expansion-ablation':
                    check_rendered_topic(TOPIC_SOURCE_ROWS, 'raw')
                else:
                    check_rendered_topic(TOPIC_ROWS, 'expanded')
            # The PRESENTED text is the native token expansion and the RAW
            # packaged text stays separately attributable.
            page = state['zemfira_page'] or {}
            counters['topic_presented_lines'] = list(page.get('lines', ()))
            counters['topic_source_lines'] = list(page.get('source_lines', ()))
            counters['topic_hero_name_source'] = page.get('hero_name_source')
            if arm == 'expansion-ablation':
                expect(counters['topic_presented_lines']
                       == ['Как скажешь, %%HeroName . Только возвращайся, ладно?',
                           'Я не надолго.'],
                       'the ablated run did not present the raw packaged '
                       'token: %r' % (counters['topic_presented_lines'],))
            elif arm == 'expansion-wrong-context':
                # A capture of ANOTHER session must fail closed too.
                counters['control_wrong_context'] = world_state()
                expect(counters['control_wrong_context']['page_keys']
                       == [886, 892, 6645, 4391],
                       'the topic page was published with a foreign capture: %r'
                       % (counters['control_wrong_context']['page_keys'],))
                expect(counters['control_wrong_context']['dialogue_error'],
                       'the foreign capture produced no visible error')
                expect(counters['control_wrong_context']['session_state']
                       is None,
                       'the foreign capture mutated the session state')
                expect(counters['control_wrong_context']['party_members']
                       == ['L2_1.P143_Zemfira'],
                       'the foreign capture mutated the party roster')
                step(restore_capture_wrong_context, 250)
                return
            elif arm == 'expansion-controls':
                # The missing capture must fail closed: the topic page is
                # NOT published and a visible error is shown.
                counters['control_missing_capture'] = world_state()
                counters['control_missing_capture'] = world_state()
                expect(counters['control_missing_capture']['page_keys']
                       == [886, 892, 6645, 4391],
                       'the topic page was published without the admitted '
                       'capture: %r'
                       % (counters['control_missing_capture']['page_keys'],))
                expect(counters['control_missing_capture']['dialogue_error'],
                       'the missing admitted capture produced no visible error')
                expect(counters['control_missing_capture']['session_state']
                       is None,
                       'the missing capture mutated the session state')
                step(restore_capture, 250)
                return
            else:
                expect(counters['topic_presented_lines']
                       == ['Как скажешь, Cergx . Только возвращайся, ладно?',
                           'Я не надолго.'],
                       'the presented topic text %r is not the expanded text'
                       % (counters['topic_presented_lines'],))
            expect(counters['topic_source_lines']
                   == ['Как скажешь, %%HeroName . Только возвращайся, ладно?',
                       'Я не надолго.'],
                   'the raw packaged topic text %r is not separately '
                   'attributable' % (counters['topic_source_lines'],))
            expect(counters['topic_hero_name_source']
                   == 'evidence/rl5-hero-name-capture.json#admitted_capture',
                   'the hero name source %r is not the admitted capture'
                   % (counters['topic_hero_name_source'],))
            expect(len(delivered_pages) == counters['deliveries_before_topic'] + 1,
                   'the topic reply did not deliver exactly one page')
            counters['button_texts_after_topic'] = [
                str(b.cget('text'))[:80] for b in buttons if b.winfo_exists()]
            if arm == 'effect-controls':
                step(control_wrong_page, 250)
                return
            step(select_reply900, 250)

        def select_reply900():
            """The authored reply 900 of the topic page."""
            counters['phase'] = 'select-reply900'
            button, caller = reply_control('0x0384')
            # The ACTUALLY RETAINED command of that row, captured while the
            # row is live: the control later uses it after the page was
            # replaced and the dialogue closed.
            counters['retained_900_caller'] = caller
            counters['reply900_button_text'] = str(button.cget('text'))[:120]
            counters['deliveries_before_900'] = len(delivered_pages)
            button.invoke()
            step(after_reply900, 400)

        def after_reply900():
            counters['phase'] = 'after-reply900'
            if arm == 'effect-controls':
                # The ACTUALLY RETAINED old callback of the topic page, used
                # after the page was replaced and the dialogue closed.
                counters['retained_old_caller'] = counters['retained_900_caller']
                step(control_retained_old, 250)
                return
            counters['after_reply900'] = world_state()
            expect(not counters['after_reply900']['page_open'],
                   'the authored 900 reply did not close the page')
            expect(state['zemfira_closed_reply'] is not None,
                   'the closed reply was not recorded')
            closed = state['zemfira_closed_reply'] or {}
            counters['closed_reply'] = dict(closed)
            expect(closed.get('selected_reply_key') == 900,
                   'the closed reply is not the authored 900: %r' % (closed,))
            expect(('L23_zevfira_povtor', 4.0) in tuple(closed.get('state_writes', ())),
                   'the 900 branch did not write L23_zevfira_povtor = 4: %r'
                   % (closed.get('state_writes'),))
            commands = tuple(closed.get('party_commands', ()))
            expect(len(commands) == 1
                   and commands[0].get('command_id') == 0x04000008
                   and commands[0].get('person') == 'L2_1.P143_Zemfira',
                   'the 900 branch did not remove Земфира from the party: %r'
                   % (commands,))
            session = counters['after_reply900']['session_state'] or {}
            counters['session_state_after_900'] = dict(session)
            if arm == 'effect-ablation':
                # The effect connection is ablated: no effect may be applied.
                expect(counters['after_reply900']['party_members']
                       == ['L2_1.P143_Zemfira'],
                       'the ablated effect still changed the party roster: %r'
                       % (counters['after_reply900']['party_members'],))
                expect(session.get('L23_zevfira_povtor') is None,
                       'the ablated effect still wrote the session state: %r'
                       % (session,))
                step(reopen_target, 250)
                return
            expect(counters['after_reply900']['party_members'] == [],
                   'the party roster still holds Земфира after the removal: %r'
                   % (counters['after_reply900']['party_members'],))
            expect(session.get('L23_zevfira_povtor') == 4.0,
                   'the session state does not hold L23_zevfira_povtor = 4: %r'
                   % (session,))
            step(reopen_target, 250)

        def control_retained_old():
            """The retained old callback must not apply a second effect."""
            counters['phase'] = 'control-retained-old'
            before = world_state()
            counters['deliveries_before_retained'] = len(delivered_pages)
            counters['retained_old_caller'](900)
            after = world_state()
            counters['control_retained_old'] = {
                'before': before, 'after': after,
                'deliveries': len(delivered_pages),
            }
            expect(len(delivered_pages) == counters['deliveries_before_retained'],
                   'the retained old callback delivered a record')
            expect(state['zemfira_closed_reply'] is None
                   or state['zemfira_closed_reply'].get('selected_reply_key') == 900,
                   'the retained old callback recorded another close')
            expect(after['session_state'] == before['session_state'],
                   'the retained old callback mutated the session state: %r -> %r'
                   % (before['session_state'], after['session_state']))
            expect(after['party_members'] == before['party_members'],
                   'the retained old callback mutated the party roster')
            step(reopen_target, 250)

        def control_repeated():
            """The repeated input after a successful application.

            The party page is on screen, so the retained 900 command runs
            against a LIVE page that does not offer the 900 key.
            """
            counters['phase'] = 'control-repeated'
            before = world_state()
            counters['deliveries_before_repeated'] = len(delivered_pages)
            counters['retained_900_caller'](900)
            after = world_state()
            counters['control_repeated'] = {
                'before': before, 'after': after,
                'deliveries': len(delivered_pages),
            }
            expect(len(delivered_pages) == counters['deliveries_before_repeated'],
                   'the repeated input delivered a record')
            expect(after['session_state'] == before['session_state'],
                   'the repeated input mutated the session state')
            expect(after['party_members'] == before['party_members'],
                   'the repeated input mutated the party roster')
            step(modal_click, 250)

        def reject_invalid():
            reject(4242, 'invalid', after_invalid)

        def after_invalid():
            step(open_topic, 250)

        def open_topic():
            # The SUPPORTED topic reply (6645): it keeps the control alive and
            # replaces the page, so the previous page's key becomes stale.
            counters['phase'] = 'open-topic'
            button, caller = reply_control('0x19F5')
            counters['deliveries_before_topic'] = len(delivered_pages)
            button.invoke()
            step(after_topic_rejection, 400)

        def after_topic_rejection():
            counters['phase'] = 'after-topic-rejection'
            counters['topic_page_keys'] = list(
                (state['zemfira_page'] or {}).get('keys', ()))
            expect(counters['topic_page_keys'] == [899, 900],
                   'the topic page keys %r are not the authored [899, 900]'
                   % (counters['topic_page_keys'],))
            step(reject_stale, 250)

        def reject_stale():
            reject(892, 'stale', after_stale_reject)

        def after_stale_reject():
            step(reject_duplicate, 250)

        def reject_duplicate():
            # The topic page's own key, sent twice: the unsupported branch
            # leaves the page on screen, so the second send is a duplicate.
            reject(900, 'duplicate', after_duplicate)

        def after_duplicate():
            step(reject_duplicate_again, 250)

        def reject_duplicate_again():
            reject(900, 'duplicate_repeat', after_duplicate_again)

        def after_duplicate_again():
            step(dismiss_topic, 250)

        def dismiss_topic():
            # The rejections left the TOPIC page on screen, so the
            # restoration dismisses it, re-opens the target and then selects
            # the supported 892 reply.
            counters['phase'] = 'dismiss-topic'
            live_button('Close calculated Земфира page').invoke()
            step(after_dismiss_topic, 300)

        def after_dismiss_topic():
            counters['phase'] = 'after-dismiss-topic'
            counters['after_dismiss_topic'] = world_state()
            expect(not counters['after_dismiss_topic']['page_open'],
                   'the topic page was not dismissed before the restoration')
            step(reopen_target, 250)

        def after_reply():
            counters['phase'] = 'after-reply'
            counters['after_reply'] = world_state()
            expect(not counters['after_reply']['page_open'],
                   'the authored 892 reply did not close the page')
            expect(state['zemfira_closed_reply'] is not None,
                   'the closed reply was not recorded')
            counters['closed_reply'] = state['zemfira_closed_reply']
            if counters['closed_reply']:
                expect(counters['closed_reply']['selected_reply_key'] == 892,
                       'the closed reply is not the authored 892: %r'
                       % counters['closed_reply'])
            if arm == 'rejection':
                # The restoration ends the chain: the supported reply closed
                # the page, so the normal modal/dismiss/resume path follows.
                step(modal_click, 250)
            else:
                step(reopen_target, 250)

        def reopen_target():
            counters['phase'] = 'reopen-target'
            counters['reopen_point'] = target_screen()
            click_image(*counters['reopen_point'])
            step(after_reopen, 500)

        def after_reopen():
            counters['phase'] = 'after-reopen'
            counters['after_reopen'] = world_state()
            if (counters.get('restored_route')
                    and not counters.get('restored_route_done')):
                # The restoration's re-open: the same route is retried
                # through the real reply controls.
                counters['restored_route_done'] = True
                step(select_4391_restored, 250)
                return
            if arm == 'effect-controls' and not counters.get('reopened_once'):
                counters['reopened_once'] = True
                step(after_reopen_unsupported, 250)
                return
            expect(counters['after_reopen']['page_open'],
                   'the target did not open the page again: %r'
                   % counters['after_reopen'])
            if arm == 'rejection':
                # MATCHED RESTORATION: the supported reply still works after
                # the rejected selections.
                step(select_reply, 250)
                return
            if arm.startswith('ally'):
                # The re-entry after the 4443 route: the branch wrote no
                # state, so the initial page is shown again, and the stored
                # policy must survive the re-entry.
                counters['reentry_page_keys'] = counters['after_reopen']['page_keys']
                expect(counters['reentry_page_keys'] == [886, 892, 6645, 4391],
                       'the re-entry after the 4443 route is not the initial '
                       'page: %r' % (counters['reentry_page_keys'],))
                stored = state.get('zemfira_policies') or None
                readback = stored.readback('L2_1.P143_Zemfira') if stored else None
                counters['policy_after_reentry'] = readback
                if arm in ('ally-wrong-actor', 'ally-unsupported-policy',
                           'ally-ablation'):
                    expect(readback is not None
                           and readback.get('readback') == 'POLICY_SET',
                           'the restored route did not keep the policy: %r'
                           % (readback,))
                else:
                    expect(readback is not None
                           and readback.get('readback') == 'POLICY_SET',
                           'the policy did not survive the re-entry: %r'
                           % (readback,))
                if arm in ('ally-4502', 'ally-wrong-actor',
                           'ally-unsupported-policy',
                           'ally-4502-post', 'ally-4502-close-ablation',
                           'ally-4502-source-refusal'):
                    # The cancel is taken from the page the ORDINARY
                    # re-entry actually showed, not from an assumed route.
                    counters['cancel_reentry_page_keys'] = \
                        counters['reentry_page_keys']
                    step(select_4391_cancel, 250)
                    return
                step(modal_click, 250)
                return
            if arm == 'effect-ablation':
                # The ablated effect leaves the session state empty, so the
                # later entry shows the INITIAL page again: the effect
                # connection is load-bearing for the party page.
                counters['reentry_page_keys'] = counters['after_reopen']['page_keys']
                expect(counters['reentry_page_keys'] == [886, 892, 6645, 4391],
                       'the ablated run did not fall back to the initial page: %r'
                       % (counters['reentry_page_keys'],))
                expect(counters['after_reopen']['party_members']
                       == ['L2_1.P143_Zemfira'],
                       'the ablated run changed the party roster: %r'
                       % (counters['after_reopen']['party_members'],))
                step(modal_click, 250)
                return
            if arm == 'effect-controls':
                # The re-entry shows the authored party page, and the
                # repeated input runs against that live page.
                counters['reentry_page_keys'] = counters['after_reopen']['page_keys']
                expect(counters['reentry_page_keys'] == [15090, 15088],
                       'the re-entry page keys %r are not the authored '
                       '[15090, 15088]' % (counters['reentry_page_keys'],))
                step(control_repeated, 250)
                return
            if arm == 'topic900':
                # The RE-ENTRY consumes the SESSION state: the authored
                # party page, not the persisted initial page.
                counters['reentry_page_keys'] = counters['after_reopen']['page_keys']
                expect(counters['reentry_page_keys'] == [15090, 15088],
                       'the re-entry page keys %r are not the authored '
                       '[15090, 15088]' % (counters['reentry_page_keys'],))
                expect(counters['after_reopen']['party_members']
                       == ['L2_1.P143_Zemfira'],
                       'the add-back did not restore Земфира to the party: %r'
                       % (counters['after_reopen']['party_members'],))
                session = counters['after_reopen']['session_state'] or {}
                expect(session.get('HeroHasParty') == 2.0,
                       'the re-entry did not write the native add result 2.0: %r'
                       % (session,))
                step(modal_click, 250)
                return
            step(modal_click, 250)

        def modal_click():
            counters['phase'] = 'modal-click'
            counters['before_modal'] = world_state()
            click_image(*cell_screen(RESUME_CELL))
            settle_then(after_modal)

        def after_modal():
            counters['phase'] = 'after-modal'
            counters['after_modal'] = world_state()
            if arm in ('ally-4502', 'ally-4502-noorder',
                       'ally-wrong-actor', 'ally-unsupported-policy'):
                # The authored cancel already closed the page, so the
                # ground click is ordinary input again.
                expect(not counters['after_modal']['page_open'],
                       'the page was still open after the authored cancel')
                expect(counters['after_modal']['world']
                       != counters['before_modal']['world'],
                       'the ground click did not move the actor after the '
                       'authored cancel closed the page')
            elif arm in ('restored', 'topic900', 'effect-ablation',
                       'effect-controls', 'expansion-ablation',
                       'expansion-controls', 'expansion-wrong-context',
                       'composed') or arm.startswith('ally'):
                expect(counters['after_modal']['page_open'],
                       'the page closed while the ground click was blocked')
                expect(counters['after_modal']['world']
                       == counters['before_modal']['world'],
                       'a ground click moved the actor while the page was open')
            elif arm in ('rejection', 'checkpoint-resume'):
                # In this arm the restoration's reply already closed the
                # page, so the ground click is ordinary input again.
                expect(not counters['after_modal']['page_open'],
                       'the page was still open at the modal phase')
                expect(counters['after_modal']['world']
                       != counters['before_modal']['world'],
                       'the ground click did not move the actor after the '
                       'page closed')
            else:
                expect(counters['after_modal']['world']
                       != counters['before_modal']['world'],
                       'the ordinary ground click did not move the actor in '
                       'the %s arm' % arm)
            step(dismiss, 200)

        def dismiss():
            counters['phase'] = 'dismiss'
            if arm not in ('ally-4502', 'ally-4502-noorder',
                           'ally-wrong-actor', 'ally-unsupported-policy') and (
                    arm in ('restored', 'topic900', 'effect-ablation',
                            'effect-controls', 'expansion-ablation',
                            'expansion-controls', 'expansion-wrong-context',
                            'composed') or arm.startswith('ally')) or arm in ('checkpoint-resume', 'checkpoint-write-unconfigured'):
                live_button('Close calculated Земфира page').invoke()
            step(after_dismiss, 300)

        def after_dismiss():
            counters['phase'] = 'after-dismiss'
            counters['after_dismiss'] = world_state()
            if arm not in ('ally-4502', 'ally-4502-noorder',
                           'ally-wrong-actor', 'ally-unsupported-policy') and (
                    arm in ('restored', 'topic900', 'effect-ablation',
                            'effect-controls', 'expansion-ablation',
                            'expansion-controls', 'expansion-wrong-context',
                            'composed') or arm.startswith('ally')) or arm in ('checkpoint-resume', 'checkpoint-write-unconfigured'):
                expect(not counters['after_dismiss']['page_open'],
                       'the dismiss control did not close the page')
            step(resume_move, 200)

        def resume_move():
            counters['phase'] = 'resume-move'
            counters['before_resume'] = world_state()
            target = (CHECKPOINT_CELL if arm == 'checkpoint-write-unconfigured'
                      else RESUME_CELL)
            click_image(*cell_screen(target))
            settle_then(after_resume)

        def after_resume():
            counters['phase'] = 'after-resume'
            counters['after_resume'] = world_state()
            target = (CHECKPOINT_CELL if arm == 'checkpoint-write-unconfigured'
                      else RESUME_CELL)
            expect(counters['after_resume']['cell'] == list(target),
                   'the ground command did not settle the actor on %r: %r'
                   % (list(target), counters['after_resume']))
            if arm == 'checkpoint-write-unconfigured':
                step(save_checkpoint_control, 250)
                return
            step(quit_viewer, 250)

        def quit_viewer():
            counters['phase'] = 'teardown'
            live_button('Quit viewer').invoke()
            step(finish, 400)

        def finish():
            counters['phase'] = 'finish'

        step(stage, 300)
        old_mainloop(root, *a, **kw)

    tkinter.Tk.mainloop = mainloop
    try:
        argv = ['--play', 'rl_5', '--scale', str(scale),
                '--native-snapshot', SNAPSHOT_ID,
                '--output', os.fspath(out)]
        if arm in ('checkpoint-write', 'checkpoint-write-unconfigured'):
            argv += ['--checkpoint-path', CHECKPOINT_PATH]
        elif arm in ('checkpoint-resume',
                     'checkpoint-resume-unconfigured',
                     'checkpoint-resume-ablated'):
            argv += ['--resume-checkpoint', CHECKPOINT_PATH]
        input_play.main(argv)
    except Exception:
        errors.append(traceback.format_exc())
    finally:
        tkinter.Tk.mainloop = old_mainloop
        tkinter.Button.__init__ = old_button_init
        tkinter.Label.__init__ = old_label_init
        interaction.DialoguePresentation.receive = old_receive
        dialogue_entry.configured_area_save_rows = original_entry_rows
        dialogue_entry.zemfira_target_hit = original_target_hit

    result = {
        'iteration': 1121,
        'cycle_id': 'RE-C042',
        'revision': 3,
        'arm': arm,
        'scale': scale,
        'run_tag': args.run_tag,
        'source_identity_at_start': acquisition_source_identity,
        'source_identity_at_exit': source_identity(),
        'harness_sha256_at_start': acquisition_harness_sha256,
        'harness_sha256_at_exit': hashlib.sha256(
            Path(__file__).read_bytes()).hexdigest(),
        'base_harness_sha256': 'c2ffb015763d363071d056a3d67d16b22e12e66899e7dc7be0c27f9ee0815f55',
        'checkpoint_read_before_launch': (
            {'bytes': len(checkpoint_payload_at_start),
             'sha256': hashlib.sha256(
                 checkpoint_payload_at_start).hexdigest()}
            if checkpoint_payload_at_start is not None else None),
        'packaged_member_digest': {
            'member': PACKAGED_DIALOGUE_MEMBER,
            'sha256': hashlib.sha256(
                _Pak(os.path.join(_host_data.pak_data_dir(),
                                  'scripts.pak')).read(PACKAGED_DIALOGUE_MEMBER)
            ).hexdigest(),
        },
        'counters': counters,
        'delivered_pages': delivered_pages,
        'errors': errors,
        'failures': failures,
        'clean_exit': not errors and not failures and not counters['callback_errors'],
    }
    (out / 'acceptance.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2, default=str) + '\n',
        encoding='utf-8')
    print(json.dumps({'arm': arm, 'scale': scale, 'phase': counters.get('phase'),
                      'delivered': len(delivered_pages),
                      'page_open_after_target': counters.get('after_target', {}).get('page_open'),
                      'camera_after': counters.get('camera_after'),
                      'callback_errors': len(counters['callback_errors']),
                      'errors': len(errors), 'failures': len(failures)},
                     ensure_ascii=False))
    return 0 if result['clean_exit'] else 1


if __name__ == '__main__':
    sys.exit(main())
