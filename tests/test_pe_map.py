import os
import struct
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from tools.pe_map import PeImage


def _synthetic_image(sections, file_size=0x280):
    data = bytearray(file_size)
    data[:2] = b'MZ'
    struct.pack_into('<I', data, 0x3C, 0x80)
    data[0x80:0x84] = b'PE\0\0'
    coff = 0x84
    struct.pack_into('<H', data, coff + 2, len(sections))
    struct.pack_into('<H', data, coff + 16, 0xE0)
    opt = coff + 20
    struct.pack_into('<H', data, opt, 0x10B)
    struct.pack_into('<I', data, opt + 28, 0x400000)
    table = opt + 0xE0
    for index, (name, vsize, sva, rsize, raw) in enumerate(sections):
        off = table + index * 40
        encoded_name = name.encode('ascii')[:8]
        data[off:off + 8] = encoded_name.ljust(8, b'\0')
        struct.pack_into('<IIII', data, off + 8, vsize, sva, rsize, raw)
    return PeImage(bytes(data))


class PeMapTests(unittest.TestCase):
    def test_va2off_maps_last_file_backed_byte(self):
        image = _synthetic_image([
            ('.data', 0x100, 0x1000, 0x20, 0x200),
            ('.next', 0x40, 0x2000, 0x40, 0x220),
        ])
        self.assertEqual(image.va2off(0x40101F), 0x21F)

    def test_va2off_rejects_zero_filled_virtual_tail(self):
        image = _synthetic_image([
            ('.data', 0x100, 0x1000, 0x20, 0x200),
            ('.next', 0x40, 0x2000, 0x40, 0x220),
        ])
        with self.assertRaisesRegex(ValueError, 'file-backed'):
            image.va2off(0x401020)

    def test_u32_reads_four_bytes_within_raw_section(self):
        image = _synthetic_image([
            ('.data', 0x100, 0x1000, 0x20, 0x200),
            ('.next', 0x40, 0x2000, 0x40, 0x220),
        ])
        data = bytearray(image.data)
        data[0x21C:0x220] = b'\x11\x22\x33\x44'
        image.data = bytes(data)
        self.assertEqual(image.u32(0x40101C), 0x44332211)

    def test_u32_rejects_read_crossing_raw_section_boundary(self):
        image = _synthetic_image([
            ('.data', 0x100, 0x1000, 0x20, 0x200),
            ('.next', 0x40, 0x2000, 0x40, 0x220),
        ])
        with self.assertRaisesRegex(ValueError, 'file-backed'):
            image.u32(0x40101D)

    def test_decode_terminated_does_not_consume_next_section(self):
        image = _synthetic_image([
            ('.text', 0x100, 0x1000, 4, 0x200),
            ('.next', 0x40, 0x2000, 8, 0x204),
        ])
        data = bytearray(image.data)
        data[0x200:0x204] = b'\x90\x90\x90\x90'
        data[0x204] = 0xC3
        image.data = bytes(data)
        try:
            from capstone import Cs, CS_ARCH_X86, CS_MODE_32
        except ImportError:
            self.skipTest('Capstone is required for instruction decoding')
        body, ended = image.decode_terminated(
            0x401000, Cs(CS_ARCH_X86, CS_MODE_32), max_bytes=0x20)
        self.assertEqual(len(body), 4)
        self.assertFalse(ended)

    def test_previous_instruction_check_stays_inside_section(self):
        image = _synthetic_image([
            ('.data', 0x40, 0x1000, 0x20, 0x200),
            ('.text', 0x40, 0x2000, 0x10, 0x220),
        ])
        data = bytearray(image.data)
        data[0x21F] = 0xC3
        image.data = bytes(data)
        self.assertFalse(image.prev_insn_end_ok(0x402000))


if __name__ == '__main__':
    unittest.main()
