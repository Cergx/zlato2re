"""The server's CScript command table, read from the binary.

The table is registered as pairs:

    push <id>; push <name pointer>; mov ecx, [0x14088DE0]; call 0x14005E78
    push <handler>; push <id>; mov ecx, [0x14088DDC]; call 0x14004D00

This pins the 65 entries and, more importantly, ties the evaluator's command
constants to the binary that defines them: a wrong constant silently
misinterprets a dialogue graph, which no page-level test can catch.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
if os.path.join(_ROOT, 'replay') not in sys.path:
    sys.path.insert(0, os.path.join(_ROOT, 'replay'))
if os.path.join(_ROOT, 'tools') not in sys.path:
    sys.path.insert(0, os.path.join(_ROOT, 'tools'))

import cs_dialogue  # noqa: E402
import pe_map  # noqa: E402
from capstone import CS_ARCH_X86, CS_MODE_32, Cs  # noqa: E402

SERVER_DLL = os.path.join(_ROOT, 'runtime', 'disposable', 'base', 'game',
                          'Server.dll')
NAME_CLASS = 0x14088DE0
HANDLER_CLASS = 0x14088DDC
REGISTER_NAME = '0x14005e78'
REGISTER_HANDLER = '0x14004d00'
EXPECTED_COUNT = 65


def command_table():
    """(id, name, handler) for every registered CScript command."""
    image = pe_map.load(SERVER_DLL)
    code = []
    for section, vsize, vaddr, rawsize, rawptr in image.sections:
        if section.lower().startswith('.text'):
            code.extend(Cs(CS_ARCH_X86, CS_MODE_32).disasm(
                image.data[rawptr:rawptr + min(vsize, rawsize)],
                image.image_base + vaddr))
    rows = []
    for index, insn in enumerate(code):
        if insn.mnemonic != 'call' or insn.op_str != REGISTER_NAME:
            continue
        if (index < 3
                or ('0x%x' % NAME_CLASS) not in code[index - 1].op_str.lower()):
            continue
        id_push, name_push = code[index - 3], code[index - 2]
        if id_push.mnemonic != 'push' or name_push.mnemonic != 'push':
            continue
        try:
            command = int(id_push.op_str, 16)
            name_va = int(name_push.op_str, 16)
        except ValueError:
            continue
        offset = image.va2off(name_va)
        name = image.data[offset:offset + 48].split(b'\x00')[0]
        handler = None
        for ahead in range(index + 1, min(index + 8, len(code))):
            if code[ahead].mnemonic == 'call' and code[ahead].op_str == REGISTER_HANDLER:
                for back in range(max(index + 1, ahead - 4), ahead):
                    if (code[back].mnemonic == 'push'
                            and code[back].op_str.startswith('0x140')):
                        handler = int(code[back].op_str, 16)
                        break
                break
        rows.append((command, name.decode('cp1251', 'replace'), handler))
    return rows


class TestCommandTable(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.table = command_table()
        cls.by_name = {name: (command, handler)
                       for command, name, handler in cls.table}

    def test_the_table_is_the_measured_sixty_five_entries(self):
        self.assertEqual(len(self.table), EXPECTED_COUNT)
        self.assertEqual(len(self.by_name), EXPECTED_COUNT)
        # The control: a specific entry with a known handler.
        self.assertEqual(self.by_name['D_Say'], (0x01000004, 0x1403FC10))

    def test_the_start_dialog_command_exists(self):
        """C118's 20-command census missed this: it matched one idiom only."""
        self.assertEqual(self.by_name['RS_StartDialog'], (0x03000004, 0x14041FF0))

    def test_every_evaluator_constant_matches_its_binary_name(self):
        pairs = ((cs_dialogue.D_SAY, 'D_Say'),
                 (cs_dialogue.D_ANSWER, 'D_Answer'),
                 (cs_dialogue.D_CLOSE_DIALOG, 'D_CloseDialog'),
                 (cs_dialogue.D_PLAY_SOUND, 'D_PlaySound'),
                 (cs_dialogue.D_QUEST_COMPLETE, 'RS_QuestComplete'),
                 (cs_dialogue.RS_PERSON_ADD_ITEM, 'RS_PersonAddItem'),
                 (cs_dialogue.RS_STAGE_ENABLE, 'RS_StageEnable'),
                 (cs_dialogue.RS_STORYLINE_ENABLE, 'RS_StorylineQuestEnable'),
                 (cs_dialogue.RS_SET_LOCATION_ACCESS, 'RS_SetLocationAccess'),
                 (cs_dialogue.RS_ADD_TO_HERO_PARTY_NAME, 'RS_AddToHeroPartyName'),
                 (cs_dialogue.RS_REMOVE_FROM_HERO_PARTY_NAME,
                  'RS_RemoveFromHeroPartyName'),
                 (cs_dialogue.RS_ALLY_CMD, 'RS_AllyCmd'),
                 (cs_dialogue.RS_ADD_EXP, 'RS_AddExp'),
                 (cs_dialogue.RS_PERSON_REMOVE_ITEM, 'RS_PersonRemoveItem'),
                 (cs_dialogue.RS_ENABLE_TRIGGER, 'RS_EnableTrigger'),
                 (cs_dialogue.RS_DEL_PERSON, 'RS_DelPerson'),
                 (cs_dialogue.RS_ADD_PERSON_1, 'RS_AddPerson_1'),
                 (cs_dialogue.RS_ADD_PERSON_2, 'RS_AddPerson_2'),
                 (cs_dialogue.RS_SET_SPECIAL_PERK, 'RS_SetSpecialPerk'),
                 (cs_dialogue.WD_LOAD_AREA, 'WD_LoadArea'),
                 (cs_dialogue.RS_SET_WEATHER, 'RS_SetWeather'),
                 (cs_dialogue.RS_SET_INJURED, 'RS_SetInjured'),
                 (cs_dialogue.RS_SET_UNDEAD_STATE, 'RS_SetUndeadState'),
                 (cs_dialogue.RS_CLEAR_EVENT, 'RS_ClearEvent'),
                 (cs_dialogue.LE_CAST_MAGIC, 'LE_CastMagic'),
                 (cs_dialogue.WD_SET_VISIBLE, 'WD_SetVisible'))
        for constant, name in pairs:
            self.assertIn(name, self.by_name)
            self.assertEqual(self.by_name[name][0], constant,
                             '%s is not 0x%08X' % (name, constant))


if __name__ == '__main__':
    unittest.main(verbosity=2)
