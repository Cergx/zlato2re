"""MDSC level-mask interpretation - scoped, not part of the generic CSX decoder.

CSX is a general graphical container: 19705 CSX ship across Data/*.pak
(levels.pak 8454, wear.pak 6164, persons.pak 4902, magic.pak 148,
engineres.pak 26+11), of which only **5859 are the level-mask population** under
`levels\\pack\\<lvl>\\bitmaps\\masks\\`. `anim_*` (5618) and other path classes
(8228) are different consumers and MUST NOT be read with these rules.

Rules here apply ONLY to resources BLK_MDSC actually references as masks:

  COLOUR KEY  raw B,G,R,A == (255, 0, 255, 0)  -> zero coverage.
  COVERAGE    the green channel of a non-key magenta-family entry.

Both are CORPUS-SUPPORTED, not native-proven. The key must stay EXACT equality:
near-magenta values such as (255,128,255) are real ~50% coverage, so a tolerant
key would erase every anti-aliased edge in the corpus.
"""

KEY = (255, 0, 255, 0)


def coverage(raw):
    """Coverage 0..255 for a referenced mask entry, or None if not mask-family."""
    b, g, r, a = raw
    if raw == KEY:
        return 0
    # Mask family: magenta-dominant, differing only in green. g == 255 (pure
    # white) is the FULL-COVERAGE endpoint of the same ramp - it must NOT be
    # classed off-family, or the entire content of every mask is discarded.
    if r == 255 and b == 255:
        return g
    return None


def mask_layer(m):
    """Build an RGBA overlay from a decoded mask using coverage as alpha.

    Returns (image, non_mask_pixels) - the second value counts pixels whose
    colour is outside the magenta family, i.e. real paint the mask would supply.
    """
    from PIL import Image
    img = Image.new('RGBA', (m.width, m.height), (0, 0, 0, 0))
    px = img.load()
    off_family = 0
    for y in range(m.height):
        for x in range(m.width):
            c = coverage(m.raw(x, y))
            if c is None:
                # NOT mask-family. Do NOT paint it: the mask model is only
                # supported for magenta-family entries, and painting unknown
                # colours opaque destroyed the l1_3 validation rect (20218 of
                # its pixels) in an earlier revision.
                off_family += 1
                continue
            if c == 0:
                px[x, y] = (0, 0, 0, 0)
            else:
                px[x, y] = (255, 255, 255, c)
    return img, off_family