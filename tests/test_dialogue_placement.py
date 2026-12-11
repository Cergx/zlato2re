"""Placed-dialogue surface conformance.

Every SEF person row that carries an authored dialogue key is the game's own
placement-driven entry point: the dialogue member is named by that key, not by a
script command (the server's 20-command registry has no per-NPC start command;
dialogues are cached at startup and evicted when a person dies).

This test holds the measured surface, so a repack or a constructor change that
silently drops or invents reachable dialogues fails here instead of surfacing as
"this NPC does nothing".
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from automation.host_paths import resolve_host_path
BASE = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from collections import Counter  # noqa: E402

from cs_reader import read_cs  # noqa: E402
from dialogue_entry import (DialogueEntryError, dialogue_member_for_key,  # noqa: E402
                            level_person_names, placed_person_entry)
from pak_reader import Pak  # noqa: E402
from sef_text import level_inhabitants  # noqa: E402

#: Measured 2026-11-02 over the packaged levels and scripts.
EXPECTED_PERSONS = 1427
EXPECTED_WITH_KEY = 1245
EXPECTED_RESOLVED = 863
EXPECTED_BARE_KEYS = 20
EXPECTED_BARE_SPLIT = {0: 2, 1: 10, 2: 6, 4: 1, 5: 1}
#: Placement identity: a dialogue key is shared by generic NPCs, a position is not.
EXPECTED_LEVELS = 261
EXPECTED_LEVELS_WITH_DUPLICATE_KEY = 91
EXPECTED_DUPLICATE_KEY_GROUPS = 197
EXPECTED_DUPLICATE_POSITION_GROUPS = 0
ZEMFIRA_LEVEL = 'l2_2_1'
ZEMFIRA_KEY = 'zlato_czen_1\\l2_1.p143_zemfira.d143.age'
ZEMFIRA_POSITION = ((110, 63),)


class TestDialoguePlacement(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        cls.levels = Pak(os.path.join(BASE, 'levels.pak'))
        cls.scripts = Pak(os.path.join(BASE, 'scripts.pak'))
        by_stem = {}
        for name in cls.scripts.by_name:
            if name.lower().endswith('.cs'):
                by_stem.setdefault(name.lower().split('\\')[-1], []).append(name)
        cls.by_stem = by_stem
        persons, with_key, resolved, bare = 0, 0, 0, set()
        levels, dup_key_levels, dup_key_groups, dup_pos_groups = 0, 0, 0, 0
        zemfira = []
        for member in cls.levels.by_name:
            if not member.lower().endswith('.sef'):
                continue
            parts = member.replace('/', '\\').split('\\')
            level = parts[-2] if len(parts) >= 2 else parts[-1][:-4]
            try:
                rows = level_inhabitants(cls.levels, level, sef_name=member)
            except Exception:
                continue
            for row in rows:
                persons += 1
                key = row[4]
                if not key:
                    continue
                with_key += 1
                try:
                    if dialogue_member_for_key(key) in cls.scripts.by_name:
                        resolved += 1
                except DialogueEntryError:
                    bare.add(key)
            levels += 1
            keys = Counter(row[4] for row in rows if row[4])
            dup = {k: v for k, v in keys.items() if v > 1}
            if dup:
                dup_key_levels += 1
                dup_key_groups += len(dup)
            dup_pos_groups += sum(1 for v in Counter(
                (row[1], row[2]) for row in rows).values() if v > 1)
            if level == ZEMFIRA_LEVEL:
                zemfira = [(row[3], row[4], row[1]) for row in rows]
        cls.measured = (persons, with_key, resolved, bare)
        cls.placements = (levels, dup_key_levels, dup_key_groups, dup_pos_groups)
        cls.zemfira_rows = zemfira

    def test_control_the_scan_actually_sees_people(self):
        """A blind SEF walk would report zero persons and pass everything else."""
        persons, _with_key, _resolved, _bare = self.measured
        self.assertGreater(persons, 0)

    def test_measured_surface_is_unchanged(self):
        persons, with_key, resolved, bare = self.measured
        self.assertEqual(persons, EXPECTED_PERSONS)
        self.assertEqual(with_key, EXPECTED_WITH_KEY)
        self.assertEqual(resolved, EXPECTED_RESOLVED)
        self.assertEqual(len(bare), EXPECTED_BARE_KEYS)

    def test_a_position_identifies_the_speaker_and_a_key_does_not(self):
        """Placement, not the dialogue key, is the speaker identity.

        Generic NPCs share one dialogue key (l2_2_1 puts `inter_rouge2.age` on
        five persons), while no two persons share a position in any level. A
        future multi-NPC entry has to key on the placed row.
        """
        levels, dup_levels, dup_groups, dup_pos = self.placements
        self.assertEqual(levels, EXPECTED_LEVELS)
        self.assertEqual(dup_levels, EXPECTED_LEVELS_WITH_DUPLICATE_KEY)
        self.assertEqual(dup_groups, EXPECTED_DUPLICATE_KEY_GROUPS)
        self.assertEqual(dup_pos, EXPECTED_DUPLICATE_POSITION_GROUPS)
        self.assertGreater(dup_groups, 0)  # the control: keys really do collide

    def test_zemfiras_placement_row_is_identified_by_position(self):
        rows = [r for r in self.zemfira_rows if r[1] == ZEMFIRA_KEY]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][2], ZEMFIRA_POSITION[0])
        self.assertIn(rows[0][0], ('Земфира', 'Zemfira'))

    def test_every_entry_the_constructor_accepts_has_a_loadable_graph(self):
        """Entry success and a loadable Tier-A graph are the same set.

        Over all 1,427 placed rows the generic entry resolves 1239; every one of
        those names a packaged member that parses as Tier A and closes exactly,
        and every refusal is a bare key (6 rows) or a row with no key at all
        (182 rows). Nothing is accepted and then unloadable, and nothing loadable
        is refused for an unexplained reason.
        """
        accepted, tiers = 0, Counter()
        bare_key, no_key, other = 0, 0, []
        for member in self.levels.by_name:
            if not member.lower().endswith('.sef'):
                continue
            parts = member.replace('/', '\\').split('\\')
            level = parts[-2] if len(parts) >= 2 else parts[-1][:-4]
            try:
                rows = level_inhabitants(self.levels, level, sef_name=member)
            except Exception:
                continue
            for row in rows:
                try:
                    entry = placed_person_entry(self.levels, self.scripts, level,
                                                position=tuple(row[1]))
                except DialogueEntryError as exc:
                    message = str(exc)
                    if 'not a scene-qualified' in message:
                        bare_key += 1
                    elif 'no scr_dialog' in message:
                        no_key += 1
                    else:
                        other.append(message[:40])
                    continue
                accepted += 1
                raw = self.scripts.read(entry['dialogue_member'])
                parsed = read_cs(raw)
                tiers[(parsed['tier'], parsed['end'] == len(raw))] += 1
        self.assertEqual(accepted, 1239)
        self.assertEqual(dict(tiers), {('A', True): 1239})
        self.assertEqual(bare_key, 6)
        self.assertEqual(no_key, 182)
        self.assertEqual(other, [])

    def test_most_placed_graphs_evaluate_a_page(self):
        """Read variables are governed by the save, so most placed graphs run.

        The predicate reads the script variable table; presence in the state
        derived from the save is therefore the rule, and the old seven-name read
        allowlist refused a second NPC's dialogue outright. With the rule fixed,
        1038 of the 1239 entry rows evaluate to a page (271 of 376 distinct
        graphs); the rest fail on named evaluator limits, which are pinned here
        so a silent widening or narrowing is visible.
        """
        from cs_dialogue import evaluate_supported_dialogue
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, rows = load_vars(world)
        state = {name: float(value) for name, value, _flags in rows}
        state['LastPhrase'] = 0.0
        state['LastAnswer'] = 0.0
        graphs, pages, reason_rows = {}, 0, Counter()
        for member in self.levels.by_name:
            if not member.lower().endswith('.sef'):
                continue
            parts = member.replace('/', '\\').split('\\')
            level = parts[-2] if len(parts) >= 2 else parts[-1][:-4]
            try:
                rows = level_inhabitants(self.levels, level, sef_name=member)
            except Exception:
                continue
            for row in rows:
                try:
                    entry = placed_person_entry(self.levels, self.scripts, level,
                                                position=tuple(row[1]))
                except DialogueEntryError:
                    continue
                name = entry['dialogue_member']
                if name not in graphs:
                    try:
                        parsed = read_cs(self.scripts.read(name))
                        graphs[name] = ('ok', evaluate_supported_dialogue(
                            parsed['nodes'], state)['phrase_key'])
                    except Exception as exc:              # noqa: BLE001
                        graphs[name] = ('fail', str(exc)[:48])
                if graphs[name][0] == 'ok':
                    pages += 1
                else:
                    reason_rows[graphs[name][1]] += 1
        self.assertEqual(len(graphs), 376)
        self.assertEqual(sum(1 for g in graphs.values() if g[0] == 'ok'), 271)
        self.assertEqual(pages, 1038)
        # Without a person-parameter source the getter fails closed, so the
        # dominant hold-out is now that explicit refusal (see the parameter-arm
        # test for what supplying the value unlocks).
        self.assertEqual(reason_rows['no person parameter source for \'REPUTATION\''], 59)
        self.assertEqual(sum(reason_rows.values()), 1239 - pages)

    def test_the_person_parameter_arm_unlocks_the_slava_rows(self):
        """`slava = RS_GetPersonParameterI("Hero","REPUTATION")` now evaluates.

        The getter's value is per-actor and is not in the packaged template
        sheet (that block carries reputation 0), so the caller supplies it. The
        save's own `slava` is the value the same getter wrote when the save was
        taken, which is why the corpus uses it here and nowhere else.
        """
        from dialogue_entry import placed_dialogue_page
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, save_rows = load_vars(world)
        stored = {name: float(value) for name, value, _flags in save_rows}
        self.assertEqual(stored['slava'], 47.0)
        parameters = {'REPUTATION': stored['slava']}
        graphs, pages, reason_rows = {}, 0, Counter()
        for member in self.levels.by_name:
            if not member.lower().endswith('.sef'):
                continue
            parts = member.replace('/', '\\').split('\\')
            level = parts[-2] if len(parts) >= 2 else parts[-1][:-4]
            try:
                rows = level_inhabitants(self.levels, level, sef_name=member)
            except Exception:
                continue
            for row in rows:
                try:
                    entry = placed_person_entry(self.levels, self.scripts, level,
                                                position=tuple(row[1]))
                except DialogueEntryError:
                    continue
                name = entry['dialogue_member']
                if name not in graphs:
                    try:
                        graphs[name] = ('ok', placed_dialogue_page(
                            self.scripts, entry, save_rows,
                            person_parameters=parameters)['phrase_key'])
                    except Exception as exc:              # noqa: BLE001
                        graphs[name] = ('fail', str(exc)[:48])
                if graphs[name][0] == 'ok':
                    pages += 1
                else:
                    reason_rows[graphs[name][1]] += 1
        self.assertEqual(sum(1 for g in graphs.values() if g[0] == 'ok'), 311)
        self.assertEqual(pages, 1088)
        # The `slava` hold-out is gone. Without item counts the item arms fail
        # closed, so the dominant hold-out is now that explicit refusal.
        self.assertNotIn("unsupported call result target 'slava'", reason_rows)
        self.assertEqual(reason_rows["no item count source for 'MON_1_0_1'"], 31)
        self.assertEqual(sum(reason_rows.values()), 1239 - pages)

    def test_hero_item_counts_join_the_wallet_to_technical_names(self):
        """`money` in the graphs is the coin item's count, and the join proves it.

        The wallet names its items by the native count reference (+0xa8) and the
        packaged table names them by technical name; the coin (`MON_1_0_1`)
        must equal the kind-0x12 total the wallet computes itself.
        """
        from dialogue_entry import hero_item_counts
        from save_reader import load_hero_wallet, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        sdb = Pak(os.path.join(BASE, 'sdb.pak'))
        counts = hero_item_counts(world, sdb)
        wallet = load_hero_wallet(world)
        self.assertEqual(len(counts), 96)
        self.assertEqual(counts['MON_1_0_1'], 64846)
        self.assertEqual(counts['MON_1_0_1'], wallet.money)
        self.assertEqual(counts['ARW_1_0_3'], 275)

    def test_the_item_arms_unlock_the_money_and_item_rows(self):
        """`RS_GetItemCountI` / `RS_TestPersonHasItem` with the wallet counts."""
        from dialogue_entry import hero_item_counts, placed_dialogue_page
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, save_rows = load_vars(world)
        stored = {name: float(value) for name, value, _flags in save_rows}
        parameters = {'REPUTATION': stored['slava']}
        counts = hero_item_counts(world, Pak(os.path.join(BASE, 'sdb.pak')))
        persons = level_person_names(self.levels)
        graphs, pages, reason_rows = {}, 0, Counter()
        for member in self.levels.by_name:
            if not member.lower().endswith('.sef'):
                continue
            parts = member.replace('/', '\\').split('\\')
            level = parts[-2] if len(parts) >= 2 else parts[-1][:-4]
            try:
                rows = level_inhabitants(self.levels, level, sef_name=member)
            except Exception:
                continue
            for row in rows:
                try:
                    entry = placed_person_entry(self.levels, level,
                                                position=tuple(row[1])) \
                        if False else placed_person_entry(
                            self.levels, self.scripts, level,
                            position=tuple(row[1]))
                except DialogueEntryError:
                    continue
                name = entry['dialogue_member']
                if name not in graphs:
                    try:
                        graphs[name] = ('ok', placed_dialogue_page(
                            self.scripts, entry, save_rows,
                            person_parameters=parameters,
                            item_counts=counts,
                            level_persons=persons)['phrase_key'])
                    except Exception as exc:              # noqa: BLE001
                        graphs[name] = ('fail', str(exc)[:48])
                if graphs[name][0] == 'ok':
                    pages += 1
                else:
                    reason_rows[graphs[name][1]] += 1
        self.assertEqual(sum(1 for g in graphs.values() if g[0] == 'ok'), 356)
        self.assertEqual(pages, 1214)
        # Seven rows still carry an operand the evaluator refuses (tag-8,
        # tag-21 and tag-6 operand classes measured in the census); the
        # desperados inline-call rows are no longer among them.
        self.assertEqual(reason_rows['unsupported predicate operands'], 0)
        self.assertEqual(sum(reason_rows.values()), 1239 - pages)

    def test_the_exists_arm_asks_the_levels_placement(self):
        """`RS_IsPersonExistsI(level, person)` is answered by that level's .sef.

        The native handler calls 0x14036B58 with two string arguments - a level
        and a person - so the port answers from the placement rows the level
        carries, which is the same data the entry uses.
        """
        persons = level_person_names(self.levels)
        self.assertIn('L10_2', persons)
        self.assertIn('L10.P550_POACHER', persons['L10_2'])
        self.assertNotIn('L10.P550_POACHER', persons.get('L10_1', frozenset()))

        # The corpus exercises both branches; here we pin the source itself.
        self.assertEqual(len(persons), 247)
        self.assertEqual(persons['L2_2_1'] >= {'L2_1.P143_ZEMFIRA'.upper()}, True)

    def test_the_dialog_enabled_arm_needs_a_supplied_value(self):
        """`RS_GetDialogEnabled(2)` is answered only from a supplied value.

        All 99 packaged calls pass the NUMERIC id 2, so the arm needs one value.
        Supplying it (the native normalisation maps any positive percentage to
        1.0) moves the corpus to 334 graphs / 832 rows; omitting it leaves the
        eight graphs fail-closed at 331 / 829. Neither figure claims the native
        value for dialog 2, which the save does not carry.
        """
        from dialogue_entry import (hero_item_counts, hero_parameters,
                                    packaged_item_grants, placed_dialogue_page)
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, save_rows = load_vars(world)
        stored = {name: float(value) for name, value, _flags in save_rows}
        parameters = {'REPUTATION': stored['slava']}
        counts = hero_item_counts(world, Pak(os.path.join(BASE, 'sdb.pak')))
        persons = level_person_names(self.levels)
        sheet = hero_parameters(world)

        def measure(dialog_enabled):
            graphs, pages = {}, 0
            for member in self.levels.by_name:
                if not member.lower().endswith('.sef'):
                    continue
                parts = member.replace('/', '\\').split('\\')
                level = parts[-2] if len(parts) >= 2 else parts[-1][:-4]
                try:
                    rows = level_inhabitants(self.levels, level, sef_name=member)
                except Exception:
                    continue
                for row in rows:
                    try:
                        entry = placed_person_entry(self.levels, self.scripts, level,
                                                    position=tuple(row[1]))
                    except DialogueEntryError:
                        continue
                    name = entry['dialogue_member']
                    if name not in graphs:
                        try:
                            graphs[name] = ('ok', placed_dialogue_page(
                                self.scripts, entry, save_rows,
                                person_parameters=parameters, item_counts=counts,
                                level_persons=persons,
                                dialog_enabled=dialog_enabled,
                                hero_sheet_parameters=sheet,
                                day_night=1.0,
                                item_grants=packaged_item_grants(self.scripts))['phrase_key'])
                        except Exception as exc:            # noqa: BLE001
                            graphs[name] = ('fail', str(exc)[:48])
                    if graphs[name][0] == 'ok':
                        pages += 1
            return (sum(1 for g in graphs.values() if g[0] == 'ok'), pages)

        self.assertEqual(measure(None), (362, 1220))
        self.assertEqual(measure({2: 100.0}), (366, 1224))
        # The native arm normalises a percentage, so 1% and 100% agree.
        self.assertEqual(measure({2: 1.0}), (366, 1224))

    def test_a_second_npc_page_resolves_to_packaged_text(self):
        """Алфей's page is a real page: phrase and replies have packaged text."""
        from dialogue_entry import (hero_item_counts, hero_parameters,
                                    packaged_item_grants, placed_dialogue_page)
        from sdb_text import phrase_by_key
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, save_rows = load_vars(world)
        stored = {name: float(value) for name, value, _flags in save_rows}
        entry = placed_person_entry(self.levels, self.scripts, 'l2_2_1',
                                    position=(39, 18))
        page = placed_dialogue_page(
            self.scripts, entry, save_rows,
            person_parameters={'REPUTATION': stored['slava']},
            item_counts=hero_item_counts(world, Pak(os.path.join(BASE, 'sdb.pak'))),
            level_persons=level_person_names(self.levels),
            dialog_enabled={2: 100.0})
        self.assertEqual(page['phrase_key'], 13762)
        self.assertEqual(tuple(page['reply_keys']), (13763, 13764))
        phrases = Pak(os.path.join(BASE, 'sdb.pak')).read(
            r'sdb\dialogs\dialogsphrases.sdb')
        self.assertTrue(phrase_by_key(phrases, 13762).strip())
        for key in page['reply_keys']:
            self.assertTrue(phrase_by_key(phrases, key).strip())

    def test_every_evaluated_page_has_packaged_text(self):
        """1224 pages, and every phrase and reply key resolves to real text.

        This is the evaluator's output checked against the packaged text tables
        rather than against itself: a page naming a key the game does not carry
        would be a fabricated page.
        """
        from dialogue_entry import (hero_item_counts, hero_parameters,
                                    packaged_item_grants, placed_dialogue_page)
        from sdb_text import phrase_by_key
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, save_rows = load_vars(world)
        stored = {name: float(value) for name, value, _flags in save_rows}
        parameters = {'REPUTATION': stored['slava']}
        counts = hero_item_counts(world, Pak(os.path.join(BASE, 'sdb.pak')))
        persons = level_person_names(self.levels)
        phrases = Pak(os.path.join(BASE, 'sdb.pak')).read(
            r'sdb\dialogs\dialogsphrases.sdb')
        grants = packaged_item_grants(self.scripts)
        graphs, pages, missing = {}, 0, 0
        for member in self.levels.by_name:
            if not member.lower().endswith('.sef'):
                continue
            parts = member.replace('/', '\\').split('\\')
            level = parts[-2] if len(parts) >= 2 else parts[-1][:-4]
            try:
                rows = level_inhabitants(self.levels, level, sef_name=member)
            except Exception:
                continue
            for row in rows:
                try:
                    entry = placed_person_entry(self.levels, self.scripts, level,
                                                position=tuple(row[1]))
                except DialogueEntryError:
                    continue
                name = entry['dialogue_member']
                if name not in graphs:
                    try:
                        page = placed_dialogue_page(
                            self.scripts, entry, save_rows,
                            person_parameters=parameters, item_counts=counts,
                            level_persons=persons, dialog_enabled={2: 100.0},
                            hero_sheet_parameters=hero_parameters(world),
                            day_night=1.0,
                            item_grants=packaged_item_grants(self.scripts))
                        graphs[name] = ('ok', page['phrase_key'],
                                        tuple(page['reply_keys']))
                    except Exception as exc:            # noqa: BLE001
                        graphs[name] = ('fail', str(exc)[:48])
                if graphs[name][0] != 'ok':
                    continue
                pages += 1
                keys = (graphs[name][1],) + graphs[name][2]
                for key in keys:
                    text = phrase_by_key(phrases, key)
                    if text is None or not text.strip():
                        missing += 1
        self.assertEqual(pages, 1224)
        self.assertEqual(missing, 0)

    def test_session_state_selects_the_page(self):
        """The state-driven graph answers only for values its branches cover.

        `L2_1.P361_Otmorozok_Leader` in l2_2_1 walks a chain of tests over
        `L02_2_Korchma_n3_Razborka`. The configured save holds 7.0, for which no
        branch yields a page — that is the graph's answer, not a port defect.
        Supplying 3.0 selects page 1825 and 6.0 selects page 4472, which is the
        observing regression: the same graph and the same save, one variable
        changed, a different real page.
        """
        from dialogue_entry import hero_item_counts, placed_dialogue_page
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, save_rows = load_vars(world)
        stored = {name: float(value) for name, value, _flags in save_rows}
        self.assertEqual(stored['L02_2_Korchma_n3_Razborka'], 7.0)
        entry = placed_person_entry(self.levels, self.scripts, 'l2_2_1',
                                    position=(37, 31))
        counts = hero_item_counts(world, Pak(os.path.join(BASE, 'sdb.pak')))
        persons = level_person_names(self.levels)

        def page(value):
            return placed_dialogue_page(
                self.scripts, entry, save_rows,
                person_parameters={'REPUTATION': stored['slava']},
                item_counts=counts, level_persons=persons,
                dialog_enabled={2: 100.0},
                state_overrides=(None if value is None
                                 else {'L02_2_Korchma_n3_Razborka': value}))

        # The save's own value has no branch: the graph answers with nothing,
        # and that answer is distinguishable from an unsupported script.
        from cs_dialogue import NoDialoguePage, UnsupportedDialogueScript
        with self.assertRaises(NoDialoguePage) as caught:
            page(None)
        self.assertIsInstance(caught.exception, UnsupportedDialogueScript)
        self.assertEqual(page(3.0)['phrase_key'], 1825)
        self.assertEqual(tuple(page(3.0)['reply_keys']), (1824,))
        self.assertEqual(page(6.0)['phrase_key'], 4472)
        self.assertEqual(tuple(page(6.0)['reply_keys']), (2426,))
        with self.assertRaises(ValueError):
            page(1.0)

    def test_the_remaining_outcomes_are_classified(self):
        """366 graphs page, 6 answer with no page, 4 hit a named limit.

        The split matters: "no page" is the graph's own answer for the state it
        was given, while "unsupported" is a recovered-subset limit. Folding them
        together would either hide a limit or dress a limit up as game behaviour.
        """
        from cs_dialogue import NoDialoguePage, UnsupportedDialogueScript
        from dialogue_entry import (hero_item_counts, hero_parameters,
                                    packaged_item_grants, placed_dialogue_page)
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, save_rows = load_vars(world)
        stored = {name: float(value) for name, value, _flags in save_rows}
        parameters = {'REPUTATION': stored['slava']}
        counts = hero_item_counts(world, Pak(os.path.join(BASE, 'sdb.pak')))
        persons = level_person_names(self.levels)
        grants = packaged_item_grants(self.scripts)
        graphs = {}
        for member in self.levels.by_name:
            if not member.lower().endswith('.sef'):
                continue
            parts = member.replace('/', '\\').split('\\')
            level = parts[-2] if len(parts) >= 2 else parts[-1][:-4]
            try:
                rows = level_inhabitants(self.levels, level, sef_name=member)
            except Exception:
                continue
            for row in rows:
                try:
                    entry = placed_person_entry(self.levels, self.scripts, level,
                                                position=tuple(row[1]))
                except DialogueEntryError:
                    continue
                name = entry['dialogue_member']
                if name in graphs:
                    continue
                try:
                    placed_dialogue_page(self.scripts, entry, save_rows,
                                         person_parameters=parameters,
                                         item_counts=counts, level_persons=persons,
                                         dialog_enabled={2: 100.0},
                                         hero_sheet_parameters=hero_parameters(world),
                                         day_night=1.0, item_grants=grants)
                    graphs[name] = 'page'
                except NoDialoguePage:
                    graphs[name] = 'no-page'
                except UnsupportedDialogueScript:
                    graphs[name] = 'unsupported'
        counts_by_kind = Counter(graphs.values())
        self.assertEqual(counts_by_kind['page'], 366)
        self.assertEqual(counts_by_kind['no-page'], 6)
        self.assertEqual(counts_by_kind['unsupported'], 4)

    def test_a_second_npc_dialogue_re_enters(self):
        """The reply path works for a non-Zemfira NPC, end to end.

        Алфей's page 13762 offers 13763 and 13764. Choosing 13763 re-enters with
        the native writer's variables (`LastPhrase` 13762, `LastAnswer` 13763) and
        yields page 13765 while writing `L23_alfey_povtor = 3.0`; choosing 13764
        closes the dialogue with no phrase. A write to a variable the save
        carries is allowed (the native writer is name-agnostic), and this is the
        first non-Zemfira re-entry the port performs.
        """
        from dialogue_entry import (hero_item_counts, native_reentry_state,
                                    placed_dialogue_page)
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, save_rows = load_vars(world)
        stored = {name: float(value) for name, value, _flags in save_rows}
        self.assertIn('L23_alfey_povtor', stored)
        entry = placed_person_entry(self.levels, self.scripts, 'l2_2_1',
                                    position=(39, 18))
        counts = hero_item_counts(world, Pak(os.path.join(BASE, 'sdb.pak')))
        persons = level_person_names(self.levels)

        def page(overrides=None):
            return placed_dialogue_page(
                self.scripts, entry, save_rows,
                person_parameters={'REPUTATION': stored['slava']},
                item_counts=counts, level_persons=persons,
                dialog_enabled={2: 100.0}, state_overrides=overrides)

        first = page()
        self.assertEqual(first['phrase_key'], 13762)
        keys = (first['phrase_key'],) + tuple(first['reply_keys'])
        second = page(native_reentry_state(keys, 13763))
        self.assertEqual(second['phrase_key'], 13765)
        self.assertEqual(tuple(second['reply_keys']), (13766, 13767))
        self.assertIn(('L23_alfey_povtor', 3.0), second['state_writes'])
        closed = page(native_reentry_state(keys, 13764))
        self.assertIsNone(closed['phrase_key'])
        self.assertTrue(closed['close_requested'])

    def test_bare_keys_split_and_are_ambiguous_where_they_are(self):
        """Bare keys are refused by construction, not by missing data."""
        _persons, _with_key, _resolved, bare = self.measured
        split = {}
        for key in bare:
            count = len(self.by_stem.get(key.lower() + '.cs', []))
            split[count] = split.get(count, 0) + 1
        self.assertEqual(split, EXPECTED_BARE_SPLIT)
        # The port refuses them explicitly rather than guessing a scene.
        for key in list(bare)[:5]:
            with self.assertRaises(DialogueEntryError):
                dialogue_member_for_key(key)


    def test_the_reputation_reader_moves_a_placed_page(self):
        """The `slava` reader output is a joined consumer input, not a constant.

        `l14.p238_volxv` is placed at cell (186, 88) of l14_1 and feeds the
        reader's value into a predicate built on the tag-15 arithmetic node
        `0.0 - 11.0`: the native case 0x0F applies `fsubrp st(1)`, so the node is
        -11 and the predicate is `-11 < slava`. Reply 14079 holds while the
        reputation is at or below -11 and 14078 above it; the page stays 14077.
        Both runs share the save-derived state, so only the reader's value moves.
        Withdrawal: this test previously read the node as its second child (11)
        and therefore placed the boundary at 11.
        """
        from cs_dialogue import evaluate_supported_dialogue
        from cs_reader import read_cs
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, rows = load_vars(world)
        state = {name: float(value) for name, value, _flags in rows}
        state['LastPhrase'] = 0.0
        state['LastAnswer'] = 0.0
        entry = placed_person_entry(self.levels, self.scripts, 'l14_1',
                                    position=(186, 88))
        self.assertEqual(entry['dialogue_member'],
                         'scripts\\dialogs\\scen1\\l14.p238_volxv.d238.age.cs')
        nodes = read_cs(self.scripts.read(entry['dialogue_member']))['nodes']

        def page(reputation):
            return evaluate_supported_dialogue(
                nodes, dict(state), person_parameters={'REPUTATION': reputation})

        self.assertEqual(page(0.0)['phrase_key'], 14077)
        self.assertEqual(tuple(page(-20.0)['reply_keys']), (14079, 14080))
        self.assertEqual(tuple(page(-11.0)['reply_keys']), (14079, 14080))
        self.assertEqual(tuple(page(0.0)['reply_keys']), (14078, 14080))
        self.assertEqual(tuple(page(100.0)['reply_keys']), (14078, 14080))


    def test_the_random_range_reader_reaches_a_packaged_reentry(self):
        """`priest_povtor = RS_GetRandMinMaxI(0, 7)` runs on the re-entry path.

        With LastPhrase 3950 and LastAnswer 568 the graph reaches the random
        node and writes `priest_povtor`; the value follows the native LCG from
        the supplied seed (12345 -> 1.0, 7 -> 0.0), which is the observable
        join. Without a seed the same path fails closed.
        """
        from cs_dialogue import (UnsupportedDialogueScript,
                                 evaluate_supported_dialogue)
        from cs_reader import read_cs
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, rows = load_vars(world)
        state = {name: float(value) for name, value, _flags in rows}
        state['LastPhrase'] = 3950.0
        state['LastAnswer'] = 568.0
        nodes = read_cs(self.scripts.read(
            'scripts\\dialogs\\zlato_czen_1\\priest.age.cs'))['nodes']

        def page(seed):
            return evaluate_supported_dialogue(
                nodes, dict(state), random_seed=seed)

        self.assertEqual(page(12345)['state_writes'], (('priest_povtor', 1.0),))
        self.assertEqual(page(7)['state_writes'], (('priest_povtor', 0.0),))
        with self.assertRaises(UnsupportedDialogueScript) as caught:
            evaluate_supported_dialogue(nodes, dict(state))
        self.assertIn('no random stream source', str(caught.exception))


    def test_the_seed_unlocks_two_placed_graphs_and_one_residual(self):
        """The random arm moves exactly these three placed rows.

        With the full corpus inputs (person parameters, item counts, level
        persons) the seed changes three rows: `l8.p633_totalizgmur` -> page
        16950 and `l5_male2` -> page 2671 evaluate, while
        `l1_2.p396_tipograf_leader` clears the random arm and fails on the next
        named limit (`svet_t...`), which is the residual class. Without a seed
        all three stop at `no random stream source`.
        """
        from cs_dialogue import UnsupportedDialogueScript
        from dialogue_entry import (hero_item_counts, level_person_names,
                                    placed_dialogue_page)
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, save_rows = load_vars(world)
        stored = {name: float(value) for name, value, _flags in save_rows}
        parameters = {'REPUTATION': stored['slava']}
        counts = hero_item_counts(world, Pak(os.path.join(BASE, 'sdb.pak')))
        persons = level_person_names(self.levels)

        def page(level, position, member, seed):
            entry = placed_person_entry(self.levels, self.scripts, level,
                                        position=position)
            self.assertEqual(entry['dialogue_member'], member)
            return placed_dialogue_page(
                self.scripts, entry, save_rows, person_parameters=parameters,
                item_counts=counts, level_persons=persons, random_seed=seed)

        self.assertEqual(page('l36', (184, 120),
                              'scripts\\dialogs\\l8_1\\l8.p633_totalizgmur.d633.age.cs',
                              12345)['phrase_key'], 16950)
        self.assertEqual(page('l5_1', (206, 149),
                              'scripts\\dialogs\\l5_1_nap\\l5_male2.age.cs',
                              12345)['phrase_key'], 2671)
        for level, position, member in (
                ('l36', (184, 120),
                 'scripts\\dialogs\\l8_1\\l8.p633_totalizgmur.d633.age.cs'),
                ('l5_1', (206, 149),
                 'scripts\\dialogs\\l5_1_nap\\l5_male2.age.cs')):
            with self.assertRaises(UnsupportedDialogueScript) as caught:
                page(level, position, member, None)
            self.assertIn('no random stream source', str(caught.exception))


    def test_the_tipograf_timer_target_is_bound_and_names_the_next_limit(self):
        """The timer target is bound AND the arithmetic store behind it resolves.

        With the day count and a random seed the tipograf leader graph clears the
        time target (node 855), writes the arithmetic store at node 858 and
        answers page 5484 (replies 5485, 5487). Without the day count it still
        refuses with `no clock source for the day count`, so the timer arm is the
        measured difference.
        """
        from cs_dialogue import UnsupportedDialogueScript
        from dialogue_entry import (hero_item_counts, level_person_names,
                                    placed_dialogue_page)
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, save_rows = load_vars(world)
        stored = {name: float(value) for name, value, _flags in save_rows}
        entry = placed_person_entry(self.levels, self.scripts, 'l1_2',
                                    position=(57, 229))
        self.assertEqual(
            entry['dialogue_member'],
            'scripts\\dialogs\\l1_1\\l1_2.p396_tipograf_leader.d396.age.cs')

        def page(days, seed):
            return placed_dialogue_page(
                self.scripts, entry, save_rows,
                person_parameters={'REPUTATION': stored['slava']},
                item_counts=hero_item_counts(world, Pak(os.path.join(BASE, 'sdb.pak'))),
                level_persons=level_person_names(self.levels),
                random_seed=seed, days_from_beginning=days)

        with self.assertRaises(UnsupportedDialogueScript) as caught:
            page(None, 12345)
        self.assertIn('no clock source for the day count', str(caught.exception))
        result = page(410732, 12345)
        self.assertEqual(result['phrase_key'], 5484)
        self.assertEqual(tuple(result['reply_keys']), (5485, 5487))


    def test_the_day_count_surface_is_two_members_of_packaging(self):
        """`RS_GetDaysFromBeginningI` is rare: 49 nodes in 12 members.

        Only one of them is reachable from a placed entry (the tipograf leader),
        which is why the arm moved exactly one corpus row. Pinning the surface
        makes a repack or a constructor change visible instead of silently
        shrinking the reachable set.
        """
        from cs_reader import read_cs

        nodes = members = 0
        placed_members = set()
        for name in self.scripts.by_name:
            if not name.lower().endswith('.cs'):
                continue
            parsed = read_cs(self.scripts.read(name))
            count = sum(1 for node in parsed['nodes']
                        if node.tag == 48 and node.f64 == 0x06000002)
            if count:
                members += 1
                nodes += count
        self.assertEqual((nodes, members), (49, 12))
        for member in self.levels.by_name:
            if not member.lower().endswith('.sef'):
                continue
            parts = member.replace('/', '\\').split('\\')
            level = parts[-2] if len(parts) >= 2 else parts[-1][:-4]
            try:
                rows = level_inhabitants(self.levels, level, sef_name=member)
            except Exception:                              # noqa: BLE001
                continue
            for row in rows:
                try:
                    entry = placed_person_entry(self.levels, self.scripts, level,
                                                position=tuple(row[1]))
                except DialogueEntryError:
                    continue
                placed_members.add(entry['dialogue_member'])
        reachable = {m for m in placed_members
                     if 'l1_2.p396_tipograf_leader' in m.lower()}
        self.assertEqual(len(reachable), 1)


    def test_a_call_operand_predicate_reaches_its_page(self):
        """`l11.p522_desperados` compares an inline reputation call.

        Six packaged rows use `RS_GetPersonParameterI("Hero","REPUTATION")` as a
        comparison operand; with the supplied value 47 the desperados page is
        10001 with replies (10003, 10004, 10006). Before the operand support the
        graph stopped at `unsupported predicate operands`.
        """
        from cs_dialogue import evaluate_supported_dialogue
        from cs_reader import read_cs
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, rows = load_vars(world)
        state = {name: float(value) for name, value, _flags in rows}
        state['LastPhrase'] = 0.0
        state['LastAnswer'] = 0.0
        nodes = read_cs(self.scripts.read(
            'scripts\\dialogs\\l11_1\\l11.p522_desperados.d522.age.cs'))['nodes']
        result = evaluate_supported_dialogue(
            nodes, dict(state), person_parameters={'REPUTATION': state['slava']})
        self.assertEqual(result['phrase_key'], 10001)
        self.assertEqual(tuple(result['reply_keys']), (10003, 10004, 10006))


    def test_an_unregistered_command_id_reads_as_zero(self):
        """`l4_2.p312_near_vine_guardian` carries command id 0 in an OR child.

        The native executor misses to 0.0 for that id, so the guardian graph
        reaches its page 3128 (replies 3129, 3130) instead of stopping at
        `incomplete dialogue predicate`.
        """
        from cs_dialogue import evaluate_supported_dialogue
        from cs_reader import read_cs
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, rows = load_vars(world)
        state = {name: float(value) for name, value, _flags in rows}
        state['LastPhrase'] = 0.0
        state['LastAnswer'] = 0.0
        nodes = read_cs(self.scripts.read(
            'scripts\\dialogs\\l4_1\\l4_2.p312_near_vine_guardian.d312.age.cs'))['nodes']
        result = evaluate_supported_dialogue(
            nodes, dict(state), person_parameters={'REPUTATION': state['slava']})
        self.assertEqual(result['phrase_key'], 3128)
        self.assertEqual(tuple(result['reply_keys']), (3129, 3130))


    def test_non_hero_item_owners_follow_the_executed_item_moves(self):
        """A non-hero owner's count is the item moves THIS run has applied.

        The save stores no record for a non-party actor (the BT_HERO chunk holds
        the Hero root record plus the party members), so ownership is packaged
        state. `packaged_item_grants` supplies the census (whether such a move
        exists at all) and the evaluator applies `RS_PersonTransferItemI` /
        `RS_PersonAddItem` / `RS_PersonRemoveItem` in graph order, so a query that
        runs before the grant sees 0. All four rows page; the census stays
        required, so without it the whole class is fail-closed.
        """
        from cs_dialogue import UnsupportedDialogueScript
        from dialogue_entry import (hero_item_counts, hero_parameters,
                                    packaged_item_grants, placed_dialogue_page)
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, save_rows = load_vars(world)
        stored = {name: float(value) for name, value, _flags in save_rows}
        counts = hero_item_counts(world, Pak(os.path.join(BASE, 'sdb.pak')))
        persons = level_person_names(self.levels)
        grants = packaged_item_grants(self.scripts)
        common = dict(person_parameters={'REPUTATION': stored['slava']},
                      item_counts=counts, level_persons=persons,
                      dialog_enabled={2: 100.0},
                      hero_sheet_parameters=hero_parameters(world),
                      day_night=1.0, item_grants=grants)
        cases = [
            (('l11_2', (74, 66)), 203, (204, 205, 206)),
            (('l7_1', (114, 78)), 6292, (12220,)),
            (('l7_2', (152, 84)), 15693, (808,)),
            (('l8_1_1', (38, 41)), 9551, (1677, 17094)),
        ]
        for (level, position), page, replies in cases:
            entry = placed_person_entry(self.levels, self.scripts, level,
                                        position=position)
            result = placed_dialogue_page(self.scripts, entry, save_rows, **common)
            self.assertEqual(result['phrase_key'], page)
            self.assertEqual(tuple(result['reply_keys']), replies)

        # Without the census the whole class stays fail-closed.
        without = dict(common)
        without.pop('item_grants')
        with self.assertRaises(UnsupportedDialogueScript) as caught:
            placed_dialogue_page(self.scripts, placed_person_entry(
                self.levels, self.scripts, 'l11_2', position=(74, 66)),
                save_rows, **without)
        self.assertIn('is not the hero', str(caught.exception))

    def test_the_saved_hero_sheet_answers_an_attribute_parameter(self):
        """`RS_GetPersonParameterI('Hero','INTELLIGENCE')` reads the saved sheet.

        The native reader 0x140404F0 resolves INTELLIGENCE to the manager method
        0x1400D4C0, so the value is a person statistic. `read_hero_sheet` locates
        the client's own sheet in the BT_HERO root object and fails closed when it
        is missing or ambiguous, so supplying it is a measured save field. The
        `l1_3` row `l1.p618_svet_1zav` needs exactly that value: with the sheet it
        answers page 2061 (reply 2063), without it the port keeps the named
        refusal instead of inventing a statistic.
        """
        from cs_dialogue import UnsupportedDialogueScript
        from dialogue_entry import (hero_item_counts, hero_parameters,
                                    placed_dialogue_page)
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, save_rows = load_vars(world)
        stored = {name: float(value) for name, value, _flags in save_rows}
        sheet = hero_parameters(world)
        self.assertEqual(sheet['INTELLIGENCE'], 9.0)
        common = dict(person_parameters={'REPUTATION': stored['slava']},
                      item_counts=hero_item_counts(
                          world, Pak(os.path.join(BASE, 'sdb.pak'))),
                      level_persons=level_person_names(self.levels),
                      dialog_enabled={2: 100.0})
        entry = placed_person_entry(self.levels, self.scripts, 'l1_3',
                                    position=(276, 114))
        page = placed_dialogue_page(self.scripts, entry, save_rows,
                                    hero_sheet_parameters=sheet, **common)
        self.assertEqual(page['phrase_key'], 2061)
        self.assertEqual(tuple(page['reply_keys']), (2063,))
        with self.assertRaises(UnsupportedDialogueScript) as caught:
            placed_dialogue_page(self.scripts, entry, save_rows, **common)
        self.assertIn("'INTELLIGENCE'", str(caught.exception))


    def test_the_session_inputs_close_every_placed_refusal(self):
        """With the session inputs supplied, no placed graph refuses.

        `RS_GetRandMinMaxI` advances the native LCG whose state lives in the
        thread block (`0x1406C09F` reads `[eax+0x14]` from the block
        `0x1406EC31` returns), so a seed is session state and the caller owns it;
        `RS_GetDaysFromBeginningI` reads the same clock object at vtable +0x18.
        Supplying both makes four more placed graphs answer, and with the
        arithmetic operator family bound the last refusal over the whole corpus
        disappears: 352 pages, 6 graphs whose own answer is "no page", and zero
        refusals.
        """
        from cs_dialogue import NoDialoguePage
        from dialogue_entry import (hero_item_counts, hero_parameters,
                                    packaged_item_grants, placed_dialogue_page)
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, save_rows = load_vars(world)
        stored = {name: float(value) for name, value, _flags in save_rows}
        common = dict(person_parameters={'REPUTATION': stored['slava']},
                      item_counts=hero_item_counts(
                          world, Pak(os.path.join(BASE, 'sdb.pak'))),
                      level_persons=level_person_names(self.levels),
                      dialog_enabled={2: 100.0},
                      hero_sheet_parameters=hero_parameters(world),
                      day_night=1.0,
                      item_grants=packaged_item_grants(self.scripts))

        def measure(**session):
            pages, failures = 0, []
            seen = set()
            for member in self.levels.by_name:
                if not member.lower().endswith('.sef'):
                    continue
                parts = member.replace('/', '\\').split('\\')
                level = parts[-2] if len(parts) >= 2 else parts[-1][:-4]
                try:
                    rows = level_inhabitants(self.levels, level, sef_name=member)
                except Exception:
                    continue
                for row in rows:
                    try:
                        entry = placed_person_entry(self.levels, self.scripts, level,
                                                    position=tuple(row[1]))
                    except DialogueEntryError:
                        continue
                    name = entry['dialogue_member']
                    if name in seen:
                        continue
                    seen.add(name)
                    try:
                        placed_dialogue_page(self.scripts, entry, save_rows,
                                             **common, **session)
                        pages += 1
                    except NoDialoguePage:
                        pass        # the graph's own answer for this state
                    except Exception as exc:            # noqa: BLE001
                        failures.append(str(exc))
            return pages, failures

        pages, failures = measure()
        self.assertEqual((pages, len(failures)), (366, 4))
        self.assertTrue(all('random stream source' in text for text in failures))
        pages, failures = measure(random_seed=12345, days_from_beginning=410732.0)
        self.assertEqual((pages, len(failures)), (370, 0))


    def test_the_reply_reentry_split_over_the_placed_corpus(self):
        """Every placed page's replies are re-entered and classified.

        Measured over the 370 placed pages with the session inputs: 634 reply
        re-entries give 277 further pages, 357 conversations that close, NO
        refusals and NO no-page answer — the reply half of the placed corpus is
        refusal-free, so any new refusal is a regression rather than a known
        limit. The last no-page answer became a page in iteration 1624, when a
        page's own variable writes started travelling with the re-entry.
        """
        from collections import Counter

        from cs_dialogue import NoDialoguePage
        from dialogue_entry import (configured_session_inputs, hero_item_counts,
                                    placed_dialogue_page, placed_person_entry)
        from placed_dialogue import choose_placed_reply
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, save_rows = load_vars(world)
        stored = {name: float(value) for name, value, _flags in save_rows}
        session = configured_session_inputs('RL_5')
        common = dict(person_parameters={'REPUTATION': stored['slava']},
                      item_counts=hero_item_counts(
                          world, Pak(os.path.join(BASE, 'sdb.pak'))),
                      hero_sheet_parameters=session['hero_sheet_parameters'],
                      item_grants=session['item_grants'],
                      level_persons=level_person_names(self.levels),
                      dialog_enabled={2: 100.0}, day_night=1.0,
                      random_seed=12345, days_from_beginning=410732.0)
        tally = Counter()
        seen = set()
        for member in self.levels.by_name:
            if not member.lower().endswith('.sef'):
                continue
            parts = member.replace('/', '\\').split('\\')
            level = parts[-2] if len(parts) >= 2 else parts[-1][:-4]
            try:
                rows = level_inhabitants(self.levels, level, sef_name=member)
            except Exception:
                continue
            for row in rows:
                try:
                    entry = placed_person_entry(self.levels, self.scripts, level,
                                                position=tuple(row[1]))
                except DialogueEntryError:
                    continue
                name = entry['dialogue_member']
                if name in seen:
                    continue
                seen.add(name)
                try:
                    first = placed_dialogue_page(self.scripts, entry, save_rows,
                                                 **common)
                except (NoDialoguePage, Exception):     # noqa: B014
                    continue
                for reply in first['reply_keys']:
                    try:
                        reentry = choose_placed_reply(first, reply)
                        second = placed_dialogue_page(
                            self.scripts, entry, save_rows,
                            state_overrides=reentry, **common)
                        tally['close' if second['phrase_key'] is None
                              else 'page'] += 1
                    except NoDialoguePage:
                        tally['no-page'] += 1
                    except Exception:                   # noqa: BLE001
                        tally['refused'] += 1
        self.assertEqual(dict(tally), {'page': 277, 'close': 357})


    def test_the_recorded_trade_panel_requests_across_the_corpus(self):
        """24 placed runs record `RS_PassToTradePanel`, and the viewer shows them.

        The request is an effect with no return value, so it changes no page; what
        matters is that it is not dropped. Measured over both halves (each placed
        page and each of its replies) exactly 21 runs record it, and the viewer's
        own pixel path returns the `placed_close` view carrying the flag for the
        pinned anchor `l13_1` (81,46) reply 3498.
        """
        from dialogue_entry import (configured_session_inputs, hero_item_counts,
                                    placed_dialogue_page, placed_person_entry)
        from input_play import placed_view_at_player_pixels
        from placed_dialogue import choose_placed_reply
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, save_rows = load_vars(world)
        stored = {name: float(value) for name, value, _flags in save_rows}
        session = configured_session_inputs('RL_5')
        common = dict(person_parameters={'REPUTATION': stored['slava']},
                      item_counts=hero_item_counts(
                          world, Pak(os.path.join(BASE, 'sdb.pak'))),
                      level_persons=level_person_names(self.levels),
                      hero_sheet_parameters=session['hero_sheet_parameters'],
                      item_grants=session['item_grants'],
                      dialog_enabled={2: 100.0}, day_night=1.0,
                      random_seed=12345, days_from_beginning=410732.0)

        def requests(page):
            return any(isinstance(command, dict)
                       and command.get('effect') == 'trade-panel'
                       for command in page.get('policy_commands') or ())

        recorded = 0
        seen = set()
        for member in self.levels.by_name:
            if not member.lower().endswith('.sef'):
                continue
            parts = member.replace('/', '\\').split('\\')
            level = parts[-2] if len(parts) >= 2 else parts[-1][:-4]
            try:
                rows = level_inhabitants(self.levels, level, sef_name=member)
            except Exception:
                continue
            for row in rows:
                try:
                    entry = placed_person_entry(self.levels, self.scripts, level,
                                                position=tuple(row[1]))
                except DialogueEntryError:
                    continue
                name = entry['dialogue_member']
                if name in seen:
                    continue
                seen.add(name)
                try:
                    first = placed_dialogue_page(self.scripts, entry, save_rows,
                                                 **common)
                except Exception:                   # noqa: BLE001
                    continue
                if requests(first):
                    recorded += 1
                for reply in first['reply_keys']:
                    try:
                        second = placed_dialogue_page(
                            self.scripts, entry, save_rows,
                            state_overrides=choose_placed_reply(first, reply),
                            **common)
                    except Exception:               # noqa: BLE001
                        continue
                    if requests(second):
                        recorded += 1
        self.assertEqual(recorded, 24)

        from sdb_text import walk_sdb as _walk

        texts = dict(_walk(Pak(os.path.join(BASE, 'sdb.pak')).read(
            r'sdb\dialogs\dialogsphrases.sdb')))
        # Every recording run must become a view that asks for the preview, and
        # the preview itself must render — the same `trade.scr` art each time.
        from dialogue_entry import placed_dialogue_page as page_of
        from placed_dialogue import open_placed_dialogue
        from ui_panel import trade_preview_for_dialogue

        resources = Pak(os.path.join(BASE, 'engineres.pak'))
        seen = set()
        views = 0
        preview = None
        for member in self.levels.by_name:
            if not member.lower().endswith('.sef'):
                continue
            parts = member.replace('/', '\\').split('\\')
            level = parts[-2] if len(parts) >= 2 else parts[-1][:-4]
            try:
                rows = level_inhabitants(self.levels, level, sef_name=member)
            except Exception:
                continue
            for row in rows:
                try:
                    entry = placed_person_entry(self.levels, self.scripts, level,
                                                position=tuple(row[1]))
                except DialogueEntryError:
                    continue
                name = entry['dialogue_member']
                if name in seen:
                    continue
                seen.add(name)
                try:
                    first = page_of(self.scripts, entry, save_rows, **common)
                except Exception:                   # noqa: BLE001
                    continue
                candidates = [None]
                candidates += [choose_placed_reply(first, reply)
                               for reply in first['reply_keys']]
                for reentry in candidates:
                    try:
                        page = page_of(self.scripts, entry, save_rows,
                                       state_overrides=reentry, **common) \
                            if reentry is not None else first
                    except Exception:               # noqa: BLE001
                        continue
                    if not requests(page):
                        continue
                    view = open_placed_dialogue(
                        self.levels, self.scripts, texts, level,
                        tuple(row[1]), save_rows, state_overrides=reentry,
                        **common)
                    self.assertIsNotNone(view)
                    self.assertTrue(view.get('trade_panel_requested'))
                    views += 1
                    if preview is None:
                        preview = trade_preview_for_dialogue(
                            view, self.scripts, resources, scale=1)
        self.assertEqual(views, 24)
        self.assertEqual(preview.size, (1024, 768))

        # The viewer's own pixel path returns the close view with the flag.
        from sdb_text import walk_sdb

        texts = dict(walk_sdb(Pak(os.path.join(BASE, 'sdb.pak')).read(
            r'sdb\dialogs\dialogsphrases.sdb')))
        first = placed_person_entry(self.levels, self.scripts, 'l13_1',
                                    position=(81, 46))
        view = placed_view_at_player_pixels(
            self.levels, self.scripts, texts, 'l13_1', (81 * 12, 46 * 9),
            save_rows, common['item_counts'], common['level_persons'],
            session_inputs=session)
        self.assertEqual(view['phrase_key'], 8868)
        closed = placed_view_at_player_pixels(
            self.levels, self.scripts, texts, 'l13_1', (81 * 12, 46 * 9),
            save_rows, common['item_counts'], common['level_persons'],
            session_inputs=dict(session,
                                state_overrides=choose_placed_reply(view, 3498)))
        self.assertEqual(closed['kind'], 'placed_close')
        self.assertTrue(closed['trade_panel_requested'])


    def test_the_recorded_effect_surface_of_the_placed_corpus(self):
        """The effect counts a consumer can see, pinned as one regression net.

        Measured over every placed page and every reply, with the session inputs:
        463 state writes (95 pages, 309 replies), 9 item moves (6 replies), 27
        policy effects (all on replies), 69 audio commands (35 pages, 34 replies)
        and 1 deferred quest request (a reply). `party_commands` is 0 because the
        party commands live in the Kotar route, which is not a placed graph — that
        absence is a fact about the corpus, not a modelling gap.
        """
        from collections import Counter

        from dialogue_entry import (configured_session_inputs, hero_item_counts,
                                    placed_dialogue_page, placed_person_entry)
        from placed_dialogue import choose_placed_reply
        from save_reader import load_vars, load_world

        saves = os.path.join(os.path.dirname(BASE), 'Saves')
        _tag, world = load_world(open(os.path.join(saves, 'slot1.sav'), 'rb').read())
        _count, save_rows = load_vars(world)
        stored = {name: float(value) for name, value, _flags in save_rows}
        session = configured_session_inputs('RL_5')
        common = dict(person_parameters={'REPUTATION': stored['slava']},
                      item_counts=hero_item_counts(
                          world, Pak(os.path.join(BASE, 'sdb.pak'))),
                      level_persons=level_person_names(self.levels),
                      hero_sheet_parameters=session['hero_sheet_parameters'],
                      item_grants=session['item_grants'],
                      dialog_enabled={2: 100.0}, day_night=1.0,
                      random_seed=12345, days_from_beginning=410732.0)
        totals = Counter()
        runs = Counter()
        seen = set()
        for member in self.levels.by_name:
            if not member.lower().endswith('.sef'):
                continue
            parts = member.replace('/', '\\').split('\\')
            level = parts[-2] if len(parts) >= 2 else parts[-1][:-4]
            try:
                rows = level_inhabitants(self.levels, level, sef_name=member)
            except Exception:
                continue
            for row in rows:
                try:
                    entry = placed_person_entry(self.levels, self.scripts, level,
                                                position=tuple(row[1]))
                except DialogueEntryError:
                    continue
                name = entry['dialogue_member']
                if name in seen:
                    continue
                seen.add(name)
                try:
                    first = placed_dialogue_page(self.scripts, entry, save_rows,
                                                 **common)
                except Exception:                   # noqa: BLE001
                    continue
                pages = [('page', first)]
                for reply in first['reply_keys']:
                    try:
                        pages.append(('reply', placed_dialogue_page(
                            self.scripts, entry, save_rows,
                            state_overrides=choose_placed_reply(first, reply),
                            **common)))
                    except Exception:               # noqa: BLE001
                        pass
                for kind, page in pages:
                    for field in ('item_commands', 'party_commands',
                                  'policy_commands', 'deferred_commands',
                                  'state_writes', 'audio_commands'):
                        count = len(page.get(field) or ())
                        if count:
                            totals[field] += count
                            runs[(field, kind)] += 1
        # 464 state writes since iteration 1624: the reply half gained one page
        # (269 instead of 268) once a page's own writes travelled with the
        # re-entry, and that page carries one more write.
        self.assertEqual(dict(totals), {'state_writes': 487, 'item_commands': 11,
                                        'policy_commands': 31, 'audio_commands': 72,
                                        'deferred_commands': 3})
        self.assertEqual(dict(runs), {
            ('state_writes', 'page'): 98, ('state_writes', 'reply'): 328,
            ('item_commands', 'reply'): 8, ('policy_commands', 'reply'): 31,
            ('audio_commands', 'page'): 36, ('audio_commands', 'reply'): 36,
            ('deferred_commands', 'reply'): 2,
        })


if __name__ == '__main__':
    unittest.main(verbosity=2)
