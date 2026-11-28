"""C387 r1: production l10_5 P756->P551 marker retarget (PORT_ONLY)."""
import contextlib
import ctypes
import hashlib
import io
import json
import os
import subprocess
import sys
import time
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

PAID = ('runs/c255-acq-20261121T000948Z-13404-338000/'
        'c342-shots/c342-paid2.journey')
from tests.test_tk_journey_panel import (  # noqa: E402
    GATE, _acquisition, _journey_status, _probe_gate)
import input_play  # noqa: E402
import placed_checkpoint  # noqa: E402
import placed_terminal  # noqa: E402
import tkinter  # noqa: E402

L10_5 = ('runs/c255-acq-20261120T215302Z-19904-723200/'
         'commander-progression-shots/c333-l10_5.journey')
P756 = 'L0.P756_killer2'
P551 = 'L10.P551_Debted_Woman'

CORRUPTED_L11 = 'L11_Turbern_King_povtor'


def sha(path):
    with open(path, 'rb') as stream:
        return hashlib.sha256(stream.read()).hexdigest()


def run_producer(case, out_dir):
    fixture = os.path.join(ROOT, L10_5)
    case.assertEqual(sha(fixture),
                     '6d5445e7e1f262427574d98c4366289a9edef2fc0b8f0c9bb728'
                     'eab41d9046a2')
    created = []
    real_session = placed_terminal.PlacedTerminalSession
    real_tk = tkinter.Tk
    real_toplevel = tkinter.Toplevel
    events = []
    artifact = {}

    def capture(*args, **kwargs):
        session = real_session(*args, **kwargs)
        created.append(session)
        return session

    def gated_tk(*args, **kwargs):
        _probe_gate(case, 'before root creation')
        return real_tk(*args, **kwargs)

    def gated_toplevel(*args, **kwargs):
        _probe_gate(case, 'before Toplevel creation')
        return real_toplevel(*args, **kwargs)

    def actions(root, created):
        def gate(label):
            _probe_gate(case, label)

        def pump(widget, label):
            gate('before pump %s' % label)
            widget.update()
            gate('after pump %s' % label)

        def find_text(widget, text):
            for child in widget.winfo_children():
                try:
                    if text in child.cget('text'):
                        return child
                except Exception:
                    pass
                found = find_text(child, text)
                if found is not None:
                    return found
            return None

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button' and child.cget('text') == text:
                    return child
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def actor_combo(widget):
            names = {row['display_name'] for row in created[0].speaker_rows()}
            for child in widget.winfo_children():
                if child.winfo_class() == 'TCombobox':
                    values = [str(value) for value in child['values']]
                    if values and any(any(row['person_id'] in value for row in created[0].speaker_rows()) for value in values):
                        return child
                found = actor_combo(child)
                if found is not None:
                    return found
            return None

        def status():
            gate('before status')
            return _journey_status(panel)

        def progress():
            gate('before inspect')
            buf = io.StringIO()
            created[0].print_inspect(buf)
            return json.loads(buf.getvalue())

        def markers():
            gate('before marker idletasks')
            panel.update_idletasks()
            gate('after marker idletasks')
            gate('before marker update')
            panel.update()
            return list(getattr(panel, 'journey_markers', ()))

        def panel_projection():
            from PIL import ImageTk

            def walk(widget):
                for child in widget.winfo_children():
                    yield child
                    yield from walk(child)

            gate('before panel projection')
            widgets = list(walk(panel))
            combos = [child for child in widgets
                      if child.winfo_class() == 'TCombobox']
            buttons = [child for child in widgets
                       if child.winfo_class() == 'Button']
            image = ImageTk.getimage(
                panel.winfo_children()[0].image).convert('RGB')
            combo_rows = []
            for child in combos:
                combo_rows.append([
                    [str(value) for value in child['values']],
                    child.current(), child.get()])
            return {
                'path_text': entries()[0].get(),
                'combos': combo_rows,
                'buttons': [child.cget('text') for child in buttons],
                'frame_sha256': hashlib.sha256(image.tobytes()).hexdigest(),
                'status': status(),
            }

        def declared_snapshot():
            token = getattr(panel, 'journey_motion', None) or {}
            return {
                'progress': progress(),
                'panel': panel_projection(),
                'token': {key: token.get(key) for key in (
                    'state', 'kind', 'after_id', 'index', 'reason',
                    'person_id', 'position')},
                'markers': markers(),
            }
        def flat(value, prefix=''):
            result = {}
            if isinstance(value, dict):
                for key, item in value.items():
                    result.update(flat(item, '%s.%s' % (prefix, key)
                                       if prefix else str(key)))
            elif isinstance(value, list):
                for index, item in enumerate(value):
                    result.update(flat(item, '%s[%d]' % (prefix, index)))
            else:
                result[prefix] = value
            return result

        def assert_delta(before, after, allowed, label):
            left, right = flat(before), flat(after)
            key_changes = set(left) ^ set(right)
            unexpected_keys = {key for key in key_changes
                               if not any(key == item or key.startswith(item)
                                          for item in allowed)}
            case.assertEqual(unexpected_keys, set(),
                             '%s unexpected keys: %s' % (
                                 label, sorted(unexpected_keys)))
            changed = {key for key in set(left) & set(right)
                       if left[key] != right[key]}
            unexpected = {key for key in changed
                          if not any(key == item or key.startswith(item)
                                     for item in allowed)}
            case.assertEqual(unexpected, set(),
                             '%s unexpected: %s' % (label, sorted(unexpected)))
            case.assertTrue(changed or key_changes, label + ' had no delta')


        def marker_for(person_id):
            item = next((row for row in markers()
                         if row.get('person_id') == person_id), None)
            case.assertIsNotNone(item, person_id)
            return item

        def marker_event(item):
            image_label = panel.winfo_children()[0]
            image = image_label.image
            ox = max(0, (image_label.winfo_width() - image.width()) // 2)
            oy = max(0, (image_label.winfo_height() - image.height()) // 2)
            return {'x': ox + (item['box'][0] + item['box'][2]) // 2,
                    'y': oy + (item['box'][1] + item['box'][3]) // 2,
                    'person_id': item.get('person_id'),
                    'box': list(item['box'])}

        def click(item, what):
            event = marker_event(item)
            gate('before marker event %s' % what)
            panel.winfo_children()[0].event_generate(
                '<Button-1>', x=event['x'], y=event['y'])
            pump(panel, 'after marker %s' % what)
            events.append({'label': what, 'event': event})
            return event

        def replay(event, what):
            gate('before replay event %s' % what)
            panel.winfo_children()[0].event_generate(
                '<Button-1>', x=event['x'], y=event['y'])
            pump(panel, 'after replay %s' % what)
            events.append({'label': what, 'event': event})

        def ground_start():
            image = panel.winfo_children()[0].image
            ox = max(0, (panel.winfo_children()[0].winfo_width()
                         - image.width()) // 2)
            oy = max(0, (panel.winfo_children()[0].winfo_height()
                         - image.height()) // 2)
            boxes = [row['box'] for row in markers()]
            best = None
            for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1),
                           (1, 0), (-1, 0), (0, 1), (0, -1)):
                for distance in (8, 6, 4):
                    tx = created[0].walker.x + dx * 12 * distance
                    ty = created[0].walker.y + dy * 12 * distance
                    if created[0].walker.blocked(tx, ty):
                        continue
                    ix = ((tx // 12) * 12 + 6) // 5
                    iy = ((ty // 9) * 9 + 4) // 5
                    if not (0 <= ix < image.width()
                            and 0 <= iy < image.height()):
                        continue
                    if any(box[0] <= ix <= box[2] and box[1] <= iy <= box[3]
                           for box in boxes):
                        continue
                    score = abs(tx - 43 * 12) + abs(ty - 109 * 9)
                    if best is None or score > best[0]:
                        best = (score, ox + ix, oy + iy, [tx, ty])
            case.assertIsNotNone(best, 'no distant ground cell')
            event = {'x': best[1], 'y': best[2], 'endpoint': best[3]}
            gate('before distant ground event')
            panel.winfo_children()[0].event_generate(
                '<Button-1>', x=event['x'], y=event['y'])
            pump(panel, 'after distant ground event')
            token = getattr(panel, 'journey_motion', None)
            case.assertIsNotNone(token, status())
            case.assertEqual(token.get('kind'), 'ground', status())
            events.append({'label': 'distant-ground', 'event': event})
            return token, event

        def wait_reached(token, timeout=60.0):
            gate('before reach wait')
            deadline = time.monotonic() + timeout
            while time.monotonic() < deadline:
                pump(panel, 'reach wait')
                if token.get('state') in ('REACHED', 'STOPPED'):
                    return
                time.sleep(0.02)
            case.fail('route did not reach: %r' % token)
        def select_actor_id(person_id):
            combo = actor_combo(panel)
            values_found = []

            def walk(widget):
                for child in widget.winfo_children():
                    if child.winfo_class() == 'TCombobox':
                        values_found.append(str(child['values']))
                    walk(child)
            walk(panel)
            case.assertIsNotNone(combo, values_found)
            rows = created[0].speaker_rows()
            index = next(i for i, row in enumerate(rows)
                         if row['person_id'] == person_id)
            gate('before actor selection %s' % person_id)
            combo.current(index)
            combo.event_generate('<<ComboboxSelected>>')
            pump(panel, 'actor selection %s' % person_id)
            case.assertEqual(getattr(panel, 'journey_actor_choice', {}).get(
                'person_id'), person_id)

        def press(text):
            gate('before button %s' % text)
            button = find_button(panel, text)
            case.assertIsNotNone(button, text)
            button.invoke()
            pump(panel, 'after button %s' % text)

        def wait_token(predicate, label, timeout=45.0):
            gate('before token wait %s' % label)
            deadline = time.monotonic() + timeout
            while time.monotonic() < deadline:
                pump(panel, 'token wait %s' % label)
                token = getattr(panel, 'journey_motion', None)
                if token is not None and predicate(token):
                    return token
                time.sleep(0.02)
            case.fail('%s not reached: %r' % (label, token))

        def entries():
            found = []

            def walk(widget):
                for child in widget.winfo_children():
                    if child.winfo_class() == 'Entry':
                        found.append(child)
                    walk(child)
            walk(panel)
            return found

        def wait_page(page, timeout=60.0):

            gate('before page wait %s' % page)
            deadline = time.monotonic() + timeout
            while time.monotonic() < deadline:
                pump(panel, 'page wait %s' % page)
                view = created[0].view
                if view is not None and view['phrase_key'] == page:
                    return
                time.sleep(0.02)
            case.fail('page %s not reached: %s' % (page, status()))

        launcher = find_text(root, 'Open l10_1 commander payment journey (PORT_ONLY)')
        case.assertIsNotNone(launcher, 'journey launcher absent')
        gate('before journey launcher')
        launcher.invoke()
        tops = [w for w in root.winfo_children()
                if w.winfo_class() == 'Toplevel']
        case.assertEqual(len(tops), 1)
        panel = tops[0]
        panel.test_hooks['audio_backend'] = None
        gate('before l10_5 fixture path')
        entries()[0].delete(0, 'end')
        entries()[0].insert(0, fixture)
        press('Load journey')
        case.assertEqual(created[0].level, 'l10_5', status())
        artifact['fixture_profile'] = placed_checkpoint.document_profile(
            open(fixture, 'rb').read())
        artifact['fixture_sha256'] = sha(fixture)

        ground_token, ground_event = ground_start()
        artifact['ground_endpoint'] = ground_event['endpoint']
        wait_reached(ground_token)
        case.assertEqual(ground_token['state'], 'REACHED', status())
        before = progress()
        select_actor_id(P756)
        press('Go to selected actor')
        p756 = wait_token(
            lambda token: (token.get('kind') == 'actor'
                           and token.get('person_id') == P756
                           and token.get('state') == 'MOVING'
                           and token.get('index', 0) >= 1), 'P756 moving')
        case.assertEqual(getattr(panel, 'journey_actor_choice', {}).get(
            'person_id'), P756)
        p756_event = marker_event(marker_for(P756))
        artifact['p756_before'] = dict(p756)
        artifact['p756_event'] = p756_event
        p551_marker = marker_for(P551)
        artifact['p551_marker_before'] = dict(p551_marker)

        case.assertEqual(p756['state'], 'MOVING', '%s | %r' % (
            status(), getattr(panel, 'journey_motion', None)))
        real_after = panel.after
        fault_status = None

        def fail_after(delay, callback, *args):
            nonlocal fault_status
            if delay == 1200:
                panel.after = real_after
                fault_status = 'injected P551 scheduling refusal'
                raise OSError(fault_status)
            return real_after(delay, callback, *args)

        fault_before = declared_snapshot()
        panel.after = fail_after
        try:
            click(p551_marker, 'P551-fault')
        finally:
            panel.after = real_after
        case.assertIs(panel.after, real_after)
        case.assertIsNotNone(fault_status, status())
        case.assertIn('refused scheduling', status())
        case.assertIs(panel.journey_motion, p756)
        case.assertEqual(p756['state'], 'MOVING')
        fault_after = declared_snapshot()
        assert_delta(fault_before, fault_after, ('panel.status',), 'fault')
        case.assertEqual([event for event in p756['events']
                          if event.get('event') == 'stop'], [])
        artifact['fault_status'] = status()
        artifact['fault_full'] = {'before': fault_before,
                                  'after': fault_after}
        click(p551_marker, 'P551-retry')

        p551 = wait_token(
            lambda token: (token.get('kind') == 'actor'
                           and token.get('person_id') == P551
                           and token.get('state') == 'MOVING'), 'P551 moving')
        case.assertIsNot(p551, p756)
        case.assertEqual(p756['state'], 'STOPPED')
        case.assertEqual(p756['reason'], 'retargeted')
        case.assertEqual(len([event for event in p756['events']
                              if event.get('event') == 'stop'
                              and event.get('reason') == 'retargeted']), 1)
        retry_snapshot = declared_snapshot()
        assert_delta(fault_after, retry_snapshot,
                     ('token.', 'progress.', 'panel.status',
                      'panel.frame_sha256', 'panel.combos[1][1]',
                      'panel.combos[1][2]'), 'retry')
        artifact['retry_snapshot'] = retry_snapshot
        case.assertEqual(getattr(panel, 'journey_actor_choice', {}).get(
            'person_id'), P551)
        refresh = panel.test_hooks['refresh_journey']
        state = next(obj for cell in (getattr(refresh, '__closure__', ()) or ())
                     for obj in [cell.cell_contents]
                     if isinstance(obj, dict) and 'markers' in obj)
        case.assertTrue(state['markers'])
        refreshed = [row for row in state['markers']
                     if row.get('person_id') != P756]
        case.assertNotEqual(len(refreshed), len(state['markers']))
        gate('before marker refresh')
        state['markers'] = refreshed
        panel.journey_markers = refreshed
        case.assertIsNone(next((row for row in state['markers']
                                if row.get('person_id') == P756), None))
        stale_before = declared_snapshot()
        replay(p756_event, 'stale-P756')
        fallback = getattr(panel, 'journey_motion', None)
        case.assertIsNone(created[0].view)
        case.assertNotEqual((fallback or {}).get('person_id'), P756)
        artifact['stale'] = {
            'fallback_kind': (fallback or {}).get('kind'),
            'fallback_person': (fallback or {}).get('person_id'),
            'status': status(), 'markers': refreshed}
        stale_after = declared_snapshot()
        assert_delta(stale_before, stale_after,
                     ('panel.status', 'token.'), 'stale')
        artifact['stale_full'] = {'before': stale_before,
                                  'after': stale_after}
        select_actor_id(P551)
        press('Go to selected actor')
        wait_page(5078)
        artifact['p551_page'] = 5078

        def pick(key):
            keys = list(created[0].view['selectable_keys'])
            case.assertIn(key, keys)
            button = [child for child
                      in panel.winfo_children()[-1].winfo_children()
                      if child.winfo_class() == 'Button'][keys.index(key)]
            gate('before reply %s' % key)
            button.invoke()
            pump(panel, 'after reply %s' % key)
        close_before = declared_snapshot()

        artifact['page_5078_offers'] = list(created[0].view['selectable_keys'])
        pick(808)
        if created[0].view is not None:
            case.assertEqual(created[0].view['phrase_key'], 5077)
            pick(568)
        case.assertIsNone(created[0].view)
        after = progress()
        expected = dict(before['committed_overrides'])
        expected['L13_female1_povtor'] = 1.0
        case.assertEqual(after['committed_overrides'], expected)
        close_after = declared_snapshot()
        assert_delta(close_before, close_after,
                     ('progress.view', 'progress.last_reply',
                      'progress.closed_view', 'progress.replies',
                      'progress.published', 'progress.page',
                      'progress.closed_kind', 'progress.retired_header',
                      'progress.delivery.', 'progress.identity.person_id',
                      'progress.committed_overrides.L13_female1_povtor',
                      'panel.buttons', 'panel.status',
                      'panel.frame_sha256'), 'close')
        artifact['close_full'] = {'before': close_before,
                                  'after': close_after}
        for key in ('current_owner', 'quest_requests', 'script_owners',
                    'party', 'party_result', 'calculated_diary',
                    'calculated_diary_rows'):
            case.assertEqual(after[key], before[key], key)
        artifact['reply'] = 568
        artifact['after_reply'] = after
        artifact['last_status'] = status()

        from automation.host_paths import resolve_host_path

        from pak_reader import Pak
        data = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        scripts = Pak(os.path.join(data, 'scripts.pak'))
        packaged = {}
        for needle in ('l13_female1.age.cs', 'l10_male1.age.cs'):
            member = next(entry for entry in scripts.entries
                          if needle in entry.name.lower())
            packaged[member.name] = hashlib.sha256(
                scripts.read(member.name)).hexdigest()
        artifact['packaged_sha256'] = packaged
        artifact['panel'] = {
            'path_text': entries()[0].get(),
            'actor_values': [str(value) for value in actor_combo(panel)['values']],
            'actor_value': actor_combo(panel).get(),
            'status': status(),
        }
        artifact['close_snapshot'] = declared_snapshot()
        manifest = {'pid': os.getpid(), 'argv': argv, 'events': events,
                    'artifact': artifact, 'sentinel_calls': sentinel_calls,
                    'restoration': {'panel.after': 'real_after'}}
        with open(os.path.join(out_dir, 'producer.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2,
                      default=str)

    original_mainloop = tkinter.Tk.mainloop

    def fake_mainloop(root, *args, **kwargs):
        try:
            actions(root, created)
        finally:
            for window in list(root.winfo_children()):
                if window.winfo_class() == 'Toplevel':
                    window.destroy()
            root.destroy()

    sentinel_calls = []

    def sentinel(name):
        def refuse(*args, **kwargs):
            sentinel_calls.append(name)
            raise AssertionError('forbidden activation: %s' % name)
        return refuse

    argv = ['--play', 'l1_3', '--resume-checkpoint',
            os.path.join(ROOT, PAID)]
    user32 = ctypes.windll.user32
    forbidden_win32 = ('Set' + 'ForegroundWindow', 'BringWindowToTop',
                       'AttachThreadInput', 'SetFocus')
    with contextlib.ExitStack() as stack:
        stack.enter_context(mock.patch.object(
            tkinter.Misc, 'focus_' + 'force',
            side_effect=sentinel('focus_force')))
        stack.enter_context(mock.patch.object(
            tkinter.Misc, 'lift', side_effect=sentinel('lift')))
        stack.enter_context(mock.patch.object(
            tkinter.Misc, 'tkraise', side_effect=sentinel('tkraise')))
        for name in forbidden_win32:
            stack.enter_context(mock.patch.object(
                user32, name, side_effect=sentinel(name)))
        stack.enter_context(mock.patch.object(
            tkinter.Tk, 'mainloop', autospec=True,
            side_effect=fake_mainloop))
        stack.enter_context(mock.patch.object(
            tkinter, 'Tk', side_effect=gated_tk))
        stack.enter_context(mock.patch.object(
            tkinter, 'Toplevel', side_effect=gated_toplevel))
        stack.enter_context(mock.patch.object(
            placed_terminal, 'PlacedTerminalSession', side_effect=capture))
        input_play.main(argv)
    case.assertEqual(sentinel_calls, [])



class _ChildCase:
    def __init__(self):
        self._case = unittest.TestCase()

    def __getattr__(self, name):
        if name.startswith('assert') or name == 'fail':
            return getattr(self._case, name)
        raise AttributeError(name)


@unittest.skipUnless(GATE, 'C387 requires ZLATO2RE_TK_UI=1')
class TestC387ProductionMarkerRetarget(unittest.TestCase):
    def test_c387_p756_p551_marker_retarget_fault_stale_and_reply(self):
        out_dir = os.path.join(_acquisition(), 'c387-marker-retarget')
        os.makedirs(out_dir, exist_ok=True)
        env = dict(os.environ, ZLATO2RE_TK_UI='1')
        provenance_paths = [
            os.path.abspath(__file__),
            os.path.join(ROOT, 'replay', 'input_play.py'),
            os.path.join(ROOT, 'replay', 'placed_session.py'),
            os.path.join(ROOT, 'replay', 'placed_terminal.py'),
            os.path.join(ROOT, L10_5),
            os.path.join(ROOT, PAID),
        ]
        pre_hashes = [sha(path) for path in provenance_paths]
        result = subprocess.run(
            [sys.executable, os.path.abspath(__file__), '--child', out_dir],
            cwd=ROOT, env=env, capture_output=True, text=True, timeout=600)
        for name, text in (('stdout', result.stdout), ('stderr', result.stderr)):
            path = os.path.join(out_dir, name + '.log')
            with open(path, 'w', encoding='utf-8', newline='') as stream:
                stream.write(text)
        self.assertEqual(result.returncode, 0, result.stderr[-2000:])
        with open(os.path.join(out_dir, 'producer.json'),
                  encoding='utf-8') as stream:
            producer = json.load(stream)
        import inspect
        source = inspect.getsource(run_producer)

        with open(os.path.join(ROOT, 'replay', 'input_play.py'),
                  encoding='utf-8') as source_stream:
            product_lines = source_stream.read().splitlines()
        focus_lines = [i for i, line in enumerate(product_lines)
                       if 'root.focus_force()' in line]
        self.assertEqual(len(focus_lines), 2)
        for index in focus_lines:
            self.assertIn('ZLATO2RE_TK_FOCUS', product_lines[index - 1])
        post_hashes = [sha(path) for path in provenance_paths]
        self.assertEqual(pre_hashes, post_hashes)

        manifest = {
            'child': producer,
        'child_argv': ['--play', 'l1_3', '--resume-checkpoint',
                       os.path.join(ROOT, PAID)],
        'actions': [event['label'] for event in producer['events']],
        'pre_post_sha256': {
            path: {'pre': before, 'post': after}
            for path, before, after in zip(provenance_paths, pre_hashes,
                                           post_hashes)},
        'sentinel_calls': producer['sentinel_calls'],
        'stream_paths': {name: os.path.join(out_dir, name + '.log')
                         for name in ('stdout', 'stderr')},
        'producer_path': os.path.join(out_dir, 'producer.json'),
        'manifest_path': os.path.join(out_dir, 'manifest.json'),
            'streams': {name: sha(os.path.join(out_dir, name + '.log'))
                        for name in ('stdout', 'stderr')},
            'source_sha256': {
                'test': sha(os.path.abspath(__file__)),
                'input_play': sha(os.path.join(
                    ROOT, 'replay', 'input_play.py')),
                'placed_session': sha(os.path.join(
                    ROOT, 'replay', 'placed_session.py')),
                'placed_terminal': sha(os.path.join(
                    ROOT, 'replay', 'placed_terminal.py')),
                'fixture': sha(os.path.join(ROOT, L10_5)),
            },
        }
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    if '--child' in sys.argv:
        index = sys.argv.index('--child')
        run_producer(_ChildCase(), sys.argv[index + 1])
    else:
        unittest.main()
