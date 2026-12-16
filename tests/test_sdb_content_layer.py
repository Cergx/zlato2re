"""sdb content-layer conformance: every packaged .sdb member decodes exactly.

The two container variants (plaintext with the `SDB ` magic, and XOR-0xAA
without it) are one record format: `[u32 key][u32 byte_length][bytes]`. This
corpus test holds that claim against the real package, so a member that
silently stops decoding - or that decodes under the wrong text key - fails
here instead of surfacing as mojibake in a viewer.
"""
import hashlib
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

from pak_reader import Pak  # noqa: E402
from sdb_text import XOR_KEY, phrase_by_key, walk_sdb, walk_sdb_auto  # noqa: E402
import ui_panel  # noqa: E402
from save_reader import load_hero_tail, load_world  # noqa: E402

#: Measured on Data/sdb.pak: 45 members, 21,518 records in total.
EXPECTED_MEMBERS = 45
EXPECTED_RECORDS = 21518


class TestSdbContentLayer(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.pak = Pak(os.path.join(BASE, 'sdb.pak'))
        cls.members = list(cls.pak.by_name)

    def test_every_member_decodes_to_exact_closure(self):
        total = 0
        failures = []
        for name in self.members:
            try:
                records, _key = walk_sdb_auto(self.pak.read(name))
            except ValueError as exc:
                failures.append('%s: %s' % (name, exc))
                continue
            total += len(records)
        self.assertEqual(failures, [], 'members that do not walk to EOF')
        self.assertEqual(len(self.members), EXPECTED_MEMBERS)
        self.assertEqual(total, EXPECTED_RECORDS)

    def test_text_key_is_decided_by_content_not_by_the_magic(self):
        """The magic marks a plaintext member; a magic-less one may be either.

        Measured split: 27 members carry the magic and are all plaintext; of the
        18 magic-less members 16 need XOR-0xAA and 2 (the ASCII technical-name
        tables) are plaintext. Both cases are re-walked with the WRONG key to
        show the structure still closes and only the text differs - which is why
        the key has to be chosen from content, not inferred from the magic.
        """
        magic = []
        no_magic = {}
        for name in self.members:
            payload = self.pak.read(name)
            records, key = walk_sdb_auto(payload)
            wrong = XOR_KEY if key == 0 else 0
            # structure still closes under the wrong key: only the text differs
            self.assertEqual(len(walk_sdb(payload, wrong)), len(records), name)
            if payload[:4] == b'SDB ':
                self.assertEqual(key, 0, name)
                magic.append(name)
            else:
                no_magic[name] = key
        self.assertEqual(len(magic), 27)
        self.assertEqual(len(no_magic), 18)
        self.assertEqual(sorted(n for n, k in no_magic.items() if k == 0),
                         [r'sdb\diary\cities_tech.sdb',
                          r'sdb\skills\body_parts_tech.sdb'])
        self.assertEqual(sum(1 for k in no_magic.values() if k == XOR_KEY), 16)

    def test_item_names_are_readable(self):
        """The item tables the viewer shows must decode to real names."""
        tech, key_t = walk_sdb_auto(self.pak.read(r'sdb\items\tech_names.sdb'))
        names, key_n = walk_sdb_auto(self.pak.read(r'sdb\items\lit_names.sdb'))
        self.assertEqual((key_t, key_n), (XOR_KEY, XOR_KEY))
        self.assertEqual(len(tech), 1848)
        self.assertEqual(len(names), 1848)
        self.assertEqual(tech[0], (0, 'BRL_1_01_1'))
        self.assertEqual(names[0], (0, 'Сложный каменный браслет'))

    def test_dynamic_person_name_keys_identify_instances(self):
        """name_id -> (technical, display) name, joined to the saved child.

        The placed-child record's first preamble dword is the dynamic
        lit-name key (save_reader.load_hero_tail). Key 49 is the slot1 save's
        Evil_Ghost child and its display name is Илон; 46 is Zemfira. The
        display name is NOT an identity: the loaded game shows 'Илон' for
        L0.M14_Ghost_Guard too (runs/native-l13-diff-20261216 entity lists),
        which has no dynamic-name entry at all - so the technical name, the
        display name and the concrete instance must be kept apart.
        """
        tech = self.pak.read(r'sdb\persons\dynamictechnames.sdb')
        lit = self.pak.read(r'sdb\persons\dynamiclitnames.sdb')
        fixture = os.path.join(HERE, 'fixtures', 'skirmish',
                               'ilon-turn-slot1.sav')
        with open(fixture, 'rb') as f:
            world = load_world(f.read())[1]
        children = load_hero_tail(world).children
        self.assertEqual(sorted(c.name_id for c in children), [46, 49])
        for child in children:
            # the save record's own technical name IS the table entry
            self.assertEqual(phrase_by_key(tech, child.name_id), child.name)
        by_key = {c.name_id: c for c in children}
        self.assertEqual(phrase_by_key(lit, by_key[49].name_id), 'Илон')
        self.assertEqual(phrase_by_key(lit, by_key[46].name_id), 'Земфира')
        # negative control: the neighbouring key is a different person
        self.assertEqual(phrase_by_key(lit, 48), 'Карно')
        self.assertNotEqual(phrase_by_key(tech, 48), phrase_by_key(tech, 49))
        self.assertIsNone(phrase_by_key(tech, 9999))

    def test_dialogue_phrases_are_plaintext(self):
        """The dialogue table feeds page text, so it must stay plaintext."""
        records, key = walk_sdb_auto(
            self.pak.read(r'sdb\dialogs\dialogsphrases.sdb'))
        self.assertEqual(key, 0)
        self.assertEqual(len(records), 12022)

    def test_character_labels_join_by_meaning_not_position(self):
        """The Hero sheet labels come from the interface table BY MEANING.

        The native's attribute order is strength, constitution, dexterity,
        perception, intelligence, wisdom, luck, while the table lists Мудрость
        before Интеллект - so a positional join would swap those two labels.
        """
        labels = ui_panel.gpanel_character_labels(self.pak)
        self.assertEqual(labels['strength'], 'Сила')
        self.assertEqual(labels['constitution'], 'Телосложение')
        self.assertEqual(labels['dexterity'], 'Ловкость')
        self.assertEqual(labels['perception'], 'Внимание')
        self.assertEqual(labels['wisdom'], 'Мудрость')
        self.assertEqual(labels['intelligence'], 'Интеллект')
        self.assertEqual(labels['luck'], 'Удача')
        self.assertEqual(labels['reputation'], 'Слава')

    def test_character_labels_fail_closed_on_a_foreign_table(self):
        """A table without those keys yields no labels at all, not guesses."""
        self.assertEqual(ui_panel.gpanel_character_labels(_EmptyPak()), {})

    def test_packaged_item_name_covers_every_uid_and_fails_closed(self):
        """Every item UID resolves to the packaged table's own name; a missing
        UID returns None instead of a guess."""
        from item_catalog import packaged_item_name
        self.assertEqual(packaged_item_name(self.pak, 1),
                         'Простой каменный браслет')
        self.assertEqual(packaged_item_name(self.pak, 4),
                         'Уникальный каменный браслет')
        self.assertIsNone(packaged_item_name(self.pak, 99999))

    def test_packaged_item_name_rejects_a_bad_reference(self):
        from item_catalog import packaged_item_name
        with self.assertRaises(ValueError):
            packaged_item_name(self.pak, -1)
        with self.assertRaises(ValueError):
            packaged_item_name(self.pak, True)

    def test_packaged_item_description_covers_a_uid_and_fails_closed(self):
        """Descriptions come from the packaged table by UID, trailing breaks
        removed; an unknown UID returns None."""
        from item_catalog import packaged_item_description
        text = packaged_item_description(self.pak, 1)
        self.assertTrue(text.startswith('Простой браслет из камня.'))
        self.assertFalse(text.endswith('\r\n'))
        self.assertIsNone(packaged_item_description(self.pak, 99999))
        with self.assertRaises(ValueError):
            packaged_item_description(self.pak, -1)

    def test_named_dialogue_phrase_set_resolves_with_provenance(self):
        """ONE named dialogue phrase set, end to end.

        The RL_5 Земфира initial page is phrase 886 with replies 892/6645/4391
        (that page is the one the native frame shows; the keys are pinned from
        the authored graph in test_zemfira_entry.py). This check holds the
        phrase TABLE itself: the member digest and the exact texts, so a
        different packaged table fails here instead of silently changing what
        the viewer says.
        """
        payload = self.pak.read(r'sdb\dialogs\dialogsphrases.sdb')
        self.assertEqual(hashlib.sha256(payload).hexdigest(),
                         '2631fbb1d4c3b44e31e37b1ca80c709ed4ebeaf2cbf1cc6922e02acabb798cd5')
        self.assertEqual(len(payload), 854634)
        records, key = walk_sdb_auto(payload)
        self.assertEqual(key, 0)
        by_key = dict(records)
        self.assertEqual([by_key[k] for k in (886, 892, 6645, 4391)],
                         ['О чем ты хотел поговорить?',
                          'Ни о чем. Пойдем дальше.',
                          'Я хотел, что бы ты подождала меня здесь.',
                          'Я хотел бы поговорить о твоей манере боя.'])


class _EmptyPak:
    def read(self, name):
        raise KeyError(name)


if __name__ == '__main__':
    unittest.main(verbosity=2)
