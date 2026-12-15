import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from replay.vk_keys import (DEFAULT_TARGET, VK_DISPATCH, VK_MAX, VK_MIN,
                            classify)

# Client.dll FUN_12035758 jump table @0x1212555C, read
# section-mapped 2026-12-15: 18 distinct in-range keys, every
# other in-range key on the shared no-op default 0x12035A9A.


class VkKeysTest(unittest.TestCase):
    def test_table_shape(self):
        self.assertEqual((VK_MIN, VK_MAX), (0x09, 0x78))
        self.assertEqual(len(VK_DISPATCH), 18)
        for vk, (target, _action) in VK_DISPATCH.items():
            self.assertTrue(VK_MIN <= vk <= VK_MAX)
            self.assertNotEqual(target, DEFAULT_TARGET)

    def test_edit_cursor_and_history_keys(self):
        cases = {
            0x09: 'complete', 0x0D: 'submit', 0x21: 'page_down',
            0x22: 'page_up', 0x23: 'cursor_end', 0x24: 'cursor_home',
            0x25: 'cursor_left', 0x26: 'history_prev',
            0x27: 'cursor_right', 0x28: 'history_next',
            0x2E: 'delete_char',
        }
        for vk, action in cases.items():
            self.assertEqual(classify(vk), (action, True))

    def test_escape_is_only_unhandled(self):
        self.assertEqual(classify(0x1B), ('cancel', False))

    def test_clipboard_requires_ctrl(self):
        for vk, action in ((0x43, 'copy'), (0x56, 'paste'),
                           (0x58, 'cut'), (0x63, 'copy'),
                           (0x76, 'paste'), (0x78, 'cut')):
            self.assertEqual(classify(vk), ('noop', True))
            self.assertEqual(classify(vk, ctrl=True), (action, True))

    def test_shared_handler_pairs(self):
        # C/numpad-3, V/F7, X/F9 share one target each.
        for a, b in ((0x43, 0x63), (0x56, 0x76), (0x58, 0x78)):
            self.assertEqual(VK_DISPATCH[a][0], VK_DISPATCH[b][0])

    def test_default_noop(self):
        # In-range unlisted keys and out-of-range keys both land
        # on the consumed no-op default.
        for vk in (0x0A, 0x41, VK_MIN - 1, VK_MAX + 1, 0x00):
            self.assertEqual(classify(vk), ('noop', True))


if __name__ == '__main__':
    unittest.main()
