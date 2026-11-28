"""C393: production L3_1 viewer button performs one exact handoff (PORT_ONLY)."""
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

GATE = os.environ.get('ZLATO2RE_TK_UI') == '1'


class TestC393ViewerHandoff(unittest.TestCase):
    @unittest.skipUnless(GATE, 'requires ZLATO2RE_TK_UI=1')
    def test_c393_viewer_button_refusal_then_valid_retry(self):
        import tkinter
        import input_play
        import travel

        events = []

        case = self

        def collect(root):
            found = []
            def walk(widget):
                if isinstance(widget, tkinter.Button):
                    text = str(widget.cget('text'))
                    if 'PORT_ONLY: load' in text:
                        found.append((widget, text))
                for child in widget.winfo_children():
                    walk(child)
            walk(root)
            return found

        def fake_mainloop(self):
            self.update()
            buttons = collect(self)
            case.assertEqual(len(buttons), 1, [text for _, text in buttons])
            button, text = buttons[0]
            case.assertIn('l3_2', text.casefold())
            case.assertIn('tg_exit_L3_2.scr', text)
            def label_texts(widget):
                rows = ([str(widget.cget('text'))]
                        if isinstance(widget, tkinter.Label) else [])
                for child in widget.winfo_children():
                    rows.extend(label_texts(child))
                return rows

            import scene_render
            real_handoff = travel.exact_t38_handoff
            captured = {}

            def capture_handoff(*args, **kwargs):
                result = real_handoff(*args, **kwargs)
                captured['result'] = result
                return result

            with mock.patch.object(travel, 'exact_t38_handoff',
                                   side_effect=capture_handoff):
                with mock.patch.object(travel, 'EXACT_T38_TRIGGER_SHA',
                                       '0' * 64):
                    button.invoke()
                    self.update()
                    labels = label_texts(self)
                    refusal = [line for line in labels
                               if 'stale T38 trigger' in line]
                    case.assertEqual(len(refusal), 1, labels)
                    case.assertNotIn('result', captured)
                    events.append(('refusal', refusal[0]))
                button.invoke()
                self.update()
                labels = label_texts(self)
                accepted = [line for line in labels if 'L3_2_e_L3_1' in line]
                case.assertEqual(len(accepted), 1, labels)
                case.assertIn('(24,154)', accepted[0])
                case.assertIn('direction enum 7', accepted[0])
                case.assertNotIn('NO ACTOR', str(self.title()))
                case.assertIn('SUPPORTED PLAYER', str(self.title()))
                result = captured['result']
                player = result['player']
                case.assertIsNotNone(player)
                case.assertIs(player.scene, result['scene'])
                case.assertEqual(result['entry'], {
                    'name': 'L3_2_e_L3_1', 'x': 24, 'y': 154,
                    'direction': 7})
                unit = scene_render.PERSON_UNIT
                case.assertEqual(result['actor_position'], [
                    24 * unit[0] + unit[0] // 2,
                    154 * unit[1] + unit[1] // 2])
                case.assertGreater(len(result['scene'].persons), 0)
                events.append(('accepted', accepted[0]))
            self.destroy()

        original = tkinter.Tk.mainloop
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                input_play.main(['--play', 'l3_1'])
        finally:
            tkinter.Tk.mainloop = original
        self.assertEqual([kind for kind, _ in events], ['refusal', 'accepted'])


if __name__ == '__main__':
    unittest.main()
