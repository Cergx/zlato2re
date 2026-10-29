"""Deterministic, verified Cyrillic font selection for PIL-rendered UI."""
import glob
import os
from functools import lru_cache

from PIL import ImageFont


_CYRILLIC_PROBE = 'АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯабвгдеёжзийклмнопрстуфхцчшщъыьэюя'
_MISSING_GLYPH_PROBE = '\u0378'


@lru_cache(maxsize=None)
def ui_font(size=18):
    """Return a pinned Windows font with distinct Cyrillic glyphs.

    Pillow's default bitmap font draws the same tofu box for unsupported
    Cyrillic. Prefer the established Windows font order, then a sorted system
    font scan, and refuse if the probe resolves to missing-glyph boxes.
    """
    windows_root = os.environ.get('WINDIR') or os.environ.get('SystemRoot')
    if not windows_root:
        raise RuntimeError('Windows font directory is not configured')
    font_dir = os.path.join(windows_root, 'Fonts')
    pinned = [os.path.join(font_dir, name) for name in
              ('times.ttf', 'arial.ttf', 'tahoma.ttf', 'verdana.ttf')]
    candidates = pinned + sorted(glob.glob(os.path.join(font_dir, '*.ttf')))
    for path in dict.fromkeys(candidates):
        try:
            font = ImageFont.truetype(path, size)
        except OSError:
            continue
        mask = font.getmask(_MISSING_GLYPH_PROBE)
        missing = (mask.size, bytes(mask))
        glyphs = []
        for character in _CYRILLIC_PROBE:
            mask = font.getmask(character)
            glyphs.append((mask.size, bytes(mask)))
        if (len(set(glyphs)) >= 20
                and all(glyph != missing for glyph in glyphs)):
            return font
    raise RuntimeError('no Cyrillic-capable font found')
