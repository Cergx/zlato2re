"""RE-C668: save after closing the priest conversation keeps Gryn's axe."""
import copy
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

SNAPSHOT = 'tests/fixtures/gryn_purchase_snapshot.json'


def _run_child(argv, script_lines, timeout=600):
    script = ('\n'.join(script_lines) + '\n').encode('utf-8')
    return subprocess.run(
        [sys.executable, '-B', '-m', 'replay.placed_terminal'] + argv,
        input=script, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        cwd=str(ROOT), timeout=timeout)


class KotarGrynWalkTradeSpeakerCheckpointTest(unittest.TestCase):
    def test_postclose_save_resumes_and_preserves_purchase(self):
        tmpdir = tempfile.mkdtemp(prefix='walk-trade-speaker-',
                                  dir=str(ROOT / 'runs'))
        base = Path(tmpdir).relative_to(ROOT)
        before_rel = (base / 'priest-before.sav.json').as_posix()
        post_rel = (base / 'priest-postclose.sav.json').as_posix()
        sale_rel = (base / 'priest-postsale.sav.json').as_posix()
        try:
            # Writer: earn Kotar route, buy axe 325 at Gryn, walk to the
            # priest, save BEFORE (schema 34), open page 5224, close with
            # reply 568, then save AT the priest (schema 35).
            writer = _run_child(
                ['--walk', '--level', 'l1_3', '--x', '284', '--y', '68',
                 '--trade-snapshot', SNAPSHOT],
                ['open', 'choose 1', 'choose 1', 'choose 1',
                 'exit-select tg_exit_L1_2.scr 28 2935',
                 'go L1_2.P388_Kojemyaka',
                 'open', 'trade-quote 325', 'choose 2', 'choose 1',
                 'trade-quote 325',
                 'trade-buy 325',
                 'go L0.P741_priest1',
                 'save ' + before_rel,
                 'open', 'choose 1',
                 'save ' + post_rel,
                 'quit'])
            wout = writer.stdout
            self.assertEqual(writer.returncode, 0, writer.stderr[-2000:])
            self.assertIn(b'Wallets: Hero 1000->720; Gryn 822->1102.', wout)
            endpoint = re.search(
                rb'Arrived: speaker=L0\.P741_priest1 source=\d+,\d+ '
                rb'endpoint=(\d+),(\d+) steps=\d+', wout)
            self.assertIsNotNone(endpoint, wout[-2000:])
            ex, ey = endpoint.group(1), endpoint.group(2)
            self.assertIn(b'Page 5224 (L0.P741_priest1)', wout)
            self.assertIn(b'Choice 1 -> reply 568.', wout)
            self.assertTrue((ROOT / post_rel).exists())
            post_sha = hashlib.sha256(
                (ROOT / post_rel).read_bytes()).hexdigest()

            # Reader: fresh process, ONLY the post-close save. Held loads:
            # own document resumes, the before document (merchant target)
            # refuses with state preserved, retry resumes again.
            reader = _run_child(
                ['--walk', '--resume-checkpoint', post_rel],
                ['map', 'inspect', 'inventory', 'quest-requests',
                 'trade-state',
                 'load ' + post_rel,
                 'trade-state',
                 'load ' + before_rel,
                 'trade-state',
                 'load ' + post_rel,
                 'trade-state',
                 'go L1_2.P388_Kojemyaka',
                 'open', 'choose 2', 'choose 1',
                 'trade-state', 'trade-quote 325', 'trade-buy 325',
                 'trade-state',
                 'trade-sell 325',
                 'save ' + sale_rel,
                 'load ' + sale_rel,
                 'trade-state',
                 'quit'])
            rout = reader.stdout
            self.assertEqual(reader.returncode, 0, reader.stderr[-2000:])
            self.assertNotIn(b'Traceback', reader.stderr)
            self.assertIn(b'Walker: x=' + ex + b' y=' + ey, rout)
            self.assertIn(b'nearest=L0.P741_priest1@289,59', rout)
            self.assertIn(b'L1_Svetlograd_s1_MainQuest', rout)
            self.assertIn(b'RS_StageEnable', rout)
            self.assertEqual(
                rout.count(b'kind=18 reference=812 amount=720'), 2)
            self.assertEqual(
                rout.count(b'kind=25 reference=1019 amount=1'), 2)
            self.assertEqual(rout.count(b'Resumed committed'), 3)
            self.assertEqual(
                rout.count(b'checkpoint does not match this walking '
                           b'invocation'), 1)
            self.assertIn(b'Hero owner=171 wallet=720', rout)
            self.assertIn(b'Gryn owner=138 wallet=1102', rout)
            self.assertIn(b'Arrived: speaker=L1_2.P388_Kojemyaka', rout)
            # Repeat purchase refused without mutation, then one sale.
            self.assertIn(
                b'trade purchase failed: captured instance is no longer '
                b'seller-owned; state unchanged.', rout)
            self.assertIn(b'instance=325 ref=491 x1 for 44', rout)
            self.assertIn(b'Hero 720->764; Gryn 1102->1058', rout)
            self.assertIn(b'revision=2', rout)
            self.assertEqual(hashlib.sha256(
                (ROOT / post_rel).read_bytes()).hexdigest(), post_sha)

            # Fresh process resumes the post-sale ledger at Gryn.
            seller = _run_child(
                ['--walk', '--resume-checkpoint', sale_rel],
                ['trade-state', 'map', 'quit'])
            self.assertEqual(seller.returncode, 0, seller.stderr[-2000:])
            self.assertIn(b'revision=2', seller.stdout)
            self.assertIn(b'Hero owner=171 wallet=764', seller.stdout)
            self.assertIn(b'Gryn owner=138 wallet=1058', seller.stdout)
            self.assertIn(b'nearest=L1_2.P388_Kojemyaka@238,266',
                          seller.stdout)

            # Substitution control: the before document cannot resume as
            # the priest-targeted invocation even with matching wallets.
            subst = _run_child(
                ['--walk', '--level', 'l1_2', '--x', '289', '--y', '59',
                 '--resume-checkpoint', before_rel],
                ['quit'])
            self.assertEqual(subst.returncode, 2)
            self.assertIn(b'destination does not match', subst.stderr)
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)

    def test_open_page_refusal_and_tamper_battery(self):
        tmpdir = tempfile.mkdtemp(prefix='walk-trade-speaker-neg-',
                                  dir=str(ROOT / 'runs'))
        base = Path(tmpdir).relative_to(ROOT)
        post_rel = (base / 'priest-postclose.sav.json').as_posix()
        sentinel_rel = (base / 'sentinel.sav.json').as_posix()
        sentinel = b'SENTINEL-DO-NOT-OVERWRITE'
        try:
            (ROOT / sentinel_rel).write_bytes(sentinel)
            # Open-page save refuses and never overwrites the sentinel;
            # after closing with reply 568 the save succeeds.
            writer = _run_child(
                ['--walk', '--level', 'l1_3', '--x', '284', '--y', '68',
                 '--trade-snapshot', SNAPSHOT],
                ['open', 'choose 1', 'choose 1', 'choose 1',
                 'exit-select tg_exit_L1_2.scr 28 2935',
                 'go L1_2.P388_Kojemyaka',
                 'open', 'trade-quote 325', 'choose 2', 'choose 1',
                 'trade-quote 325', 'trade-buy 325',
                 'go L0.P741_priest1',
                 'open',
                 'save ' + sentinel_rel,
                 'choose 1',
                 'save ' + post_rel,
                 'quit'])
            wout = writer.stdout
            self.assertEqual(writer.returncode, 0, writer.stderr[-2000:])
            self.assertEqual(
                wout.count(b'cannot save while a page is open'), 1)
            self.assertEqual((ROOT / sentinel_rel).read_bytes(), sentinel)
            self.assertTrue((ROOT / post_rel).exists())
            doc = json.loads((ROOT / post_rel).read_text(encoding='utf-8'))
            self.assertEqual(doc['schema'], 35)

            def resumed(path):
                return _run_child(
                    ['--walk', '--resume-checkpoint', path], ['map', 'quit'])

            ok = resumed(post_rel)
            self.assertEqual(ok.returncode, 0, ok.stderr[-500:])
            self.assertIn(b'Walker: x=', ok.stdout)

            tampers = {
                'walker-x': lambda d: d['walker'].__setitem__(
                    'x', d['walker']['x'] + 1),
                'merchant-pos': lambda d: d['walker'].__setitem__(
                    'merchant_position', [238, 267]),
                'merchant-id': lambda d: d['walker'].__setitem__(
                    'merchant_person_id', 'L1_2.P999_Nobody'),
                'entry-name': lambda d: d['entry'].__setitem__(
                    'name', 'Bogus_entry'),
                'identity-target': lambda d: d['identity'].__setitem__(
                    'target', [238, 266]),
                'walker-target': lambda d: d['walker'].__setitem__(
                    'target', [238, 266]),
                'schema34': lambda d: d.__setitem__('schema', 34),
                'revision0': lambda d: d['market'].__setitem__('revision', 0),
                'owner-money': lambda d: [
                    item.__setitem__('amount', item['amount'] + 1)
                    for item in d['owner']['items']
                    if item['item_reference'] == 812],
            }
            for name, mutate in tampers.items():
                with self.subTest(tamper=name):
                    tampered = copy.deepcopy(doc)
                    mutate(tampered)
                    rel = (base / ('tamper-%s.sav.json' % name)).as_posix()
                    (ROOT / rel).write_text(
                        json.dumps(tampered, sort_keys=True,
                                   ensure_ascii=False), encoding='utf-8')
                    refused = resumed(rel)
                    self.assertEqual(refused.returncode, 2,
                                     (name, refused.stdout[-400:],
                                      refused.stderr[-400:]))
                    self.assertNotIn(b'Walker:', refused.stdout)
                    self.assertIn(b'refused resume', refused.stderr)
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)

    def test_close_ownership_resave_and_held_load_guard(self):
        tmpdir = tempfile.mkdtemp(prefix='walk-trade-speaker-close-',
                                  dir=str(ROOT / 'runs'))
        base = Path(tmpdir).relative_to(ROOT)
        false_rel = (base / 'false-close.sav.json').as_posix()
        post_rel = (base / 'priest-postclose.sav.json').as_posix()
        again_rel = (base / 'priest-resaved.sav.json').as_posix()
        try:
            # Dismissing the priest page without choosing 568 must not
            # save on Gryn's stale reply; choosing 568 then saves.
            writer = _run_child(
                ['--walk', '--level', 'l1_3', '--x', '284', '--y', '68',
                 '--trade-snapshot', SNAPSHOT],
                ['open', 'choose 1', 'choose 1', 'choose 1',
                 'exit-select tg_exit_L1_2.scr 28 2935',
                 'go L1_2.P388_Kojemyaka',
                 'open', 'trade-quote 325', 'choose 2', 'choose 1',
                 'trade-quote 325', 'trade-buy 325',
                 'go L0.P741_priest1',
                 'open', 'dismiss',
                 'save ' + false_rel,
                 'open', 'choose 1',
                 'save ' + post_rel,
                 'quit'])
            wout = writer.stdout
            self.assertEqual(writer.returncode, 0, writer.stderr[-2000:])
            self.assertFalse((ROOT / false_rel).exists())
            self.assertIn(b'conversation closed at the current speaker',
                          wout)
            self.assertTrue((ROOT / post_rel).exists())

            # Fresh resume restores the closed-speaker marker: an
            # immediate save succeeds; held load refuses under an open
            # page and succeeds after dismiss; calculated diary rows
            # are installed by the load.
            reader = _run_child(
                ['--walk', '--resume-checkpoint', post_rel],
                ['save ' + again_rel,
                 'open',
                 'load ' + post_rel,
                 'dismiss',
                 'load ' + post_rel,
                 'diary',
                 'quit'])
            rout = reader.stdout
            self.assertEqual(reader.returncode, 0, reader.stderr[-2000:])
            self.assertTrue((ROOT / again_rel).exists())
            self.assertIn(
                b'cannot load while a page is open; dismiss it first',
                rout)
            self.assertEqual(rout.count(b'Resumed committed'), 1)
            self.assertIn(b'L1_Svetlograd_s1_MainQuest', rout)
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)

    def test_transactional_held_load_and_projection_replace(self):
        tmpdir = tempfile.mkdtemp(prefix='walk-trade-speaker-txn-',
                                  dir=str(ROOT / 'runs'))
        base = Path(tmpdir).relative_to(ROOT)
        post_rel = (base / 'priest-postclose.sav.json').as_posix()
        try:
            writer = _run_child(
                ['--walk', '--level', 'l1_3', '--x', '284', '--y', '68',
                 '--trade-snapshot', SNAPSHOT],
                ['open', 'choose 1', 'choose 1', 'choose 1',
                 'exit-select tg_exit_L1_2.scr 28 2935',
                 'go L1_2.P388_Kojemyaka',
                 'open', 'trade-quote 325', 'choose 2', 'choose 1',
                 'trade-quote 325', 'trade-buy 325',
                 'go L0.P741_priest1',
                 'open', 'choose 1',
                 'save ' + post_rel,
                 'quit'])
            self.assertEqual(writer.returncode, 0, writer.stderr[-2000:])
            doc = json.loads((ROOT / post_rel).read_text(encoding='utf-8'))
            self.assertEqual(doc['schema'], 35)
            good_xy = [doc['walker']['x'], doc['walker']['y']]

            # Direct-start tamper: entry dropped, origin moved to the
            # current XY, destination on a blocked cell (277,59).
            blocked = copy.deepcopy(doc)
            blocked['entry'] = None
            blocked['walker']['start'] = list(good_xy)
            blocked['walker']['x'] = 3330
            blocked['walker']['y'] = 535
            blocked_rel = (base / 'blocked-direct.sav.json').as_posix()
            (ROOT / blocked_rel).write_text(
                json.dumps(blocked, sort_keys=True, ensure_ascii=False),
                encoding='utf-8')
            # Empty-requests tamper: accepted bytes, empty progress.
            empty = copy.deepcopy(doc)
            empty['requests'] = []
            empty_rel = (base / 'empty-requests.sav.json').as_posix()
            (ROOT / empty_rel).write_text(
                json.dumps(empty, sort_keys=True, ensure_ascii=False),
                encoding='utf-8')

            reader = _run_child(
                ['--walk', '--resume-checkpoint', post_rel],
                ['load ' + blocked_rel,
                 'load ' + post_rel,
                 'map',
                 'diary',
                 'load ' + empty_rel,
                 'diary',
                 'quit'])
            rout = reader.stdout
            self.assertEqual(reader.returncode, 0, reader.stderr[-2000:])
            # The blocked refusal is late (after decode): the restart
            # origin must be untouched, so the good file still loads.
            self.assertEqual(rout.count(b'blocked or outside'), 1)
            self.assertEqual(rout.count(b'walker origin does not match'), 0)
            self.assertEqual(rout.count(b'Resumed committed'), 2)
            self.assertIn(b'root key=482', rout)
            # Empty-requests load replaces progress wholesale: the
            # previously installed diary is gone, not hybrid stale.
            self.assertIn(
                b'state: empty (no calculated diary installed by a close)',
                rout)
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    unittest.main()
