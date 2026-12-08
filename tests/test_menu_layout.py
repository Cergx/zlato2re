import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

"""Unit tests for automation.menu_layout pure geometry (no fixtures)."""
import unittest

from automation.menu_layout import (check_row_formula, client_to_raster,
                                    client_to_screen, confirm_point, confirm_record,
                                    diary_close_rect, inside_rect, point_margin,
                                    raster_to_client, rect_to_raster, row_box)

class MenuLayoutTest(unittest.TestCase):
    def test_row_formula_boxes(self):
        self.assertTrue(check_row_formula())
        self.assertEqual(row_box(0), (60, 110, 360, 175))
        self.assertEqual(row_box(1), (60, 198, 360, 263))

    def test_confirm_record_and_center(self):
        rec = {'OBJECT_ID': '2', 'OBJECT_TYPE': 'GUI_SIMPLE_BUTTON', 'OBJECT_VISIBLE': 'TRUE',
               'OBJECT_ENABLED': 'TRUE', 'OBJECT_LEFT': '581', 'OBJECT_TOP': '659',
               'OBJECT_WIDTH': '75', 'OBJECT_HEIGHT': '69',
               'IMAGE_BASE': 'engineres\\interface\\save_load_menu\\ok_up',
               'IMAGE_LIGHTED': 'engineres\\interface\\save_load_menu\\ok_glow',
               'IMAGE_PRESSED': 'engineres\\interface\\save_load_menu\\ok_down'}
        self.assertIs(confirm_record([rec]), rec)
        self.assertEqual(confirm_point((581, 659, 75, 69)), (618, 693))
        with self.assertRaises(ValueError):
            confirm_record([dict(rec, IMAGE_BASE='engineres\\interface\\save_load_menu\\close_up')])
    def test_diary_close_rect_and_center(self):
        rec = {'OBJECT_ID': '10', 'OBJECT_TYPE': 'GUI_SIMPLE_BUTTON',
               'OBJECT_LEFT': '909', 'OBJECT_TOP': '687',
               'OBJECT_WIDTH': '71', 'OBJECT_HEIGHT': '65',
               'IMAGE_LIGHTED': 'engineres\\diary\\but\\close_l',
               'IMAGE_PRESSED': 'engineres\\diary\\but\\close_p'}
        rect = diary_close_rect([rec])
        self.assertEqual(rect, (909, 687, 71, 65))
        self.assertEqual(confirm_point(rect), (944, 719))
        self.assertTrue(inside_rect((944, 719), rect, margin=10))
        self.assertTrue(inside_rect((943, 720), rect, margin=10))
        with self.assertRaises(ValueError):
            diary_close_rect([dict(rec, IMAGE_PRESSED='engineres\\diary\\but\\1')])

    def test_confirm_center_and_margins(self):
        rect = (581, 659, 75, 69)
        self.assertEqual(confirm_point(rect), (618, 693))
        self.assertTrue(inside_rect((618, 693), rect, margin=10))
        self.assertEqual(point_margin((618, 693), rect), (37, 37, 34, 34))

    def test_miss_point_outside_confirm_rect(self):
        rect = (581, 659, 75, 69)
        self.assertFalse(inside_rect((693, 656), rect))
        self.assertEqual(point_margin((693, 656), rect), (112, -38, -3, 71))

    def test_transform_round_trips(self):
        self.assertEqual(client_to_raster((618, 693), (8, 31)), (610, 662))
        self.assertEqual(raster_to_client((610, 662), (8, 31)), (618, 693))
        self.assertEqual(client_to_screen((618, 693), (8, 31)), (626, 724))
        self.assertEqual(rect_to_raster((581, 659, 75, 69), (8, 31)), (573, 628, 75, 69))


if __name__ == '__main__':
    unittest.main()
