"""C395: production callback installs destination-owned action context (PORT_ONLY)."""
import hashlib
import json
import os
import sys
import types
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
        import dialogue_entry
        import input_play
        import pak_reader

        case = self
        observed = []
        approached = []

        controls = {}
        artifact_holder = []

        def observer(state, scene, player, callbacks=None):
            controls.update(callbacks or {})
            controls['state'] = state
            controls['player'] = player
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

        def button_by_text(root, text):
            found = []

            def walk(widget):
                if (isinstance(widget, tkinter.Button)
                        and text in str(widget.cget('text'))):
                    found.append(widget)
                for child in widget.winfo_children():
                    walk(child)
            walk(root)
            case.assertEqual(len(found), 1)
            return found[0]

        def press_key(root, key):
            event = types.SimpleNamespace(keysym=str(key), state=0,
                                         widget=root)
            controls['on_key'](event)
            controls['on_key_release'](event)
            root.update()

        def press_digit(root, digit):
            press_key(root, digit)

        def fake_mainloop(root):
            root.update()
            buttons = collect_button(root)
            case.assertEqual(len(buttons), 1)
            buttons[0].invoke()
            root.update()
            player = controls['player']
            before = (player.x, player.y)
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if controls['step'](dx, dy):
                    break
            case.assertNotEqual((player.x, player.y), before)
            after_step = (player.x, player.y)
            offset_before = list(controls['viewport']['offset'])
            controls['pan'](1, 0)
            case.assertNotEqual(controls['viewport']['offset'], offset_before)
            case.assertEqual((player.x, player.y), after_step)
            controls['placed']()
            case.assertIsNone(controls['state']['placed_view'])
            case.assertNotIn('RL_5', str(controls['state']['placed_error']))
            button_by_text(root, 'Run PORT_ONLY approach path').invoke()
            case.assertGreater(controls['state']['l32_target_path']['steps'], 0)
            controls['placed']()
            view = controls['state']['placed_view']
            case.assertIsNotNone(view)
            case.assertEqual(view['person_id'], 'L3_2.P344_Marvian_Podstrekatel')
            case.assertEqual(view['phrase_key'], 16871)
            case.assertEqual(view['reply_keys'], [2803])
            seen_open = len(observed)
            open_player = controls['player']
            open_position = (open_player.x, open_player.y)
            buttons[0].invoke()
            root.update()
            case.assertEqual(
                controls['state']['travel_status'],
                'PORT_ONLY refusal: close the current placed dialogue before travel')
            case.assertIs(controls['state']['placed_view'], view)
            case.assertIs(controls['player'], open_player)
            case.assertEqual((open_player.x, open_player.y), open_position)
            case.assertEqual(len(observed), seen_open)
            published = controls['state']['placed_view']
            with mock.patch.object(
                    dialogue_entry, 'configured_area_save_inputs',
                    side_effect=dialogue_entry.DialogueEntryError(
                        'injected missing input after page')):
                controls['placed']()
            case.assertIs(controls['state']['placed_view'], published)
            case.assertIn('injected missing input after page',
                          controls['state']['placed_error'])
            controls['placed']()
            case.assertEqual(controls['state']['placed_view']['phrase_key'],
                             16871)
            press_digit(root, '1')
            closed = controls['state']['placed_view']
            case.assertEqual(closed['kind'], 'placed_close')
            case.assertEqual(closed['state_writes'],
                             (('podstrekatel_povtor', 3.0),))
            case.assertEqual(controls['state']['committed_overrides'][
                'podstrekatel_povtor'], 3.0)
            controls['placed']()
            reopened = controls['state']['placed_view']
            case.assertEqual(reopened['kind'], 'placed_close')
            case.assertEqual(reopened['person_id'],
                             'L3_2.P344_Marvian_Podstrekatel')
            case.assertEqual(reopened['state_writes'],
                             (('podstrekatel_povtor', 4.0),))
            case.assertIsNone(controls['state']['placed_error'])
            held_player = controls['player']
            held_position = (held_player.x, held_player.y)
            held_committed = dict(controls['state']['committed_overrides'])
            seen = len(observed)
            with mock.patch.object(
                    input_play, '_approachable',
                    side_effect=OSError('injected staged context refusal')):
                buttons[0].invoke()
                root.update()
            case.assertIn('injected staged context refusal',
                          controls['state']['travel_status'])
            case.assertEqual(len(observed), seen)
            case.assertIs(controls['player'], held_player)
            case.assertEqual((held_player.x, held_player.y), held_position)
            case.assertEqual(controls['state']['committed_overrides'],
                             held_committed)
            original_read = pak_reader.Pak.read

            def failing_read(pak, key, *args, **kwargs):
                if str(key).casefold().endswith('l3_1.lvl'):
                    raise OSError('injected packaged destination read refusal')
                return original_read(pak, key, *args, **kwargs)

            with mock.patch.object(pak_reader.Pak, 'read', autospec=True,
                                   side_effect=failing_read):
                buttons[0].invoke()
                root.update()
            case.assertIn('injected packaged destination read refusal',
                          controls['state']['travel_status'])
            case.assertEqual(len(observed), seen)
            case.assertIs(controls['player'], held_player)
            case.assertEqual((held_player.x, held_player.y), held_position)
            case.assertEqual(controls['state']['committed_overrides'],
                             held_committed)
            buttons[0].invoke()
            root.update()
            case.assertEqual(observed[-1][1].casefold(), 'l3_1')
            case.assertIsNone(controls['state']['placed_view'])
            case.assertIsNone(controls['state']['l32_reentry_context'])
            case.assertIsNotNone(controls['player'])
            case.assertEqual(controls['state']['installed_port_context'][
                'entry'], {'name': 'L3_1_e_L3_2', 'x': 194, 'y': 64,
                           'direction': 3})
            destination = controls['player']
            before_step = (destination.x, destination.y)
            case.assertTrue(controls['step'](1, 0))
            case.assertNotEqual((destination.x, destination.y), before_step)
            case.assertEqual(controls['state']['committed_overrides'][
                'podstrekatel_povtor'], 3.0)
            reads = controls['state']['travel_reads']
            case.assertIn('levels\\lvl\\l3_1.lvl', reads)
            case.assertEqual(len(reads['levels\\lvl\\l3_1.lvl']), 64)
            case.assertTrue(any('trigger_19.csx' in key for key in reads))
            held_l31 = controls['player']
            held_l31_pos = (held_l31.x, held_l31.y)
            seen_l31 = len(observed)
            real_read = pak_reader.Pak.read

            exact_l33_sef = 'levels' + chr(92) + 'single' + chr(92) + 'l3_3' + chr(92) + 'l3_3.sef'

            def failing_l33_sef(pak, key, *args, **kwargs):
                if str(key).casefold() == exact_l33_sef:
                    raise OSError('injected L3_3 entry SEF read refusal')
                return real_read(pak, key, *args, **kwargs)

            with mock.patch.object(pak_reader.Pak, 'read', autospec=True,
                                   side_effect=failing_l33_sef):
                buttons[0].invoke()
                root.update()
            case.assertIn('injected L3_3 entry SEF read refusal',
                          controls['state']['travel_status'])
            case.assertEqual(len(observed), seen_l31)
            case.assertIs(controls['player'], held_l31)
            case.assertEqual((held_l31.x, held_l31.y), held_l31_pos)
            case.assertEqual(controls['state']['committed_overrides'][
                'podstrekatel_povtor'], 3.0)
            buttons[0].invoke()
            root.update()
            case.assertEqual(observed[-1][1].casefold(), 'l3_3')
            case.assertEqual(controls['state']['installed_port_context'][
                'entry'], {'name': 'L3_3_e_L3_1', 'x': 157, 'y': 38,
                           'direction': 5})
            l33 = controls['player']
            before_l33 = (l33.x, l33.y)
            case.assertTrue(controls['step'](1, 0))
            case.assertNotEqual((l33.x, l33.y), before_l33)
            case.assertEqual(controls['state']['committed_overrides'][
                'podstrekatel_povtor'], 3.0)
            case.assertIn('levels\\lvl\\l3_3.lvl',
                          controls['state']['travel_reads'])
            l33_player = controls['player']
            before_walk = (l33_player.x, l33_player.y)
            real_step = l33_player.step
            real_blocked = l33_player.blocked
            calls = []
            trace = []
            force_blocked = [False]

            def failing_step(dx, dy):
                prior = (l33_player.x, l33_player.y)
                calls.append((dx, dy))
                moved = real_step(dx, dy)
                post = (l33_player.x, l33_player.y)
                if len(calls) == 2:
                    force_blocked[0] = True
                trace.append({'call': len(calls), 'before': list(prior),
                              'after': list(post), 'moved': moved})
                return moved

            def live_blocked(x, y):
                if force_blocked[0]:
                    force_blocked[0] = False
                    return True
                return real_blocked(x, y)

            with mock.patch.object(l33_player, 'step', side_effect=failing_step), \
                    mock.patch.object(l33_player, 'blocked', side_effect=live_blocked):
                button_by_text(root, 'Run PORT_ONLY approach path').invoke()
            case.assertEqual(len(calls), 2)
            case.assertTrue(trace[1]['moved'])
            case.assertNotEqual(trace[1]['before'], trace[1]['after'])
            case.assertFalse(force_blocked[0])
            case.assertNotIn('l33_target_path', controls['state'])
            rollback = controls['state']['l33_rollback']
            case.assertEqual(tuple(rollback['restored']),
                             tuple(trace[1]['before']))
            case.assertNotEqual(rollback['restored'], rollback['route_start'])
            case.assertNotEqual(tuple(rollback['restored']), before_walk)
            case.assertEqual(tuple(rollback['restored']),
                             tuple(rollback['last_good']))
            case.assertEqual((l33_player.x, l33_player.y),
                             tuple(rollback['restored']))
            case.assertEqual(controls['state']['placed_view'], None)
            case.assertEqual(controls['state']['committed_overrides'][
                'podstrekatel_povtor'], 3.0)
            button_by_text(root, 'Run PORT_ONLY approach path').invoke()
            walked = controls['state']['l33_target_path']
            case.assertEqual(walked['status'], 'PACKAGED')
            case.assertGreater(walked['steps'], 0)
            case.assertLessEqual(abs(walked['end'][0] // 12 - 173), 6)
            case.assertLessEqual(abs(walked['end'][1] // 9 - 152), 6)
            continuity_keys = ('current_owner', 'script_owners',
                               'quest_requests', 'calculated_diary',
                               'calculated_diary_rows', 'hero_item_counts')

            def state_projection():
                return {key: ('present', json.dumps(
                    controls['state'][key], sort_keys=True,
                    ensure_ascii=False, default=str))
                    if controls['state'].get(key) is not None
                    else ('absent', None) for key in continuity_keys}

            held_continuity = state_projection()
            import placed_dialogue
            real_choose = placed_dialogue.choose_placed_reply
            handler_calls = []

            def counted_choose(*args, **kwargs):
                handler_calls.append((args, kwargs))
                return real_choose(*args, **kwargs)

            patcher = mock.patch.object(
                placed_dialogue, 'choose_placed_reply',
                side_effect=counted_choose)
            patcher.start()
            case.addCleanup(patcher.stop)
            press_key(root, 'p')
            page = controls['state']['placed_view']
            snapshot = controls['state']['l33_input_snapshot']
            pinned = snapshot['identity']
            from automation.host_paths import resolve_host_path
            payload = (resolve_host_path('authoritative_zlato2')
                       / 'Saves' / snapshot['file_name']).read_bytes()
            case.assertEqual(pinned, hashlib.sha256(payload).hexdigest())
            case.assertEqual(snapshot['session']['random_seed'], 12345)
            case.assertEqual(page['person_id'], 'L3_1.P333_Shantagist1')
            case.assertEqual(page['reply_keys'][1], 10721)
            press_digit(root, '2')
            case.assertEqual(controls['state']['placed_view']['phrase_key'], 544)
            press_digit(root, '1')
            case.assertEqual(controls['state']['placed_view']['kind'], 'placed_close')
            case.assertEqual(controls['state']['committed_overrides'][
                'shantazhist_povtor'], 3.0)
            press_key(root, 'p')
            repeated = controls['state']['placed_view']
            case.assertEqual(repeated['reply_keys'][0], 4649)
            before_fault = case.state_projection() if hasattr(
                case, 'state_projection') else state_projection()
            fault_digest = hashlib.sha256(payload).hexdigest()
            os.environ['ZLATO2RE_TEST_ORDINARY_PREPARE_FAULT'] = 'frame'
            press_digit(root, '1')
            case.assertEqual(controls['state']['placed_view'], repeated)
            case.assertGreaterEqual(len(handler_calls), 3)
            case.assertNotIn('ZLATO2RE_TEST_ORDINARY_PREPARE_FAULT', os.environ)
            case.assertEqual(hashlib.sha256(payload).hexdigest(), fault_digest)
            case.assertEqual(state_projection(), before_fault)
            press_digit(root, '1')
            closed = controls['state']['placed_view']
            case.assertEqual(closed['kind'], 'placed_close')
            relations = closed['tribe_relations']
            case.assertEqual(len(relations), 1)
            case.assertEqual(relations[0]['command_id'], 0x03000002)
            case.assertGreaterEqual(len(handler_calls), 4)
            case.assertGreaterEqual(
                controls['state'].get('placed_reply_calls'), 4)
            case.assertEqual(controls['state']['committed_overrides'][
                'podstrekatel_povtor'], 3.0)
            case.assertEqual(controls['state']['l33_input_snapshot'][
                'identity'], pinned)
            case.assertEqual(state_projection(), held_continuity)
            case.assertIn('l3_3', root.title().casefold())
            calls_after_close = list(handler_calls)
            result_after_close = controls['state'].get('placed_reply_result')
            state_after_close = state_projection()
            press_key(root, 'p')
            case.assertEqual(len(handler_calls), len(calls_after_close))
            case.assertIs(controls['state'].get('placed_reply_result'),
                          result_after_close)
            case.assertEqual(state_projection(), state_after_close)
            case.assertEqual(
                controls['state']['placed_view']['reply_keys'][0], 4649)
            status = str(controls['state'].get('travel_status') or '')
            case.assertIn('tg_exit_l3_3.scr', status.casefold())
            artifact_holder.append({
                'snapshot': {
                    'identity': snapshot['identity'],
                    'file_name': snapshot['file_name']},
                'walk': dict(controls['state']['l33_target_path']),
                'forced_step_trace': trace,
                'rollback': dict(rollback),
                'continuity_before': held_continuity,
                'continuity_after': state_projection(),
                'page': {'kind': closed['kind'],
                         'state_writes': list(closed['state_writes']),
                         'tribe_relations': closed['tribe_relations']},
                'committed': dict(controls['state']['committed_overrides']),
                'continuity_after': state_projection(),
                'title': root.title(), 'status': status})
            root.destroy()
            try:
                root.winfo_exists()
                case.fail('root still alive after destroy')
            except tkinter.TclError:
                pass

        original = tkinter.Tk.mainloop
        try:
            with mock.patch.object(input_play, 'PORT_INSTALL_OBSERVER', observer):
                with mock.patch.object(input_play, '_approachable', approachable):
                    with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                           side_effect=fake_mainloop):
                        input_play.main(['--play', 'l3_1'])
        finally:
            tkinter.Tk.mainloop = original

        out_dir = os.environ.get('ZLATO2RE_C422_OUT') or os.environ.get('ZLATO2RE_C421_OUT') or os.path.join(
            ROOT, 'runs', 'iteration2451-c411')
        os.makedirs(out_dir, exist_ok=True)
        hashes = {}
        for path in ('replay/input_play.py', 'replay/walk_admission.py',
                     'replay/travel.py', __file__.replace(ROOT + os.sep, '')):
            with open(os.path.join(ROOT, path), 'rb') as stream:
                hashes[path] = hashlib.sha256(stream.read()).hexdigest()
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({'pid': os.getpid(), 'argv': sys.argv,
                       'joins': artifact_holder[0],
                       'actions': ['exact_t38', 'p344_commit', 'return_l3_1',
                                   'l3_3_passage', 'p333_walk', 'page1283',
                                   'reply10721', 'commit_shantazhist_3',
                                   'page4648', 'reply4649',
                                   'set_tribes_relation',
                                   'continuity_joins',
                                   'bound_approach_button',
                                   'bound_digit_key_events',
                                   'blocked_step_rollback',
                                   'same_control_retry',
                                   'one_source_snapshot',
                                   'bound_p_key_open'],
                       'hashes': hashes,
                       'claim': 'PORT_ONLY mocked-mainloop viewer'},
                      stream, ensure_ascii=False, indent=2)

        case.assertIn('l3_2', approached)
        case.assertEqual(len(observed), 3)
        context, scene_name, player = observed[0]
        case.assertEqual(scene_name.casefold(), 'l3_2')
        case.assertEqual(context['scene'].casefold(), 'l3_2')
        case.assertEqual(context['entry'], {'name': 'L3_2_e_L3_1', 'x': 24,
                                           'y': 154, 'direction': 7})
        case.assertIsNotNone(player)
        import scene_render
        unit = scene_render.PERSON_UNIT
        case.assertEqual(context['actor_position'],
                         [24 * unit[0] + unit[0] // 2,
                          154 * unit[1] + unit[1] // 2])
        case.assertGreater(context['person_count'], 0)
        case.assertNotEqual(context['seed'], {'x': 24, 'y': 154})


if __name__ == '__main__':
    unittest.main()
