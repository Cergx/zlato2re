"""C369: bounded post-7651 checkpoint codec from earned CLI-equivalent state."""
import json
import io
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

import placed_checkpoint as pc  # noqa: E402
from placed_terminal import (PlacedTerminalSession,  # noqa: E402
                             PlacedSessionRefused)

PAID_PATH = ('runs/c255-acq-20261121T000948Z-13404-338000/'
             'c342-shots/c342-paid2.journey')
COMMANDS = [
    'travel l10_2 tg_exit_L10_2.scr',
    'exit-select tg_exit_L10_2_1.scr 426 472',
    'go L10_2_1.P251_King', 'open',
    'choose 1', 'choose 1', 'choose 2', 'choose 1',
    'choose 1', 'choose 2', 'choose 1', 'choose 1',
    'exit-go tg_exit_L21_2.scr',
    'exit-go tg_exit_L10_5.scr',
    'exit-go tg_exit_L10_1.scr',
    'go L10.P540_Turbernian_Commander', 'open', 'choose 2',
]


class TestCommanderCloseCheckpoint(unittest.TestCase):
    def _earned(self):
        session = PlacedTerminalSession('l10_1', (210, 125))
        session.walk_enable()
        session.walk_load_cave_returned_commander_position(PAID_PATH)
        session.run(io.StringIO('\n'.join(COMMANDS) + '\n'), io.StringIO())
        self.assertEqual((session.walker.x, session.walker.y), (2454, 1186))
        self.assertEqual(session.committed, pc.COMMANDER_COMMITTED)
        self.assertEqual(len(session.quest_requests), 2)
        return session

    @staticmethod
    def _args(session):
        identity = dict(session.identity())
        identity['entry_point'] = dict(session.entry_point)
        identity['target'] = [session.entry_point['x'],
                              session.entry_point['y']]
        walker = {'level': session.level,
                  'target': list(identity['target']),
                  'start': list(session.walk_start),
                  'x': session.walker.x, 'y': session.walker.y, 'step': 12}
        items, sdb = session._owner_paks()
        blobs = session.commander_close_resource_blobs(identity)
        return (identity, walker, items, sdb, blobs)

    def test_earned_boundary_round_trip(self):
        session = self._earned()
        identity, walker, items, sdb, blobs = self._args(session)
        payload = pc.encode_commander_close_checkpoint(
            identity, session.committed, session.hero_owner, walker,
            session.journey_walk_origin(), session.quest_requests, blobs,
            session.session_values(), session.owner_evaluation_digest(),
            items, sdb, session.script_owners)
        read = pc.read_commander_close_identity(payload)
        self.assertNotIn('calculated_quests', json.loads(payload))
        self.assertIsNone(read['calculated_quests'])
        self.assertEqual(read['walker'], pc.COMMANDER_CLOSE_WALKER | {
            'level': 'l10_1', 'target': [14, 142]})
        decoded = pc.decode_commander_close_checkpoint(
            payload, identity, blobs, session.session_values(),
            session.owner_evaluation_digest(), items, sdb)
        self.assertEqual(decoded[0], session.committed)
        self.assertEqual(decoded[3], session.quest_requests)
        self.assertEqual(decoded[4], read['walker'])
        self.assertGreater(len(payload), 2333)

    def test_reordered_request_pair_is_refused(self):
        session = self._earned()
        identity, walker, items, sdb, blobs = self._args(session)
        payload = pc.encode_commander_close_checkpoint(
            identity, session.committed, session.hero_owner, walker,
            session.journey_walk_origin(), session.quest_requests, blobs,
            session.session_values(), session.owner_evaluation_digest(),
            items, sdb, session.script_owners)
        document = json.loads(payload)
        document['requests'].reverse()
        payload = json.dumps(document, sort_keys=True,
                             ensure_ascii=False).encode('utf-8')
        with self.assertRaises(pc.PlacedCheckpointError):
            pc.decode_commander_close_checkpoint(
                payload, identity, blobs, session.session_values(),
                session.owner_evaluation_digest(), items, sdb)
        valid = json.loads(pc.encode_commander_close_checkpoint(
            identity, session.committed, session.hero_owner, walker,
            session.journey_walk_origin(), session.quest_requests, blobs,
            session.session_values(), session.owner_evaluation_digest(),
            items, sdb, session.script_owners))
        valid['origin']['start'] = [2400, 1137]
        bad_origin = json.dumps(valid, sort_keys=True,
                                ensure_ascii=False).encode('utf-8')
        with self.assertRaises(pc.PlacedCheckpointError):
            pc.decode_commander_close_checkpoint(
                bad_origin, identity, blobs, session.session_values(),
                session.owner_evaluation_digest(), items, sdb)
        clean = json.loads(pc.encode_commander_close_checkpoint(
            identity, session.committed, session.hero_owner, walker,
            session.journey_walk_origin(), session.quest_requests, blobs,
            session.session_values(), session.owner_evaluation_digest(),
            items, sdb, session.script_owners))
        clean['resource_sha256'] = '0' * 64
        bad_source = json.dumps(clean, sort_keys=True,
                                ensure_ascii=False).encode('utf-8')
        with self.assertRaises(pc.PlacedCheckpointError):
            pc.decode_commander_close_checkpoint(
                bad_source, identity, blobs, session.session_values(),
                session.owner_evaluation_digest(), items, sdb)


    def test_ordinary_save_fresh_resume_and_next_reply(self):
        import subprocess
        import tempfile

        output_dir = os.path.join(ROOT, 'runs', 'iteration2291-c369')
        target = os.path.join(tempfile.mkdtemp(dir=output_dir), 'earned.journey')
        commands = COMMANDS + ['save ' + target, 'inspect', 'quit']
        run = subprocess.run(
            [sys.executable, '-m', 'replay.placed_terminal', '--walk',
             '--resume-checkpoint', PAID_PATH],
            cwd=ROOT, input='\n'.join(commands) + '\n',
            capture_output=True, text=True, timeout=300)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertNotIn('Refused:', run.stdout)
        self.assertIn('Saved %d bytes to %s' % (os.path.getsize(target), target),
                      run.stdout)
        self.assertTrue(os.path.exists(target))
        with open(target, 'rb') as handle:
            payload = handle.read()
        self.assertGreater(len(payload), 2333)
        self.assertEqual(pc.document_profile(payload),
                         pc.COMMANDER_CLOSE_PROFILE)

        resumed = subprocess.run(
            [sys.executable, '-m', 'replay.placed_terminal', '--walk',
             '--resume-checkpoint', target],
            cwd=ROOT,
            input='inspect\ngo L10.P540_Turbernian_Commander\nopen\n'
                  'inspect\nchoose 1\ninspect\nquit\n',
            capture_output=True, text=True, timeout=300)
        self.assertEqual(resumed.returncode, 0, resumed.stderr)
        self.assertNotIn('Refused:', resumed.stdout)
        self.assertIn('Page 7644 (L10.P540_Turbernian_Commander)',
                      resumed.stdout)
        self.assertIn('Choice 1 -> reply 7645.', resumed.stdout)
        rows = [json.loads(line[line.index('{"identity"'):])
                for line in resumed.stdout.splitlines()
                if '{"identity"' in line]
        self.assertTrue(rows)
        first, last = rows[0], rows[-1]
        writer, = [json.loads(line[line.index('{"identity"'):])
                   for line in run.stdout.splitlines() if '{"identity"' in line]
        quests = writer['calculated_quest_registration']
        self.assertEqual([(r['key'], r['children']) for r in quests['roots']],
                         [(48, [56])])
        self.assertEqual(json.loads(payload)['calculated_quests'], quests)
        self.assertEqual(writer['calculated_diary'], {'roots': [], 'pending': []})
        for row in rows:
            self.assertEqual(row['calculated_quest_registration'], quests)
            self.assertEqual(row['calculated_diary'], writer['calculated_diary'])
            self.assertEqual(row['source_snapshot'], writer['source_snapshot'])
        self.assertEqual(first['walker']['x'], 2454)
        self.assertEqual(first['walker']['y'], 1186)
        self.assertEqual(first['committed_overrides'], pc.COMMANDER_COMMITTED)
        self.assertEqual(first['quest_requests'], list(pc.PALACE_CAVE_REQUESTS))
        expected_after = dict(pc.COMMANDER_COMMITTED,
                              L12_Colonel_povtor=2.0)
        self.assertEqual(last['committed_overrides'], expected_after)
        self.assertEqual(last['quest_requests'], list(pc.PALACE_CAVE_REQUESTS))



    def test_held_refusal_and_same_child_retry(self):
        import tempfile

        output_dir = os.path.join(ROOT, 'runs', 'iteration2297-c370')
        os.makedirs(output_dir, exist_ok=True)
        target = os.path.join(tempfile.mkdtemp(dir=output_dir), 'earned.journey')
        bad_path = os.path.join(os.path.dirname(target), 'reordered.journey')
        session = self._earned()
        size = session.walk_save_commander_close_position(target)
        self.assertEqual(size, os.path.getsize(target))
        with open(target, encoding='utf-8') as handle:
            document = json.loads(handle.read())
        document['requests'].reverse()
        with open(bad_path, 'w', encoding='utf-8') as handle:
            json.dump(document, handle, sort_keys=True, ensure_ascii=False)

        before = (session.walker.x, session.walker.y, session.checkpoint_path,
                  dict(session.committed),
                  [dict(row) for row in session.quest_requests])
        out = io.StringIO()
        session.run(io.StringIO('load %s\ninspect\n' % bad_path), out)
        self.assertIn('requests are not the exact ordered P251 pair',
                      out.getvalue())
        self.assertEqual((session.walker.x, session.walker.y,
                          session.checkpoint_path, session.committed,
                          session.quest_requests), before)
        self.assertIsNone(session.view)

        out = io.StringIO()
        session.run(io.StringIO(
            'load %s\ngo L10.P540_Turbernian_Commander\nopen\nchoose 1\n'
            % target), out)
        self.assertNotIn('Refused:', out.getvalue())
        self.assertEqual((session.walker.x, session.walker.y), (2454, 1186))
        self.assertEqual(session.committed, dict(
            pc.COMMANDER_COMMITTED, L12_Colonel_povtor=2.0))
        self.assertEqual(session.quest_requests, before[4])
        self.assertEqual(session.last_reply, 7645)

    def test_c375_ordinary_7646_producer_and_distinct_reader(self):
        import subprocess
        import tempfile

        output_dir = os.path.join(ROOT, 'runs', 'iteration2330-c375')
        os.makedirs(output_dir, exist_ok=True)
        target = os.path.join(tempfile.mkdtemp(dir=output_dir),
                              'earned.journey')
        producer = subprocess.run(
            [sys.executable, '-m', 'replay.placed_terminal', '--walk',
             '--resume-checkpoint', PAID_PATH],
            cwd=ROOT,
            input='\n'.join(COMMANDS + ['save ' + target, 'quit']) + '\n',
            capture_output=True, text=True, timeout=300)
        self.assertEqual(producer.returncode, 0, producer.stderr)
        self.assertIn('Saved %d bytes to %s' % (os.path.getsize(target),
                                               target), producer.stdout)
        with open(target, 'rb') as handle:
            payload = handle.read()
        self.assertEqual(pc.document_profile(payload),
                         pc.COMMANDER_CLOSE_PROFILE)

        reader = subprocess.run(
            [sys.executable, '-m', 'replay.placed_terminal', '--walk',
             '--resume-checkpoint', target],
            cwd=ROOT,
            input='inspect\ngo L10.P540_Turbernian_Commander\nopen\n'
                  'choose 2\nopen\ninspect\nquit\n',
            capture_output=True, text=True, timeout=300)
        self.assertEqual(reader.returncode, 0, reader.stderr)
        allowed = 'Refused: a page is already open; state unchanged.'
        self.assertNotIn('Refused:',
                         reader.stdout.replace(allowed, ''))
        self.assertIn('Choice 2 -> reply 7646.', reader.stdout)
        self.assertIn('Page 8390 (L10.P540_Turbernian_Commander)',
                      reader.stdout)
        rows = [json.loads(line[line.index('{"identity"'):])
                for line in reader.stdout.splitlines()
                if '{"identity"' in line]
        self.assertTrue(rows)
        first, last = rows[0], rows[-1]
        self.assertEqual((first['walker']['x'], first['walker']['y']),
                         (2454, 1186))
        self.assertEqual((last['walker']['x'], last['walker']['y']),
                         (2454, 1186))
        self.assertEqual(first['committed_overrides'],
                         dict(pc.COMMANDER_COMMITTED))
        self.assertEqual(last['committed_overrides'],
                         dict(pc.COMMANDER_COMMITTED))
        self.assertEqual(last['quest_requests'],
                         list(pc.PALACE_CAVE_REQUESTS))
        self.assertEqual(last['last_reply'], 7646)
        self.assertEqual(last['page'], 8390)
        self.assertEqual(last['replies'], [7634, 7635])

    def test_c377_ordinary_8390_continuations_and_unoffered_refusal(self):
        import subprocess
        import tempfile

        output_dir = os.path.join(ROOT, 'runs', 'iteration2336-c377')
        os.makedirs(output_dir, exist_ok=True)
        target = os.path.join(tempfile.mkdtemp(dir=output_dir),
                              'earned.journey')
        producer = subprocess.run(
            [sys.executable, '-m', 'replay.placed_terminal', '--walk',
             '--resume-checkpoint', PAID_PATH],
            cwd=ROOT,
            input='\n'.join(COMMANDS + ['save ' + target, 'quit']) + '\n',
            capture_output=True, text=True, timeout=300)
        self.assertEqual(producer.returncode, 0, producer.stderr)
        self.assertIn('Saved %d bytes to %s' % (os.path.getsize(target),
                                               target), producer.stdout)
        for choice, reply, page in ((1, 7634, 10433), (2, 7635, 7648)):
            with self.subTest(reply=reply):
                prefix = ('go L10.P540_Turbernian_Commander\nopen\n'
                          'choose 2\nchoose %d\n' % choice)
                reader = subprocess.run(
                    [sys.executable, '-m', 'replay.placed_terminal',
                     '--walk', '--resume-checkpoint', target],
                    cwd=ROOT, input=prefix + 'inspect\nquit\n',
                    capture_output=True, text=True, timeout=300)
                self.assertEqual(reader.returncode, 0, reader.stderr)
                self.assertNotIn('Refused:', reader.stdout)
                self.assertIn('Choice %d -> reply %d.' % (choice, reply),
                              reader.stdout)
                rows = [json.loads(line[line.index('{"identity"'):])
                        for line in reader.stdout.splitlines()
                        if '{"identity"' in line]
                final = rows[-1]
                self.assertEqual(final['page'], page)
                self.assertEqual(final['last_reply'], reply)
                self.assertEqual(final['committed_overrides'],
                                 dict(pc.COMMANDER_COMMITTED))
                self.assertEqual(final['quest_requests'],
                                 list(pc.PALACE_CAVE_REQUESTS))
                self.assertEqual((final['walker']['x'], final['walker']['y']),
                                 (2454, 1186))
                self.assertEqual(
                    [(item['item_reference'], item['amount'])
                     for item in final['current_owner']['items']],
                    [(812, 995), (532, 2)])
                for key in ('script_owners', 'party', 'party_result',
                            'calculated_diary', 'calculated_diary_rows'):
                    self.assertEqual(final[key], rows[0][key])

                refused = subprocess.run(
                    [sys.executable, '-m', 'replay.placed_terminal',
                     '--walk', '--resume-checkpoint', target],
                    cwd=ROOT, input=prefix + 'choose 9\ninspect\nquit\n',
                    capture_output=True, text=True, timeout=300)
                self.assertEqual(refused.returncode, 0, refused.stderr)
                self.assertIn('choose 9 is outside the current page',
                              refused.stdout)
                refused_rows = [
                    json.loads(line[line.index('{"identity"'):])
                    for line in refused.stdout.splitlines()
                    if '{"identity"' in line]
                self.assertEqual(refused_rows[-1]['page'], page)
                self.assertEqual(refused_rows[-1]['last_reply'], reply)
                self.assertEqual(refused_rows[-1]['committed_overrides'],
                                 dict(pc.COMMANDER_COMMITTED))
                self.assertEqual(refused_rows[-1]['quest_requests'],
                                 list(pc.PALACE_CAVE_REQUESTS))


                self.assertEqual(
                    [(item['item_reference'], item['amount'])
                     for item in refused_rows[-1]['current_owner']['items']],
                    [(812, 995), (532, 2)])

    def test_c381_ordinary_inventory_reward_and_passive_reopen(self):
        import subprocess
        import tempfile

        output_dir = os.path.join(ROOT, 'runs', 'iteration2355-c381')
        os.makedirs(output_dir, exist_ok=True)
        target = os.path.join(tempfile.mkdtemp(dir=output_dir),
                              'earned.journey')
        producer = subprocess.run(
            [sys.executable, '-m', 'replay.placed_terminal', '--walk',
             '--resume-checkpoint', PAID_PATH],
            cwd=ROOT,
            input='\n'.join(COMMANDS + ['save ' + target, 'quit']) + '\n',
            capture_output=True, text=True, timeout=300)
        self.assertEqual(producer.returncode, 0, producer.stderr)
        for choice, reply, page in ((1, 7634, 10433), (2, 7635, 7648)):
            with self.subTest(reply=reply):
                prefix = ('go L10.P540_Turbernian_Commander\nopen\n'
                          'choose 2\nchoose %d\n' % choice)
                open_page = subprocess.run(
                    [sys.executable, '-m', 'replay.placed_terminal',
                     '--walk', '--resume-checkpoint', target],
                    cwd=ROOT,
                    input=prefix + 'inventory\nitem 0 532\n'
                          'go L10.P540_Turbernian_Commander\n'
                          'open\ndismiss\n'
                          'go L10.P540_Turbernian_Commander\nopen\n'
                          'inspect\nquit\n',
                    capture_output=True, text=True, timeout=300)
                self.assertEqual(open_page.returncode, 0, open_page.stderr)
                self.assertIn('Page %d (L10.P540_Turbernian_Commander)' % page,
                              open_page.stdout)
                self.assertIn('reference=532 amount=2', open_page.stdout)
                self.assertIn('Item: kind=0 reference=532 amount=2',
                              open_page.stdout)
                self.assertIn('technical=SWR_1_02_1 '
                              'packaged_name=Качественный стальной меч',
                              open_page.stdout)
                self.assertIn('packaged_weight: 20 native units (2 kg) '
                              'per unit, 2 units carried', open_page.stdout)
                self.assertIn('provenance: items\\data\\532.itm',
                              open_page.stdout)
                self.assertIn(
                    'Refused: cannot route while a page is open; '
                    'dismiss it first; state unchanged.',
                    open_page.stdout)
                self.assertIn('Dismissed; the page is closed.',
                              open_page.stdout)
                self.assertEqual(open_page.stdout.count(
                    'Page 7644 (L10.P540_Turbernian_Commander)'), 2)
                rows = [json.loads(line[line.index('{"identity"'):])
                        for line in open_page.stdout.splitlines()
                        if '{"identity"' in line]
                final = rows[-1]
                self.assertEqual(final['page'], 7644)
                self.assertEqual(final['last_reply'], reply)
                self.assertEqual(
                    [(item['item_reference'], item['amount'])
                     for item in final['current_owner']['items']],
                    [(812, 995), (532, 2)])
                self.assertEqual(final['committed_overrides'],
                                 dict(pc.COMMANDER_COMMITTED))
                self.assertEqual(final['quest_requests'],
                                 list(pc.PALACE_CAVE_REQUESTS))

    def test_c381_inventory_source_fault_preserves_branch_and_retries(self):
        from unittest import mock

        session = self._earned()
        session.run(io.StringIO(
            'go L10.P540_Turbernian_Commander\nopen\nchoose 2\n'
            'choose 1\ndismiss\n'), io.StringIO())

        def snapshot():
            return (
                (session.walker.x, session.walker.y),
                session.last_reply,
                dict(session.committed),
                list(session.quest_requests),
                [(item.item_reference, item.amount)
                 for item in session.hero_owner.current_owner.items],
                session.view,
            )

        before = snapshot()
        refused = io.StringIO()
        with mock.patch.object(
                PlacedTerminalSession, 'print_inventory',
                side_effect=OSError('injected inventory source failure')):
            session.run(io.StringIO('inventory\n'), refused)
        self.assertIn('Refused: inventory source read failed:',
                      refused.getvalue())
        self.assertEqual(snapshot(), before)

        retried = io.StringIO()
        session.run(io.StringIO('inventory\n'), retried)
        self.assertNotIn('Refused:', retried.getvalue())
        self.assertIn('reference=532 amount=2', retried.getvalue())
        self.assertEqual(snapshot(), before)

    def test_c382_live_p251_reply_12873_closes_without_page(self):
        import subprocess

        commands = [
            'travel l10_2 tg_exit_L10_2.scr',
            'exit-select tg_exit_L10_2_1.scr 426 472',
            'go L10_2_1.P251_King', 'open',
            'choose 1', 'choose 1', 'choose 2', 'choose 1',
            'choose 1', 'choose 2', 'choose 1', 'choose 1',
            'open', 'inspect', 'quest-requests',
            'choose 1', 'choose 1', 'open', 'inspect',
            'choose 2', 'inspect', 'quit',
        ]
        run = subprocess.run(
            [sys.executable, '-m', 'replay.placed_terminal', '--walk',
             '--resume-checkpoint', PAID_PATH],
            cwd=ROOT, input='\n'.join(commands) + '\n',
            capture_output=True, text=True, timeout=300)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertNotIn('Refused:', run.stdout)
        self.assertIn('Page 13510 (L10_2_1.P251_King)', run.stdout)
        self.assertIn('Replies: 13508, 12873', run.stdout)
        self.assertIn('Choice 2 -> reply 12873.', run.stdout)
        self.assertIn('Closed without a page (closed_without_page); '
                      'the shared delivery is retired.', run.stdout)
        rows = [json.loads(line[line.index('{"identity"'):])
                for line in run.stdout.splitlines()
                if '{"identity"' in line]
        final = rows[-1]
        self.assertIsNone(final['page'])
        self.assertEqual(final['last_reply'], 12873)
        self.assertEqual(final['committed_overrides'], {
            'L12_Colonel_povtor': 2.0,
            'L13_female1_povtor': 1.0,
            'L06_MarvCapital_s1_GetAmulet': 41.0,
            'L11_Turbern_King_povtor': 2.0})
        self.assertEqual(
            [(item['item_reference'], item['amount'])
             for item in final['current_owner']['items']],
            [(812, 995), (532, 1)])
        self.assertEqual(final['quest_requests'], [
            {'command_id': 0x07000001, 'reference': 'never',
             'stage_reference': 'never_8'},
            {'command_id': 0x07000003, 'reference': 'never',
             'stage_reference': 'never_7'}])

    def test_c382_packaged_12873_close_closure_and_control(self):
        import hashlib

        from cs_reader import read_cs
        from pak_reader import Pak
        from automation.host_paths import resolve_host_path

        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        member = ('scripts\\dialogs\\scen1\\'
                  'l10_2_1.p251_king.d251.age.cs')
        raw = Pak(os.path.join(base, 'scripts.pak')).read(member)
        self.assertEqual(hashlib.sha256(raw).hexdigest(),
                         '5bda4574c61fc7f2bb12da25588951b62c69fc3655db574'
                         'bff9327383885eeba')
        nodes = read_cs(raw)['nodes']
        self.assertEqual(nodes[657].tag, 23)
        self.assertEqual(nodes[657].s, b'LastAnswer')
        self.assertEqual((nodes[658].tag, nodes[658].f64), (24, 12873.0))
        self.assertEqual(nodes[659].tag, 49)
        self.assertEqual(nodes[661].dword[12][1], 662)
        self.assertEqual(nodes[662].tag, 50)
        self.assertEqual(nodes[663].s, b'result')
        self.assertEqual((nodes[664].tag, nodes[664].f64),
                         (48, float(0x01000005)))
        self.assertEqual(nodes[664].dword[24][1], 665)
        self.assertEqual((nodes[665].tag, nodes[665].f64), (24, 0.0))
        self.assertEqual((nodes[1265].tag, nodes[1265].f64),
                         (48, float(0x01000004)))
        self.assertEqual((nodes[1266].tag, nodes[1266].f64),
                         (24, 13503.0))
        self.assertEqual((nodes[1269].tag, nodes[1269].f64),
                         (48, float(0x01000007)))
        self.assertEqual(nodes[1270].s, b'King\\nu_tak_chto.ogg')

if __name__ == '__main__':
    unittest.main()
