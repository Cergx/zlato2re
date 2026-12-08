"""The 0x14007fb0 modifier call sites, read from the binary.

Every call passes its modifier id as an immediate
(`mov dword ptr [esp+4], <id>`) 1-13 instructions above the call; a
too-short window miscounts the twin second-sites and id30. This pins
the exact 48-site census plus the decoded twin/id53/id30 shapes, so a
wrong id silently misreading a damage row or skill check fails loudly.
"""
import os
import struct
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
if os.path.join(_ROOT, 'tools') not in sys.path:
    sys.path.insert(0, os.path.join(_ROOT, 'tools'))

import pe_map  # noqa: E402
from capstone import CS_ARCH_X86, CS_MODE_32, Cs  # noqa: E402

SERVER_DLL = os.path.join(_ROOT, 'runtime', 'disposable', 'base', 'game',
                          'Server.dll')
MODIFIER_CALL = '0x14007fb0'

EXPECTED_IDS = (
    list(range(3, 31)) + [33, 33, 34, 34, 34, 34, 35, 35]
    + list(range(42, 48)) + [50, 51, 52, 53, 54, 56])


def text_insns():
    image = pe_map.load(SERVER_DLL)
    out = []
    for section, vsize, vaddr, rawsize, rawptr in image.sections:
        if section.lower().startswith('.text'):
            out.extend(Cs(CS_ARCH_X86, CS_MODE_32).disasm(
                image.data[rawptr:rawptr + min(vsize, rawsize)],
                image.image_base + vaddr))
    return image, out


class TestModifierSites(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.image, cls.code = text_insns()
        cls.by_addr = {i.address: i for i in cls.code}

    def test_census_ids(self):
        # Byte pattern, not disassembly: capstone's linear sweep desyncs
        # on data-in-code (e.g. above 0x1400a2f3) and drops real movs.
        # `c7 44 24 04 <id> 00 00 00` = movl $id, 0x4(%esp).
        ids = []
        for insn in self.code:
            if insn.mnemonic != 'call' or insn.op_str != MODIFIER_CALL:
                continue
            off = self.image.va2off(insn.address, 1)
            window = self.image.data[max(0, off - 64):off]
            needle, found = b'\xc7\x44\x24\x04', None
            pos = window.rfind(needle)
            if pos >= 0 and pos + 8 <= len(window):
                imm = window[pos + 4:pos + 8]
                if imm[1:] == b'\x00\x00\x00':
                    found = imm[0]
            self.assertIsNotNone(
                found, 'call at %#x has no imm id above it' % insn.address)
            ids.append(found)
        self.assertEqual(len(ids), 48)
        self.assertEqual(sorted(ids), sorted(EXPECTED_IDS))

    def test_twin_row_fields(self):
        # id33 fn reads [row+0x84]/[row+0x88], id35 +0x8c/+0x90,
        # id34 +0x7c/+0x80 (AT&T field set, Intel syntax here).
        checks = {0x1400c636: '0x84', 0x1400c69d: '0x88',
                  0x1400c7be: '0x8c', 0x1400c825: '0x90',
                  0x1400c96b: '0x7c', 0x1400c9e4: '0x80'}
        for addr, field in checks.items():
            insn = self.by_addr[addr]
            self.assertIn(field, insn.op_str,
                          '%#x should read %s: %s %s'
                          % (addr, field, insn.mnemonic, insn.op_str))

    def test_id53_skill24_value(self):
        # EBP = skill[24] value: `mov ebp, eax` right after the second
        # 0x1400cb64 call that was pushed idx 0x18.
        mov = self.by_addr[0x1400ba91]
        self.assertEqual((mov.mnemonic, mov.op_str), ('mov', 'ebp, eax'))
        calls = [a for a in (0x1400ba72, 0x1400ba8c)
                 if self.by_addr[a].op_str == '0x1400cb64']
        self.assertEqual(calls, [0x1400ba72, 0x1400ba8c])

    def test_id30_shape(self):
        mov = self.by_addr[0x1400c133]
        self.assertEqual(mov.op_str, 'dword ptr [esp + 4], 0x1e')
        off = self.image.va2off(0x1408dbc0, 8)
        self.assertEqual(struct.unpack('<d', self.image.data[off:off + 8])[0],
                         1.5)
        off = self.image.va2off(0x1408dbd0, 4)
        self.assertAlmostEqual(
            struct.unpack('<f', self.image.data[off:off + 4])[0], 1.1,
            places=6)


if __name__ == '__main__':
    unittest.main()
