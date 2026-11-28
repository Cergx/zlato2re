"""C395: production callback installs destination-owned action context (PORT_ONLY)."""
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

GATE = os.environ.get('ZLATO2RE_TK_UI') == '1'


class TestC395DestinationContext(unittest.TestCase):
    @unittest.skipUnless(GATE, 'requires ZLATO2RE_TK_UI=1')
    def test_c395_installed_context_observes_destination_scene(self):
        import tkinter
        import input_play

        case = self
        observed = []
        approached = []

        def observer(state, scene, player):
            observed.append((dict(state.get('installed_port_context', {})),
                             scene.name, player))

        real_approachable = input_play._approachable

        def approachable(scene):
            approached.append(scene.name.casefold())
            return real_approachable(scene)

        def collect_button(root):
            found = []
            def walk(widget):
                if isinstance(widget, tkinter.Button):
                    if 'PORT_ONLY: load' in str(widget.cget('text')):
                        found.append(widget)
                for child in widget.winfo_children():
                    walk(child)
            walk(root)
            return found

        def fake_mainloop(root):
            root.update()
            buttons = collect_button(root)
            case.assertEqual(len(buttons), 1)
            buttons[0].invoke()
            root.update()
            root.destroy()

        original = tkinter.Tk.mainloop
        try:
            with mock.patch.object(input_play, 'PORT_INSTALL_OBSERVER', observer):
                with mock.patch.object(input_play, '_approachable', approachable):
                    with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                           side_effect=fake_mainloop):
                        input_play.main(['--play', 'l3_1'])
        finally:
            tkinter.Tk.mainloop = original

        case.assertIn('l3_2', approached)
        case.assertEqual(len(observed), 1)
        context, scene_name, player = observed[0]
        case.assertEqual(scene_name.casefold(), 'l3_2')
        case.assertEqual(context['scene'].casefold(), 'l3_2')
        case.assertEqual(context['entry'], {'name': 'L3_2_e_L3_1', 'x': 24,
                                           'y': 154, 'direction': 7})
        case.assertIsNotNone(player)
        case.assertEqual(context['actor_position'], [player.x, player.y])
        case.assertGreater(context['person_count'], 0)
        case.assertNotEqual(context['seed'], {'x': 24, 'y': 154})


if __name__ == '__main__':
    unittest.main()
