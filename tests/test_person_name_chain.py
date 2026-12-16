"""Save child -> dynamic name -> person script -> runtime resource chain.

One chain per character, both from the slot1 save fixture:

  name_id (placed-child record, save_reader.load_hero_tail)
  -> dynamictechnames / dynamiclitnames (sdb.pak)
  -> scripts/persons/<tech>.scr (scripts.pak)
  -> res_name
  -> entity-list resource string of the loaded game

The chain is a TEMPLATE determination, not an instance proof: res_name is
shared by several person scripts (L0.M14_Ghost_Guard has three), so the
runtime resource alone cannot say which template an actor is.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for entry in (ROOT, os.path.join(ROOT, 'replay'), os.path.join(ROOT, 'automation')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from automation.host_paths import resolve_host_path  # noqa: E402
from pak_reader import Pak  # noqa: E402
from persons_template import load_person_template  # noqa: E402
from sdb_text import phrase_by_key  # noqa: E402
from save_reader import load_hero_tail, load_world  # noqa: E402

BASE = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
FIXTURE = os.path.join(HERE, 'fixtures', 'skirmish', 'ilon-turn-slot1.sav')

#: Runtime entity list of the loaded base slot1
#: (runs/native-l13-diff-20261216/live-run27/samples.json):
#: id 2 -> L0.P1044_Zemfira, id 3 -> L0.M14_Ghost_Guard.
RUNTIME_RESOURCE = {2: 'L0.P1044_Zemfira', 3: 'L0.M14_Ghost_Guard'}


class PersonNameChainTest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.sdb = Pak(os.path.join(BASE, 'sdb.pak'))
        cls.scripts = Pak(os.path.join(BASE, 'scripts.pak'))
        with open(FIXTURE, 'rb') as f:
            world = load_world(f.read())[1]
        cls.children = load_hero_tail(world).children

    def _chain(self, child):
        tech = phrase_by_key(
            self.sdb.read(r'sdb\persons\dynamictechnames.sdb'),
            child.name_id)
        display = phrase_by_key(
            self.sdb.read(r'sdb\persons\dynamiclitnames.sdb'),
            child.name_id)
        member = 'scripts\\persons\\%s.scr' % tech.lower()
        res_name = load_person_template(self.scripts, member)['res_name']
        return tech, display, member, res_name

    def test_both_characters_chain_to_the_runtime_resource(self):
        by_key = {c.name_id: c for c in self.children}
        ghost = self._chain(by_key[49])
        self.assertEqual(ghost[:2], ('L0.P357_Evil_Ghost', 'Илон'))
        self.assertEqual(ghost[2], 'scripts\\persons\\l0.p357_evil_ghost.scr')
        self.assertEqual(ghost[3], RUNTIME_RESOURCE[3])
        zem = self._chain(by_key[46])
        self.assertEqual(zem[:2], ('L2_1.P143_Zemfira', 'Земфира'))
        self.assertEqual(zem[2], 'scripts\\persons\\l2_1.p143_zemfira.scr')
        self.assertEqual(zem[3], RUNTIME_RESOURCE[2])

    def test_reverse_resource_mapping_is_not_unique(self):
        """res_name alone does not determine the person template.

        The forward direction is a function (one script -> one res_name);
        the reverse is not: 163 res_names are shared by 2+ scripts.
        Zemfira's resource has one candidate, the ghost guard's three -
        so a runtime resource string can never identify the template.
        """
        rev = {}
        for entry in self.scripts.entries:
            name = entry.name.lower()
            if not (name.startswith('scripts\\persons\\')
                    and name.endswith('.scr')):
                continue
            res_name = load_person_template(self.scripts, entry.name).get(
                'res_name')
            if res_name:
                rev.setdefault(res_name, []).append(name)
        self.assertEqual(
            sorted(x.split('\\')[-1] for x in rev['L0.M14_Ghost_Guard']),
            ['l0.m14_ghost_guard.scr', 'l0.p357_evil_ghost.scr',
             'new_l0.m14_ghost_guard.scr'])
        self.assertEqual(
            [x.split('\\')[-1] for x in rev['L0.P1044_Zemfira']],
            ['l2_1.p143_zemfira.scr'])
        self.assertGreater(sum(1 for v in rev.values() if len(v) > 1), 100)


if __name__ == '__main__':
    unittest.main()
