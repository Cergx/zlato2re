"""Load-picker gate in one client coordinate system.

C532 sampled fixed raster boxes while the capture was shifted by (8, 31):
raster pixel (x, y) shows client (x + dx, y + dy).  This gate measures the
shift from the capture itself (right/bottom black pad), validates the
raster->client transform on the green selection outline against the
client-space row boxes from the measured layout formula, reads selection
as outline contrast (not absolute gray means), and takes focus from window
metadata, never from pixels.

Only PIL, automation.menu_layout and the standard library; no desktop I/O,
no side effects.
"""
from __future__ import annotations

from PIL import Image, ImageChops, ImageStat

from automation.menu_layout import FORMULA_ROW_BOXES, ROW_X

CLIENT_SIZE = (1024, 768)
ROW_BANDS = tuple((box[1], box[3]) for box in FORMULA_ROW_BOXES)  # row0 quicksave / row1 slot1
OUTLINE_X_CLIENT = (48, 388)  # client-space x window for the outline scan
OUTLINE_SELECTED_MIN = 200
OUTLINE_OTHER_MAX = 20
GREEN_MARGIN = 20
TOP_TOLERANCE_PX = 8  # observed top-edge placement 1-3 px inside the box top
OVERLAP_MIN_PX = 290  # observed outline/box x overlap 295 px
ANCHOR_MAD_MAX = 3.0  # observed stationary MAD 0.0
PAD_MAX_PX = 64
# Client-space stationary patches (retained raster patches + (8, 31)),
# pixel-identical across the retained pair once mapped onto the raster.
# These verify frame-to-frame stability only; they do NOT locate buttons
# or hitboxes. "chains_above_confirm" is chains/background above the plate.
STATIONARY_BOXES = {
    "title": (408, 31, 753, 91),
    "chains_above_confirm": (653, 621, 733, 691),
    "chains_above_cancel": (783, 621, 863, 691),
    "pages": (108, 671, 343, 721),
    "plate_row2": (58, 281, 418, 341),
}


def measure_pad(image):
    """Right/bottom black extent; the shift hypothesis (dx, dy)."""
    gray = image.convert("RGB")
    bbox = ImageChops.difference(gray, Image.new("RGB", gray.size)).getbbox()
    if bbox is None:
        return {"pad": None, "reason": "blank_frame"}
    w, h = gray.size
    return {"pad": (w - bbox[2], h - bbox[3]), "content_origin": bbox[:2],
            "content_end": bbox[2:]}


def green_row_counts(image, delta, x0=None, x1=None):
    """Green-dominant pixel count per raster row inside the mapped window."""
    x0, x1 = (x0, x1) if x0 is not None else (OUTLINE_X_CLIENT[0] - delta[0], OUTLINE_X_CLIENT[1] - delta[0])
    pixels = image.convert("RGB").load()
    counts = []
    for y in range(image.size[1]):
        green = 0
        for x in range(x0, x1):
            r, g, b = pixels[x, y]
            if g - max(r, b) > GREEN_MARGIN:
                green += 1
        counts.append(green)
    return counts


def _groups(rows):
    clusters, current = [], []
    for y in rows:
        if current and y > current[-1] + 1:
            clusters.append(current)
            current = []
        current.append(y)
    if current:
        clusters.append(current)
    return clusters


def outline_edges(counts):
    """Contiguous raster rows with a full outline edge (>= selected minimum)."""
    return _groups([y for y, c in enumerate(counts) if c >= OUTLINE_SELECTED_MIN])


def outline_x_span(image, y_top, delta, rows=3):
    """Raster [xmin, xmax] of green pixels in the top-edge rows."""
    pixels = image.convert("RGB").load()
    x0, x1 = OUTLINE_X_CLIENT[0] - delta[0], OUTLINE_X_CLIENT[1] - delta[0]
    xs = [x for y in range(y_top, y_top + rows) for x in range(x0, x1)
          if (lambda r, g, b: g - max(r, b) > GREEN_MARGIN)(*pixels[x, y])]
    return (min(xs), max(xs)) if xs else None


def row_means_client(image, delta):
    """Grayscale means of the retained client row boxes mapped onto the raster."""
    dx, dy = delta
    x0, x1 = ROW_X
    return [ImageStat.Stat(image.crop((x0 - dx, lo - dy, x1 - dx, hi - dy)).convert("L")).mean[0]
            for lo, hi in ROW_BANDS]


def old_rule_accepts(means):
    """Retained C532 grayscale rule; accepts both reindexed frames."""
    row0, row1 = means
    return row1 > row0 + 3 and abs(row1 - 142.63) < 10 and abs(row0 - 131.36) < 10


def stationary_mad(first, second, delta, boxes=None):
    """Mean RGB delta per stationary client box mapped onto both rasters."""
    dx, dy = delta
    out = {}
    for key, box in (boxes or STATIONARY_BOXES).items():
        x0, y0, x1, y1 = box
        raster = (x0 - dx, y0 - dy, x1 - dx, y1 - dy)
        out[key] = round(sum(ImageStat.Stat(
            ImageChops.difference(first.crop(raster), second.crop(raster))).mean) / 3, 3)
    return out


def foreground_ok(record, expected):
    """Focus/identity verdict from window metadata only."""
    if not record.get("foreground"):
        return False, "focus_lost"
    for key in ("hwnd", "pid"):
        if record.get(key) != expected.get(key):
            return False, f"identity_mismatch:{key}"
    if (record.get("process_path") or "").casefold() != (expected.get("process_path") or "").casefold():
        return False, "identity_mismatch:process_path"
    return True, "foreground_valid"


def decide(image, geometry, foreground, expected_identity, reference=None):
    """ACCEPT slot1-selected picker frame, else REJECT with a concrete reason.

    geometry: window_rect, client_rect, client_size, requested_capture_bbox,
    raster_size.  reference: earlier raster with equal measured shift for the
    stationary-anchor comparison.
    """
    measured = {"raster_size": list(image.size)}
    if tuple(image.size) != tuple(geometry["client_size"]):
        return {"decision": "REJECT", "reason": "raster_not_client_size", "measured": measured}
    pad = measure_pad(image)
    measured["pad"] = pad
    if pad["pad"] is None or pad["content_origin"] != (0, 0):
        return {"decision": "REJECT", "reason": "mapping_unverified:pad_shape", "measured": measured}
    dx, dy = pad["pad"]
    measured["delta"] = [dx, dy]
    if dx > PAD_MAX_PX or dy > PAD_MAX_PX:
        return {"decision": "REJECT", "reason": "mapping_unverified:pad_too_large", "measured": measured}
    counts = green_row_counts(image, (dx, dy))
    edges = outline_edges(counts)
    measured["outline_edge_groups"] = edges
    if len(edges) != 2 or any(len(g) > 3 for g in edges):
        return {"decision": "REJECT", "reason": "mapping_unverified:outline_shape", "measured": measured}
    top, bottom = edges[0][0], edges[1][-1]
    band = next((i for i, (lo, hi) in enumerate(ROW_BANDS)
                 if lo <= top + dy <= lo + TOP_TOLERANCE_PX and bottom + dy < hi), None)
    measured["selected_band"] = band
    measured["outline_client_top"] = top + dy
    measured["outline_client_bottom"] = bottom + dy
    if band is None:
        return {"decision": "REJECT", "reason": "mapping_unverified:outline_outside_known_bands",
                "measured": measured}
    span = outline_x_span(image, top, (dx, dy))
    measured["outline_raster_span"] = list(span) if span else None
    if span is None:
        return {"decision": "REJECT", "reason": "mapping_unverified:no_outline_span", "measured": measured}
    overlap = max(0, min(span[1] + dx, ROW_X[1]) - max(span[0] + dx, ROW_X[0]))
    measured["outline_client_span"] = [span[0] + dx, span[1] + dx]
    measured["outline_box_overlap"] = overlap
    if overlap < OVERLAP_MIN_PX:
        return {"decision": "REJECT", "reason": "mapping_unverified:outline_box_mismatch",
                "measured": measured}
    other = 1 - band
    olo, ohi = ROW_BANDS[other]
    other_max = max(counts[max(olo - dy, 0):max(ohi - dy, 0)] or [0])
    measured["other_band_max"] = other_max
    if other_max >= OUTLINE_OTHER_MAX:
        return {"decision": "REJECT", "reason": "selection_ambiguous:contrast", "measured": measured}
    if reference is not None:
        mad = stationary_mad(reference, image, (dx, dy))
        measured["stationary_mad"] = mad
        if max(mad.values()) > ANCHOR_MAD_MAX:
            return {"decision": "REJECT", "reason": "mapping_unverified:anchors_moved",
                    "measured": measured}
    ok, focus_reason = foreground_ok(foreground, expected_identity)
    measured["focus"] = focus_reason
    if not ok:
        return {"decision": "REJECT", "reason": focus_reason, "measured": measured}
    if band != 1:
        return {"decision": "REJECT", "reason": f"wrong_row_selected:band{band}", "measured": measured}
    return {"decision": "ACCEPT", "reason": "slot1_outline_contrast_and_valid_foreground",
            "measured": measured}
