"""Static participant bodies from the save's own appearance chain.

Pins:
  * the placed child -> person script -> res_name -> family chain resolves
    for Zemfira's child AND for Ilon's, whose family three scripts share:
    the reverse count is the diagnostic family_scripts, not a refusal;
  * two records of one family keep their own identities;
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

import numpy as np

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

    def test_shared_family_is_a_diagnostic_not_a_refusal(self):
        """The binding is the FORWARD one, so a shared family resolves.

        L0.M14_Ghost_Guard is declared by three person scripts. That makes
        the REVERSE lookup ambiguous, but this child's person id names its
        own script, and that script declares exactly one res_name - so the
        family is decided. The reverse count is kept as family_scripts.
        """
        child = self.by_name['L0.P357_Evil_Ghost']
        self.assertEqual(self.counts['l0.m14_ghost_guard'], 3)
        body = resolve_participant_body('ilon', child.name, self.persons,
                                        self.scripts, self.counts)
        self.assertEqual(body.family, 'l0.m14_ghost_guard')
        self.assertEqual(body.res_name, 'L0.M14_Ghost_Guard')
        self.assertEqual(body.family_scripts, 3)
        # the standing frame pinned independently: grid, size, timing,
        # content box and opaque pixel count
        self.assertEqual((body.cols, body.rows), (12, 5))
        self.assertEqual(body.frame.size, (61, 94))
        self.assertEqual(body.duration_ms, 85)
        self.assertEqual(body.frame.getbbox(), (1, 5, 55, 89))
        alpha = body.frame.getchannel('A')
        self.assertEqual(sum(alpha.histogram()[1:]), 1489)
        self.assertEqual(alpha.getextrema(), (0, 255))

    def test_two_records_of_one_family_keep_their_identities(self):
        """Two person records may resolve to the same family - never merged.

        The evil-ghost placement and the generic guard script both declare
        L0.M14_Ghost_Guard. Each body keeps its own person id, and the
        skirmish join binds each actor through its own save child, so their
        cells stay separate.
        """
        first = resolve_participant_body('a', 'L0.P357_Evil_Ghost',
                                         self.persons, self.scripts,
                                         self.counts)
        second = resolve_participant_body('b', 'L0.M14_Ghost_Guard',
                                          self.persons, self.scripts,
                                          self.counts)
        self.assertEqual(first.family, second.family)
        self.assertEqual(first.family_scripts, second.family_scripts)
        self.assertNotEqual(first.person_id, second.person_id)
        self.assertEqual((first.actor, second.actor), ('a', 'b'))

    def test_unknown_person_script_is_refused(self):
        with self.assertRaises(ParticipantBodyError):
            resolve_participant_body('nobody', 'L9.P1_Nobody', self.persons,
                                     self.scripts, self.counts)

    def test_missing_family_is_refused(self):
        """A script naming a family the archives do not ship: refusal.

        The resolver must not raise the presentation-internal error into
        the Viewer: the participant keeps its marker instead.
        """
        class _FakePak:
            def __init__(self, files):
                self.files = files
                self.by_name = list(files)

            def read(self, name):
                return self.files[name]

        scripts = _FakePak({
            'scripts' + chr(92) + 'persons' + chr(92) + 'l9.p1_nobody.scr':
                b'res_name: "L9.P404_Nobody"\r\n'})
        with self.assertRaises(ParticipantBodyError) as caught:
            resolve_participant_body('x', 'L9.P1_Nobody', self.persons,
                                     scripts, {})
        self.assertIn('missing .pad descriptor', str(caught.exception))

    def test_skirmish_join_uses_the_saves_name_id(self):
        from input_play import skirmish_participant_bodies
        sk = {'state': {'positions': {'hero': (73, 81), 'zem': (70, 81),
                                      'ilon': (73, 78)}}}
        saved = {'saved_children': self.children}
        bodies, refusals = skirmish_participant_bodies(
            saved, sk, self.persons, self.scripts)
        self.assertEqual(refusals, {})
        self.assertEqual(set(bodies), {'zem', 'ilon'})
        self.assertEqual(bodies['zem']['world_position'],
                         (70 * 12 + 6, 81 * 9 + 4))
        self.assertEqual(bodies['zem']['family'], 'l0.p1044_zemfira')
        self.assertEqual(bodies['ilon']['world_position'],
                         (73 * 12 + 6, 78 * 9 + 4))
        self.assertEqual(bodies['ilon']['family'], 'l0.m14_ghost_guard')
        self.assertEqual(bodies['ilon']['family_scripts'], 3)
        # The children's order is not an identity: reversing the tuple
        # changes no body, cell or family.
        reversed_bodies, reversed_refusals = skirmish_participant_bodies(
            {'saved_children': tuple(reversed(self.children))},
            sk, self.persons, self.scripts)
        self.assertEqual(reversed_refusals, {})
        self.assertEqual(
            {actor: (body['person_id'], body['world_position'])
             for actor, body in reversed_bodies.items()},
            {actor: (body['person_id'], body['world_position'])
             for actor, body in bodies.items()})
        # an incompatible save: no matching child, no body, the reason kept
        bodies, refusals = skirmish_participant_bodies(
            {'saved_children': ()}, sk, self.persons, self.scripts)
        self.assertEqual(bodies, {})
        self.assertEqual(set(refusals), {'zem', 'ilon'})
        # an ambiguous choice: two children carry the same lit-name id
        from collections import namedtuple
        Child = namedtuple('Child', 'name name_id')
        bodies, refusals = skirmish_participant_bodies(
            {'saved_children': (Child('L2_1.P143_Zemfira', 46),
                                Child('L0.P1044_Zemfira', 46))},
            sk, self.persons, self.scripts)
        self.assertEqual(bodies, {})
        self.assertIn('no unique placed child', refusals['zem'])
        self.assertIn('no unique placed child', refusals['ilon'])
        # the body follows the actor's CURRENT cell, and an actor without a
        # cell draws nothing at all
        moved = {'state': {'positions': {'hero': (73, 81),
                                         'zem': (66, 77), 'ilon': None}}}
        bodies, refusals = skirmish_participant_bodies(
            saved, moved, self.persons, self.scripts)
        self.assertEqual(bodies['zem']['world_position'],
                         (66 * 12 + 6, 77 * 9 + 4))
        self.assertNotIn('ilon', refusals)


    def test_reaction_direction_is_the_reversed_attack_model(self):
        # the vector is target -> shooter (the shot vector negated once at
        # record time), folded with the SAME five-row model as the attack:
        # heading is never read. Control route: (-51, 49) -> r3 straight.
        from participant_body import reaction_direction
        self.assertEqual(reaction_direction((-51, 49), 5), (3, False))
        self.assertEqual(reaction_direction((51, -49), 5), (1, True))
        self.assertIsNone(reaction_direction((0, 0), 5))
        self.assertIsNone(reaction_direction(None, 5))

    def test_reaction_body_is_the_target_suffer_with_pad_support(self):
        from participant_body import resolve_participant_reaction
        child = self.by_name['L0.P357_Evil_Ghost']
        body = resolve_participant_reaction(
            'ilon', child.name, self.persons, self.scripts, self.counts,
            (-51, 49), 5, pad_support=True)
        self.assertEqual(body.anim, 'suffer')
        self.assertEqual((body.row, body.column), (3, 5))
        self.assertEqual((body.cols, body.rows), (12, 5))
        self.assertEqual(body.frame.size, (75, 97))
        self.assertEqual(body.anchor, (38, 83))
        self.assertEqual(body.duration_ms, 85)
        self.assertFalse(body.mirrored)
        # the mirror is applied once: W - ax of the frame's own width
        mirrored = resolve_participant_reaction(
            'ilon', child.name, self.persons, self.scripts, self.counts,
            (51, -49), 5, pad_support=True)
        self.assertEqual((mirrored.row, mirrored.mirrored), (1, True))
        self.assertEqual(mirrored.anchor, (75 - 38, 83))
        # a zero vector refuses instead of guessing a direction
        with self.assertRaises(ParticipantBodyError):
            resolve_participant_reaction(
                'ilon', child.name, self.persons, self.scripts,
                self.counts, (0, 0), 5, pad_support=True)

    def test_the_death_sheet_metadata_is_the_resources(self):
        # die: 16x5, 148x142, PAD (104, 82), 85 ms - read from its own
        # record; the opaque table after the fit at support (706, 412)
        # and 16 distinct RGBA frames.
        from PIL import Image
        from participant_body import (attack_direction,
                                      resolve_participant_reaction)
        child = self.by_name['L0.P357_Evil_Ghost']
        body = resolve_participant_reaction(
            'ilon', child.name, self.persons, self.scripts, self.counts,
            (0, 27), 15, pad_support=True, anim='die')
        self.assertEqual(body.anim, 'die')
        self.assertEqual((body.cols, body.rows), (16, 5))
        self.assertEqual(body.frame.size, (148, 142))
        self.assertEqual(body.anchor, (104, 82))
        self.assertEqual(body.duration_ms, 85)
        self.assertEqual((body.row, body.mirrored), (4, False))
        # the hero's own sheet in the same shot direction: r0 straight
        self.assertEqual(attack_direction((0, -27), 5), (0, False))
        support, size = (706, 412), (629, 472)

        def fitted(cell, ax, ay):
            canvas = np.zeros((768, 1024, 4), dtype=np.uint8)
            x0, y0 = support[0] - ax, support[1] - ay
            canvas[y0:y0 + cell.shape[0], x0:x0 + cell.shape[1]] = cell
            return np.asarray(Image.fromarray(canvas, 'RGBA').resize(
                size, Image.NEAREST))

        frames = [fitted(self._raw_person_cell('l0.m14_ghost_guard', 'die',
                                              4, c), 104, 82)
                  for c in range(16)]
        self.assertEqual([int((f[..., 3] > 0).sum()) for f in frames],
                         [629, 667, 651, 658, 673, 707, 711, 725, 764, 716,
                          593, 527, 596, 622, 608, 611])
        self.assertEqual(len({f.tobytes() for f in frames}), 16)

    def _raw_person_cell(self, family, anim, row, column):
        """One cell cut from the raw CSX by the .pad grid, independently."""
        back = chr(92)
        member = (back.join(['persons', family, 'animation',
                             anim + '.csx']))
        from csx import decode
        sheet = decode(self.persons.read(member))
        cols, rows, w, h, _dur = sr.pad_record(self.persons, family, anim)
        cell_w, cell_h = sheet.width // cols, sheet.height // rows
        x0, y0 = column * cell_w, row * cell_h
        out = np.zeros((cell_h, cell_w, 4), dtype=np.uint8)
        for yy in range(cell_h):
            for xx in range(cell_w):
                value = sheet.pixels[(y0 + yy) * sheet.width + x0 + xx]
                if value < 0:
                    continue
                out[yy, xx] = sheet.rgba(x0 + xx, y0 + yy)
        return out

    def test_reaction_sheet_numbers_are_independent(self):
        # The fixed acceptance numbers of the suffer row, r3, at support
        # (706, 436): the opaque table, 12 distinct frames with a minimum
        # pairwise gap, and how much of the ordinary stance stays open
        # under each column. c0 repeats the stance's silhouette exactly
        # while its RGBA differs - under c0 the stance cannot be told
        # apart, and that exception is stated, not hidden.
        from PIL import Image
        family = 'l0.m14_ghost_guard'
        support, size = (706, 436), (629, 472)

        def fitted(cell, ax, ay):
            canvas = np.zeros((768, 1024, 4), dtype=np.uint8)
            x0, y0 = support[0] - ax, support[1] - ay
            canvas[y0:y0 + cell.shape[0], x0:x0 + cell.shape[1]] = cell
            return np.asarray(Image.fromarray(canvas, 'RGBA').resize(
                size, Image.NEAREST))

        frames = [fitted(self._raw_person_cell(family, 'suffer', 3, c),
                         38, 83) for c in range(12)]
        self.assertEqual([int((f[..., 3] > 0).sum()) for f in frames],
                         [553, 578, 572, 577, 585, 577, 578, 557, 549,
                          541, 542, 549])
        self.assertEqual(len({f.tobytes() for f in frames}), 12)
        gaps = [int(((frames[a] != frames[b]).any(axis=2)).sum())
                for a in range(12) for b in range(a + 1, 12)]
        self.assertEqual(min(gaps), 466)
        stay = fitted(self._raw_person_cell(family, 'tb_stay', 3, 0),
                      36, 80)
        stay_alpha = stay[..., 3] > 0
        self.assertEqual(
            [int((stay_alpha & ~(f[..., 3] > 0)).sum()) for f in frames],
            [0, 94, 151, 159, 136, 121, 97, 83, 60, 69, 70, 37])
        # the c0 exception, measured
        self.assertTrue(((frames[0][..., 3] > 0) == stay_alpha).all())
        self.assertEqual(int((frames[0] != stay).any(axis=2).sum()), 339)

    def test_bodies_substitute_the_reaction_for_the_target_only(self):
        from input_play import skirmish_participant_bodies
        sk = {'state': {'positions': {'hero': (69, 86), 'zem': (70, 81),
                                      'ilon': (73, 81)}}}

        class Walker(object):
            cell = (73, 81)
            float_world = (882.0, 730.0)
            moving = False
            stopped = 'in-range'
        sk['npc_movement'] = {'ilon': Walker()}
        saved = {'saved_children': self.children,
                 'hero_attack': {'reaction_target': 'ilon',
                                 'reaction_vector': (-51, 49),
                                 'target_column': 5, 'column': 5}}
        bodies, refusals = skirmish_participant_bodies(
            saved, sk, self.persons, self.scripts, pad_support=True)
        self.assertEqual(refusals, {})
        self.assertEqual(bodies['ilon']['action'], 'suffer')
        self.assertEqual((bodies['ilon']['row'], bodies['ilon']['column']),
                         (3, 5))
        # exactly one participant, at its own executed point
        self.assertEqual(bodies['ilon']['world_position'], (882.0, 730.0))
        self.assertEqual(bodies['zem']['action'], 'tb_stay')
        # no record, no reaction: the ordinary stance stays
        bodies, _refusals = skirmish_participant_bodies(
            {'saved_children': self.children}, sk, self.persons,
            self.scripts, pad_support=True)
        self.assertEqual(bodies['ilon']['action'], 'tb_stay')

    def test_declared_profile_is_reconciled_with_the_sheet(self):
        from unittest import mock
        import participant_body
        from participant_body import (DECLARED_ACTION_PROFILE,
                                      declared_action_columns,
                                      reconcile_action_profile,
                                      resolve_participant_reaction)
        child = self.by_name['L0.P357_Evil_Ghost']
        self.assertEqual(declared_action_columns(child.name, 'die'), 16)
        # never spread to another action of the same participant
        self.assertIsNone(declared_action_columns(child.name, 'suffer'))
        self.assertIsNone(declared_action_columns('L0.Other', 'die'))
        # the real sheet agrees
        reconcile_action_profile(child.name, 'l0.m14_ghost_guard', 'die', 16)
        # a wrong family or a wrong count is refused
        with self.assertRaises(ParticipantBodyError):
            reconcile_action_profile(child.name, 'l0.other_family', 'die', 16)
        with self.assertRaises(ParticipantBodyError):
            reconcile_action_profile(child.name, 'l0.m14_ghost_guard',
                                     'die', 15)
        # the reconciliation runs inside the real reaction resolve
        with mock.patch.dict(DECLARED_ACTION_PROFILE,
                             {(child.name, 'die'):
                              ('l0.m14_ghost_guard', 15)}):
            with self.assertRaises(ParticipantBodyError):
                resolve_participant_reaction(
                    'ilon', child.name, self.persons, self.scripts,
                    self.counts, (0, 27), 15, pad_support=True, anim='die')

    def test_the_compositor_never_changes_the_display_length(self):
        # The presentation's length is fixed at publication: composing the
        # bodies must not overwrite it, whether the frame resolves fresh
        # or from the shared cache.
        from input_play import skirmish_participant_bodies
        sk = {'state': {'positions': {'hero': (69, 86), 'ilon': (73, 81)}}}
        saved = {'saved_children': self.children,
                 'hero_attack': {'reaction_target': 'ilon',
                                 'reaction_vector': (0, 27),
                                 'target_column': 15, 'column': 15,
                                 'target_anim': 'die',
                                 'target_columns': 3}}
        bodies, refusals = skirmish_participant_bodies(
            saved, sk, self.persons, self.scripts, pad_support=True)
        self.assertEqual(refusals, {})
        # the body really resolved, so the check is not vacuous
        self.assertEqual(bodies['ilon']['action'], 'die')
        self.assertEqual(saved['hero_attack']['target_columns'], 3)

    def test_a_transient_c0_refusal_keeps_the_declared_length(self):
        # One picture refusing at c0 is not corrupt metadata: the declared
        # length stays, the reason is shown, and the next column retries
        # and resolves. Unknown metadata (no declaration) is the separate
        # safe case pinned by the controller timeline test.
        from unittest import mock
        import participant_body
        from input_play import skirmish_participant_bodies
        sk = {'state': {'positions': {'hero': (69, 86), 'ilon': (73, 81)}}}
        saved = {'saved_children': self.children,
                 'hero_attack': {'reaction_target': 'ilon',
                                 'reaction_vector': (0, 27),
                                 'target_column': 0, 'column': 0,
                                 'target_anim': 'die',
                                 'target_columns': 16}}
        real = participant_body.resolve_participant_reaction
        calls = []

        def flaky(*a, **k):
            calls.append(a[6])
            if len(calls) == 1:
                raise ParticipantBodyError('transient c0 read error')
            return real(*a, **k)

        with mock.patch.object(participant_body,
                               'resolve_participant_reaction', flaky):
            bodies, _refusals = skirmish_participant_bodies(
                saved, sk, self.persons, self.scripts, pad_support=True)
            self.assertEqual(saved['hero_attack']['target_columns'], 16)
            self.assertIn('transient c0 read error',
                          bodies['ilon']['walk_reason'])
            saved['hero_attack']['target_column'] = 1
            saved['hero_attack']['column'] = 1
            bodies, refusals = skirmish_participant_bodies(
                saved, sk, self.persons, self.scripts, pad_support=True)
            self.assertEqual(refusals, {})
            self.assertEqual(bodies['ilon']['action'], 'die')
            self.assertEqual(saved['hero_attack']['target_columns'], 16)

    def test_a_cached_reaction_refusal_retries_on_the_next_column(self):
        from unittest import mock
        import input_play
        from input_play import skirmish_participant_bodies
        import participant_body
        # the shared per-archive cache is module-level: start empty so an
        # earlier test's resolved frame cannot hide the injected refusal
        input_play._PARTICIPANT_BODIES_CACHE.clear()
        sk = {'state': {'positions': {'hero': (69, 86), 'ilon': (73, 81)}}}
        saved = {'saved_children': self.children,
                 'hero_attack': {'reaction_target': 'ilon',
                                 'reaction_vector': (-51, 49),
                                 'target_column': 0, 'column': 0}}
        real = participant_body.resolve_participant_reaction
        calls = []

        def flaky(*a, **k):
            calls.append(a[6])  # the requested column
            if len(calls) == 1:
                raise ParticipantBodyError('transient read error')
            return real(*a, **k)

        with mock.patch.object(participant_body,
                               'resolve_participant_reaction', flaky):
            bodies, refusals = skirmish_participant_bodies(
                saved, sk, self.persons, self.scripts, pad_support=True)
            self.assertEqual(bodies['ilon']['action'], 'tb_stay')
            self.assertIn('transient read error',
                          bodies['ilon']['walk_reason'])
            # the same column is a cached refusal, not a re-read
            skirmish_participant_bodies(saved, sk, self.persons,
                                        self.scripts, pad_support=True)
            self.assertEqual(len(calls), 1)
            # the next column retries and succeeds: no poisoned cache
            saved['hero_attack']['column'] = 1
            saved['hero_attack']['target_column'] = 1
            bodies, refusals = skirmish_participant_bodies(
                saved, sk, self.persons, self.scripts, pad_support=True)
            self.assertEqual(refusals, {})
            self.assertEqual(bodies['ilon']['action'], 'suffer')
            self.assertEqual(len(calls), 2)
            # A NEW command dict (same target, vector, archives) with c0:
            # the refusal belongs to the old command and is retried, so
            # c0,c1,c0,c1 is tb_stay,suffer,suffer,suffer with one loader
            # call per distinct column load ([0, 1, 0] - c1 stays cached)
            for column, expected in ((0, 'suffer'), (1, 'suffer')):
                saved['hero_attack'] = {'reaction_target': 'ilon',
                                        'reaction_vector': (-51, 49),
                                        'column': column,
                                        'target_column': column}
                bodies, _refusals = skirmish_participant_bodies(
                    saved, sk, self.persons, self.scripts, pad_support=True)
                self.assertEqual(bodies['ilon']['action'], expected, column)
            self.assertEqual(calls, [0, 1, 0])

    def test_the_body_follows_the_executed_sub_cell_position(self):
        from input_play import skirmish_participant_bodies
        from ground_movement import ParticipantWalker

        class Walker(object):
            cell = (73, 81)
            float_world = (882.0, 730.0)
            moving = False
            stopped = 'in-range'

        sk = {'state': {'positions': {'hero': (69, 86), 'zem': (70, 81),
                                      'ilon': (73, 81)}},
              'npc_movement': {'ilon': Walker()}}
        bodies, _refusals = skirmish_participant_bodies(
            {'saved_children': self.children}, sk, self.persons, self.scripts)
        # the walker stopped at y 730 while the cell centre is 733: the body
        # keeps the executed position, no three-pixel jump on the redraw
        self.assertEqual(bodies['ilon']['world_position'], (882.0, 730.0))
        self.assertTrue(bodies['ilon']['walker_bound'])
        self.assertEqual(bodies['zem']['world_position'], (70 * 12 + 6,
                                                          81 * 9 + 4))
        # the logical cell is unchanged
        self.assertEqual(sk['state']['positions']['ilon'], (73, 81))
        # a walker bound to another cell never moves this body
        Walker.cell = (70, 81)
        bodies, _refusals = skirmish_participant_bodies(
            {'saved_children': self.children}, sk, self.persons, self.scripts)
        self.assertEqual(bodies['ilon']['world_position'],
                         (73 * 12 + 6, 81 * 9 + 4))
        self.assertFalse(bodies['ilon']['walker_bound'])


    def test_opposite_walk_directions_are_not_the_same_frame(self):
        from participant_body import walk_direction
        # H: up-axis start, rotating through the left side (PORT_ONLY)
        self.assertEqual(walk_direction((0, -1), 9), (0, False))   # up
        self.assertEqual(walk_direction((0, 1), 9), (8, False))    # down
        self.assertEqual(walk_direction((-1, 0), 9), (4, False))   # left
        self.assertEqual(walk_direction((1, 0), 9), (4, True))     # right
        # opposite diagonals never collapse
        self.assertNotEqual(walk_direction((1, 1), 9),
                            walk_direction((-1, -1), 9))
        self.assertNotEqual(walk_direction((1, -1), 9),
                            walk_direction((-1, 1), 9))
        # the one strong saved-capture identification: left and down
        self.assertEqual(walk_direction((-12, 3), 9), (5, False))
        # zero velocity and rows the sheet does not have are refused
        self.assertIsNone(walk_direction((0, 0), 9))
        self.assertIsNone(walk_direction((0, 1), 5))

    def test_walk_frame_policy_is_port_only(self):
        from participant_body import (WALK_ANIM, resolve_participant_body,
                                      walk_cell, walk_direction)
        child = self.by_name['L0.P357_Evil_Ghost']
        standing = resolve_participant_body(
            'ilon', child.name, self.persons, self.scripts, self.counts)
        self.assertEqual(standing.anim, 'tb_stay')
        self.assertEqual((standing.cols, standing.rows), (12, 5))
        # the measured route moves down, velocity (0, 2); the fold is the
        # PORT_ONLY model (the row order is not recovered)
        self.assertEqual(walk_direction((0, 2), 9), (8, False))
        self.assertEqual(walk_direction((0, -2), 9), (0, False))
        self.assertEqual(walk_direction((2, 0), 9), (4, True))
        self.assertIsNone(walk_direction((0, 0), 9))
        self.assertEqual(walk_cell(self.persons, standing.family, (0, 1), 7),
                         (8, 7, False))
        # the phase is the participant's OWN step count: 19 and 7 are the
        # same column, a refresh count never enters it
        self.assertEqual(walk_cell(self.persons, standing.family, (0, 1), 19),
                         (8, 7, False))
        # the mirror is part of the selection, same row
        self.assertEqual(walk_cell(self.persons, standing.family, (0, -1), 7),
                         (0, 7, False))
        self.assertEqual(walk_cell(self.persons, standing.family, (2, 0), 7),
                         (4, 7, True))
        cell = walk_cell(self.persons, standing.family, (0, 1), 7)
        walk = resolve_participant_body(
            'ilon', child.name, self.persons, self.scripts, self.counts,
            row=cell[0], column=cell[1], anim=WALK_ANIM)
        self.assertEqual(walk.anim, WALK_ANIM)
        self.assertEqual((walk.cols, walk.rows), (12, 9))
        self.assertEqual(walk.frame.size, (70, 95))
        self.assertEqual(walk.duration_ms, 85)
        # the feet support convention is one rule for both sheets
        self.assertEqual(standing.anchor, (standing.frame.width // 2,
                                           standing.frame.height))
        self.assertEqual(walk.anchor, (walk.frame.width // 2,
                                       walk.frame.height))
        # binary alpha, and the walk cell is not the standing cell
        alpha = np.asarray(walk.frame)[..., 3]
        self.assertTrue(set(np.unique(alpha)) <= {0, 255})
        self.assertNotEqual(walk.frame.size, standing.frame.size)


if __name__ == '__main__':
    unittest.main()
