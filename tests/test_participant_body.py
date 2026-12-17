"""Static participant bodies from the save's own appearance chain.

Pins:
  * the placed child -> person script -> res_name -> family chain resolves
    for Zemfira's child and REFUSES the family three scripts share (Ilon's);
  * the standing frame is pixel-identical to the established decoder and its
    geometry is the .pad action record's;
  * the skirmish join uses the save's dynamic lit-name id, follows the
    actor's current cell and produces no body for an incompatible save.

HONEST LIMITS: the actor label table is a port constant, and the standing
row/column (3/0) are demonstration choices - the sheet row order is not
recovered. The frame's alpha is binary here; the family's separate native
shadow sheet (persons\\<res>\\shadows\\*.csx) is a glyph atlas and is not
decoded.
"""
import os
import sys
import unittest

_TEST_DIR = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_TEST_DIR)
sys.path.insert(0, os.path.join(_ROOT, 'replay'))

import scene_render as sr                                          # noqa: E402
from participant_body import (ParticipantBodyError,                # noqa: E402
                              family_script_counts,
                              resolve_participant_body)
from save_reader import load_hero_tail, load_world                  # noqa: E402

SAVE = os.path.join(_ROOT, 'tests', 'fixtures', 'skirmish',
                    'rl5-viewer-slot1.sav')


class ParticipantBodyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scripts, cls.persons = sr._appearance_paks()
        cls.counts = family_script_counts(cls.scripts)
        with open(SAVE, 'rb') as handle:
            world = load_world(handle.read())[1]
        cls.children = load_hero_tail(world).children
        cls.by_name = {child.name: child for child in cls.children}

    def test_zemfira_child_resolves_to_her_unique_family(self):
        child = self.by_name['L2_1.P143_Zemfira']
        self.assertEqual(child.name_id, 46)
        self.assertEqual(self.counts['l0.p1044_zemfira'], 1)
        body = resolve_participant_body('zem', child.name, self.persons,
                                        self.scripts, self.counts)
        self.assertEqual(body.res_name, 'L0.P1044_Zemfira')
        self.assertEqual(body.family, 'l0.p1044_zemfira')
        self.assertEqual(body.classification, 'PORT_ONLY')
        # the standing frame: .pad record geometry, row 3 column 0 chosen
        self.assertEqual((body.cols, body.rows), (12, 5))
        self.assertEqual(body.frame.size, (30, 86))
        self.assertEqual((body.row, body.column, body.cell), (3, 0, 36))
        self.assertEqual(body.duration_ms, 85)
        self.assertEqual(body.anchor, (15, 86))
        # the packaged chain, member by member
        self.assertEqual(body.chain[0],
                         r'scripts\persons\l2_1.p143_zemfira.scr')
        self.assertEqual(body.chain[1], 'res_name: -> L0.P1044_Zemfira')
        self.assertIn(r'persons\l0.p1044_zemfira\l0.p1044_zemfira.pad',
                      body.chain)
        # pixel-identical to the established decoder
        expected = sr.person_frame(self.persons, 'l0.p1044_zemfira',
                                   anim='tb_stay', cell=36)
        self.assertEqual(list(body.frame.getdata()),
                         list(expected.getdata()))
        # binary transparency: no partial-alpha shadow inside the frame
        self.assertEqual({px[3] for px in body.frame.getdata()}, {0, 255})

    def test_shared_family_is_refused_not_guessed(self):
        child = self.by_name['L0.P357_Evil_Ghost']
        self.assertEqual(self.counts['l0.m14_ghost_guard'], 3)
        with self.assertRaises(ParticipantBodyError) as caught:
            resolve_participant_body('ilon', child.name, self.persons,
                                     self.scripts, self.counts)
        self.assertIn('declared by 3 person scripts',
                      str(caught.exception))

    def test_unknown_person_script_is_refused(self):
        with self.assertRaises(ParticipantBodyError):
            resolve_participant_body('nobody', 'L9.P1_Nobody', self.persons,
                                     self.scripts, self.counts)

    def test_skirmish_join_uses_the_saves_name_id(self):
        from input_play import skirmish_participant_bodies
        sk = {'state': {'positions': {'hero': (73, 81), 'zem': (70, 81),
                                      'ilon': (73, 78)}}}
        saved = {'saved_children': self.children}
        bodies, refusals = skirmish_participant_bodies(
            saved, sk, self.persons, self.scripts)
        self.assertEqual(set(bodies), {'zem'})
        self.assertEqual(bodies['zem']['world_position'],
                         (70 * 12 + 6, 81 * 9 + 4))
        self.assertEqual(bodies['zem']['family'], 'l0.p1044_zemfira')
        self.assertIn('ilon', refusals)
        self.assertIn('declared by 3 person scripts', refusals['ilon'])
        # an incompatible save: no matching child, no body, the reason kept
        bodies, refusals = skirmish_participant_bodies(
            {'saved_children': ()}, sk, self.persons, self.scripts)
        self.assertEqual(bodies, {})
        self.assertEqual(set(refusals), {'zem', 'ilon'})
        # the body follows the actor's CURRENT cell, and an actor without a
        # cell draws nothing at all
        moved = {'state': {'positions': {'hero': (73, 81),
                                         'zem': (66, 77), 'ilon': None}}}
        bodies, refusals = skirmish_participant_bodies(
            saved, moved, self.persons, self.scripts)
        self.assertEqual(bodies['zem']['world_position'],
                         (66 * 12 + 6, 77 * 9 + 4))
        self.assertNotIn('ilon', refusals)


if __name__ == '__main__':
    unittest.main()
