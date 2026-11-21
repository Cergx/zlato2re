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
from scene_render import Player  # noqa: E402
from travel import (destination_entry_point, exits_from, load_exits,  # noqa: E402
                    native_trigger_domain)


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
        self.assertEqual([session.walker.x, session.walker.y], [3906, 2608])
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
            'endpoint=1746,1084 steps=145', output)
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


if __name__ == '__main__':
    unittest.main()
