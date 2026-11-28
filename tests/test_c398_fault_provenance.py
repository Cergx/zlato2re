"""C398: stale/wrong/missing-input refusals and provenance at p344."""
import hashlib
import json
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

GATE = os.environ.get('ZLATO2RE_TK_UI') == '1'
DECLARED = ('scene_changed', 'placed_view', 'current_person_owner',
            'published', 'last_reply', 'committed_overrides',
            'quest_requests', 'current_owner', 'party', 'party_result',
            'script_owners', 'calculated_diary', 'calculated_diary_rows')


def digest(path):
    with open(path, 'rb') as stream:
        return hashlib.sha256(stream.read()).hexdigest()


class TestC398FaultProvenance(unittest.TestCase):
    @unittest.skipUnless(GATE, 'requires ZLATO2RE_TK_UI=1')
    def test_c398_faults_refuse_before_mutation_then_retry(self):
        import tkinter
        import dialogue_entry
        import input_play
        from automation.host_paths import resolve_host_path

        case = self
        controls = {}
        events = []

        def observer(state, scene, player, callbacks=None):
            controls.update(callbacks or {})
            controls['state'] = state
            controls['player'] = player
            controls['scene'] = scene

        def button(root):
            found = []
            def walk(widget):
                if isinstance(widget, tkinter.Button):
                    if 'PORT_ONLY: load' in str(widget.cget('text')):
                        found.append(widget)
                for child in widget.winfo_children():
                    walk(child)
            walk(root)
            return found

        def snap():
            state = controls['state']
            return ({key: json.dumps(state.get(key), sort_keys=True,
                                     ensure_ascii=False, default=str)
                     for key in DECLARED},
                    [controls['player'].x, controls['player'].y],
                    controls['scene'].name)

        def fake_mainloop(root):
            root.update()
            buttons = button(root)
            case.assertEqual(len(buttons), 1)
            buttons[0].invoke()
            root.update()
            before = snap()
            context = controls['state']['installed_port_context']
            original = context['scene']
            context['scene'] = 'l1_3'
            case.assertFalse(controls['approach']())
            case.assertEqual(snap(), before)
            events.append(('stale_scene_refusal', snap()))
            context['scene'] = original
            case.assertTrue(controls['approach']())
            events.append(('arrival', snap()))

            with mock.patch.object(dialogue_entry, 'configured_area_save_inputs',
                                   side_effect=dialogue_entry.DialogueEntryError(
                                       'injected missing current-area input')):
                controls['placed']()
            after_fault = snap()
            for key in DECLARED:
                if key != 'placed_view':
                    case.assertEqual(after_fault[0][key], before[0][key])
            case.assertIn('injected missing current-area input',
                          controls['state']['placed_error'])
            events.append(('missing_input_refusal', after_fault))

            controls['placed']()
            view = controls['state']['placed_view']
            case.assertEqual(view['phrase_key'], 16871)
            events.append(('valid_page_retry', snap()))
            page_before = snap()
            with mock.patch.object(dialogue_entry, 'configured_area_save_inputs',
                                   side_effect=dialogue_entry.DialogueEntryError(
                                       'injected missing input after page')):
                controls['placed']()
            case.assertEqual(snap(), page_before)
            case.assertIn('injected missing input after page',
                          controls['state']['placed_error'])
            events.append(('published_page_preserved_on_refusal', snap()))
            case.assertTrue(controls['reply'](1))
            case.assertEqual(controls['state']['placed_view']['kind'],
                             'placed_close')
            events.append(('reply_effect', snap()))
            root.destroy()

        original = tkinter.Tk.mainloop
        try:
            with mock.patch.object(input_play, 'PORT_INSTALL_OBSERVER', observer):
                with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                       side_effect=fake_mainloop):
                    input_play.main(['--play', 'l3_1'])
        finally:
            tkinter.Tk.mainloop = original

        data = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        out_dir = os.path.join(ROOT, 'runs', 'iteration2416-c398')
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({
                'pid': os.getpid(), 'argv': sys.argv,
                'actions': [kind for kind, _ in events],
                'events': events,
                'hashes': {
                    'replay/input_play.py': digest(os.path.join(
                        ROOT, 'replay', 'input_play.py')),
                    'replay/walk_admission.py': digest(os.path.join(
                        ROOT, 'replay', 'walk_admission.py')),
                    'tests/test_c398_fault_provenance.py': digest(__file__),
                    'levels.pak': digest(os.path.join(data, 'levels.pak')),
                },
                'claim': 'PORT_ONLY mocked mainloop; no native parity',
            }, stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    unittest.main()
