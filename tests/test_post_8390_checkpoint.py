"""C384: bounded schema26 closed post-8390 Commander reward branches."""
import io
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

import placed_checkpoint as pc  # noqa: E402
from placed_terminal import PlacedTerminalSession  # noqa: E402

PAID_PATH = ('runs/c255-acq-20261121T000948Z-13404-338000/'
             'c342-shots/c342-paid2.journey')
ROUTE = [
    'travel l10_2 tg_exit_L10_2.scr',
    'exit-select tg_exit_L10_2_1.scr 426 472',
    'go L10_2_1.P251_King', 'open',
    'choose 1', 'choose 1', 'choose 2', 'choose 1',
    'choose 1', 'choose 2', 'choose 1', 'choose 1',
    'exit-go tg_exit_L21_2.scr', 'exit-go tg_exit_L10_5.scr',
    'exit-go tg_exit_L10_1.scr',
    'go L10.P540_Turbernian_Commander', 'open', 'choose 2',
    'open', 'choose 2',
]


class TestPost8390Checkpoint(unittest.TestCase):
    def test_paid_resume_uses_fingerprinted_slot_for_evaluation(self):
        import hashlib
        from pathlib import Path
        from automation.host_paths import resolve_host_path
        from date_epoch import day_night
        from save_reader import load_info_clock, load_vars, load_world
        from placed_session import PlacedSessionRefused

        member = r'Saves\slot1.sav'
        paid = Path(ROOT, PAID_PATH).read_bytes()
        doc = json.loads(paid)
        base = Path(ROOT, 'runtime/disposable/base/game/Saves/slot1.sav').read_bytes()
        current = (resolve_host_path('authoritative_zlato2') / 'Saves' / 'slot1.sav').read_bytes()
        digest = hashlib.sha256(base).hexdigest()
        self.assertEqual(doc['resource_sha256'][member], digest)
        self.assertNotEqual(hashlib.sha256(current).hexdigest(), digest)
        world = load_world(base)[1]
        clock = load_info_clock(world)
        current_clock = load_info_clock(load_world(current)[1])
        self.assertNotEqual(day_night(*clock[4:7]), day_night(*current_clock[4:7]))

        session = PlacedTerminalSession('l10_1', (210, 125))
        before = session.source_snapshot, session.rows, session.counts, session.session
        bad = next(key for key in doc['resource_sha256'] if key != member)
        doc['resource_sha256'][bad] = '0' * 64
        with self.assertRaisesRegex(PlacedSessionRefused, 'resource identity'):
            session.resume(PAID_PATH, payload=json.dumps(doc).encode())
        self.assertEqual(before, (session.source_snapshot, session.rows,
                                  session.counts, session.session))
        session.resume(PAID_PATH, payload=paid)
        self.assertEqual(session.source_snapshot['identity'], digest)
        self.assertEqual(session.save_blobs('RL_5')[member], base)
        self.assertEqual(session.rows, load_vars(world)[1])
        self.assertEqual(session.session['day_night'], day_night(*clock[4:7]))

    def _earned(self, branch):
        choice = {7634: 1, 7635: 2}[branch]
        session = PlacedTerminalSession('l10_1', (210, 125))
        session.walk_enable()
        session.walk_load_cave_returned_commander_position(PAID_PATH)
        session.run(io.StringIO(
            '\n'.join(ROUTE + ['choose %d' % choice]) + '\n'), io.StringIO())
        self.assertEqual(session.last_reply, branch)
        session.dismiss()
        self.assertIsNone(session.view)
        self.assertEqual(
            sorted((item.item_reference, item.amount)
                   for item in session.hero_owner.current_owner.items),
            [(532, 2), (812, 995)])
        return session

    def _args(self, session):
        identity = dict(session.identity())
        identity['entry_point'] = dict(session.entry_point)
        identity['target'] = [14, 142]
        origin = session.journey_walk_origin()
        walker = {'level': 'l10_1', 'target': [14, 142],
                  'start': list(origin['start']),
                  'x': session.walker.x, 'y': session.walker.y, 'step': 12}
        items, sdb = session._owner_paks()
        blobs = session.commander_reward_resource_blobs(identity)
        return identity, origin, walker, items, sdb, blobs

    def test_c384_both_branches_round_trip_and_schema25_refusal(self):
        for branch in pc.POST_8390_BRANCHES:
            with self.subTest(branch=branch):
                session = self._earned(branch)
                identity, origin, walker, items, sdb, blobs = self._args(
                    session)
                common = (session.committed, session.hero_owner,
                          walker, origin, session.quest_requests, blobs,
                          session.session_values(),
                          session.owner_evaluation_digest(), items, sdb)
                with self.assertRaisesRegex(pc.PlacedCheckpointError,
                                            'paid Hero owner'):
                    pc.encode_commander_close_checkpoint(
                        identity, *common,
                        script_owners=session.script_owners)
                payload = pc.encode_post_8390_checkpoint(
                    identity, branch, *common,
                    script_owners=session.script_owners)
                document = json.loads(payload)
                self.assertEqual(document['schema'], 26)
                self.assertEqual(document['profile'], pc.POST_8390_PROFILE)
                self.assertEqual(document['branch'], branch)
                self.assertEqual(document['boundary'], 'closed')
                self.assertEqual(
                    [(row['item_reference'], row['amount'])
                     for row in document['owner']['items']],
                    [(812, 995), (532, 2)])
                self.assertEqual(
                    pc.encode_post_8390_checkpoint(
                        identity, branch, *common,
                        script_owners=session.script_owners),
                    payload)
                self.assertEqual(
                    pc.read_post_8390_identity(payload)['branch'], branch)
                decoded = pc.decode_post_8390_checkpoint(
                    payload, branch, identity, blobs, session.session_values(),
                    session.owner_evaluation_digest(), items, sdb)
                got_branch, committed, owner, ledger, requests, got_walker, \
                    got_origin = decoded
                self.assertEqual(got_branch, branch)
                self.assertEqual(committed, pc.COMMANDER_COMMITTED)
                self.assertEqual(owner, session.hero_owner)
                self.assertEqual(ledger, session.script_owners)
                self.assertEqual(requests, list(pc.PALACE_CAVE_REQUESTS))
                self.assertEqual((got_walker['x'], got_walker['y']),
                                 (2454, 1186))
                self.assertEqual(got_origin, origin)


    def test_c384_ordinary_save_held_fresh_resume_and_no_regrant(self):
        import hashlib
        import json as json_module
        import subprocess

        out_dir = os.path.join(ROOT, 'runs', 'iteration2367-c384')
        os.makedirs(out_dir, exist_ok=True)
        paths = {}
        written = {}
        earned = {}
        with open(PAID_PATH, 'rb') as stream:
            slot = json.load(stream)['resource_sha256'][r'Saves\slot1.sav']

        def run(checkpoint, commands):
            return subprocess.run(
                [sys.executable, '-m', 'replay.placed_terminal', '--walk',
                 '--resume-checkpoint', checkpoint],
                cwd=ROOT, input='\n'.join(commands) + '\n',
                capture_output=True, text=True, timeout=300)

        for branch in pc.POST_8390_BRANCHES:
            choice = {7634: 1, 7635: 2}[branch]
            saved = os.path.join(out_dir, 'branch%d.journey' % branch)
            paths[branch] = saved
            producer = run(PAID_PATH, ROUTE + [
                'choose %d' % choice, 'dismiss', 'inspect', 'save ' + saved, 'quit'])
            self.assertEqual(producer.returncode, 0, producer.stderr)
            self.assertNotIn('Refused:', producer.stdout)
            with open(saved, 'rb') as stream:
                payload = stream.read()
            written[branch] = hashlib.sha256(payload).hexdigest()
            document = json_module.loads(payload)
            writer, = [json_module.loads(line[line.index('{"identity"'):])
                       for line in producer.stdout.splitlines() if '{"identity"' in line]
            earned[branch] = writer['calculated_quest_registration']
            self.assertEqual([(r['key'], r['children'], r['completed_children'])
                              for r in earned[branch]['roots']], [(48, [56], [])])
            self.assertEqual(earned[branch]['pending'], [])
            self.assertEqual(writer['calculated_diary'], {'roots': [], 'pending': []})
            self.assertEqual(document['calculated_quests'], earned[branch])
            self.assertEqual(document['resource_sha256'][r'Saves\slot1.sav'], slot)
            self.assertEqual(writer['source_snapshot']['identity'], slot)
            self.assertEqual(document['schema'], 26)
            self.assertEqual(document['branch'], branch)
            self.assertEqual(
                [(row['item_reference'], row['amount'])
                 for row in document['owner']['items']],
                [(812, 995), (532, 2)])

        for branch in pc.POST_8390_BRANCHES:
            fresh = run(paths[branch], [
                'inspect', 'open', 'choose 2', 'inspect',
                'choose %d' % {7634: 1, 7635: 2}[branch], 'inspect', 'quit'])
            self.assertEqual(fresh.returncode, 0, fresh.stderr)
            self.assertNotIn('Refused:', fresh.stdout)
            rows = [json_module.loads(line[line.index('{"identity"'):])
                    for line in fresh.stdout.splitlines()
                    if '{"identity"' in line]
            self.assertEqual([r['page'] for r in rows],
                             [None, 8390, {7634: 10433, 7635: 7648}[branch]])
            self.assertEqual(rows[-1]['last_reply'], branch)
            for row in rows:
                self.assertEqual(row['source_snapshot']['identity'], slot)
                self.assertEqual(row['calculated_quest_registration'], earned[branch])
                self.assertEqual(row['calculated_diary'], {'roots': [], 'pending': []})
                self.assertEqual(row['calculated_diary_rows'], [])
                self.assertEqual(
                    [(item['item_reference'], item['amount'])
                     for item in row['current_owner']['items']],
                    [(812, 995), (532, 2)])
                self.assertEqual(row['committed_overrides'],
                                 pc.COMMANDER_COMMITTED)
                self.assertEqual(row['quest_requests'],
                                 list(pc.PALACE_CAVE_REQUESTS))
                self.assertEqual((row['walker']['x'], row['walker']['y']),
                                 (2454, 1186))

        held = run(PAID_PATH, ROUTE + [
            'choose 1', 'dismiss', 'load ' + paths[7634], 'inspect', 'quit'])
        self.assertEqual(held.returncode, 0, held.stderr)
        self.assertNotIn('Refused:', held.stdout)
        held_rows = [json_module.loads(line[line.index('{"identity"'):])
                     for line in held.stdout.splitlines()
                     if '{"identity"' in line]
        restored = held_rows[-1]
        self.assertEqual(
            [(item['item_reference'], item['amount'])
             for item in restored['current_owner']['items']],
            [(812, 995), (532, 2)])
        self.assertEqual(restored['committed_overrides'],
                         pc.COMMANDER_COMMITTED)
        for branch, expected in written.items():
            with open(paths[branch], 'rb') as stream:
                self.assertEqual(hashlib.sha256(stream.read()).hexdigest(),
                                 expected)

    def test_c384_document_mutations_refuse_and_valid_document_survives(self):
        import copy
        import json as json_module

        session = self._earned(7634)
        identity, origin, walker, items, sdb, blobs = self._args(session)
        payload = pc.encode_post_8390_checkpoint(
            identity, 7634, session.committed, session.hero_owner, walker,
            origin, session.quest_requests, blobs, session.session_values(),
            session.owner_evaluation_digest(), items, sdb,
            script_owners=session.script_owners)
        original = json_module.loads(payload)

        def refuse(label, change):
            bad = copy.deepcopy(original)
            change(bad)
            with self.assertRaises(pc.PlacedCheckpointError, msg=label):
                pc.decode_post_8390_checkpoint(
                    json_module.dumps(bad, sort_keys=True,
                                      ensure_ascii=False).encode('utf-8'),
                    7634, identity, blobs, session.session_values(),
                    session.owner_evaluation_digest(), items, sdb)

        refuse('wrong branch', lambda doc: doc.update({'branch': 7635}))
        refuse('altered owner', lambda doc: next(
            row for row in doc['owner']['items']
            if row['item_reference'] == 532).update({'amount': 3}))
        refuse('reordered requests', lambda doc: doc['requests'].reverse())
        refuse('wrong origin', lambda doc: doc['origin'].update(
            {'start': [2400, 1137]}))
        self.assertEqual(pc.decode_post_8390_checkpoint(
            payload, 7634, identity, blobs, session.session_values(),
            session.owner_evaluation_digest(), items, sdb)[0], 7634)


    def test_c384_r2_held_wrong_branch_refusal_and_valid_retry(self):
        import hashlib
        import json as json_module
        import os
        import subprocess

        out_dir = os.path.join(ROOT, 'runs', 'iteration2369-c384')
        os.makedirs(out_dir, exist_ok=True)
        valid = os.path.join(ROOT, 'runs', 'iteration2367-c384',
                             'branch7634.journey')
        other = os.path.join(ROOT, 'runs', 'iteration2367-c384',
                             'branch7635.journey')
        with open(valid, 'rb') as stream:
            valid_hash = hashlib.sha256(stream.read()).hexdigest()
        with open(other, 'rb') as stream:
            other_hash = hashlib.sha256(stream.read()).hexdigest()
        commands = ROUTE + [
            'choose 1', 'dismiss', 'inspect', 'load ' + other, 'inspect',
            'load ' + valid, 'inspect', 'quit']
        run = subprocess.run(
            [sys.executable, '-m', 'replay.placed_terminal', '--walk',
             '--resume-checkpoint', PAID_PATH],
            cwd=ROOT, input='\n'.join(commands) + '\n',
            capture_output=True, text=True, timeout=300)
        with open(os.path.join(out_dir, 'held-wrong-branch.stdout.log'), 'w',
                  encoding='utf-8', newline='') as stream:
            stream.write(run.stdout)
        with open(os.path.join(out_dir, 'held-wrong-branch.stderr.log'), 'w',
                  encoding='utf-8', newline='') as stream:
            stream.write(run.stderr)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn(
            'Refused: post-8390 checkpoint refused: post-8390 branch is not '
            'the expected earned reward', run.stdout)
        rows = [json_module.loads(line[line.index('{"identity"'):])
                for line in run.stdout.splitlines()
                if '{"identity"' in line]
        self.assertEqual(len(rows), 3)

        def declared(row):
            return {
                'walker': (row['walker']['x'], row['walker']['y']),
                'committed': row['committed_overrides'],
                'owner': [(item['item_reference'], item['amount'])
                          for item in row['current_owner']['items']],
                'requests': row['quest_requests'],
                'page': row['page'],
            }

        self.assertEqual(rows[0], rows[1])
        self.assertEqual(declared(rows[0]), declared(rows[2]))
        self.assertEqual(rows[0]['walker']['x'], 2454)
        self.assertEqual(rows[0]['walker']['y'], 1186)
        self.assertEqual(rows[0]['committed_overrides'],
                         pc.COMMANDER_COMMITTED)
        self.assertEqual(
            [(item['item_reference'], item['amount'])
             for item in rows[0]['current_owner']['items']],
            [(812, 995), (532, 2)])
        self.assertIsNone(rows[0]['page'])
        with open(valid, 'rb') as stream:
            self.assertEqual(hashlib.sha256(stream.read()).hexdigest(),
                             valid_hash)
        with open(other, 'rb') as stream:
            self.assertEqual(hashlib.sha256(stream.read()).hexdigest(),
                             other_hash)




    def test_c384_r6_four_ordinary_refusals_and_complete_restore_row(self):
        import copy
        import hashlib
        import json as json_module
        import os
        import subprocess

        out_dir = os.path.join(ROOT, 'runs', 'iteration2373-c384')
        os.makedirs(out_dir, exist_ok=True)
        valid = os.path.join(ROOT, 'runs', 'iteration2367-c384',
                             'branch7634.journey')

        def file_sha(path):
            with open(path, 'rb') as stream:
                return hashlib.sha256(stream.read()).hexdigest()

        with open(valid, 'rb') as stream:
            original = json_module.loads(stream.read())
        mutations = {}
        for label in ('wrong_branch', 'altered_owner', 'reordered_requests',
                      'wrong_origin'):
            bad = copy.deepcopy(original)
            if label == 'wrong_branch':
                bad['branch'] = 7635
            elif label == 'altered_owner':
                next(row for row in bad['owner']['items']
                     if row['item_reference'] == 532)['amount'] = 3
            elif label == 'reordered_requests':
                bad['requests'].reverse()
            else:
                bad['origin']['start'] = [2400, 1137]
            path = os.path.join(out_dir, label + '.journey')
            with open(path, 'wb') as stream:
                stream.write(json_module.dumps(
                    bad, sort_keys=True, ensure_ascii=False).encode('utf-8'))
            mutations[label] = path
        documents = dict(mutations, valid=valid)
        before_digests = {label: file_sha(path)
                          for label, path in documents.items()}

        from types import SimpleNamespace

        commands = ROUTE + ['choose 1', 'dismiss']
        for label in ('wrong_branch', 'altered_owner', 'reordered_requests',
                      'wrong_origin'):
            commands.extend(['inspect', 'load ' + mutations[label], 'inspect'])
        commands.extend(['walk 1 0', 'inspect', 'load ' + valid, 'inspect',
                         'quit'])
        process = subprocess.Popen(
            [sys.executable, '-m', 'replay.placed_terminal', '--walk',
             '--resume-checkpoint', PAID_PATH],
            cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True)
        stdout, stderr = process.communicate(
            input='\n'.join(commands) + '\n', timeout=300)
        run = SimpleNamespace(pid=process.pid, returncode=process.returncode,
                              stdout=stdout, stderr=stderr)
        stdout_path = os.path.join(out_dir, 'four-refusals.stdout.log')
        stderr_path = os.path.join(out_dir, 'four-refusals.stderr.log')
        with open(stdout_path, 'w', encoding='utf-8', newline='') as stream:
            stream.write(run.stdout)
        with open(stderr_path, 'w', encoding='utf-8', newline='') as stream:
            stream.write(run.stderr)
        rows = [json_module.loads(line[line.index('{"identity"'):])
                for line in run.stdout.splitlines()
                if '{"identity"' in line]
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(len(rows), 10)
        for needle in (
                'Refused: post-8390 checkpoint refused: post-8390 branch is '
                'not the expected earned reward',
                'Refused: post-8390 checkpoint refused: post-8390 Hero owner '
                'is not exactly 812=995 and 532=2',
                'Refused: post-8390 checkpoint refused: palace cave requests '
                'are not the exact ordered P251 pair',
                'Refused: post-8390 checkpoint refused: post-8390 origin and '
                'walker must share the earned Restart'):
            self.assertIn(needle, run.stdout)

        for index in (1, 2, 3, 5, 6, 7):
            self.assertEqual(rows[index], rows[0])
        expected = copy.deepcopy(rows[0])
        expected['identity']['target'] = [14, 142]
        expected['checkpoint_identity']['target'] = [14, 142]
        expected['retired_header'] = None
        self.assertEqual(expected['calculated_diary'], {'roots': [], 'pending': []})
        self.assertEqual(expected['calculated_quest_registration'],
                         original['calculated_quests'])
        self.assertEqual(set(rows[9]), set(expected))
        self.assertEqual(rows[9], expected)
        self.assertEqual((rows[8]['walker']['x'], rows[8]['walker']['y']),
                         (2466, 1186))
        self.assertEqual((rows[9]['walker']['x'], rows[9]['walker']['y']),
                         (2454, 1186))
        self.assertEqual(rows[9]['last_reply'], 7634)
        after_digests = {label: file_sha(path)
                         for label, path in documents.items()}
        self.assertEqual(after_digests, before_digests)

        manifest = {
            'argv': [sys.executable, '-m', 'replay.placed_terminal', '--walk',
                     '--resume-checkpoint', PAID_PATH],
            'pid': run.pid,
            'commands': commands,
            'returncode': run.returncode,
            'stdout_path': os.path.relpath(stdout_path, ROOT),
            'stderr_path': os.path.relpath(stderr_path, ROOT),
            'stdout_sha256': hashlib.sha256(
                run.stdout.encode('utf-8')).hexdigest(),
            'stderr_sha256': hashlib.sha256(
                run.stderr.encode('utf-8')).hexdigest(),
            'source_sha256': {
                'test': file_sha(os.path.abspath(__file__)),
                'checkpoint': file_sha(os.path.join(
                    ROOT, 'replay', 'placed_checkpoint.py')),
                'terminal': file_sha(os.path.join(
                    ROOT, 'replay', 'placed_terminal.py')),
                'paid2': file_sha(os.path.join(ROOT, PAID_PATH)),
                'p251': '5bda4574c61fc7f2bb12da25588951b62c69fc3655db574'
                        'bff9327383885eeba',
                'commander': '84abe1c3af09de0fbbe529d3976a6dd5ebd156a382f6'
                             'e23b877353c01ca402c8',
            },
            'documents_before': before_digests,
            'documents_after': after_digests,
            'expected_restored_row': expected,
            'snapshots': rows,
        }
        with open(os.path.join(out_dir, 'four-refusals-manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json_module.dump(manifest, stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    unittest.main()


