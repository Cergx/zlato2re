"""Behavioural tests for the temporary game-resource retention helper.

Removal requires explicit per-file accounting (a non-empty check id and
``finished: True``) plus a reproducible copy inside a project-writable temp
tree. Unknown purpose, unfinished or active checks, hardlinks, tracked files
and reparse points are always preserved and reported. Saves, screenshots and
modified resources never match.
"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from automation.disposable import (BASE, WORK, prune_reproducible_game_files,
                                   require_free_space)
from automation.host_paths import HostConfigError


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def finished(path, check='iteration-test'):
    return {str(path): {'check': check, 'finished': True}}


class PruneReproducibleGameFilesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=str(ROOT / 'runs'))
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        self.authoritative = base / 'authoritative'
        self.tree = base / 'run'
        write(self.authoritative / 'levels.pak', b'LEVELS' * 100)
        write(self.authoritative / 'Server.dll', b'DLL' * 100)
        write(self.authoritative / 'readme.txt', b'readme')

    def copy_levels(self):
        copy = self.tree / 'guarded' / 'Data' / 'levels.pak'
        write(copy, b'LEVELS' * 100)
        return copy

    def test_unaccounted_copies_are_preserved_even_with_apply(self):
        copy = self.copy_levels()
        result = prune_reproducible_game_files(
            self.tree, self.authoritative, apply=True)
        self.assertEqual(result['candidates'], [])
        self.assertEqual(result['removed'], [])
        self.assertTrue(copy.exists())
        self.assertIn('unaccounted',
                      [item['reason'] for item in result['unaccounted']])

    def test_finished_accounting_makes_exactly_that_copy_a_candidate(self):
        copy = self.copy_levels()
        other = self.tree / 'guarded' / 'Server.dll'
        write(other, b'DLL' * 100)
        result = prune_reproducible_game_files(
            self.tree, self.authoritative, accounted=finished(copy))
        self.assertEqual([Path(item['path']) for item in result['candidates']],
                         [copy])
        self.assertIn('unaccounted',
                      [item['reason'] for item in result['unaccounted']])

    def test_unfinished_check_keeps_the_copy(self):
        copy = self.copy_levels()
        accounted = {str(copy): {'check': 'iteration-live',
                                 'finished': False}}
        result = prune_reproducible_game_files(
            self.tree, self.authoritative, apply=True,
            accounted=accounted)
        self.assertEqual(result['removed'], [])
        self.assertTrue(copy.exists())
        self.assertIn('check-not-finished',
                      [item['reason'] for item in result['skipped']])

    def test_active_check_root_keeps_the_copy(self):
        copy = self.copy_levels()
        result = prune_reproducible_game_files(
            self.tree, self.authoritative, apply=True,
            accounted=finished(copy),
            active=(copy.parent.parent,))
        self.assertEqual(result['removed'], [])
        self.assertTrue(copy.exists())
        self.assertIn('check-active',
                      [item['reason'] for item in result['skipped']])

    def test_empty_check_id_is_unknown_purpose(self):
        copy = self.copy_levels()
        result = prune_reproducible_game_files(
            self.tree, self.authoritative, apply=True,
            accounted={str(copy): {'check': '  ', 'finished': True}})
        self.assertEqual(result['removed'], [])
        self.assertIn('unknown-purpose',
                      [item['reason'] for item in result['skipped']])

    def test_apply_removes_only_the_accounted_copy(self):
        copy = self.copy_levels()
        write(self.tree / 'guarded' / 'custom.pak', b'CUSTOM')
        write(self.tree / 'report.md', b'# report')
        write(self.tree / 'shots' / 'frame.png', b'PNG')
        write(self.tree / 'saves' / 'slot1.sav', b'SAVE')
        result = prune_reproducible_game_files(
            self.tree, self.authoritative, apply=True,
            accounted=finished(copy))
        self.assertFalse(copy.exists())
        self.assertEqual(len(result['removed']), 1)
        self.assertEqual(result['removed_bytes'],
                         (self.authoritative / 'levels.pak').stat().st_size)
        for kept in (self.tree / 'guarded/custom.pak',
                     self.tree / 'report.md',
                     self.tree / 'shots/frame.png',
                     self.tree / 'saves/slot1.sav'):
            self.assertTrue(kept.exists(), kept)

    def test_hardlinked_copy_is_skipped(self):
        link = self.tree / 'guarded' / 'Data' / 'levels.pak'
        link.parent.mkdir(parents=True)
        os.link(self.authoritative / 'levels.pak', link)
        result = prune_reproducible_game_files(
            self.tree, self.authoritative, apply=True,
            accounted=finished(link))
        self.assertEqual(result['removed'], [])
        self.assertIn('hardlink',
                      [item['reason'] for item in result['skipped']])
        self.assertTrue(link.exists())

    def test_git_tracked_copy_is_skipped(self):
        copy = self.copy_levels()
        tracked = {copy.relative_to(ROOT).as_posix()}
        result = prune_reproducible_game_files(
            self.tree, self.authoritative, apply=True, tracked=tracked,
            accounted=finished(copy))
        self.assertEqual(result['removed'], [])
        self.assertIn('git-tracked',
                      [item['reason'] for item in result['skipped']])
        self.assertTrue(copy.exists())

    def test_reparse_point_is_reported_and_not_traversed(self):
        outside = Path(self.tmp.name) / 'outside'
        write(outside / 'levels.pak', b'LEVELS' * 100)
        self.tree.mkdir(parents=True, exist_ok=True)
        link = self.tree / 'linked'
        try:
            os.symlink(outside, link, target_is_directory=True)
        except (OSError, NotImplementedError):
            created = subprocess.run(
                ['cmd', '/c', 'mklink', '/J', str(link), str(outside)],
                capture_output=True, text=True, encoding='oem',
                errors='replace')
            if created.returncode != 0:
                self.skipTest('neither symlink nor junction could be created')
        result = prune_reproducible_game_files(
            self.tree, self.authoritative, apply=True)
        self.assertEqual(result['removed'], [])
        self.assertIn('reparse-point',
                      [item['reason'] for item in result['skipped']])

    def test_authoritative_saves_and_screenshots_are_never_candidates(self):
        write(self.authoritative / 'Saves' / 'slot1.sav', b'SAVE' * 50)
        write(self.authoritative / 'Saves' / 'Hero.hero', b'HERO' * 50)
        write(self.authoritative / 'Screenshots' / 'Shot0000.bmp', b'BMP' * 50)
        copies = [self.tree / 'guarded' / 'Saves' / 'slot1.sav',
                  self.tree / 'guarded' / 'Saves' / 'Hero.hero',
                  self.tree / 'guarded' / 'Screenshots' / 'Shot0000.bmp']
        for path, data in zip(copies,
                              (b'SAVE' * 50, b'HERO' * 50, b'BMP' * 50)):
            write(path, data)
        accounted = {}
        for path in copies:
            accounted.update(finished(path))
        result = prune_reproducible_game_files(
            self.tree, self.authoritative, apply=True, accounted=accounted)
        self.assertEqual(result['candidates'], [])
        self.assertEqual(result['removed'], [])
        for kept in copies:
            self.assertTrue(kept.exists(), kept)

    def test_required_runtime_and_authoritative_roots_are_refused(self):
        for protected in (BASE, WORK, Path('C:/re/zlato2game')):
            with self.assertRaises((RuntimeError, HostConfigError)):
                prune_reproducible_game_files(protected, apply=False)

    def test_free_space_refusal_names_the_blocker(self):
        with mock.patch('automation.disposable.shutil.disk_usage') as usage:
            usage.return_value = mock.Mock(free=1000)
            with self.assertRaises(RuntimeError) as caught:
                require_free_space(ROOT, 10 ** 9)
        self.assertIn('insufficient free space', str(caught.exception))
        with mock.patch('automation.disposable.shutil.disk_usage') as usage:
            usage.return_value = mock.Mock(free=10 ** 10)
            self.assertEqual(
                require_free_space(ROOT, 10 ** 6)['required'],
                10 ** 6 + 256 * 1024 * 1024)


if __name__ == '__main__':
    unittest.main()
