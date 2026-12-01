"""C475: paid L10_1 world-map entry/dismiss and scoped read fault."""
import contextlib
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _path in (ROOT, os.path.join(ROOT, 'replay')):
    if _path not in sys.path:
        sys.path.insert(0, _path)
PAID = os.path.join(ROOT, 'runs', 'c255-acq-20261121T000948Z-13404-338000',
                    'c342-shots', 'c342-paid2.journey')
OUT_DIR = os.path.join(ROOT, 'runs', 'iteration2622-c475')
ARGV = [sys.executable, '-m', 'replay.placed_terminal', '--walk',
        '--resume-checkpoint', PAID]
COMMANDS = ('inspect\nworldmap-go tg_exit_L10_2.scr\ninspect\n'
            'worldmap-go tg_exit_GM.scr\ninspect\nworldmap\n'
            'walk 1 0 1\nsave runs/iteration2622-c475/map-save.journey\n'
            'travel L10_2\ndismiss\ninspect\nwalk 1 0 1\ninspect\nquit\n')
FAULT_COMMANDS = ('worldmap-go tg_exit_GM.scr\ninspect\n'
                  'worldmap-go tg_exit_GM.scr\ninspect\ndismiss\n'
                  'inspect\nwalk 1 0 1\ninspect\nquit\n')


def rows(stdout):
    parsed = []
    for line in stdout.splitlines():
        if line.startswith('session> {'):
            parsed.append(json.loads(line.split('> ', 1)[1]))
    return parsed


class C475WorldMapTest(unittest.TestCase):
    def test_worldmap_entry_dismiss_and_fault(self):
        os.makedirs(OUT_DIR, exist_ok=True)
        before = hashlib.sha256(open(PAID, 'rb').read()).hexdigest()
        child = subprocess.run(ARGV, cwd=ROOT, text=True, input=COMMANDS,
                               capture_output=True, timeout=180)
        self.assertEqual(child.returncode, 0, child.stderr)
        self.assertIn('worldmap-go tg_exit_GM.scr', child.stdout)
        self.assertIn('World-map hook reached', child.stdout)
        self.assertIn('mask=hit', child.stdout)
        self.assertIn('Regions: 21 packaged rows', child.stdout)
        self.assertIn('Level pins:', child.stdout)
        self.assertIn('world map mode is active', child.stdout)
        self.assertIn('l10_1 world-map hook is exactly tg_exit_GM.scr',
                      child.stdout)
        self.assertFalse(os.path.exists(os.path.join(
            OUT_DIR, 'map-save.journey')))
        clean_rows = rows(child.stdout)
        self.assertEqual(len(clean_rows), 5)
        start, wrong, mapped, dismissed, stepped = clean_rows
        expected_scalars = {'L12_Colonel_povtor': 2.0,
                            'L13_female1_povtor': 1.0}
        self.assertEqual(start['identity']['level'], 'l10_1')
        self.assertEqual(start['identity']['entry_point']['name'],
                         'L10_1_e_L10_5')
        self.assertEqual([start['walker']['x'], start['walker']['y']],
                         [174, 1282])
        self.assertEqual(start['committed_overrides'], expected_scalars)
        owner = start['current_owner']
        self.assertEqual(owner['items'][0]['item_reference'], 812)
        self.assertEqual(owner['items'][0]['amount'], 995)
        self.assertEqual(owner['items'][1]['item_reference'], 532)
        self.assertEqual(start['script_owners'],
                         {'L10.P543_Anarchists_Agent': {'MON_1_0_1': 5}})
        self.assertEqual(start['quest_requests'], [])
        self.assertFalse(start['world_map_mode'])
        self.assertEqual(start['world_map_regions'], None)
        self.assertIsNone(start['page'])
        self.assertFalse(wrong['world_map_mode'])
        self.assertEqual([wrong['walker']['x'], wrong['walker']['y']],
                         [174, 1282])

        self.assertTrue(mapped['world_map_mode'])
        self.assertEqual(mapped['world_map_regions'], 21)
        self.assertEqual([mapped['walker']['x'], mapped['walker']['y']],
                         [2766, 1906])
        self.assertEqual(mapped['committed_overrides'], expected_scalars)
        self.assertEqual(mapped['current_owner'], owner)
        self.assertIsNone(mapped['page'])
        self.assertFalse(dismissed['world_map_mode'])
        self.assertEqual([dismissed['walker']['x'], dismissed['walker']['y']],
                         [2766, 1906])
        self.assertEqual(dismissed['committed_overrides'], expected_scalars)
        self.assertEqual([stepped['walker']['x'], stepped['walker']['y']],
                         [2778, 1906])
        self.assertEqual(stepped['committed_overrides'], expected_scalars)
        self.assertIsNone(stepped['page'])

        import sound_map
        real_loader = sound_map.load_region_names
        calls = {'count': 0}

        def fault_once(scripts):
            calls['count'] += 1
            if calls['count'] == 1:
                raise ValueError('injected world-map source refusal')
            return real_loader(scripts)

        sound_map.load_region_names = fault_once
        out = io.StringIO()
        old_stdin = sys.stdin
        try:
            sys.stdin = io.StringIO(FAULT_COMMANDS)
            with contextlib.redirect_stdout(out):
                import replay.placed_terminal as terminal
                code = terminal.main(['--walk', '--resume-checkpoint', PAID])
        finally:
            sound_map.load_region_names = real_loader
            sys.stdin = old_stdin
        self.assertEqual(code, 0)
        fault_out = out.getvalue()
        self.assertIn('injected world-map source refusal', fault_out)
        fault_rows = rows(fault_out)
        self.assertEqual(len(fault_rows), 4)
        retained, recovered, fault_dismissed, fault_step = fault_rows
        self.assertFalse(retained['world_map_mode'])
        self.assertEqual([retained['walker']['x'], retained['walker']['y']],
                         [2766, 1906])
        self.assertEqual(retained['committed_overrides'], expected_scalars)
        self.assertTrue(recovered['world_map_mode'])
        self.assertEqual(recovered['world_map_regions'], 21)
        self.assertFalse(fault_dismissed['world_map_mode'])
        self.assertEqual([fault_step['walker']['x'], fault_step['walker']['y']],
                         [2778, 1906])
        self.assertEqual(fault_step['committed_overrides'], expected_scalars)

        after = hashlib.sha256(open(PAID, 'rb').read()).hexdigest()
        self.assertEqual(after, before)
        pid = re.search(r'pid=(\d+)', child.stdout)
        manifest = {
            'argv': ARGV, 'commands': COMMANDS,
            'fault_commands': FAULT_COMMANDS,
            'pid': int(pid.group(1)) if pid else None,
            'clean_stdout': child.stdout, 'clean_stderr': child.stderr,
            'fault_stdout': fault_out, 'inspect': {
                'clean': clean_rows, 'fault': fault_rows},
            'saved_sha256': before, 'after_sha256': after,
            'files': {path: hashlib.sha256(open(
                os.path.join(ROOT, path), 'rb').read()).hexdigest()
                for path in ('replay/placed_terminal.py',
                             'tests/test_c475_worldmap.py')},
        }
        with open(os.path.join(OUT_DIR, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    unittest.main()
