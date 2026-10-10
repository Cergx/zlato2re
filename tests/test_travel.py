"""Regression: read-only travel graph over the levels pak."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from travel import exits_from, load_exits  # noqa: E402


class TestTravel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.loadarea, cls.globalmap = load_exits()

    def test_distinct_script_shape(self):
        scripts = {e.script_name for e in self.loadarea}
        self.assertEqual(len(scripts), 175)
        self.assertTrue(all(e.target_level and e.entry for e in self.loadarea))

    def test_l1_3_exit_targets_l1_2(self):
        exits = exits_from('L1_3', self.loadarea)
        self.assertEqual(len(exits), 1)
        self.assertEqual(exits[0].target_level, 'L1_2')
        self.assertEqual(exits[0].entry, 'L1_2_e_L1_3')

    def test_entry_names_source_level(self):
        # Duplicate basenames across level dirs are distinct exits; the
        # entry suffix encodes the source. 294/300 resolve this way (the
        # rest are GM/a special entries).
        named = [e for e in self.loadarea
                 if e.source_level.lower() in e.entry.lower()]
        self.assertEqual(len(named), 294)

    def test_query_is_case_insensitive(self):
        self.assertEqual(exits_from('l1_3', self.loadarea),
                         exits_from('L1_3', self.loadarea))

    def test_unknown_level_has_no_exits(self):
        self.assertEqual(exits_from('NO_SUCH_LEVEL', self.loadarea), ())

    def test_globalmap_hooks_carry_no_destination(self):
        import os

        from automation.host_paths import resolve_host_path
        from pak_reader import Pak

        scripts = {e.script_name for e in self.globalmap}
        self.assertEqual(scripts, {'tg_exit_GM.scr'})
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        pak = Pak(os.path.join(base, 'levels.pak'))
        bodies = {pak.read(k).decode('cp1251', 'replace')
                  for k in pak.by_name
                  if k.split(chr(92))[-1].lower() == 'tg_exit_gm.scr'}
        self.assertEqual(len(bodies), 1)
        body = bodies.pop()
        self.assertIn('RS_GlobalMap()', body)
        self.assertNotIn('WD_LoadArea', body)


if __name__ == '__main__':
    unittest.main(verbosity=2)
