"""RE-C343 background-safe palace walk acceptance (PORT_ONLY)."""
import hashlib
import io
import json
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

import placed_terminal  # noqa: E402
import travel  # noqa: E402
import scene_render  # noqa: E402
from scene_render import Player  # noqa: E402
from travel import (destination_entry_point, entry_point, exits_from,  # noqa: E402
                    load_exits, native_trigger_domain)


class TestPalaceWalk(unittest.TestCase):
    def test_palace_forward_dialogue_reverse(self):
        paid_path = ('runs/c255-acq-20261121T000948Z-13404-338000/'
                     'c342-shots/c342-paid2.journey')
        with open(paid_path, 'rb') as stream:
            paid_bytes = stream.read()
        self.assertEqual(
            hashlib.sha256(paid_bytes).hexdigest(),
            '81e689c3ec07cbd5dcaf9615ede0c13ee38d1e2a1d055ec8dd483ba2cb47192d')

        session = placed_terminal.PlacedTerminalSession('l10_1', (210, 125))
        session.walk_enable()
        session.walk_load_cave_returned_commander_position(paid_path)
        session.walk_travel('l10_2', 'tg_exit_L10_2.scr')
        self.assertEqual(session.level, 'l10_2')
        self.assertEqual(session.entry_point['name'], 'L10_2_e_L10_1')

        edges, _ = load_exits(session.levels)
        forward = [edge for edge in exits_from('l10_2', edges)
                   if edge.target_level.casefold() == 'l10_2_1'
                   and edge.script_name == 'tg_exit_L10_2_1.scr']
        self.assertEqual(len(forward), 1)
        entry = destination_entry_point(session.levels, forward[0])
        self.assertEqual((entry.name, entry.x, entry.y, entry.direction),
                         ('L10_2_1_e_L10_2', 152, 304, 0))
        reverse = [edge for edge in exits_from('l10_2_1', edges)
                   if edge.target_level.casefold() == 'l10_2'
                   and edge.script_name == 'tg_exit_L10_2.scr']
        self.assertEqual(len(reverse), 1)
        reverse_entry = destination_entry_point(session.levels, reverse[0])
        self.assertEqual(
            (reverse_entry.name, reverse_entry.x, reverse_entry.y,
             reverse_entry.direction),
            ('L10_2_e_L10_2_1', 38, 64, 5))

        forward_domain = native_trigger_domain(
            session.levels, 'l10_2', 'tg_exit_L10_2_1.scr')
        forward_point = tuple(forward_domain['representative_point'])
        self.assertEqual(session.exit_point(
            'tg_exit_L10_2_1.scr', *forward_point)['status'], 'hit')
        forward_resource = forward_domain['resource']
        forward_script = next(
            name for name in session.levels.by_name
            if name.casefold().endswith(
                '\\scripts\\tg_exit_l10_2_1.scr')
            and '\\single\\l10_2\\' in name.casefold())
        forward_script_bytes = session.levels.read(forward_script)
        trigger_bytes = session.levels.read(forward_resource)

        before = {
            'level': session.level, 'entry': dict(session.entry_point),
            'scene': session.walk_scene, 'walker': session.walker,
            'xy': [session.walker.x, session.walker.y],
            'committed': dict(session.committed),
            'owner': sorted([row['reference'], row['amount']]
                            for row in session._inventory_rows()),
            'ledger': {person: dict(rows)
                       for person, rows in session.script_owners.items()},
        }
        real_init = Player.__init__

        def fail_palace(player_self, *args, **kwargs):
            real_init(player_self, *args, **kwargs)
            if player_self.scene.name.casefold() == 'l10_2_1':
                Player.__init__ = real_init
                raise OSError('injected C343 palace destination failure')

        with mock.patch.object(Player, '__init__', fail_palace):
            with self.assertRaisesRegex(OSError,
                                        'injected C343 palace destination'):
                session.walk_exit_select(
                    'tg_exit_L10_2_1.scr', *forward_point, io.StringIO())
        self.assertEqual(session.level, before['level'])
        self.assertEqual(session.entry_point, before['entry'])
        self.assertIs(session.walk_scene, before['scene'])
        self.assertIs(session.walker, before['walker'])
        self.assertEqual([session.walker.x, session.walker.y], before['xy'])
        self.assertEqual(dict(session.committed), before['committed'])
        self.assertEqual(sorted([row['reference'], row['amount']]
                                for row in session._inventory_rows()),
                         before['owner'])
        self.assertEqual({person: dict(rows)
                          for person, rows in session.script_owners.items()},
                         before['ledger'])
        self.assertIsNone(session.view)

        entry_result = session.walk_exit_select(
            'tg_exit_L10_2_1.scr', *forward_point, io.StringIO())
        self.assertEqual(entry_result['name'], 'L10_2_1_e_L10_2')
        self.assertEqual([session.walker.x, session.walker.y], [1830, 2740])
        self.assertEqual(session.level, 'l10_2_1')
        self.assertIsNotNone(session.walk_scene.lightmap_bytes)
        destination_scene = session.walk_scene.name
        palace_level_name = 'levels\\lvl\\l10_2_1.lvl'
        palace_sef_name = 'levels\\single\\l10_2_1\\l10_2_1.sef'
        self.assertIn(palace_level_name, session.levels.by_name)
        self.assertIn(palace_sef_name, session.levels.by_name)
        palace_sources = {
            'level_sha256': hashlib.sha256(
                session.levels.read(palace_level_name)).hexdigest(),
            'sef_sha256': hashlib.sha256(
                session.levels.read(palace_sef_name)).hexdigest(),
            'lightmap_sha256': hashlib.sha256(
                session.walk_scene.lightmap_bytes).hexdigest(),
        }
        self.assertEqual(dict(session.committed), before['committed'])
        self.assertEqual({person: dict(rows)
                          for person, rows in session.script_owners.items()},
                         before['ledger'])
        self.assertEqual(sorted([row['reference'], row['amount']]
                                for row in session._inventory_rows()),
                         before['owner'])

        plan_stream = io.StringIO()
        session.walk_go('L10_2_1.P253_Kings_Guard1', plan_stream)
        self.assertEqual([session.walker.x, session.walker.y], [3906, 2614])
        page = session.walk_open()
        self.assertEqual(page['phrase_key'], 16079)
        self.assertEqual(list(page['selectable_keys']), [16080, 568])
        result = session.choose(16080)
        self.assertEqual(result['kind'], 'placed_dialogue')
        self.assertEqual(result['phrase_key'], 16082)
        self.assertEqual(result['item_commands'], ())
        self.assertEqual(dict(session.committed), {
            'L12_Colonel_povtor': 2.0,
            'L13_female1_povtor': 1.0,
            'hero_has_propusk_to_king': 0.0})
        self.assertEqual(session.quest_requests, [])
        self.assertEqual({person: dict(rows)
                          for person, rows in session.script_owners.items()},
                         before['ledger'])
        self.assertEqual(sorted([row['reference'], row['amount']]
                                for row in session._inventory_rows()),
                         before['owner'])
        session.dismiss()
        self.assertIsNone(session.view)

        reverse_domain = native_trigger_domain(
            session.levels, 'l10_2_1', 'tg_exit_L10_2.scr')
        reverse_point = tuple(reverse_domain['representative_point'])
        self.assertEqual(session.exit_point(
            'tg_exit_L10_2.scr', *reverse_point)['status'], 'hit')
        returned = session.walk_exit_select(
            'tg_exit_L10_2.scr', *reverse_point, io.StringIO())
        self.assertEqual(returned['name'], 'L10_2_e_L10_2_1')
        self.assertEqual(session.level, 'l10_2')
        moved = None
        for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            before_step = (session.walker.x, session.walker.y)
            try:
                session.walk_step(dx, dy)
            except placed_terminal.PlacedSessionRefused:
                continue
            if (session.walker.x, session.walker.y) != before_step:
                moved = [session.walker.x, session.walker.y]
                break
        self.assertIsNotNone(moved)
        self.assertEqual(dict(session.committed), {
            'L12_Colonel_povtor': 2.0,
            'L13_female1_povtor': 1.0,
            'hero_has_propusk_to_king': 0.0})
        self.assertEqual({person: dict(rows)
                          for person, rows in session.script_owners.items()},
                         before['ledger'])
        self.assertEqual(sorted([row['reference'], row['amount']]
                                for row in session._inventory_rows()),
                         before['owner'])
        with open(paid_path, 'rb') as stream:
            self.assertEqual(stream.read(), paid_bytes)

        artifact = {
            'paid': {'path': paid_path,
                     'sha256': hashlib.sha256(paid_bytes).hexdigest()},
            'forward': {'entry': entry_result, 'point': list(forward_point),
                        'resource': forward_resource,
                        'resource_sha256': hashlib.sha256(
                            trigger_bytes).hexdigest(),
                        'script_sha256': hashlib.sha256(
                            forward_script_bytes).hexdigest()},
            'refusal': {'source': before['xy'], 'unchanged': True,
                        'status': 'injected C343 palace destination failure'},
            'destination': {'entry': entry_result['name'],
                            'xy': [1830, 2740],
                            'scene': destination_scene,
                            'sources': palace_sources},
            'dialogue': {'speaker': 'L10_2_1.P253_Kings_Guard1',
                         'page': 16079, 'reply': 16080,
                         'result_page': 16082,
                         'committed': dict(session.committed),
                         'item_commands': [],
                         'owner': before['owner'],
                         'ledger': before['ledger'],
                         'requests': []},
            'reverse': {'entry': returned['name'],
                        'walked_xy': moved},
        }
        out_dir = os.path.join(ROOT, 'runs', 'iteration2224-c343')
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, 'c343-palace.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(artifact, stream, ensure_ascii=False,
                      sort_keys=True, indent=2)
            stream.write('\n')


    def test_audience_cli_reopen_consequence(self):
        import subprocess

        paid_path = ('runs/c255-acq-20261121T000948Z-13404-338000/'
                     'c342-shots/c342-paid2.journey')
        with open(paid_path, 'rb') as stream:
            paid_bytes = stream.read()
        self.assertEqual(
            hashlib.sha256(paid_bytes).hexdigest(),
            '81e689c3ec07cbd5dcaf9615ede0c13ee38d1e2a1d055ec8dd483ba2cb47192d')
        commands = [
            'travel l10_2 tg_exit_L10_2.scr',
            'exit-select tg_exit_L10_2_1.scr 426 472',
            'speakers',
            'go L10_2_1.P251_King',
            'open',
            'choose 2',
            'open',
            'choose 2',
            'inspect',
            'owners',
            'inventory',
            'quest-requests',
            'quit',
        ]
        run = subprocess.run(
            [sys.executable, '-m', 'replay.placed_terminal', '--walk',
             '--resume-checkpoint', paid_path],
            cwd=ROOT, input='\n'.join(commands) + '\n',
            capture_output=True, text=True, timeout=300)
        self.assertEqual(run.returncode, 0, run.stderr)
        output = run.stdout
        self.assertIn('Travelled to l10_2 entry=L10_2_e_L10_1', output)
        self.assertIn(
            'Exit handoff: L10_2_1 entry=L10_2_1_e_L10_2 '
            'x=152 y=304 direction=0', output)
        member = ('x=139 y=114 person=L10_2_1.P251_King '
                  'display=Король Гуннар Третий '
                  'member=scripts\\dialogs\\scen1\\'
                  'l10_2_1.p251_king.d251.age.cs')
        self.assertIn(member, output)
        self.assertIn(
            'Arrived: speaker=L10_2_1.P251_King source=1830,2740 '
            'endpoint=1746,1084 steps=371', output)  # native 8-dir (was 617 cardinal)
        self.assertIn('Page 13482 (L10_2_1.P251_King)', output)
        self.assertIn('Replies: 13483, 13484', output)
        self.assertIn('Choice 2 -> reply 13484.', output)
        self.assertIn('committed L11_Turbern_King_povtor=1.', output)
        self.assertIn('Page 13500 (L10_2_1.P251_King)', output)
        self.assertIn('Replies: 13496, 13501', output)
        self.assertIn('Choice 2 -> reply 13501.', output)
        self.assertIn(
            'person=L10.P543_Anarchists_Agent item=MON_1_0_1 '
            'reference=812 amount=5', output)
        self.assertIn('kind=18 reference=812 amount=995', output)
        self.assertIn('kind=0 reference=532 amount=1', output)
        self.assertIn('requests: 0 (empty carried ledger)', output)

        inspected = None
        for line in output.splitlines():
            if line.startswith('session> {"identity"'):
                inspected = json.loads(line.split('session> ', 1)[1])
                break
        self.assertIsNotNone(inspected, 'CLI inspect JSON absent')
        self.assertEqual(inspected['identity']['level'], 'l10_2_1')
        self.assertEqual(inspected['identity']['entry_point']['name'],
                         'L10_2_1_e_L10_2')
        self.assertEqual(inspected['walker']['x'], 1746)
        self.assertEqual(inspected['walker']['y'], 1084)
        self.assertEqual(inspected['committed_overrides'], {
            'L12_Colonel_povtor': 2.0,
            'L13_female1_povtor': 1.0,
            'L11_Turbern_King_povtor': 1.0})
        self.assertEqual(inspected['script_owners'], {
            'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5}})
        self.assertEqual(inspected['quest_requests'], [])
        self.assertEqual(
            sorted((item['item_reference'], item['amount'])
                   for item in inspected['current_owner']['items']),
            [(532, 1), (812, 995)])
        with open(paid_path, 'rb') as stream:
            self.assertEqual(stream.read(), paid_bytes)

        out_dir = os.path.join(ROOT, 'runs', 'iteration2225-c344')
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, 'c344-cli.log'), 'w',
                  encoding='utf-8', newline='') as stream:
            stream.write(output)
        artifact = {
            'paid': {'path': paid_path,
                     'sha256': hashlib.sha256(paid_bytes).hexdigest()},
            'commands': commands,
            'stdout_sha256': hashlib.sha256(
                output.encode('utf-8')).hexdigest(),
            'route': {
                'level': 'l10_2_1',
                'entry': inspected['identity']['entry_point'],
                'member': ('scripts\\dialogs\\scen1\\'
                           'l10_2_1.p251_king.d251.age.cs'),
                'placement': [139, 114],
                'walker': {'x': inspected['walker']['x'],
                           'y': inspected['walker']['y']},
                'page': 13482,
                'replies': [13483, 13484],
                'chosen': 13484,
                'committed': inspected['committed_overrides'],
                'reopened_page': 13500,
                'reopened_replies': [13496, 13501],
                'owner': sorted([item['item_reference'], item['amount']]
                                for item in inspected['current_owner']['items']),
                'ledger': inspected['script_owners'],
                'requests': inspected['quest_requests'],
            },
        }
        with open(os.path.join(out_dir, 'c344-audience.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(artifact, stream, ensure_ascii=False,
                      sort_keys=True, indent=2)
            stream.write('\n')


    def test_audience_amulet_refusal_retries_without_duplicates(self):
        import placed_dialogue

        paid_path = ('runs/c255-acq-20261121T000948Z-13404-338000/'
                     'c342-shots/c342-paid2.journey')
        session = placed_terminal.PlacedTerminalSession('l10_1', (210, 125))
        session.walk_enable()
        session.walk_load_cave_returned_commander_position(paid_path)
        session.walk_travel('l10_2', 'tg_exit_L10_2.scr')
        session.walk_travel('l10_2_1', 'tg_exit_L10_2_1.scr')
        session.select_speaker_by_id('L10_2_1.P251_King')
        for reply in (13483, 13485, 13488, 13490, 13493, 13496):
            session.choose(reply)
        self.assertEqual(session.view['phrase_key'], 13498)
        self.assertEqual(list(session.view['reply_keys']), [13497])
        before = session.committed.copy()

        with mock.patch.object(placed_dialogue, 'placed_dialogue_page',
                               side_effect=RuntimeError('injected')):
            with self.assertRaisesRegex(RuntimeError, 'injected'):
                session.choose(13497)
        self.assertEqual(session.view['phrase_key'], 13498)
        self.assertEqual(list(session.view['reply_keys']), [13497])
        self.assertEqual(session.committed, before)
        self.assertEqual(session.last_reply, 13496)
        self.assertEqual(session.quest_requests, [])

        result = session.choose(13497)
        self.assertEqual(result['phrase_key'], 9015)
        self.assertEqual(session.committed['L06_MarvCapital_s1_GetAmulet'],
                         41.0)
        self.assertEqual(session.quest_requests, [
            {'command_id': 0x07000001, 'reference': 'never',
             'stage_reference': 'never_8'},
            {'command_id': 0x07000003, 'reference': 'never',
             'stage_reference': 'never_7'}])
        self.assertEqual(len(session.quest_requests), 2)

        out_dir = os.path.join(ROOT, 'runs', 'iteration2226-c345')
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, 'c345-refusal.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({
                'injected': 'placed_dialogue.placed_dialogue_page RuntimeError',
                'before': {'page': 13498, 'replies': [13497],
                           'committed': before},
                'refused': {'page': 13498, 'replies': [13497],
                            'last_reply': 13496, 'committed': before,
                            'requests': []},
                'retry': {'page': 9015, 'replies': [13499],
                          'committed': session.committed,
                          'requests': session.quest_requests},
            }, stream, ensure_ascii=False, sort_keys=True, indent=2)
            stream.write('\n')

    def test_audience_amulet_stage_complete_cli(self):
        import subprocess

        paid_path = ('runs/c255-acq-20261121T000948Z-13404-338000/'
                     'c342-shots/c342-paid2.journey')
        with open(paid_path, 'rb') as stream:
            paid_bytes = stream.read()
        self.assertEqual(
            hashlib.sha256(paid_bytes).hexdigest(),
            '81e689c3ec07cbd5dcaf9615ede0c13ee38d1e2a1d055ec8dd483ba2cb47192d')
        commands = [
            'travel l10_2 tg_exit_L10_2.scr',
            'exit-select tg_exit_L10_2_1.scr 426 472',
            'go L10_2_1.P251_King',
            'open',
            'choose 1',
            'choose 1',
            'choose 2',
            'choose 1',
            'choose 1',
            'choose 2',
            'choose 1',
            'inspect',
            'quest-requests',
            'diary',
            'choose 1',
            'open',
            'inspect',
            'diary',
            'quit',
        ]
        run = subprocess.run(
            [sys.executable, '-m', 'replay.placed_terminal', '--walk',
             '--resume-checkpoint', paid_path],
            cwd=ROOT, input='\n'.join(commands) + '\n',
            capture_output=True, text=True, timeout=300)
        self.assertEqual(run.returncode, 0, run.stderr)
        output = run.stdout
        for line in (
                'Page 13482 (L10_2_1.P251_King)',
                'Choice 1 -> reply 13483.',
                'Page 9042 (L10_2_1.P251_King)',
                'Choice 1 -> reply 13485.',
                'Page 14946 (L10_2_1.P251_King)',
                'Choice 2 -> reply 13488.',
                'Page 9014 (L10_2_1.P251_King)',
                'Choice 1 -> reply 13490.',
                'Page 15102 (L10_2_1.P251_King)',
                'Choice 1 -> reply 13493.',
                'Page 13494 (L10_2_1.P251_King)',
                'Choice 2 -> reply 13496.',
                'Page 13498 (L10_2_1.P251_King)',
                'Choice 1 -> reply 13497.',
                'Page 9015 (L10_2_1.P251_King)',
                'Тогда ступай. Я слыхал волшебник Кональ из Веги',
                '[1] command_id=0x07000001 name=RS_StageEnable '
                'reference=never stage_reference=never_8',
                '[2] command_id=0x07000003 name=RS_StageComplete '
                'reference=never stage_reference=never_7',
                'Choice 1 -> reply 13499.',
                'Closed without a page (closed_without_page); the shared '
                'delivery is retired.',
                'Page 13503 (L10_2_1.P251_King)',
                'Replies: 13504, 13505'):
            self.assertIn(line, output)

        inspected = []
        for line in output.splitlines():
            marker = '{"identity"'
            if marker in line:
                inspected.append(json.loads(line[line.index(marker):]))
        self.assertEqual(len(inspected), 2)
        handoff, reopened = inspected
        self.assertEqual(handoff['page'], 9015)
        self.assertEqual(handoff['replies'], [13499])
        self.assertEqual(handoff['committed_overrides'], {
            'L12_Colonel_povtor': 2.0,
            'L13_female1_povtor': 1.0,
            'L06_MarvCapital_s1_GetAmulet': 41.0})
        self.assertEqual(handoff['quest_requests'], [
            {'command_id': 0x07000001, 'reference': 'never',
             'stage_reference': 'never_8'},
            {'command_id': 0x07000003, 'reference': 'never',
             'stage_reference': 'never_7'}])
        self.assertEqual(handoff['script_owners'], {
            'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5}})
        self.assertEqual(
            sorted((item['item_reference'], item['amount'])
                   for item in handoff['current_owner']['items']),
            [(532, 1), (812, 995)])
        self.assertEqual(reopened['page'], 13503)
        self.assertEqual(reopened['replies'], [13504, 13505])
        self.assertEqual(reopened['committed_overrides'],
                         handoff['committed_overrides'])
        self.assertGreaterEqual(output.count(
            'state: installed, no supported localizable root rows'), 1)
        self.assertNotIn('installed diary row', output)
        with open(paid_path, 'rb') as stream:
            self.assertEqual(stream.read(), paid_bytes)

        out_dir = os.path.join(ROOT, 'runs', 'iteration2226-c345')
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, 'c345-cli.log'), 'w',
                  encoding='utf-8', newline='') as stream:
            stream.write(output)
        artifact = {
            'paid': {'path': paid_path,
                     'sha256': hashlib.sha256(paid_bytes).hexdigest()},
            'commands': commands,
            'stdout_sha256': hashlib.sha256(
                output.encode('utf-8')).hexdigest(),
            'route': {
                'pages': [13482, 9042, 14946, 9014, 15102, 13494,
                          13498, 9015, 13503],
                'handoff_page': 9015,
                'handoff_replies': [13499],
                'committed': handoff['committed_overrides'],
                'requests': handoff['quest_requests'],
                'owner': sorted([item['item_reference'], item['amount']]
                                for item in handoff['current_owner']['items']),
                'ledger': handoff['script_owners'],
                'reopened_page': reopened['page'],
                'reopened_replies': reopened['replies'],
            },
        }
        with open(os.path.join(out_dir, 'c345-amulet.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(artifact, stream, ensure_ascii=False,
                      sort_keys=True, indent=2)
            stream.write('\n')


    def test_audience_item_show_control_13505(self):
        paid_path = ('runs/c255-acq-20261121T000948Z-13404-338000/'
                     'c342-shots/c342-paid2.journey')
        session = placed_terminal.PlacedTerminalSession('l10_1', (210, 125))
        session.walk_enable()
        session.walk_load_cave_returned_commander_position(paid_path)
        session.walk_travel('l10_2', 'tg_exit_L10_2.scr')
        session.walk_travel('l10_2_1', 'tg_exit_L10_2_1.scr')
        session.select_speaker_by_id('L10_2_1.P251_King')
        for reply in (13483, 13485, 13488, 13490, 13493, 13496,
                      13497, 13499):
            session.choose(reply)
        session.select_speaker_by_id('L10_2_1.P251_King')
        before = session.committed.copy()
        result = session.choose(13505)
        self.assertEqual(result['kind'], 'closed_without_page')
        self.assertIsNone(session.view)
        self.assertNotIn('L11_Turbern_King_povtor', session.committed)
        self.assertEqual(session.committed, before)
        reopened = session.select_speaker_by_id('L10_2_1.P251_King')
        self.assertEqual(reopened['phrase_key'], 13503)
        self.assertEqual(reopened['reply_keys'], [13504, 13505])
        self.assertEqual(session.committed, before)

        out_dir = os.path.join(ROOT, 'runs', 'iteration2227-c346')
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, 'c346-control.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({
                'offered': [13504, 13505], 'selected': 13505,
                'closed': result['kind'], 'committed': session.committed,
                'reopened_page': reopened['phrase_key'],
                'reopened_replies': reopened['reply_keys'],
            }, stream, ensure_ascii=False, sort_keys=True, indent=2)
            stream.write('\n')

    def test_audience_item_show_response_cli(self):
        import subprocess

        paid_path = ('runs/c255-acq-20261121T000948Z-13404-338000/'
                     'c342-shots/c342-paid2.journey')
        with open(paid_path, 'rb') as stream:
            paid_bytes = stream.read()
        self.assertEqual(
            hashlib.sha256(paid_bytes).hexdigest(),
            '81e689c3ec07cbd5dcaf9615ede0c13ee38d1e2a1d055ec8dd483ba2cb47192d')
        commands = [
            'travel l10_2 tg_exit_L10_2.scr',
            'exit-select tg_exit_L10_2_1.scr 426 472',
            'go L10_2_1.P251_King',
            'open',
            'choose 1',
            'choose 1',
            'choose 2',
            'choose 1',
            'choose 1',
            'choose 2',
            'choose 1',
            'choose 1',
            'open',
            'inspect',
            'quest-requests',
            'choose 1',
            'choose 1',
            'open',
            'inspect',
            'owners',
            'inventory',
            'quit',
        ]
        run = subprocess.run(
            [sys.executable, '-m', 'replay.placed_terminal', '--walk',
             '--resume-checkpoint', paid_path],
            cwd=ROOT, input='\n'.join(commands) + '\n',
            capture_output=True, text=True, timeout=300)
        self.assertEqual(run.returncode, 0, run.stderr)
        output = run.stdout
        for line in (
                'Page 13503 (L10_2_1.P251_King)',
                'Replies: 13504, 13505',
                'Choice 1 -> reply 13504.',
                'Page 13506 (L10_2_1.P251_King)',
                'Фу, какая ерунда! У меня в коллекции все это уже есть!',
                'Choice 1 -> reply 13507.',
                'Closed the conversation; committed '
                'L11_Turbern_King_povtor=2.',
                'Page 13510 (L10_2_1.P251_King)',
                'Replies: 13508, 12873',
                '[1] command_id=0x07000001 name=RS_StageEnable '
                'reference=never stage_reference=never_8',
                '[2] command_id=0x07000003 name=RS_StageComplete '
                'reference=never stage_reference=never_7',
                'kind=18 reference=812 amount=995',
                'kind=0 reference=532 amount=1',
                'person=L10.P543_Anarchists_Agent item=MON_1_0_1 '
                'reference=812 amount=5'):
            self.assertIn(line, output)

        inspected = []
        for line in output.splitlines():
            marker = '{"identity"'
            if marker in line:
                inspected.append(json.loads(line[line.index(marker):]))
        self.assertEqual(len(inspected), 2)
        before, after = inspected
        self.assertEqual(before['page'], 13503)
        self.assertEqual(before['replies'], [13504, 13505])
        self.assertEqual(before['committed_overrides'],
                         {'L12_Colonel_povtor': 2.0,
                          'L13_female1_povtor': 1.0,
                          'L06_MarvCapital_s1_GetAmulet': 41.0})
        self.assertEqual(after['page'], 13510)
        self.assertEqual(after['replies'], [13508, 12873])
        self.assertEqual(after['committed_overrides'], {
            'L12_Colonel_povtor': 2.0,
            'L13_female1_povtor': 1.0,
            'L06_MarvCapital_s1_GetAmulet': 41.0,
            'L11_Turbern_King_povtor': 2.0})
        requests = [
            {'command_id': 0x07000001, 'reference': 'never',
             'stage_reference': 'never_8'},
            {'command_id': 0x07000003, 'reference': 'never',
             'stage_reference': 'never_7'}]
        self.assertEqual(before['quest_requests'], requests)
        self.assertEqual(after['quest_requests'], requests)
        for state in (before, after):
            self.assertEqual(state['script_owners'], {
                'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5}})
            self.assertEqual(
                sorted((item['item_reference'], item['amount'])
                       for item in state['current_owner']['items']),
                [(532, 1), (812, 995)])
        with open(paid_path, 'rb') as stream:
            self.assertEqual(stream.read(), paid_bytes)

        out_dir = os.path.join(ROOT, 'runs', 'iteration2227-c346')
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, 'c346-item-show.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({
                'paid': {'path': paid_path,
                         'sha256': hashlib.sha256(paid_bytes).hexdigest()},
                'commands': commands,
                'before': {'page': before['page'],
                           'replies': before['replies'],
                           'committed': before['committed_overrides'],
                           'requests': before['quest_requests'],
                           'owner': sorted(
                               [item['item_reference'], item['amount']]
                               for item in before['current_owner']['items']),
                           'ledger': before['script_owners']},
                'response': {'selected': 13504, 'page': 13506,
                             'reply': 13507, 'closed': 'placed_close'},
                'after': {'page': after['page'],
                          'replies': after['replies'],
                          'committed': after['committed_overrides'],
                          'requests': after['quest_requests'],
                          'owner': sorted(
                              [item['item_reference'], item['amount']]
                              for item in after['current_owner']['items']),
                          'ledger': after['script_owners']},
            }, stream, ensure_ascii=False, sort_keys=True, indent=2)
            stream.write('\n')
        with open(os.path.join(out_dir, 'c346-cli.log'), 'w',
                  encoding='utf-8', newline='') as stream:
            stream.write(output)


    def test_konal_amulet_gate_requires_l06(self):
        import placed_dialogue  # noqa: F401  (documents direct evaluator path)

        level = placed_terminal.PlacedTerminalSession('l14_1', (139, 114))
        base = level.select_speaker_by_id('L14.P569_Invisible_Mage')
        self.assertEqual(base['phrase_key'], 16099)
        self.assertEqual(base['reply_keys'], [16101, 777])
        self.assertNotIn(16110, base['reply_keys'])
        level.dismiss()

        paid_stage = {'L06_MarvCapital_s1_GetAmulet': 41.0,
                      'L11_Turbern_King_povtor': 2.0,
                      'L12_Colonel_povtor': 2.0,
                      'L13_female1_povtor': 1.0}
        level.committed.update(paid_stage)
        offered = level.select_speaker_by_id('L14.P569_Invisible_Mage')
        self.assertEqual(offered['phrase_key'], 16099)
        self.assertEqual(offered['reply_keys'], [16101, 777, 16110])
        result = level.choose(16110)
        self.assertEqual(result['phrase_key'], 634)
        self.assertEqual(result['reply_keys'], [16112])
        self.assertEqual(result['state_writes'],
                         (('L06_MarvCapital_s1_GetAmulet', 42.0),))
        self.assertEqual(result['deferred_commands'], (
            {'command_id': 0x07000003, 'reference': 'never',
             'stage_reference': 'never_8'},
            {'command_id': 0x07000001, 'reference': 'never',
             'stage_reference': 'never_9'}))
        closed = level.choose(16112)
        self.assertEqual(closed['kind'], 'closed_without_page')
        self.assertEqual(level.committed['L06_MarvCapital_s1_GetAmulet'],
                         42.0)
        reopened = level.select_speaker_by_id('L14.P569_Invisible_Mage')
        self.assertEqual(reopened['phrase_key'], 9947)
        self.assertEqual(reopened['reply_keys'], [9948])
        self.assertIn('оба реагента', reopened['lines'][0])

        out_dir = os.path.join(ROOT, 'runs', 'iteration2228-c347')
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, 'konal-gate.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({
                'placement': offered['position'],
                'person': offered['person_id'],
                'member': offered['dialogue_member'],
                'base': {'page': base['phrase_key'],
                         'replies': base['reply_keys']},
                'with_l06_41': {'page': offered['phrase_key'],
                                'replies': offered['reply_keys']},
                'amulet_reply': {'selected': 16110,
                                 'page': result['phrase_key'],
                                 'replies': result['reply_keys'],
                                 'writes': result['state_writes'],
                                 'deferred': result['deferred_commands']},
                'reopen': {'page': reopened['phrase_key'],
                           'replies': reopened['reply_keys'],
                           'line': reopened['lines'][0]},
            }, stream, ensure_ascii=False, sort_keys=True, indent=2)
            stream.write('\n')

    def test_audience_repeat_13508_and_no_vega_route_cli(self):
        import subprocess

        paid_path = ('runs/c255-acq-20261121T000948Z-13404-338000/'
                     'c342-shots/c342-paid2.journey')
        with open(paid_path, 'rb') as stream:
            paid_bytes = stream.read()
        self.assertEqual(
            hashlib.sha256(paid_bytes).hexdigest(),
            '81e689c3ec07cbd5dcaf9615ede0c13ee38d1e2a1d055ec8dd483ba2cb47192d')
        commands = [
            'travel l10_2 tg_exit_L10_2.scr',
            'exit-select tg_exit_L10_2_1.scr 426 472',
            'go L10_2_1.P251_King',
            'open',
            'choose 1', 'choose 1', 'choose 2', 'choose 1',
            'choose 1', 'choose 2', 'choose 1', 'choose 1',
            'open', 'choose 1', 'choose 1',
            'open', 'choose 1',
            'inspect', 'quest-requests', 'choose 1',
            'open', 'inspect', 'dismiss',
            'travel l14_1 tg_exit_GM.scr',
            'quit',
        ]
        run = subprocess.run(
            [sys.executable, '-m', 'replay.placed_terminal', '--walk',
             '--resume-checkpoint', paid_path],
            cwd=ROOT, input='\n'.join(commands) + '\n',
            capture_output=True, text=True, timeout=300)
        self.assertEqual(run.returncode, 0, run.stderr)
        output = run.stdout
        for line in (
                'Page 13510 (L10_2_1.P251_King)',
                'Choice 1 -> reply 13508.',
                'Page 13509 (L10_2_1.P251_King)',
                'Опять ерунда! Не приходи ко мне больше, пока не найдешь '
                'чего-нибудь стоящее!',
                'Choice 1 -> reply 12782.',
                'Closed the conversation; committed '
                'L11_Turbern_King_povtor=1.',
                'Page 13503 (L10_2_1.P251_King)',
                'Refused: walk mode supports only exact admitted edges, '
                'including l3_1 tg_exit_L3_3.scr -> l3_3, not l14_1; '
                'state unchanged.'):
            self.assertIn(line, output)

        inspected = []
        for line in output.splitlines():
            marker = '{"identity"'
            if marker in line:
                inspected.append(json.loads(line[line.index(marker):]))
        self.assertEqual(len(inspected), 2)
        repeat, reopened = inspected
        self.assertEqual(repeat['page'], 13509)
        self.assertEqual(repeat['committed_overrides'][
            'L11_Turbern_King_povtor'], 2.0)
        self.assertEqual(reopened['page'], 13503)
        self.assertEqual(reopened['committed_overrides'][
            'L11_Turbern_King_povtor'], 1.0)
        self.assertEqual(repeat['script_owners'],
                         {'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5}})
        self.assertEqual(repeat['quest_requests'], reopened['quest_requests'])
        with open(paid_path, 'rb') as stream:
            self.assertEqual(stream.read(), paid_bytes)

        out_dir = os.path.join(ROOT, 'runs', 'iteration2228-c347')
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, 'c347-cli.log'), 'w',
                  encoding='utf-8', newline='') as stream:
            stream.write(output)
        with open(os.path.join(out_dir, 'c347-repeat.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({
                'paid': {'path': paid_path,
                         'sha256': hashlib.sha256(paid_bytes).hexdigest()},
                'commands': commands,
                'repeat': {'page': repeat['page'],
                           'replies': repeat['replies'],
                           'committed': repeat['committed_overrides'],
                           'requests': repeat['quest_requests'],
                           'owner': sorted(
                               [i['item_reference'], i['amount']]
                               for i in repeat['current_owner']['items']),
                           'ledger': repeat['script_owners']},
                'reopened': {'page': reopened['page'],
                             'replies': reopened['replies'],
                             'committed': reopened['committed_overrides']},
                'route_refusal': 'travel l14_1 tg_exit_GM.scr',
            }, stream, ensure_ascii=False, sort_keys=True, indent=2)
            stream.write('\n')


    def test_return_to_l10_1_gm_boundary_cli(self):
        import subprocess

        paid_path = ('runs/c255-acq-20261121T000948Z-13404-338000/'
                     'c342-shots/c342-paid2.journey')
        with open(paid_path, 'rb') as stream:
            paid_bytes = stream.read()
        self.assertEqual(
            hashlib.sha256(paid_bytes).hexdigest(),
            '81e689c3ec07cbd5dcaf9615ede0c13ee38d1e2a1d055ec8dd483ba2cb47192d')
        commands = [
            'travel l10_2 tg_exit_L10_2.scr',
            'exit-select tg_exit_L10_2_1.scr 426 472',
            'exit-select tg_exit_L10_2.scr 1959 2739',
            'exit-select tg_exit_L10_1.scr 0 2450',
            'exit-select tg_exit_GM.scr 2765 1897',
            'quit',
        ]
        run = subprocess.run(
            [sys.executable, '-m', 'replay.placed_terminal', '--walk',
             '--resume-checkpoint', paid_path],
            cwd=ROOT, input='\n'.join(commands) + '\n',
            capture_output=True, text=True, timeout=300)
        self.assertEqual(run.returncode, 0, run.stderr)
        output = run.stdout
        for line in (
                'Exit handoff: L10_2_1 entry=L10_2_1_e_L10_2 '
                'x=152 y=304 direction=0',
                'Exit handoff: L10_2 entry=L10_2_e_L10_2_1 '
                'x=38 y=64 direction=5',
                'Exit handoff: L10_1 entry=L10_1_e_L10_2 '
                'x=223 y=66 direction=3',
                "Refused: expected one packaged outgoing exit script "
                "'tg_exit_GM.scr' from l10_1, found 0; state unchanged."):
            self.assertIn(line, output)
        with open(paid_path, 'rb') as stream:
            self.assertEqual(stream.read(), paid_bytes)

        session = placed_terminal.PlacedTerminalSession('l10_1', (210, 125))
        loadarea, globalmap = load_exits(session.levels)
        l10_1_loadarea = exits_from('l10_1', loadarea)
        self.assertEqual(
            [exit.target_level for exit in l10_1_loadarea
             if exit.target_level.lower() == 'l14_1'], [])
        self.assertIn(('l10_1', 'tg_exit_GM.scr'),
                      [(exit.source_level, exit.script_name)
                       for exit in globalmap])
        entry = entry_point(session.levels, 'l14_1', 'GM')
        self.assertEqual((entry.x, entry.y), (14, 202))
        domain = native_trigger_domain(
            session.levels, 'l10_1', 'tg_exit_GM.scr')
        self.assertEqual(domain['representative_point'], [2765, 1897])
        self.assertGreater(domain['active_pixels'], 0)
        hook = session.levels.read(
            'levels\\single\\l10_1\\scripts\\tg_exit_gm.scr'
        ).decode('cp1251', 'replace')
        self.assertIn('RS_GlobalMap()', hook)
        self.assertNotIn('RS_GlobalMap(', hook.replace('RS_GlobalMap()', ''))
        colors = session.scripts.read(
            r'scripts\globalmap\gm_colors.ini').decode('cp1251', 'replace')
        self.assertIn('loc 27 182 142 "L14_1" 554 1007', colors)

        out_dir = os.path.join(ROOT, 'runs', 'iteration2229-c347-r2')
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, 'c347-r2-cli.log'), 'w',
                  encoding='utf-8', newline='') as stream:
            stream.write(output)
        with open(os.path.join(out_dir, 'c347-r2-gm.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({
                'paid': {'path': paid_path,
                         'sha256': hashlib.sha256(paid_bytes).hexdigest()},
                'commands': commands,
                'handoffs': ['L10_2_1_e_L10_2',
                             'L10_2_e_L10_2_1',
                             'L10_1_e_L10_2'],
                'gm_refusal': ("expected one packaged outgoing exit script "
                               "tg_exit_GM.scr from l10_1, found 0"),
                'l10_1_loadarea_targets': [
                    exit.target_level for exit in l10_1_loadarea],
                'l10_1_globalmap': ['tg_exit_GM.scr'],
                'trigger': {'representative_point':
                            domain['representative_point'],
                            'active_pixels': domain['active_pixels'],
                            'resource': domain['resource']},
                'vega_entry': {'level': 'l14_1', 'name': entry.name,
                               'x': entry.x, 'y': entry.y},
                'vega_map_record': 'loc 27 182 142 "L14_1" 554 1007',
                'hook': 'OnHover result = RS_GlobalMap();',
                'missing': ('no destination argument, no recovered map '
                            'selection/availability consumer, no loadarea '
                            'edge l10_1->L14_1'),
            }, stream, ensure_ascii=False, sort_keys=True, indent=2)
            stream.write('\n')


    def test_l10_2_1_l21_2_edge_and_inactive_control(self):
        paid_path = ('runs/c255-acq-20261121T000948Z-13404-338000/'
                     'c342-shots/c342-paid2.journey')
        with open(paid_path, 'rb') as stream:
            paid_bytes = stream.read()
        self.assertEqual(
            hashlib.sha256(paid_bytes).hexdigest(),
            '81e689c3ec07cbd5dcaf9615ede0c13ee38d1e2a1d055ec8dd483ba2cb47192d')

        edges, _ = load_exits(placed_terminal.PlacedTerminalSession(
            'l10_1', (210, 125)).levels)
        forward = [edge for edge in exits_from('l10_2_1', edges)
                   if edge.target_level.casefold() == 'l21_2'
                   and edge.script_name == 'tg_exit_L21_2.scr']
        self.assertEqual(len(forward), 1)
        entry = destination_entry_point(
            placed_terminal.PlacedTerminalSession(
                'l10_1', (210, 125)).levels, forward[0])
        self.assertEqual(
            (entry.name, entry.x, entry.y, entry.direction),
            ('L21_2_e_L10_2_1', 325, 322, 0))
        self.assertTrue(placed_terminal.walk_target_supported(
            'l10_2_1', 'tg_exit_L21_2.scr', 'l21_2'))
        self.assertFalse(placed_terminal.walk_target_supported(
            'l10_2', 'tg_exit_L21_2.scr', 'l21_2'))
        self.assertFalse(placed_terminal.walk_target_supported(
            'l10_2_1', 'tg_exit_L10_2.scr', 'l21_2'))

        session = placed_terminal.PlacedTerminalSession('l10_1', (210, 125))
        session.walk_enable()
        session.walk_load_cave_returned_commander_position(paid_path)
        session.walk_travel('l10_2', 'tg_exit_L10_2.scr')
        session.walk_travel('l10_2_1', 'tg_exit_L10_2_1.scr')
        domain = native_trigger_domain(
            session.levels, 'l10_2_1', 'tg_exit_L21_2.scr')
        self.assertEqual(domain['rectangle'], [393, 1642, 100, 160])
        self.assertEqual(domain['active_pixels'], 5832)
        active = tuple(domain['active_points'][0])
        self.assertEqual(session.exit_point(
            'tg_exit_L21_2.scr', *active)['status'], 'hit')
        inactive = (450, 1700)
        inactive_status = session.exit_point(
            'tg_exit_L21_2.scr', *inactive)['status']
        self.assertNotEqual(inactive_status, 'hit')

        before = {
            'level': session.level, 'entry': dict(session.entry_point),
            'scene': session.walk_scene, 'walker': session.walker,
            'xy': [session.walker.x, session.walker.y],
            'committed': dict(session.committed),
            'owner': sorted([row['reference'], row['amount']]
                            for row in session._inventory_rows()),
            'ledger': {person: dict(rows)
                       for person, rows in session.script_owners.items()},
        }
        with self.assertRaises(placed_terminal.PlacedSessionRefused):
            session.walk_exit_select(
                'tg_exit_L21_2.scr', *inactive, io.StringIO())
        self.assertEqual(session.level, before['level'])
        self.assertEqual(session.entry_point, before['entry'])
        self.assertIs(session.walk_scene, before['scene'])
        self.assertIs(session.walker, before['walker'])
        self.assertEqual([session.walker.x, session.walker.y], before['xy'])
        self.assertEqual(dict(session.committed), before['committed'])
        self.assertEqual(sorted([row['reference'], row['amount']]
                                for row in session._inventory_rows()),
                         before['owner'])
        self.assertEqual({person: dict(rows)
                          for person, rows in session.script_owners.items()},
                         before['ledger'])

        real_init = Player.__init__

        def fail_cave(player_self, *args, **kwargs):
            real_init(player_self, *args, **kwargs)
            if player_self.scene.name.casefold() == 'l21_2':
                Player.__init__ = real_init
                raise OSError('injected C348 cave destination failure')

        with mock.patch.object(Player, '__init__', fail_cave):
            with self.assertRaisesRegex(OSError,
                                        'injected C348 cave destination'):
                session.walk_exit_select(
                    'tg_exit_L21_2.scr', *active, io.StringIO())
        self.assertEqual(session.level, before['level'])
        self.assertEqual(session.entry_point, before['entry'])
        self.assertIs(session.walk_scene, before['scene'])
        self.assertIs(session.walker, before['walker'])
        self.assertEqual([session.walker.x, session.walker.y], before['xy'])
        self.assertIsNone(session.view)

        result = session.walk_exit_select(
            'tg_exit_L21_2.scr', *active, io.StringIO())
        self.assertEqual(result['name'], 'L21_2_e_L10_2_1')
        self.assertEqual(session.level, 'l21_2')
        self.assertEqual(session.walk_scene.name, 'l21_2')
        self.assertEqual([session.walker.x, session.walker.y], [3906, 2902])
        self.assertFalse(session.walker.blocked(
            session.walker.x, session.walker.y))
        before_step = (session.walker.x, session.walker.y)
        session.walk_step(0, 1)
        self.assertEqual((session.walker.x, session.walker.y),
                         (before_step[0], before_step[1] + 9))
        self.assertEqual(dict(session.committed), before['committed'])
        with open(paid_path, 'rb') as stream:
            self.assertEqual(stream.read(), paid_bytes)

        out_dir = os.path.join(ROOT, 'runs', 'iteration2234-c348')
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, 'edge-control.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({
                'paid': {'path': paid_path,
                         'sha256': hashlib.sha256(paid_bytes).hexdigest()},
                'edge': {'source': 'l10_2_1',
                         'script': 'tg_exit_L21_2.scr',
                         'target': 'l21_2',
                         'entry': {'name': entry.name, 'x': entry.x,
                                   'y': entry.y, 'direction': entry.direction}},
                'domain': {'rectangle': domain['rectangle'],
                           'active_pixels': domain['active_pixels'],
                           'active_point': list(active),
                           'inactive_point': list(inactive),
                           'inactive_status': inactive_status},
                'prep_refusal': {
                    'error': 'injected C348 cave destination failure',
                    'retry': 'same active point after callable restore'},
                'arrival': {'level': result['target_level'],
                            'entry': result['name'],
                            'start_xy': [3906, 2902],
                            'legal_step_xy': [3906, 2911]},
                'preserved': {'committed': before['committed'],
                              'owner': before['owner'],
                              'ledger': before['ledger']},
            }, stream, ensure_ascii=False, sort_keys=True, indent=2)
            stream.write('\n')

    def test_palace_cave_capital_return_cli(self):
        import subprocess

        paid_path = ('runs/c255-acq-20261121T000948Z-13404-338000/'
                     'c342-shots/c342-paid2.journey')
        with open(paid_path, 'rb') as stream:
            paid_bytes = stream.read()
        self.assertEqual(
            hashlib.sha256(paid_bytes).hexdigest(),
            '81e689c3ec07cbd5dcaf9615ede0c13ee38d1e2a1d055ec8dd483ba2cb47192d')

        session = placed_terminal.PlacedTerminalSession('l10_1', (210, 125))
        session.walk_enable()
        session.walk_load_cave_returned_commander_position(paid_path)
        session.walk_travel('l10_2', 'tg_exit_L10_2.scr')
        session.walk_travel('l10_2_1', 'tg_exit_L10_2_1.scr')
        cave_point = tuple(native_trigger_domain(
            session.levels, 'l10_2_1', 'tg_exit_L21_2.scr')['active_points'][0])
        l10_5_point = tuple(native_trigger_domain(
            session.levels, 'l21_2', 'tg_exit_L10_5.scr')['active_points'][0])
        l10_1_point = tuple(native_trigger_domain(
            session.levels, 'l10_5', 'tg_exit_L10_1.scr')['active_points'][0])
        commands = [
            'travel l10_2 tg_exit_L10_2.scr',
            'exit-select tg_exit_L10_2_1.scr 426 472',
            'go L10_2_1.P251_King', 'open',
            'choose 1', 'choose 1', 'choose 2', 'choose 1',
            'choose 1', 'choose 2', 'choose 1', 'choose 1', 'inspect',
            'exit-select tg_exit_L21_2.scr %d %d' % cave_point,
            'inspect', 'walk 0 1 1', 'inspect',
            'exit-select tg_exit_L10_5.scr %d %d' % l10_5_point,
            'exit-select tg_exit_L10_1.scr %d %d' % l10_1_point,
            'inspect',
            'travel l10_2 tg_exit_L10_2.scr',
            'exit-select tg_exit_L10_2_1.scr 426 472',
            'go L10_2_1.P251_King', 'open', 'inspect',
            'choose 1', 'choose 1', 'inspect',
            'open', 'inspect', 'quit',
        ]
        run = subprocess.run(
            [sys.executable, '-m', 'replay.placed_terminal', '--walk',
             '--resume-checkpoint', paid_path],
            cwd=ROOT, input='\n'.join(commands) + '\n',
            capture_output=True, text=True, timeout=300)
        self.assertEqual(run.returncode, 0, run.stderr)
        output = run.stdout
        self.assertNotIn('Refused:', output)
        for line in (
                'Exit handoff: L21_2 entry=L21_2_e_L10_2_1 x=325 y=322 direction=0',
                'Walker: x=3906 y=2911 cell=325,323 blocked=False',
                'Exit handoff: L10_5 entry=L10_5_e_L21_2 x=42 y=48 direction=4',
                'Exit handoff: L10_1 entry=L10_1_e_L10_5 x=14 y=142 direction=6',
                'Page 13482 (L10_2_1.P251_King)',
                'Page 9015 (L10_2_1.P251_King)',
                'Page 13503 (L10_2_1.P251_King)',
                'Choice 1 -> reply 13504.',
                'Page 13506 (L10_2_1.P251_King)',
                'Choice 1 -> reply 13507.',
                'Closed the conversation; committed '
                'L11_Turbern_King_povtor=2.',
                'Page 13510 (L10_2_1.P251_King)'):
            self.assertIn(line, output)

        inspected = []
        for line in output.splitlines():
            marker = '{"identity"'
            if marker in line:
                inspected.append(json.loads(line[line.index(marker):]))
        self.assertEqual(len(inspected), 7)
        self.assertEqual([state['identity']['level'] for state in inspected],
                         ['l10_2_1', 'l21_2', 'l21_2', 'l10_1',
                          'l10_2_1', 'l10_2_1', 'l10_2_1'])
        earned = inspected[0]['committed_overrides']
        self.assertEqual(earned, {
            'L12_Colonel_povtor': 2.0,
            'L13_female1_povtor': 1.0,
            'L06_MarvCapital_s1_GetAmulet': 41.0})
        for state in inspected[1:5]:
            self.assertEqual(state['committed_overrides'], earned)
        final_closed, reopened = inspected[5], inspected[6]
        self.assertEqual(final_closed['committed_overrides'], {
            'L12_Colonel_povtor': 2.0,
            'L13_female1_povtor': 1.0,
            'L06_MarvCapital_s1_GetAmulet': 41.0,
            'L11_Turbern_King_povtor': 2.0})
        self.assertEqual(final_closed['quest_requests'], [
            {'command_id': 0x07000001, 'reference': 'never',
             'stage_reference': 'never_8'},
            {'command_id': 0x07000003, 'reference': 'never',
             'stage_reference': 'never_7'}])
        self.assertEqual(reopened['page'], 13510)
        self.assertEqual(reopened['replies'], [13508, 12873])
        self.assertEqual(reopened['quest_requests'],
                         final_closed['quest_requests'])
        self.assertEqual(final_closed['script_owners'], {
            'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5}})
        self.assertEqual(
            sorted((item['item_reference'], item['amount'])
                   for item in final_closed['current_owner']['items']),
            [(532, 1), (812, 995)])
        with open(paid_path, 'rb') as stream:
            self.assertEqual(stream.read(), paid_bytes)


        out_dir = os.path.join(ROOT, 'runs', 'iteration2234-c348')
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, 'c348-cli.log'), 'w',
                  encoding='utf-8', newline='') as stream:
            stream.write(output)
        with open(os.path.join(out_dir, 'c348-route.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({
                'paid': {'path': paid_path,
                         'sha256': hashlib.sha256(paid_bytes).hexdigest()},
                'commands': commands,
                'handoffs': ['L10_2_1_e_L10_2', 'L21_2_e_L10_2_1',
                             'L10_5_e_L21_2', 'L10_1_e_L10_5'],
                'levels': [state['identity']['level'] for state in inspected],
                'earned': earned,
                'closed': final_closed['committed_overrides'],
                'closed_requests': final_closed['quest_requests'],
                'reopened': {'page': reopened['page'],
                             'replies': reopened['replies']},
                'owner': sorted(
                    (item['item_reference'], item['amount'])
                    for item in final_closed['current_owner']['items']),
                'ledger': final_closed['script_owners'],
            }, stream, ensure_ascii=False, sort_keys=True, indent=2)
            stream.write('\n')
    def test_palace_live_mask_exit_go_fault_retry_and_return(self):
        """C367: earned palace walk reaches a live cave mask, refuses once, retries."""
        paid_path = ('runs/c255-acq-20261121T000948Z-13404-338000/'
                     'c342-shots/c342-paid2.journey')
        with open(paid_path, 'rb') as stream:
            paid_bytes = stream.read()
        self.assertEqual(
            hashlib.sha256(paid_bytes).hexdigest(),
            '81e689c3ec07cbd5dcaf9615ede0c13ee38d1e2a1d055ec8dd483ba2cb47192d')

        session = placed_terminal.PlacedTerminalSession('l10_1', (210, 125))
        session.walk_enable()
        session.walk_load_cave_returned_commander_position(paid_path)
        setup = io.StringIO()
        session.run(stdin=io.StringIO(
            'travel l10_2 tg_exit_L10_2.scr\n'
            'exit-select tg_exit_L10_2_1.scr 426 472\n'
            'go L10_2_1.P251_King\nopen\n'
            'choose 1\nchoose 1\nchoose 2\nchoose 1\n'
            'choose 1\nchoose 2\nchoose 1\nchoose 1\n'), stdout=setup)

        def snapshot():
            buf = io.StringIO()
            session.print_inspect(buf)
            return json.loads(buf.getvalue())

        before = snapshot()
        self.assertEqual(session.level, 'l10_2_1')
        self.assertIsNone(session.view)
        original = travel.native_trigger_point
        calls = []

        def flaky(*args, **kwargs):
            calls.append(args)
            if len(calls) == 1:
                raise OSError('injected palace arrival mask read failure')
            return original(*args, **kwargs)

        with mock.patch.object(travel, 'native_trigger_point', flaky):
            with self.assertRaises(
                    placed_terminal.PlacedSessionWalkedRefused) as refused:
                session.walk_exit_go('tg_exit_L21_2.scr', io.StringIO())
        self.assertIn('mask read failed after', str(refused.exception))
        stopped = snapshot()
        self.assertEqual(session.level, 'l10_2_1')
        self.assertEqual((session.walker.x, session.walker.y), (414, 1651))
        self.assertIsNone(session.view)
        self.assertEqual(stopped['current_owner'], before['current_owner'])
        self.assertEqual(stopped['quest_requests'], before['quest_requests'])

        retry_out = io.StringIO()
        entry = session.walk_exit_go('tg_exit_L21_2.scr', retry_out)
        self.assertEqual(entry['name'], 'L21_2_e_L10_2_1')
        self.assertEqual((entry['x'], entry['y'], entry['direction']),
                         (325, 322, 0))
        self.assertEqual(len(calls), 1)
        self.assertIn('steps=0 ', retry_out.getvalue())
        self.assertEqual(session.level, 'l21_2')
        self.assertEqual((session.walker.x, session.walker.y), (3906, 2902))

        l10_5_point = tuple(native_trigger_domain(
            session.levels, 'l21_2', 'tg_exit_L10_5.scr')['active_points'][0])
        l10_1_point = tuple(native_trigger_domain(
            session.levels, 'l10_5', 'tg_exit_L10_1.scr')['active_points'][0])
        return_out = io.StringIO()
        session.run(stdin=io.StringIO(
            'exit-select tg_exit_L10_5.scr %d %d\n' % l10_5_point
            + 'exit-select tg_exit_L10_1.scr %d %d\n' % l10_1_point
            + 'travel l10_2 tg_exit_L10_2.scr\n'
            'exit-select tg_exit_L10_2_1.scr 426 472\n'
            'go L10_2_1.P251_King\nopen\n'
            'choose 1\nchoose 1\ninspect\nopen\ninspect\nquit\n'),
            stdout=return_out)
        output = return_out.getvalue()
        self.assertNotIn('Refused:', output)
        self.assertIn('Choice 1 -> reply 13507.', output)
        self.assertIn('Page 13510 (L10_2_1.P251_King)', output)
        final = [json.loads(line[line.index('{"identity"'):])
                 for line in output.splitlines() if '{"identity"' in line][-1]
        self.assertEqual(final['page'], 13510)
        self.assertEqual(final['committed_overrides']['L11_Turbern_King_povtor'],
                         2.0)
        self.assertEqual(final['committed_overrides']['L06_MarvCapital_s1_GetAmulet'],
                         41.0)
        self.assertEqual(final['quest_requests'], before['quest_requests'])
        self.assertEqual(final['script_owners'], before['script_owners'])
        self.assertEqual(
            sorted((item['item_reference'], item['amount'])
                   for item in final['current_owner']['items']),
            [(532, 1), (812, 995)])
        with open(paid_path, 'rb') as stream:
            self.assertEqual(stream.read(), paid_bytes)

    def test_palace_live_mask_exit_go_cli_with_return(self):
        """C367: the ordinary walking line consumer accepts the live mask edge."""
        import subprocess

        paid_path = ('runs/c255-acq-20261121T000948Z-13404-338000/'
                     'c342-shots/c342-paid2.journey')
        levels = placed_terminal.PlacedTerminalSession(
            'l10_1', (210, 125)).levels
        l10_5_point = tuple(native_trigger_domain(
            levels, 'l21_2', 'tg_exit_L10_5.scr')['active_points'][0])
        l10_1_point = tuple(native_trigger_domain(
            levels, 'l10_5', 'tg_exit_L10_1.scr')['active_points'][0])
        commands = [
            'travel l10_2 tg_exit_L10_2.scr',
            'exit-select tg_exit_L10_2_1.scr 426 472',
            'go L10_2_1.P251_King', 'open',
            'choose 1', 'choose 1', 'choose 2', 'choose 1',
            'choose 1', 'choose 2', 'choose 1', 'choose 1',
            'exit-go tg_exit_L21_2.scr',
            'exit-select tg_exit_L10_5.scr %d %d' % l10_5_point,
            'exit-select tg_exit_L10_1.scr %d %d' % l10_1_point,
            'travel l10_2 tg_exit_L10_2.scr',
            'exit-select tg_exit_L10_2_1.scr 426 472',
            'go L10_2_1.P251_King', 'open',
            'choose 1', 'choose 1', 'inspect',
            'open', 'inspect', 'quit',
        ]
        run = subprocess.run(
            [sys.executable, '-m', 'replay.placed_terminal', '--walk',
             '--resume-checkpoint', paid_path],
            cwd=ROOT, input='\n'.join(commands) + '\n',
            capture_output=True, text=True, timeout=300)
        self.assertEqual(run.returncode, 0, run.stderr)
        output = run.stdout
        self.assertNotIn('Refused:', output)
        self.assertIn(
            'Exit goal reached: script=tg_exit_L21_2.scr stored=[393, 1642] '
            'cell=[33, 182] endpoint=414,1651 steps=521 mask=hit', output)  # native 8-dir
        self.assertIn(
            'Exit handoff: L21_2 entry=L21_2_e_L10_2_1 x=325 y=322 direction=0',
            output)
        self.assertIn('Choice 1 -> reply 13507.', output)
        self.assertIn('Page 13510 (L10_2_1.P251_King)', output)
        states = [json.loads(line[line.index('{"identity"'):])
                  for line in output.splitlines() if '{"identity"' in line]
        self.assertEqual(len(states), 2)
        final = states[-1]
        self.assertEqual(final['page'], 13510)
        self.assertEqual(final['committed_overrides']['L06_MarvCapital_s1_GetAmulet'],
                         41.0)
        self.assertEqual(final['committed_overrides']['L11_Turbern_King_povtor'],
                         2.0)
        self.assertEqual(
            sorted((item['item_reference'], item['amount'])
                   for item in final['current_owner']['items']),
            [(532, 1), (812, 995)])
        self.assertEqual(final['quest_requests'], [
            {'command_id': 0x07000001, 'reference': 'never',
             'stage_reference': 'never_8'},
            {'command_id': 0x07000003, 'reference': 'never',
             'stage_reference': 'never_7'}])
        self.assertEqual(final['script_owners'], {
            'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5}})

    def test_c368_continuous_live_exit_go_to_commander_cli(self):
        """C368: the earned cave visit walks out through both live masks."""
        import subprocess

        paid_path = ('runs/c255-acq-20261121T000948Z-13404-338000/'
                     'c342-shots/c342-paid2.journey')
        commands = [
            'travel l10_2 tg_exit_L10_2.scr',
            'exit-select tg_exit_L10_2_1.scr 426 472',
            'go L10_2_1.P251_King', 'open',
            'choose 1', 'choose 1', 'choose 2', 'choose 1',
            'choose 1', 'choose 2', 'choose 1', 'choose 1',
            'exit-go tg_exit_L21_2.scr',
            'exit-go tg_exit_L10_5.scr',
            'exit-go tg_exit_L10_1.scr',
            'go L10.P540_Turbernian_Commander', 'open',
            'choose 2', 'inspect', 'quit',
        ]
        run = subprocess.run(
            [sys.executable, '-m', 'replay.placed_terminal', '--walk',
             '--resume-checkpoint', paid_path],
            cwd=ROOT, input='\n'.join(commands) + '\n',
            capture_output=True, text=True, timeout=300)
        self.assertEqual(run.returncode, 0, run.stderr)
        output = run.stdout
        self.assertNotIn('Refused:', output)
        for line in (
                'endpoint=414,1651 steps=521 mask=hit',  # native 8-dir
                'Exit handoff: L21_2 entry=L21_2_e_L10_2_1 x=325 y=322 direction=0',
                'endpoint=1122,3136 steps=607 mask=hit',  # native 8-dir
                'Exit handoff: L10_5 entry=L10_5_e_L21_2 x=42 y=48 direction=4',
                'endpoint=1134,1183 steps=117 mask=hit',  # native 8-dir
                'Exit handoff: L10_1 entry=L10_1_e_L10_5 x=14 y=142 direction=6',
                'Page 7649 (L10.P540_Turbernian_Commander)',
                'Choice 2 -> reply 7651.'):
            self.assertIn(line, output)
        states = [json.loads(line[line.index('{"identity"'):])
                  for line in output.splitlines() if '{"identity"' in line]
        self.assertEqual(len(states), 1)
        final = states[0]
        handoffs = [line for line in output.splitlines()
                    if 'Exit handoff:' in line]
        self.assertEqual(len(handoffs), 4)
        self.assertIsNone(final['page'])
        self.assertEqual(final['last_reply'], 7651)
        committed = final['committed_overrides']
        self.assertEqual(committed['L12_Colonel_povtor'], 1.0)
        self.assertEqual(committed['L13_female1_povtor'], 1.0)
        self.assertEqual(committed['L06_MarvCapital_s1_GetAmulet'], 41.0)
        self.assertEqual(final['quest_requests'], [
            {'command_id': 0x07000001, 'reference': 'never',
             'stage_reference': 'never_8'},
            {'command_id': 0x07000003, 'reference': 'never',
             'stage_reference': 'never_7'}])
        self.assertEqual(final['script_owners'], {
            'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5}})
        self.assertEqual(
            sorted((item['item_reference'], item['amount'])
                   for item in final['current_owner']['items']),
            [(532, 1), (812, 995)])
        with open(paid_path, 'rb') as stream:
            self.assertEqual(
                hashlib.sha256(stream.read()).hexdigest(),
                '81e689c3ec07cbd5dcaf9615ede0c13ee38d1e2a1d055ec8dd483ba2cb47192d')

    def test_c368_road_live_mask_fault_retry_and_commander(self):
        """C368: road-to-capital arrival refusal retains the walked position."""
        paid_path = ('runs/c255-acq-20261121T000948Z-13404-338000/'
                     'c342-shots/c342-paid2.journey')
        session = placed_terminal.PlacedTerminalSession(
            'l10_1', (210, 125))
        session.walk_enable()
        session.walk_load_cave_returned_commander_position(paid_path)
        session.run(stdin=io.StringIO(
            'travel l10_2 tg_exit_L10_2.scr\n'
            'exit-select tg_exit_L10_2_1.scr 426 472\n'
            'go L10_2_1.P251_King\nopen\n'
            'choose 1\nchoose 1\nchoose 2\nchoose 1\n'
            'choose 1\nchoose 2\nchoose 1\nchoose 1\n'
            'exit-go tg_exit_L21_2.scr\n'
            'exit-go tg_exit_L10_5.scr\n'), stdout=io.StringIO())

        def snapshot():
            buf = io.StringIO()
            session.print_inspect(buf)
            return json.loads(buf.getvalue())

        before = snapshot()
        self.assertEqual(session.level, 'l10_5')
        original = travel.native_trigger_point
        with mock.patch.object(travel, 'native_trigger_point',
                               mock.Mock(side_effect=OSError('road fault'))):
            with self.assertRaises(
                    placed_terminal.PlacedSessionWalkedRefused) as refused:
                session.walk_exit_go('tg_exit_L10_1.scr', io.StringIO())
        self.assertIn('mask read failed after 117 steps', str(refused.exception))  # native 8-dir
        stopped = snapshot()
        self.assertEqual(session.level, 'l10_5')
        self.assertEqual((session.walker.x, session.walker.y), (1134, 1183))
        self.assertIsNone(session.view)
        self.assertEqual(stopped['current_owner'], before['current_owner'])
        self.assertEqual(stopped['quest_requests'], before['quest_requests'])

        retry_out = io.StringIO()
        entry = session.walk_exit_go('tg_exit_L10_1.scr', retry_out)
        self.assertEqual(entry['name'], 'L10_1_e_L10_5')
        self.assertEqual((entry['x'], entry['y'], entry['direction']),
                         (14, 142, 6))
        self.assertIn('steps=0 ', retry_out.getvalue())
        self.assertIn('mask=hit', retry_out.getvalue())
        out = io.StringIO()
        session.run(stdin=io.StringIO(
            'go L10.P540_Turbernian_Commander\nopen\nchoose 2\ninspect\nquit\n'),
            stdout=out)
        self.assertNotIn('Refused:', out.getvalue())
        self.assertIn('Choice 2 -> reply 7651.', out.getvalue())
        final = [json.loads(line[line.index('{"identity"'):])
                 for line in out.getvalue().splitlines()
                 if '{"identity"' in line][-1]
        self.assertEqual(final['committed_overrides']['L12_Colonel_povtor'], 1.0)
        self.assertEqual(final['quest_requests'], before['quest_requests'])
        self.assertEqual(final['script_owners'], before['script_owners'])


    def _write_palace_cave(self, saved_path):
        import subprocess

        paid_path = ('runs/c255-acq-20261121T000948Z-13404-338000/'
                     'c342-shots/c342-paid2.journey')
        setup = [
            'travel l10_2 tg_exit_L10_2.scr',
            'exit-select tg_exit_L10_2_1.scr 426 472',
            'go L10_2_1.P251_King', 'open',
            'choose 1', 'choose 1', 'choose 2', 'choose 1',
            'choose 1', 'choose 2', 'choose 1', 'choose 1',
            'exit-select tg_exit_L21_2.scr 417 1644',
            'walk 0 1 1', 'save ' + saved_path, 'quit',
        ]
        run = subprocess.run(
            [sys.executable, '-m', 'replay.placed_terminal', '--walk',
             '--resume-checkpoint', paid_path], cwd=ROOT,
            input='\n'.join(setup) + '\n', capture_output=True, text=True, timeout=300)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertNotIn('Refused:', run.stdout)
        self.assertIn('Saved %d bytes to %s' % (os.path.getsize(saved_path), saved_path),
                      run.stdout)
        return run

    def _c353_input(self):
        import tempfile

        folder = tempfile.mkdtemp(dir=os.path.join(ROOT, 'runs'))
        path = os.path.join(folder, 'c353-palace-cave.journey')
        self._write_palace_cave(path)
        with open(path, 'rb') as stream:
            payload = stream.read()
        document = json.loads(payload)
        self.assertEqual(document['schema'], 23)
        self.assertEqual(document['resource_sha256'][r'Saves\slot1.sav'],
                         'a52e2e801870c332ad8eb397e4138a15345a644d9e168846db0c4de2bc4a528c')
        return path, payload

    def test_palace_cave_checkpoint_cli(self):
        import subprocess

        paid_path = ('runs/c255-acq-20261121T000948Z-13404-338000/'
                     'c342-shots/c342-paid2.journey')
        with open(paid_path, 'rb') as stream:
            paid_bytes = stream.read()
        self.assertEqual(
            hashlib.sha256(paid_bytes).hexdigest(),
            '81e689c3ec07cbd5dcaf9615ede0c13ee38d1e2a1d055ec8dd483ba2cb47192d')
        out_dir = os.path.join(ROOT, 'runs', 'iteration2235-c349')
        os.makedirs(out_dir, exist_ok=True)
        saved_path = os.path.join(out_dir, 'c349-palace-cave.journey')
        wrong_entry = os.path.join(out_dir, 'c349-wrong-entry.journey')
        reordered = os.path.join(out_dir, 'c349-reordered.journey')
        for path in (saved_path, wrong_entry, reordered):
            if os.path.exists(path):
                os.remove(path)

        def identities(output):
            rows = []
            for line in output.splitlines():
                marker = '{"identity"'
                if marker in line:
                    rows.append(json.loads(line[line.index(marker):]))
            return rows

        def run(commands, paid=True):
            argv = [sys.executable, '-m', 'replay.placed_terminal', '--walk']
            if paid:
                argv.extend(['--resume-checkpoint', paid_path])
            return subprocess.run(
                argv, cwd=ROOT, input='\n'.join(commands) + '\n',
                capture_output=True, text=True, timeout=300)

        setup_run = self._write_palace_cave(saved_path)
        with open(saved_path, 'rb') as stream:
            saved_bytes = stream.read()
        saved_sha = hashlib.sha256(saved_bytes).hexdigest()
        document = json.loads(saved_bytes)
        self.assertEqual(document['schema'], 23)
        self.assertEqual(document['profile'],
                         'calculated-placed-palace-cave-request-walk-closed-progress-v1')
        self.assertEqual(document['walker']['x'], 3906)
        self.assertEqual(document['walker']['y'], 2911)

        wrong = json.loads(saved_bytes)
        wrong['identity']['entry_point']['name'] = 'L21_2_e_L10_5'
        with open(wrong_entry, 'w', encoding='utf-8') as stream:
            json.dump(wrong, stream, sort_keys=True, ensure_ascii=False)
        bad = json.loads(saved_bytes)
        bad['requests'] = list(reversed(bad['requests']))
        with open(reordered, 'w', encoding='utf-8') as stream:
            json.dump(bad, stream, sort_keys=True, ensure_ascii=False)
        with open(wrong_entry, 'rb') as stream:
            wrong_sha = hashlib.sha256(stream.read()).hexdigest()
        with open(reordered, 'rb') as stream:
            reordered_sha = hashlib.sha256(stream.read()).hexdigest()

        commands = [
            'travel l10_2 tg_exit_L10_2.scr',
            'exit-select tg_exit_L10_2_1.scr 426 472',
            'go L10_2_1.P251_King', 'open',
            'choose 1', 'choose 1', 'choose 2', 'choose 1',
            'choose 1', 'choose 2', 'choose 1', 'choose 1',
            'exit-select tg_exit_L21_2.scr 417 1644',
            'walk 0 1 1', 'save ' + saved_path, 'inspect',
            'walk 0 -1 1', 'inspect',
            'load ' + wrong_entry, 'inspect',
            'load ' + reordered, 'inspect',
            'load ' + saved_path, 'inspect',
            'exit-select tg_exit_L10_5.scr 1125 3128',
            'exit-select tg_exit_L10_1.scr 1138 1179', 'inspect',
            'travel l10_2 tg_exit_L10_2.scr',
            'exit-select tg_exit_L10_2_1.scr 426 472',
            'go L10_2_1.P251_King', 'open', 'inspect',
            'choose 1', 'choose 1', 'inspect',
            'open', 'inspect', 'quit',
        ]
        held = run(commands)
        self.assertEqual(held.returncode, 0, held.stderr)
        self.assertIn(
            'Refused: palace cave checkpoint identity is not the reached '
            'cave entry; state unchanged.', held.stdout)
        self.assertIn(
            'Refused: palace cave checkpoint refused: palace cave requests '
            'are not the exact ordered P251 pair; state unchanged.',
            held.stdout)
        states = identities(held.stdout)
        self.assertEqual(len(states), 9)
        exact = {
            'L06_MarvCapital_s1_GetAmulet': 41.0,
            'L12_Colonel_povtor': 2.0,
            'L13_female1_povtor': 1.0,
        }
        requests = [
            {'command_id': 0x07000001, 'reference': 'never',
             'stage_reference': 'never_8'},
            {'command_id': 0x07000003, 'reference': 'never',
             'stage_reference': 'never_7'},
        ]
        for state in states[:5]:
            self.assertEqual(state['committed_overrides'], exact)
            self.assertEqual(state['quest_requests'], requests)
        self.assertEqual([states[0]['walker']['x'],
                          states[0]['walker']['y']], [3906, 2911])
        self.assertEqual([states[1]['walker']['x'],
                          states[1]['walker']['y']], [3906, 2902])
        self.assertEqual([states[2]['walker']['x'],
                          states[2]['walker']['y']], [3906, 2902])
        self.assertEqual([states[3]['walker']['x'],
                          states[3]['walker']['y']], [3906, 2902])
        self.assertEqual([states[4]['walker']['x'],
                          states[4]['walker']['y']], [3906, 2911])
        self.assertEqual(states[5]['identity']['level'], 'l10_1')
        self.assertEqual(states[5]['committed_overrides'], exact)
        self.assertEqual(states[6]['page'], 13503)
        self.assertEqual(states[6]['committed_overrides'], exact)
        closed, reopened = states[7], states[8]
        self.assertEqual(closed['committed_overrides'], dict(
            exact, L11_Turbern_King_povtor=2.0))
        self.assertEqual(closed['quest_requests'], requests)
        self.assertEqual(reopened['page'], 13510)
        self.assertEqual(reopened['committed_overrides'],
                         closed['committed_overrides'])
        self.assertEqual(reopened['replies'], [13508, 12873])
        self.assertEqual(
            sorted((row['item_reference'], row['amount'])
                   for row in closed['current_owner']['items']),
            [(532, 1), (812, 995)])
        self.assertEqual(closed['script_owners'], {
            'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5}})
        with open(saved_path, 'rb') as stream:
            self.assertEqual(hashlib.sha256(stream.read()).hexdigest(),
                             saved_sha)
        with open(paid_path, 'rb') as stream:
            self.assertEqual(stream.read(), paid_bytes)

        # The fresh child must consume the saved document itself.
        fresh = subprocess.run(
            [sys.executable, '-m', 'replay.placed_terminal', '--walk',
             '--resume-checkpoint', saved_path],
            cwd=ROOT,
            input=('\n'.join([
                'checkpoint-info ' + saved_path,
                'inspect',
                'exit-select tg_exit_L10_5.scr 1125 3128',
                'exit-select tg_exit_L10_1.scr 1138 1179',
                'travel l10_2 tg_exit_L10_2.scr',
                'exit-select tg_exit_L10_2_1.scr 426 472',
                'go L10_2_1.P251_King', 'open', 'inspect',
                'choose 1', 'choose 1', 'inspect',
                'open', 'inspect', 'quit']) + '\n'),
            capture_output=True, text=True, timeout=300)
        self.assertEqual(fresh.returncode, 0, fresh.stderr)
        self.assertIn('schema: 23; profile: '
                      'calculated-placed-palace-cave-request-walk-closed-'
                      'progress-v1', fresh.stdout)
        self.assertIn('xy=3906,2911', fresh.stdout)
        self.assertIn('name=RS_StageEnable reference=never '
                      'stage_reference=never_8', fresh.stdout)
        fresh_states = identities(fresh.stdout)
        self.assertEqual(len(fresh_states), 4)
        self.assertEqual([fresh_states[0]['walker']['x'],
                          fresh_states[0]['walker']['y']], [3906, 2911])
        self.assertEqual(fresh_states[0]['committed_overrides'], exact)
        self.assertEqual(fresh_states[0]['quest_requests'], requests)
        self.assertEqual(fresh_states[1]['page'], 13503)
        self.assertEqual(fresh_states[1]['committed_overrides'], exact)
        self.assertEqual(fresh_states[2]['committed_overrides'], dict(
            exact, L11_Turbern_King_povtor=2.0))
        self.assertEqual(fresh_states[2]['quest_requests'], requests)
        self.assertEqual(fresh_states[3]['page'], 13510)
        self.assertEqual(fresh_states[3]['committed_overrides'],
                         fresh_states[2]['committed_overrides'])
        with open(saved_path, 'rb') as stream:
            self.assertEqual(hashlib.sha256(stream.read()).hexdigest(),
                             saved_sha)
        with open(paid_path, 'rb') as stream:
            self.assertEqual(stream.read(), paid_bytes)

        with open(os.path.join(out_dir, 'c349-checkpoint.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({
                'paid': {'path': paid_path,
                         'sha256': hashlib.sha256(paid_bytes).hexdigest()},
                'saved': {'path': saved_path, 'sha256': saved_sha,
                          'bytes': len(saved_bytes), 'schema': 23,
                          'walker': document['walker'],
                          'committed': document['committed'],
                          'requests': document['requests']},
                'wrong_entry': {'path': wrong_entry, 'sha256': wrong_sha,
                                'refusal': 'palace cave checkpoint identity '
                                           'is not the reached cave entry'},
                'reordered': {'path': reordered, 'sha256': reordered_sha,
                              'refusal': 'palace cave requests are not the '
                                         'exact ordered P251 pair'},
                'held': {'levels': [state['identity']['level']
                                    for state in states],
                         'closed': closed['committed_overrides'],
                         'reopened': reopened['page']},
                'fresh': {'levels': [state['identity']['level']
                                     for state in fresh_states],
                          'saved_walker': fresh_states[0]['walker'],
                          'closed': fresh_states[2]['committed_overrides'],
                          'reopened': fresh_states[3]['page']},
            }, stream, ensure_ascii=False, sort_keys=True, indent=2)
            stream.write('\n')
        with open(os.path.join(out_dir, 'c349-cli.log'), 'w',
                  encoding='utf-8', newline='') as stream:
            stream.write(setup_run.stdout)
            stream.write('\n=== held ===\n')
            stream.write(held.stdout)
            stream.write('\n=== fresh ===\n')
            stream.write(fresh.stdout)



    def test_c353_cave_exit_go_active_mask_fault_retry_and_commander(self):
        """C353: active mask arrival, walked refusal, same-child retry, return."""
        paid_path, paid_bytes = self._c353_input()
        session = placed_terminal.PlacedTerminalSession('l21_2', (325, 322))
        session.walk_load_palace_cave_position(paid_path, startup=True)
        before = {
            'committed': dict(session.committed),
            'owner': sorted([row['reference'], row['amount']]
                            for row in session._inventory_rows()),
            'ledger': {person: dict(rows)
                       for person, rows in session.script_owners.items()},
            'requests': [dict(row) for row in session.quest_requests],
        }
        self.assertEqual([session.walker.x, session.walker.y], [3906, 2911])
        # One held line-consumer sequence: the real command moves 250 steps,
        # the arrival mask read fails once, the same command retries at the
        # stopped point with zero steps and hands off, then the wrong current
        # edge refuses before the played return.
        real_point = travel.native_trigger_point
        armed = {'fail': True}

        def fail_mask_once(*args, **kwargs):
            if armed['fail']:
                armed['fail'] = False
                raise OSError('injected C353 arrival mask read')
            return real_point(*args, **kwargs)

        handler_out = io.StringIO()
        handoffs = []
        real_travel = session.walk_travel

        def counted_travel(*args, **kwargs):
            result = real_travel(*args, **kwargs)
            handoffs.append(args)
            return result

        session.walk_travel = counted_travel
        boundary = {}

        class Driver:
            stage = 0

            def readline(self):
                if self.stage == 0:
                    self.stage = 1
                    return 'exit-go tg_exit_L10_5.scr\n'
                if self.stage == 1:
                    boundary['mask'] = {
                        'level': session.level,
                        'xy': [session.walker.x, session.walker.y],
                        'page': session.view,
                        'handoffs': len(handoffs),
                        'committed': dict(session.committed),
                        'owner': sorted([row['reference'], row['amount']]
                                        for row in session._inventory_rows()),
                        'ledger': {person: dict(rows)
                                   for person, rows in
                                   session.script_owners.items()},
                        'requests': [dict(row) for row in
                                     session.quest_requests],
                    }
                    assert boundary['mask']['level'] == 'l21_2'
                    assert boundary['mask']['xy'] == [1122, 3136]
                    assert boundary['mask']['page'] is None
                    assert boundary['mask']['handoffs'] == 0
                    self.stage = 2
                    return 'exit-go tg_exit_L10_5.scr\n'
                if self.stage == 2:
                    boundary['retry'] = {
                        'level': session.level,
                        'xy': [session.walker.x, session.walker.y],
                        'handoffs': len(handoffs),
                    }
                    assert boundary['retry'] == {
                        'level': 'l10_5', 'xy': [510, 436], 'handoffs': 1}
                    self.stage = 3
                    return 'exit-go tg_exit_L10_5.scr\n'
                if self.stage == 3:
                    assert len(handoffs) == 1
                    self.stage = 4
                    return 'exit-select tg_exit_L10_1.scr 1138 1179\n'
                if self.stage == 4:
                    self.stage = 5
                    return 'go L10.P540_Turbernian_Commander\n'
                if self.stage == 5:
                    self.stage = 6
                    return 'open\n'
                if self.stage == 6:
                    self.stage = 7
                    return 'choose 2\n'
                if self.stage == 7:
                    self.stage = 8
                    return 'inspect\n'
                return 'quit\n'

        with mock.patch('travel.native_trigger_point',
                        side_effect=fail_mask_once):
            code = session.run(stdin=Driver(), stdout=handler_out)
        self.assertEqual(code, 0)
        text = handler_out.getvalue()
        refusals = [line for line in text.splitlines() if 'Refused:' in line]
        mask_refusals = [line for line in refusals
                         if 'arrival mask read failed' in line]
        self.assertEqual(len(mask_refusals), 1)
        self.assertIn('at 1122,3136', mask_refusals[0])
        self.assertNotIn('state unchanged', mask_refusals[0])
        self.assertIn('Exit goal reached: script=tg_exit_L10_5.scr', text)
        self.assertIn('steps=0 mask=hit representative=[1125, 3128]', text)
        self.assertIn('Exit handoff: L10_5 entry=L10_5_e_L21_2 x=42 y=48',
                      text)
        self.assertIn('Refused: expected one packaged outgoing exit script '
                      "'tg_exit_L10_5.scr' from l10_5, found 0", text)
        self.assertIn('Page 7649 (L10.P540_Turbernian_Commander)', text)
        self.assertIn('Choice 2 -> reply 7651.', text)
        self.assertEqual(session.level, 'l10_1')
        self.assertEqual(sorted([row['reference'], row['amount']]
                                for row in session._inventory_rows()),
                         before['owner'])
        self.assertEqual({person: dict(rows)
                          for person, rows in session.script_owners.items()},
                         before['ledger'])
        self.assertEqual([dict(row) for row in session.quest_requests],
                         before['requests'])
        self.assertEqual(dict(session.committed),
                         dict(before['committed'],
                              **{'L12_Colonel_povtor': 1.0}))
        self.assertIsNone(session.view)
        self.assertEqual(len(handoffs), 2)  # cave handoff + onward exit-select
        self.assertEqual(boundary['mask']['committed'], before['committed'])
        self.assertEqual(boundary['mask']['owner'], before['owner'])
        self.assertEqual(boundary['mask']['ledger'], before['ledger'])
        self.assertEqual(boundary['mask']['requests'], before['requests'])
        with open(paid_path, 'rb') as stream:
            self.assertEqual(stream.read(), paid_bytes)

        out_dir = os.path.join(ROOT, 'runs', 'iteration2243-c353')
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, 'c353-r2-cli.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({
                'paid': {'path': paid_path,
                         'sha256': hashlib.sha256(paid_bytes).hexdigest()},
                'cave': {'start': [3906, 2911],
                         'endpoint': [1122, 3136],
                         'representative': [1125, 3128],
                         'mask': 'hit',
                         'steps': 250},
                'fault': {'read': 'injected C353 arrival mask read',
                          'walked_xy': [1122, 3136],
                          'unchanged': {'committed': before['committed'],
                                        'owner': before['owner'],
                                        'ledger': before['ledger'],
                                        'requests': before['requests']}},
                'retry': {'steps': 0, 'entry': 'L10_5_e_L21_2',
                          'xy': [510, 436]},
                'boundary': boundary,
                'return': {'entry': 'L10_1_e_L10_5',
                           'commander_page': 7649,
                           'replies': [7650, 7651],
                           'chosen': 7651,
                           'committed': dict(session.committed)},
            }, stream, ensure_ascii=False, sort_keys=True, indent=2)
            stream.write('\n')


    def test_c353_cave_exit_go_destination_fault_retry(self):
        """C353: post-walk destination failure reports the real stopped point."""
        paid_path, paid_bytes = self._c353_input()
        session = placed_terminal.PlacedTerminalSession('l21_2', (325, 322))
        session.walk_load_palace_cave_position(paid_path, startup=True)
        before = {
            'committed': dict(session.committed),
            'owner': sorted([row['reference'], row['amount']]
                            for row in session._inventory_rows()),
            'ledger': {person: dict(rows)
                       for person, rows in session.script_owners.items()},
            'requests': [dict(row) for row in session.quest_requests],
        }
        real_init = scene_render.Player.__init__
        armed = {'fail': True}

        def fail_destination_once(player_self, *args, **kwargs):
            real_init(player_self, *args, **kwargs)
            if (player_self.scene.name.casefold() == 'l10_5'
                    and armed['fail']):
                armed['fail'] = False
                raise OSError('injected C353 destination preparation')

        out = io.StringIO()
        handoffs = []
        real_travel = session.walk_travel

        def counted_travel(*args, **kwargs):
            result = real_travel(*args, **kwargs)
            handoffs.append(args)
            return result

        session.walk_travel = counted_travel
        boundary = {}

        class Driver:
            stage = 0

            def readline(self):
                if self.stage == 0:
                    self.stage = 1
                    return 'exit-go tg_exit_L10_5.scr\n'
                if self.stage == 1:
                    boundary['fault'] = {
                        'level': session.level,
                        'xy': [session.walker.x, session.walker.y],
                        'page': session.view,
                        'handoffs': len(handoffs),
                        'committed': dict(session.committed),
                        'owner': sorted([row['reference'], row['amount']]
                                        for row in session._inventory_rows()),
                        'ledger': {person: dict(rows)
                                   for person, rows in
                                   session.script_owners.items()},
                        'requests': [dict(row) for row in
                                     session.quest_requests],
                    }
                    assert boundary['fault']['level'] == 'l21_2'
                    assert boundary['fault']['xy'] == [1122, 3136]
                    assert boundary['fault']['page'] is None
                    assert boundary['fault']['handoffs'] == 0
                    self.stage = 2
                    return 'exit-go tg_exit_L10_5.scr\n'
                if self.stage == 2:
                    boundary['retry'] = {
                        'level': session.level,
                        'xy': [session.walker.x, session.walker.y],
                        'handoffs': len(handoffs),
                    }
                    assert boundary['retry'] == {
                        'level': 'l10_5', 'xy': [510, 436], 'handoffs': 1}
                    self.stage = 3
                    return 'quit\n'
                return 'quit\n'

        with mock.patch.object(scene_render.Player, '__init__',
                               fail_destination_once):
            code = session.run(stdin=Driver(), stdout=out)
        self.assertEqual(code, 0)
        text = out.getvalue()
        refusals = [line for line in text.splitlines() if 'Refused:' in line]
        destination_refusals = [line for line in refusals
                                if 'destination preparation failed' in line]
        self.assertEqual(len(destination_refusals), 1)
        self.assertIn('at 1122,3136',
                      destination_refusals[0])
        self.assertNotIn('state unchanged', destination_refusals[0])
        self.assertIn('steps=0 mask=hit representative=[1125, 3128]', text)
        self.assertIn('Exit handoff: L10_5 entry=L10_5_e_L21_2 x=42 y=48',
                      text)
        self.assertEqual(session.level, 'l10_5')
        self.assertEqual([session.walker.x, session.walker.y], [510, 436])
        self.assertIsNone(session.view)
        self.assertEqual(len(handoffs), 1)
        self.assertEqual(boundary['fault']['committed'], before['committed'])
        self.assertEqual(boundary['fault']['owner'], before['owner'])
        self.assertEqual(boundary['fault']['ledger'], before['ledger'])
        self.assertEqual(boundary['fault']['requests'], before['requests'])
        self.assertEqual(dict(session.committed), before['committed'])
        self.assertEqual(sorted([row['reference'], row['amount']]
                                for row in session._inventory_rows()),
                         before['owner'])
        self.assertEqual({person: dict(rows)
                          for person, rows in session.script_owners.items()},
                         before['ledger'])
        self.assertEqual([dict(row) for row in session.quest_requests],
                         before['requests'])
        with open(paid_path, 'rb') as stream:
            self.assertEqual(stream.read(), paid_bytes)

        out_dir = os.path.join(ROOT, 'runs', 'iteration2243-c353')
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, 'c353-r2-destination.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({
                'paid': {'path': paid_path,
                         'sha256': hashlib.sha256(paid_bytes).hexdigest()},
                'fault': {'destination': 'injected C353 destination preparation',
                          'walked_xy': [1122, 3136],
                          'steps': 250},
                'retry': {'steps': 0, 'entry': 'L10_5_e_L21_2',
                          'xy': [510, 436]},
                'boundary': boundary,
                'unchanged': before,
            }, stream, ensure_ascii=False, sort_keys=True, indent=2)
            stream.write('\n')


    def test_c353_paid2_cave_exit_go_from_road_side_arrival(self):
        """C353 plan route: paid2 l10_1→l10_5→l21_2, 3 east, cave exit-go."""
        paid_path = ('runs/c255-acq-20261121T000948Z-13404-338000/'
                     'c342-shots/c342-paid2.journey')
        with open(paid_path, 'rb') as stream:
            paid_bytes = stream.read()
        self.assertEqual(
            hashlib.sha256(paid_bytes).hexdigest(),
            '81e689c3ec07cbd5dcaf9615ede0c13ee38d1e2a1d055ec8dd483ba2cb47192d')
        session = placed_terminal.PlacedTerminalSession('l10_1', (210, 125))
        session.walk_enable()
        session.walk_load_cave_returned_commander_position(paid_path)
        before = {
            'committed': dict(session.committed),
            'owner': sorted([row['reference'], row['amount']]
                            for row in session._inventory_rows()),
            'ledger': {person: dict(rows)
                       for person, rows in session.script_owners.items()},
        }
        l105 = tuple(native_trigger_domain(
            session.levels, 'l10_1', 'tg_exit_L10_5.scr')[
                'representative_point'])
        l212 = tuple(native_trigger_domain(
            session.levels, 'l10_5', 'tg_exit_L21_2.scr')[
                'representative_point'])
        session.walk_exit_select('tg_exit_L10_5.scr', *l105, io.StringIO())
        self.assertEqual(session.level, 'l10_5')
        session.walk_exit_select('tg_exit_L21_2.scr', *l212, io.StringIO())
        self.assertEqual(session.level, 'l21_2')
        self.assertEqual([session.walker.x, session.walker.y], [1146, 3046])
        session.walk_run(1, 0, 3)
        self.assertEqual([session.walker.x, session.walker.y], [1182, 3046])
        out = io.StringIO()
        entry = session.walk_exit_go('tg_exit_L10_5.scr', out)
        self.assertEqual(entry['name'], 'L10_5_e_L21_2')
        self.assertEqual(session.level, 'l10_5')
        self.assertEqual([session.walker.x, session.walker.y], [510, 436])
        self.assertIn('endpoint=1122,3136 steps=10 mask=hit', out.getvalue())  # native 8-dir
        self.assertIn('representative=[1125, 3128]', out.getvalue())
        self.assertEqual(dict(session.committed), before['committed'])
        self.assertEqual(sorted([row['reference'], row['amount']]
                                for row in session._inventory_rows()),
                         before['owner'])
        self.assertEqual({person: dict(rows)
                          for person, rows in session.script_owners.items()},
                         before['ledger'])
        with open(paid_path, 'rb') as stream:
            self.assertEqual(stream.read(), paid_bytes)
        out_dir = os.path.join(ROOT, 'runs', 'iteration2242-c353')
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, 'c353-paid2.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({
                'paid': {'path': paid_path,
                         'sha256': hashlib.sha256(paid_bytes).hexdigest()},
                'route': {'l10_1_exit_point': list(l105),
                          'l10_5_exit_point': list(l212),
                          'l21_2_entry_xy': [1146, 3046],
                          'walked_east_xy': [1182, 3046]},
                'cave': {'endpoint': [1122, 3136],
                         'representative': [1125, 3128],
                         'steps': 12, 'mask': 'hit'},
                'handoff': {'entry': entry['name'], 'xy': [510, 436]},
            }, stream, ensure_ascii=False, sort_keys=True, indent=2)
            stream.write('\n')


if __name__ == '__main__':
    unittest.main()
