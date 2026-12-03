"""Unit tests for automation.menu_layout pure geometry (no fixtures)."""
import unittest

from automation.menu_layout import (check_row_formula, client_to_raster,
                                    client_to_screen, confirm_point,
                                    inside_rect, point_margin, raster_to_client,
                                    rect_to_raster, row_box)


class MenuLayoutTest(unittest.TestCase):
    def test_row_formula_boxes(self):
        self.assertTrue(check_row_formula())
        self.assertEqual(row_box(0), (60, 110, 360, 175))
        self.assertEqual(row_box(1), (60, 198, 360, 263))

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
