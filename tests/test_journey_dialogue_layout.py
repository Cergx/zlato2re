"""Focused non-desktop layout check for fitted shared-journey dialogue."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'replay'))

from input_play import fitted_dialogue_layout


class TestJourneyDialogueLayout(unittest.TestCase):

    def test_long_guardian_text_keeps_every_word_inside_narrow_frame(self):
        lines = (
            'Здоровья тебе, друг! Ты не представляешь, как я рад тебя видеть '
            'здесь! Еще раз огромное тебе спасибо за помощь...',
            '1. Пожалуйста. Пока.',
        )
        font, wrapped, box, line_height = fitted_dialogue_layout(
            lines, (552, 360), 'Стражник Позвизд')
        self.assertLessEqual(box[2], 552)
        self.assertLessEqual(box[3], 360)
        self.assertGreater(font.size, 8)
        self.assertGreater(line_height, 0)
        self.assertEqual(' '.join(' '.join(wrapped).split()),
                         ' '.join(' '.join(lines).split()))


if __name__ == '__main__':
    unittest.main()
