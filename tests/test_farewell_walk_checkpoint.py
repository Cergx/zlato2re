"""RE-C246: spatial fresh Kotar farewell continuity (joined consumer proof)."""
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay')]

import quest_registration  # noqa: E402
from replay.placed_terminal import (PlacedTerminalSession,  # noqa: E402
                                    PlacedSessionRefused)

FROZEN_KEYS = {
    'identity', 'level', 'target', 'entry_point', 'resumed',
    'checkpoint_path', 'view', 'closed_view', 'last_reply',
    'last_clear_header', 'trade_preview', 'published', 'delivery',
    'presentation', 'committed', 'quest_requests', 'owner', 'script_owners',
    'party', 'party_result', 'policy_state', 'policy_result',
    'calculated_quests', 'calculated_diary', 'calculated_diary_rows',
    'walker', 'walk_start', 'walk_scene_id', 'walk_origin_id',
    'walk_scene_is_origin', 'walk_player_id',
}


def frozen(session):
    walker = None
    if getattr(session, 'walk_mode', False):
        walker = {'level': session.level, 'x': session.walker.x,
                  'y': session.walker.y, 'start': list(session.walk_start),
                  'step': 12}
    return json.loads(json.dumps({
        'identity': session.identity(), 'level': session.level,
        'target': list(session.target), 'entry_point': session.entry_point,
        'resumed': session.resumed, 'checkpoint_path': session.checkpoint_path,
        'view': session.view, 'closed_view': session.closed_view,
        'last_reply': session.last_reply,
        'last_clear_header': (None if session.last_clear_header is None
                              else session.last_clear_header.hex()),
        'trade_preview': session.trade_preview,
        'published': session.published,
        'delivery': vars(session.delivery),
        'presentation': vars(session.presentation),
        'committed': session.committed,
        'quest_requests': session.quest_requests,
        'owner': session._owner_json(), 'script_owners': session.script_owners,
        'party': session.party_json(), 'party_result': session.party_result,
        'policy_state': session.policy_state.stored(),
        'policy_result': session.policy_result,
        'calculated_quests': repr(session.calculated_quests),
        'calculated_diary': repr(session.calculated_diary),
        'calculated_diary_rows': repr(session.calculated_diary_rows),
        'walker': walker,
        'walk_start': (list(session.walk_start)
                       if getattr(session, 'walk_mode', False) else None),
        'walk_scene_id': (id(session.walk_scene)
                          if getattr(session, 'walk_mode', False) else None),
        'walk_origin_id': (id(session.walk_origin_scene)
                           if getattr(session, 'walk_mode', False) else None),
        'walk_scene_is_origin': (session.walk_scene is session.walk_origin_scene
                                 if getattr(session, 'walk_mode', False)
                                 else None),
        'walk_player_id': (id(session.walker)
                           if getattr(session, 'walk_mode', False) else None),
    }, default=repr, sort_keys=True))


def progress(session):
    state = frozen(session)
    return {key: state[key] for key in (
        'identity', 'level', 'target', 'committed', 'quest_requests', 'owner',
        'script_owners', 'party', 'party_result', 'policy_state',
        'policy_result', 'calculated_quests', 'calculated_diary',
        'calculated_diary_rows', 'walker', 'walk_start', 'walk_scene_id',
        'walk_origin_id')}


def diary_bodies(text):
    return [block.strip() for block in
            re.findall(r'Diary \(PORT_ONLY.*?(?=\nsession>|\nreply>)', text, re.S)]


def earn(session):
    session.walk_enable()
    session.walk_open()
    session.choose(13649)
    session.choose(15021)
    session.choose(13699)
    session.walk_run(1, 0, 5)


class TestFarewellWalkCheckpoint(unittest.TestCase):

    def test_joined_ordinary_writer_then_distinct_child(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        choices = []
        writer = {}

        class Driver:
            def __init__(self, out):
                self.out = out
                self.stage = 0
                self.mark = 0
                self.segments = []
                self.bodies = []

            def _choice(self, segment):
                line = [row for row in segment.splitlines()
                        if row.startswith('Choices:')][-1]
                ordinal, key = re.findall(r'choose (\d+)=(\d+)', line)[0]
                choices.append(int(key))
                return 'choose %s\n' % ordinal

            def _take(self, text):
                segment = text[self.mark:]
                self.mark = len(text)
                self.segments.append(segment)
                return segment

            def readline(self):
                text = self.out.getvalue()
                seg = self._take(text)
                if self.stage == 0:
                    assert 'nearest=L1_3.P1_Kotar@284,68' in seg
                    self.stage = 1
                    return 'open\n'
                if self.stage == 1:
                    assert 'Page 16546' in seg
                    self.stage = 2
                    return self._choice(seg)
                if self.stage == 2:
                    assert 'Page 12711' in seg
                    self.stage = 3
                    return self._choice(seg)
                if self.stage == 3:
                    assert 'Page 15151' in seg
                    self.stage = 4
                    return self._choice(seg)
                if self.stage == 4:
                    assert 'Closed the conversation' in seg
                    writer['earned'] = progress(session)
                    self.stage = 5
                    return 'walk 1 0 5\n'
                if self.stage == 5:
                    assert 'x=3414 y=643' in seg
                    writer['saved'] = progress(session)
                    self.stage = 6
                    return 'save %s\n' % target
                if self.stage == 6:
                    writer['bytes'] = Path(target).read_bytes()
                    assert 'Saved %d bytes to %s' % (len(writer['bytes']), target) in seg
                    self.stage = 7
                    return 'walk -1 0 3\n'
                if self.stage == 7:
                    assert 'x=3378 y=643' in seg
                    self.stage = 8
                    return 'load %s\n' % target
                if self.stage == 8:
                    assert ('Resumed committed: Kotar_povtor=1, '
                            'L1_Svetlograd_s1_MainQuest=1.' in seg)
                    assert 'x=' not in seg
                    writer['loaded'] = progress(session)
                    buf = io.StringIO()
                    session.print_inspect(buf)
                    writer['inspect'] = json.loads(buf.getvalue())
                    self.stage = 9
                    return 'status\n'
                if self.stage == 9:
                    assert 'x=3414 y=643' in seg
                    self.stage = 10
                    return 'diary\n'
                if self.stage == 10:
                    assert 'root key=482' in seg
                    self.bodies.append(seg)
                    self.stage = 11
                    return 'open\n'
                if self.stage == 11:
                    assert ('speaker transition refused: path produced neither '
                            'D_Say nor close request; state unchanged.' in seg)
                    self.stage = 12
                    return 'diary\n'
                if self.stage == 12:
                    assert 'root key=482' in seg
                    self.bodies.append(seg)
                    self.stage = 13
                    return 'restart\n'
                if self.stage == 13:
                    assert 'Restarted at the declared outside walk start' in seg
                    buf = io.StringIO()
                    session.print_inspect(buf)
                    writer['restart'] = json.loads(buf.getvalue())
                    self.stage = 14
                    return 'diary\n'
                if self.stage == 14:
                    assert 'state: empty' in seg
                    self.stage = 15
                    return 'status\n'
                if self.stage == 15:
                    assert 'x=3354 y=643' in seg
                    self.stage = 16
                    return 'open\n'
                if self.stage == 16:
                    assert 'Page 16546' in seg
                    self.stage = 17
                    return self._choice(seg)
                if self.stage == 17:
                    assert 'Page 12711' in seg
                    self.stage = 18
                    return 'quit\n'
                raise AssertionError('driver stage overflow')

        with tempfile.TemporaryDirectory(dir=ROOT / 'runs') as directory:
            target = os.path.join(directory, 'walk.sav')
            out = io.StringIO()
            code = session.run(stdin=Driver(out), stdout=out)
            self.assertEqual(code, 0)
            text = out.getvalue()
            self.assertEqual(choices, [13649, 15021, 13699, 13649])
            self.assertEqual(writer['saved'], writer['loaded'])
            self.assertEqual(writer['saved']['walker'], {
                'level': 'l1_3', 'x': 3414, 'y': 643,
                'start': [3354, 643], 'step': 12})
            for key in ('identity', 'committed', 'quest_requests', 'owner',
                        'calculated_quests', 'calculated_diary',
                        'calculated_diary_rows', 'walk_start',
                        'walk_scene_id', 'walk_origin_id'):
                self.assertEqual(writer['earned'][key], writer['saved'][key])
            bodies = diary_bodies(text)
            rooted = [body for body in bodies if 'root key=482' in body]
            self.assertEqual(len(rooted), 2)
            self.assertEqual(rooted[0], rooted[1])
            self.assertEqual((session.walker.x, session.walker.y), (3354, 643))
            self.assertIsNone(session.calculated_diary)
            self.assertIsNone(session.hero_owner)
            self.assertEqual(Path(target).read_bytes(), writer['bytes'])
            before_bytes = writer['bytes']
            portable = {key: writer['inspect'][key] for key in (
                'checkpoint_identity', 'committed_overrides', 'quest_requests',
                'current_owner', 'calculated_diary', 'calculated_diary_rows',
                'walker', 'resumed', 'page')}
            self.assertEqual(portable['checkpoint_identity'], {
                'level': 'l1_3', 'target': [284, 68], 'area_key': 'RL_5',
                'seed': 12345})
            self.assertEqual(portable['committed_overrides'], {
                'Kotar_povtor': 1.0, 'L1_Svetlograd_s1_MainQuest': 1.0})
            self.assertEqual(portable['quest_requests'], [
                {'command_id': 117440516, 'reference': 'road'},
                {'command_id': 117440513, 'reference': 'road',
                 'stage_reference': 'road_1'}])
            self.assertEqual([(item['kind_u32'], item['item_reference'],
                               item['amount'])
                              for item in portable['current_owner']['items']],
                             [(18, 812, 1000), (25, 1019, 1)])
            self.assertEqual(portable['calculated_diary']['pending'], [])
            self.assertEqual(portable['calculated_diary']['roots'], [{
                'key': 482, 'value_word': 0, 'flag_word': 1, 'selector': 255,
                'date_words': [1124, 5, 11], 'children': [483],
                'completed_children': [], 'end_date_words': None}])
            self.assertEqual(portable['calculated_diary_rows'], [{
                'key': 482, 'title': 'Дорога в Марвию',
                'descriptions': [
                    'Шурба-Хал живет в Марвии. Чтобы попасть в Марвию, '
                    'необходимо узнать, где находятся ворота, которые туда '
                    'ведут. '],
                'partition_word': 0, 'date_text': '11.05.1124'}])
            self.assertEqual(portable['walker'], {
                'level': 'l1_3', 'x': 3414, 'y': 643,
                'start': [3354, 643], 'step': 12})
            restart = writer['restart']
            self.assertIsNone(restart['page'])
            self.assertIsNone(restart['current_owner'])
            self.assertEqual(restart['committed_overrides'], {})
            self.assertEqual(restart['quest_requests'], [])
            self.assertIsNone(restart['calculated_diary'])
            self.assertEqual(restart['calculated_diary_rows'], [])
            self.assertIsNone(restart['closed_kind'])
            self.assertIsNone(restart['last_reply'])
            self.assertIsNone(restart['published'])

            env = {**os.environ, 'PYTHONPATH': os.path.join(ROOT, 'replay')}
            proc = subprocess.Popen(
                [sys.executable, '-m', 'replay.placed_terminal', '--walk',
                 '--resume-checkpoint', target],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, text=True, bufsize=1,
                cwd=ROOT, env=env)
            proc.stdin.write('inspect\nstatus\ndiary\ninspect\nopen\ninspect\n'
                             'diary\ninspect\nrestart\ninspect\nstatus\nopen\n')
            proc.stdin.flush()
            lines = []
            fresh = None
            while True:
                line = proc.stdout.readline()
                if not line:
                    break
                lines.append(line)
                if line.startswith('Choices:'):
                    fresh = re.findall(r'choose (\d+)=(\d+)', line)[0]
                    proc.stdin.write('choose %s\n' % fresh[0])
                    proc.stdin.flush()
                    break
            while True:
                line = proc.stdout.readline()
                if not line:
                    break
                lines.append(line)
                if 'Page 12711' in line:
                    break
            proc.stdin.write('quit\n')
            proc.stdin.flush()
            rest, err = proc.communicate(timeout=60)
            child_text = ''.join(lines) + rest
            self.assertEqual(Path(target).read_bytes(), before_bytes)
        self.assertEqual(proc.returncode, 0, err)
        self.assertIsNotNone(fresh)
        self.assertEqual(fresh[1], '13649')
        inspects = [json.loads(row[row.index('{'):])
                    for row in child_text.splitlines()
                    if '{"identity"' in row]
        self.assertEqual(len(inspects), 5)
        before_restart, after_restart = inspects[:4], inspects[4]
        for adjacent in before_restart[1:]:
            self.assertEqual(adjacent, before_restart[0])
        portable_child = {key: inspects[0][key] for key in portable}
        self.assertEqual(portable_child, portable)
        self.assertEqual(inspects[0]['walker'], writer['saved']['walker'])
        self.assertIsNone(inspects[0]['page'])
        self.assertTrue(inspects[0]['resumed'])
        self.assertEqual(after_restart['walker'], {
            'level': 'l1_3', 'x': 3354, 'y': 643,
            'start': [3354, 643], 'step': 12})
        self.assertIsNone(after_restart['calculated_diary'])
        self.assertEqual(after_restart['calculated_diary_rows'], [])
        self.assertIsNone(after_restart['current_owner'])
        self.assertEqual(after_restart['committed_overrides'], {})
        self.assertEqual(after_restart['quest_requests'], [])
        self.assertIsNone(after_restart['page'])
        self.assertEqual(child_text.count('root key=482'), 2)
        child_bodies = [body for body in diary_bodies(child_text)
                        if 'root key=482' in body]
        self.assertEqual(len(child_bodies), 2)
        self.assertEqual(child_bodies[0], child_bodies[1])
        self.assertEqual(child_bodies[0], rooted[0])
        self.assertIn('Page 12711', child_text)
        self.assertNotIn('Traceback', err)

    def test_ordinary_load_catalog_fault_preserves_spatial_state_and_retries(self):
        saved = PlacedTerminalSession(level='l1_3', target=(284, 68))
        earn(saved)
        with tempfile.TemporaryDirectory(dir=ROOT / 'runs') as directory:
            target = os.path.join(directory, 'walk.sav')
            saved.walk_save_position(target)
            before_bytes = Path(target).read_bytes()
            session = PlacedTerminalSession(level='l1_3', target=(284, 68))
            session.walk_enable()
            original = quest_registration.QuestCatalog.from_pak
            calls = []
            restored = []
            boundary = []
            state = {'before': None, 'after': None}

            def fail_once(pak):
                if not calls:
                    calls.append(1)
                    quest_registration.QuestCatalog.from_pak = original
                    restored.append(quest_registration.QuestCatalog.from_pak
                                    is original)
                    raise OSError('injected catalog source failure')
                return original(pak)

            class Driver:
                def __init__(self, out):
                    self.out = out
                    self.stage = 0
                    self.mark = 0
                    self.segments = []

                def _take(self, text):
                    segment = text[self.mark:]
                    self.mark = len(text)
                    self.segments.append(segment)
                    return segment

                def readline(self):
                    seg = self._take(self.out.getvalue())
                    if self.stage == 0:
                        state['before'] = frozen(session)
                        self.stage = 1
                        return 'load %s\n' % target
                    if self.stage == 1:
                        assert ('Refused: farewell walker diary source refused: '
                                'injected catalog source failure; state unchanged.'
                                in seg)
                        state['after'] = frozen(session)
                        assert Path(target).read_bytes() == before_bytes
                        self.stage = 2
                        return 'load %s\n' % target
                    if self.stage == 2:
                        assert 'Resumed committed: Kotar_povtor=1, ' \
                               'L1_Svetlograd_s1_MainQuest=1.' in seg
                        self.stage = 3
                        return 'inspect\n'
                    if self.stage == 3:
                        row = next(line for line in seg.splitlines()
                                   if line.startswith('{'))
                        boundary.append(json.loads(row))
                        self.stage = 4
                        return 'quit\n'
                    raise AssertionError('driver stage overflow')

            out = io.StringIO()
            with mock.patch.object(quest_registration.QuestCatalog, 'from_pak',
                                   side_effect=fail_once):
                code = session.run(stdin=Driver(out), stdout=out)
            self.assertEqual(code, 0)
            self.assertEqual(restored, [True])
            self.assertEqual(set(state['before']), FROZEN_KEYS)
            self.assertEqual(state['before'], state['after'])
            self.assertEqual(Path(target).read_bytes(), before_bytes)
            self.assertEqual((session.walker.x, session.walker.y), (3414, 643))
            self.assertEqual(session.calculated_diary.roots[0].children, (483,))
            self.assertEqual(boundary[0]['walker'], {
                'level': 'l1_3', 'x': 3414, 'y': 643,
                'start': [3354, 643], 'step': 12})
            self.assertNotIn('Traceback', out.getvalue())

    def test_named_refusals_preserve_spatial_state_and_bytes(self):
        session = PlacedTerminalSession(level='l1_3', target=(284, 68))
        session.walk_enable()
        session.walk_open()
        before = frozen(session)
        with tempfile.TemporaryDirectory(dir=ROOT / 'runs') as directory:
            sentinel = os.path.join(directory, 'sentinel.sav')
            Path(sentinel).write_bytes(b'SENTINEL-BYTES')
            before_path = session.checkpoint_path
            with self.assertRaisesRegex(PlacedSessionRefused,
                                        'cannot save while a page is open'):
                session.walk_save_position(sentinel)
            self.assertEqual(Path(sentinel).read_bytes(), b'SENTINEL-BYTES')
            self.assertEqual(session.checkpoint_path, before_path)
            self.assertEqual(frozen(session), before)

        with tempfile.TemporaryDirectory(dir=ROOT / 'runs') as directory:
            target = os.path.join(directory, 'direct.sav')
            direct = PlacedTerminalSession(level='l1_3', target=(284, 68))
            direct.open()
            direct.choose(13649)
            direct.choose(15021)
            direct.choose(13699)
            direct.save(target)
            before_bytes = Path(target).read_bytes()
            session.dismiss()
            before = frozen(session)
            with self.assertRaisesRegex(PlacedSessionRefused,
                                        'not a walker owner checkpoint'):
                session.walk_load_position(target)
            self.assertEqual(frozen(session), before)
            self.assertEqual(Path(target).read_bytes(), before_bytes)


if __name__ == '__main__':
    unittest.main()
