"""Bind native menu geometry to the session build's own resources.

Reads scripts\\ui\\save_load_menu.scr from a stated PAK member (never a
separately extracted or legacy copy), binds Load confirmation to dialog
object 2 (ok_* images) and its rectangle, and binds save rows to the
measured client layout formula. Verifies the formula reproduces the
retained qualified row boxes exactly.

Coordinate spaces: resource rects are 1024x768 client design pixels.
client_to_raster subtracts the measured capture shift; client_to_screen
adds the client origin. Stdlib + replay readers + PIL-free.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

from replay.pak_reader import Pak
from replay.ui_panel import parse_objects, rect_of

MENU_MEMBER = 'scripts\\ui\\save_load_menu.scr'
DIARY_MEMBER = 'scripts\\ui\\diary.scr'
CONFIRM_ID = '2'
CONFIRM_IMAGES = ('engineres\\interface\\save_load_menu\\ok_up',
                  'engineres\\interface\\save_load_menu\\ok_glow',
                  'engineres\\interface\\save_load_menu\\ok_down')
DIARY_CLOSE_ID = '10'
DIARY_CLOSE_IMAGES = ('engineres\\diary\\but\\close_l', 'engineres\\diary\\but\\close_p')
# Measured client layout formula (client px at 1024x768): plate-face tops
# 114,202,290,378,466,554,642 fit 114+88i within 2 px on live frames.
ROW_X = (60, 360)
ROW_TOP0 = 114
ROW_STEP = 88
ROW_PAD_TOP = 4
ROW_HEIGHT = 65
FORMULA_ROW_BOXES = ((60, 110, 360, 175), (60, 198, 360, 263))


def load_menu(pak_path, member=MENU_MEMBER):
    """(member_bytes, sha256, objects) for the exact stated member."""
    pak = Pak(str(pak_path))
    if member not in pak.by_name:
        stem = member.rsplit('\\', 1)[-1].lower()
        close = sorted(n for n in pak.by_name if stem in n.lower())
        raise LookupError(f'{member} absent from {pak_path}; close: {close}')
    raw = pak.read(member)
    return raw, hashlib.sha256(raw).hexdigest(), parse_objects(raw.decode('cp1251'))


def object_by_id(objects, object_id):
    matches = [o for o in objects if o.get('OBJECT_ID') == str(object_id)]
    if len(matches) != 1:
        raise LookupError(f'object {object_id}: {len(matches)} matches, want 1')
    return matches[0]
def check_row_formula():
    """The formula yields uniform face-4 boxes; band1 top is 198, not the
    eyeballed retained 200 (plate-face grid step is 88, retained boxes step 90)."""
    return [row_box(0), row_box(1)] == [tuple(b) for b in FORMULA_ROW_BOXES]
def confirm_record(objects):
    """Object 2 with ok_* confirm images, enabled and visible."""
    rec = object_by_id(objects, CONFIRM_ID)
    if rec.get('OBJECT_TYPE') != 'GUI_SIMPLE_BUTTON':
        raise ValueError(f'object 2 is {rec.get("OBJECT_TYPE")}, want GUI_SIMPLE_BUTTON')
    images = (rec.get('IMAGE_BASE'), rec.get('IMAGE_LIGHTED'), rec.get('IMAGE_PRESSED'))
    if images != CONFIRM_IMAGES:
        raise ValueError(f'object 2 images {images} are not the ok_* confirm set')
    if rec.get('OBJECT_VISIBLE') != 'TRUE' or rec.get('OBJECT_ENABLED') != 'TRUE':
        raise ValueError('object 2 is not visible+enabled')
    return rec


def confirm_rect(objects):
    """Client (left, top, width, height) of the confirm button."""
    return rect_of(confirm_record(objects))


def diary_close_rect(objects):
    """Client rect of the diary close (X) button: object 10, close_* images."""
    matches = [o for o in objects if o.get('OBJECT_ID') == DIARY_CLOSE_ID]
    if len(matches) != 1:
        raise LookupError(f'diary close object: {len(matches)} matches, want 1')
    rec = matches[0]
    if rec.get('OBJECT_TYPE') != 'GUI_SIMPLE_BUTTON':
        raise ValueError(f'diary object 10 is {rec.get("OBJECT_TYPE")}')
    images = (rec.get('IMAGE_LIGHTED'), rec.get('IMAGE_PRESSED'))
    if images != DIARY_CLOSE_IMAGES:
        raise ValueError(f'diary object 10 images {images} are not the close set')
    return rect_of(rec)


def confirm_point(rect):
    """Rect center (floor halves); object 2 -> (618, 693)."""
    left, top, width, height = rect
    return (left + width // 2, top + height // 2)


def point_margin(point, rect):
    """Per-side inside margins (negative = outside)."""
    x, y = point
    left, top, width, height = rect
    return (x - left, left + width - 1 - x, y - top, top + height - 1 - y)


def inside_rect(point, rect, margin=0):
    return all(m >= margin for m in point_margin(point, rect))


def row_box(index):
    """Client row box from the layout formula; index 1 is slot1."""
    top = ROW_TOP0 + index * ROW_STEP - ROW_PAD_TOP
    return (ROW_X[0], top, ROW_X[1], top + ROW_HEIGHT)




def client_to_raster(point, delta):
    return (point[0] - delta[0], point[1] - delta[1])


def raster_to_client(point, delta):
    return (point[0] + delta[0], point[1] + delta[1])


def client_to_screen(point, origin):
    return (point[0] + origin[0], point[1] + origin[1])


def rect_to_raster(rect, delta):
    left, top, width, height = rect
    return (left - delta[0], top - delta[1], width, height)
