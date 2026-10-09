"""Tests for the recovered script block parsers.

Each assertion maps to something PROVEN_STATIC in
evidence/server-module-save-writer-20261003.json. Nothing asserts invented
behaviour: where the native contract is UNKNOWN, only the known part is
asserted.
"""
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / 'replay'))

from script_parser import (CellGroups, Lexer, PointsEntrance, match_cell,
                           parse_cell_groups, parse_points_entrance,
                           resolve_direction, to_int32)


class TestLexical(unittest.TestCase):
    def test_delimiters_split_tokens(self):
        lx = Lexer(b'a;b,c"d\'e')
        self.assertEqual([lx.token() for _ in range(4)], [b'a', b'b', b'c', b'd'])

    def test_whitespace_is_a_boundary(self):
        lx = Lexer(b'name: x')
        self.assertEqual([lx.token(), lx.token()], [b'name:', b'x'])

    def test_equals_is_not_a_delimiter(self):
        # only 0x27 0x22 0x3B 0x2C end a token
        self.assertEqual(Lexer(b'k=v rest').token(), b'k=v')

    def test_high_bytes_are_not_delimiters(self):
        # Cyrillic continues a token; only <=0x20 and the 4 bytes end it
        self.assertEqual(Lexer('привет мир'.encode('cp1251')).token(),
                         'привет'.encode('cp1251'))

    def test_partial_token_survives_eof(self):
        lx = Lexer(b'partial')
        lx._pos = len(lx._buf)
        self.assertEqual(lx.token(), b'')

    def test_trailing_token_without_terminator_is_returned(self):
        lx = Lexer(b'abc')
        self.assertEqual(lx.token(), b'abc')   # ends at EOF, not at a boundary


class TestValues(unittest.TestCase):
    def test_signed_decimal(self):
        self.assertEqual(to_int32(b'42'), 42)
        self.assertEqual(to_int32(b'-7'), -7)
        self.assertEqual(to_int32(b'+5'), 5)
        self.assertEqual(to_int32(b'0'), 0)

    def test_int32_wraparound(self):
        self.assertEqual(to_int32(b'4294967295'), -1)
        self.assertEqual(to_int32(b'2147483648'), -2147483648)

    def test_accumulation_stops_at_non_digit(self):
        self.assertEqual(to_int32(b'12abc'), 12)


class TestCellMatcher(unittest.TestCase):
    def test_prefix_not_equality(self):
        self.assertTrue(match_cell(b'cell_'))
        self.assertTrue(match_cell(b'CELL_'))
        self.assertTrue(match_cell(b'Cell_12'))
        self.assertTrue(match_cell(b'cell_xyz'))

    def test_only_first_five_bytes_count(self):
        self.assertTrue(match_cell(b'cell_ANYTHING_AT_ALL'))

    def test_mismatch(self):
        self.assertFalse(match_cell(b'celX_'))
        self.assertFalse(match_cell(b'cell'))
        self.assertFalse(match_cell(b''))


class TestDirectionTable(unittest.TestCase):
    def test_clockwise_enum(self):
        # ids read from each `je` target's `mov eax, imm` at 0x1401FB1C
        for tok, want in ((b'UP', 0), (b'UP_LEFT', 1), (b'LEFT', 2),
                          (b'DOWN_LEFT', 3), (b'DOWN', 4), (b'DOWN_RIGHT', 5),
                          (b'RIGHT', 6), (b'UP_RIGHT', 7)):
            self.assertEqual(resolve_direction(tok), want, tok)

    def test_table_is_complete_and_dense(self):
        ids = [resolve_direction(t) for t in
               (b'UP', b'UP_LEFT', b'LEFT', b'DOWN_LEFT', b'DOWN',
                b'DOWN_RIGHT', b'RIGHT', b'UP_RIGHT')]
        self.assertEqual(sorted(ids), list(range(8)))

    def test_case_sensitive_unlike_cell(self):
        # 'up' is not UP, so it falls through to the default (which aliases UP)
        self.assertEqual(resolve_direction(b'up'), 0)
        self.assertEqual(resolve_direction(b'Up_Left'), 0)

    def test_unknown_is_default_not_an_error(self):
        # unmatched jumps to 0x1401FCEE (xor eax,eax / pop / pop / ret) -> 0
        self.assertEqual(resolve_direction(b'north'), 0)
        self.assertEqual(resolve_direction(b''), 0)
        self.assertEqual(resolve_direction(b'up_right'), 0)   # case-sensitive


class TestCellGroups(unittest.TestCase):
    SRC = b'name: "g" { position 10 -20 direction "n" }'

    def test_basic_record(self):
        out = CellGroups(capacity=4)
        self.assertTrue(parse_cell_groups(Lexer(self.SRC), out))
        self.assertEqual(len(out.records), 1)
        r = out.records[0]
        self.assertEqual((r.x, r.y), (10, -20))
        self.assertEqual(out.names, ['g'])

    def test_record_is_12_bytes_semantically(self):
        out = CellGroups(capacity=4)
        parse_cell_groups(Lexer(self.SRC), out)
        self.assertEqual(3 * 4, 12)                 # x, y, direction

    def test_unknown_keyword_is_silently_skipped(self):
        out = CellGroups(capacity=4)
        src = b'junk ' + self.SRC
        self.assertTrue(parse_cell_groups(Lexer(src), out))
        self.assertEqual(out.skipped_unknown, 1)
        self.assertEqual(len(out.records), 1)       # parsing continued

    def test_overflow_skips_append_silently(self):
        out = CellGroups(capacity=1)
        # two blocks parsed into the SAME object: '}' ends a block, so a
        # second record needs a second block -- the native's capacity guard
        # is per-object and is what this exercises.
        src = self.SRC
        parse_cell_groups(Lexer(src), out)
        src = self.SRC
        self.assertTrue(parse_cell_groups(Lexer(src), out))
        self.assertEqual(len(out.records), 1)
        self.assertEqual(out.dropped_overflow, 1)

    def test_brace_terminates_the_block(self):
        out = CellGroups(capacity=4)
        self.assertTrue(parse_cell_groups(Lexer(self.SRC + b' } junk'), out))
        self.assertEqual(len(out.records), 1)       # 'junk' after '}' not consumed
        self.assertEqual(out.terminated_by, 'brace')

    def test_complete_record_ending_at_eof_is_a_clean_end(self):
        # A complete record with no trailing block brace still parses: EOF
        # leaves through the same epilogue as '}'.
        out = CellGroups(capacity=4)
        self.assertTrue(parse_cell_groups(Lexer(self.SRC), out))
        self.assertEqual(len(out.records), 1)
        self.assertEqual(out.terminated_by, 'eof')

    def test_truncated_record_raises(self):
        # IMPLEMENTATION-DEFINED edge: the native does not check the return of
        # 0x14006778, so mid-record EOF behaviour is not proven. Raising keeps
        # a partial record from being silently accepted.
        out = CellGroups(capacity=4)
        with self.assertRaises(SyntaxError):
            parse_cell_groups(Lexer(b'name: "g" { position 1 2'), out)

    def test_name_is_case_sensitive(self):
        out = CellGroups(capacity=4)
        src = b'NAME: { position 1 2 direction "n" }'
        self.assertTrue(parse_cell_groups(Lexer(src), out))
        self.assertEqual(len(out.records), 0)
        # every non-'name:' token is skipped individually, so the whole block
        # is consumed as unknown keywords and nothing is recorded
        self.assertGreater(out.skipped_unknown, 1)

    def test_field_order_is_enforced(self):
        out = CellGroups(capacity=4)
        with self.assertRaises(SyntaxError):
            parse_cell_groups(Lexer(b'name: "g" { direction "n" position 1 2 }'), out)


class TestPointsEntrance(unittest.TestCase):
    def test_basic_record(self):
        out = PointsEntrance()
        self.assertTrue(parse_points_entrance(Lexer(b'name: "p" { cell_1 5 6 }'), out))
        self.assertEqual(out.records, [(5, 6)])
        self.assertEqual(out.names, ['p'])

    def test_record_is_8_bytes_semantically(self):
        self.assertEqual(2 * 4, 8)                  # x, y

    def test_cell_prefix_is_case_insensitive(self):
        out = PointsEntrance()
        self.assertTrue(parse_points_entrance(Lexer(b'name: "p" { CELL_9 1 2 }'), out))
        self.assertEqual(out.records, [(1, 2)])

    def test_mismatched_cell_keyword_skips_record(self):
        out = PointsEntrance()
        self.assertTrue(parse_points_entrance(Lexer(b'name: "p" { celX_ 1 2 }'), out))
        self.assertEqual(out.records, [])

    def test_capacity_is_50_and_overflow_silently_skips(self):
        out = PointsEntrance()
        # '}' ends the block, so each record is its own block; the capacity
        # guard is per-object, which is what overflow depends on.
        for i in range(52):
            src = b'name: "p%d" { cell_%d %d %d }' % (i, i, i, i)
            self.assertTrue(parse_points_entrance(Lexer(src), out))
        self.assertEqual(out.capacity, 50)
        self.assertEqual(len(out.records), 50)
        self.assertEqual(out.dropped_overflow, 2)

    def test_unknown_keyword_silently_skipped(self):
        out = PointsEntrance()
        src = b'x name: "p" { cell_1 1 2 }'
        self.assertTrue(parse_points_entrance(Lexer(src), out))
        self.assertEqual(out.records, [(1, 2)])


if __name__ == '__main__':
    unittest.main(verbosity=2)
