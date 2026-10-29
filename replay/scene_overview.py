"""PORT_ONLY resource-backed scene overview with camera rectangle and mover marker.

Coordinate contract (RL_5, verified Iter1393):
- scene extent: decoded scene width/height (RL_5: 1200x1062).
- viewport extent: movement.scenario['viewport_extent'] (crop of the fitted frame).
- camera origin: movement.camera, clamped to scene minus viewport via
  GroundMovement.pan_camera semantics (follow disabled on manual pan).
- overview mapping: fitted linear scene->overview scale; click maps back
  through the inverse scale, then clamps to the same camera bounds.
- mover marker: movement.controlled.world_position, drawn at the same scale.
No native fog-of-war, actor discovery, or minimap semantics claimed.
"""
from PIL import Image, ImageDraw


def overview_geometry(scene_size, overview_size):
    """Return (scale, fitted_size) mapping scene pixels to overview pixels."""
    sw, sh = (int(v) for v in scene_size)
    ow, oh = (int(v) for v in overview_size)
    if sw < 1 or sh < 1 or ow < 1 or oh < 1:
        raise ValueError('scene and overview sizes must be positive')
    scale = min(ow / sw, oh / sh)
    return scale, (int(sw * scale), int(sh * scale))


def clamp_camera(scene_size, viewport_extent, x, y):
    """Clamp a camera origin to scene minus viewport (pan_camera semantics)."""
    sw, sh = scene_size
    vw, vh = viewport_extent
    return (min(max(int(x), 0), max(sw - vw, 0)),
            min(max(int(y), 0), max(sh - vh, 0)))


_BACKING_CACHE = {}


def overview_backing(scene, overview_size=(240, 212)):
    """Return the cached decoded+fitted backing image for one scene/size."""
    key = (id(scene), tuple(int(v) for v in overview_size))
    cached = _BACKING_CACHE.get(key)
    if cached is None:
        import io as _io
        full = Image.open(_io.BytesIO(scene.lightmap_bytes)).convert('RGB')
        _, fitted = overview_geometry(full.size, overview_size)
        cached = full.resize(fitted, Image.NEAREST)
        _BACKING_CACHE[key] = cached
    return cached

def overview_click_to_camera(scene_size, viewport_extent, overview_size, px, py):
    """Map an overview click to a clamped camera origin; outside returns None."""
    scale, fitted = overview_geometry(scene_size, overview_size)
    if not (0 <= px < fitted[0] and 0 <= py < fitted[1]):
        return None
    vw, vh = viewport_extent
    cx = int(px / scale - vw / 2)
    cy = int(py / scale - vh / 2)
    return clamp_camera(scene_size, viewport_extent, cx, cy)


def render_overview(scene_image, camera, viewport_extent, mover_xy, overview_size=(240, 212), scene_width=None):
    """Draw live overlays on the ALREADY-FITTED cached backing.

    scene_image must come from overview_backing for the same overview_size;
    only the camera rectangle and mover marker are drawn, on a copy, so the
    cache is never mutated and no re-decode/resize happens per refresh.
    scene_width is the full scene width the backing was fitted from.
    """
    small = scene_image.copy()
    scale = (small.width / scene_width) if scene_width else overview_geometry(scene_image.size, overview_size)[0]
    draw = ImageDraw.Draw(small)
    x, y = camera
    vw, vh = viewport_extent
    draw.rectangle([x * scale, y * scale, (x + vw) * scale, (y + vh) * scale],
                   outline=(255, 220, 60), width=2)
    mx, my = mover_xy
    r = 4
    draw.ellipse([mx * scale - r, my * scale - r, mx * scale + r, my * scale + r],
                 fill=(80, 200, 255), outline=(255, 255, 255))
    return small
