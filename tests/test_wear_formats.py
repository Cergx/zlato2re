"""HAD / IAD / SEQ descriptor parser tests.

The negative cases are self-contained; the corpus cases read the installed
archives through automation.host_paths like the other data-backed tests.
"""
import struct
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.wear_formats import (WearFormatError, had_blocks, iad_blocks,
                                 parse_had, parse_iad, parse_seq, rect_words,
                                 signed_rect)


def had_bytes(records, mask, trailer=()):
    body = b''
    for tag, payload in records:
        body += struct.pack('<2I', tag, len(payload) + 4) + payload
    end = 12 + len(body)
    raw = b'HAD ' + struct.pack('<2I', end, mask) + body
    raw += struct.pack('<I', len(trailer))
    for a, b in trailer:
        raw += struct.pack('<2I', a, b)
    return raw


def iad_bytes(records):
    body = b''
    for tag, payload in records:
        body += struct.pack('<2I', tag, len(payload) + 4) + payload
    return b'IAD ' + body


class NegativeTest(unittest.TestCase):
    def test_magic(self):
        with self.assertRaises(WearFormatError):
            parse_had(b'PAD ' + b'\0' * 40)
        with self.assertRaises(WearFormatError):
            parse_iad(b'HAD ' + b'\0' * 40)

    def test_short_header(self):
        with self.assertRaises(WearFormatError):
            parse_had(b'HAD ' + b'\0\0')

    def test_records_end_past_length(self):
        raw = b'HAD ' + struct.pack('<2I', 0x100, 1)
        with self.assertRaises(WearFormatError):
            parse_had(raw)

    def test_size_below_minimum(self):
        raw = b'HAD ' + struct.pack('<2I', 20, 1)
        raw += struct.pack('<2I', 1, 0)
        with self.assertRaises(WearFormatError):
            parse_had(raw)

    def test_size_runs_past_end(self):
        raw = b'HAD ' + struct.pack('<2I', 20, 1)
        raw += struct.pack('<2I', 1, 100)
        with self.assertRaises(WearFormatError):
            parse_had(raw)

    def test_unaligned_body(self):
        raw = b'IAD ' + struct.pack('<2I', 1, 7) + b'abc'
        with self.assertRaises(WearFormatError):
            parse_iad(raw)

    def test_trailer_does_not_end_file(self):
        raw = had_bytes([(1, b'\0\0\0\0')], 1, trailer=[(0, 0)])
        with self.assertRaises(WearFormatError):
            parse_had(raw[:-4])

    def test_duplicate_action_tag(self):
        raw = had_bytes([(1, b'\0\0\0\0'), (1, b'\0\0\0\0')], 1)
        with self.assertRaises(WearFormatError):
            parse_had(raw)

    def test_seq_zero_columns(self):
        with self.assertRaises(WearFormatError):
            parse_seq(b'\0' + b'\1\2')

    def test_seq_partial_row(self):
        with self.assertRaises(WearFormatError):
            parse_seq(b'\3' + b'\1' * 7)

    def test_seq_empty(self):
        with self.assertRaises(WearFormatError):
            parse_seq(b'')

    def test_blocks_must_consume(self):
        # one block only: the second header is missing
        record = parse_had(had_bytes(
            [(1, struct.pack('<11I', *([0] * 10 + [8])) + b'\0' * 8)], 1)
        ).records[0]
        with self.assertRaises(WearFormatError):
            had_blocks(record)

    def test_pad_is_a_different_format(self):
        # A PAD member shares only the record framing: its magic is not HAD.
        pad = b'PAD ' + struct.pack('<I', 60) + struct.pack('<I', 0)
        pad += struct.pack('<2I', 4, 48) + b'\0' * 44
        with self.assertRaises(WearFormatError):
            parse_had(pad)
        with self.assertRaises(WearFormatError):
            parse_iad(pad)


class SyntaxTest(unittest.TestCase):
    def test_record_walk(self):
        raw = iad_bytes([(4, b'\1\2\3\4' * 2), (0x10, b'\5\6\7\10')])
        records = parse_iad(raw)
        self.assertEqual([r.tag for r in records], [4, 0x10])
        self.assertEqual(records[0].words, (0x04030201,) * 2)
        # tag+size at 4, size 12 counts itself: next record at 4 + 4 + 12.
        self.assertEqual(records[1].offset, 20)

    def test_had_trailer(self):
        raw = had_bytes([(4, b'\0' * 8)], 4, trailer=[(1, 2), (3, 4)])
        had = parse_had(raw)
        self.assertEqual(had.mask, 4)
        self.assertEqual(had.trailer, (1, 2, 3, 4))

    def test_seq_matrix(self):
        seq = parse_seq(bytes([3, 1, 2, 3, 4, 5, 6]))
        self.assertEqual(seq.columns, 3)
        self.assertEqual(seq.rows, 2)
        self.assertEqual(seq.matrix, ((1, 2, 3), (4, 5, 6)))

    def test_rect_words(self):
        self.assertEqual(rect_words((0x00000013, 0x0026000B)), (19, 0, 11, 38))


class CorpusTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import os
        from automation.host_paths import resolve_host_path
        from pak_reader import Pak
        cls.pak = Pak(os.path.join(os.fspath(resolve_host_path('authoritative_zlato2')),
                                   'Data', 'wear.pak'))
        names = list(cls.pak.by_name)
        cls.had = [n for n in names if n.endswith('.had')]
        cls.iad = [n for n in names if n.endswith('.iad')]
        cls.seq = [n for n in names if n.endswith('.seq')]

    def test_member_counts(self):
        self.assertEqual((len(self.had), len(self.iad), len(self.seq)),
                         (7, 314, 345))

    def test_had_full_corpus(self):
        profile_tags = {}
        for name in self.had:
            had = parse_had(self.pak.read(name))
            union = 0
            for record in had.records:
                union |= record.tag
                first, second = had_blocks(record)
                for header, table in (first, second):
                    self.assertEqual(len(table), header[-1] // 8)
            self.assertEqual(union, had.mask)
            self.assertEqual(len(had.trailer) // 2, 9)
            profile_tags[name.split('\\')[1]] = tuple(
                sorted(r.tag for r in had.records))
        # The eight core actions are in every HAD; the hit action(s) differ.
        core = {0x1, 0x4, 0x10, 0x20, 0x80, 0x100, 0x200, 0x400}
        extras = {profile: tuple(sorted(set(tags) - core))
                  for profile, tags in profile_tags.items()}
        self.assertTrue(all(core <= set(tags)
                            for tags in profile_tags.values()))
        self.assertEqual(extras, {
            'bows': (0x80000,),
            'noweapon_thrw': (0x10000, 0x40000, 0x80000),
            'onehand_wpn': (0x20000, 0x40000),
            'two_axes_maces': (0x10000, 0x20000),
            'two_spears_staffs': (0x10000, 0x40000),
            'two_swords': (0x20000, 0x40000),
            'xbows_guns': (0x80000,),
        })

    def test_iad_full_corpus(self):
        blocks = Counter()
        in_frame = sentinel = 0
        for name in self.iad:
            records = parse_iad(self.pak.read(name))
            for record in records:
                first, second = iad_blocks(record)
                header, table = first
                columns = header[0]
                self.assertEqual(columns, 12)
                self.assertIn(len(table), (60, 108))
                self.assertEqual(len(table) % columns, 0)
                rows = len(table) // columns
                self.assertIn(rows, (5, 9))
                width, height = header[1], header[2]
                x, y = header[3], header[4]
                for entry in table:
                    x1, y1, x2, y2 = rect_words(entry)
                    if x1 <= x2 <= width and y1 <= y2 <= height:
                        in_frame += 1
                    else:
                        # The only out-of-frame entries are degenerate points
                        # equal to the negated header position.
                        self.assertEqual(signed_rect(entry), (-x, -y, -x, -y),
                                         (name, entry))
                        sentinel += 1
                blocks[(rows, len(second[1]))] += 1
        self.assertEqual((in_frame, sentinel), (220940, 664))
        # Second table entry counts observed per row count.
        self.assertEqual(dict(blocks), {(5, 96): 2158, (9, 192): 853})

    def test_seq_full_corpus(self):
        lengths = Counter()
        values = set()
        varying = 0
        for name in self.seq:
            seq = parse_seq(self.pak.read(name))
            self.assertEqual(seq.columns, 12)
            lengths[seq.rows] += 1
            flat = [v for row in seq.matrix for v in row]
            values.update(flat)
            if len(set(flat)) > 1:
                varying += 1
        self.assertEqual(dict(lengths), {5: 240, 9: 105})
        self.assertEqual(values, {0, 1, 2, 3, 4})
        self.assertEqual(varying, 68)


if __name__ == '__main__':
    unittest.main()
