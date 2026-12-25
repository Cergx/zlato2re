"""Portable viewer over the recovered GoldenLand resource slice.

`--play` defaults to real l1_3 resources and captured Kotar checkpoints.
`--play l93_4` exposes the PORT_ONLY interaction path. V toggles a PORT_ONLY
inventory panel; the map button opens a static PORT_ONLY global-map view. A
missing or ambiguous required name table yields a named refusal before any map
window is published. In the ordinary fitted `l1_3` viewer, the source-pinned
GPanel object 1 hit reaches the existing read-only live-owner consumer only
while its source and current owner are admitted. This is not the native
characteristics panel or an item grid. The visible inventory button and V remain.
PORT_ONLY viewport pan uses `h/j/k/l` or visible pan buttons. In the ordinary
fitted `l1_3` viewer, the unmodified `j`/`J` keysym is reserved for the guarded
Journal action; lock-key state is ignored and the visible pan-down button
remains. Other modes retain `j` pan. Pan moves only the world view; exact native
crop/step/bounds are unproven.
Levels with SEF `scr_inv` entries expose a read-only linked inventory-resource
preview; this does not establish merchant, ownership, or transaction semantics.
The save-slot browser reads configured authoritative saves and can show
BT_HERO wallet/owner rows. On non-`rl_5` views, a selected exact saved area
can load into the generic debug mover only after an explicit user-entered
source-pixel start; it does not restore actor identity, position, or world
state. The viewer never writes native saves.
`--play --checkpoint-path PATH` saves and `--play --resume-checkpoint PATH`
supports the calculated closed Kotar l1_3, settled RL_5, and original-profile
l10_1 Hero-owner PORT_ONLY sessions. Project-local JSON checkpoints are
resource-checked, not native saves or world restores.
`--smoke` checks only the record-backed l1_3 checkpoints and exits without
launching GoldenLand. `--play rl_5` runs the native-supported movement corridor
at scale 1. Left clicks command entity1 through the captured native occupancy
snapshot: direct routes plus monotonic recovered north/west, north/east,
south/west and south/east indirect slices. The frozen synthetic control remains
separate and synthetic.
Other modes use H/J/K/L for view-only pan; ordinary fitted `l1_3` reserves an
unmodified `j`/`J` keysym for the guarded Journal action.
"""

# Narrow shared seam for real-callback acceptance tests. The production scene
# switch publishes the same installed state the verifier observes.
PORT_INSTALL_OBSERVER = None
import hashlib
import io
import os
import sys
import time

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)
OUT_DIR = os.path.join(_REPO, '.tmp', 'out')

_REPLAY = os.path.dirname(os.path.abspath(__file__))
if _REPLAY not in sys.path:
    sys.path.insert(0, _REPLAY)

from entity_presentation import CONTROLLED_ACTOR_BINDING, EntityPresentation
from sound_map import anim_sfx
from host_data import pak_data_dir
from scene_render import (DEBUG_MARK, Player, _composite_persons,
                          load_player_bmp, render_with_player)
from ui_font import ui_font
from placed_session import (PORT_ONLY_RANDOM_SEED, PlacedSession,
                            PlacedSessionRefused, dialogue_phrase_texts,
                            placed_session_inputs)

KEYMAP = {
    'right': (1, 0),
    'left': (-1, 0),
    'down': (0, 1),
    'up': (0, -1),
}

# VIEWPORT-ONLY keys, deliberately distinct from KEYMAP above. The runtime
# observation is a native VK_UP pan, but the port's arrow keys already drive
# the PORT_ONLY debug player and rebinding them would fuse the view transform
# to player coordinates, which the NEXT forbids. In fitted l1_3, the Journal
# shortcut consumes j; the visible pan-down button remains. Other modes retain
# all four keyboard pan keys.
PAN_KEYMAP = {
    'h': (-1, 0),
    'l': (1, 0),
    'k': (0, -1),
    'j': (0, 1),
}

SUB_X, SUB_Y = 24, 18
VIEWPORT_STEP = 16
_VIEWPORT_FRACTION_NUMERATOR = 4
_VIEWPORT_FRACTION_DENOMINATOR = 5


def viewport_geometry(image_size):
    """Return the PORT_ONLY crop size and maximum source-pixel offset."""
    width, height = (int(value) for value in image_size)
    if width < 1 or height < 1:
        raise ValueError('viewport image dimensions must be positive')
    crop_width = max(
        1, width * _VIEWPORT_FRACTION_NUMERATOR //
        _VIEWPORT_FRACTION_DENOMINATOR)
    crop_height = max(
        1, height * _VIEWPORT_FRACTION_NUMERATOR //
        _VIEWPORT_FRACTION_DENOMINATOR)
    return crop_width, crop_height, width - crop_width, height - crop_height


def clamp_viewport_offset(image_size, offset):
    """Clamp the independent viewport origin to its PORT_ONLY scene bounds."""
    _crop_width, _crop_height, max_x, max_y = viewport_geometry(image_size)
    x, y = (int(value) for value in offset)
    return min(max(x, 0), max_x), min(max(y, 0), max_y)


def crop_viewport(image, offset):
    """Apply one shared PORT_ONLY world-view transform, preserving frame size.

    The central 80% crop is nearest-neighbour enlarged back to the original
    frame dimensions. Terrain, actors, and the viewer's designated port sprite
    are already in one composed image, so all receive exactly the same
    transform. HUD, dialogue, and controls are overlaid afterwards and remain
    screen-space. No native camera geometry or parity is claimed.
    """
    from PIL import Image
    crop_width, crop_height, _max_x, _max_y = viewport_geometry(image.size)
    x, y = clamp_viewport_offset(image.size, offset)
    crop = image.crop((x, y, x + crop_width, y + crop_height))
    return crop.resize(image.size, Image.Resampling.NEAREST)


def _viewport_status(image_size, offset):
    _crop_width, _crop_height, max_x, max_y = viewport_geometry(image_size)
    x, y = clamp_viewport_offset(image_size, offset)
    return ('PORT_ONLY viewport: central 80%% crop resized to frame; '
            'step=%d frame px; offset=(%d,%d), bounds=(0..%d,0..%d). '
            'Scene/player state is unchanged. The displayed cutout is the '
            'viewer-designated port sprite; native player identity UNKNOWN.'
            % (VIEWPORT_STEP, x, y, max_x, max_y))


def _pan_viewport_offset(image_size, offset, dx, dy):
    x, y = clamp_viewport_offset(image_size, offset)
    return clamp_viewport_offset(image_size, (x + dx, y + dy))




def placed_view_at_player_pixels(levels_pak, scripts_pak, texts, scene_name,
                                 position_px, save_rows, item_counts,
                                 people_by_level, max_distance=6,
                                 random_seed=None, session_inputs=None,
                                 hero_skills=None):
    """The placed-dialogue view at a player PIXEL position, or None.

    The viewer stores the player in pixels while a level record stores cells, so
    this is the one place the two are related: `PERSON_UNIT` is the renderer's
    own cell size, not a new constant. Everything the graph needs is passed in;
    a missing value raises rather than being defaulted.
    """
    import placed_dialogue
    from scene_render import PERSON_UNIT

    position = (int(position_px[0]) // PERSON_UNIT[0],
                int(position_px[1]) // PERSON_UNIT[1])
    values = {name: value for name, value, _flags in save_rows}
    session = dict(session_inputs or {})
    # `session_inputs` carries what the configured save can supply (the Hero
    # sheet, the packaged item census, the level persons, the dialog flag), so a
    # caller that omits it keeps the older explicit-input behaviour while the
    # viewer passes the full set.
    session.setdefault('level_persons', people_by_level)
    session.setdefault('dialog_enabled', {2: 100.0})
    session.setdefault('random_seed', random_seed)
    parameters = {'REPUTATION': float(values['slava'])}
    if hero_skills is not None:
        parameters['REPUTATION_SKILLS'] = hero_skills
    return placed_dialogue.open_placed_dialogue_at(
        levels_pak, scripts_pak, texts, scene_name, position, save_rows,
        max_distance=max_distance,
        person_parameters=parameters,
        item_counts=item_counts,
        **session)


def apply_keys(player, keys):
    """Step the player for a sequence of key names. Returns the path taken."""
    path = [(player.x, player.y)]
    for k in keys:
        d = KEYMAP.get(k)
        if d is None:
            raise KeyError('unbound key %r' % k)
        player.step(*d)
        path.append((player.x, player.y))
    return path


def ground_command_point(x, y, camera, scale, image_rect, fit_scale,
                         *, inventory_visible=False, display_closed=True,
                         windows=(), zemfira_target=None):
    """(screen_x, screen_y, zemfira) of a ground point, or None.

    The ONE geometry and priority the ground click and the hover preview
    share: no point while an inventory, a window or an open display owns
    the pointer, the MapView source of the installed image and camera
    (padding outside it is no command), the 630 movement boundary, the
    integer truncation of the continuous display coordinate, and the
    Zemfira dialogue target test. ``zemfira`` marks a point the click
    routes to her dialogue instead of a movement command. Pure: it reads
    its explicit inputs, opens no window and sends nothing.
    """
    from viewer_layout import MapView
    if inventory_visible or not display_closed:
        return None
    if any(window is not None for window in windows):
        return None
    map_view = MapView(camera, scale, image_rect, fit_scale)
    source = map_view.widget_to_source(x, y)
    if source is None:
        # Padding or panel around the image: never a movement command.
        return None
    if source[1] * scale >= 630:
        return None
    # the native click is an integer pixel: truncate the continuous
    # display coordinate back to it (same value as before at 1:1)
    screen_x, screen_y = int(source[0] * scale), int(source[1] * scale)
    zemfira = False
    if zemfira_target is not None:
        from dialogue_entry import zemfira_target_hit
        zemfira = zemfira_target_hit(screen_x, screen_y, camera)
    return screen_x, screen_y, zemfira


def skirmish_owns_ground(state, movement):
    """Ground-click routing: an active skirmish owns movement.

    Otherwise any leftover combat binding on the shared executor is
    cleared, so ordinary walking after the battle carries no AP state.
    """
    sk = state.get('skirmish')
    active = bool(sk is not None
                  and sk['state']['alive'].get('hero')
                  and sk['state']['alive'].get('ilon'))
    if not active and movement.combat is not None:
        movement.combat = None
    return active


def journey_map_marker_hit(markers, image_x, image_y):
    """Return the one current marker under a point and any ambiguity class.

    Icon boxes take priority over captions. More than one icon under the point
    is 'icon' ambiguity even if a caption is present; otherwise captions are
    considered and more than one caption is 'label' ambiguity.
    """
    icon_hits = [marker for marker in markers
                 if (marker['box'][0] <= image_x <= marker['box'][2]
                     and marker['box'][1] <= image_y <= marker['box'][3])]
    if len(icon_hits) > 1:
        return None, 'icon'
    if icon_hits:
        return icon_hits[0], None
    label_hits = [marker for marker in markers
                  if marker.get('label_box')
                  and marker['label_box'][0] <= image_x
                  <= marker['label_box'][2]
                  and marker['label_box'][1] <= image_y
                  <= marker['label_box'][3]]
    if len(label_hits) > 1:
        return None, 'label'
    if label_hits:
        return label_hits[0], None
    return None, None


_PLAYER_SPRITE_CACHE = {}


def _player_sprite(engine_resources=None):
    """The port's player cutout from the configured engine-resource archive.

    Memoized per Pak identity: the decoded sprite is pasted, never
    mutated, by compositing; the cache holds a Pak reference so the
    identity key cannot be recycled by a freed fs wrapper.
    """
    from pak_reader import Pak
    if engine_resources is None:
        engine_resources = _player_sprite_cache_pak()
    if not isinstance(engine_resources, Pak):
        # Fault-injection wrappers re-read per access by design.
        return load_player_bmp(
            engine_resources.read('engineres\\hero_generator\\main.bmp'))
    key = id(engine_resources)
    hit = _PLAYER_SPRITE_CACHE.get(key)
    if hit is not None and hit[0] is engine_resources:
        return hit[1]
    sprite = load_player_bmp(
        engine_resources.read('engineres\\hero_generator\\main.bmp'))
    if len(_PLAYER_SPRITE_CACHE) >= 4:
        _PLAYER_SPRITE_CACHE.clear()
    _PLAYER_SPRITE_CACHE[key] = (engine_resources, sprite)
    return sprite


_DEFAULT_ENGINE_PAK = []


def _player_sprite_cache_pak():
    if not _DEFAULT_ENGINE_PAK:
        from pak_reader import Pak
        _DEFAULT_ENGINE_PAK.append(
            Pak(os.path.join(pak_data_dir(), 'engineres.pak')))
    return _DEFAULT_ENGINE_PAK[0]


_LIGHTMAP_CACHE = {}


def _lightmap_base(scene):
    """Pristine decoded lightmap, cached by bytes-object identity.

    Scene shells from load_scene share one immutable bytes object per
    level, so the identity key is stable across journey prepares; the
    cache holds a bytes reference so ids cannot recycle. Callers get a
    copy: compositing draws in place.
    """
    import io
    from PIL import Image
    data = scene.lightmap_bytes
    key = id(data)
    hit = _LIGHTMAP_CACHE.get(key)
    if hit is not None and hit[0] is data:
        return hit[1].copy()
    img = Image.open(io.BytesIO(data)).convert('RGBA')
    img.load()
    if len(_LIGHTMAP_CACHE) >= 4:
        _LIGHTMAP_CACHE.clear()
    _LIGHTMAP_CACHE[key] = (data, img)
    return img.copy()


def compose(scene, player, sprite, scale=1, debug=False,
            viewport_offset=None, extra_persons=(), player_anchor=None):
    """Compose world actors and an optional port sprite, then crop the view.

    `extra_persons` are already-decoded pixel-space sprites (feet anchor,
    RGBA) joined into the same feet-Y draw order as the player.
    """
    import io
    from PIL import Image, ImageDraw
    base = _lightmap_base(scene)
    if debug:
        draw = ImageDraw.Draw(base)
        for p in scene.placements:
            x, y = p['x'], p['y']
            draw.rectangle([x, y, x + SUB_X - 1, y + SUB_Y - 1],
                           outline=DEBUG_MARK, width=1)
    player_record = None
    if player is not None:
        if sprite is None:
            raise ValueError('a player sprite is required when composing a player')
        player_record = {'_sprite': sprite, 'y': player.y, 'x': player.x,
                         '_is_player': True, '_anchor': player_anchor}
    out = _composite_persons(base, scene, player=player_record, scale=scale,
                             extra_persons=extra_persons)
    out = out.convert('RGB')
    if scale and scale != 1:
        out = out.resize((out.width // scale, out.height // scale),
                         Image.NEAREST)
    if viewport_offset is not None:
        out = crop_viewport(out, viewport_offset)
    return out


def compose_movement_view(scene, movement, sprite, scale=1, presentation=None,
                          target_markers=(), participant_bodies=(),
                          debug=True, visibility_sink=None,
                          visibility_target=None, cover_bodies=False):
    """Compose the observed terrain patch and independent controlled entity.

    `presentation`, when supplied, is the RL_5 resource-backed locomotion
    producer: the controlled entity is drawn from the frame its own calculated
    phase/facing selects, and the obsolete static cutout is not used. The
    producer only OBSERVES movement state - world position, route, occupancy,
    processed clock and camera are untouched by every visual choice.

    `target_markers` are PORT_ONLY labelled markers for registered actors that
    this port does not draw as bodies. Each marker is drawn at its world
    position, so it follows the camera exactly like a ground click does. The
    marker is not a native sprite and claims no native hit geometry.

    `participant_bodies` are static packaged frames ({'frame',
    'world_position'}) for participants that DO have a resolved body: they
    join the same feet-Y order as the hero, and their marker is omitted by
    the caller so no actor is drawn twice.

    `debug` gates the port's diagnostic layer only - the supported-cell grid,
    the synthetic occupancy, the route line and the destination cross. It
    never changes walkability, click conversion, the camera, AP or target
    selection, which are all computed before any drawing. Target markers are
    not part of it: an unresolved participant keeps its marker and label in
    either mode.
    """
    from PIL import Image, ImageDraw
    player_anchor = None
    if presentation is not None:
        sprite = presentation.frame()
        if hasattr(presentation, 'anchor'):
            # Only the trained hero's presentation provides a support point;
            # the locomotion producer and every other sprite keep the default.
            player_anchor = presentation.anchor()
    # The executed position is kept exact on the body record; the drawing
    # boundary is the integer pixel grid.
    bodies = [{'_sprite': body['frame'], '_pixel_space': True,
               'x': int(round(body['world_position'][0])),
               'y': int(round(body['world_position'][1])),
               '_anchor': tuple(body['anchor']),
               'action': body.get('action'), 'actor': body.get('actor')}
              for body in participant_bodies]
    world = compose(scene, movement.controlled, sprite, scale=1,
                    extra_persons=bodies, player_anchor=player_anchor)
    if visibility_sink is not None:
        # The target's VISIBLE opaque pixels on the same world canvas: the
        # same draw list, order, anchors and integer placement as the
        # composition itself (scene_render.person_visibility_mask).
        from scene_render import person_visibility_mask
        player_record = None
        if movement.controlled is not None and sprite is not None:
            player_record = {'_sprite': sprite,
                             'x': movement.controlled.x,
                             'y': movement.controlled.y,
                             '_is_player': True, '_anchor': player_anchor}
        coverage = Image.new('L', world.size) if cover_bodies else None
        visibility_sink['world_mask'] = person_visibility_mask(
            world.size, scene, player=player_record,
            extra_persons=bodies, target_actor=visibility_target,
            coverage=coverage)
    draw = ImageDraw.Draw(world)
    if debug:
        for column, row in movement.supported_cells:
            x, y = column * 12, row * 9
            draw.rectangle((x, y, x + 11, y + 8), outline=(54, 136, 106))
        if movement.route_world.frozen_occupancy_enabled:
            # Separate PORT_ONLY synthetic ID3 occupancy control.
            for column, row in movement.route_world.occupancy:
                x, y = column * 12, row * 9
                draw.rectangle((x, y, x + 11, y + 8), outline=(230, 90, 70))
        if movement.route:
            points = [movement.controlled.world_position]
            points += [(column * 12 + 6, row * 9 + 4)
                       for column, row in movement.route[max(0, movement.route_index - 1):-1]]
            if len(points) > 1:
                draw.line(points, fill=(180, 110, 230), width=1)
        if movement.destination is not None:
            x, y = movement.destination[0] * 12 + 6, movement.destination[1] * 9 + 4
            draw.line((x - 4, y, x + 4, y), fill=(255, 220, 0))
            draw.line((x, y - 4, x, y + 4), fill=(255, 220, 0))
    draw_target_markers(draw, target_markers)
    x, y = movement.camera
    width, height = movement.scenario['viewport_extent']
    frame = Image.new('RGB', tuple(movement.scenario['frame_size']))
    frame.paste(world.crop((x, y, x + width, y + height)), (0, 0))
    if scale != 1:
        frame = frame.resize((frame.width // scale, frame.height // scale), Image.NEAREST)
    if visibility_sink is not None:
        # Exactly the image's own crop and scale, so every mask pixel is
        # the pixel that is displayed there.
        def fitted_mask(layer):
            mask = Image.new('L', tuple(movement.scenario['frame_size']))
            mask.paste(layer.crop((x, y, x + width, y + height)), (0, 0))
            return mask if scale == 1 else mask.resize(frame.size, Image.NEAREST)

        visibility_sink['mask'] = fitted_mask(visibility_sink['world_mask'])
        if coverage is not None:
            visibility_sink['coverage'] = fitted_mask(coverage)
    return frame


MARKER_COLOR = (255, 150, 40)


def draw_target_markers(draw, markers):
    """Draw registered-actor markers (crosshair + optional PORT_ONLY label).

    ``draw`` is an ImageDraw over the world image; each marker's
    world_position follows the camera exactly like a ground click. The
    marker claims no native sprite or hit geometry.
    """
    for marker in markers or ():
        world_x, world_y = marker['world_position']
        radius = max(1, int(marker.get('hit_radius', 6)))
        draw.ellipse((world_x - radius, world_y - radius,
                      world_x + radius, world_y + radius),
                     outline=MARKER_COLOR)
        draw.line((world_x - radius, world_y, world_x + radius, world_y),
                  fill=MARKER_COLOR)
        draw.line((world_x, world_y - radius, world_x, world_y + radius),
                  fill=MARKER_COLOR)
        label = marker.get('label')
        if label:
            # Centred ABOVE the crosshair: a side label ran over the
            # neighbouring participant at the normal arrangement.
            left, top, right, bottom = draw.textbbox((0, 0), label)
            draw.text((world_x - (right - left) // 2,
                       world_y - radius - (bottom - top) - 1),
                      label, fill=MARKER_COLOR)


def skirmish_markers(sk):
    """PORT_ONLY labelled markers for the skirmish's non-hero participants.

    Each marker sits at the participant's CURRENT skirmish cell (the same
    positions the resolver and the occupancy use), converted cell ->
    world centre exactly like a ground click (x*12+6, y*9+4); the camera
    is applied by compose_movement_view. The hero keeps its sprite, so
    only other participants get a marker - no double image. A marker is
    not a recovered sprite and claims no native hit geometry.
    """
    if sk is None:
        return ()
    positions = (sk.get('state') or {}).get('positions') or {}
    return tuple(
        {'actor': actor,
         'world_position': (cell[0] * 12 + 6, cell[1] * 9 + 4),
         'hit_radius': 6, 'label': '%s marker (PORT_ONLY)' % actor}
        for actor, cell in positions.items()
        if actor != 'hero' and cell is not None)


def _wrap_dialogue(lines, font, width):
    wrapped = []
    for line in lines:
        current = ''
        for word in line.split():
            candidate = word if not current else current + ' ' + word
            if current and font.getlength(candidate) > width:
                wrapped.append(current)
                current = word
            else:
                current = candidate
        if current:
            wrapped.append(current)
    return wrapped


def fitted_dialogue_layout(lines, frame_size, speaker=None):
    """Return the measured readable dialogue layout for a displayed frame."""
    from PIL import Image
    if not isinstance(frame_size, (tuple, list)) or len(frame_size) != 2:
        raise ValueError('frame size must be a width/height pair')
    frame = Image.new('RGB', (int(frame_size[0]), int(frame_size[1])))
    font = ui_font()
    margin = 8
    width = max(1, min(frame.width - margin * 2, 720))
    for size in range(getattr(font, 'size', 18) or 18, 9, -1):
        candidate = ui_font(size)
        wrapped = _wrap_dialogue(lines, candidate, max(1, width - 20))
        line_height = max(12, int(round(size * 24 / 18.0)))
        height = 8 + (line_height if speaker else 0) \
            + len(wrapped) * line_height + 6
        vertical_margin = margin
        max_height = frame.height - margin * 2
        if height > max_height:
            vertical_margin = 0
            max_height = frame.height
        if height <= max_height:
            box = (margin, vertical_margin, margin + width,
                   vertical_margin + height)
            return candidate, wrapped, box, line_height
    raise ValueError(
        'fitted dialogue content exceeds displayed frame: '
        '%dpx required, %dpx available' % (height, max_height))


def overlay_dialogue(frame, lines, box=(12, 12, 1010, 235), speaker=None,
                     fit_to_content=False):
    """Draw source-backed dialogue in the frame's own displayed pixel space.

    Fitted scenes keep the readable UI font and grow the panel to fit its
    current text within the existing frame; this never resizes the scene.
    """
    from PIL import ImageDraw
    if not lines:
        return frame
    font = ui_font()
    if fit_to_content:
        font, wrapped, box, line_height = fitted_dialogue_layout(
            lines, frame.size, speaker)
    else:
        wrapped = _wrap_dialogue(lines, font, box[2] - box[0] - 20)
        line_height = 24
    d = ImageDraw.Draw(frame)
    d.rectangle(list(box), fill=(8, 8, 16), outline=(210, 180, 90))
    y = box[1] + 8
    if speaker:
        d.text((box[0] + 10, y), speaker, fill=(255, 220, 130), font=font)
        y += line_height
    for line in wrapped:
        if y + line_height - 2 > box[3] - 4:
            if fit_to_content:
                raise AssertionError('fitted dialogue layout clipped wrapped text')
            break
        d.text((box[0] + 10, y), line, fill=(255, 240, 190), font=font)
        y += line_height
    return frame


def compose_with_dialogue(scene, player, sprite, lines, scale=1,
                          box=(12, 12, 1010, 235), speaker=None,
                          viewport_offset=None):
    """Render a screen-space dialogue overlay after the optional world crop.

    Source semantics are caller-owned: l1_3 supplies recorded checkpoint pages;
    l93_4 supplies PORT_ONLY text candidates.
    """
    img = compose(scene, player, sprite, scale,
                  viewport_offset=viewport_offset)
    return overlay_dialogue(img, lines, box, speaker)


def _overlay_static_hud(frame, hud_layer):
    """Apply a declared-art PORT_ONLY layer; this is not native compositing."""
    if hud_layer is None:
        return frame
    from PIL import Image
    if hud_layer.size != frame.size:
        hud_layer = hud_layer.resize(frame.size, Image.Resampling.NEAREST)
    result = Image.alpha_composite(
        frame.convert('RGBA'), hud_layer.convert('RGBA'))
    return result.convert(frame.mode)


def _static_hud_alpha_at(hud_layer, frame_size, display_size, image_rect,
                         x, y):
    """The installed HUD's alpha at a widget point, or 0.

    The static HUD is overlaid on the SOURCE frame and the result is then
    fitted to the display, each step a PIL NEAREST resize. The widget point
    is mapped back through both stages exactly as PIL samples them
    (int((dst + 0.5) * src / dst)), so the answer is the pixel the user
    actually sees - not a rectangle or a whole horizontal band.
    """
    if hud_layer is None or frame_size is None or display_size is None:
        return 0
    if image_rect is None:
        return 0
    left, top, width, height = image_rect
    if not (left <= x < left + width and top <= y < top + height):
        return 0
    image_x, image_y = x - left, y - top
    frame_width, frame_height = frame_size
    display_width, display_height = display_size
    if not (0 <= image_x < display_width
            and 0 <= image_y < display_height):
        return 0
    frame_x = int((image_x + 0.5) * frame_width / display_width)
    frame_y = int((image_y + 0.5) * frame_height / display_height)
    hud_width, hud_height = hud_layer.size
    if (hud_width, hud_height) != (frame_width, frame_height):
        frame_x = int((frame_x + 0.5) * hud_width / frame_width)
        frame_y = int((frame_y + 0.5) * hud_height / frame_height)
    if not (0 <= frame_x < hud_width and 0 <= frame_y < hud_height):
        return 0
    return hud_layer.getpixel((frame_x, frame_y))[3]


def _journal_hud_action_allowed(scene_name, state, presentation_closed,
                                secondary_window_open):
    """Fail closed outside the one supported calculated Journal context."""
    return (
        scene_name.casefold() == 'l1_3'
        and state.get('current_quests') is not None
        and state.get('current_diary') is not None
        and state.get('done') is False
        and state.get('scene_changed') is False
        and state.get('walking') is False
        and state.get('inventory_visible') is False
        and state.get('dialogue_page') is None
        and state.get('dialogue_page_kind') is None
        and state.get('dialogue_index') is None
        and presentation_closed is True
        and secondary_window_open is False
    )


def _inventory_hud_action_allowed(scene_name, state, control_available):
    """Admit only the fitted source hit with a live current-owner binding."""
    return (
        control_available is True
        and scene_name.casefold() == 'l1_3'
        and state.get('done') is False
        and state.get('scene_changed') is False
        and state.get('walking') is False
        and state.get('current_person_owner') is not None
    )


def _saved_inventory_refusal(state, control_available, moving):
    """Why the READ_ONLY saved view cannot open from the RL_5 HUD, or None.

    A settled scene with Training OFF only: the view is a saved snapshot,
    never live ammunition or equipment, so a moving executor, a running
    training (including a held result) or an unsettled scene refuses it.
    """
    if control_available is not True:
        return 'the saved inventory control is unavailable in this source'
    if state.get('done') or state.get('scene_changed'):
        return 'the scene is not settled'
    if moving or state.get('walk_command') is not None:
        return 'movement is in progress'
    if (state.get('skirmish_training') or state.get('npc_turn') is not None
            or state.get('hero_attack') is not None):
        return 'training is in progress - finish it first'
    if state.get('inventory_visible'):
        return 'the live inventory is open'
    if state.get('saved_wallet') is None:
        return 'no saved owner records are loaded'
    return None


def _inventory_hud_source_available(scripts_pak, expected_rect):
    """Re-read the admitted GPanel control from the current archive path."""
    source_path = getattr(scripts_pak, 'path', None)
    if source_path is None:
        return False
    import struct
    import zlib
    from pak_reader import Pak, PakError
    from ui_panel import gpanel_inventory_control, rect_of
    try:
        control = gpanel_inventory_control(Pak(source_path))
    except (OSError, KeyError, PakError, struct.error, zlib.error):
        return False
    return (control is not None
            and rect_of(control) == expected_rect)


# Iteration1190 confirmed native GoldenLand.ini DIK_J -> vk_diary_show. The
# PORT_ONLY viewer admits its `j`/`J` keysym without action modifiers; Tk lock
# state bits are ignored. This is not scan-code or keyboard-layout parity.
_JOURNAL_KEYSYM = 'j'
# Windows Tk reports Caps/Num/Scroll lock state in bits 0x02, 0x08, and 0x20.
_JOURNAL_KEY_LOCK_STATE_MASK = 0x02 | 0x08 | 0x20
_JOURNAL_EDITABLE_FOCUS_CLASSES = frozenset((
    'entry', 'tentry', 'text', 'ttext', 'spinbox', 'tspinbox', 'tcombobox',
))


def _journal_keyboard_action_allowed(event, main_window, context_allowed):
    """Admit an unmodified J keysym only from the primary noneditable window."""
    keysym = getattr(event, 'keysym', None)
    key_state = getattr(event, 'state', None)
    if (not isinstance(keysym, str)
            or keysym.casefold() != _JOURNAL_KEYSYM
            or not isinstance(key_state, int)
            or key_state & ~_JOURNAL_KEY_LOCK_STATE_MASK
            or context_allowed is not True):
        return False
    widget = getattr(event, 'widget', None)
    if widget is None:
        return False
    try:
        return (
            widget.winfo_toplevel() is main_window
            and str(widget.winfo_class()).casefold()
            not in _JOURNAL_EDITABLE_FOCUS_CLASSES
        )
    except Exception:
        # An uninspectable/destroyed focus target cannot establish safe context.
        return False


# Iteration1246 proved native DIK_1/DIK_2 select current reply rows 1/2.
# Tk keysyms and press/release policy below remain PORT_ONLY.
def _dialogue_digit_key_allowed(event, main_window):
    keysym = getattr(event, 'keysym', None)
    return (isinstance(keysym, str) and keysym.casefold() in ('1', '2')
            and _primary_key_event_allowed(event, main_window))


def _primary_key_event_allowed(event, main_window):
    """Unmodified key from the primary noneditable viewer surface."""
    key_state = getattr(event, 'state', None)
    if (not isinstance(key_state, int)
            or key_state & ~_JOURNAL_KEY_LOCK_STATE_MASK):
        return False
    widget = getattr(event, 'widget', None)
    if widget is None:
        return False
    try:
        return (
            widget.winfo_toplevel() is main_window
            and str(widget.winfo_class()).casefold()
            not in _JOURNAL_EDITABLE_FOCUS_CLASSES)
    except Exception:
        return False


def _dialogue_choice_for_digit(page, digit):
    """Map an evidenced PORT_ONLY digit to its current selectable display row."""
    if type(digit) is not int or digit not in (1, 2) or not isinstance(page, dict):
        return None
    display_keys = page.get('display_keys')
    selectable = page.get('selectable_keys')
    if (not isinstance(display_keys, (list, tuple))
            or not isinstance(selectable, (list, tuple, set, frozenset))
            or len(display_keys) <= digit):
        return None
    selected_key = display_keys[digit]
    return selected_key if selected_key in selectable else None



def _draw_journal_hint(image, text, rect, base_size):
    """Draw the one source-backed L1_3 hint in fitted-image coordinates."""
    from PIL import ImageDraw

    if not isinstance(text, str) or not text:
        return
    image_width, image_height = image.size
    base_width, base_height = base_size
    if (image_width <= 0 or image_height <= 0
            or base_width <= 0 or base_height <= 0):
        return
    try:
        font = ui_font(14)
    except RuntimeError:
        return
    draw = ImageDraw.Draw(image)
    bounds = draw.textbbox((0, 0), text, font=font)
    box_width = bounds[2] - bounds[0] + 12
    box_height = bounds[3] - bounds[1] + 8
    if box_width + 4 > image_width or box_height + 4 > image_height:
        return
    left = rect[0] * image_width // base_width
    top = rect[1] * image_height // base_height
    control_height = rect[3] * image_height // base_height
    x = max(2, min(left, image_width - box_width - 2))
    y = top - box_height - 4
    if y < 2:
        y = min(image_height - box_height - 2, top + control_height + 4)
    if y < 2:
        return
    draw.rectangle((x, y, x + box_width, y + box_height),
                   fill=(0, 0, 0), outline=(255, 255, 255))
    draw.text((x + 6 - bounds[0], y + 4 - bounds[1]), text,
              font=font, fill=(255, 255, 255))


def walk_until_trigger(scene, start, keys):
    """Run the PORT_ONLY debug walker until its placement predicate matches.

    Returns (path, placement); no native movement or trigger parity is claimed.
    """
    from interaction import nearest_placement
    p = Player(scene, start[0], start[1], native=True)
    path = []
    for k in keys:
        if not p.step(*KEYMAP[k]):
            break
        path.append((p.x, p.y))
        hit = nearest_placement(scene, p.x, p.y)
        if hit is not None:
            return path, hit
    return path, None


def walk_from_outside_reach(scene, seed, direction='left'):
    """Walk the PORT_ONLY debug player to `seed` from outside heuristic reach.

    The start offset is derived from the port's configured helper radius, not
    guessed. This proves only the viewer helper path; native movement and
    proximity rules remain UNKNOWN.
    """
    from interaction import REACH, nearest_placement
    steps = (REACH + 24) // Player.STEP
    sx = seed['x'] + steps * Player.STEP
    sy = seed['y']
    p = Player(scene, sx, sy, native=True)
    if nearest_placement(scene, sx, sy) is not None:
        raise AssertionError('start is inside the port heuristic radius')
    path = []
    for _ in range(steps + 2):
        if not p.step(*KEYMAP[direction]):
            break
        path.append((p.x, p.y))
        hit = nearest_placement(scene, p.x, p.y)
        if hit is not None:
            return path, hit
    return path, None

def read_save_state(path):
    """Parse one save file into the viewer's saved-state entries.

    The exact sequence the load callback uses: world chunks, hero
    inventory/root state and the cast inputs (root pools, EP, AP,
    skills, known techs). saved_save_sha256 is the sha256 of the file
    bytes: the compatibility key for verified AI-turn profiles, so a
    profile can never leak onto another save. Raises OSError/SavError
    from the save reader.
    """
    from save_reader import (load_hero_effect_mods, load_hero_inventory,
                             load_hero_root_attrs, load_hero_root_pools,
                             load_hero_root_position, load_hero_root_state,
                             load_hero_tail, load_world)

    data = path.read_bytes()
    _tag, world = load_world(data)
    wallet, worn = load_hero_inventory(world)
    root_state = load_hero_root_state(world)
    root_position = load_hero_root_position(world)
    # Attribute blocks for turn priorities: the root block and every
    # placed child's 71-dword block, plus the hero's worn id-24 total.
    root_attrs = load_hero_root_attrs(world)
    children = load_hero_tail(world).children
    # one effect source for the view, the card and the priorities
    worn_mods = load_hero_effect_mods(world)
    # the priority input is computed ONCE from the gated set with the save
    # clock (below); a failure leaves it None explicitly, never a silent
    # substitution of the raw or clockless totals
    effect_totals_of_worn = None
    try:
        from date_epoch import day_night
        from save_reader import load_info_clock
        _clock = load_info_clock(world)
        effect_clock = (day_night(_clock[4], _clock[5], _clock[6]),
                        _clock[4], _clock[5])
    except Exception:
        effect_clock = (0.0, 0, 0)
    try:
        from hero_card import hero_card
        from hero_record import read_hero_sheet
        from magic_entries import load_magic_entries
        from spellbook import known_spells
        _card = hero_card(world)
        _entries = load_magic_entries()
        _techs = [s['tech'] for s in known_spells(read_hero_sheet(world))
                  if s['tech'] in _entries]
        cast = (load_hero_root_pools(world), _card['effective_stats'][4],
                _card['skills'][17], _card['skills'], _techs)
        from hero_card import _gated_worn_mods, effect_totals
        from hero_core import parse_hero_core
        _kept, _dropped = _gated_worn_mods(
            worn_mods, parse_hero_core(world)['stats'], _card['level'])
        try:
            # one set for every consumer: the priority input aggregates the
            # same gated worn set as the view and the card
            # the 0x08 gate's container words are explicit unknowns:
            # no hero level is forwarded (record +0x2C/+0x30 unbound)
            effect_totals_of_worn = effect_totals(
                _kept, phase=effect_clock[0], level=0, sublevel=0)
        except Exception:
            effect_totals_of_worn = None
        _derived = _card['derived_stats']
        sheet = {
            'level': _card['level'],
            'life_max': _derived['life_max'],
            'energy_max': _derived['energy_max'],
            'action_points_max': _derived['action_points_max'],
            'action_points': _derived['action_points'],
            'armor_class': _derived['armor_class'],
            'capacity_max': _derived['capacity_max'],
            'immunities': dict(_derived['immunities']),
            'bonuses': dict(_card['worn_bonuses']),
            'totals': dict(_card['effect_totals']),
            'dropped': sorted(_dropped)}
    except Exception:
        cast = None
        sheet = None
    return {'saved_cast': cast, 'saved_wallet': wallet,
            'saved_worn': worn, 'saved_hero_root_state': root_state,
            'saved_hero_position': root_position,
            'saved_hero_attrs': root_attrs, 'saved_children': children,
            'saved_effect_totals': effect_totals_of_worn,
            # the worn modifier rows are the native base of the combined
            # aggregation; they are read-only inputs, never rewritten
            'saved_worn_mods': worn_mods,
            # the save clock the hero card uses for its row gate
            'saved_effect_clock': effect_clock,
            # the sheet the save would load (one hero_card read)
            'saved_hero_sheet': sheet,
            'saved_save_path': str(path),
            'saved_save_sha256': hashlib.sha256(data).hexdigest()}


def skirmish_priorities(saved):
    """{actor: priority} computed from the save's own attribute blocks.

    hero: root block attributes (block_attributes) plus the worn id-24
    initiative total, doubling from block dword 35 (0x1400cb64 slot
    0x18 >= 10). NPC: placed-child block attributes; their worn id-24
    rows are NOT bound in the port (no NPC modifier source), so only the
    base total is claimed. Person identity joins through the sdb labels
    (AI_ACTOR_PERSON_LABELS). Omits any actor whose block is missing or
    ambiguous - never a guessed priority.
    """
    from combat_sim import (AI_ACTOR_PERSON_LABELS, block_attributes,
                            native_priority)
    out = {}
    hero_block = saved.get('saved_hero_attrs')
    totals = saved.get('saved_effect_totals')
    if hero_block and totals is not None:
        # getter values = block dword + that id's worn/status total
        # (global clamp and the +0x16c class term are not modeled)
        attributes = {stat: value + totals.get(stat, 0)
                      for stat, value in block_attributes(hero_block).items()}
        out['hero'] = native_priority(
            attributes, modifiers=(totals.get(24, 0),),
            double=hero_block[35] >= 10)
    children = saved.get('saved_children') or ()
    try:
        from person_labels import load_person_labels
        labels = load_person_labels()
    except Exception:
        labels = {}
    for actor, label in AI_ACTOR_PERSON_LABELS.items():
        blocks = [child.attrs for child in children
                  if labels.get(child.name_id) == label]
        if len(blocks) == 1 and len(blocks[0]) >= 71:
            out[actor] = native_priority(block_attributes(blocks[0]),
                                         double=blocks[0][35] >= 10)
    return out


# Explicit PORT_ONLY training scenario for the skirmish on a loaded RL_5
# save. Every value here is a DECLARED SCENARIO PARAMETER - not a field
# of the save and not a measured native value: no native NPC weapon
# range/cost/speed profile is recovered in this port. The measured
# Ilon-turn profile (AI_TURN_PROFILES) is bound to one save SHA only and
# is never transplanted; these values are deliberately distinct from it
# and from the hero's own captured profile. The declared approach profile
# is synthetic, not any actor's measured speed.
SKIRMISH_TRAINING = {
    'label': 'PORT_ONLY training skirmish on the loaded RL_5 map',
    'actors': {
        'ilon': {
            'turn_ap': 20,
            'weapon_cost': 8,
            'weapon_range': 6,
            'approach': {
                'profile_xy_step': (3.0, 2.0),
                'walk_tick_ms': 53,
                'idle_tick_ms': 53,
                'max_ticks': 64,
                'source': ('PORT_ONLY training profile: synthetic, not a '
                           'native NPC speed'),
            },
        },
    },
}


def saved_participant_cells(saved):
    """{actor: cell} from the save's own BT_HERO records, bound names only.

    hero: the root object's leading position pair (load_hero_root_position).
    zem/ilon: the placed child whose dynamic lit-name id resolves through
    dynamiclitnames.sdb to the actor's person label (AI_ACTOR_PERSON_LABELS;
    slot1: 46 Земфира, 49 Илон). A label matching no child or several
    children is omitted - never a guessed cell. These are SAVED fields;
    nothing here is a scenario parameter.
    """
    from combat_sim import AI_ACTOR_PERSON_LABELS
    out = {}
    hero = saved.get('saved_hero_position')
    if hero is not None:
        out['hero'] = tuple(hero)
    try:
        from person_labels import load_person_labels
        labels = load_person_labels()
    except Exception:
        labels = {}
    children = saved.get('saved_children') or ()
    for actor, label in AI_ACTOR_PERSON_LABELS.items():
        matched = [tuple(child.position_pair) for child in children
                   if labels.get(child.name_id) == label]
        if len(matched) == 1:
            out[actor] = matched[0]
    return out


_PARTICIPANT_BODIES_CACHE = []


def _participant_body_cache(scripts_pak, persons_pak):
    """Per-archive body resolution cache; holds the Pak references.

    Pak identity is the key (the same convention as the sprite caches), and
    the strong references keep ids from being recycled by a freed wrapper.
    """
    for entry in _PARTICIPANT_BODIES_CACHE:
        if entry[0] is scripts_pak and entry[1] is persons_pak:
            return entry[2]
    entry = {'counts': None, 'bodies': {}}
    if len(_PARTICIPANT_BODIES_CACHE) >= 2:
        _PARTICIPANT_BODIES_CACHE.clear()
    _PARTICIPANT_BODIES_CACHE.append((scripts_pak, persons_pak, entry))
    return entry


def approach_participants(sk):
    """Actors the approach executor is configured for, from the config.

    ``sk['npc_approach']`` is a shared profile (no participant named) or a
    per-actor map. Read BEFORE any walker exists, so the support choice
    never changes when the walker is created.
    """
    raw = (sk or {}).get('npc_approach')
    if not isinstance(raw, dict) or not raw:
        return ()
    if 'profile_xy_step' in raw or 'walk_tick_ms' in raw:
        return ()
    return tuple(raw)


def skirmish_participant_bodies(saved, sk, persons_pak, scripts_pak,
                                pad_support=False):
    """({'actor': body}, {'actor': refusal}) for the displayed battle.

    Each participant joins its save child exactly as saved_participant_cells
    does: the child's dynamic lit-name id resolves through
    dynamiclitnames.sdb to the actor's label and exactly ONE placed child
    matches. The child's placement name is the person id and that script
    declares the appearance family. The family may be shared by several
    person scripts (M14 is): the binding is the FORWARD one, so the reverse
    count is only the diagnostic ``family_scripts`` field, and two records
    sharing a family keep their own person id and cell. A participant whose
    child, script, family or standing frame is unavailable keeps its
    explicit marker with the reason. The body is a STATIC frame: no
    animation, shadow or equipment.
    """
    from combat_sim import AI_ACTOR_PERSON_LABELS
    import participant_body
    from participant_body import (ParticipantBodyError,
                                  family_script_counts,
                                  resolve_participant_body)
    from person_labels import load_person_labels
    if sk is None or persons_pak is None or scripts_pak is None:
        return {}, {}
    positions = (sk.get('state') or {}).get('positions') or {}
    actors = [actor for actor in positions
              if actor != 'hero' and positions[actor] is not None]
    if not actors:
        return {}, {}
    children = saved.get('saved_children') or ()
    labels = load_person_labels()
    cache = _participant_body_cache(scripts_pak, persons_pak)
    bodies, refusals = {}, {}
    for actor in actors:
        label = AI_ACTOR_PERSON_LABELS.get(actor)
        matched = [child for child in children
                   if labels.get(child.name_id) == label]
        if len(matched) != 1:
            refusals[actor] = ('no unique placed child for label %r'
                               % label)
            continue
        person_id = matched[0].name
        # The packaged support is wired ONLY for participants the
        # approach executor is configured for (never by walker presence):
        # every other body, Zemfira included, keeps (w//2, h).
        actor_pad = bool(pad_support) and actor in approach_participants(sk)
        key = (actor, person_id, actor_pad)
        if key not in cache['bodies']:
            if cache['counts'] is None:
                cache['counts'] = family_script_counts(scripts_pak)
            try:
                body = resolve_participant_body(
                    actor, person_id, persons_pak, scripts_pak,
                    cache['counts'], pad_support=actor_pad)
                cache['bodies'][key] = (body, None)
            except ParticipantBodyError as exc:
                cache['bodies'][key] = (None, str(exc))
        body, reason = cache['bodies'][key]
        if body is None:
            refusals[actor] = reason
            continue
        column, row = positions[actor]
        world_position = (column * 12 + 6, row * 9 + 4)
        walker = (sk.get('npc_movement') or {}).get(actor)
        bound = (walker is not None
                 and tuple(walker.cell) == (column, row)
                 and walker.float_world is not None)
        if bound:
            # The executed sub-cell position of THIS battle's walker: the
            # body follows the real route and never jumps to the cell
            # centre when the walk stops. A walker bound to another cell
            # (a stale route from an earlier position) is ignored.
            world_position = tuple(walker.float_world)
        # PORT_ONLY walk sheet while the bound walker really moves in a
        # live battle; the standing pose otherwise (and always at a stop,
        # before any attack). The phase is the participant's OWN processed
        # step count, never refresh counts.
        anim, walk_reason = body.anim, None
        if (bound and walker.moving
                and (sk.get('state', {}).get('alive') or {}).get(actor, True)):
            cell = participant_body.walk_cell(persons_pak, body.family,
                                              walker.velocity, walker.steps)
            if cell is None:
                walk_reason = 'no walk cell for this direction'
            else:
                key = (actor, person_id, participant_body.WALK_ANIM,
                       cell[0], cell[1], cell[2], actor_pad)
                if key not in cache['bodies']:
                    try:
                        walk_body = participant_body.resolve_participant_walk(
                            actor, person_id, persons_pak, scripts_pak,
                            cache['counts'], walker.velocity, walker.steps,
                            pad_support=actor_pad)
                        cache['bodies'][key] = (walk_body, None)
                    except ParticipantBodyError as exc:
                        cache['bodies'][key] = (None, str(exc))
                walk_body, reason = cache['bodies'][key]
                if walk_body is None:
                    walk_reason = reason
                else:
                    body = walk_body
                    anim = walk_body.anim
        pose = (saved.get('npc_turn') or {}).get('pose')
        if (pose is not None and pose.get('actor') == actor
                and pose.get('frame') is not None):
            # PORT_ONLY attack display frame: ONLY this body's frame and
            # support are replaced; its world position, depth, occupancy
            # and hit test stay the walker's.
            key = (actor, person_id, participant_body.ATTACK_ANIM,
                   pose['frame'], tuple(pose['vector']), actor_pad)
            if key not in cache['bodies']:
                try:
                    attack_body = participant_body.resolve_participant_attack(
                        actor, person_id, persons_pak, scripts_pak,
                        cache['counts'], pose['vector'], pose['frame'],
                        pad_support=actor_pad)
                    cache['bodies'][key] = (attack_body, None)
                except ParticipantBodyError as exc:
                    cache['bodies'][key] = (None, str(exc))
            attack_body, reason = cache['bodies'][key]
            if attack_body is None:
                walk_reason = walk_reason or reason
            else:
                body = attack_body
                anim = attack_body.anim
        # The shot target's reaction: the SAME command's clock and column,
        # one linked participant, its frame and support only. The vector is
        # the frozen target->shooter one of the executed attempt; the
        # standing/walk body is never loaded for a miss (there is no
        # record to read).
        counter = saved.get('hero_attack') or {}
        if (counter.get('reaction_target') == actor
                and counter.get('reaction_vector') is not None):
            column = counter.get('target_column') or 0
            # the wanted action names the key; the shown action changes
            # only when its body really resolves (a refusal keeps the
            # previous body AND its action label)
            wanted = (counter.get('target_anim')
                      or participant_body.REACTION_ANIM)
            key = (actor, person_id, wanted,
                   tuple(counter['reaction_vector']), column, actor_pad)
            hit = cache['bodies'].get(key)
            if hit is None:
                # A refusal lives in the COMMAND's own record (bounded by
                # its columns) and dies with it: a repeated refresh of this
                # command retries nothing, a new command or re-ON retries
                # the same column. Only resolved frames enter the long-lived
                # cache, so it never grows per command id.
                refused = (counter.get('reaction_refusals')
                           or {}).get(column)
                if refused is not None:
                    hit = (None, refused)
                else:
                    try:
                        hit = (participant_body.resolve_participant_reaction(
                            actor, person_id, persons_pak, scripts_pak,
                            cache['counts'], counter['reaction_vector'],
                            column, pad_support=actor_pad, anim=wanted),
                            None)
                    except ParticipantBodyError as exc:
                        hit = (None, str(exc))
                        counter.setdefault('reaction_refusals',
                                           {})[column] = hit[1]
                    else:
                        cache['bodies'][key] = hit
            reaction_body, reason = hit
            if reaction_body is None:
                walk_reason = walk_reason or reason
            else:
                body = reaction_body
                anim = reaction_body.anim
        bodies[actor] = {
            'actor': actor,
            'frame': body.frame,
            'action': anim,
            'row': body.row,
            'column': body.column,
            'mirrored': body.mirrored,
            'walk_reason': walk_reason,
            'world_position': world_position,
            'walker_bound': walker is not None
            and tuple(walker.cell) == (column, row),
            'walker_moving': bool(walker.moving) if walker else False,
            'walker_stopped': walker.stopped if walker else None,
            'anchor': body.anchor,
            'person_id': body.person_id,
            'res_name': body.res_name,
            'family': body.family,
            'family_scripts': body.family_scripts,
            'provenance': body.provenance(),
        }
    return bodies, refusals


def _skirmish_scene_positions(saved, movement):
    """(positions, refusal) for the skirmish scene on the loaded map.

    positions binds every participant from the save with the hero's cell
    taken from THIS executor (it may have left the start cell before the
    skirmish began) and rebuilds the movement's one current occupancy
    arrangement. Refused with a reason when a participant is unbound or
    its footprint cannot stand on the captured map; the occupancy stays
    untouched on refusal (GroundMovement.sync_participants is atomic).
    """
    from ground_routes import UnsupportedRoute
    cells = saved_participant_cells(saved)
    missing = [name for name in ('hero', 'zem', 'ilon') if name not in cells]
    if missing:
        return None, ('no bound save placement for %s'
                      % ', '.join(missing))
    positions = dict(cells)
    positions['hero'] = tuple(movement.current_cell)
    try:
        movement.sync_participants(positions)
    except (UnsupportedRoute, ValueError) as exc:
        return None, str(exc)
    return positions, None


def _training_skirmish_extra(kwargs, profile):
    """Add SKIRMISH_TRAINING's declared inputs; a measured profile wins."""
    for actor, spec in SKIRMISH_TRAINING['actors'].items():
        if profile is not None and actor in profile['actors']:
            continue  # measured AP/cost of this exact save state wins
        kwargs.setdefault('pools', {}).setdefault(actor, [0, spec['turn_ap']])
        kwargs.setdefault('weapon_cost', {}).setdefault(
            actor, spec['weapon_cost'])
        kwargs.setdefault('weapon_range', {})[actor] = spec['weapon_range']
        kwargs.setdefault('turn_ap', {})[actor] = spec['turn_ap']
        approach = dict(spec['approach'])
        kwargs.setdefault('npc_approach', {})[actor] = approach
        from ground_movement import route_native_cost
        kwargs['resolver_route_cost'] = (
            lambda start, route, _a=approach: route_native_cost(
                start, route, profile_xy_step=_a['profile_xy_step'],
                walk_tick_ms=_a['walk_tick_ms'],
                idle_tick_ms=_a.get('idle_tick_ms')))


def explicit_save_entries(path):
    """(viewer saved-state entries, file name) for one explicit save file.

    The --save-file load: the same parser the save-browser load callback
    uses, read-only. The caller assigns the entries to the viewer state;
    no slot directory is listed or written and no resource is substituted.
    """
    from pathlib import Path as _Path
    return read_save_state(_Path(path)), os.path.basename(str(path))


def skirmish_inputs(saved, movement=None, training=False):
    """new_skirmish kwargs from the loaded save, or (None, refusal text).

    Hero pools/ammo come from the save. A verified AI-turn profile
    matching this exact save state (sha256) adds the AI actor's
    turn-AP/cost inputs; with no profile the limited model stays
    (AI acts once, AP untouched). No global AP/cost is ever applied.
    When every skirmish person's block resolves, the computed
    priorities are passed with current='hero': the Viewer attaches to
    the hero's turn (a resumed turn), while a fresh battle starts at
    the queue head through new_skirmish's default or skirmish_start.

    movement (the loaded RL_5 executor): when the save binds every
    participant cell and the arrangement fits the captured map, the
    skirmish gets the save's positions, the executor's route world and
    a route-length source, and the executor's occupancy is rebuilt to
    that one arrangement. An incompatible map keeps the limited model
    (no positions are passed and the refusal reason is only reported
    when training asks for it).

    training=True enables SKIRMISH_TRAINING's declared PORT_ONLY
    parameters on top (explicitly chosen, not part of ordinary loading).
    """
    from combat_sim import (FAMILY_AMMO, ai_turn_profile, demo_hero_ammo,
                            worn_ranged_family)

    cast = saved.get('saved_cast')
    if cast is None:
        return None, 'Skirmish unavailable: load a save slot first'
    pools = cast[0]
    try:
        from item_labels import load_item_labels
        from weapon_ammo import load_weapon_templates
        family = worn_ranged_family(saved.get('saved_worn'),
                                    load_weapon_templates(),
                                    load_item_labels())
    except Exception:
        family = None
    if family is None:
        return None, ('Skirmish refused: no ranged weapon '
                      '(bow/crossbow) worn in the loaded save')
    ammo = demo_hero_ammo(saved.get('saved_worn'), saved.get('saved_wallet'),
                          FAMILY_AMMO[family])
    if not ammo:
        return None, ('Skirmish refused: no ammo for the worn '
                      'weapon in the loaded save')
    kwargs = {'hero_ammo': ammo, 'hero_ammo_family': family,
              'hero_pools': (pools[1], pools[2]), 'hero_life': pools[0]}
    profile = ai_turn_profile(saved.get('saved_save_sha256'))
    if profile is not None:
        turn_ap = {'hero': pools[2]}
        actor_pools, actor_costs = {}, {}
        for actor, spec in profile['actors'].items():
            actor_pools[actor] = [0, spec['turn_ap']]
            actor_costs[actor] = spec['weapon_cost']
            turn_ap[actor] = spec['turn_ap']
        kwargs.update(pools=actor_pools, weapon_cost=actor_costs,
                      turn_ap=turn_ap)
    scene_refusal = None
    if movement is not None:
        positions, scene_refusal = _skirmish_scene_positions(saved, movement)
        if positions is not None:
            kwargs.update(positions=positions,
                          route_world=movement.route_world)
    if training:
        if movement is None:
            return None, ('Skirmish training refused: the RL_5 movement '
                          'executor is not loaded')
        if scene_refusal is not None:
            return None, 'Skirmish training refused: %s' % scene_refusal
        _training_skirmish_extra(kwargs, profile)
    priorities = skirmish_priorities(saved)
    if {'hero', 'ilon', 'zem'} <= set(priorities):
        # Every possible viewer participant is covered: pass the order.
        # current='hero' keeps the Viewer on the hero's (resumed) turn;
        # a fresh battle starts at the head instead (current=None).
        kwargs.update(turn_priority=priorities, current='hero')
    return kwargs, None


def load_saved_scene_for_port(slot, levels_pak, start_pixels,
                              scripts_pak=None, persons_pak=None):
    """Load one exact saved BT_INFO area for a user-chosen PORT_ONLY start.

    The save identifies the area, not the live actor's coordinates or identity.
    This resolver refuses aliases and requires the viewer caller to supply a
    start in source pixels; the generic debug Player is not native restore.
    """
    from save_browser import SaveSlot
    from scene_render import load_scene

    if not isinstance(slot, SaveSlot):
        raise TypeError('slot must come from configured_save_slots')
    area_key = slot.saved_area_key
    if (not isinstance(area_key, str) or not area_key
            or not area_key.isascii()
            or any(not (char.isalnum() or char == '_') for char in area_key)):
        raise ValueError('saved BT_INFO area key is not a safe ASCII level name')
    if area_key not in slot.level_record_names:
        raise ValueError(
            'saved area key %r has no exact BT_PNAME record' % area_key)
    if (not isinstance(start_pixels, (tuple, list))
            or len(start_pixels) != 2
            or any(type(value) is not int for value in start_pixels)):
        raise ValueError(
            'an explicit integer PORT_ONLY source-pixel start (x,y) is required')

    level_key = 'levels\\lvl\\' + area_key.lower() + '.lvl'
    if level_key not in levels_pak.by_name:
        raise KeyError(level_key)
    scene = load_scene(
        levels_pak, area_key.lower(), levels_pak,
        scripts_pak=scripts_pak, persons_pak=persons_pak)
    if scene.name.casefold() != area_key.casefold():
        raise ValueError(
            'loaded scene %r does not match saved area key %r'
            % (scene.name, area_key))
    if scene.lightmap_bytes is None:
        raise ValueError('saved area %s has no renderable layer.jpg' % area_key)

    x, y = start_pixels
    if not (0 <= x < scene.width and 0 <= y < scene.height):
        raise ValueError(
            'PORT_ONLY start (%d,%d) lies outside %s bounds %dx%d'
            % (x, y, area_key, scene.width, scene.height))
    # Explicit operator-chosen debug start: validated by the void
    # footprint (the point need not be a native-admissible cell);
    # native admission governs actual native-mode movement elsewhere.
    player = Player(scene, x, y)
    if player.blocked(x, y):
        raise ValueError(
            'PORT_ONLY start footprint is rejected by the viewer void mask; '
            'native walkability is unknown')
    return scene, player




def play(scene, scale=7, out_dir=OUT_DIR, start=(2088, 1566),
         dialogue_pages=(), port_only_seed=None, port_only_text=(),
         levels_pak=None, scripts_pak=None, persons_pak=None, sdb_pak=None,
         checkpoint_path=None, resume_checkpoint_path=None,
         resume_checkpoint_payload=None,
         native_snapshot_id=None, sdb_pak_path=None, explicit_save=None,
         training_wear=False, training_walk=False,
         training_npc_walk=False, training_npc_attacks=False,
         training_hero_reactions=False, training_hero_attacks=False,
         training_route_preview=False):
    """Open the viewer; only the proven CScript slice is executable."""
    import tkinter
    from PIL import Image, ImageDraw, ImageTk

    checkpoint_path_explicit = checkpoint_path is not None
    if scene.lightmap_bytes is None:
        raise ValueError('no layer.jpg for %s' % scene.name)
    port_only_mode = port_only_seed is not None
    if resume_checkpoint_path is not None:
        if scene.name.casefold() == 'rl_5':
            # RE-C042: the calculated RL_5 session has its own strict
            # PORT_ONLY checkpoint profile (replay/rl5_checkpoint.py). The
            # port-only seed run is a different bootstrap and is refused.
            if port_only_mode:
                raise ValueError('the RL_5 checkpoint resume is not a '
                                 'port-only seed run')
        elif scene.name.casefold() in ('l10_1', 'l10_2'):
            resume_checkpoint_path = _project_output_dir(resume_checkpoint_path)
        elif (scene.name.casefold() != 'l1_3' or port_only_mode
                or not dialogue_pages):
            raise ValueError('Kotar checkpoint resume is supported only on l1_3')
        else:
            resume_checkpoint_path = _project_output_dir(resume_checkpoint_path)
    if checkpoint_path is None:
        checkpoint_path = os.path.join(
            _REPO, 'runs', 'port-checkpoints',
            'rl5-v1.json' if scene.name.casefold() == 'rl_5'
            else ('l10_1-owner-v1.json' if scene.name.casefold() == 'l10_1'
                  else 'kotar-l1_3-v1.json'))
    if dialogue_pages and not port_only_mode:
        checkpoint_path = _project_output_dir(checkpoint_path)
    rl5_checkpoint_slot_paths = None
    selected_checkpoint_slot = 1
    if scene.name.casefold() == 'rl_5':
        checkpoint_path = _project_output_dir(checkpoint_path)
        slot1_stem, slot1_extension = os.path.splitext(checkpoint_path)
        slot2_path = _project_output_dir(
            '%s-slot2%s' % (slot1_stem, slot1_extension))
        if (os.path.normcase(os.path.realpath(checkpoint_path))
                == os.path.normcase(os.path.realpath(slot2_path))):
            raise ValueError('RL_5 calculated checkpoint slots resolve to '
                             'the same project-local path')
        rl5_checkpoint_slot_paths = {
            1: checkpoint_path,
            2: slot2_path,
        }
    calculated_journey_available = (
        scene.name.casefold() == 'l1_3' and levels_pak is not None
        and not port_only_mode)
    movement = None
    l13_movement = None
    if scene.name.casefold() == 'rl_5':
        movement = _new_rl5_movement(native_snapshot_id)
    elif (scene.name.casefold() == 'l1_3' and not port_only_mode
          and not calculated_journey_available):
        from l13_movement import L13Movement
        l13_movement = L13Movement()
    if port_only_mode:
        from interaction import REACH
        steps = (REACH + 24) // Player.STEP
        start = (port_only_seed['x'] + steps * Player.STEP,
                 port_only_seed['y'])

    placed_session = None
    if port_only_mode and scene.name.casefold() == 'l10_1':
        if levels_pak is None or scripts_pak is None:
            raise ValueError('l10_1 placed play requires level and script packages')
        from pak_reader import Pak
        if sdb_pak is None:
            sdb_pak = Pak(os.path.join(pak_data_dir(), 'sdb.pak'))
        checkpoint_path = _project_output_dir(checkpoint_path)
        payload = None
        post_8390_resume = False
        l33_p333_resume = False
        commander_close_resume = False
        post_7651_resume = False
        if resume_checkpoint_path is not None:
            from placed_checkpoint import (COMMANDER_CLOSE_PROFILE,
                                           POST_7651_PROFILE,
                                           L33_P333_PROFILE,
                                           POST_8390_PROFILE,
                                           document_profile, read_payload)
            payload = (resume_checkpoint_payload
                       if resume_checkpoint_payload is not None
                       else read_payload(resume_checkpoint_path))
            commander_close_resume = (
                document_profile(payload) == COMMANDER_CLOSE_PROFILE)
            post_8390_resume = (
                document_profile(payload) == POST_8390_PROFILE)
            post_7651_resume = (
                document_profile(payload) == POST_7651_PROFILE)
            l33_p333_resume = (
                document_profile(payload) == L33_P333_PROFILE)
            p344_closed_resume = (
                document_profile(payload) == P344_CLOSED_PROFILE)
        if post_8390_resume:
            from placed_terminal import PlacedTerminalSession
            placed_session = PlacedTerminalSession(
                level='l10_1', target=(14, 142), levels_pak=levels_pak,
                scripts_pak=scripts_pak, sdb_pak=sdb_pak, allow_tk=True)
            placed_session.checkpoint_path = checkpoint_path
            placed_session.walk_enable()
            placed_session.walk_load_post_8390_position(
                resume_checkpoint_path, payload=payload, startup=True)
        elif post_7651_resume:
            from placed_terminal import PlacedTerminalSession
            placed_session = PlacedTerminalSession(
                level='l10_1', target=(14, 142), levels_pak=levels_pak,
                scripts_pak=scripts_pak, sdb_pak=sdb_pak, allow_tk=True)
            placed_session.checkpoint_path = checkpoint_path
            placed_session.walk_enable()
            placed_session.walk_load_post_7651_position(
                resume_checkpoint_path, payload=payload, startup=True)
        elif commander_close_resume:
            from placed_terminal import PlacedTerminalSession
            placed_session = PlacedTerminalSession(
                level='l10_1', target=(14, 142), levels_pak=levels_pak,
                scripts_pak=scripts_pak, sdb_pak=sdb_pak, allow_tk=True)
            placed_session.checkpoint_path = checkpoint_path
            placed_session.walk_enable()
            placed_session.walk_load_commander_close_position(
                resume_checkpoint_path, payload=payload, startup=True)
        elif l33_p333_resume:
            from placed_terminal import PlacedTerminalSession
            placed_session = PlacedTerminalSession(
                level='l3_3', target=(173, 152), area_key='L3_1',
                levels_pak=levels_pak, scripts_pak=scripts_pak,
                sdb_pak=sdb_pak, allow_tk=True)
            placed_session.checkpoint_path = checkpoint_path
            placed_session.walk_load_l33_p333_position(
                resume_checkpoint_path, payload=payload, startup=True)
        else:
            placed_session = PlacedSession(
                level='l10_1', target=(210, 125), levels_pak=levels_pak,
                scripts_pak=scripts_pak, sdb_pak=sdb_pak)
            placed_session.checkpoint_path = checkpoint_path
            if resume_checkpoint_path is not None:
                placed_session.resume(resume_checkpoint_path)

    travel_edge = None
    l32_return_edge = None
    l31_l33_edge = None
    if scene.name.casefold() in ('l1_3', 'l3_1') and levels_pak is not None:
        from travel import (
            destination_entry_point, exits_from, load_exits)
        loadarea_edges, _globalmap_edges = load_exits(levels_pak)
        returns = tuple(
            edge for edge in exits_from('l3_2', loadarea_edges)
            if edge.script_name.casefold() == 'tg_exit_l3_1.scr'
            and edge.target_level.casefold() == 'l3_1'
            and edge.entry == 'L3_1_e_L3_2')
        if len(returns) == 1:
            l32_return_edge = returns[0]
        l33s = tuple(
            edge for edge in exits_from('l3_1', loadarea_edges)
            if edge.script_name.casefold() == 'tg_exit_l3_3.scr'
            and edge.target_level.casefold() == 'l3_3'
            and edge.entry == 'L3_3_e_L3_1')
        if len(l33s) == 1:
            l31_l33_edge = l33s[0]
        route_by_source = {
            'l1_3': ('tg_exit_l1_2.scr', 'l1_2'),
            'l3_1': ('tg_exit_l3_2.scr', 'l3_2'),
            'l3_2': ('tg_exit_l3_1.scr', 'l3_1'),
        }
        route = route_by_source.get(scene.name.casefold())
        if route is not None:
            script_name, target_level = route
            candidates = tuple(
                edge for edge in exits_from(scene.name, loadarea_edges)
                if edge.script_name.casefold() == script_name
                and edge.target_level.casefold() == target_level)
            if len(candidates) == 1:
                candidate = candidates[0]
                target_key = ('levels\\lvl\\' + target_level.casefold()
                              + '.lvl')
                if (target_key in levels_pak.by_name
                        and destination_entry_point(levels_pak, candidate) is not None):
                    travel_edge = candidate
    static_hud_layer = None
    engine_resources = None
    if not port_only_mode and (scene.name.casefold() == 'l1_3' or movement is not None):
        from pak_reader import Pak
        from ui_panel import render_gpanel_static_layer
        if scripts_pak is None:
            from scene_render import _appearance_paks
            scripts_pak, _unused_persons = _appearance_paks()
        engine_resources = Pak(
            os.path.join(pak_data_dir(), 'engineres.pak'))
        static_hud_layer = render_gpanel_static_layer(
            scripts_pak, engine_resources)
    dialogue_script_nodes = None
    dialogue_anchor_records = []
    if dialogue_pages:
        if levels_pak is None or scripts_pak is None:
            raise ValueError('Kotar CScript playback needs level and script archives')
        if sdb_pak is None:
            from pak_reader import Pak
            sdb_pak = Pak(os.path.join(pak_data_dir(), 'sdb.pak'))
        dialogue_script_nodes = _kotar_script_nodes(
            levels_pak, scripts_pak, scene.name)
        dialogue_anchor_records = _kotar_native_anchor_records(dialogue_pages)
    current_person_owner = None
    current_quests = None
    quest_catalog = None
    current_diary = None
    current_clock = None
    items_pak = None
    resumed_session = None
    resumed_rl5_session = None
    journey_resume_path = None
    journey_resume_payload = None
    palace_cave_resume = False
    commander_close_resume = False
    post_7651_resume = False
    post_audience_resume = False
    l33_p333_resume = False
    p344_closed_resume = False
    post_8390_resume = False
    if (resume_checkpoint_path is not None
            and scene.name.casefold() == 'l1_3' and dialogue_pages
            and not port_only_mode):
        from placed_checkpoint import (FAREWELL_WALK_PROFILE,
                                       GUARDIAN_WALK_PROFILE,
                                       JOURNEY_WALK_PROFILE,
                                       CAVE_RETURN_WALK_PROFILE,
                                       L10_5_WALK_PROFILE,
                                       L21_2_WALK_PROFILE,
                                       PALACE_CAVE_WALK_PROFILE,
                                       POST_AUDIENCE_PROFILE,
                                       POST_7651_PROFILE,
                                       POST_8390_PROFILE,
                                       L33_P333_PROFILE,
                                       P344_CLOSED_PROFILE,
                                       COMMANDER_CLOSE_PROFILE,
                                       PAID_L10_PROFILE,
                                       RETURNED_COMMANDER_PROFILE,
                                       RETURNED_JOURNEY_PROFILE,
                                       WALKER_COMPANION_PROFILE,
                                       DEBT_REPAID_PROFILE,
                                       document_profile, read_payload)
        if resume_checkpoint_payload is not None:
            payload = resume_checkpoint_payload
        else:
            payload = read_payload(resume_checkpoint_path)
        if document_profile(payload) in (
                FAREWELL_WALK_PROFILE,
                JOURNEY_WALK_PROFILE, GUARDIAN_WALK_PROFILE,
                CAVE_RETURN_WALK_PROFILE,
                L10_5_WALK_PROFILE, L21_2_WALK_PROFILE,
                PALACE_CAVE_WALK_PROFILE,
                POST_AUDIENCE_PROFILE,
                POST_8390_PROFILE,
                POST_7651_PROFILE,
                L33_P333_PROFILE,
                P344_CLOSED_PROFILE,
                PAID_L10_PROFILE, RETURNED_COMMANDER_PROFILE,
                RETURNED_JOURNEY_PROFILE, WALKER_COMPANION_PROFILE,
                COMMANDER_CLOSE_PROFILE):
            journey_resume_path = resume_checkpoint_path
            journey_resume_payload = payload
            palace_cave_resume = (
                document_profile(payload) == PALACE_CAVE_WALK_PROFILE)
            commander_close_resume = (
                document_profile(payload) == COMMANDER_CLOSE_PROFILE)
            post_7651_resume = (
                document_profile(payload) == POST_7651_PROFILE)
            post_audience_resume = (
                document_profile(payload) == POST_AUDIENCE_PROFILE)
            post_8390_resume = (
                document_profile(payload) == POST_8390_PROFILE)
            l33_p333_resume = (
                document_profile(payload) == L33_P333_PROFILE)
            p344_closed_resume = (
                document_profile(payload) == P344_CLOSED_PROFILE)


    if (resume_checkpoint_path is not None
            and scene.name.casefold() == 'l10_2'):
        from placed_checkpoint import (DEBT_REPAID_PROFILE,
                                       document_profile, read_payload)
        payload = (resume_checkpoint_payload if resume_checkpoint_payload is not None
                   else read_payload(resume_checkpoint_path))
        if document_profile(payload) == DEBT_REPAID_PROFILE:
            journey_resume_path = resume_checkpoint_path
            journey_resume_payload = payload

    if resume_checkpoint_path is not None and scene.name.casefold() == 'rl_5':
        # RE-C042: the calculated RL_5 session's own strict PORT_ONLY
        # checkpoint. The restore is applied to the viewer state once it
        # exists; an invalid or foreign checkpoint fails closed here.
        from rl5_checkpoint import load_checkpoint as _load_rl5_checkpoint

        resumed_rl5_session = _load_rl5_checkpoint(
            resume_checkpoint_path,
            lambda: _rl5_checkpoint_resource_blobs(native_snapshot_id))
    if dialogue_pages and not port_only_mode:
        from inventory import (bind_fresh_hero_current_owner,
                               initialize_fresh_hero_inventory)
        from pak_reader import Pak
        from quest_registration import (DiaryRegistrations, QuestCatalog,
                                        QuestRegistrations)
        from game_clock import GameClock
        from kotar_checkpoint import load_checkpoint

        items_pak = Pak(os.path.join(pak_data_dir(), 'items.pak'))
        quest_catalog = QuestCatalog.from_pak(sdb_pak)
        if resume_checkpoint_path is not None and journey_resume_path is None:
            resumed_session = load_checkpoint(
                resume_checkpoint_path,
                lambda references: _kotar_checkpoint_resource_blobs(
                    levels_pak, scripts_pak, sdb_pak, items_pak, references),
                int(time.monotonic() * 1000) & 0xffffffff)
            current_person_owner = resumed_session.current_person_owner
            current_clock = resumed_session.clock
            current_quests = resumed_session.quests
            current_diary = resumed_session.diary
        else:
            # Seed1 is a PORT_ONLY fresh-Hero bootstrap, not recovered native
            # startup RNG provenance. It is bypassed when restoring a checkpoint.
            current_person_owner = bind_fresh_hero_current_owner(
                initialize_fresh_hero_inventory(
                    scripts_pak, sdb_pak, items_pak,
                    world_level=0, rng_seed=1))
            current_clock = GameClock.fresh(
                tick_ms=int(time.monotonic() * 1000))
            current_quests = QuestRegistrations()
            current_diary = DiaryRegistrations()
    audio_backend = None
    audio_backend_error = None
    if dialogue_pages:
        from dare_audio import AudioPlaybackError, DareAudioBackend
        from pak_reader import Pak
        try:
            sounds_pak = Pak(os.path.join(pak_data_dir(), 'sounds.pak'))
            audio_backend = DareAudioBackend(sounds_pak)
        except (AudioPlaybackError, OSError) as exc:
            audio_backend_error = str(exc)
        # `state` does not exist yet: this runs before the state dict is built,
        # so the backend is assigned into it further down (the same defect class
        # as 1635's `--play` crash, reachable here only through the dialogue-page
        # branch; found by the 1647 branch smoke on `--play l1_3`).
    # RE-C027: the RL_5 controlled entity is drawn from the admitted
    # resource-backed locomotion presentation instead of the static
    # character-generator bitmap. That bitmap stays the visual proxy for the
    # other viewer modes only. Absent/invalid admitted inputs raise HERE, at
    # viewer start, rather than silently substituting unrelated art or a
    # success placeholder.
    entity_presentation = None
    sprite = None
    if movement is not None:
        if persons_pak is None or scripts_pak is None:
            from scene_render import _appearance_paks
            _scripts_pak, _persons_pak = _appearance_paks()
            if scripts_pak is None:
                scripts_pak = _scripts_pak
            if persons_pak is None:
                persons_pak = _persons_pak
        # The controlled actor's appearance is an EXPLICIT binding, resolved
        # through the native person chain (person id -> scripts\persons\<id>.scr
        # -> res_name -> persons\<res>\<res>.pad + animation sheets). An absent
        # or mismatched chain raises HERE, at viewer start.
        # Establish the admitted idle appearance before the first paint.
        entity_presentation = _prepare_rl5_entity_presentation(
            CONTROLLED_ACTOR_BINDING, persons_pak, scripts_pak, movement)
    else:
        sprite = _player_sprite(engine_resources)
    # The training wear stance cycle: one phase per window, advanced only
    # from the mover's own clock in the existing movement_tick (no second
    # Tk cycle). Only the drawn frame is substituted; the locomotion
    # producer, its timers and RNG stay untouched.
    training_stance = None
    training_walk_phase = None
    if movement is not None and training_wear:
        from training_wear import StancePhase
        training_stance = StancePhase()
        if training_walk:
            from training_wear import WalkPhase
            training_walk_phase = WalkPhase()
    player = movement.controlled if movement is not None else Player(scene, start[0], start[1], native=True)
    frame_width = (movement.scenario['frame_size'][0] if movement is not None else scene.width) // scale
    frame_height = (movement.scenario['frame_size'][1] if movement is not None else scene.height) // scale
    viewport_size = (frame_width, frame_height)
    _crop_width, _crop_height, max_view_x, max_view_y = viewport_geometry(viewport_size)
    viewport = {
        'offset': (None if movement is not None else
                   (max_view_x // 2, max_view_y // 2))}
    state = {
        'done': False, 'dialogue_index': None,
        'dialogue_page_kind': None, 'dialogue_page': None,
        'dialogue_admission': (resumed_session.admission_phase
                               if resumed_session is not None else None),
        'dialogue_error': None,
        'dialogue_choice_buttons': [],
        'dialogue_callback_epoch': 0, 'dialogue_reply_selected': False,
        'kotar_dismiss_button': [], 'kotar_dismiss_epoch': None,
        'port_only_active': False, 'port_only_speaker': None, 'walking': False,
        'placed_view': None, 'placed_error': None,
        'placed_session': placed_session,
        'scene_changed': False, 'travel_status': None,
        'training_walk': bool(training_walk), 'walk_command': None,
        'training_npc_walk': bool(training_npc_walk), 'npc_turn': None,
        'training_npc_attacks': bool(training_npc_attacks),
        'training_hero_reactions': bool(training_hero_reactions),
        'training_hero_attacks': bool(training_hero_attacks),
        'hero_attack': None,
        'npc_attack_line': None,
        'inventory_visible': False, 'inventory_panel': None,
        'inventory_items_pak': None,
        'inventory_inspection_binding': None,
        'inventory_inspection_rows': None,
        'inventory_inspection_selection': None,
        'inventory_inspection_buttons': [],
        'current_person_owner': (placed_session.hero_owner
                                 if placed_session is not None else
                                 current_person_owner),
        'script_state': (resumed_session.script_state
                         if resumed_session is not None else {}),
        'current_quests': current_quests,
        'current_diary': current_diary, 'game_clock': current_clock,
        'clock_after_id': None,
        'quest_window': None, 'quest_body': None,
        'dialogue_delivery': (resumed_session.delivery
                              if resumed_session is not None else None),
        'fresh_restart_pending': False,
        'kotar_restart_inputs': None,
        'saved_wallet': None, 'saved_wallet_slot': None,
        'saved_worn': (), 'saved_hero_root_state': None,
        'saved_cast': None, 'cast_index': 0, 'skirmish': None,
        'skirmish_training': False,
        # The port's diagnostic layer over the movement view. OFF for the
        # RL_5 training view by default; the Viewer toggle turns it on.
        'debug_layer': movement is None,
        'saved_owner_items_window': None, 'saved_owner_items_photos': [],
        'global_map_window': None, 'global_map_photo': None,
        'scene_overview_window': None, 'scene_overview_photo': None,
        'scene_overview_image': None, 'scene_overview_label': None,
        'trade_window': None, 'trade_photo': None,
        'save_window': None, 'save_photo': None,
        'save_scene_window': None, 'save_scene_photo': None,
        'spell_window': None, 'spell_photo': None,
        'spell_frames': None,
        'zemfira_target': None, 'zemfira_target_camera': None,
        'zemfira_page': None,
        'zemfira_dismiss_button': None,
        'zemfira_save_rows': None, 'zemfira_closed_reply': None,
        # The SESSION script state of the Земфира dialogue and the party
        # roster the native party commands change. A later entry consumes
        # the session state instead of reseeding the persisted rows.
        'zemfira_session_state': None, 'hero_party_members': None,
        # The stored ally policy per party member (the native's person
        # order field) and the reader's result of the last policy command.
        'zemfira_policies': None, 'zemfira_policy_result': None,
        # The DECISION of every party member whose state the native's
        # decision has decided, published by the production evaluation.
        'zemfira_decisions': None,
        # The current owner's carried weight in the native 0.1 kg unit, as
        # the live inventory summary publishes it.
        'carried_weight_units': None,
        # The source-backed Hero attribute sheet the live viewer publishes
        # read-only: the packaged native values, admitted for the bound
        # Hero owner only. A missing or foreign source leaves it None with
        # the refusal reason, so no plausible default is ever shown.
        'hero_attributes': None, 'hero_attributes_error': None,
        # RE-C040: the saved session Hero's OWN attribute record, read from
        # the authoritative save of this session and admitted by the
        # session's hero-name identity. None with the refusal reason when
        # the source is missing, ambiguous or foreign.
        'session_hero_attributes': None,
        'session_hero_attributes_provenance': None,
        'session_hero_attributes_error': None,
        'session_hero_attributes_visible': False,
        # RE-C040: the EFFECTIVE Strength and Constitution of the session's
        # current actor, computed by the recovered modifier lookup and
        # accessor from the admitted capture of the actor proxy, and only
        # published when the model reproduces the native's own values.
        'session_hero_effective_attributes': None,
        'session_hero_effective_attributes_provenance': None,
        'session_hero_effective_attributes_error': None,
        # The area key of THIS session. The saved Hero record is resolved
        # for that area, so a session never shows another area's record.
        'session_area_key': (scene.name.casefold() if scene is not None
                             else ''),
        'movement_after_id': None,
        'journal_hint_hovered': False,
        'journal_hint_text': None,
    }
    if explicit_save is not None:
        # One exact save file, read-only: the same entries the save-browser
        # load callback assigns, with no slot list, no file write and no
        # resource substitution.
        entries, slot_name = explicit_save
        state.update(entries)
        state['saved_wallet_slot'] = slot_name

    # The placed path's own surfaces. A reply can record a quest-stage request,
    # and the registrations model answers it with its own rule instead of 'no
    # surface'; the catalog and clock are the same packaged objects the Kotar
    # session uses, and the registrations start empty so an unadmitted root is
    # refused BY NAME. Audio stays None until a backend is built below.
    state['audio_backend'] = audio_backend
    try:
        from game_clock import GameClock as _PlacedClock
        from quest_registration import QuestCatalog as _PlacedCatalog
        from quest_registration import QuestRegistrations as _PlacedQuests

        state['quest_catalog'] = _PlacedCatalog.from_pak(sdb_pak)
        state['quests'] = _PlacedQuests()
        state['clock'] = _PlacedClock.fresh(
            tick_ms=int(time.monotonic() * 1000))
    except Exception as exc:                       # noqa: BLE001
        state['quest_surface_error'] = str(exc)
    inventory_hud_rect = None
    journal_hud_rect = None
    scaled_point_in_rect = None
    image_point_to_frame = None
    if static_hud_layer is not None:
        from ui_panel import (gpanel_inventory_control,
                              image_point_to_frame, rect_of,
                              scaled_point_in_rect)
        # Object 1 is a scene-independent GPanel control: the same
        # source-pinned hit is read in the movement Viewer. What a hit
        # DOES stays per route (the live-owner toggle in l1_3, the
        # READ_ONLY saved snapshot in RL_5), decided at the click.
        inventory_control = gpanel_inventory_control(scripts_pak)
        if inventory_control is not None:
            inventory_hud_rect = rect_of(inventory_control)
        if (scene.name.casefold() == 'l1_3'
                and current_quests is not None and current_diary is not None):
            from ui_panel import gpanel_journal_control
            journal_control = gpanel_journal_control(scripts_pak)
            if journal_control is not None:
                journal_hud_rect = rect_of(journal_control)
    display_fit_mode = (
        movement is None and scene.name.casefold() in ('l1_3', 'l10_1'))
    journal_hint_source_path = sdb_pak_path
    if journal_hud_rect is not None and journal_hint_source_path is None:
        journal_hint_source_path = os.path.join(pak_data_dir(), 'sdb.pak')
    if display_fit_mode or movement is not None:
        from ui_panel import fit_render_size
    from interaction import DialoguePresentation
    from dialogue_delivery import DialogueDelivery
    presentation = DialoguePresentation(
        cached_id=(resumed_session.presentation_cached_id
                   if resumed_session is not None else None))  # PORT_ONLY scope.
    # PORT_ONLY target marker for the registered Земфира actor of the RL_5
    # session. It carries the actor's retained native capture position; it is
    # not a native body, and it claims no native distance or hit geometry.
    if movement is not None:
        state.update(_rl5_fresh_session_fields(levels_pak, movement))
    # RE-C042: validate the entire restored movement state before publishing
    # the admitted roster, overrides or stored ally policy into this session.
    if resumed_rl5_session is not None:
        from party import AllyPolicyState
        if movement is None:
            raise ValueError('the RL_5 checkpoint restore needs the movement')
        admitted = set(admitted_hero_party(
            levels_pak, ZEMFIRA_LEVEL, ZEMFIRA_PERSON_ID).members)
        if not set(resumed_rl5_session.party_members) <= admitted:
            raise ValueError('the checkpoint names a party member outside '
                             'the admitted roster')
        movement.restore_position(
            resumed_rl5_session.world_position,
            resumed_rl5_session.float_world,
            resumed_rl5_session.camera,
            resumed_rl5_session.heading,
            resumed_rl5_session.camera_follow_enabled)
        state['hero_party_members'] = tuple(resumed_rl5_session.party_members)
        state['zemfira_session_state'] = dict(
            resumed_rl5_session.session_overrides)
        state['zemfira_policies'] = AllyPolicyState(
            dict(resumed_rl5_session.policies),
            dict(resumed_rl5_session.policy_flags))
        # The target marker is derived from the camera, so it is recomputed
        # after the restored camera.
        from dialogue_entry import zemfira_target_marker
        state['zemfira_target'] = zemfira_target_marker(movement.camera)
        state['zemfira_target_camera'] = tuple(movement.camera)
    # RE-C040: the saved session Hero's OWN attribute record. The
    # configured save of THIS session's area must be the unique configured
    # save of that area, and its BT_INFO user name must equal the admitted
    # hero-name capture of the same area and slot, so the record can only
    # be the session Hero's own. A missing, ambiguous or foreign source
    # fails closed and is shown as a refusal.
    from hero_record import publish_session_hero_record
    record, record_provenance, record_error = publish_session_hero_record(
        state['session_area_key'])
    state['session_hero_attributes'] = record
    state['session_hero_attributes_provenance'] = record_provenance
    state['session_hero_attributes_error'] = record_error
    # RE-C040: the effective Strength and Constitution of the session's
    # current actor, from the admitted capture of the actor proxy. The
    # publication is unconditional, so a session never shows another
    # session's effective values, and it refuses when the capture does
    # not carry the native's own values.
    try:
        from hero_effective import publish_session_effective_attributes
        (state['session_hero_effective_attributes'],
         state['session_hero_effective_attributes_provenance'],
         state['session_hero_effective_attributes_error']) = (
            publish_session_effective_attributes(state['session_area_key']))
    except Exception as exc:                # never break the session
        state['session_hero_effective_attributes'] = None
        state['session_hero_effective_attributes_provenance'] = None
        state['session_hero_effective_attributes_error'] = (
            'the effective values are unavailable: %s' % exc)
    clear_record = None
    if dialogue_pages:
        import json
        with open(os.path.join(_REPO, 'evidence', 'scenarios',
                               'kotar-dialogue-clear.json'), encoding='utf-8') as stream:
            clear_capture = json.load(stream)
        clear_record = bytes.fromhex(clear_capture['record_hex'])
        if (clear_capture.get('status') != 'PROVEN_RUNTIME'
                or clear_record.hex() != '0700000000000000000000000000000010000000'):
            raise ValueError('captured dialogue-clear fixture disagrees with evidence')

    root = tkinter.Tk()
    suffix = (' [NATIVE-SUPPORTED TERRAIN/OCCUPANCY MOVEMENT'
              + (' / ADMITTED CAPTURE %s' % native_snapshot_id
                 if native_snapshot_id else '') + ']' if movement is not None else
              ' [PORT_ONLY]' if port_only_mode else
              ' [CSCRIPT SLICE / CAPTURED CHECKPOINTS]' if dialogue_pages else '')
    root.title('zlato2re port viewer — ' + scene.name + suffix)
    label = tkinter.Label(root)
    if movement is not None or display_fit_mode or journal_hud_rect is not None:
        # The native script rect is in the rendered image's source pixels.
        label.configure(borderwidth=0, highlightthickness=0)
    if display_fit_mode:
        label.configure(padx=0, pady=0, anchor='nw')
    label.pack()
    # RL_5 keeps the skirmish controls and the compact battle status in a
    # bar above the map, outside the scrollable details: packed at the top
    # they are never pushed below the window edge by the map image.
    skirmish_bar = tkinter.Frame(root) if movement is not None else None
    if skirmish_bar is not None:
        skirmish_bar.pack(before=label, fill='x')
    details_parent = root
    scroll_secondary_details = movement is not None or display_fit_mode
    if scroll_secondary_details:
        if display_fit_mode:
            root.state('zoomed')
        details_outer = tkinter.Frame(root)
        details_canvas = tkinter.Canvas(details_outer, highlightthickness=0)
        details_scrollbar = tkinter.Scrollbar(
            details_outer, orient='vertical', command=details_canvas.yview)
        details_canvas.configure(yscrollcommand=details_scrollbar.set)
        details_parent = tkinter.Frame(details_canvas)
        details_window = details_canvas.create_window(
            (0, 0), window=details_parent, anchor='nw')

        def update_details_region(_event=None):
            details_canvas.configure(scrollregion=details_canvas.bbox('all'))

        def resize_details_content(event):
            details_canvas.itemconfigure(details_window, width=event.width)

        details_parent.bind('<Configure>', update_details_region)
        details_canvas.bind('<Configure>', resize_details_content)
        details_canvas.pack(side='left', fill='both', expand=True)
        details_scrollbar.pack(side='right', fill='y')
        if movement is not None:
            # The panel is a fixed strip beside the map when the window is
            # wide and a compact strip below it when it is narrow
            # (apply_viewer_layout decides on resize).
            details_outer.pack(side='right', fill='y', before=label)
            details_outer.pack_propagate(False)
            state['viewer_layout_mode'] = 'side'
        else:
            details_outer.pack(fill='both', expand=True)
        if display_fit_mode:
            # A fixed viewport keeps the complete details tree scrollable
            # without letting its natural height displace the fitted scene.
            details_outer.configure(height=120)
            details_outer.pack_propagate(False)

        def scroll_details(event):
            widget = root.winfo_containing(*root.winfo_pointerxy())
            while widget is not None:
                if widget is details_parent or widget is details_canvas:
                    details_canvas.yview_scroll(-int(event.delta / 120), 'units')
                    return 'break'
                widget = getattr(widget, 'master', None)
            return None

        root.bind_all('<MouseWheel>', scroll_details)

    def apply_viewer_layout(event=None):
        """Side panel when wide, compact strip below when narrow.

        Reads the event's size or the window's own, plans the map area
        and the panel (viewer_layout.plan_layout), repacks the details
        only when the mode changes and schedules one refresh - never a
        refresh from inside a Configure that refresh itself caused.
        """
        if movement is None or state.get('viewer_layout_busy'):
            return
        if event is not None and getattr(event, 'widget', root) is not root:
            return  # a child's Configure, not the window size
        try:
            width = getattr(event, 'width', None) or root.winfo_width()
            height = getattr(event, 'height', None) or root.winfo_height()
            label_y = label.winfo_y()
        except tkinter.TclError:
            return  # late Configure while the window is being destroyed
        from viewer_layout import plan_layout
        plan = plan_layout((max(1, width), max(1, height - label_y)),
                           (frame_width, frame_height))
        signature = (plan['mode'], plan['panel'], plan['display_size'])
        if signature == state.get('viewer_layout_plan'):
            return
        state['viewer_layout_plan'] = signature
        state['viewer_layout_plan_data'] = plan
        state['viewer_layout_busy'] = True
        try:
            if plan['mode'] != state.get('viewer_layout_mode'):
                details_outer.pack_forget()
                if plan['mode'] == 'side':
                    details_outer.pack(side='right', fill='y', before=label)
                else:
                    details_outer.pack(side='bottom', fill='x', before=label)
                details_outer.pack_propagate(False)
                state['viewer_layout_mode'] = plan['mode']
            if plan['mode'] == 'side':
                details_outer.configure(width=plan['panel'][0])
            else:
                details_outer.configure(height=plan['panel'][1])
            # The refresh runs INSIDE the guard: the Configure events its
            # own update() raises must not re-enter this layout.
            refresh()
        finally:
            state['viewer_layout_busy'] = False

    if movement is not None:
        root.bind('<Configure>', apply_viewer_layout, add='+')

    def pack_content(widget, **kwargs):
        if movement is None and not display_fit_mode:
            widget.pack(before=label, **kwargs)
        else:
            widget.pack(**kwargs)

    def pack_dialogue_control(widget, **kwargs):
        if display_fit_mode:
            widget.pack(**kwargs)
        else:
            widget.pack(before=label, **kwargs)

    if scroll_secondary_details:
        root.update_idletasks()

    primary_controls_frame = None
    primary_action_buttons = None
    if display_fit_mode or movement is not None:
        # Keep the fitted scene's controls and movement-session actions visible;
        # explanatory details remain available in the scrollable pane below.
        primary_controls_frame = tkinter.Frame(root)
        primary_action_buttons = tkinter.Frame(primary_controls_frame)
        primary_action_buttons.pack(fill='x')

    holder = {}
    holder['text_wraplength'] = None
    # The installed static HUD's RGBA copy, rebuilt only when the layer
    # object itself changes (it is assigned once per run).
    static_hud_rgba = {'layer': None, 'image': None}
    initial_choice_wraplength = (
        min(frame_width - 24, root.winfo_screenwidth() - 56)
        if display_fit_mode else frame_width - 24)
    holder['choice_wraplength'] = max(240, initial_choice_wraplength)
    dialogue_max_height = 330 if dialogue_pages else 235
    dialogue_box = (
        12, 12, max(24, min(1010, frame_width - 12)),
        max(50, min(dialogue_max_height, frame_height - 12)))
    status_label = None
    audio_status_label = (
        tkinter.Label(
            details_parent if display_fit_mode else root,
            text=('PORT_ONLY DARE audio ready; native command handoff, '
                  'mixing, and spatial parameters remain unresolved.'
                  if audio_backend is not None else
                  'D_PlaySound has no active audio backend: %s'
                  % (audio_backend_error or 'unsupported runtime')),
            wraplength=max(260, frame_width))
        if dialogue_pages else None)
    deferred_command_label = (
        tkinter.Label(
            details_parent if display_fit_mode else root,
            wraplength=max(260, frame_width))
        if dialogue_pages else None)
    if audio_status_label is not None:
        audio_status_label.pack()
    # The choice frame also carries the calculated Zemfira reply rows, so
    # it exists in every viewer mode; it is packed only when a page has
    # selectable rows.
    dialogue_choice_frame = tkinter.Frame(
        primary_controls_frame if display_fit_mode else root)

    # PORT_ONLY dismiss control for the calculated Zemfira page. The native
    # close policy of that dialogue was not recovered, so the control is
    # labelled and explicit instead of implying a native dismissal.
    zemfira_dismiss_frame = tkinter.Frame(
        details_parent if display_fit_mode else root)
    kotar_dismiss_frame = tkinter.Frame(
        primary_controls_frame if display_fit_mode else root)
    if movement is not None:
        tkinter.Label(
            details_parent,
            text=('NATIVE-SUPPORTED RL_5 MOVEMENT: left-click outlined, passable cells '
                  'inside the sampled 26×26 terrain patch. Direct routes are checked '
                  'against terrain and one immutable native occupancy snapshot; '
                  'indirect routing is limited to recovered monotonic north/west, north/east, south/west and south/east slices. '
                  'Commands retarget while moving and may return after arrival. Entity 1 '
                  'turns at 34 ms, walks at 53 ms and retains its 71 ms idle-clock phase. '
                  'PORT_ONLY follow is opt-in, centers the actor in the unobscured '
                  'ground band, and clamps to the map. H/J/K/L and pan buttons disable '
                  'follow. Native camera-follow semantics remain unsupported. Frozen '
                  'synthetic occupancy is separate. NPCs do not move; formation '
                  'and HUD remain previews. The controlled entity is drawn from one '
                  'admitted persons.pak exemplar selected by its own calculated '
                  'phase/facing; the exemplar-to-entity association, its sheet-row '
                  'mapping and its per-frame pacing are PORT_ONLY, not native actor '
                  'identity or native animation parity.'),
            wraplength=max(260, frame_width)).pack()
    dialogue_notice_label = None
    if port_only_mode:
        status_label = tkinter.Label(
            primary_controls_frame if placed_session is not None else
            (details_parent if display_fit_mode else root),
            text=('PORT_ONLY/UNSUPPORTED: arrow movement, the 96px proximity '
                  'trigger, placement-to-text join, and nearest-person '
                  'speaker label are heuristics; native dialogue display and '
                  'VM behavior are UNKNOWN.'),
            wraplength=max(260, frame_width))
        # The status line NAMES the effect of a reply, so it must stay inside the
        # window. Packed after the (much taller) image it was pushed past the
        # window bottom — and the window is already taller than a 1080p screen, so
        # the effect line was not visible at all (found at 1646: the label reported
        # `winfo_ismapped() == False` and no screenshot showed the line). Packing
        # it FIRST at the top keeps it inside the visible area at every scale.
        if status_label.master is label.master:
            status_label.pack(side='top', fill='x', before=label, anchor='w')
        else:
            # In the scrolling/fit layouts the details live in their own frame,
            # so `before=` would name a sibling in a different parent and Tk
            # would refuse the pack outright.
            status_label.pack(side='top', fill='x', anchor='w')
    elif dialogue_pages:
        dialogue_notice_label = tkinter.Label(
            details_parent if display_fit_mode else root,
            text=('Port choice buttons pass generated reply IDs directly as '
                  'LastAnswer; native callback/outgoing requests are not '
                  'reconstructed. The calculated 0x31B4 -> 0x52, '
                  '0x31B7 -> 0x2A75 and 0x31C9 -> 0x31CA paths match '
                  'independent Type12 records. CScript state writes are local '
                  'calculations. OGG playback is a PORT_ONLY DARE route; native '
                  'command handoff, mixing, and spatial parameters remain '
                  'unresolved. The 0x3583 branch calculates its state write, '
                  'item grant, dated quest registration and close prefix. '
                  'Initial, normal and close headers are calculated from admitted '
                  'generation0. The three initial world inputs come from packaged '
                  'int declarations; full world initialization remains unsupported. Full '
                  'wire/pause timing, completion invocation and persistence '
                  'remain unsupported.'),
            wraplength=max(260, frame_width))
        dialogue_notice_label.pack()
    static_hud_notice = None
    if static_hud_layer is not None:
        static_hud_notice = tkinter.Label(
            details_parent,
            text=('PORT_ONLY HUD: gpanel_new.scr bottom-band geometry and '
                  'first exact-size declared bitmap are an asset preview. '
                  + ('Object 1 has a source-pinned hit: in l1_3 it toggles '
                     'the existing read-only current-owner consumer only '
                     'with an admitted owner; in RL_5 it opens the READ_ONLY '
                     'saved owner-item snapshot (worn vs backpack), never '
                     'live training ammo or equipment. This is not native '
                     'panel behavior. '
                     if inventory_hud_rect is not None else
                     'No source-pinned object 1 inventory hit is active in '
                     'this viewer mode. ')
                  + ('Object 5 has a guarded action path; hit testing uses '
                     'the fitted photo rectangle, not clipped widget size. '
                     'This remains an asset preview, not the native Journal '
                     'panel. '
                     if journal_hud_rect is not None else
                     'No calculated L1_3 Journal action is active in this '
                     'viewer mode. ')
                  + 'Other HUD controls, native dynamic values, transparency, '
                    'stacking and saved-state parity remain unsupported.'),
            wraplength=max(260, frame_width))
        static_hud_notice.pack()

    viewport_status_label = tkinter.Label(
        root, text=(movement.status() if movement is not None else
                    _viewport_status(viewport_size, viewport['offset'])),
        wraplength=max(260, frame_width))
    viewport_status_label.pack(before=label)
    viewport_command_notice_label = None
    if movement is not None or l13_movement is not None:
        viewport_command_notice_label = tkinter.Label(
            root, text='', wraplength=max(260, frame_width))
        viewport_command_notice_label.pack_forget()
    # RE-C040: the saved session Hero's own attribute record has its OWN
    # read-only label, so it is independent of the selected-item detail and
    # of the packaged template sheet below.
    session_hero_attribute_label = tkinter.Label(
        details_parent, text='', wraplength=max(260, frame_width))
    session_hero_attribute_label.pack_forget()
    # RE-C027: the presentation's own state is shown here so the admitted
    # exemplar, the selected direction row/frame and their PORT_ONLY provenance
    # are visible in the running window, not only inside the rendered image.
    presentation_status_label = None
    if entity_presentation is not None:
        presentation_status_label = tkinter.Label(
            details_parent, text=entity_presentation.describe(),
            wraplength=max(260, frame_width))
        presentation_status_label.pack()
    viewport_controls = tkinter.Frame(root)
    # The render label is already packed; insert the toolbar above it so it
    # stays visible with the RL_5 viewport on screen.
    viewport_controls.pack(before=label)

    if primary_controls_frame is not None:
        primary_controls_frame.pack(before=label, fill='x')

    inventory_status_label = tkinter.Label(
        details_parent, text='', wraplength=max(260, frame_width))
    inventory_status_label.pack_forget()
    # The source-backed Hero attribute sheet has its OWN read-only label, so
    # it is not overwritten by the selected-item detail the way a shared
    # label would be.
    hero_attribute_label = tkinter.Label(
        details_parent, text='', wraplength=max(260, frame_width))
    hero_attribute_label.pack_forget()
    inventory_detail_frame = tkinter.Frame(details_parent)
    inventory_detail_heading = tkinter.Label(
        inventory_detail_frame,
        text='Calculated live-owner record inspection (PORT_ONLY)',
        anchor='w')
    inventory_detail_heading.pack(fill='x')
    inventory_detail_buttons_frame = tkinter.Frame(inventory_detail_frame)
    inventory_detail_buttons_frame.pack(fill='x')
    inventory_detail_label = tkinter.Label(
        inventory_detail_frame,
        text='Select a bound current-owner record to inspect supported detail.',
        justify='left', anchor='w', wraplength=max(260, frame_width))
    inventory_detail_label.pack(fill='x')
    # The try-on entry: only packed into the inventory panel with the
    # verified training flag chain (--training-mode full); the command reads
    # the current try-on state, so a late click cannot reach a closed one.
    try_on_button = tkinter.Button(
        details_parent, text='Try on equipment (PORT_ONLY)',
        command=lambda: open_try_on())
    try_on_button.pack_forget()
    inventory_detail_frame.pack_forget()
    inventory_notice = (
        'PORT_ONLY/UNKNOWN: 55px slot tiling is STRONG_INFERENCE; slots stay '
        'empty. The adjacent rows are calculated bound owner records; exact '
        'resource names are STRONG_INFERENCE and item1019 packaged description '
        'is PORT_ONLY with one native-tooltip content match. The separate ART '
        'SAMPLES strip is not owned inventory and renders no item properties; '
        'the current-owner detail view is the one that carries the packaged '
        'weight line (Iteration 1028). Item use/equip, rarity and general '
        'native item-click semantics remain unsupported. '
        'V/button toggles this display; saved-wallet previews remain separate.')

    def inventory_caption():
        person_owner = state['current_person_owner']
        current = (person_owner.current_owner
                   if person_owner is not None else None)
        bootstrap = (
            'Packaged Hero fill and authored grant; PORT_ONLY seed%d. '
            'Schema3 restores this owner/session only, not player/camera/world.\n'
            % placed_session.seed if placed_session is not None else
            'Native-backed fill/grant; PORT_ONLY seed1/zero-reset bootstrap.\n')
        current_text = (
            'Calculated Hero current owner: %d money; %d item records.\n'
            'References/amounts: %s.\n%s'
            'Native RNG sequence, visible actor identity, item actions and '
            'quest completion remain unsupported.\n'
            % (current.money, len(current.items),
               ', '.join('%d/%d' % (item.item_reference, item.amount)
                         for item in current.items), bootstrap)
            if current is not None else '')
        wallet = state['saved_wallet']
        if wallet is None:
            wallet_text = ('Wallet unavailable: choose a save slot and load '
                           'its BT_HERO wallet.\n')
        else:
            root_state = state['saved_hero_root_state']
            wallet_text = (
                'Loaded saved wallet — %s: %d money (BT_HERO root owner).\n'
                'BT_HERO root current LIFE: %d; identity with the visible '
                'player is unresolved.\n'
                'Other world/actor state is NOT restored.\n' %
                (state['saved_wallet_slot'], wallet.money,
                 root_state.current_life))
        return (current_text + wallet_text + placed_effect_text(state)
                + inventory_notice)


    def clear_inventory_detail_buttons():
        for button in state['inventory_inspection_buttons']:
            try:
                button.destroy()
            except tkinter.TclError:
                pass
        state['inventory_inspection_buttons'] = []

    def show_inventory_detail(text):
        inventory_detail_label.configure(text=text)

    def select_inventory_record(item, binding):
        current_binding = state['current_person_owner']
        visible = state['inventory_visible']
        scene_current = not state['scene_changed']
        owner_current = current_binding is binding
        row_current = any(
            row is item for row in binding.current_owner.items)
        if not (visible and scene_current and owner_current and row_current):
            state['inventory_inspection_selection'] = None
            reasons = []
            if not visible:
                reasons.append('inventory hidden')
            if not scene_current:
                reasons.append('scene changed')
            if not owner_current:
                reasons.append('owner binding replaced')
            if not row_current:
                reasons.append('record replaced or removed')
            show_inventory_detail(
                'Selection cleared: ' + ', '.join(reasons) + '.')
            return
        state['inventory_inspection_selection'] = (binding, item)
        raw = ('kind=0x%08X reference=%d amount=%d'
               % (item.kind, item.item_reference, item.amount))
        try:
            from item_catalog import resolve_item_inspection_detail
            detail = resolve_item_inspection_detail(
                sdb_pak, item.kind, item.item_reference)
        except (KeyError, OSError, ValueError):
            try:
                from item_catalog import packaged_item_name
                name = packaged_item_name(sdb_pak, item.item_reference)
            except (KeyError, OSError, ValueError):
                name = None
            # The native-confirmed detail covers two pinned tuples only, so
            # add the packaged description for this UID and label it as such.
            try:
                from item_catalog import packaged_item_description
                packaged_description = packaged_item_description(
                    sdb_pak, item.item_reference)
            except (KeyError, OSError, ValueError):
                packaged_description = None
            message = (
                'PORT_ONLY current-owner selection\n%s\n%s\n%s\n'
                'Packaged text is PORT_ONLY, not native inspection parity; '
                'item use/equip semantics remain unsupported.'
                % ((name + '\n(packaged name)\n') if name else '',
                   (packaged_description + '\n(packaged description)\n')
                   if packaged_description else '',
                   raw))
        else:
            weight_line = ''
            try:
                from item_catalog import (
                    resolve_item_weight, resolve_item_weight_line,
                )
                weight = resolve_item_weight(items_pak, item.item_reference)
                if weight.raw_units:
                    weight_line = resolve_item_weight_line(sdb_pak, weight)
            except (KeyError, OSError, ValueError):
                weight_line = ''
            message = (
                'PORT_ONLY calculated packaged detail; description text '
                'matches one native hover, but native selection is unknown.\n'
                'Name: %s\n%s\n%s\n%s\n'
                'The weight line is the packaged stat-tail value in the native '
                '0.1 kg unit; rarity, equipment category and actions remain '
                'unsupported.'
                % (detail.name.text, raw, weight_line, detail.description))
        show_inventory_detail(message)

    def refresh_session_hero_attributes():
        """Publish the saved session Hero's OWN attribute record.

        RE-C040. The record is the client's own 71-dword Hero record, read
        from the authoritative save of THIS session and admitted by the
        session's hero-name identity. It is the Hero's own stored sheet
        values; the native's effective values additionally apply a modifier
        lookup and a bonus field the save does not carry, so no maximum
        and no denominator are shown here.

        A missing, ambiguous or foreign source fails closed and the refusal
        is shown instead of any value.

        The EFFECTIVE pair of the session's current actor is published in
        this same label when the admitted capture of the actor proxy
        carries the native's own values and the recovered model reproduces
        them; otherwise the refusal is named and no effective value is
        shown.
        """
        from hero_record import (
            describe_session_hero_record, publish_session_hero_record,
        )
        values, provenance, error = publish_session_hero_record(
            state['session_area_key'])
        state['session_hero_attributes'] = values
        state['session_hero_attributes_provenance'] = provenance
        state['session_hero_attributes_error'] = error
        effective_values = effective_provenance = None
        effective_error = None
        try:
            from hero_effective import (
                describe_effective_pair, publish_session_effective_attributes,
            )
            effective_values, effective_provenance, effective_error = (
                publish_session_effective_attributes(state['session_area_key']))
        except Exception as exc:            # never break the session
            effective_error = 'the effective values are unavailable: %s' % exc
        state['session_hero_effective_attributes'] = effective_values
        state['session_hero_effective_attributes_provenance'] = effective_provenance
        state['session_hero_effective_attributes_error'] = effective_error
        if values is None:
            line = ('Session Hero attributes unavailable: %s'
                    % (error or 'unknown reason'))
        else:
            line = describe_session_hero_record(values, provenance)
        if effective_values is not None:
            line = '%s. %s' % (
                line, describe_effective_pair(effective_values,
                                              effective_provenance))
        elif effective_error:
            line = '%s. The effective Strength and Constitution are not ' \
                   'available: %s' % (line, effective_error)
        session_hero_attribute_label.configure(text=line)

    def toggle_session_hero_attributes():
        """Show or hide the saved session Hero's own attribute record.

        The record has its OWN read-only label, so selecting an inventory
        record can never overwrite it. Every show re-reads the source
        through the real resolver, so a restored source is picked up by the
        next ordinary press of this control.
        """
        if state['walking']:
            return
        show = not state['session_hero_attributes_visible']
        if show:
            state['session_hero_attributes_visible'] = True
            refresh_session_hero_attributes()
            if movement is None:
                pack_content(session_hero_attribute_label)
            else:
                pack_content(session_hero_attribute_label,
                             after=session_hero_attributes_button)
            session_hero_attributes_button.configure(
                text='Hide saved Hero attributes (READ_ONLY)')
        else:
            state['session_hero_attributes_visible'] = False
            session_hero_attribute_label.pack_forget()
            session_hero_attributes_button.configure(
                text='Show saved Hero attributes (READ_ONLY)')
        refresh()

    def refresh_hero_attribute_sheet():
        """Publish the packaged Hero attribute sheet, read-only.

        The values come from the native's own packaged Hero script through
        the same reader the native client uses. The sheet is admitted for
        the bound Hero owner only: a foreign owner, a missing owner or a
        missing/corrupt source is refused, and the refusal is shown instead
        of a plausible default. The sheet is NOT the effective
        strength/agility the maximum-carry formula consumes - those come
        from the server actor record the client copies into its actor
        proxy, and that join is not recovered.
        """
        from hero_attributes import describe, sheet_for_owner
        binding = state['current_person_owner']
        if binding is None or state['scene_changed']:
            state['hero_attributes'] = None
            state['hero_attributes_error'] = (
                'the current owner is not bound, so no Hero sheet is admitted')
        else:
            values, reason = sheet_for_owner(scripts_pak, binding.person_name)
            state['hero_attributes'] = values
            state['hero_attributes_error'] = reason
        values = state['hero_attributes']
        if values is None:
            hero_attribute_label.configure(
                text=('Hero attribute sheet unavailable: %s'
                      % (state['hero_attributes_error'] or 'unknown reason')))
        else:
            # The game's OWN interface labels, joined by meaning from
            # sdb\user_interface.sdb; an unresolved tag keeps its ASCII name.
            try:
                from ui_panel import gpanel_character_labels
                labels = gpanel_character_labels(sdb_pak)
            except Exception:
                labels = {}
            hero_attribute_label.configure(text=describe(values, labels))

    def refresh_inventory_detail_controls():
        binding = state['current_person_owner']
        valid = binding is not None and not state['scene_changed']
        rows = tuple(binding.current_owner.items) if valid else ()
        prior_rows = state['inventory_inspection_rows']
        rows_changed = (
            prior_rows is None or len(prior_rows) != len(rows)
            or any(old is not new for old, new in zip(prior_rows, rows)))
        if not valid:
            state['inventory_inspection_selection'] = None
            if state['inventory_inspection_binding'] is not None:
                clear_inventory_detail_buttons()
            state['inventory_inspection_binding'] = None
            state['inventory_inspection_rows'] = None
            # The owner is gone, so nothing is carried: the session must not
            # keep the previous owner's total.
            state['carried_weight_units'] = None
            show_inventory_detail(
                'Current-owner binding unavailable; selection/detail cleared. '
                'The carried weight is unavailable for this owner.')
        elif (binding is not state['inventory_inspection_binding']
                or rows_changed):
            clear_inventory_detail_buttons()
            state['inventory_inspection_binding'] = binding
            state['inventory_inspection_rows'] = rows
            state['inventory_inspection_selection'] = None
            for item in rows:
                try:
                    from item_catalog import resolve_item_display_name
                    item_name = resolve_item_display_name(
                        sdb_pak, item.kind, item.item_reference).text
                except (KeyError, OSError, ValueError):
                    # The native-confirmed set is deliberately narrow, so fall
                    # back to the packaged table's own name for this UID and
                    # label it as packaged provenance - never as confirmed.
                    try:
                        from item_catalog import packaged_item_name
                        packaged = packaged_item_name(
                            sdb_pak, item.item_reference)
                    except (KeyError, OSError, ValueError):
                        packaged = None
                    item_name = ('%s (packaged name)' % packaged
                                 if packaged else 'Name unavailable')
                row_text = (
                    '%s — kind=0x%08X reference=%d amount=%d'
                    % (item_name, item.kind, item.item_reference, item.amount))
                button = tkinter.Button(
                    inventory_detail_buttons_frame, text=row_text, anchor='w',
                    command=lambda row=item, owner=binding:
                        select_inventory_record(row, owner))
                button.pack(fill='x')
                state['inventory_inspection_buttons'].append(button)
            from inventory import carried_weight as _carried_weight
            carried = None
            carried_failed = False
            try:
                carried = _carried_weight(binding.current_owner, items_pak)
            except (KeyError, OSError, ValueError):
                # A missing or corrupt per-item weight source makes the
                # whole total unknown: the summary says so instead of
                # showing a partial total.
                carried = None
                carried_failed = True
            if carried_failed:
                summary = (
                    'Carried weight: unavailable. A required per-item weight '
                    'source is missing or corrupt, so no total is shown. The '
                    'maximum carry is unsupported: the native maximum uses the '
                    "actor's own effective values (Strength x 20 + the "
                    'second core attribute x 20 + the derived base), and '
                    'those effective values are '
                    'server-owned per-actor values the port does not read, so '
                    'no denominator is modelled.\n'
                    'Select an exact bound current-owner record. This '
                    'PORT_ONLY control inspects packaged text only; it does '
                    'not use or equip.')
            elif carried is None:
                summary = (
                    'Select an exact bound current-owner record. The carried '
                    'weight is not available for this owner.')
            else:
                summary = (
                    'Carried weight: %d native unit(s) (%.1f kg). The maximum '
                    'carry is unsupported: the native maximum uses the '
                    "actor's own effective values (Strength x 20 + the "
                    'second core attribute x 20 + the derived base), and '
                    'those effective values are '
                    'server-owned per-actor values the port does not read, so '
                    'no denominator is modelled.\n'
                    'Select an exact bound current-owner record. This '
                    'PORT_ONLY control inspects packaged text only; it does '
                    'not use or equip.'
                    % (carried, carried / 10.0))
            state['carried_weight_units'] = carried
            show_inventory_detail(summary)
        selection = state['inventory_inspection_selection']
        if selection is not None:
            selected_binding, selected_item = selection
            if (selected_binding is not binding
                    or not any(row is selected_item
                               for row in binding.current_owner.items)):
                state['inventory_inspection_selection'] = None
                show_inventory_detail(
                    'Selection cleared: the owner/session no longer contains '
                    'the same record object.')
        if state['inventory_visible']:
            if not inventory_detail_frame.winfo_manager():
                pack_content(inventory_detail_frame, fill='x')
        else:
            inventory_detail_frame.pack_forget()
    sef_inventory_records = [
        person for person in scene.persons if person.get('scr_inv')
    ]

    def set_port_status(text):
        if status_label is not None:
            status_label.configure(text=text)
        try:
            panel_status = journey_panel.get('status')
        except NameError:
            panel_status = None
        if panel_status is not None:
            panel_status.configure(text=text)

    def inventory_preview_image():
        if state['inventory_panel'] is None:
            from pak_reader import Pak
            from scene_render import _appearance_paks
            from ui_panel import render_inventory_preview

            scripts, _persons = _appearance_paks()
            items = Pak(os.path.join(pak_data_dir(), 'items.pak'))
            state['inventory_items_pak'] = items
            state['inventory_panel'] = render_inventory_preview(
                scripts, items, scale=2)
        from ui_panel import render_current_owner_records

        return render_current_owner_records(
            state['inventory_panel'], state['current_person_owner'],
            state['inventory_items_pak'], sdb_pak=sdb_pak)

    def close_trade_preview():
        window = state['trade_window']
        if window is not None:
            try:
                if window.winfo_exists():
                    window.destroy()
            except tkinter.TclError:
                pass
        state['trade_window'] = None
        state['trade_photo'] = None

    def open_trade_preview():
        window = state['trade_window']
        if window is not None:
            try:
                if window.winfo_exists():
                    window.deiconify()
                    window.lift()
                    return
            except tkinter.TclError:
                pass
        if not sef_inventory_records:
            return

        from pak_reader import Pak
        from scene_render import _appearance_paks
        from ui_panel import (format_sef_inventory_rows,
                              load_sef_inventory_rows,
                              render_trade_preview)

        scripts, _persons = _appearance_paks()
        data = pak_data_dir()
        resources = Pak(os.path.join(data, 'engineres.pak'))
        person = sef_inventory_records[0]
        resource_key, rows = load_sef_inventory_rows(
            scripts, person['scr_inv'])
        panel = render_trade_preview(scripts, resources, scale=2)

        window = tkinter.Toplevel(root)
        window.title('Trade UI + SEF inventory preview — PORT_ONLY')
        disclaimer = (
            'PORT_ONLY/UNKNOWN: static trade.scr art and one SEF scr_inv '
            'resource only. This join does not establish that the person is a '
            'merchant or that these rows are owned/current stock. Numeric '
            'field meanings, price/quantity, ownership, selection, and '
            'buy/sell behavior are UNKNOWN; no transaction is performed. Art '
            'state/compositing is also UNKNOWN.')
        tkinter.Label(
            window, text=disclaimer, justify='left',
            wraplength=1000).pack(anchor='w', padx=8, pady=(8, 2))
        display_name = (person.get('display_name') or person.get('name')
                        or 'UNKNOWN')
        tkinter.Label(
            window,
            text='Level %s; SEF display name %s; resource %s' %
            (scene.name, display_name, resource_key),
            justify='left', wraplength=1000).pack(anchor='w', padx=8, pady=2)

        body = tkinter.Frame(window)
        body.pack(padx=8, pady=8)
        photo = ImageTk.PhotoImage(panel, master=window)
        panel_label = tkinter.Label(body, image=photo)
        panel_label.image = photo
        panel_label.pack(side='left', anchor='n')
        rows_frame = tkinter.Frame(body)
        rows_frame.pack(side='left', padx=(10, 0), anchor='n')
        row_text = tkinter.Text(
            rows_frame, width=58, height=24, wrap='none')
        scrollbar = tkinter.Scrollbar(
            rows_frame, orient='vertical', command=row_text.yview)
        row_text.configure(yscrollcommand=scrollbar.set)
        row_text.pack(side='left', fill='y')
        scrollbar.pack(side='right', fill='y')
        row_text.insert('1.0', format_sef_inventory_rows(rows))
        row_text.configure(state='disabled')
        tkinter.Button(
            window, text='Close preview', command=close_trade_preview).pack(
                pady=(0, 8))
        window.protocol('WM_DELETE_WINDOW', close_trade_preview)
        state['trade_window'] = window
        state['trade_photo'] = photo


    def close_resource_scene_preview():
        preview = state['save_scene_window']
        if preview is not None:
            try:
                if preview.winfo_exists():
                    preview.destroy()
            except tkinter.TclError:
                pass
        state['save_scene_window'] = None
        state['save_scene_photo'] = None

    def close_save_browser():
        close_resource_scene_preview()
        window = state['save_window']
        if window is not None:
            try:
                if window.winfo_exists():
                    window.destroy()
            except tkinter.TclError:
                pass
        state['save_window'] = None
        state['save_photo'] = None

    def open_save_browser():
        window = state['save_window']
        if window is not None:
            try:
                if window.winfo_exists():
                    window.deiconify()
                    window.lift()
                    return
            except tkinter.TclError:
                pass

        from tkinter import messagebox, ttk
        from pak_reader import Pak
        from save_browser import configured_save_slots
        from save_reader import SavError
        from render_exits import load_exit_markers, overlay_exit_markers
        from scene_render import _appearance_paks, load_scene, render
        from ui_panel import render_save_load_preview

        try:
            slots = configured_save_slots()
        except (OSError, SavError) as exc:
            messagebox.showerror('Save slot browser', str(exc), parent=root)
            return
        scene_scripts = scripts_pak
        scene_persons = persons_pak
        if scene_scripts is None or scene_persons is None:
            default_scripts, default_persons = _appearance_paks()
            if scene_scripts is None:
                scene_scripts = default_scripts
            if scene_persons is None:
                scene_persons = default_persons
        resources = Pak(os.path.join(pak_data_dir(), 'engineres.pak'))
        panel = render_save_load_preview(scene_scripts, resources, scale=2)

        window = tkinter.Toplevel(root)
        window.title('Save slot browser — READ_ONLY / PORT_ONLY')
        disclaimer = (
            'READ_ONLY / PORT_ONLY: reads configured authoritative slot files. '
            'Shows verified BT_SCRN tags, BT_PNAME names, the saved area key '
            'and the stored cp1251 user name and caption from BT_INFO. Packaged-scene '
            'preview is separate from loading. In '
            'non-RL_5 viewer mode, a slot with an exact matching BT_PNAME and '
            'levels.pak resource can enter the active PORT_ONLY debug mover '
            'only after you supply source-pixel start coordinates. This does '
            'not restore actor identity, position, or world state. Only the '
            'selected BT_HERO wallet and worn equipment are read-only '
            'previews; native save writing is not implemented.')

        tkinter.Label(
            window, text=disclaimer, justify='left',
            wraplength=1000).pack(anchor='w', padx=8, pady=(8, 2))

        body = tkinter.Frame(window)
        body.pack(padx=8, pady=8)
        photo = ImageTk.PhotoImage(panel, master=window)
        art_label = tkinter.Label(body, image=photo)
        art_label.image = photo
        art_label.pack(side='left', anchor='n')

        detail = tkinter.Frame(body)
        detail.pack(side='left', padx=(10, 0), anchor='n')
        table = ttk.Treeview(
            detail, columns=('world', 'records', 'name', 'caption',
                             'row_tag', 'saved_time'),
            show='tree headings', height=9)
        table.heading('#0', text='Slot file')
        table.heading('world', text='World record')
        table.heading('records', text='BT_PNAME count')
        table.heading('name', text='Stored name')
        table.heading('caption', text='Stored caption')
        table.heading('row_tag', text='Row tag')
        table.heading('saved_time', text='Stored time')
        table.column('#0', width=115, stretch=False)
        table.column('world', width=120, stretch=False)
        table.column('records', width=125, stretch=False)
        table.column('name', width=110, stretch=False)
        table.column('caption', width=220, stretch=False)
        table.column('row_tag', width=90, stretch=False)
        table.column('saved_time', width=150, stretch=False)
        table_scroll = tkinter.Scrollbar(
            detail, orient='vertical', command=table.yview)
        table.configure(yscrollcommand=table_scroll.set)
        table.pack(side='left', fill='y')
        table_scroll.pack(side='left', fill='y')

        names_label = tkinter.Label(
            detail, text='Select a slot to list its BT_PNAME record names.',
            justify='left', anchor='w', wraplength=370)
        names_label.pack(anchor='w', padx=(8, 0), pady=(8, 2))
        scene_status_label = tkinter.Label(
            detail, text='', justify='left', anchor='w', wraplength=370)
        scene_status_label.pack(anchor='w', padx=(8, 0), pady=(2, 2))
        preview_button = tkinter.Button(
            detail, text='Preview packaged scene (PORT_ONLY)',
            command=lambda: preview_resource_scene(), state='disabled')
        preview_button.pack(anchor='w', padx=(8, 0), pady=(0, 4))
        wallet_button = tkinter.Button(
            detail, text='Preview wallet and worn equipment (BT_HERO only)',
            command=lambda: load_selected_wallet(), state='disabled')
        wallet_button.pack(anchor='w', padx=(8, 0), pady=(0, 4))
        tkinter.Label(
            detail,
            text=('PORT_ONLY start (source pixels x,y; required, no default). '
                  'No saved actor position or identity is restored.'),
            justify='left', anchor='w', wraplength=370).pack(
                anchor='w', padx=(8, 0), pady=(4, 2))
        start_frame = tkinter.Frame(detail)
        start_frame.pack(anchor='w', padx=(8, 0), pady=(0, 3))
        tkinter.Label(start_frame, text='x').pack(side='left')
        start_x_entry = tkinter.Entry(start_frame, width=9)
        start_x_entry.pack(side='left', padx=(3, 8))
        tkinter.Label(start_frame, text='y').pack(side='left')
        start_y_entry = tkinter.Entry(start_frame, width=9)
        start_y_entry.pack(side='left', padx=(3, 0))
        port_start_button = tkinter.Button(
            detail, text='Load area into PORT_ONLY mover',
            command=lambda: load_selected_saved_area(), state='disabled')
        port_start_button.pack(anchor='w', padx=(8, 0), pady=(0, 4))
        names_text = tkinter.Text(detail, width=38, height=14, wrap='none')
        names_scroll = tkinter.Scrollbar(
            detail, orient='vertical', command=names_text.yview)
        names_text.configure(yscrollcommand=names_scroll.set)
        names_text.pack(side='left', fill='y', padx=(8, 0))
        names_scroll.pack(side='left', fill='y')
        names_text.configure(state='disabled')

        by_file = {slot.file_name: slot for slot in slots}

        def load_selected_wallet():
            selected = table.selection()
            if not selected or state['walking']:
                return
            from automation.host_paths import resolve_host_path
            from save_reader import SavError

            slot = by_file[selected[0]]
            path = (resolve_host_path(
                'authoritative_zlato2', must_exist=True) / 'Saves'
                / slot.file_name)
            try:
                parsed = read_save_state(path)
            except (OSError, SavError) as exc:
                scene_status_label.configure(
                    text='Saved root/inventory preview failed: %s' % exc)
                return
            close_saved_owner_items()
            close_try_on('save changed')
            state.update(parsed)
            state['saved_wallet_slot'] = slot.file_name
            state['cast_index'] = 0
            state.pop('demo_cast_effects', None)
            state.pop('demo_cast_effect_sources', None)
            state.pop('demo_cast_effect_totals', None)
            state.pop('combined_effect_totals', None)
            sync_cast_selector()
            if (state.get('skirmish_training')
                    or state.get('skirmish_training_snapshot')):
                # A different save arrived: the training's snapshot belongs
                # to the old one and is discarded, never restored over it.
                _skirmish_ui().discard('Save loaded: training discarded')
            else:
                state['skirmish'] = None
            saved_owner_items_button.configure(state='normal')
            close_save_browser()
            if state['inventory_visible']:
                inventory_status_label.configure(text=inventory_caption())
                refresh()
            elif movement is None:
                toggle_inventory()
            else:
                # The movement Viewer has no live-owner inventory surface:
                # the replaced saved records are read from the HUD
                # (READ_ONLY) instead of opening the fitted l1_3 panel.
                refresh()

        def preview_resource_scene():
            selected = table.selection()
            if not selected or levels_pak is None:
                return
            slot = by_file[selected[0]]
            area_key = slot.saved_area_key
            resource_key = 'levels\\lvl\\' + area_key.lower() + '.lvl'
            if resource_key not in levels_pak:
                return

            close_resource_scene_preview()
            preview_scene = load_scene(
                levels_pak, area_key.lower(), levels_pak,
                scripts_pak=scene_scripts, persons_pak=scene_persons)
            scale = max(
                1, (preview_scene.width + 999) // 1000,
                (preview_scene.height + 749) // 750)
            rendered_path = os.path.join(
                output_dir, 'save-scene-preview.png')
            render(preview_scene, rendered_path, scale=scale)
            preview_image = Image.open(rendered_path).convert('RGB')
            dots, statics = load_exit_markers(levels_pak, area_key.lower())
            exit_rows = tuple((name, x, y) for name, x, y, kind in dots
                              if kind == 'exit')
            overlay_exit_markers(preview_image, dots, statics, scale=scale)
            preview_image.save(rendered_path)

            preview_window = tkinter.Toplevel(window)
            preview_window.title(
                'Packaged scene preview + coordinates — PORT_ONLY')
            tkinter.Label(
                preview_window,
                text=('PORT_ONLY: packaged resource scene for saved area key '
                      '%s only; green TDSC transition-resource candidates, '
                      'red other TDSC triggers, blue SDSc statics. Markers '
                      'project stored source-pixel coordinates onto this '
                      'scaled preview; not saved position, walkability, or a '
                      'verified travel handoff.' % area_key),
                justify='left', wraplength=1000).pack(
                    anchor='w', padx=8, pady=(8, 4))
            photo = ImageTk.PhotoImage(preview_image, master=preview_window)
            preview_body = tkinter.Frame(preview_window)
            preview_body.pack(padx=8, pady=(0, 4))
            image_label = tkinter.Label(preview_body, image=photo)
            image_label.image = photo
            image_label.pack(side='left', anchor='n')

            candidate_panel = tkinter.Frame(preview_body)
            candidate_panel.pack(
                side='left', fill='y', padx=(10, 0), anchor='n')
            tkinter.Label(
                candidate_panel,
                text=('TDSC transition-resource candidates\n'
                      'Raw resource names; stored source pixels (x,y); '
                      'no route claim.'),
                justify='left', anchor='w', wraplength=350).pack(
                    anchor='w', pady=(0, 4))
            candidate_text = tkinter.Text(
                candidate_panel, width=46,
                height=max(6, min(18, len(exit_rows) * 2)),
                wrap='word')
            candidate_scroll = tkinter.Scrollbar(
                candidate_panel, orient='vertical',
                command=candidate_text.yview)
            candidate_text.configure(
                yscrollcommand=candidate_scroll.set, state='normal')
            candidate_text.insert(
                '1.0', '\n'.join(
                    '%s  (%d, %d)' % row for row in exit_rows)
                or 'No TDSC transition-resource candidates.')
            candidate_text.configure(state='disabled')
            candidate_text.pack(side='left', fill='y')
            candidate_scroll.pack(side='left', fill='y')
            tkinter.Button(
                preview_window, text='Close scene preview',
                command=close_resource_scene_preview).pack(pady=(4, 8))
            preview_window.protocol(
                'WM_DELETE_WINDOW', close_resource_scene_preview)
            state['save_scene_window'] = preview_window
            state['save_scene_photo'] = photo

        def load_selected_saved_area():
            nonlocal scene, player, viewport_size, sef_inventory_records
            nonlocal static_hud_layer
            selected = table.selection()
            if not selected or state['walking'] or state['done']:
                return
            if movement is not None or port_only_mode:
                scene_status_label.configure(
                    text=('Active movement contract is unavailable for this '
                          'viewer mode; no scene or actor state changed.'))
                return
            if not presentation.closed:
                scene_status_label.configure(
                    text='Close the active dialogue before loading a saved area.')
                return

            slot = by_file[selected[0]]
            try:
                start = (int(start_x_entry.get().strip()),
                         int(start_y_entry.get().strip()))
                destination, port_player = load_saved_scene_for_port(
                    slot, levels_pak, start,
                    scripts_pak=scene_scripts, persons_pak=scene_persons)
            except (KeyError, TypeError, ValueError, OSError) as exc:
                scene_status_label.configure(
                    text='PORT_ONLY saved-area load rejected: %s' % exc)
                return

            scene = destination
            player = port_player
            sef_inventory_records = [
                person for person in scene.persons if person.get('scr_inv')
            ]
            state['scene_changed'] = True
            hide_kotar_dismiss_control()
            state['current_person_owner'] = None
            disable_quest_session()
            state['port_only_active'] = False
            state['port_only_speaker'] = None
            state['travel_status'] = (
                'PORT_ONLY: selected %s / %s and user-chosen source-pixel '
                'start (%d,%d). Only the generic debug mover was created; '
                'saved actor identity/position, BT_ENTS, inventory, quests, '
                'and the native load path were not restored.'
                % (slot.file_name, slot.saved_area_key, start[0], start[1]))

            close_saved_owner_items()
            close_trade_preview()
            close_global_map_preview()
            close_spell_effect_preview()
            close_save_browser()
            state['saved_wallet'] = None
            state['saved_wallet_slot'] = None
            state['saved_worn'] = ()
            state['saved_hero_root_state'] = None
            state['saved_cast'] = None
            saved_owner_items_button.configure(state='disabled')
            if state['inventory_visible']:
                state['inventory_visible'] = False
                inventory_status_label.pack_forget()
            inventory_button.configure(
                text='Inventory not restored from saved scene', state='disabled')
            if travel_button is not None:
                travel_button.configure(
                    text='Travel route belongs to prior scene; disabled',
                    state='disabled')
            if travel_notice_label is not None:
                travel_notice_label.configure(
                    text=('Travel handoff is unsupported for this loaded save '
                          'scene. The L1_2 transition control belongs to the '
                          'prior scene and is disabled.'))
            if kotar_button is not None:
                kotar_button.configure(
                    text='Admitted dialogue belongs to prior scene; disabled',
                    state='disabled')
            if dialogue_choice_frame is not None:
                dialogue_choice_frame.pack_forget()
            clear_dialogue_choice_buttons()
            if deferred_command_label is not None:
                deferred_command_label.pack_forget()
            if audio_status_label is not None:
                audio_status_label.pack_forget()
            if dialogue_notice_label is not None:
                dialogue_notice_label.pack_forget()
            if kotar_notice_label is not None:
                kotar_notice_label.pack_forget()
            static_hud_layer = None
            if static_hud_notice is not None:
                static_hud_notice.configure(
                    text='Saved-scene HUD/game state is not restored.')
            viewport_size = (scene.width // scale, scene.height // scale)
            _crop_width, _crop_height, max_x, max_y = viewport_geometry(
                viewport_size)
            viewport['offset'] = (max_x // 2, max_y // 2)
            viewport_status_label.configure(text=state['travel_status'])
            root.title(
                'zlato2re port viewer — %s '
                '[PORT_ONLY USER START; NO SAVE RESTORE]' % scene.name)
            refresh()

        for slot in slots:
            time_text = '%04d-%02d-%02d %02d:%02d' % (
                slot.saved_time[0], slot.saved_time[1], slot.saved_time[2],
                slot.saved_time[3], slot.saved_time[4])
            table.insert(
                '', 'end', iid=slot.file_name, text=slot.file_name,
                values=(slot.world_tag, len(slot.level_record_names),
                        slot.user_name, slot.caption, slot.row_tag,
                        time_text))

        def show_slot_names(_event=None):
            selected = table.selection()
            if not selected:
                return
            close_resource_scene_preview()
            slot = by_file[selected[0]]
            wallet_button.configure(state='normal')
            names_label.configure(
                text='%s: %s world record; %d BT_PNAME records; '
                'stored name %r; caption %r; row tag %r; stored time %r' %
                (slot.file_name, slot.world_tag,
                 len(slot.level_record_names), slot.user_name,
                 slot.caption, slot.row_tag, slot.saved_time))
            names_text.configure(state='normal')
            names_text.delete('1.0', 'end')
            names_text.insert(
                '1.0', '\n'.join(slot.level_record_names))
            names_text.configure(state='disabled')

            area_key = slot.saved_area_key
            exact_record = area_key in slot.level_record_names
            safe_key = (
                isinstance(area_key, str) and area_key.isascii()
                and area_key and all(
                    char.isalnum() or char == '_' for char in area_key))
            resource_key = (
                'levels\\lvl\\' + area_key.lower() + '.lvl'
                if safe_key else None)
            resource_exists = (
                levels_pak is not None and resource_key is not None
                and resource_key in levels_pak.by_name)
            can_load = (
                resource_exists and exact_record
                and movement is None and not port_only_mode)
            port_start_button.configure(
                state='normal' if can_load else 'disabled')
            if levels_pak is None:
                scene_status_label.configure(
                    text=('Saved area key (BT_INFO): %s; level resources '
                          'unavailable.' % area_key))
                preview_button.configure(state='disabled')
            elif not exact_record:
                scene_status_label.configure(
                    text=('Saved area key %r has no exact BT_PNAME record; '
                          'active scene load is disabled.' % area_key))
                preview_button.configure(
                    state='normal' if resource_exists else 'disabled')
            elif not safe_key or not resource_exists:
                scene_status_label.configure(
                    text=('Saved area key %s has no exact safe packaged .lvl; '
                          'no alias or fuzzy scene load is attempted.'
                          % area_key))
                preview_button.configure(
                    state='normal' if resource_exists else 'disabled')
            elif movement is not None or port_only_mode:
                scene_status_label.configure(
                    text=('Saved area key (BT_INFO): %s; packaged-scene '
                          'preview only in this movement mode.' % area_key))
                preview_button.configure(state='normal')
            else:
                scene_status_label.configure(
                    text=('Saved area key (BT_INFO): %s; exact BT_PNAME and '
                          'packaged .lvl match. Enter an explicit PORT_ONLY '
                          'start to load into the active debug mover.'
                          % area_key))
                preview_button.configure(state='normal')

        table.bind('<<TreeviewSelect>>', show_slot_names)
        if slots:
            table.selection_set(slots[0].file_name)
            show_slot_names()
        else:
            names_label.configure(
                text='No numeric slot*.sav files found in configured Saves.')
        tkinter.Button(
            window, text='Close read-only preview',
            command=close_save_browser).pack(pady=(0, 8))
        window.protocol('WM_DELETE_WINDOW', close_save_browser)
        state['save_window'] = window
        state['save_photo'] = photo
    def close_saved_owner_items():
        window = state['saved_owner_items_window']
        if window is not None:
            try:
                if window.winfo_exists():
                    window.destroy()
            except tkinter.TclError:
                pass
        state['saved_owner_items_window'] = None
        state['saved_owner_items_photos'] = []

    def open_saved_owner_items():
        wallet = state['saved_wallet']
        if wallet is None:
            return
        if movement is not None:
            # One guard for both entries of the movement Viewer (map HUD
            # object 1 and this details button): the saved snapshot is a
            # settled-scene, Training-OFF inspection, never live combat.
            refusal = _saved_inventory_refusal(
                state, True, movement.moving or movement.turning)
            if refusal is not None:
                state['skirmish_lmb_hint'].configure(
                    text='Inventory: %s' % refusal)
                return
        existing = state['saved_owner_items_window']
        if existing is not None:
            try:
                if existing.winfo_exists():
                    existing.deiconify()
                    existing.lift()
                    return
            except tkinter.TclError:
                pass

        import io
        from PIL import Image, ImageTk
        from item_catalog import ItemTemplateError, resolve_item_icon
        from pak_reader import Pak
        from sdb_text import walk_sdb_auto
        from save_editor import _PAIRED_CELLS
        pair_by_kind = {spec[0]: pair
                        for pair, spec in _PAIRED_CELLS.items()}
        from hero_card import (_BONUS_FIELDS, _effective_rows,
                               _template_rows, effect_totals)
        worn_mods = state.get('saved_worn_mods') or ()
        hero_sheet = state.get('saved_hero_sheet') or {}
        dropped_refs = set(hero_sheet.get('dropped') or ())
        # the loaded worn set: a record returned to the backpack by the
        # load-time con gate contributes nothing
        gated_mods = tuple(mod for mod in worn_mods
                           if mod[1] not in dropped_refs)
        effect_clock = state.get('saved_effect_clock') or (0.0, 0, 0)
        # ONE native aggregation for the worn set; the same clock inputs the
        # Training UI passes (worn-only rows are not clock-gated, verified
        # by the test comparing both calls on this fixture)
        worn_effect_totals = effect_totals(
            gated_mods, phase=effect_clock[0], level=0, sublevel=0)

        def effect_label(effect):
            return _BONUS_FIELDS.get(effect) or ('effect 0x%02x' % effect)

        data = pak_data_dir()
        items_pak = Pak(os.path.join(data, 'items.pak'))
        worn = state['saved_worn']
        item_names = {}
        name_failure = False
        if worn or wallet.items:
            wanted = {item.item_reference for item in worn}
            wanted |= {item.item_reference for item in wallet.items}
            try:
                texts = sdb_pak if sdb_pak is not None else Pak(
                    os.path.join(data, 'sdb.pak'))
                records, _key = walk_sdb_auto(
                    texts.read(r'sdb\items\lit_names.sdb'))
                for uid, name in records:
                    if uid in wanted:
                        item_names[uid] = (None if uid in item_names
                                           else name.strip() or None)
            except (KeyError, OSError, ValueError):
                name_failure = True

        window = tkinter.Toplevel(root)
        window.title('Saved BT_HERO owner records — %s'
                     % state['saved_wallet_slot'])
        disclaimer = (
            'READ_ONLY saved snapshot: worn equipment (+0x109c) is separate '
            'from the backpack (+0x10). Worn labels are packaged template '
            'names, not native tooltips or assigned body slots. '
            'Backpack icons come from numeric item templates. '
            'No actor or world is restored. When the loaded file is a '
            'working copy under runs/, one measured record transfer '
            '(worn<->backpack) can be written to that copy only.')
        tkinter.Label(
            window, text=disclaimer, justify='left',
            wraplength=760).pack(anchor='w', padx=8, pady=8)

        body = tkinter.Frame(window)
        body.pack(fill='both', expand=True, padx=8, pady=(0, 8))
        text = tkinter.Text(body, width=92, height=18, wrap='none')
        scrollbar = tkinter.Scrollbar(
            body, orient='vertical', command=text.yview)
        text.configure(yscrollcommand=scrollbar.set)
        text.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='left', fill='y')
        text.insert('end', 'Worn equipment — %d saved records\n' % len(worn))
        if not worn:
            text.insert('end', '(none equipped in this save)\n')
        elif name_failure:
            text.insert('end', '(packaged names unavailable)\n')
        selected = {}

        for index, item in enumerate(worn):
            tag = 'worn%d' % index
            selected[tag] = ('worn', index, item, item_names.get(
                item.item_reference), None)
            text.insert(
                'end', '%s  reference=%d  amount=%d\n'
                % (item_names.get(item.item_reference) or '[unnamed template]',
                   item.item_reference, item.amount), tag)
        text.insert('end', '\nBackpack — %d saved records\n' % len(wallet.items))
        icon_cache = {}
        photos = []
        icon_count = 0
        for bag_index, item in enumerate(wallet.items):
            reference = item.item_reference
            if reference not in icon_cache:
                try:
                    icon = resolve_item_icon(items_pak, reference)
                    image = Image.open(
                        io.BytesIO(icon.image_bytes)).convert('RGBA')
                    photo = ImageTk.PhotoImage(image, master=window)
                    icon_cache[reference] = (photo, None)
                    photos.append(photo)
                except (ItemTemplateError, KeyError, OSError, ValueError) as exc:
                    icon_cache[reference] = (None, type(exc).__name__)
            photo, failure = icon_cache[reference]
            if photo is not None:
                text.image_create('end', image=photo)
                icon_count += 1
            else:
                text.insert('end', '[icon unavailable: %s]' % failure)
            tag = 'bag%d' % len([t for t in selected if t.startswith('bag')])
            selected[tag] = ('backpack', bag_index, item,
                             item_names.get(reference),
                             None if photo is not None else failure)
            text.insert(
                'end', '  %s  kind=0x%08x  reference=%d  amount=%d\n'
                % (item_names.get(reference) or '[unnamed template]',
                   item.kind, reference, item.amount), tag)
        if not wallet.items:
            text.insert('end', '(no saved owner-item records)\n')
        text.configure(state='disabled')
        detail_label = tkinter.Label(
            window, text='Select a record line for its packaged detail.',
            anchor='w', justify='left', wraplength=760)
        detail_label.pack(fill='x', padx=8)

        chosen = {}

        def resolved_transfer_path():
            path = state.get('saved_save_path')
            if not path:
                return None, 'no working copy is loaded'
            resolved = os.path.realpath(path)
            runs = os.path.realpath(os.path.join(_REPO, 'runs'))
            if not (resolved == runs
                    or resolved.startswith(runs + os.sep)):
                return None, ('the loaded save is not a working copy '
                              'under runs/')
            return resolved, None

        def transfer_selected_record():
            if not chosen:
                return
            if movement is not None:
                refusal = _saved_inventory_refusal(
                    state, True, movement.moving or movement.turning)
                if refusal is not None:
                    detail_label.configure(text='Transfer: %s' % refusal)
                    return
            path, refusal = resolved_transfer_path()
            if refusal is not None:
                detail_label.configure(text='Transfer: %s' % refusal)
                return
            from pathlib import Path as _Path
            from save_editor import NativeSave
            from save_reader import SavError as SaveError
            from save_reader import load_hero_inventory, load_world
            # replay.save_reader and save_reader can be two module
            # instances; the editor raises the replay one
            from replay.save_reader import SavError as ReplaySaveError
            source = _Path(path)
            data = source.read_bytes()
            section, ordinal, item = (chosen['section'], chosen['index'],
                                      chosen['item'])
            group = 2 if section == 'worn' else 1
            reference = item.item_reference
            try:
                editor = NativeSave(data)
                editor.move_item(group, ordinal, reference)
                rebuilt = editor.rebuild()
                if editor.rebuild() != rebuilt:
                    raise SavError(
                        'two rebuilds of the edited world differ')
                world = load_world(rebuilt)[1]
                wallet2, worn2 = load_hero_inventory(world)
                if group == 2:
                    expected = (
                        len(worn2) == len(state['saved_worn']) - 1
                        and len(wallet2.items)
                        == len(state['saved_wallet'].items) + 1
                        and reference in [row.item_reference
                                          for row in wallet2.items])
                else:
                    expected = (
                        len(worn2) == len(state['saved_worn']) + 1
                        and len(wallet2.items)
                        == len(state['saved_wallet'].items) - 1
                        and reference in [row.item_reference
                                          for row in worn2])
                if not expected:
                    raise SaveError(
                        'reread split does not match the transfer')
            except (SaveError, ReplaySaveError) as exc:
                detail_label.configure(text='Transfer refused: %s' % exc)
                return
            temp = source.with_name(source.name + '.tmp')
            temp.write_bytes(rebuilt)
            os.replace(temp, source)
            state.update(read_save_state(source))
            close_saved_owner_items()
            open_saved_owner_items()

        def show_selected_record(event):
            index = text.index('@%d,%d' % (event.x, event.y))
            for tag in text.tag_names(index):
                entry = selected.get(tag)
                if entry is None:
                    continue
                section, ordinal, item, name, icon_failure = entry
                pair = pair_by_kind.get(item.kind) if section == 'worn' else None
                chosen.update(section=section, index=ordinal, item=item,
                              pair=pair)
                mods = ''
                if section == 'worn' and ordinal < len(worn_mods):
                    if item.item_reference in dropped_refs:
                        mods = ' | effect rows excluded at load: constitution gate'
                    else:
                        rows = list(_effective_rows([worn_mods[ordinal]],
                                                    _template_rows))
                        mods = ' | mods: %s' % ('; '.join(
                            '%d %s %+d' % (effect, effect_label(effect),
                                           amount)
                            for effect, amount in rows) or 'none')
                paired = ''
                if pair is not None:
                    _kind, left, right = _PAIRED_CELLS[pair]
                    side = ' '.join(
                        label for label, bit in (('left', left),
                                                 ('right', right))
                        if item.flags & bit) or 'no side flag'
                    paired = ' | paired cell: %s %s' % (pair, side)
                detail_label.configure(
                    text=('%s: %s | reference=%d | amount=%d | kind=0x%08x'
                          '%s%s%s')
                    % (section, name or '[unnamed template]',
                       item.item_reference, item.amount, item.kind,
                       '' if icon_failure is None else
                       ' | icon unavailable: %s' % icon_failure, paired,
                       mods))
                _path, path_refusal = resolved_transfer_path()
                transfer_button.configure(
                    state='normal' if path_refusal is None else 'disabled',
                    text=('Move this record to %s'
                          % ('the backpack' if section == 'worn'
                             else 'the worn group')))
                swap_button.configure(
                    state=('normal' if pair is not None
                           and path_refusal is None else 'disabled'),
                    text=('Swap %s sides' % pair if pair is not None
                          else 'Select a worn accessory first'))
                return
            chosen.clear()
            swap_button.configure(state='disabled',
                                  text='Select a worn accessory first')
            transfer_button.configure(
                state='disabled', text='Select a record line first')
            detail_label.configure(
                text='Select a record line for its packaged detail.')
        text.bind('<Button-1>', show_selected_record)
        transfer_button = tkinter.Button(
            window, text='Select a record line first',
            command=transfer_selected_record, state='disabled')
        transfer_button.pack(pady=(4, 0))

        def swap_selected_pair():
            if not chosen or chosen.get('pair') is None:
                return
            if movement is not None:
                refusal = _saved_inventory_refusal(
                    state, True, movement.moving or movement.turning)
                if refusal is not None:
                    detail_label.configure(text='Swap: %s' % refusal)
                    return
            path, refusal = resolved_transfer_path()
            if refusal is not None:
                detail_label.configure(text='Swap: %s' % refusal)
                return
            from pathlib import Path as _Path
            from save_editor import NativeSave
            from save_reader import SavError as SaveError
            from save_reader import load_hero_inventory, load_world
            from replay.save_reader import SavError as ReplaySaveError
            pair = chosen['pair']
            source = _Path(path)
            data = source.read_bytes()
            try:
                editor = NativeSave(data)
                editor.swap_worn_pair(pair)
                rebuilt = editor.rebuild()
                if editor.rebuild() != rebuilt:
                    raise SaveError(
                        'two rebuilds of the edited world differ')
                world = load_world(rebuilt)[1]
                _wallet2, worn2 = load_hero_inventory(world)
                kind, left, right = _PAIRED_CELLS[pair]
                mask = left | right
                before = [(row.item_reference, row.flags)
                          for row in state['saved_worn']]
                after = [(row.item_reference, row.flags)
                         for row in worn2]
                old_sides = [flags & mask for ref, flags in before
                             if flags & mask]
                new_sides = [flags & mask for ref, flags in after
                             if flags & mask]
                if ([ref for ref, _flags in after]
                        != [ref for ref, _flags in before]
                        or sorted(new_sides) != sorted(old_sides)
                        or new_sides == old_sides):
                    raise SaveError(
                        'reread paired-cell check failed')
            except (SaveError, ReplaySaveError) as exc:
                detail_label.configure(text='Swap refused: %s' % exc)
                return
            temp = source.with_name(source.name + '.tmp')
            temp.write_bytes(rebuilt)
            os.replace(temp, source)
            state.update(read_save_state(source))
            close_saved_owner_items()
            open_saved_owner_items()

        swap_button = tkinter.Button(
            window, text='Select a worn accessory first',
            command=swap_selected_pair, state='disabled')
        swap_button.pack(pady=(4, 0))
        tkinter.Label(
            window, text='%d worn; %d backpack records; %d backpack icons.'
            % (len(worn), len(wallet.items), icon_count), anchor='w').pack(
                fill='x', padx=8, pady=(0, 4))
        tkinter.Label(
            window,
            text=('worn effect totals (one native aggregation): %s%s'
                  % ('; '.join(
                      '%d %s %d' % (effect, effect_label(effect), amount)
                      for effect, amount
                      in sorted(worn_effect_totals.items()))
                     or 'none',
                     (' | gated records excluded: %d'
                      % len(dropped_refs)) if dropped_refs else '')),
            anchor='w', justify='left', wraplength=760).pack(
                fill='x', padx=8, pady=(0, 4))
        tkinter.Label(
            window,
            text=('loaded hero sheet (one card read): '
                  'LIFE %s ENERGY %s AP %s cur %s AC %s capacity %s | '
                  'immunities %s | bonuses %s'
                  % (hero_sheet.get('life_max'),
                     hero_sheet.get('energy_max'),
                     hero_sheet.get('action_points_max'),
                     hero_sheet.get('action_points'),
                     hero_sheet.get('armor_class'),
                     hero_sheet.get('capacity_max'),
                     ' '.join('%s %s' % (key, value) for key, value in
                              sorted((hero_sheet.get('immunities')
                                      or {}).items())),
                     ' '.join('%s %s' % (key, value) for key, value in
                              sorted((hero_sheet.get('bonuses')
                                      or {}).items())))),
            anchor='w', justify='left', wraplength=760).pack(
                fill='x', padx=8, pady=(0, 4))
        tkinter.Button(
            window, text='Close saved owner-item view',
            command=close_saved_owner_items).pack(pady=(0, 8))
        window.protocol('WM_DELETE_WINDOW', close_saved_owner_items)
        state['saved_owner_items_window'] = window
        state['saved_owner_items_photos'] = photos

    def close_global_map_preview():
        window = state['global_map_window']
        if window is not None:
            try:
                if window.winfo_exists():
                    window.destroy()
            except tkinter.TclError:
                pass
        state['global_map_window'] = None
        state['global_map_photo'] = None

    def open_global_map_preview():
        window = state['global_map_window']
        if window is not None:
            try:
                if window.winfo_exists():
                    window.deiconify()
                    window.lift()
                    return
            except tkinter.TclError:
                pass

        from global_map import render_static_global_map
        from pak_reader import Pak

        data = pak_data_dir()
        try:
            image = render_static_global_map(
                Pak(os.path.join(data, 'scripts.pak')),
                Pak(os.path.join(data, 'engineres.pak')), scale=2,
                sdb_pak=Pak(os.path.join(data, 'sdb.pak')))
        except ValueError as exc:
            from tkinter import messagebox
            messagebox.showerror(
                'Global map preview — named refusal', str(exc), parent=root)
            return
        window = tkinter.Toplevel(root)
        window.title('Global map preview — PORT_ONLY')
        photo = ImageTk.PhotoImage(image, master=window)
        image_label = tkinter.Label(window, image=photo)
        image_label.image = photo
        image_label.pack()
        notice = (
            'PORT_ONLY/UNKNOWN: static art and source pin/region coordinates '
            'only. Displayed names use the exact packaged '
            'region_names.scr / sdb\\user_interface.sdb crosswalk; native '
            'map-renderer lookup is not established. Label font/layout and '
            'exact-magenta transparency are viewer choices. No current '
            'location, selection, route, or area-transfer behavior is '
            'implemented.')
        tkinter.Label(window, text=notice, wraplength=image.width).pack(
            padx=8, pady=6)
        tkinter.Button(
            window, text='Close map preview',
            command=close_global_map_preview).pack(pady=(0, 8))
        window.protocol('WM_DELETE_WINDOW', close_global_map_preview)
        state['global_map_window'] = window
        state['global_map_photo'] = photo
        window.deiconify()
        window.lift()

    def close_spell_effect_preview():
        window = state['spell_window']
        if window is not None:
            try:
                if window.winfo_exists():
                    window.destroy()
            except tkinter.TclError:
                pass
        state['spell_window'] = None
        state['spell_photo'] = None
        state['spell_frames'] = None

    def open_spell_effect_preview():
        window = state['spell_window']
        if window is not None:
            try:
                if window.winfo_exists():
                    window.deiconify()
                    window.lift()
                    return
            except tkinter.TclError:
                pass

        from pak_reader import Pak
        from spell_fx import spell_frames

        magic = Pak(os.path.join(pak_data_dir(), 'magic.pak'))
        frames = spell_frames(
            magic,
            'magic\\bitmap\\dark\\boilingblood_dark\\blood.csx',
            'magic\\bitmap\\dark\\boilingblood_dark\\front_blood.csx')
        if frames is None:
            raise RuntimeError('BoilingBlood spell frames are missing')

        window = tkinter.Toplevel(root)
        window.title('BoilingBlood effect frame preview — PORT_ONLY')
        state['spell_window'] = window
        state['spell_frames'] = frames
        notice = (
            'PORT_ONLY: layered BoilingBlood resource frames only. Select a '
            'frame manually; native frame timing, casting, target, damage, '
            'and world-state changes are not implemented.')
        tkinter.Label(window, text=notice, wraplength=480).pack(
            padx=8, pady=6)
        try:
            from magic_entries import load_magic_entries
            entry = load_magic_entries().get('dark_boiling_blood')
            if entry is not None:
                sp = entry['specials'][0] if entry['specials'] else {}
                tkinter.Label(window, text=(
                    'magic.scr entry (parsed): school=%s base_EP=%s k_EP=%s '
                    'base_AP=%s k_AP=%s special=%s base=%s k=%s flags=%s'
                    % (entry['school'], entry['base_ep'], entry['k_ep'],
                       entry['base_ap'], entry['k_ap'],
                       sp.get('idspec', '-'), sp.get('base_value', '-'),
                       sp.get('k_value', '-'), sp.get('flags', '-'))
                ), wraplength=480).pack(padx=8, pady=2)
        except Exception:
            pass
        image_label = tkinter.Label(window)
        image_label.pack()
        frame_status = tkinter.Label(window)
        frame_status.pack(pady=3)

        def show_frame(value):
            index = max(0, min(len(frames) - 1, int(float(value))))
            image = frames[index].resize(
                (400, 400), Image.Resampling.NEAREST)
            photo = ImageTk.PhotoImage(image, master=window)
            image_label.configure(image=photo)
            image_label.image = photo
            state['spell_photo'] = photo
            frame_status.configure(
                text=f'Manually selected frame {index} / {len(frames) - 1}')

        frame_index = tkinter.IntVar(master=window, value=8)
        tkinter.Scale(
            window, from_=0, to=len(frames) - 1, resolution=1,
            orient='horizontal', length=400, variable=frame_index,
            command=show_frame).pack()
        show_frame(frame_index.get())
        tkinter.Button(
            window, text='Close spell-effect preview',
            command=close_spell_effect_preview).pack(pady=(3, 8))
        window.protocol('WM_DELETE_WINDOW', close_spell_effect_preview)

    def compose_l13_movement_view():
        from PIL import ImageDraw
        from l13_movement import PROVEN_CELLS as _L13_PROVEN_CELLS
        img = compose(scene, player, sprite, scale,
                      viewport_offset=viewport['offset'])
        draw = ImageDraw.Draw(img)
        div = scale or 1
        for column, row in _L13_PROVEN_CELLS:
            x, y = column * 12 // div, row * 9 // div
            draw.rectangle((x, y, x + 11 // div, y + 8 // div),
                           outline=(54, 136, 106))
        wx, wy = l13_movement.controlled.world_position
        x, y = wx // div, wy // div
        draw.ellipse((x - 4, y - 4, x + 4, y + 4), outline=(255, 220, 0),
                     width=2)
        if l13_movement.destination is not None:
            dx, dy = (l13_movement.destination[0] * 12 + 6) // div, (
                l13_movement.destination[1] * 9 + 4) // div
            draw.line((dx - 4, dy, dx + 4, dy), fill=(255, 220, 0))
            draw.line((dx, dy - 4, dx, dy + 4), fill=(255, 220, 0))
        return img

    def training_wear_frame_for_state():
        """The wear frame while Training is active, else None.

        With the stance cycle available the drawn frame is the current
        column of the phase; otherwise the verified static r1c1 pose is
        kept with the cycle's reason in the details. Only the DRAWN frame
        is substituted: the locomotion producer keeps running, so its
        state, timers and RNG are untouched, and the player is still
        composed once (no second hero over Siger). The assembled pose is
        the base descriptor rectangle, so the existing feet anchor
        (bottom centre) stays the explicit PORT_ONLY support convention -
        the original frame's exact support is not established. A refusal
        keeps the previous appearance and only adds a reason to the
        details; it never blocks the training.
        """
        from training_wear import training_wear_presentation
        active = bool(state.get('skirmish_training'))
        cycle_reason = None
        walk = state.get('walk_command') if movement is not None else None
        if (training_walk_phase is not None and active and walk is not None
                and movement.moving and not movement.turning):
            # Stepped training walk: the drawn frame is the walk column of
            # the executor's own processed ticks. The stance below keeps its
            # phase on the same clock and is shown again the moment the
            # mover stops (immediately, no transition state).
            training_walk_phase.activate(
                state.get('saved_save_sha256'), state.get('saved_worn'),
                movement.heading)
            training_walk_phase.update(walk.get('walk_ticks'), True,
                                       movement.heading)
            if training_walk_phase.frame() is not None:
                state['training_wear_detail'] = training_walk_phase.detail
                return training_walk_phase
        def hero_reaction_presentation():
            """The active PORT_ONLY hero reaction over the stance, or None.

            The record is the turn's own reaction, created once at the
            packet publication. The stance orientation is frozen on first
            sight (the last valid direction; the hero is never turned
            toward the attacker) and the column comes from the record's
            own 800 ms clock. Any refusal keeps the ordinary presentation,
            adds its reason to the details and never blocks the training.
            The stance clock keeps running underneath: only the drawn
            frame is replaced, and a stale record after OFF, death or a
            discard is never returned.
            """
            turn = state.get('npc_turn') or {}
            reaction = turn.get('hero_reaction')
            if (reaction is None or turn.get('cancelled')
                    or not state.get('training_hero_reactions')):
                return None
            heading = reaction.get('heading')
            if heading is None:
                heading = training_stance.heading if training_stance else None
                if heading is None:
                    state['training_wear_detail'] = (
                        'hero reaction %s refused: no valid stance '
                        'orientation to freeze' % reaction['action'])
                    return None
                reaction['heading'] = heading
            from training_wear import StaticFrame, reaction_frame, wear_pak
            from wear_static import WearStaticError
            try:
                frame, anchor = reaction_frame(
                    wear_pak(), reaction['action'], heading,
                    reaction.get('column') or 0, state.get('saved_worn'))
            except WearStaticError as exc:
                state['training_wear_detail'] = (
                    'hero reaction %s refused: %s'
                    % (reaction['action'], exc))
                return None
            return StaticFrame(frame, anchor=anchor)

        def hero_attack_presentation():
            """The active PORT_ONLY hero counter-attack frame, or None.

            One already executed attempt, presented as the ss_attack row of
            the frozen hero->Ilon direction: the row from the five-row
            attack model, mirrored whole, and the column from the record's
            own 85 ms clock. The heading is never changed and the stance
            row is never used as the shot direction. A resource refusal
            keeps the ordinary display with its reason in the details and
            never extends the presentation.
            """
            record = state.get('hero_attack')
            if record is None or not state.get('training_hero_attacks'):
                return None
            if record.get('column') is None:
                # the hero's 12 columns are over; the target's death keeps
                # its own index on the same clock
                return None
            from training_wear import StaticFrame, attack_frame
            from wear_static import WearStaticError
            try:
                frame, anchor = attack_frame(
                    state.get('saved_save_sha256'), state.get('saved_worn'),
                    record['row'], record['mirrored'],
                    record.get('column') or 0)
            except WearStaticError as exc:
                # the refusal reason is kept in the details even when the
                # stance is shown underneath it
                return 'hero attack presentation refused: %s' % exc
            state['training_wear_detail'] = (
                'Hero counter-attack (PORT_ONLY): ss_attack r%dc%d %s, '
                'vector %s, support %s, 85 ms per column'
                % (record['row'], record.get('column') or 0,
                   'mirrored' if record['mirrored'] else 'straight',
                   tuple(record['vector']), tuple(anchor)))
            return StaticFrame(frame, anchor=anchor)

        if training_stance is not None and active:
            training_stance.activate(state.get('saved_save_sha256'),
                                     state.get('saved_worn'),
                                     movement.heading if movement is not None
                                     else None)
            if training_walk_phase is not None:
                # Warm the walk directions while the training is idle: the
                # cold decode (2.6 s for all cells) belongs to the ON
                # switch, never to the first visible walk frame. Cached
                # afterwards (15 us warm).
                training_walk_phase.activate(
                    state.get('saved_save_sha256'), state.get('saved_worn'),
                    movement.heading if movement is not None else None)
            training_stance.update(
                movement.tick_clock if movement is not None else None, True,
                movement.heading if movement is not None else None)
            attack_reason = None
            attack = hero_attack_presentation()
            if isinstance(attack, str):
                # the refusal keeps the ordinary display and its reason
                attack_reason = attack
                attack = None
            elif attack is not None:
                return attack
            reaction = hero_reaction_presentation()
            if reaction is not None:
                return reaction
            if training_stance.frame() is not None:
                detail = training_stance.detail
                state['training_wear_detail'] = (
                    '%s; %s' % (attack_reason, detail)
                    if attack_reason else detail)
                return training_stance
            cycle_reason = training_stance.detail
        elif training_stance is not None:
            # OFF (or death): the phase is dropped here, on the refresh the
            # toggle itself runs, not only on the next movement tick.
            training_stance.update(None, False)
        frame, detail = training_wear_presentation(
            training_wear, active,
            state.get('saved_save_sha256'), state.get('saved_worn'))
        if cycle_reason and detail:
            detail = '%s; %s' % (detail, cycle_reason)
        state['training_wear_detail'] = detail
        return frame

    def compose_world_view(masks=None):
        if movement is not None:
            sk = state.get('skirmish')
            bodies, body_refusals = skirmish_participant_bodies(
                state, sk, persons_pak, scripts_pak,
                pad_support=state['training_npc_walk'])
            state['participant_body_refusals'] = body_refusals
            # A participant with a resolved body is drawn as that body, so
            # its marker is omitted - no actor is drawn twice.
            markers = [marker for marker in skirmish_markers(sk)
                       if marker['actor'] not in bodies]
            if state['zemfira_target'] and sk is None:
                # The companion-target marker belongs to the dialogue view:
                # while a battle is displayed, its participants own the map
                # (one marker per actor, no doubled labels).
                markers.insert(0, state['zemfira_target'])
            presentation = training_wear_frame_for_state() \
                or entity_presentation
            target_actor = (lmb_attack_target()
                            if lmb_attack_enabled() else None)
            return compose_movement_view(
                scene, movement, sprite, scale,
                presentation=presentation,
                target_markers=tuple(markers),
                participant_bodies=tuple(bodies.values()),
                debug=state['debug_layer'],
                visibility_sink=masks if target_actor else None,
                visibility_target=target_actor,
                cover_bodies=training_route_preview)
        if l13_movement is not None:
            return compose_l13_movement_view()
        return compose(scene, player, sprite, scale,
                       viewport_offset=viewport['offset'])

    def clear_dialogue_choice_buttons():
        state['dialogue_callback_epoch'] += 1
        for button in state['dialogue_choice_buttons']:
            button.destroy()
        state['dialogue_choice_buttons'] = []
        dialogue_choice_button_metadata.clear()
        if dialogue_choice_frame is not None:
            dialogue_choice_frame.pack_forget()

    def dispatch_dialogue_choice(selected_key, callback_epoch):
        if callback_epoch != state['dialogue_callback_epoch']:
            return
        if state['dialogue_index'] == 'zemfira_initial':
            select_calculated_zemfira_choice(selected_key)
        else:
            select_calculated_choice(selected_key, callback_epoch)

    def show_dialogue_choice_buttons(page):
        clear_dialogue_choice_buttons()
        if dialogue_choice_frame is None:
            return
        selectable = set(page.get('selectable_keys', ()))
        calculated_only = set(page.get('calculated_only_selectable_keys', ()))
        line_by_key = dict(zip(page.get('display_keys', ())[1:],
                               page.get('lines', ())[1:]))
        callback_epoch = state['dialogue_callback_epoch']
        for row, key in enumerate(page.get('display_keys', ())[1:], start=1):
            if key not in selectable:
                continue
            line = line_by_key[key]
            prefix = ('Choose calculated PORT_ONLY (native reply not observed) '
                      if key in calculated_only else 'Choose ')
            base_text = prefix + '0x%04X: %s' % (key, line)
            button = tkinter.Button(
                dialogue_choice_frame,
                text=base_text,
                anchor='w', justify='left',
                wraplength=max(240, frame_width - 24),
                command=lambda selected_key=key, epoch=callback_epoch:
                    dispatch_dialogue_choice(selected_key, epoch))
            button.configure(wraplength=holder['choice_wraplength'])
            button.pack(fill='x')
            state['dialogue_choice_buttons'].append(button)
            dialogue_choice_button_metadata.append((row, key, base_text, button))
        if state['dialogue_choice_buttons']:
            pack_dialogue_control(dialogue_choice_frame, fill='x')

    def root_alive():
        """Whether the viewer root still exists.

        A scheduled callback must not touch a destroyed root: the teardown
        path destroys the root while callbacks are still scheduled.
        """
        try:
            return bool(root.winfo_exists())
        except tkinter.TclError:
            return False
    def apply_display_text_wraplength(client_width):
        if not display_fit_mode:
            return False
        text_width = max(260, min(frame_width, client_width - 32))
        if holder.get('text_wraplength') == text_width:
            return False
        choice_width = max(240, text_width - 24)

        def update_wrapped_children(parent):
            for child in parent.winfo_children():
                widget_class = child.winfo_class()
                if widget_class == 'Label':
                    if int(child.cget('wraplength')) > text_width:
                        child.configure(wraplength=text_width)
                elif widget_class == 'Button':
                    if int(child.cget('wraplength')) > choice_width:
                        child.configure(wraplength=choice_width)
                update_wrapped_children(child)

        update_wrapped_children(details_parent)
        update_wrapped_children(primary_controls_frame)
        viewport_status_label.configure(wraplength=text_width)
        holder['text_wraplength'] = text_width
        holder['choice_wraplength'] = choice_width
        return True

    def refresh_zemfira_target():
        if movement is None:
            return
        camera = tuple(int(value) for value in movement.camera)
        if state.get('zemfira_target_camera') == camera:
            return
        from dialogue_entry import zemfira_target_marker
        state['zemfira_target'] = zemfira_target_marker(camera)
        state['zemfira_target_camera'] = camera

    def refresh_live_companion_order():
        """Publish the live admitted companion/order readout, read-only.

        RE-C095. This reads the existing session roster and stored policy
        state through the pure readback; it never evaluates a decision,
        applies a command, admits a member or touches saves/checkpoints.
        """
        if live_companion_order_label is None or not root_alive():
            return
        if scene is None or scene.name.casefold() != 'rl_5':
            live_companion_order_label.configure(
                text=('LIVE companion/order (PORT_ONLY): unavailable; '
                      'not an RL_5 session.'))
            return
        if state.get('scene_changed'):
            live_companion_order_label.configure(
                text=('LIVE companion/order (PORT_ONLY): unavailable; '
                      'the scene changed.'))
            return
        try:
            text = _live_companion_order_text(
                state.get('hero_party_members'),
                state.get('zemfira_policies'))
        except Exception as exc:
            text = ('LIVE companion/order (PORT_ONLY): unavailable; '
                    'the live readout failed closed: %s' % exc)
        live_companion_order_label.configure(text=text)

    # Bumped by every refresh entry: a nested refresh (an update() inside
    # this one runs a callback that refreshes for a NEWER state) makes
    # the outer composition stale - it must never install over it.
    refresh_generation = 0

    def refresh(*, request_focus=True):
        nonlocal refresh_generation
        refresh_generation += 1
        generation = refresh_generation
        if state['done']:
            if root_alive():
                root.destroy()
            return
        if not root_alive():
            return
        refresh_zemfira_target()
        refresh_live_companion_order()
        # The checkpoint control follows the session's own state: it is
        # enabled exactly at a settled, dialogue-closed boundary.
        refresh_checkpoint_button()
        index = state['dialogue_index']
        is_calculated_choice_page = (
            state['dialogue_page_kind'] == 'calculated'
            and (_calculated_kotar_choice_index_allowed(
                     index, state['dialogue_admission'])
                 or index == 'zemfira_initial'))
        if is_calculated_choice_page:
            if (dialogue_choice_frame is not None
                    and state['dialogue_choice_buttons']
                    and not dialogue_choice_frame.winfo_manager()):
                pack_dialogue_control(dialogue_choice_frame, fill='x')
        else:
            if dialogue_choice_frame is not None:
                dialogue_choice_frame.pack_forget()
        keyboard_context_allowed = dialogue_choice_keyboard_context_allowed()
        for row, key, base_text, button in dialogue_choice_button_metadata:
            shortcut = ''
            if (keyboard_context_allowed and row in (1, 2)
                    and _dialogue_choice_for_digit(
                        state['dialogue_page'], row) == key):
                shortcut = '[key %d, PORT_ONLY] ' % row
            text = shortcut + base_text
            if button.winfo_exists() and button.cget('text') != text:
                button.configure(text=text)
        viewport_offset = viewport['offset']
        display_dialogue = None
        masks = {}
        if movement is not None:
            camera = tuple(movement.camera)
            img = compose_world_view(masks)
            viewport_status_label.configure(text=movement.status())
            if not presentation.closed:
                page = presentation.content
                # dialogue_box is already expressed in the scaled frame's
                # coordinates (frame_width/frame_height are scaled), so it is
                # used unchanged here.
                img = overlay_dialogue(
                    img, page['lines'], box=dialogue_box,
                    speaker=page['speaker'])
        elif port_only_mode and state['placed_view'] is not None:
            placed = state['placed_view']
            if display_fit_mode:
                img = compose_world_view()
                display_dialogue = (placed['lines'], placed['speaker'])
            else:
                img = compose_with_dialogue(
                    scene, player, sprite, placed['lines'], scale,
                    dialogue_box, speaker=placed['speaker'],
                    viewport_offset=viewport_offset)
        elif port_only_mode and state['port_only_active']:
            if display_fit_mode:
                img = compose_world_view()
                display_dialogue = (
                    port_only_text, state['port_only_speaker'])
            else:
                img = compose_with_dialogue(
                    scene, player, sprite, port_only_text, scale,
                    dialogue_box, speaker=state['port_only_speaker'],
                    viewport_offset=viewport_offset)
        elif not presentation.closed:
            page = presentation.content
            if display_fit_mode:
                img = compose_world_view()
                # The live page owns both phrase and reply text. Its selectable
                # replies remain in the adjacent choice controls; draw only
                # the source phrase over the fitted scene to avoid duplication.
                display_dialogue = (page['lines'][:1], page['speaker'])
            else:
                img = compose_with_dialogue(
                    scene, player, sprite, page['lines'], scale,
                    dialogue_box, speaker=page['speaker'],
                    viewport_offset=viewport_offset)
        else:
            img = compose_world_view()
        if not display_fit_mode:
            img = _overlay_static_hud(img, static_hud_layer)
        refresh_hero_attribute_sheet()
        refresh_inventory_detail_controls()
        if state['inventory_visible']:
            panel = inventory_preview_image()
            max_width = max(1, img.width - 16)
            max_height = max(1, img.height - 16)
            if panel.width > max_width or panel.height > max_height:
                ratio = min(max_width / panel.width,
                            max_height / panel.height)
                panel = panel.resize((
                    max(1, int(panel.width * ratio)),
                    max(1, int(panel.height * ratio))), Image.NEAREST)
            x = max(0, img.width - panel.width - 8)
            y = max(0, img.height - panel.height - 8)
            img.paste(panel, (x, y))
        if not state['inventory_visible']:
            if index is None and not state['port_only_active']:
                overlay_y = 8
            elif static_hud_layer is not None:
                overlay_y = min(img.height - 20, dialogue_box[3] + 4)
            else:
                overlay_y = img.height - 20
            # The on-image diagnostic text is part of the debug layer: with
            # it off the scene stays clean, and the same information remains
            # in the status/control rows and the details pane.
            if state['debug_layer']:
                overlay = (
                    'PORT_ONLY scene view — landing/state unsupported'
                    if state['scene_changed'] else
                    'GROUND MOVE — terrain/fixed occupancy; bounded N/W + N/E + S/W routes / HJKL pan / Q quit'
                    if movement is not None else
                    'PORT_ONLY/UNSUPPORTED — arrows: debug step / h j k l: pan view / Run: approach / Q: quit'
                    if port_only_mode else
                    'CSCRIPT SLICE — arrows: debug nudge / h j k l: pan / D: admitted entry / calculated dialogue / Q: quit'
                    if dialogue_pages else
                    'PORT VIEW — arrows: debug nudge / h j k l: pan view / Q: quit')
                if entity_presentation is not None:
                    overlay = overlay + '\n' + entity_presentation.describe()
                position = (
                    '  (%d,%d)' % (player.x, player.y)
                    if player is not None else '')
                ImageDraw.Draw(img).text(
                    (8, overlay_y), overlay + position, fill=(255, 255, 0))
        if presentation_status_label is not None:
            presentation_status_label.configure(
                text=entity_presentation.describe())
        source_frame_size = img.size
        reference_size = None
        client_size = None
        display_size = source_frame_size
        fit_scale = (1.0, 1.0)
        if display_fit_mode or movement is not None:
            root.update_idletasks()
            if not root.winfo_ismapped():
                root.update()
                if not root_alive():
                    return
                root.update_idletasks()
            # Settle active control rows first. Scale 1 and 2 share this
            # reference; fit_render_size applies the scale-2 half-size rule.
            client_size = (max(1, root.winfo_width()),
                           max(1, root.winfo_height()))
            if display_fit_mode:
                if apply_display_text_wraplength(client_size[0]):
                    root.update_idletasks()
                available_height = max(
                    1, client_size[1] - label.winfo_y()
                    - details_outer.winfo_reqheight())
                reference_size = (
                    min(1024, client_size[0]), min(768, available_height))
            else:
                # RL_5: the plan the layout last applied reserves the
                # details panel and fits the map into the rest - the map
                # keeps its aspect and is never clipped. Without an
                # applied plan yet, the current sizes are planned here.
                from viewer_layout import plan_layout
                plan = state.get('viewer_layout_plan_data')
                if plan is None:
                    plan = plan_layout(
                        (client_size[0],
                         max(1, client_size[1] - label.winfo_y())),
                        source_frame_size)
                reference_size = plan['map_area']
            display_size = fit_render_size(
                source_frame_size, reference_size, render_scale=scale)
            fit_scale = (display_size[0] / source_frame_size[0],
                         display_size[1] / source_frame_size[1])
            if display_size != source_frame_size:
                img = img.resize(display_size, Image.Resampling.NEAREST)
        if display_dialogue is not None:
            dialogue_lines, dialogue_speaker = display_dialogue
            img = overlay_dialogue(
                img, dialogue_lines, speaker=dialogue_speaker,
                fit_to_content=True)
        if display_fit_mode:
            img = _overlay_static_hud(img, static_hud_layer)
        if state['journal_hint_hovered']:
            if (journal_hint_context_allowed()
                    and state['journal_hint_text'] is not None):
                _draw_journal_hint(
                    img, state['journal_hint_text'], journal_hud_rect,
                    static_hud_layer.size)
            else:
                state['journal_hint_hovered'] = False
                state['journal_hint_text'] = None
        if generation != refresh_generation:
            # a nested refresh already installed a frame for a newer
            # state; keep its image, holder, rect and status together
            return
        photo = ImageTk.PhotoImage(img)
        holder['img'] = photo
        holder['frame'] = img
        holder['pre_fit_size'] = source_frame_size
        holder['reference_size'] = reference_size
        holder['client_size'] = client_size
        holder['fit_scale'] = fit_scale
        holder['display_size'] = (photo.width(), photo.height())
        target_mask = masks.get('mask')
        if target_mask is not None and display_size != source_frame_size:
            target_mask = target_mask.resize(display_size,
                                             Image.Resampling.NEAREST)
        holder['target_mask'] = target_mask
        if training_route_preview:
            # Install the clean photo, camera and occluders as one generation.
            cover = masks.get('coverage')
            if cover is not None:
                if static_hud_layer is not None:
                    from PIL import ImageChops
                    hud = static_hud_layer.getchannel('A')
                    if hud.size != source_frame_size:
                        hud = hud.resize(source_frame_size, Image.Resampling.NEAREST)
                    cover = ImageChops.lighter(cover, hud)
                if cover.size != display_size:
                    cover = cover.resize(display_size, Image.Resampling.NEAREST)
                cover = cover.point([0] + [255] * 255, '1')
            holder.update(cover=cover, camera=camera, generation=generation,
                          route=None, marked=None)
        label.configure(image=photo)
        if (training_route_preview and state.get('lmb_hover_point') is not None
                and holder.get('image_rect', ())[2:] == display_size):
            # Avoid flashing an unmarked frame while the stance animates.
            update_lmb_attack_hint()
        if generation != refresh_generation:
            return
        root.update_idletasks()
        root.update()
        if generation != refresh_generation:
            return
        from viewer_layout import displayed_image_rect
        holder['image_rect'] = displayed_image_rect(
            (max(1, label.winfo_width()), max(1, label.winfo_height())),
            holder['display_size'], anchor=label.cget('anchor'))
        # Re-entrant updates can destroy the root. Resize-only refreshes also
        # avoid stealing focus from the window manager's live size operation.
        # Focus is opt-in: background-safe consumers must never steal it.
        if request_focus and os.environ.get('ZLATO2RE_TK_FOCUS') == '1' and root_alive():
            root.focus_force()
        update_lmb_attack_hint()
        try:
            refresh_scene_overview()
        except NameError:
            pass

    fitted_display_refresh_id = None

    def schedule_fitted_display_refresh(event):
        nonlocal fitted_display_refresh_id
        if (not display_fit_mode or event.widget is not root
                or state['done']):
            return
        configured_size = (
            max(1, int(event.width)), max(1, int(event.height)))
        if fitted_display_refresh_id is not None:
            root.after_cancel(fitted_display_refresh_id)
            fitted_display_refresh_id = None
        if configured_size != holder.get('client_size'):
            fitted_display_refresh_id = root.after(
                100, refresh_fitted_display_after_resize)

    def refresh_fitted_display_after_resize():
        nonlocal fitted_display_refresh_id
        fitted_display_refresh_id = None
        if not display_fit_mode or state['done'] or not root_alive():
            return
        client_size = (
            max(1, root.winfo_width()), max(1, root.winfo_height()))
        if client_size != holder.get('client_size'):
            root.pack_propagate(False)
            refresh(request_focus=False)

    follow_camera_button = None
    follow_ground_band = (
        min(630, movement.scenario['viewport_extent'][1])
        if movement is not None else None)

    def update_follow_button():
        if follow_camera_button is not None:
            if movement is None:
                follow_camera_button.configure(
                    text='Camera follow (RL_5 only)', state='disabled')
            else:
                follow_camera_button.configure(text=(
                    'Disable camera follow (PORT_ONLY)'
                    if movement.camera_follow_enabled else
                    'Enable camera follow (PORT_ONLY)'), state='normal')

    def toggle_camera_follow():
        enabled = not movement.camera_follow_enabled
        movement.set_camera_follow(enabled, follow_ground_band)
        update_follow_button()
        viewport_status_label.configure(text=movement.status())
        refresh()

    debug_layer_button = None

    def update_debug_layer_button():
        if debug_layer_button is not None:
            debug_layer_button.configure(
                text='Debug layer: %s' % ('on' if state['debug_layer']
                                         else 'off'),
                state='normal' if movement is not None else 'disabled')

    def toggle_debug_layer():
        # Drawing only: walkability, click conversion, camera, AP and target
        # selection are computed before any of the gated drawing.
        if movement is None:
            return
        state['debug_layer'] = not state['debug_layer']
        update_debug_layer_button()
        refresh()
    def close_scene_overview():
        window = state.get('scene_overview_window')
        if window is not None:
            try:
                if window.winfo_exists():
                    window.destroy()
            except tkinter.TclError:
                pass
        state['scene_overview_window'] = None
        state['scene_overview_photo'] = None
        state['scene_overview_image'] = None

    def refresh_scene_overview():
        window = state.get('scene_overview_window')
        if window is None or movement is None:
            return
        try:
            if not window.winfo_exists():
                return
        except tkinter.TclError:
            return
        from scene_overview import overview_backing, render_overview
        base = overview_backing(scene)
        image = render_overview(
            base, movement.camera, movement.scenario['viewport_extent'],
            movement.controlled.world_position, scene_width=scene.width)
        photo = ImageTk.PhotoImage(image, master=window)
        state['scene_overview_label'].configure(image=photo)
        state['scene_overview_label'].image = photo
        state['scene_overview_photo'] = photo
        state['scene_overview_image'] = image

    def on_scene_overview_click(event):
        if movement is None or state.get('walking') or state.get('done'):
            return
        if not _overview_click_context_allowed():
            return
        label = state.get('scene_overview_label')
        try:
            if label is None or getattr(event, 'widget', None) is not label:
                return
        except Exception:
            return
        image = state.get('scene_overview_image')
        if image is None:
            return
        from scene_overview import overview_click_to_camera
        target = overview_click_to_camera(
            (scene.width, scene.height),
            movement.scenario['viewport_extent'],
            image.size, event.x, event.y)
        if target is None:
            return
        old_camera = movement.camera
        movement.pan_camera(target[0] - old_camera[0], target[1] - old_camera[1])
        update_follow_button()
        viewport_status_label.configure(text=movement.status())
        if movement.camera != old_camera:
            refresh()
        refresh_scene_overview()

    def open_scene_overview():
        if movement is None:
            return
        window = state.get('scene_overview_window')
        if window is not None:
            try:
                if window.winfo_exists():
                    window.deiconify()
                    window.lift()
                    refresh_scene_overview()
                    return
            except tkinter.TclError:
                pass
        window = tkinter.Toplevel(root)
        window.title('Scene overview — PORT_ONLY')
        state['scene_overview_label'] = tkinter.Label(window)
        state['scene_overview_label'].pack(padx=8, pady=8)
        tkinter.Label(
            window,
            text=('PORT_ONLY resource-backed overview of the SAME decoded scene. '
                  'Yellow rectangle is the live camera; blue dot is the mover. '
                  'Click selects a clamped camera view through the shared camera '
                  'action; it never moves an entity or reveals native state.'),
            wraplength=300).pack(padx=8, pady=(0, 6))
        state['scene_overview_label'].bind('<Button-1>', on_scene_overview_click)
        tkinter.Button(window, text='Close overview',
                       command=close_scene_overview).pack(pady=(0, 8))
        window.protocol('WM_DELETE_WINDOW', close_scene_overview)
        state['scene_overview_window'] = window
        refresh_scene_overview()


    def pan_viewport(dx, dy):
        if state['walking'] or state['done']:
            return
        if movement is not None:
            old_camera = movement.camera
            movement.pan_camera(dx, dy)
            update_follow_button()
            viewport_status_label.configure(text=movement.status())
            if movement.camera != old_camera:
                refresh()
            return
        old_offset = viewport['offset']
        viewport['offset'] = _pan_viewport_offset(
            viewport_size, old_offset, dx, dy)
        viewport_status_label.configure(
            text=_viewport_status(viewport_size, viewport['offset']))
        if viewport['offset'] != old_offset:
            refresh()

    def update_port_proximity():
        from interaction import nearest_person, nearest_placement

        hit = nearest_placement(scene, player.x, player.y)
        if hit is None:
            if state['port_only_active']:
                state['port_only_active'] = False
                state['port_only_speaker'] = None
                set_port_status(
                    'PORT_ONLY: outside the port proximity heuristic; '
                    'candidate text hidden. Native behavior UNKNOWN.')
            return False
        if not state['port_only_active']:
            who = nearest_person(scene, player.x, player.y)
            state['port_only_active'] = True
            state['port_only_speaker'] = (
                (who.get('display_name') or who.get('name')) if who else None)
            set_port_status(
                'PORT_ONLY/UNSUPPORTED: reached placement id=%s; displaying '
                '%d level-wide text candidates. Placement/text and speaker '
                'joins are heuristic; native dialogue/VM behavior UNKNOWN.'
                % (hit.get('id', '?'), len(port_only_text)))
        return True


    def receive_calculated_kotar_page(calculated, required_index=None,
                                      admission=None):
        retained_repeat = admission == 'retained_repeat'
        if retained_repeat:
            if (state['dialogue_admission'] != 'closed_initial'
                    or state['dialogue_delivery'] is None
                    or state['dialogue_delivery'].active
                    or not presentation.closed
                    or not kotar_repeat_state_ready()):
                raise ValueError('retained repeat lacks a completed admitted farewell state')
            page = calculated
            anchor = {
                'viewer_index': 'retained_repeat',
                'selectable_keys': page.get('selectable_keys', ()),
            }
            delivery = DialogueDelivery(0, True)
        else:
            page, anchor = _anchor_calculated_kotar_page(
                calculated, dialogue_anchor_records)
            page, anchor = _calculated_kotar_early_farewell_choice(
                calculated, page, anchor)
            if (page.get('keys') == [0x3B2F, 0x3583]
                    and 0x3583 not in anchor.get('selectable_keys', ())):
                page = _calculated_kotar_farewell_choice(
                    levels_pak, sdb_pak, scene.name, dialogue_script_nodes, page,
                    items_pak=items_pak)
                anchor = {
                    **anchor,
                    'viewer_index': 'calculated_farewell',
                    'selectable_keys': page['selectable_keys'],
                }
            delivery = state['dialogue_delivery']
        if required_index is not None and anchor['viewer_index'] != required_index:
            raise ValueError('calculated page matched an unexpected native checkpoint')
        bootstrap = (not retained_repeat and delivery is not None
                     and delivery.generation == 0
                     and presentation.cached_id is None and presentation.closed)
        if (delivery is None or
                (not retained_repeat and not bootstrap
                 and delivery.generation != presentation.cached_id)):
            raise ValueError('calculated page lacks a synchronized active dialogue')
        next_delivery, header = delivery.page(page['keys'][0], page['keys'][1:])
        result = presentation.receive(header, lambda _record: page)
        if result != 'DISPLAYED':
            raise ValueError('viewer cache rejected the calculated dialogue header')
        state['dialogue_delivery'] = next_delivery
        state['dialogue_index'] = anchor['viewer_index']
        state['dialogue_page_kind'] = 'calculated'
        state['dialogue_page'] = page
        if retained_repeat:
            state['dialogue_admission'] = 'retained_repeat'
        elif state['dialogue_admission'] in (None, 'dismissed_initial'):
            state['dialogue_admission'] = 'initial'
        state['dialogue_error'] = None
        state['script_state'] = calculated['script_state']
        state['current_person_owner'] = calculated['current_person_owner']
        if kotar_button is not None:
            kotar_button.configure(
                text=('Kotar retained repeat active (calculated; native actor '
                      'admission and reply effects remain unobserved)'
                      if retained_repeat else
                      'Kotar initial admitted conversation active'),
                state='disabled')
        if audio_status_label is not None:
            commands = page.get('audio_commands', ())
            playbacks = page.get('audio_playbacks', ())
            if playbacks:
                detail = ', '.join(
                    '%s (%s)' % (item['reference'], item['status'])
                    for item in playbacks)
                audio_status_label.configure(
                    text='PORT_ONLY D_PlaySound: ' + detail)
            elif commands:
                audio_status_label.configure(
                    text='D_PlaySound collected, but no audio backend action ran.')
            else:
                audio_status_label.configure(
                    text='No D_PlaySound command on this calculated path.')
        deferred_commands = page.get('deferred_commands', ())
        if deferred_command_label is not None and retained_repeat:
            deferred_command_label.configure(text=(
                'Explicitly admitted retained-state repeat calculated from the '
                'compiled resource; visible page matches Iteration951 native '
                'screenshot. No item/quest effect on entry. The single reply is '
                'enabled only because its full resource route calculates the '
                'supported Kotar_povtor increment and close; that reply has not '
                'been selected in native play. Audio remains PORT_ONLY.'))
            pack_dialogue_control(deferred_command_label)
        elif (deferred_command_label is not None
              and page.get('calculated_only_early_farewell_context') is not None):
            deferred_command_label.configure(text=(
                'Calculated PORT_ONLY 0x3AAD choice for phrase 0x%X, added '
                'from the compiled dialogue resource. Native row visibility, '
                'selection and result are not claimed; this calculation reaches '
                'the common 0x3B2F farewell page. The later 0x3583 item/quest '
                'effects remain separately resource-gated.'
                % page['calculated_only_early_farewell_context']))
            pack_dialogue_control(deferred_command_label)
        elif (deferred_command_label is not None
              and page.get('calculated_only_selectable_keys')):
            deferred_command_label.configure(text=(
                'The visible farewell reply is enabled as a resource-calculated '
                'PORT_ONLY action because its complete supported route grants '
                'reference1019, queues the known road/road_1 requests and closes. '
                'Native selection of this reply is not claimed.'))
            pack_dialogue_control(deferred_command_label)
        elif deferred_command_label is not None and deferred_commands:
            references = ', '.join(
                command['reference'] for command in deferred_commands)
            deferred_command_label.configure(
                text=('Deferred script command reference(s): %s. Native quest '
                      'effect is unresolved; no quest state was changed.'
                      % references))
            deferred_command_label.pack(before=spell_button)
        elif deferred_command_label is not None:
            deferred_command_label.pack_forget()
        if anchor.get('selectable_keys'):
            show_dialogue_choice_buttons(page)
        else:
            clear_dialogue_choice_buttons()
        refresh_kotar_dismiss_control()
        refresh()

    def receive_captured_clear():
        if clear_record is None:
            return
        presentation.receive(clear_record, lambda _record: None)
        if presentation.closed:
            clear_dialogue_choice_buttons()
            state['dialogue_index'] = None
            state['dialogue_page_kind'] = None
            state['dialogue_page'] = None
            state['dialogue_error'] = None
            if deferred_command_label is not None:
                deferred_command_label.pack_forget()
        refresh()

    def update_quest_journal():
        body = state['quest_body']
        if body is None:
            return
        rows = state['current_diary'].storyline_rows(quest_catalog)
        text = '\n\n'.join(
            '%s%s\n%s' % ((row.date_text + ' ') if row.date_text else '',
                         row.title, '\n'.join(row.descriptions))
            for row in rows)
        body.configure(state='normal')
        body.delete('1.0', 'end')
        body.insert('1.0', text or 'No registered storyline quests in this session.')
        body.configure(state='disabled')

    def close_quest_journal():
        window = state['quest_window']
        if window is not None:
            window.destroy()
        state['quest_window'] = None
        state['quest_body'] = None

    def disable_quest_session():
        close_quest_journal()
        state['current_quests'] = None
        state['current_diary'] = None
        state['game_clock'] = None
        if quest_button is not None:
            quest_button.configure(
                text='Quest restore/scene handoff unsupported', state='disabled')
        refresh_calculated_clock_controls()
        refresh_checkpoint_button()

    def play_ui_click(control):
        # Native PLAY_ON_CLICK (ui_panel control declaration) via the DARE
        # Sample route; fail-soft so a missing backend/resource can never
        # break the panel toggle.
        ref = control.get('PLAY_ON_CLICK') if control else None
        backend = state.get('audio_backend')
        if ref and backend is not None:
            try:
                backend.play_sample_ref(ref)
            except Exception:
                pass

    def run_demo_battle():
        # PORT_ONLY demo trigger: scripted battle (combat_sim) stepped
        # through the controlled entity's presentation actions + sfx.
        # Model events/sfx resolution is pinned by tests; this only
        # consumes them in the viewer. Fail-soft throughout.
        try:
            from replay.combat_sim import (
                combat_sfx_keys, demo_hero_ammo, simulate_battle)
            # Consumer wiring: when a save owner is loaded in the save
            # browser, the demo hero fires its real arrow stacks
            # (worn-first native spend order); otherwise the scripted
            # default stacks apply. Damage model unchanged.
            hero_ammo = demo_hero_ammo(state.get('saved_worn'),
                                       state.get('saved_wallet'))
            result = simulate_battle(
                seed=1, hero_ammo=hero_ammo or ((919, 50), (920, 50)))
            try:
                events = combat_sfx_keys(sounds_pak, result, {'hero': 'hero'})
            except NameError:
                events = []
            backend = state.get('audio_backend')
            tick = 0
            for ev in events:
                if ev['actor'] == 'hero' and entity_presentation is not None:
                    if ev['action'] in ('ss_attack', 'suffer', 'die'):
                        tick += 250
                        try:
                            entity_presentation.update(
                                False, False, movement.heading, tick,
                                action=ev['action'])
                        except Exception:
                            pass
                if backend is not None and ev.get('sfx'):
                    try:
                        backend.play_sample_ref(ev['sfx'][0])
                    except Exception:
                        pass
            label = state.get('battle_label')
            if label is not None:
                label.configure(
                    text='Demo battle: %s in %d rounds (%d events)'
                    % (result['outcome'], result['rounds'], len(events)))
        except Exception:
            pass

    def run_demo_cast():
        # PORT_ONLY demo cast: each click casts the next spellbook
        # entry of the loaded save (self-target projection through
        # scenario_demo.spell_cast_projection; schools resolved via
        # SCHOOL_RESIST_GETTERS stat idx). Fail-closed refusals are
        # shown verbatim. Fail-soft like the demo battle: never
        # breaks the panel.
        label = state.get('battle_label')
        if label is None:
            return
        cast_inputs = state.get('saved_cast')
        if cast_inputs is None:
            label.configure(
                text='Demo cast unavailable: load a save slot first')
            return
        techs = cast_inputs[4] if len(cast_inputs) > 4 else []
        if not techs:
            label.configure(
                text='Demo cast unavailable: no known spells '
                     'in the loaded spellbook')
            return
        sk = state.get('skirmish')
        if sk is not None:
            # the same busy admission as the attack, the order and End turn:
            # a refused cast consumes no spellbook choice and debits nothing
            reason = _skirmish_ui().busy_reason()
            if reason is not None:
                label.configure(
                    text='Demo cast refused: %s - no cast was made, the '
                         'spellbook choice is kept' % reason)
                return
        index = state.get('cast_index', 0) % len(techs)
        tech = techs[index]
        # Shared-state rule: when a skirmish battle is active the
        # cast reads/writes THAT state (pools/life), and saved_cast
        # is its mirror; without a skirmish the cast still writes
        # back into saved_cast pools so later actions account for
        # earlier ones. Refusals mutate nothing.
        pools_now = cast_inputs[0]
        if sk is not None:
            st = sk['state']
            pools_now = (st['life']['hero'], st['pools']['hero'][0],
                         st['pools']['hero'][1])
        try:
            from scenario_demo import spell_cast_projection
            result = spell_cast_projection(
                pools_now, cast_inputs[1], cast_inputs[2],
                cast_inputs[3], tech)
        except Exception as exc:
            label.configure(text='Demo cast %s failed: %s' % (tech, exc))
            return
        if result.get('cast'):
            # only a cast consumes the spellbook choice
            state['cast_index'] = index + 1
            state['saved_cast'] = (
                (result['target_life'], result['caster_ep'],
                 result['caster_ap']),) + tuple(cast_inputs[1:])
            # the declared effect row enters the native record model as a
            # five-dword status record; the entry provenance rides in a
            # parallel side table, never inside the native shape
            row = result.get('effect_row')
            if row is not None:
                from effect_rows import (STATUS_CAP, active_totals,
                                         combined_totals, status_append)
                records = list(state.get('demo_cast_effects') or [])
                appended = status_append(records, STATUS_CAP, (*row, -1))
                if len(appended) > len(records):
                    state['demo_cast_effects'] = appended
                    clock = state.get('saved_effect_clock') or (0.0, 0, 0)
                    phase = clock[0]
                    state['demo_cast_effect_totals'] = active_totals(
                        appended, phase=phase, level=0, sublevel=0)
                    state['combined_effect_totals'] = combined_totals(
                        state.get('saved_worn_mods'), appended,
                        phase=phase, level=0, sublevel=0)
                    round_now = (state['skirmish']['round']
                                 if state.get('skirmish') else None)
                    state['demo_cast_effect_sources'] = (
                        list(state.get('demo_cast_effect_sources') or [])
                        + [{'entry': tech, 'source': 'demo-cast',
                            'round': round_now,
                            'ticked_round': round_now}])
            if sk is not None:
                st['pools']['hero'] = [result['caster_ep'],
                                       result['caster_ap']]
                if result.get('target_life') is not None:
                    # LIFE write keeps the alive invariant synced.
                    hero_life = max(0, result['target_life'])
                    st['life']['hero'] = hero_life
                    st['alive']['hero'] = hero_life > 0
            label.configure(
                text=('Demo cast %s: EP %d AP %d '
                      'delta %d (EP->%d AP->%d LIFE->%d)'
                      % (tech, result['ep_cost'], result['ap_cost'],
                         result['delta'], result['caster_ep'],
                         result['caster_ap'], result['target_life'])))
        else:
            label.configure(
                text='Demo cast %s refused: %s'
                     % (tech, result.get('reason')))
        # the admitted cast advanced the pending entry; a refusal did not
        sync_cast_selector()

    def _skirmish_ui():
        # The controller owns the displayed battle, its training mode and
        # its readout (replay/skirmish_ui.py); these closures are exactly
        # the callbacks registered on the buttons and the ground click.
        from skirmish_ui import SkirmishUI
        return SkirmishUI(
            state, movement, label=state.get('battle_label'),
            training_button=training_button,
            refresh=lambda: refresh(request_focus=False),
            presentation=entity_presentation)

    def run_skirmish_attack():
        _skirmish_ui().attack()

    def run_skirmish_move(screen_x, screen_y):
        _skirmish_ui().move(screen_x, screen_y)

    def run_skirmish_end_turn():
        _skirmish_ui().end_turn()

    def toggle_skirmish_training():
        ui = _skirmish_ui()
        if not ui.training():
            close_try_on('training started')
            # Entering training invalidates the READ_ONLY saved view: the
            # battle owns the map from here, so the snapshot is retired
            # instead of stranding its controls over a running turn.
            close_saved_owner_items()
        ui.toggle_training()
        # Training off restores the saved index; on keeps the pending one
        sync_cast_selector()

    def open_quest_journal():
        if state['current_quests'] is None:
            return
        try:
            play_ui_click(journal_control)
        except NameError:
            pass
        window = state['quest_window']
        if window is not None:
            window.deiconify()
            window.lift()
            return
        window = tkinter.Toplevel(root)
        window.title('Storyline journal — calculated registrations')
        tkinter.Label(
            window,
            text=('Calculated enqueue-time dates, registration and keyed SDB '
                  'text, not captured playback. Native startup/default-rate '
                  'clock calculation; frame/pause scheduling is PORT_ONLY. '
                  'Admitted-root completion projection is supported; actual '
                  'Ivlis/world invocation remains unbound. No speed-control, '
                  'save/load, full wire or window-layout parity.'),
            justify='left', wraplength=750).pack(padx=10, pady=8)
        body = tkinter.Text(window, width=90, height=12, wrap='word')
        body.pack(padx=10, pady=8)
        state['quest_window'] = window
        state['quest_body'] = body
        tkinter.Button(
            window, text='Close journal', command=close_quest_journal).pack(pady=8)
        window.protocol('WM_DELETE_WINDOW', close_quest_journal)
        update_quest_journal()
        if state['journal_hint_hovered'] or state['journal_hint_text'] is not None:
            state['journal_hint_hovered'] = False
            state['journal_hint_text'] = None
            root.after_idle(refresh)

    def pull_quest_registrations():
        if state['done'] or state['current_quests'] is None:
            return
        from kotar_session import drain_calculated_quest_registrations
        quests, diary, notifications = (
            drain_calculated_quest_registrations(
                state['current_quests'], state['current_diary']))
        if not notifications:
            refresh_kotar_admission_button()
            return
        state['current_quests'] = quests
        state['current_diary'] = diary
        count = len(notifications)
        update_quest_journal()
        if deferred_command_label is not None:
            keys = ', '.join(str(row.key) for row in
                             state['current_diary'].storyline_rows(quest_catalog))
            deferred_command_label.configure(text=(
                'Calculated MainQuest=%g and item grant; registered quest key(s): %s. '
                '%d dated quest requests consumed; pending=0. Calculated close '
                'generation %u cleared presentation. Native completion invocation, '
                'full Type12, persistence and close/pause timing remain unsupported.'
                % (state['script_state']['L1_Svetlograd_s1_MainQuest'], keys, count,
                   state['dialogue_delivery'].generation)))
        refresh_kotar_admission_button()
    def kotar_repeat_state_ready():
        script_state = state['script_state']
        expected = {
            'L23_IvlisHome_HelpIvlis': 0.0,
            'Kotar_povtor': 1.0,
            'L1_Svetlograd_n1_GetWeapon': 0.0,
            'L1_Svetlograd_s1_MainQuest': 1.0,
        }
        person_owner = state['current_person_owner']
        quests = state['current_quests']
        return (
            scene.name.lower() == 'l1_3'
            and not state['scene_changed']
            and presentation.closed
            and state['dialogue_delivery'] is not None
            and not state['dialogue_delivery'].active
            and state['dialogue_admission'] == 'closed_initial'
            and all(script_state.get(name) == value
                    for name, value in expected.items())
            and person_owner is not None
            and person_owner.current_owner.count_reference(1019) == 1
            and quests is not None and quests.notification_count == 0
            and state['current_diary'] is not None
            and state['game_clock'] is not None)
    def kotar_checkpoint_ready():
        return _kotar_checkpoint_ready(
            scene.name, state, presentation)

    def refresh_checkpoint_button():
        if scene.name.casefold() == 'l10_1' and state.get('placed_session') is not None:
            session = state['placed_session']
            ready = placed_action_refusal(closed=True, original=True) is None
            if checkpoint_button is not None:
                checkpoint_button.configure(
                    state='normal' if ready and session.hero_owner is not None else 'disabled',
                    text='Save Hero session (PORT_ONLY)')
            if checkpoint_load_button is not None:
                checkpoint_load_button.configure(
                    state='normal' if ready else 'disabled',
                    text='Load Hero session (PORT_ONLY)')
            return
        if scene.name.casefold() == 'rl_5':
            if checkpoint_button is not None:
                rl5_enabled = rl5_checkpoint_ready()
                checkpoint_button.configure(
                    state=('normal' if rl5_enabled else 'disabled'),
                    text=('Save RL_5 slot %d (PORT_ONLY)'
                          % selected_checkpoint_slot if rl5_enabled else
                          'Save slot %d waits for a settled closed RL_5 session'
                          % selected_checkpoint_slot))
            load_enabled = rl5_checkpoint_load_ready()
            if checkpoint_load_button is not None:
                checkpoint_load_button.configure(
                    state=('normal' if load_enabled else 'disabled'),
                    text=('Load RL_5 slot %d (PORT_ONLY)'
                          % selected_checkpoint_slot if load_enabled else
                          'Load slot %d waits for a settled synchronized '
                          'closed RL_5 session' % selected_checkpoint_slot))
            if checkpoint_slot1_button is not None:
                checkpoint_slot1_button.configure(
                    state=('normal' if load_enabled else 'disabled'))
            if checkpoint_slot2_button is not None:
                checkpoint_slot2_button.configure(
                    state=('normal' if load_enabled else 'disabled'))
            if checkpoint_preview_button is not None:
                checkpoint_preview_button.configure(
                    state=('normal' if load_enabled else 'disabled'),
                    text=('Refresh saved previews'
                          if load_enabled else
                          'Refresh waits for a settled synchronized RL_5 session'))
            if (checkpoint_destination_label is not None
                    and rl5_checkpoint_slot_paths is not None):
                slot1_display = os.path.relpath(
                    rl5_checkpoint_slot_paths[1], _REPO).replace(os.sep, '/')
                slot2_display = os.path.relpath(
                    rl5_checkpoint_slot_paths[2], _REPO).replace(os.sep, '/')
                selected_display = os.path.relpath(
                    checkpoint_path, _REPO).replace(os.sep, '/')
                checkpoint_destination_label.configure(
                    text=('Calculated RL_5 checkpoints (PORT_ONLY). '
                          'Selected slot %d: %s; Slot 1: %s; Slot 2: %s. '
                          'Selection and Restart do not write either file.'
                          % (selected_checkpoint_slot, selected_display,
                             slot1_display, slot2_display)))
            if restart_button is not None:
                restart_enabled = rl5_checkpoint_load_ready()
                restart_button.configure(
                    state=('normal' if restart_enabled else 'disabled'),
                    text=('Restart calculated RL_5 scenario (PORT_ONLY)'
                          if restart_enabled else
                          'Restart waits for a settled synchronized closed RL_5 session'))
            return
        if checkpoint_button is not None:
            enabled = kotar_checkpoint_ready()
            checkpoint_button.configure(
                state='normal' if enabled else 'disabled',
                text=('Save calculated Kotar checkpoint (PORT_ONLY)'
                      if enabled else
                      'Checkpoint waits for a drained closed Kotar session'))

        if checkpoint_load_button is not None:
            enabled = kotar_checkpoint_ready()
            checkpoint_load_button.configure(
                text=('Load calculated Kotar checkpoint (PORT_ONLY)'
                      if enabled else
                      'Load waits for a drained closed Kotar session'),
                state='normal' if enabled else 'disabled')
        if restart_button is not None:
            enabled = kotar_checkpoint_ready()
            restart_button.configure(
                text=('Restart calculated Kotar scenario (PORT_ONLY)'
                      if enabled else
                      'Restart waits for a drained closed Kotar session'),
                state='normal' if enabled else 'disabled')

    def calculated_clock_session_available():
        return (
            not calculated_journey_available
            and scene.name.casefold() == 'l1_3'
            and not state['done'] and not state['scene_changed']
            and state['game_clock'] is not None
            and state['current_quests'] is not None
            and state['current_diary'] is not None)

    def refresh_calculated_clock_controls():
        if (calculated_clock_status_label is None
                and calculated_clock_toggle_button is None):
            return
        clock = state['game_clock']
        if not calculated_clock_session_available():
            if calculated_clock_status_label is not None:
                calculated_clock_status_label.configure(
                    text='Calculated clock unavailable (PORT_ONLY; no live L1_3 session).')
            if calculated_clock_toggle_button is not None:
                calculated_clock_toggle_button.configure(
                    text='Calculated clock unavailable', state='disabled')
            return
        year, month, day, weekday, hour, minute, second, millisecond = (
            clock.snapshot())
        status = 'held' if not clock.active else 'running'
        calculated_clock_status_label.configure(
            text=('Calculated clock (PORT_ONLY): %04d-%02d-%02d weekday %d '
                  '%02d:%02d:%02d.%03d — %s'
                  % (year, month, day, weekday, hour, minute, second,
                     millisecond, status)))
        calculated_clock_toggle_button.configure(
            text=('Resume calculated clock (PORT_ONLY)' if not clock.active
                  else 'Hold calculated clock (PORT_ONLY)'),
            state='normal')

    def toggle_calculated_clock():
        if calculated_journey_available:
            return
        if not calculated_clock_session_available():
            refresh_calculated_clock_controls()
            return
        now = int(time.monotonic() * 1000) & 0xffffffff
        clock = state['game_clock']
        state['game_clock'] = (
            clock.hold_at(now) if clock.active else clock.start(now))
        refresh_calculated_clock_controls()
        refresh_checkpoint_button()

    def rl5_checkpoint_ready():
        """Write only a settled state that the RL_5 checkpoint can represent.

        The calculated movement, camera, idle heading and camera-follow mode,
        admitted roster, dialogue overrides and stored authored ally policy
        are retained.
        """
        return (
            scene.name.casefold() == 'rl_5'
            and movement is not None
            and not movement.moving
            and not movement.turning
            and state['zemfira_page'] is None
            and not state['scene_changed']
            and state['hero_party_members'] is not None)

    def rl5_checkpoint_load_ready():
        delivery = state['dialogue_delivery']
        if delivery is None:
            delivery_synchronized = (
                presentation.cached_id is None
                and presentation.mirror_id is None)
        else:
            generation = delivery.generation
            delivery_synchronized = (
                not delivery.active
                and type(generation) is int
                and 0 <= generation <= 0xffffffff
                and generation == presentation.cached_id
                and generation == presentation.mirror_id)
        # GroundMovement retains its completed route and destination after
        # arrival; idle flags plus current_cell == destination define settled.
        return (
            scene.name.casefold() == 'rl_5'
            and movement is not None
            and not state['done']
            and root_alive()
            and not state['walking']
            and not state['scene_changed']
            and not movement.moving
            and not movement.turning
            and (movement.destination is None
                 or movement.current_cell == movement.destination)
            and movement.route_error is None
            and state['zemfira_page'] is None
            and state['dialogue_page'] is None
            and state['dialogue_page_kind'] is None
            and state['dialogue_index'] is None
            and presentation.closed
            and presentation.unsupported is None
            and delivery_synchronized)
    def select_rl5_checkpoint_slot(slot):
        nonlocal checkpoint_path, selected_checkpoint_slot
        if (rl5_checkpoint_slot_paths is None
                or type(slot) is not int
                or slot not in rl5_checkpoint_slot_paths):
            return
        if not rl5_checkpoint_load_ready():
            if root_alive():
                if checkpoint_status_label is not None:
                    checkpoint_status_label.configure(
                        text=('Slot selection refused: require a settled, '
                              'synchronized, closed RL_5 boundary. The '
                              'selected destination and live session remain '
                              'unchanged.'))
                refresh_checkpoint_button()
            return
        checkpoint_path = rl5_checkpoint_slot_paths[slot]
        selected_checkpoint_slot = slot
        if root_alive():
            if checkpoint_status_label is not None:
                checkpoint_status_label.configure(
                    text=('Selected RL_5 slot %d (PORT_ONLY). Selection '
                          'changed only the Save/Load destination; it did '
                          'not load, write, or reset the session.' % slot))
            refresh_checkpoint_button()

    def refresh_rl5_checkpoint_summaries():
        if not root_alive():
            return
        if (rl5_checkpoint_slot_paths is None
                or not rl5_checkpoint_load_ready()):
            reason = (
                'no active calculated RL_5 session'
                if rl5_checkpoint_slot_paths is None else
                'the RL_5 session is not at a settled synchronized closed boundary')
            for slot, summary_label in checkpoint_summary_labels.items():
                summary_label.configure(
                    text='Slot %d: Not refreshed; %s.' % (slot, reason))
            if checkpoint_status_label is not None:
                checkpoint_status_label.configure(
                    text='Refresh refused: %s. Saved files and the live session '
                         'are unchanged.' % reason)
            return

        for slot, summary_label in checkpoint_summary_labels.items():
            summary_label.configure(
                text='Slot %d (PORT_ONLY): reading saved content...' % slot)
        try:
            resource_blobs = _rl5_current_resource_blobs(
                native_snapshot_id, (levels_pak, scripts_pak, sdb_pak))
        except Exception as error:
            reason = str(error)
            for slot, summary_label in checkpoint_summary_labels.items():
                summary_label.configure(
                    text=('Slot %d (PORT_ONLY saved content): unavailable; '
                          'current resources could not be validated: %s'
                          % (slot, reason)))
            if checkpoint_status_label is not None:
                checkpoint_status_label.configure(
                    text='Refresh unavailable: current RL_5 resources could '
                         'not be validated: %s' % reason)
            return

        from rl5_checkpoint import Rl5SessionCheckpoint, load_checkpoint
        resource_provider = lambda: resource_blobs
        for slot in (1, 2):
            summary_label = checkpoint_summary_labels.get(slot)
            if summary_label is None:
                continue
            slot_path = rl5_checkpoint_slot_paths.get(slot)
            if slot_path is None:
                summary_label.configure(
                    text=('Slot %d (PORT_ONLY saved content): unavailable; '
                          'no project-local destination is configured.' % slot))
                continue
            try:
                checkpoint = load_checkpoint(
                    _project_output_dir(slot_path), resource_provider)
                if not isinstance(checkpoint, Rl5SessionCheckpoint):
                    raise ValueError(
                        'strict reader returned an unsupported RL_5 checkpoint')
                summary = _rl5_checkpoint_saved_summary(checkpoint)
            except FileNotFoundError:
                text = ('Slot %d (PORT_ONLY saved content): absent at Refresh; '
                        'no file was created.' % slot)
            except OSError as error:
                text = ('Slot %d (PORT_ONLY saved content): unavailable at '
                        'Refresh; file read failed: %s' % (slot, error))
            except Exception as error:
                text = ('Slot %d (PORT_ONLY saved content): refused at Refresh '
                        'by strict reader: %s' % (slot, error))
            else:
                text = (
                    'Slot %d (PORT_ONLY saved file; not live state or a Load '
                    'eligibility guarantee): %s' % (slot, summary))
            summary_label.configure(text=text)
        if checkpoint_status_label is not None:
            checkpoint_status_label.configure(
                text='Refreshed both saved RL_5 slot summaries (PORT_ONLY). '
                     'Refresh does not select, load, save, restart, or change '
                     'the live session; Load always rereads and validates the '
                     'current file bytes.')

    def save_rl5_checkpoint():
        if not rl5_checkpoint_ready():
            checkpoint_status_label.configure(
                text='Checkpoint refused: the session is not settled with the '
                     'dialogue closed.')
            return
        from rl5_checkpoint import save_checkpoint as _save_rl5_checkpoint
        from dialogue_entry import ZEMFIRA_PERSON_ID
        stored = state.get('zemfira_policies')
        policies = {}
        flags = {}
        if stored is not None:
            # Read the named member even while removed; never filter retained
            # policy or state-flag data through the current roster.
            code = stored.policy_of(ZEMFIRA_PERSON_ID)
            flag = stored.flag_of(ZEMFIRA_PERSON_ID)
            if code is not None:
                policies[ZEMFIRA_PERSON_ID] = int(code)
            if flag is not None:
                flags[ZEMFIRA_PERSON_ID] = int(flag)
        session = {
            'camera': tuple(int(value) for value in movement.camera),
            'world_position': tuple(
                int(value) for value in movement.controlled.world_position),
            'float_world': tuple(movement.controlled.float_world),
            'cell': tuple(int(value) for value in movement.current_cell),
            'heading': int(movement.heading),
            'camera_follow_enabled': movement.camera_follow_enabled,
            'party_members': list(state['hero_party_members'] or ()),
            'session_overrides': dict(state['zemfira_session_state'] or {}),
            'policies': policies,
            'policy_flags': flags,
        }
        try:
            blobs = _rl5_checkpoint_resource_blobs(native_snapshot_id)
            path = _project_output_dir(checkpoint_path)
            length = _save_rl5_checkpoint(path, session, blobs)
        except (OSError, ValueError, KeyError) as error:
            checkpoint_status_label.configure(
                text='Checkpoint refused: %s' % error)
            return
        checkpoint_status_label.configure(
            text='Saved %d-byte calculated RL_5 session to %s (PORT_ONLY; not '
                 'a native save).' % (length, path))

    def load_rl5_checkpoint():
        nonlocal movement, player, entity_presentation, presentation
        if not rl5_checkpoint_load_ready():
            checkpoint_status_label.configure(
                text='Load refused: RL_5 must be settled at a synchronized '
                     'closed dialogue boundary; current session unchanged.')
            refresh_checkpoint_button()
            return

        try:
            path = _project_output_dir(checkpoint_path)
            candidate = _rl5_checkpoint_candidate(
                path, native_snapshot_id,
                (levels_pak, scripts_pak, sdb_pak))
            if entity_presentation is None:
                raise ValueError('the RL_5 actor presentation is unavailable')
            candidate_presentation = _prepare_rl5_entity_presentation(
                entity_presentation.binding, persons_pak, scripts_pak,
                candidate['movement'])
            candidate_delivery = DialogueDelivery(0, False)
            candidate_dialogue_presentation = DialoguePresentation(0)
        except Exception as error:
            checkpoint_status_label.configure(
                text='Load refused; the current RL_5 session and checkpoint '
                     'are unchanged: %s' % error)
            return

        if not rl5_checkpoint_load_ready():
            checkpoint_status_label.configure(
                text='Load refused: the RL_5 session left its synchronized '
                     'closed boundary during preparation; state unchanged.')
            return

        movement = candidate['movement']
        player = movement.controlled
        entity_presentation = candidate_presentation
        state['hero_party_members'] = candidate['party_members']
        state['zemfira_session_state'] = candidate['session_overrides']
        state['zemfira_policies'] = candidate['policies']
        state['zemfira_policy_result'] = None
        state['zemfira_decisions'] = candidate['decisions']
        state['zemfira_target'] = candidate['target']
        state['zemfira_target_camera'] = tuple(movement.camera)
        state['zemfira_save_rows'] = None
        state['zemfira_closed_reply'] = None
        state['zemfira_page'] = None
        state['dialogue_page'] = None
        state['dialogue_page_kind'] = None
        state['dialogue_index'] = None
        state['dialogue_error'] = None
        state['dialogue_delivery'] = candidate_delivery
        state['dialogue_reply_selected'] = False
        presentation = candidate_dialogue_presentation
        clear_dialogue_choice_buttons()
        hide_zemfira_dismiss_control()
        if viewport_command_notice_label is not None:
            viewport_command_notice_label.configure(text='')
            viewport_command_notice_label.pack_forget()
        update_follow_button()
        if route_control_button is not None:
            route_control_enabled = movement.route_world.frozen_occupancy_enabled
            route_control_button.configure(text=(
                'Disable frozen synthetic occupancy control'
                if route_control_enabled else
                'Enable frozen synthetic occupancy control (SW routes only)'))
        checkpoint_status_label.configure(
            text='Loaded calculated RL_5 session from %s (PORT_ONLY; '
                 'position, camera, party and named order restored; not a '
                 'native save/world load).' % path)
        refresh()
        refresh_scene_overview()
    def restart_rl5_scenario():
        nonlocal movement, player, entity_presentation, presentation
        if not rl5_checkpoint_load_ready():
            checkpoint_status_label.configure(
                text='Restart refused: RL_5 must be settled at a synchronized '
                     'closed dialogue boundary; current session unchanged.')
            refresh_checkpoint_button()
            return

        try:
            if entity_presentation is None:
                raise ValueError('the RL_5 actor presentation is unavailable')
            candidate = _rl5_fresh_restart_candidate(
                scene.name, native_snapshot_id,
                (levels_pak, scripts_pak, sdb_pak), persons_pak,
                entity_presentation.binding, movement)
        except Exception as error:
            checkpoint_status_label.configure(
                text='Restart refused; the current calculated RL_5 session '
                     'and checkpoint are unchanged: %s' % error)
            return

        if not rl5_checkpoint_load_ready():
            checkpoint_status_label.configure(
                text='Restart refused: the RL_5 session left its synchronized '
                     'closed boundary during preparation; state unchanged.')
            return

        movement = candidate['movement']
        player = movement.controlled
        entity_presentation = candidate['entity_presentation']
        presentation = candidate['dialogue_presentation']
        clear_dialogue_choice_buttons()
        hide_zemfira_dismiss_control()
        state.update(candidate['session_fields'])
        if viewport_command_notice_label is not None:
            viewport_command_notice_label.configure(text='')
            viewport_command_notice_label.pack_forget()
        update_follow_button()
        if route_control_button is not None:
            route_control_enabled = movement.route_world.frozen_occupancy_enabled
            route_control_button.configure(text=(
                'Disable frozen synthetic occupancy control'
                if route_control_enabled else
                'Enable frozen synthetic occupancy control (SW routes only)'))
        checkpoint_status_label.configure(
            text='Restarted the configured calculated RL_5 scenario '
                 '(PORT_ONLY; not native New Game/world reset). Checkpoint '
                 'bytes unchanged.')
        refresh()
        refresh_scene_overview()


    def placed_action_refusal(*, closed=False, original=False):
        """Admission from actual viewer state; no player repositioning."""
        if (state['done'] or state['scene_changed'] or state['walking']
                or state['inventory_visible'] or player is None):
            return 'requires a settled current scene with inventory hidden'
        if any(state[name] is not None for name in (
                'quest_window', 'global_map_window', 'trade_window',
                'save_window', 'save_scene_window', 'spell_window',
                'saved_owner_items_window', 'scene_overview_window')):
            return 'close secondary windows first'
        session = state['placed_session']
        if session is None and journey_panel['window'] is not None:
            session = journey_panel['session']
        journey_owned_l33 = (journey_panel['window'] is not None
                             and session is not None
                             and session.level.casefold() == 'l3_3')
        if session is None or (scene.name.casefold() != session.level.casefold()
                               and not journey_owned_l33):
            return 'the shared placed session does not match the current scene'
        if closed and (session.view is not None or state['placed_view'] is not None):
            return 'dismiss the open page first'
        if original:
            if session.identity() != {
                    'level': 'l10_1', 'target': [210, 125],
                    'area_key': 'RL_5', 'seed': 12345}:
                return 'return to the original l10_1 commander profile'
            try:
                row = placed_person_near_player()
            except Exception as exc:
                return 'commander source refused: %s' % exc
            if row is None or tuple(row[1]) != (210, 125):
                return 'walk back within commander reach before Save/Load'
        return None

    def placed_person_near_player():
        from placed_dialogue import nearest_placed_person
        from scene_render import PERSON_UNIT
        from sef_text import level_inhabitants
        return nearest_placed_person(
            level_inhabitants(levels_pak, scene.name),
            (int(player.x) // PERSON_UNIT[0], int(player.y) // PERSON_UNIT[1]),
            max_distance=6)

    def save_placed_session():
        session = state.get('placed_session')
        if session is None:
            return
        reason = placed_action_refusal(closed=True, original=True)
        if reason:
            checkpoint_status_label.configure(text='Save refused: %s.' % reason)
            return
        try:
            saved = session.save(checkpoint_path)
        except Exception as exc:
            checkpoint_status_label.configure(
                text='Save refused; live session unchanged: %s' % exc)
            return
        checkpoint_status_label.configure(
            text='Saved %d-byte calculated l10_1 Hero session to %s '
                 '(PORT_ONLY; not a native save).'
                 % (saved['bytes'], saved['path']))
        refresh_checkpoint_button()

    def load_placed_session():
        session = state.get('placed_session')
        if session is None:
            return
        reason = placed_action_refusal(closed=True, original=True)
        if reason:
            checkpoint_status_label.configure(text='Load refused: %s.' % reason)
            return
        try:
            session.resume(checkpoint_path)
        except Exception as exc:
            checkpoint_status_label.configure(
                text='Load refused; live l10_1 session unchanged: %s' % exc)
            return
        state['current_person_owner'] = session.hero_owner
        state['placed_view'] = None
        checkpoint_status_label.configure(
            text='Loaded calculated l10_1 Hero session from %s (PORT_ONLY; '
                 'not a native save).' % checkpoint_path)
        refresh_checkpoint_button()
        refresh()

    def dismiss_placed_page():
        if placed_session is not None:
            try:
                reason = placed_action_refusal()
                if reason:
                    raise PlacedSessionRefused(reason)
                placed_session.dismiss()
            except Exception as exc:
                state['placed_error'] = str(exc)
                set_port_status('Dismiss refused: %s' % exc)
                return
            state['current_person_owner'] = placed_session.hero_owner
        state['placed_view'] = None
        state['placed_error'] = None
        set_port_status('PORT_ONLY placed dialogue dismissed')
        refresh()

    def save_kotar_checkpoint():
        if not kotar_checkpoint_ready():
            checkpoint_status_label.configure(
                text='Checkpoint refused: session is not at a supported closed boundary.')
            return
        from kotar_checkpoint import KotarSessionCheckpoint, save_checkpoint

        updated_clock = state['game_clock'].update(
            int(time.monotonic() * 1000) & 0xffffffff)
        session = KotarSessionCheckpoint(
            scene.name.casefold(), state['dialogue_admission'],
            state['current_person_owner'], dict(state['script_state']),
            state['current_quests'], state['current_diary'], updated_clock,
            state['dialogue_delivery'], presentation.cached_id,
            presentation.mirror_id)
        try:
            blobs = _kotar_checkpoint_resource_blobs(
                levels_pak, scripts_pak, sdb_pak, items_pak,
                tuple(sorted({item.item_reference
                              for item in session.current_person_owner.current_owner.items})))
            path = _project_output_dir(checkpoint_path)
            length = save_checkpoint(path, session, blobs)
        except (OSError, ValueError, KeyError) as error:
            checkpoint_status_label.configure(
                text='Checkpoint refused: %s' % error)
            return
        state['game_clock'] = updated_clock
        checkpoint_status_label.configure(
            text='Saved %d-byte calculated session to %s (PORT_ONLY; not a native save).'
                 % (length, path))
        refresh_checkpoint_button()


    def load_kotar_checkpoint():
        if not kotar_checkpoint_ready():
            checkpoint_status_label.configure(
                text='Load refused: session is not at a supported closed boundary; '
                     'state unchanged.')
            return
        try:
            path = _project_output_dir(checkpoint_path)
            candidate = _kotar_checkpoint_candidate(
                path, int(time.monotonic() * 1000) & 0xffffffff)
            prepared = _prepare_kotar_checkpoint_replacement(
                scene.name, state, presentation, candidate)
        except (OSError, ValueError, KeyError) as error:
            checkpoint_status_label.configure(
                text='Load refused; current calculated session is unchanged: %s'
                     % error)
            return
        if not kotar_checkpoint_ready():
            checkpoint_status_label.configure(
                text='Load refused: session left the supported closed boundary; '
                     'state unchanged.')
            return
        old_buttons = (tuple(state['dialogue_choice_buttons'])
                       + tuple(state['kotar_dismiss_button']))
        _publish_kotar_checkpoint_replacement(state, presentation, prepared)
        for button in old_buttons:
            try:
                button.destroy()
            except tkinter.TclError:
                pass
        if dialogue_choice_frame is not None:
            dialogue_choice_frame.pack_forget()
        if kotar_dismiss_frame is not None:
            kotar_dismiss_frame.pack_forget()
        if deferred_command_label is not None:
            deferred_command_label.pack_forget()
        if state['inventory_visible']:
            inventory_status_label.configure(text=inventory_caption())
        update_quest_journal()
        refresh_kotar_admission_button()
        refresh_calculated_clock_controls()
        checkpoint_status_label.configure(
            text='Loaded calculated Kotar session from %s (PORT_ONLY; '
                 'player position/camera unchanged; not a native save/world '
                 'restore).' % path)
        refresh()
    def restart_kotar_scenario():
        if not kotar_checkpoint_ready():
            checkpoint_status_label.configure(
                text='Restart refused: session is not at a supported closed boundary.')
            return
        try:
            prepared = _prepare_fresh_kotar_restart(
                scripts_pak, sdb_pak, items_pak,
                int(time.monotonic() * 1000) & 0xffffffff)
        except (KeyError, OSError, UnicodeError, ValueError) as error:
            checkpoint_status_label.configure(
                text='Restart refused; the current earned session is unchanged: %s'
                     % error)
            return
        old_choice_buttons = tuple(state['dialogue_choice_buttons'])
        old_dismiss_buttons = tuple(state['kotar_dismiss_button'])
        if not _commit_fresh_kotar_restart(
                scene.name, state, presentation, prepared):
            checkpoint_status_label.configure(
                text='Restart refused; the current earned session is unchanged.')
            return
        close_quest_journal()
        for button in old_choice_buttons:
            button.destroy()
        for button in old_dismiss_buttons:
            button.destroy()
        kotar_dismiss_frame.pack_forget()
        if deferred_command_label is not None:
            deferred_command_label.pack_forget()
        if state['inventory_visible']:
            inventory_status_label.configure(text=inventory_caption())
        checkpoint_status_label.configure(
            text='Fresh calculated Kotar session prepared; choose Start to open '
                 'its initial page (PORT_ONLY; not a native world reset).')
        refresh_kotar_admission_button()
        refresh_calculated_clock_controls()
        refresh()


    def hide_kotar_dismiss_control():
        for button in state['kotar_dismiss_button']:
            button.destroy()
        state['kotar_dismiss_button'] = []
        state['kotar_dismiss_epoch'] = None
        kotar_dismiss_frame.pack_forget()

    def refresh_kotar_dismiss_control():
        if not _kotar_initial_dismissal_ready(
                scene.name, state, presentation):
            hide_kotar_dismiss_control()
            return
        callback_epoch = state['dialogue_callback_epoch']
        if (state['kotar_dismiss_button']
                and state['kotar_dismiss_epoch'] == callback_epoch):
            if not kotar_dismiss_frame.winfo_manager():
                pack_dialogue_control(kotar_dismiss_frame, fill='x')
            return
        hide_kotar_dismiss_control()
        button = tkinter.Button(
            kotar_dismiss_frame,
            text=('Dismiss unanswered initial Kotar page (PORT_ONLY; '
                  'audio may continue)'),
            command=lambda epoch=callback_epoch:
                dismiss_initial_kotar_dialogue(epoch))
        button.pack(side='left')
        state['kotar_dismiss_button'] = [button]
        state['kotar_dismiss_epoch'] = callback_epoch
        pack_dialogue_control(kotar_dismiss_frame, fill='x')

    def refresh_kotar_admission_button():
        if kotar_button is None:
            return
        mode = state['dialogue_admission']
        if mode is None and state['fresh_restart_pending']:
            available = _kotar_restart_start_ready(
                scene.name, state, presentation)
            kotar_button.configure(
                text=('Start fresh calculated Kotar scenario (PORT_ONLY)'
                      if available else
                      'Fresh Kotar start waits for synchronized closed delivery'),
                state='normal' if available else 'disabled')
        elif mode == 'closed_initial' and kotar_repeat_state_ready():
            kotar_button.configure(
                text='Open admitted retained-state Kotar repeat (calculated)',
                state='normal')
        elif mode == 'closed_initial':
            kotar_button.configure(
                text='Kotar repeat waits for exact retained state and empty quest queue',
                state='disabled')
        elif mode == 'closed_repeat':
            kotar_button.configure(
                text='Further Kotar repeat counts are unsupported',
                state='disabled')
        elif mode == 'dismissed_initial':
            available = _kotar_initial_reentry_ready(
                scene.name, state, presentation)
            kotar_button.configure(
                text=('Re-enter admitted initial Kotar page (PORT_ONLY)'
                      if available else
                      'Kotar initial re-entry waits for the closed delivery'),
                state='normal' if available else 'disabled')
        elif mode in ('initial', 'retained_repeat'):
            kotar_button.configure(
                text='Kotar calculated conversation active',
                state='disabled')
        elif state['scene_changed']:
            kotar_button.configure(
                text='Admitted dialogue belongs to prior scene; disabled',
                state='disabled')
        else:
            kotar_button.configure(
                text='Start admitted Kotar (packaged initial world state)',
                state='normal')
        refresh_kotar_dismiss_control()
        refresh_checkpoint_button()

    def receive_calculated_close(calculated):
        delivery = state['dialogue_delivery']
        if (delivery is None or presentation.closed
                or delivery.generation != presentation.cached_id):
            raise ValueError('calculated close lacks a synchronized active dialogue')
        closed_admission = state['dialogue_admission']
        from kotar_session import prepare_calculated_kotar_close
        transition = prepare_calculated_kotar_close(
            admission=closed_admission,
            delivery=delivery,
            calculated=calculated,
            clock=state['game_clock'],
            quests=state['current_quests'],
            catalog=quest_catalog,
            tick_ms=int(time.monotonic() * 1000))
        if presentation.receive(
                transition.close_header, lambda _record: None) != 'CLEARED':
            raise ValueError('calculated close header did not clear presentation')
        state['game_clock'] = transition.clock
        state['current_person_owner'] = transition.current_person_owner
        state['script_state'] = transition.script_state
        state['current_quests'] = transition.quests
        state['dialogue_delivery'] = transition.delivery
        state['dialogue_admission'] = transition.admission_phase
        clear_dialogue_choice_buttons()
        state['dialogue_index'] = None
        state['dialogue_page_kind'] = None
        state['dialogue_page'] = None
        state['dialogue_error'] = None
        if deferred_command_label is not None:
            if closed_admission == 'retained_repeat':
                deferred_command_label.configure(text=(
                    'Calculated retained-repeat reply closed the page and wrote '
                    'Kotar_povtor=2; it produced no item or quest commands. Native '
                    'reply selection/effects and further repeat counts remain '
                    'unsupported.'))
            else:
                deferred_command_label.configure(text=(
                    'Calculated MainQuest=%g and item grant. Quest requests queued: %d. '
                    'Calculated close prefix delivered through the presentation cache; '
                    'full Type12 payload and host/event-turn timing remain unsupported.'
                    % (state['script_state']['L1_Svetlograd_s1_MainQuest'],
                       transition.quests.notification_count)))
            pack_dialogue_control(deferred_command_label)
        if state['inventory_visible']:
            inventory_status_label.configure(text=inventory_caption())
        refresh_kotar_admission_button()
        refresh()
        # Do not drain within the VM or merely by opening the journal.
        root.after_idle(pull_quest_registrations)
    def dismiss_initial_kotar_dialogue(callback_epoch):
        if (callback_epoch != state['dialogue_callback_epoch']
                or not _kotar_initial_dismissal_ready(
                    scene.name, state, presentation)):
            return
        delivery = state['dialogue_delivery']
        next_delivery, header = delivery.dismiss_port_only()
        if presentation.receive(header, lambda _record: None) != 'CLEARED':
            return
        state['dialogue_delivery'] = next_delivery
        state['dialogue_admission'] = 'dismissed_initial'
        state['dialogue_index'] = None
        state['dialogue_page_kind'] = None
        state['dialogue_page'] = None
        state['dialogue_reply_selected'] = False
        state['dialogue_error'] = None
        clear_dialogue_choice_buttons()
        if deferred_command_label is not None:
            deferred_command_label.pack_forget()
        refresh_kotar_admission_button()
        refresh()

    def show_zemfira_dismiss_control():
        for button in state['zemfira_dismiss_button'] or ():
            button.destroy()
        state['zemfira_dismiss_button'] = []
        callback_epoch = state['dialogue_callback_epoch']
        button = tkinter.Button(
            zemfira_dismiss_frame,
            text=('Close calculated Земфира page (PORT_ONLY; the native close '
                  'policy of this dialogue was not recovered)'),
            command=lambda epoch=callback_epoch:
                dismiss_zemfira_dialogue(epoch))
        button.pack(side='left')
        state['zemfira_dismiss_button'] = [button]
        if not zemfira_dismiss_frame.winfo_manager():
            pack_dialogue_control(zemfira_dismiss_frame, fill='x')

    def hide_zemfira_dismiss_control():
        for button in state['zemfira_dismiss_button'] or ():
            button.destroy()
        state['zemfira_dismiss_button'] = []
        zemfira_dismiss_frame.pack_forget()

    def dismiss_zemfira_dialogue(callback_epoch):
        """Close only the calculated page that owns this callback epoch."""
        if not _dialogue_callback_epoch_is_current(
                callback_epoch, state['dialogue_callback_epoch']):
            return
        delivery = state['dialogue_delivery']
        if delivery is None or state['zemfira_page'] is None:
            return
        next_delivery, header = delivery.close()
        if presentation.receive(header, lambda _record: None) != 'CLEARED':
            return
        state['dialogue_delivery'] = next_delivery
        state['zemfira_page'] = None
        state['dialogue_page'] = None
        state['dialogue_page_kind'] = None
        state['dialogue_index'] = None
        clear_dialogue_choice_buttons()
        hide_zemfira_dismiss_control()
        refresh()

    def open_zemfira_dialogue():
        """Open the calculated Земфира initial page for the marked actor.

        The page is calculated from the exact packaged D143 graph and the
        persisted entry inputs of the configured RL_5 save. No captured page
        is replayed, no reply is offered, and an unsupported input fails
        closed without opening a page or mutating the session.
        """
        if movement is None or state['zemfira_target'] is None:
            state['dialogue_error'] = 'no supported target actor in this scene'
            refresh()
            return
        if not presentation.closed:
            return
        try:
            from dialogue_entry import configured_area_save_rows
            save_rows = configured_area_save_rows('RL_5')
            # A later entry consumes the SESSION state of the earlier
            # branch, not the persisted rows: the D143 root selects its
            # party page by L23_zevfira_povtor == 4, and reseeding the
            # persisted 10.0 would select the initial page instead.
            page = _calculated_zemfira_page(
                scripts_pak, sdb_pak, save_rows, last_phrase=0.0,
                state_overrides=state['zemfira_session_state'],
                party_members=state['hero_party_members'] or ())
        except ValueError as exc:
            state['dialogue_error'] = str(exc)
            refresh()
            return
        delivery = DialogueDelivery(0, True)
        next_delivery, header = delivery.page(page['keys'][0], page['keys'][1:])
        if presentation.receive(header, lambda _record: page) != 'DISPLAYED':
            state['dialogue_error'] = (
                'viewer cache rejected the calculated dialogue header')
            refresh()
            return
        state['dialogue_delivery'] = next_delivery
        state['zemfira_page'] = page
        state['zemfira_save_rows'] = save_rows
        # A later entry is a native tick as well: the production step
        # consumes the stored state flag again, so the decision of the
        # session is the consequence of the stored state and not of a
        # recomputed value.
        evaluate_zemfira_decisions(state)
        state['dialogue_page'] = page
        state['dialogue_page_kind'] = 'calculated'
        state['dialogue_index'] = 'zemfira_initial'
        state['dialogue_error'] = None
        # The page's own effects are part of the entry: the authored party
        # page adds Земфира back to the party and writes the native result.
        apply_zemfira_branch(state, page)
        show_dialogue_choice_buttons(page)
        show_zemfira_dismiss_control()
        refresh()

    def receive_calculated_zemfira_page(page):
        """Deliver a calculated Zemfira page through the existing producers."""
        apply_zemfira_branch(state, page)
        delivery = state['dialogue_delivery']
        if (delivery is None or delivery.generation != presentation.cached_id
                or presentation.closed):
            raise ValueError('calculated Zemfira page lacks a synchronized dialogue')
        next_delivery, header = delivery.page(page['keys'][0], page['keys'][1:])
        if presentation.receive(header, lambda _record: page) != 'DISPLAYED':
            raise ValueError('viewer cache rejected the calculated Zemfira header')
        state['dialogue_delivery'] = next_delivery
        state['zemfira_page'] = page
        state['dialogue_page'] = page
        state['dialogue_page_kind'] = 'calculated'
        state['dialogue_index'] = 'zemfira_initial'
        state['dialogue_error'] = None
        show_dialogue_choice_buttons(page)
        show_zemfira_dismiss_control()
        refresh()

    def close_calculated_zemfira_dialogue(calculated):
        """Close the calculated page through the existing delivery producer."""
        delivery = state['dialogue_delivery']
        if delivery is None or presentation.closed:
            raise ValueError('calculated Zemfira close lacks an active dialogue')
        next_delivery, close_header = delivery.close()
        if presentation.receive(close_header, lambda _record: None) != 'CLEARED':
            raise ValueError('calculated Zemfira close header did not clear the presentation')
        state['dialogue_delivery'] = next_delivery
        state['zemfira_page'] = None
        state['dialogue_page'] = None
        state['dialogue_page_kind'] = None
        state['dialogue_index'] = None
        state['dialogue_error'] = None
        state['zemfira_closed_reply'] = {
            'selected_reply_key': calculated.get('selected_reply_key'),
            'state_writes': calculated.get('state_writes', ()),
            'party_commands': calculated.get('party_commands', ()),
            'source': 'CSCRIPT_CALCULATED',
        }
        clear_dialogue_choice_buttons()
        hide_zemfira_dismiss_control()
        refresh()

    def select_calculated_zemfira_choice(selected_key):
        """Apply one authored reply through the existing script/delivery path.

        The reply is calculated from the packaged graph with the shown phrase
        and the selected reply key. A native reply selection was never
        observed, so the control is a calculated choice only.
        """
        page = state['zemfira_page']
        if (state['scene_changed'] or page is None
                or state['dialogue_page_kind'] != 'calculated'
                or state['dialogue_index'] != 'zemfira_initial'
                or selected_key not in page.get('selectable_keys', ())):
            return
        try:
            from dialogue_entry import native_reentry_state
            reentry = native_reentry_state(page['keys'], selected_key)
            calculated = _calculated_zemfira_page(
                scripts_pak, sdb_pak, state['zemfira_save_rows'],
                last_phrase=reentry['LastPhrase'],
                last_answer=reentry['LastAnswer'],
                state_overrides=state['zemfira_session_state'],
                party_members=state['hero_party_members'] or ())
        except ValueError as exc:
            state['dialogue_error'] = str(exc)
            refresh()
            return
        try:
            if calculated['close_requested']:
                # The close path does not apply the branch, so the closing
                # branch is applied exactly once here.
                apply_zemfira_branch(state, calculated)
                close_calculated_zemfira_dialogue(calculated)
            else:
                # The delivery path applies the branch itself, so it is NOT
                # applied again here.
                receive_calculated_zemfira_page(calculated)
        except ValueError as exc:
            state['dialogue_error'] = str(exc)
            refresh()

    def start_kotar_dialogue():
        if calculated_journey_available:
            return
        admission = state['dialogue_admission']
        fresh_restart = (
            admission is None and state['fresh_restart_pending'])
        if (not dialogue_pages or state['scene_changed']
                or admission not in (None, 'dismissed_initial', 'closed_initial')):
            return
        try:
            if admission in (None, 'dismissed_initial'):
                if fresh_restart:
                    if not _kotar_restart_start_ready(
                            scene.name, state, presentation):
                        return
                    next_delivery = _kotar_restart_delivery(
                        state['dialogue_delivery'], presentation, active=True)
                    initial_inputs = state['kotar_restart_inputs']
                elif admission is None:
                    if (state['dialogue_delivery'] is not None
                            or not presentation.closed):
                        return
                    next_delivery = DialogueDelivery(0, True)
                    initial_inputs = _kotar_initial_world_inputs(scripts_pak)
                else:
                    if not _kotar_initial_reentry_ready(
                            scene.name, state, presentation):
                        return
                    next_delivery = DialogueDelivery(
                        state['dialogue_delivery'].generation, True)
                    initial_inputs = _kotar_initial_world_inputs(scripts_pak)
                calculated = _initial_kotar_page(
                    levels_pak, sdb_pak, scene.name, dialogue_script_nodes,
                    initial_inputs, audio_player=audio_backend,
                    current_person_owner=state['current_person_owner'],
                    items_pak=items_pak)
                state['dialogue_delivery'] = next_delivery
                state['dialogue_reply_selected'] = False
                receive_calculated_kotar_page(calculated, required_index=0)
                if fresh_restart:
                    state['fresh_restart_pending'] = False
                    state['kotar_restart_inputs'] = None
                return
            if not kotar_repeat_state_ready():
                raise ValueError(
                    'retained Kotar repeat requires the calculated farewell state '
                    'and an empty quest queue')
            retained = dict(state['script_state'])
            retained.update({'LastPhrase': 0, 'LastAnswer': 0})
            calculated = _calculated_retained_kotar_repeat(
                levels_pak, sdb_pak, scene.name, dialogue_script_nodes, retained,
                audio_player=audio_backend,
                current_person_owner=state['current_person_owner'], items_pak=items_pak)
            receive_calculated_kotar_page(
                calculated, admission='retained_repeat')
        except ValueError as exc:
            state['dialogue_error'] = str(exc)
            refresh()

    def select_calculated_choice(selected_key, callback_epoch=None):
        if not _dialogue_callback_epoch_matches(
                callback_epoch, state['dialogue_callback_epoch']):
            return
        index = state['dialogue_index']
        page = state['dialogue_page']
        valid_index = _calculated_kotar_choice_index_allowed(
            index, state['dialogue_admission'])
        if (state['scene_changed']
                or state['dialogue_page_kind'] != 'calculated'
                or not valid_index
                or selected_key not in page.get('selectable_keys', ())):
            return
        try:
            calculated = _calculated_kotar_page(
                levels_pak, sdb_pak, scene.name, dialogue_script_nodes,
                {**page, 'script_state': state['script_state']},
                selected_reply_key=selected_key, audio_player=audio_backend,
                current_person_owner=state['current_person_owner'], items_pak=items_pak)
            state['dialogue_reply_selected'] = True
            if calculated['close_requested']:
                receive_calculated_close(calculated)
            else:
                receive_calculated_kotar_page(calculated)
        except ValueError as exc:
            state['dialogue_error'] = str(exc)
            refresh()
    def toggle_inventory():
        if calculated_journey_available:
            set_port_status('Inventory is in the calculated journey panel.')
            return
        if state['walking']:
            return
        show = not state['inventory_visible']
        try:
            play_ui_click(inventory_control)
        except NameError:
            pass
        if show:
            state['inventory_visible'] = True
            inventory_preview_image()
            inventory_status_label.configure(text=inventory_caption())
            pack_content(inventory_status_label)
            # The read-only Hero attribute sheet is shown by the SAME
            # ordinary control as the current owner's records, in its own
            # label, so selecting a record cannot overwrite it.
            refresh_hero_attribute_sheet()
            pack_content(hero_attribute_label)
            if training_wear:
                try_on_button.pack(fill='x')
            inventory_button.configure(
                text='Hide inventory preview (PORT_ONLY)')
        else:
            state['inventory_visible'] = False
            inventory_status_label.pack_forget()
            hero_attribute_label.pack_forget()
            try_on_button.pack_forget()
            inventory_button.configure(
                text='Show inventory preview (PORT_ONLY)')
        refresh()

    # The interactive equipment try-on (PORT_ONLY preview) for the three
    # supported slots. The trial set is TryOnSession's own records; the
    # loaded save snapshot stays READ_ONLY and nothing here touches the
    # skirmish or the map.
    from training_tryon import (SLOT_ORDER, TryOnError, TryOnPoses,
                                TryOnSession, trial_entries)
    from training_wear import wear_pak, worn_layer_set
    from item_labels import load_item_labels
    from wear_slots import load_wear_slots
    from wear_resource import resource_directories
    try_on_state = {'window': None, 'session': None, 'generation': 0,
                    'image': None, 'label': None, 'status': None,
                    'slots': {}, 'backpack': None, 'labels': None,
                    'poses': None, 'full_entries': None}

    def close_try_on(reason=None):
        box = try_on_state
        if box.get('session') is not None:
            box['session'].close()
        if box.get('window') is not None:
            try:
                box['window'].destroy()
            except tkinter.TclError:
                pass
        box.update({'window': None, 'session': None, 'image': None,
                    'label': None, 'status': None, 'slots': {},
                    'backpack': None, 'labels': None, 'poses': None,
                    'full_entries': None})
        box['generation'] += 1
        return reason

    def try_on_guarded(generation, action):
        def call():
            if try_on_state['generation'] != generation:
                try:
                    inventory_status_label.configure(
                        text='Try-on refused: this control belongs to a '
                             'closed try-on session.')
                except tkinter.TclError:
                    pass
                return
            action()
        return call

    def try_on_layers():
        session = try_on_state['session']
        wear = wear_pak()
        return worn_layer_set(session.worn, try_on_state['labels'],
                              load_wear_slots(),
                              resource_directories(wear)), wear

    def try_on_refresh():
        box = try_on_state
        session = box.get('session')
        if session is None or box.get('window') is None:
            return
        active = session.active()
        try:
            entries, wear = try_on_layers()
            expected = trial_entries(box['full_entries'], active)
            if entries != expected:
                raise TryOnError('the worn layer join differs from the trial '
                                 'subset', worn=list(entries),
                                 subset=list(expected))
            entry = box['poses'].get(active)
        except Exception as exc:
            box['status'].configure(
                text='Try-on refused: %s; the previous pose and lists are '
                     'kept, the action can be retried.' % exc)
            return
        from PIL import Image, ImageTk
        pose = entry['pose']
        zoom = 3
        photo = ImageTk.PhotoImage(
            pose.resize((pose.width * zoom, pose.height * zoom),
                        Image.NEAREST))
        box['label'].configure(image=photo)
        box['label'].image = photo
        box['image'] = photo
        window = box['window']
        window.try_on_image = photo
        window.try_on_pose = pose
        window.try_on_original = entry['original']
        window.try_on_diff = entry['diff']
        window.try_on_session = session
        window.try_on_timings = box['poses'].timings
        labels = box['labels'] or {}
        for slot in SLOT_ORDER:
            row = box['slots'][slot]
            worn_row = session.slot_row(slot)
            move = session.taken(slot)
            if worn_row is not None:
                index, record, resolved = worn_row
                row['label'].configure(
                    text='%s (%s): %s %s - "%s" | worn record %d, uid %d, x%d'
                    % (slot.capitalize(), resolved.get('kind'),
                       resolved.get('group'), resolved.get('tech'),
                       resolved.get('lit') or '?', index,
                       record.item_reference, record.amount))
                row['button'].configure(text='Remove %s item' % slot,
                                        state='normal')
            elif move is not None:
                record = move['record']
                label = labels.get(record.item_reference) or {}
                row['label'].configure(
                    text='%s: "%s" is in the trial backpack | origin worn '
                         'record %d, uid %d'
                    % (slot.capitalize(), label.get('lit') or '?',
                       move['origin'], record.item_reference))
                row['button'].configure(
                    text='Put the same %s item back' % slot, state='normal')
            else:
                row['label'].configure(
                    text='%s: no unique worn record in this slot' % slot)
                row['button'].configure(text='Remove %s item' % slot,
                                        state='disabled')
        box['backpack'].delete(0, 'end')
        for index, record in enumerate(session.backpack):
            label = labels.get(record.item_reference) or {}
            box['backpack'].insert(
                'end', '%d. %s | uid %d | kind %d | x%d | cond %d | flags %d'
                % (index, label.get('lit') or '?', record.item_reference,
                   record.kind, record.amount, record.condition,
                   record.flags))
        box['buttons']['reset'].configure(
            state='normal' if active else 'disabled')
        diff = entry['diff']
        box['status'].configure(
            text='PORT_ONLY try-on: %d worn, %d in the trial backpack; '
                 'removed %s. %d admissible layer order(s), %d changed '
                 'pixel(s). This trial set does not affect combat, the '
                 'save, stats or the map.'
                 % (len(session.worn), len(session.backpack),
                    ', '.join(active) or 'nothing',
                    len(diff['orders_trial']), diff['changed_pixels']))

    def try_on_take(slot):
        session = try_on_state.get('session')
        try:
            if session is None:
                raise TryOnError('no open try-on session')
            session.take(slot)
        except TryOnError as exc:
            try_on_state['status'].configure(
                text='Try-on refused: %s (%s)' % (exc.reason, exc.detail))
            return
        try_on_refresh()

    def try_on_put_back(slot):
        session = try_on_state.get('session')
        try:
            if session is None:
                raise TryOnError('no open try-on session')
            session.put_back(slot)
        except TryOnError as exc:
            try_on_state['status'].configure(
                text='Try-on refused: %s (%s)' % (exc.reason, exc.detail))
            return
        try_on_refresh()

    def try_on_toggle(slot):
        """The slot button's action: remove when worn, return when taken."""
        session = try_on_state.get('session')
        if session is None:
            return
        if session.taken(slot) is None:
            try_on_take(slot)
        else:
            try_on_put_back(slot)

    def try_on_reset():
        session = try_on_state.get('session')
        if session is None:
            return
        session.reset()
        try_on_refresh()

    def open_try_on():
        if not training_wear:
            inventory_status_label.configure(
                text='Try-on is available only in --training-mode full.')
            return
        worn = tuple(state.get('saved_worn') or ())
        wallet = state.get('saved_wallet')
        sha = state.get('saved_save_sha256')
        from training_wear import TRAINED_SAVE_SHA256
        if sha != TRAINED_SAVE_SHA256:
            inventory_status_label.configure(
                text='Try-on refused: the loaded save is not the verified '
                     'training snapshot (sha %s).'
                     % ((sha or 'none')[:12],))
            return
        if wallet is None or not worn:
            inventory_status_label.configure(
                text='Try-on refused: load the verified save first.')
            return
        close_try_on('reopened')
        labels = load_item_labels()
        wear = wear_pak()
        slots_table = load_wear_slots()
        directories = resource_directories(wear)
        session = TryOnSession(worn, wallet.items, labels=labels,
                               slots=slots_table, directories=directories)
        full_entries = worn_layer_set(worn, labels, slots_table,
                                      directories)
        generation = try_on_state['generation']
        try_on_state.update({'session': session, 'labels': labels,
                             'full_entries': full_entries,
                             'poses': TryOnPoses(wear, full_entries)})
        window = tkinter.Toplevel(root)
        window.title('Equipment try-on (PORT_ONLY)')
        window.geometry('800x680')
        tkinter.Label(
            window, justify='left', wraplength=740,
            text='PORT_ONLY try-on preview: the trial set is local to this '
                 'window. The save snapshot is READ_ONLY; combat, stats and '
                 'the map appearance are not changed.').pack(
                     fill='x', padx=8, pady=4)
        body = tkinter.Frame(window)
        body.pack(fill='both', expand=True, padx=8)
        image_column = tkinter.Frame(body)
        image_column.pack(side='left', anchor='n')
        label = tkinter.Label(image_column, anchor='n')
        label.pack()
        right = tkinter.Frame(body)
        right.pack(side='left', fill='both', expand=True, padx=(8, 0))
        # The guarded callables are kept on the window so a late call can be
        # made after the session was closed or replaced.
        callbacks = {slot: try_on_guarded(
            generation, lambda chosen=slot: try_on_toggle(chosen))
            for slot in SLOT_ORDER}
        callbacks['reset'] = try_on_guarded(generation, try_on_reset)
        slot_rows = {}
        for slot in SLOT_ORDER:
            row_frame = tkinter.Frame(right)
            row_frame.pack(fill='x', pady=1)
            slot_label = tkinter.Label(row_frame, justify='left',
                                       wraplength=300, anchor='w')
            slot_label.pack(side='left', fill='x', expand=True)
            slot_button = tkinter.Button(
                row_frame, text='Remove %s item' % slot, width=24,
                command=callbacks[slot])
            slot_button.pack(side='right')
            slot_rows[slot] = {'label': slot_label, 'button': slot_button}
        tkinter.Label(right, text='Try-on backpack (local copy)',
                      anchor='w').pack(fill='x')
        list_frame = tkinter.Frame(right)
        list_frame.pack(fill='both', expand=True)
        scroll = tkinter.Scrollbar(list_frame)
        scroll.pack(side='right', fill='y')
        backpack = tkinter.Listbox(list_frame, height=12, width=52,
                                   yscrollcommand=scroll.set)
        backpack.pack(side='left', fill='both', expand=True)
        scroll.configure(command=backpack.yview)
        buttons = tkinter.Frame(right)
        buttons.pack(fill='x', pady=4)
        reset_button = tkinter.Button(
            buttons, text='Reset try-on', command=callbacks['reset'])
        reset_button.pack(side='left')
        close_button = tkinter.Button(
            buttons, text='Close try-on',
            command=lambda: close_try_on('window closed'))
        close_button.pack(side='left', padx=(8, 0))
        status = tkinter.Label(window, justify='left', wraplength=780,
                               anchor='w')
        status.pack(fill='x', padx=8, pady=4)
        try_on_state.update({'window': window, 'label': label,
                             'backpack': backpack, 'status': status,
                             'slots': slot_rows,
                             'buttons': {'reset': reset_button}})
        window.try_on_buttons = dict(
            {'reset': reset_button, 'close': close_button},
            **{slot: row['button'] for slot, row in slot_rows.items()})
        window.try_on_status = status
        window.try_on_backpack = backpack
        window.try_on_callbacks = callbacks
        window.protocol('WM_DELETE_WINDOW',
                        lambda: close_try_on('window closed'))
        try_on_refresh()

    def quit_viewer():
        state['done'] = True
        nonlocal fitted_display_refresh_id
        if fitted_display_refresh_id is not None:
            root.after_cancel(fitted_display_refresh_id)
            fitted_display_refresh_id = None
        refresh_calculated_clock_controls()
        after_id = state.get('clock_after_id')
        if after_id is not None:
            try:
                root.after_cancel(after_id)
            except tkinter.TclError:
                pass
            state['clock_after_id'] = None
        movement_id = state.get('movement_after_id')
        if movement_id is not None:
            try:
                root.after_cancel(movement_id)
            except tkinter.TclError:
                pass
            state['movement_after_id'] = None
        refresh()
    def step_port_player(dx, dy):
        if state['done'] or state['walking'] or player is None:
            return False
        moved = bool(player.step(dx, dy))
        if moved:
            refresh()
        return moved

    def walk_to_l32_target():
        """Move the installed Player along the bounded p344 ordinary path.

        The producer starts from the exact installed entry and never changes
        seed, footprint or scene. A wrong installation or unavailable path
        refuses before any player, page or committed-state mutation.
        """
        context = state.get('installed_port_context')
        if (player is None or scene.name.casefold() != 'l3_2'
                or context is None
                or context.get('scene', '').casefold() != 'l3_2'
                or context.get('entry') != {
                    'name': 'L3_2_e_L3_1', 'x': 24, 'y': 154,
                    'direction': 7}):
            set_port_status('PORT_ONLY refusal: no exact installed L3_2 '
                            'target-admission context')
            refresh()
            return False
        from walk_admission import l32_target_path
        result = l32_target_path(levels_pak)
        if result['status'] != 'PACKAGED':
            set_port_status('PORT_ONLY refusal: p344 path %s '
                            '(visited=%s, limit=%s)'
                            % (result['status'], result.get('visited'),
                               result.get('limit')))
            refresh()
            return False
        for x, y in result['path']:
            player.x, player.y = x, y
            update_port_proximity()
        state['l32_target_path'] = {
            'status': result['status'], 'steps': result['steps'],
            'visited': result['visited'], 'limit': result['limit'],
            'start': list(result['start']),
            'end': list(result['path'][-1])}
        set_port_status('PORT_ONLY: followed %d ordinary steps to the pinned '
                        'L3.2 target from the installed entry.'
                        % result['steps'])
        refresh()
        return True


    def run_port_only_scene_switch():
        nonlocal scene, player, viewport_size, sef_inventory_records
        nonlocal static_hud_layer, port_only_seed, port_only_text
        nonlocal travel_edge, travel_button
        if (travel_edge is None or state['scene_changed'] or state['done']
                or state['walking'] or state['inventory_visible']):
            return
        placed = state.get('placed_view')
        if placed is not None and placed.get('kind') != 'placed_close':
            state['travel_status'] = (
                'PORT_ONLY refusal: close the current placed dialogue before travel')
            viewport_status_label.configure(text=state['travel_status'])
            refresh()
            return
        if not presentation.closed:
            return
        if any(state[name] is not None for name in (
                'global_map_window', 'trade_window', 'save_window',
                'save_scene_window', 'spell_window',
                'saved_owner_items_window')):
            return
        from travel import (exact_l31_l33_handoff, exact_l32_l31_handoff,
                            exact_t38_handoff, load_destination_scene)
        handoff = None
        try:
            if scene.name.casefold() == 'l3_1':
                helper = (exact_l31_l33_handoff
                          if travel_edge.entry == 'L3_3_e_L3_1'
                          else exact_t38_handoff)
                handoff = helper(
                    levels_pak, travel_edge, scripts_pak=scripts_pak,
                    persons_pak=persons_pak)
                destination = handoff['scene']
            elif scene.name.casefold() == 'l3_2':
                handoff = exact_l32_l31_handoff(
                    levels_pak, travel_edge, scripts_pak=scripts_pak,
                    persons_pak=persons_pak)
                destination = handoff['scene']
            else:
                destination = load_destination_scene(
                    levels_pak, travel_edge, scripts_pak=scripts_pak,
                    persons_pak=persons_pak)
            staged_seed = staged_text = None
            staged_eligible = False
            staged_person_count = staged_inventory = None
            if handoff is not None:
                from interaction import dialogue_for_level
                staged_person_count = len(destination.persons)
                staged_inventory = [
                    person for person in destination.persons
                    if person.get('scr_inv')]
                staged_eligible = _port_only_eligible(
                    destination.name.casefold(), scripts_pak)
                if staged_eligible:
                    staged_seed = _approachable(destination)
                    staged_text = (() if staged_seed is None else
                                   dialogue_for_level(
                                       scripts_pak,
                                       destination.name.casefold()))
                else:
                    staged_text = ()
        except (ValueError, KeyError, OSError) as exc:
            state['travel_status'] = (
                'PORT_ONLY refusal: exact travel handoff rejected before mutation '
                '(%s).' % exc)
            viewport_status_label.configure(text=state['travel_status'])
            refresh()
            return
        origin_name = scene.name.casefold()
        scene = destination
        state['placed_view'] = None
        state['placed_error'] = None
        state['l32_reentry_context'] = None
        # L3_1 uses the one source-backed exact edge and publishes a supported
        # non-null actor at L3_2_e_L3_1. Other edges remain resource-only.
        player = handoff['player'] if handoff is not None else None
        sef_inventory_records = (
            staged_inventory if handoff is not None else
            [person for person in scene.persons if person.get('scr_inv')])
        if handoff is not None:
            state['travel_reads'] = dict(handoff.get('reads') or {})
            port_only_seed = staged_seed
            port_only_text = staged_text
            state['installed_port_context'] = {
                'scene': scene.name, 'entry': handoff['entry'],
                'actor_position': list(handoff['actor_position']),
                'seed': None if port_only_seed is None else
                        {'x': port_only_seed['x'],
                         'y': port_only_seed['y']},
                'dialogue_lines': len(port_only_text),
                'person_count': staged_person_count,
            }
            if PORT_INSTALL_OBSERVER is not None:
                PORT_INSTALL_OBSERVER(state, scene, player, {
                    'step': step_port_player, 'pan': pan_viewport,
                    'approach': run_port_only_approach,
                    'placed': open_placed_here, 'viewport': viewport,
                    'walk_target': walk_to_l32_target,
                    'reply': choose_placed_reply_by_number,
                    'on_key': on_key,
                    'on_key_release': on_dialogue_key_release})
        state['scene_changed'] = True
        hide_kotar_dismiss_control()
        state['current_person_owner'] = None
        disable_quest_session()
        if scene.entry_point is None:
            state['travel_status'] = (
                'PORT_ONLY: loaded packaged destination %s from %s; native '
                'hover trigger and map dispatch were not executed, and entry '
                '%s has no matching packaged points_entrance record.'
                % (scene.name, travel_edge.script_name, travel_edge.entry))
        else:
            point = scene.entry_point
            state['travel_status'] = (
                'PORT_ONLY: loaded packaged destination %s from %s; entry %s '
                'resolves to Server spawn input cell (%d,%d), direction enum '
                '%d. %s Native occupancy adjustment, player actor creation or '
                'repositioning by the game, pixel projection, and persistence '
                'are not simulated.'
                % (scene.name, travel_edge.script_name, point.name,
                   point.x, point.y, point.direction,
                   'A supported non-null port Player is published at the '
                   'packaged entry; native actor identity is UNKNOWN.'
                   if handoff is not None else
                   'No port Player is published for this resource-only switch.'))
        state['dialogue_index'] = None
        state['dialogue_page_kind'] = None
        state['dialogue_page'] = None
        state['dialogue_error'] = None
        clear_dialogue_choice_buttons()
        if deferred_command_label is not None:
            deferred_command_label.pack_forget()
        if audio_status_label is not None:
            audio_status_label.pack_forget()
        if dialogue_notice_label is not None:
            dialogue_notice_label.pack_forget()
        close_trade_preview()
        close_save_browser()
        close_global_map_preview()
        close_spell_effect_preview()
        static_hud_layer = None
        if static_hud_notice is not None:
            static_hud_notice.configure(
                text='Destination HUD/state is not recovered; source HUD not carried.')
        if kotar_button is not None:
            kotar_button.configure(
                text='Kotar checkpoint belongs to L1_3; disabled',
                state='disabled')
        if kotar_notice_label is not None:
            kotar_notice_label.pack_forget()
        inventory_button.configure(
            text='Actor inventory unknown after scene switch',
            state='disabled')
        viewport_size = (scene.width // scale, scene.height // scale)
        _crop_width, _crop_height, max_x, max_y = viewport_geometry(
            viewport_size)
        viewport['offset'] = (max_x // 2, max_y // 2)
        viewport_status_label.configure(text=state['travel_status'])
        root.title(
            'zlato2re port viewer — %s [%s]'
            % (scene.name,
               'PORT_ONLY SUPPORTED PLAYER; NATIVE ACTOR UNKNOWN'
               if handoff is not None else
               'PORT_ONLY ENTRY RECORD; NO ACTOR'))
        travel_button.configure(
            text='Destination scene and entry record resolved',
            state='disabled')
        if destination.name.casefold() == 'l3_2' and l32_return_edge is not None:
            travel_edge = l32_return_edge
            state['scene_changed'] = False
            travel_button.configure(
                text=('PORT_ONLY: return to %s via %s'
                      % (travel_edge.target_level,
                         travel_edge.script_name)),
                state='normal')
        elif (origin_name == 'l3_2'
              and destination.name.casefold() == 'l3_1'
              and l31_l33_edge is not None):
            travel_edge = l31_l33_edge
            state['scene_changed'] = False
            travel_button.configure(
                text=('PORT_ONLY: go to %s via %s'
                      % (travel_edge.target_level,
                         travel_edge.script_name)),
                state='normal')
        refresh()


    def run_port_only_approach():
        if not port_only_mode or state['walking']:
            return
        if placed_session is not None:
            set_port_status('Use ordinary arrow steps; commander admission uses '
                            'the current player position, not the placement replay.')
            return
        context = state.get('installed_port_context')
        if (scene.name.casefold() == 'l3_2' and player is not None
                and context is not None
                and context.get('scene', '').casefold() == 'l3_2'
                and context.get('entry') == {
                    'name': 'L3_2_e_L3_1', 'x': 24, 'y': 154,
                    'direction': 7}):
            from walk_admission import l32_target_path_from_current
            start = (player.x, player.y)
            result = l32_target_path_from_current(levels_pak, start)
            if result['status'] != 'PACKAGED':
                set_port_status('PORT_ONLY refusal: p344 path %s from current '
                                'position (visited=%s, limit=%s)'
                                % (result['status'], result.get('visited'),
                                   result.get('limit')))
                refresh()
                return
            for x, y in result['path'][1:]:
                dx = (x > player.x) - (x < player.x)
                dy = (y > player.y) - (y < player.y)
                if not player.step(dx, dy) or player.blocked(player.x, player.y):
                    player.x, player.y = start
                    set_port_status('PORT_ONLY refusal: ordinary step blocked '
                                    'on the pinned p344 path; position restored')
                    refresh()
                    return
                update_port_proximity()
            state['l32_target_path'] = {
                'status': result['status'], 'steps': result['steps'],
                'visited': result['visited'], 'limit': result['limit'],
                'start': list(result['start']),
                'end': [player.x, player.y]}
            set_port_status('PORT_ONLY: %d ordinary Player steps from the '
                            'current position to the pinned L3.2 target.'
                            % result['steps'])
            refresh()
            return True
        if scene.name.casefold() == 'l3_2' and player is not None:
            set_port_status('PORT_ONLY refusal: stale L3_2 installation context; '
                            'no generic placement replay is admitted')
            refresh()
            return False

        if (scene.name.casefold() == 'l3_3' and player is not None
                and context is not None
                and context.get('scene', '').casefold() == 'l3_3'
                and context.get('entry') == {
                    'name': 'L3_3_e_L3_1', 'x': 157, 'y': 38,
                    'direction': 5}):
            from walk_admission import l33_target_path_from_current
            start = (player.x, player.y)
            result = l33_target_path_from_current(levels_pak, start)
            if result['status'] != 'PACKAGED':
                set_port_status('PORT_ONLY refusal: p333 path %s from current '
                                'position (visited=%s, limit=%s)'
                                % (result['status'], result.get('visited'),
                                   result.get('limit')))
                refresh()
                return False
            last_good = (player.x, player.y)
            for x, y in result['path'][1:]:
                dx = (x > player.x) - (x < player.x)
                dy = (y > player.y) - (y < player.y)
                attempted = (player.x, player.y)
                stepped = player.step(dx, dy)
                if not stepped or player.blocked(player.x, player.y):
                    player.x, player.y = attempted
                    state['l33_rollback'] = {
                        'attempted_from': list(attempted),
                        'restored': list(attempted),
                        'last_good': list(last_good),
                        'route_start': list(result['start']),
                    }
                    set_port_status('PORT_ONLY refusal: ordinary step blocked '
                                    'on the pinned p333 path; immediate pre-step '
                                    'position restored')
                    refresh()
                    return False
                last_good = (player.x, player.y)
                update_port_proximity()
            state['l33_target_path'] = {
                'status': result['status'], 'steps': result['steps'],
                'visited': result['visited'], 'limit': result['limit'],
                'start': list(result['start']), 'end': [player.x, player.y]}
            set_port_status('PORT_ONLY: %d ordinary Player steps from the '
                            'current position to the pinned L3.3 P333.'
                            % result['steps'])
            refresh()
            return True


        if port_only_seed is None:
            set_port_status(
                'PORT_ONLY refusal: current %s area has no supported approach '
                'context; stale placement input was cleared before mutation.'
                % scene.name)
            refresh()
            return
        path, hit = walk_from_outside_reach(scene, port_only_seed)
        if not path or hit is None:
            raise RuntimeError('PORT_ONLY approach path did not reach a placement')
        if (hit['x'], hit['y']) != (
                port_only_seed['x'], port_only_seed['y']):
            raise RuntimeError('PORT_ONLY approach reached a different placement')
        from interaction import REACH
        steps = (REACH + 24) // Player.STEP
        player.x = port_only_seed['x'] + steps * Player.STEP
        player.y = port_only_seed['y']
        state['port_only_active'] = False
        state['port_only_speaker'] = None
        state['walking'] = True
        set_port_status(
            'PORT_ONLY: replaying the existing outside-to-placement walk; '
            'movement and proximity are heuristics.')
        refresh()

        def animate(index):
            if state['done']:
                state['walking'] = False
                return
            if index >= len(path):
                state['walking'] = False
                if not state['port_only_active']:
                    raise RuntimeError(
                        'PORT_ONLY walk ended without the proximity trigger')
                refresh()
                return
            player.x, player.y = path[index]
            update_port_proximity()
            refresh()
            root.after(180, lambda: animate(index + 1))

        animate(0)

    def journal_action_context_allowed():
        # Keyboard Journal actions depend on session state, not native HUD art.
        if calculated_journey_available:
            return False
        secondary_window_open = any(state[name] is not None for name in (
            'global_map_window', 'trade_window', 'save_window',
            'save_scene_window', 'spell_window', 'saved_owner_items_window'))
        return _journal_hud_action_allowed(
            scene.name, state, presentation.closed, secondary_window_open)

    def _overview_click_context_allowed():
        if presentation is not None and not presentation.closed:
            return False
        if state.get('scene_changed') or state.get('inventory_visible'):
            return False
        if state.get('dialogue_page') is not None or state.get('dialogue_index') is not None:
            return False
        competing = any(state[name] is not None for name in (
            'quest_window', 'global_map_window', 'trade_window', 'save_window',
            'save_scene_window', 'spell_window', 'saved_owner_items_window'))
        if competing:
            return False
        return True

    dialogue_choice_button_metadata = []
    held_dialogue_digits = set()

    def dialogue_choice_keyboard_context_allowed():
        index = state['dialogue_index']
        page = state['dialogue_page']
        delivery = state['dialogue_delivery']
        secondary_window_open = any(state[name] is not None for name in (
            'quest_window', 'global_map_window', 'trade_window', 'save_window',
            'save_scene_window', 'spell_window', 'saved_owner_items_window'))
        if scene.name.casefold() == 'rl_5' and (
                not root_alive()
                or movement is None
                or movement.moving
                or movement.turning
                or (movement.destination is not None
                    and movement.current_cell != movement.destination)
                or movement.route_error is not None
                or state['zemfira_page'] is not page
                or state['dialogue_error'] is not None):
            return False
        return (
            (display_fit_mode or scene.name.casefold() == 'rl_5')
            and _dialogue_choice_keyboard_index_allowed(
                scene.name, index, state['dialogue_admission'])
            and not state['done']
            and not state['scene_changed']
            and not state['walking']
            and not state['inventory_visible']
            and not secondary_window_open
            and state['dialogue_page_kind'] == 'calculated'
            and (_dialogue_choice_for_digit(page, 1) is not None
                 or _dialogue_choice_for_digit(page, 2) is not None)
            and isinstance(page, dict)
            and bool(state['dialogue_choice_buttons'])
            and dialogue_choice_frame is not None
            and bool(dialogue_choice_frame.winfo_manager())
            and not presentation.closed
            and presentation.unsupported is None
            and presentation.content is page
            and delivery is not None
            and delivery.active
            and delivery.generation == presentation.cached_id
            and delivery.generation == presentation.mirror_id)


    def open_placed_here():
        """Open the placed person nearest the player (PORT_ONLY viewer join).

        The target comes from the level record, the page from the shared entry,
        and the hero's values from the same configured save. Nothing is
        invented: a missing value raises and is reported in the status line.
        """
        import placed_dialogue
        import dialogue_entry
        import hashlib
        from dialogue_entry import (DialogueEntryError,
                                    configured_area_hero_skills,
                                    configured_area_save_inputs,
                                    configured_session_inputs,
                                    level_person_names)
        from scene_render import PERSON_UNIT

        if not port_only_mode or player is None or scene is None:
            set_port_status('placed dialogue needs the PORT_ONLY level viewer')
            return
        if state.get('placed_session') is not None:
            try:
                reason = placed_action_refusal(closed=True)
                if reason:
                    raise PlacedSessionRefused(reason)
                row = placed_person_near_player()
                if row is None:
                    raise PlacedSessionRefused('nobody is placed within reach')
                view = placed_session.select_speaker(*row[1])
            except Exception as exc:
                state['placed_error'] = str(exc)
                set_port_status('placed dialogue: %s' % exc)
                refresh()
                return
            if placed_session.view is None:
                state['placed_view'] = None
                set_port_status('placed dialogue: the authored conversation closed')
                refresh()
                return
            state['placed_view'] = placed_session.view
            state['placed_error'] = None
            state['current_person_owner'] = state['placed_session'].hero_owner
            audio_note = play_view_audio(view)
            set_port_status(
                'PORT_ONLY placed dialogue: %s (%s), page %d, %d replies. '
                'Digits choose a reply; Escape dismisses.%s'
                % (view['display_name'], view['person_id'], view['phrase_key'],
                   len(view['reply_keys']), audio_note))
            refresh()
            return
        area = scene.name.casefold()
        context = state.get('installed_port_context')
        if area == 'l3_2':
            if (context is None or context.get('scene', '').casefold() != 'l3_2'
                    or context.get('entry') != {
                        'name': 'L3_2_e_L3_1', 'x': 24, 'y': 154,
                        'direction': 7}):
                state['placed_view'] = None
                state['placed_error'] = 'stale L3_2 installation context'
                set_port_status('PORT_ONLY refusal: %s' % state['placed_error'])
                refresh()
                return
            area_key = 'L3_1'
        elif area == 'l3_3':
            if (context is None or context.get('scene', '').casefold() != 'l3_3'
                    or context.get('entry') != {
                        'name': 'L3_3_e_L3_1', 'x': 157, 'y': 38,
                        'direction': 5}):
                state['placed_view'] = None
                state['placed_error'] = 'stale L3_3 installation context'
                set_port_status('PORT_ONLY refusal: %s' % state['placed_error'])
                refresh()
                return
            area_key = 'L3_1'
        elif area == 'rl_5':
            area_key = 'RL_5'
        else:
            state['placed_view'] = None
            state['placed_error'] = (
                'no supported current-area placed-session reader for %s'
                % scene.name)
            set_port_status('PORT_ONLY refusal: %s' % state['placed_error'])
            refresh()
            return
        previous_view = state.get('placed_view')
        state_overrides = None
        if area == 'l3_3':
            committed = state.get('committed_overrides') or {}
            if committed and committed.get('shantazhist_povtor') == 3.0:
                state_overrides = {'shantazhist_povtor': 3.0}
            elif committed and set(committed) != {'podstrekatel_povtor'}:
                state['placed_view'] = None
                state['placed_error'] = 'invalid L3_3 committed overrides'
                set_port_status('PORT_ONLY refusal: %s' % state['placed_error'])
                refresh()
                return
        elif area == 'l3_2':
            committed = state.get('committed_overrides') or {}
            reentry = state.get('l32_reentry_context')
            if committed or reentry is not None:
                if (set(committed) != {'podstrekatel_povtor'}
                        or committed.get('podstrekatel_povtor') != 3.0
                        or not isinstance(reentry, dict)
                        or set(reentry) != {'LastPhrase', 'LastAnswer', 'item'}
                        or reentry.get('LastPhrase') != 16871.0
                        or reentry.get('LastAnswer') != 2803.0
                        or reentry.get('item') != 1.0):
                    state['placed_view'] = None
                    state['placed_error'] = (
                        'invalid L3_2 committed re-entry context')
                    set_port_status('PORT_ONLY refusal: %s'
                                    % state['placed_error'])
                    refresh()
                    return
                state_overrides = dict(reentry)
                state_overrides.update(committed)
        try:
            if area == 'l3_3':
                snapshot = state.get('l33_input_snapshot')
                if snapshot is None:
                    source = dialogue_entry.configured_source_snapshot(
                        area_key, random_seed=PORT_ONLY_RANDOM_SEED)
                    rows = source['rows']
                    counts = source['counts']
                    session_inputs = dict(source['session'])
                    hero_skills = source.get('hero_skills')
                    state['l33_input_snapshot'] = source
                else:
                    rows = snapshot['rows']
                    counts = snapshot['counts']
                    session_inputs = dict(snapshot['session'])
                    hero_skills = snapshot.get('hero_skills')
            else:
                rows, counts = configured_area_save_inputs(area_key)
                hero_skills = configured_area_hero_skills(area_key)
                session_inputs = dict(configured_session_inputs(area_key))
            if state_overrides is not None:
                session_inputs['state_overrides'] = state_overrides
            view = placed_view_at_player_pixels(
                levels_pak, scripts_pak, phrase_texts(), scene.name,
                (player.x, player.y), rows, counts,
                level_person_names(levels_pak),
                session_inputs=session_inputs, hero_skills=hero_skills)
        except (DialogueEntryError, KeyError) as exc:
            state['placed_view'] = previous_view
            state['placed_error'] = str(exc)
            set_port_status('placed dialogue: %s' % exc)
            refresh()
            return
        if view is None:
            state['placed_view'] = None
            set_port_status(
                'placed dialogue: nobody is placed within reach of (%d, %d)'
                % (player.x // PERSON_UNIT[0], player.y // PERSON_UNIT[1]))
            refresh()
            return
        if view.get('kind') == 'placed_close':
            writes = dict(view.get('state_writes') or ())
            if (view.get('person_id') != 'L3_2.P344_Marvian_Podstrekatel'
                    or writes != {'podstrekatel_povtor': 4.0}):
                state['placed_view'] = None
                state['placed_error'] = 'unexpected L3_2 re-entry close result'
                set_port_status('PORT_ONLY refusal: %s'
                                % state['placed_error'])
                refresh()
                return
            state['placed_view'] = view
            state['placed_error'] = None
            notes = effect_status_notes(view)
            set_port_status(placed_reply_status(view, notes, ''))
            refresh()
            return
        state['placed_view'] = view
        state['placed_error'] = None
        audio_note = play_view_audio(view)
        set_port_status(
            'PORT_ONLY placed dialogue: %s (%s), page %d, %d replies. '
            'Digits choose a reply; Escape dismisses.%s'
            % (view['display_name'], view['person_id'], view['phrase_key'],
               len(view['reply_keys']), audio_note))
        refresh()

    def commit_placed_reply(session, key, journey=False):
        """One real session.choose call; retain its return for both consumers."""
        result = session.choose(key)
        if journey:
            journey_panel['reply_calls'] = (
                journey_panel.get('reply_calls', 0) + 1)
            journey_panel['last_reply_result'] = result
        return result
    def choose_placed_reply_by_number(number):
        import placed_dialogue
        from dialogue_entry import (configured_area_hero_skills,
                                    configured_area_save_inputs,
                                    configured_session_inputs)
        from scene_render import PERSON_UNIT

        view = state['placed_view']
        if view is None or not 1 <= number <= len(view['reply_keys']):
            return False
        selected = view['reply_keys'][number - 1]
        reply_session = state.get('placed_session')
        if reply_session is None and journey_panel['window'] is not None:
            reply_session = journey_panel['session']
        journey_owned = (journey_panel['window'] is not None
                         and reply_session is journey_panel['session'])
        if reply_session is not None:
            try:
                reason = placed_action_refusal()
                if reason:
                    raise PlacedSessionRefused(reason)
                if view is not reply_session.view:
                    raise PlacedSessionRefused('the displayed page is stale')
                import copy
                prior_session = copy.deepcopy(reply_session.__dict__)
                prior_state = {k: copy.deepcopy(state.get(k)) for k in (
                    'placed_view', 'placed_error', 'current_person_owner',
                    'committed_overrides', 'quest_requests',
                    'placed_reply_calls', 'placed_reply_result')}
                prior_status = (status_label.cget('text')
                                if status_label is not None else None)
                next_view = commit_placed_reply(
                    reply_session, selected, journey=journey_owned)
                staged = {
                    'current_person_owner': reply_session.hero_owner,
                    'placed_reply_calls': (
                        state.get('placed_reply_calls', 0) + 1),
                    'placed_reply_result': next_view,
                }
                import os
                if os.environ.pop(
                        'ZLATO2RE_TEST_ORDINARY_PREPARE_FAULT',
                        None) == 'frame':
                    state['placed_error'] = 'frame preparation refused'
                    set_port_status(
                        'placed dialogue: frame preparation refused')
                    refresh()
                    reply_session.__dict__.clear()
                    reply_session.__dict__.update(prior_session)
                    for key, value in prior_state.items():
                        state[key] = value
                    if prior_status is not None:
                        set_port_status(prior_status)
                    return True
                closed_view = getattr(reply_session, 'closed_view', None) or {}
                relations = list((next_view or {}).get('tribe_relations')
                                 or closed_view.get('tribe_relations') or ())
                if reply_session.view is None:
                    staged['placed_view'] = None
                    staged['status'] = (
                        'placed dialogue: the reply closed the conversation')
                else:
                    staged['placed_view'] = reply_session.view
                    staged['placed_error'] = None
                    audio_note = play_view_audio(next_view)
                    staged['status'] = (
                        'PORT_ONLY placed dialogue: page %d, %d replies%s'
                        % (next_view['phrase_key'],
                           len(next_view['reply_keys']), audio_note))
            except Exception as exc:
                if 'prior_session' in locals():
                    reply_session.__dict__.clear()
                    reply_session.__dict__.update(prior_session)
                    for key, value in prior_state.items():
                        state[key] = value
                state['placed_error'] = str(exc)
                set_port_status('placed dialogue: %s' % exc)
                refresh()
                if 'prior_status' in locals() and prior_status is not None:
                    set_port_status(prior_status)
                return True
            for key, value in staged.items():
                if key != 'status':
                    state[key] = value
            set_port_status(staged['status'])
            refresh()
            return True
        prior_status = (status_label.cget('text')
                        if status_label is not None else None)
        try:
            reentry = placed_dialogue.choose_placed_reply(view, selected)
            import os
            if os.environ.pop(
                    'ZLATO2RE_TEST_ORDINARY_PREPARE_FAULT', None) == 'frame':
                raise RuntimeError('configured source preparation refused')
            area_key = ('L3_1' if scene.name.casefold() in ('l3_2', 'l3_3')
                        else 'RL_5')
            if scene.name.casefold() == 'l3_3':
                snapshot = state.get('l33_input_snapshot')
                if snapshot is None:
                    raise RuntimeError('missing pinned L3_3 input snapshot')
                rows, counts = snapshot['rows'], snapshot['counts']
                session = dict(snapshot['session'])
                hero_skills = snapshot.get('hero_skills')
            else:
                rows, counts = configured_area_save_inputs(area_key)
                session = configured_session_inputs(area_key)
                hero_skills = configured_area_hero_skills(area_key)
            parameters = {'REPUTATION': float(
                {n: v for n, v, _f in rows}['slava'])}
            if hero_skills is not None:
                parameters['REPUTATION_SKILLS'] = hero_skills
            next_view = placed_dialogue.open_placed_dialogue_at(
                levels_pak, scripts_pak, phrase_texts(), scene.name,
                (player.x // PERSON_UNIT[0], player.y // PERSON_UNIT[1]), rows,
                max_distance=6,
                person_parameters=parameters,
                item_counts=counts, state_overrides=reentry, **session)
        except Exception as exc:                       # noqa: BLE001
            state['placed_error'] = str(exc)
            set_port_status('placed dialogue: %s' % exc)
            refresh()
            if prior_status is not None:
                set_port_status(prior_status)
            return True
        if (scene.name.casefold() == 'l3_2' and next_view is not None
                and next_view.get('kind') == 'placed_close'
                and next_view.get('person_id') == 'L3_2.P344_Marvian_Podstrekatel'):
            writes = dict(next_view.get('state_writes') or ())
            expected = {'podstrekatel_povtor': 3.0}
            if writes != expected:
                state['placed_view'] = None
                state['placed_error'] = 'unexpected L3.2 close-write set'
                set_port_status('PORT_ONLY refusal: %s' % state['placed_error'])
                refresh()
                return True
            try:
                context = {name: float(reentry[name]) for name in
                           ('LastPhrase', 'LastAnswer', 'item')}
            except (KeyError, TypeError, ValueError):
                state['placed_view'] = None
                state['placed_error'] = 'invalid L3_2 authored re-entry context'
                set_port_status('PORT_ONLY refusal: %s'
                                % state['placed_error'])
                refresh()
                return True
            if context != {'LastPhrase': 16871.0, 'LastAnswer': 2803.0,
                           'item': 1.0}:
                state['placed_view'] = None
                state['placed_error'] = 'unexpected L3_2 authored re-entry context'
                set_port_status('PORT_ONLY refusal: %s'
                                % state['placed_error'])
                refresh()
                return True
            committed = dict(state.setdefault('committed_overrides', {}))
            committed.update(expected)
            state['committed_overrides'] = committed
            state['l32_reentry_context'] = context
        elif (scene.name.casefold() == 'l3_3' and next_view is not None
              and next_view.get('kind') == 'placed_close'
              and next_view.get('person_id') == 'L3_1.P333_Shantagist1'):
            writes = dict(next_view.get('state_writes') or ())
            if writes != {'result': 0.0} or len(
                    next_view.get('tribe_relations') or ()) != 1:
                state['placed_view'] = None
                state['placed_error'] = 'unexpected L3.3 close-write set'
                set_port_status('PORT_ONLY refusal: %s' % state['placed_error'])
                refresh()
                return True
            committed = dict(state.setdefault('committed_overrides', {}))
            committed['shantazhist_povtor'] = 3.0
            state['committed_overrides'] = committed

        if next_view is None:
            state['placed_view'] = None
            state['placed_error'] = None
            set_port_status('placed dialogue: the reply closed the conversation')
        elif (next_view.get('trade_panel_requested')
                or next_view.get('item_commands')
                or next_view.get('party_commands')
                or next_view.get('audio_commands')
                or next_view.get('deferred_commands')
                or next_view.get('state_writes')
                or next_view.get('tribe_relations')
                or next_view.get('person_parameters_set')):
            # The evaluator recorded authored effects; name them instead of
            # dropping them. The trade request is answered by the existing
            # `trade.scr` preview; item and party changes are listed as recorded.
            notes = effect_status_notes(next_view)
            state['placed_reply_calls'] = state.get('placed_reply_calls', 0) + 1
            state['placed_reply_result'] = next_view
            relations = list(next_view.get('tribe_relations') or ())
            if relations:
                notes.append('Placed reply consumed: %d set-tribes-relation '
                             'effect(s)' % len(relations))
            # The mutation half stays here: the naming half lives in
            # `effect_status_notes`, which the routing test checks field by field.
            if next_view.get('item_commands'):
                applied = None
                try:
                    from dialogue_entry import apply_item_commands

                    applied = apply_item_commands(
                        counts, next_view['item_commands'])
                except Exception as exc:               # noqa: BLE001
                    notes.append('item moves not applied (%s)' % exc)
                if applied is not None:
                    notes[-1] = ('%d authored item change(s), Hero now carries %d'
                                 % (len(next_view['item_commands']),
                                    applied.get('MON_1_0_1', 0)))
                    state['hero_item_counts'] = applied
                    state['placed_applied_effect'] = (
                        tuple(next_view['item_commands']), applied)
                binding = state.get('current_person_owner')
                if binding is not None:
                    try:
                        from inventory import apply_person_item_moves

                        items_pak = state.get('inventory_items_pak')
                        if items_pak is None:
                            from pak_reader import Pak

                            items_pak = Pak(os.path.join(pak_data_dir(),
                                                         'items.pak'))
                            state['inventory_items_pak'] = items_pak
                        state['current_person_owner'] = apply_person_item_moves(
                            binding, next_view['item_commands'], sdb_pak,
                            items_pak)
                        state['carried_weight_units'] = None
                    except Exception as exc:           # noqa: BLE001
                        notes.append('records not updated (%s)' % exc)
            if next_view.get('deferred_commands'):
                applied_note = apply_deferred_requests(
                    state, next_view['deferred_commands'])
                if applied_note:
                    notes.append(applied_note.strip().strip('()'))
            state['placed_view'] = next_view
            state['placed_error'] = None
            audio_note = play_view_audio(next_view)
            # A page that carries effects is NOT a closure: `placed_reply_status`
            # says "closed the conversation" only for a `placed_close`.
            set_port_status(placed_reply_status(next_view, notes, audio_note))
        else:
            state['placed_view'] = next_view
            state['placed_error'] = None
            audio_note = play_view_audio(next_view)
            set_port_status(
                'PORT_ONLY placed dialogue: page %d, %d replies%s'
                % (next_view['phrase_key'], len(next_view['reply_keys']),
                   audio_note))
        refresh()
        return True

    def phrase_texts():
        nonlocal placed_text_cache, sdb_pak
        if placed_text_cache is None:
            sdb_pak, placed_text_cache = dialogue_phrase_texts(sdb_pak)
        return placed_text_cache

    placed_text_cache = None

    def on_key(event):
        key = (event.keysym or '').lower()
        if (display_fit_mode and scene.name.casefold() == 'l1_3'
                and key == _JOURNAL_KEYSYM):
            if _journal_keyboard_action_allowed(
                    event, root, journal_action_context_allowed()):
                # Open/raise only; open_quest_journal reuses the existing window.
                open_quest_journal()
            # In fitted l1_3, refused J input must not fall through to PAN_KEYMAP.
            return 'break'
        if state['placed_view'] is not None and key in '123456789':
            if not _primary_key_event_allowed(event, root):
                return 'break'
            if key in held_dialogue_digits:
                return 'break'
            held_dialogue_digits.add(key)
            if choose_placed_reply_by_number(int(key)):
                return 'break'
        if key == 'escape' and state['placed_view'] is not None:
            if placed_session is not None and not _primary_key_event_allowed(event, root):
                return 'break'
            dismiss_placed_page()
            return 'break'
        if key in ('1', '2') and _dialogue_digit_key_allowed(event, root):
            if key in held_dialogue_digits:
                return 'break'
            held_dialogue_digits.add(key)
            if dialogue_choice_keyboard_context_allowed():
                selected_key = _dialogue_choice_for_digit(
                    state['dialogue_page'], int(key))
                if selected_key is not None:
                    dispatch_dialogue_choice(
                        selected_key, state['dialogue_callback_epoch'])
                    return 'break'
            return
        if key == 'q':
            quit_viewer()
        elif key == 'g' and movement is not None:
            toggle_debug_layer()
        elif state['walking']:
            return
        elif key == 'd' and not state['scene_changed']:
            if calculated_journey_available:
                set_port_status('Progression is in the calculated journey panel.')
                return 'break'
            start_kotar_dialogue()
        elif key == 'v':
            if calculated_journey_available:
                set_port_status('Inventory is in the calculated journey panel.')
                return 'break'
            toggle_inventory()
        elif port_only_mode and key in ('return', 'r'):
            run_port_only_approach()
        elif port_only_mode and key == 'p':
            if placed_session is not None and not _primary_key_event_allowed(event, root):
                return 'break'
            open_placed_here()
        elif key in PAN_KEYMAP:
            pan_dx, pan_dy = PAN_KEYMAP[key]
            pan_viewport(pan_dx * VIEWPORT_STEP, pan_dy * VIEWPORT_STEP)
        elif (key in KEYMAP and movement is None and player is not None
              and not calculated_journey_available):
            if placed_session is not None and state['placed_view'] is not None:
                set_port_status('Dismiss the placed page before walking.')
                return 'break'
            player.step(*KEYMAP[key])
            if port_only_mode:
                update_port_proximity()
            refresh()

    def on_dialogue_key_release(event):
        keysym = getattr(event, 'keysym', None)
        if isinstance(keysym, str):
            held_dialogue_digits.discard(keysym.casefold())

    def on_dialogue_focus_out(_event):
        def clear_if_focus_left_viewer():
            try:
                focused = root.focus_get()
                if focused is None or getattr(focused, 'tk', None) is not root.tk:
                    held_dialogue_digits.clear()
            except (tkinter.TclError, KeyError):
                held_dialogue_digits.clear()
        try:
            root.after_idle(clear_if_focus_left_viewer)
        except tkinter.TclError:
            held_dialogue_digits.clear()


    def lmb_attack_target():
        """The actor the Attack button acts on for the hero, or None.

        SkirmishUI steps the hero's attack against 'ilon'
        (step_attack(st, 'hero', 'ilon', ...)), so the direct click uses
        the same target - it never chooses a target itself.
        """
        sk = state.get('skirmish')
        if sk is None:
            return None
        st = sk.get('state') or {}
        if not st.get('alive', {}).get('ilon'):
            return None
        return 'ilon'

    def lmb_attack_enabled():
        """PORT_ONLY LMB attack: only in ACTIVE training with the flag."""
        return (bool(state.get('training_hero_attacks'))
                and bool(state.get('skirmish_training'))
                and lmb_attack_target() is not None)

    def lmb_body_at(x, y):
        """True when (x, y) is a visible target pixel of the INSTALLED
        image: the mask and image_rect read from the holder, never a copy.
        """
        if not lmb_attack_enabled():
            return False
        mask = holder.get('target_mask')
        image_rect = holder.get('image_rect')
        if mask is None or image_rect is None:
            return False
        left, top, width, height = (int(value) for value in image_rect)
        if not (left <= x < left + width and top <= y < top + height):
            return False
        mx, my = x - left, y - top
        if not (0 <= mx < mask.width and 0 <= my < mask.height):
            return False
        return mask.getpixel((mx, my)) > 0

    def lmb_surface_free(x, y):
        """True when no HUD, inventory, journal or window takes the point."""
        if state['inventory_visible']:
            return False
        if any(state[name] is not None for name in (
                'global_map_window', 'trade_window', 'save_window',
                'save_scene_window', 'spell_window',
                'saved_owner_items_window')):
            return False
        image_rect = holder.get('image_rect')
        frame_size = holder.get('display_size')
        if image_rect is None:
            return False
        image_point = None
        if (frame_size is not None
                and (inventory_hud_rect is not None
                     or journal_hud_rect is not None)):
            image_point = image_point_to_frame(image_rect, x, y)
        if (inventory_hud_rect is not None
                and static_hud_layer is not None
                and image_point is not None
                and scaled_point_in_rect(
                    inventory_hud_rect, image_point[0], image_point[1],
                    frame_size, static_hud_layer.size)):
            return False
        if (journal_hud_rect is not None
                and static_hud_layer is not None
                and image_point is not None
                and scaled_point_in_rect(
                    journal_hud_rect, image_point[0], image_point[1],
                    frame_size, static_hud_layer.size)):
            return False
        # The static HUD is drawn over the world in RL_5 too, where no
        # button rectangle is admitted: an opaque HUD pixel still owns
        # the click, while transparent pixels of the same band stay free.
        if static_hud_layer is not None:
            if static_hud_rgba['layer'] is not static_hud_layer:
                static_hud_rgba['layer'] = static_hud_layer
                static_hud_rgba['image'] = static_hud_layer.convert('RGBA')
            if _static_hud_alpha_at(
                    static_hud_rgba['image'], holder.get('pre_fit_size'),
                    frame_size, image_rect, x, y) > 0:
                return False
        return True

    def lmb_target_at(x, y):
        """True when a click at (x, y) is consumed as one Attack now.

        The body pixel on the installed image, no HUD/window surface and
        no open display: the state is read again on every call, so a
        stale hover can never attack for a new camera, pose or battle.
        """
        return (lmb_body_at(x, y) and lmb_surface_free(x, y)
                and presentation.closed)

    def lmb_attack_click(event):
        """Consume ONE click on a visible enemy pixel as one Attack.

        The mask was published with the installed image (holder, under the
        refresh generation guard) and the current feature state is checked
        again here: an old mask can never attack for a new camera, pose or
        battle. The same run_skirmish_attack path as the button runs - a
        refusal, a miss or missing AP never falls through to walking.
        """
        if not lmb_target_at(event.x, event.y):
            return False
        run_skirmish_attack()
        return True

    def update_route_overlay(move):
        if holder.get('generation') != refresh_generation:
            return
        if (holder['cover'] is None or movement.camera != holder['camera']
                or (move and move.get('bounded'))):
            move = None
        if (move is holder.get('route')
                and holder.get('route_rect') == holder['image_rect']):
            return  # same cached forecast at the same widget geometry
        if move is None:
            photo = holder['img']
        else:
            from training_route import marked_frame
            from viewer_layout import MapView
            view = MapView(holder['camera'], scale, holder['image_rect'],
                           holder['fit_scale'])
            photo = ImageTk.PhotoImage(marked_frame(
                holder['frame'], view, holder['cover'], move))
        label.configure(image=photo)
        holder['marked'] = photo if move is not None else None
        holder['route'] = move
        holder['route_rect'] = holder['image_rect']

    def update_lmb_attack_hint():
        """Set the LMB hint line (and map cursor) for the current state.

        Reads the published mask and battle state without recomposition.
        Only the optional route overlay can replace the displayed photo.
        Called on hover motion and from refresh, so a frame, camera, size,
        phase, turn or availability change updates the answer even without
        a new Motion event.
        """
        hint = state.get('skirmish_lmb_hint')
        if hint is None:
            return

        text = ''
        cursor = state.get('map_default_cursor') or ''
        if state.get('training_hero_attacks'):
            preview = None
            move = None
            point = state.get('lmb_hover_point')
            # A target pixel previews even while the display or the walk
            # is busy - the reason is the feedback. HUD and window
            # surfaces keep priority and show the ordinary hint.
            on_body = (point is not None
                       and lmb_body_at(point[0], point[1])
                       and lmb_surface_free(point[0], point[1]))
            if on_body:
                preview = _skirmish_ui().attack_preview()
            elif point is not None:
                # Free ground: the movement forecast, if an order could be
                # given. The geometry and guards are the click's own.
                move = lmb_move_preview(*point)
            if training_route_preview:
                update_route_overlay(move if move and lmb_surface_free(*point)
                                     else None)
            if preview is not None:
                text = preview['text']
                cursor = preview['cursor']
            elif move is not None:
                text = lmb_move_preview_text(move)
            elif not lmb_attack_enabled():
                # Never promise the Attack button while no living enemy
                # is bound: the command cannot act in that state.
                text = 'LMB attack: no living enemy is bound right now.'
            elif holder.get('target_mask') is None:
                text = ('LMB attack: no visible enemy body in this frame; '
                        'use the Attack button.')
            else:
                text = ('LMB on a visible enemy body = one Attack '
                        '(PORT_ONLY); ground clicks still move.')
        if hint.cget('text') != text:
            hint.configure(text=text)
        if label.cget('cursor') != cursor:
            label.configure(cursor=cursor)

    def lmb_ground_point(x, y):
        """(screen_x, screen_y, zemfira) of the ground command at (x, y).

        The shared pure geometry with the current state: other HUD art
        remains a preview (the supported Journal and inventory targets
        are routed before this handler), and the point is the click's own.
        """
        return ground_command_point(
            x, y, movement.camera, scale,
            holder.get('image_rect') or (0, 0, 1, 1),
            holder.get('fit_scale') or (1.0, 1.0),
            inventory_visible=state['inventory_visible'],
            display_closed=presentation.closed,
            windows=[state[name] for name in (
                'global_map_window', 'trade_window', 'save_window',
                'save_scene_window', 'spell_window',
                'saved_owner_items_window')],
            zemfira_target=state['zemfira_target'])

    def lmb_move_preview(x, y):
        """The movement forecast for the hover point, or None.

        Only inside an active training hero turn where the click would
        route a skirmish move: the same skirmish ownership the click
        uses (read without its cleanup side effect), no Zemfira target
        and a forecast from the shared executor code on an isolated
        state. Never refreshes, composes or creates an image.
        """
        if not state.get('training_hero_attacks'):
            return None
        point = lmb_ground_point(x, y)
        if point is None:
            return None
        screen_x, screen_y, zemfira = point
        if zemfira:
            return None
        sk = state.get('skirmish')
        if not (sk is not None
                and sk['state']['alive'].get('hero')
                and sk['state']['alive'].get('ilon')):
            return None
        ui = _skirmish_ui()
        world_x, world_y = movement.screen_to_world(screen_x, screen_y)
        target = (world_x // 12, world_y // 9)
        return ui.move_preview(target)

    def lmb_move_preview_text(preview):
        target = preview['target']
        if preview.get('bounded'):
            return 'Move (%d,%d) unavailable: %s' % (*target, preview['reason'])
        if not preview['ok']:
            return 'Move (%d,%d) refused: %s' % (
                target[0], target[1], preview['reason'])
        if preview['reached']:
            return 'Move (%d,%d) | cost %d AP | left %d' % (
                target[0], target[1], preview['cost'], preview['left'])
        return ('Move (%d,%d) | cost %d AP | left %d | stop (%d,%d): %s'
                % (target[0], target[1], preview['cost'],
                   preview['left'], preview['stop_cell'][0],
                   preview['stop_cell'][1], preview['stop_reason']))

    def on_ground_click(event):
        import time
        point = lmb_ground_point(event.x, event.y)
        if point is None:
            return
        screen_x, screen_y, zemfira = point
        if zemfira:
            open_zemfira_dialogue()
            return
        if skirmish_owns_ground(state, movement):
            # An active skirmish owns ground movement: route through the
            # combat command (turn gate + shared AP), not the free walk.
            run_skirmish_move(screen_x, screen_y)
            refresh()
            return
        if movement.command_screen(screen_x, screen_y,
                                   int(time.monotonic() * 1000)):
            viewport_command_notice_label.pack_forget()
            refresh()
        else:
            detail = (movement.route_error
                      or 'Target is outside the supported movement viewport')
            viewport_command_notice_label.configure(
                text='Unsupported target: no command sent. ' + detail)
            viewport_command_notice_label.pack(before=viewport_controls)
    def journal_hint_context_allowed():
        if journal_hud_rect is None or static_hud_layer is None:
            return False
        secondary_window_open = any(state[name] is not None for name in (
            'quest_window', 'global_map_window', 'trade_window', 'save_window',
            'save_scene_window', 'spell_window', 'saved_owner_items_window'))
        return _journal_hud_action_allowed(
            scene.name, state, presentation.closed, secondary_window_open)

    def clear_journal_hint():
        changed = (state['journal_hint_hovered']
                   or state['journal_hint_text'] is not None)
        state['journal_hint_hovered'] = False
        state['journal_hint_text'] = None
        return changed

    def load_journal_hint_text():
        try:
            from pak_reader import Pak
            from ui_panel import gpanel_journal_hint_text
            return gpanel_journal_hint_text(Pak(journal_hint_source_path))
        except Exception:
            # A missing or damaged source disables only this optional hint.
            return None

    def on_image_motion(event):
        if state.get('training_hero_attacks'):
            point = (event.x, event.y)
            if state.get('lmb_hover_point') != point:
                state['lmb_hover_point'] = point
                update_lmb_attack_hint()
        frame_size = holder.get('display_size')
        image_rect = holder.get('image_rect')
        if (frame_size is None or image_rect is None
                or not journal_hint_context_allowed()):
            if clear_journal_hint():
                refresh()
            return
        image_point = image_point_to_frame(
            image_rect, event.x, event.y)
        inside = (
            image_point is not None
            and scaled_point_in_rect(
                journal_hud_rect, image_point[0], image_point[1],
                frame_size, static_hud_layer.size))
        if not inside:
            if clear_journal_hint():
                refresh()
            return
        if state['journal_hint_hovered']:
            return
        state['journal_hint_hovered'] = True
        state['journal_hint_text'] = load_journal_hint_text()
        refresh()

    def on_image_leave(_event):
        state['lmb_hover_point'] = None
        update_lmb_attack_hint()
        if clear_journal_hint():
            refresh()

    def on_image_click(event):
        frame_size = holder.get('display_size')
        image_point = None
        # Use the actual PhotoImage rectangle; the label may be clipped.
        image_rect = holder.get('image_rect')
        if (frame_size is not None and image_rect is not None
                and (inventory_hud_rect is not None
                     or journal_hud_rect is not None)):
            image_point = image_point_to_frame(
                image_rect, event.x, event.y)
        if (inventory_hud_rect is not None
                and static_hud_layer is not None
                and image_point is not None
                and scaled_point_in_rect(
                    inventory_hud_rect, image_point[0], image_point[1],
                    frame_size, static_hud_layer.size)):
            # The source is re-read at use for both routes; only the l1_3
            # toggle additionally needs the fitted layout.
            source_ok = (
                not calculated_journey_available
                and _inventory_hud_source_available(
                    scripts_pak, inventory_hud_rect))
            if _inventory_hud_action_allowed(
                    scene.name, state, source_ok and display_fit_mode):
                toggle_inventory()
            elif scene.name.casefold() == 'rl_5':
                refusal = _saved_inventory_refusal(
                    state, source_ok,
                    movement is not None
                    and (movement.moving or movement.turning))
                if refusal is None:
                    open_saved_owner_items()
                else:
                    state['skirmish_lmb_hint'].configure(
                        text='Inventory: %s' % refusal)
            # A blocked inventory hit must not fall through to another surface.
            return 'break'

        if (journal_hud_rect is not None
                and static_hud_layer is not None
                and image_point is not None
                and scaled_point_in_rect(
                    journal_hud_rect, image_point[0], image_point[1],
                    frame_size, static_hud_layer.size)):


            if journal_action_context_allowed():
                open_quest_journal()
            # A blocked Journal hit must never fall through to another surface.
            return 'break'
        if movement is not None:
            if lmb_attack_click(event):
                return 'break'
            return on_ground_click(event)
        if l13_movement is not None:
            return on_l13_ground_click(event)
        return None

    def on_l13_ground_click(event):
        import time
        if state['inventory_visible'] or not presentation.closed:
            return
        if any(state[name] is not None for name in (
                'global_map_window', 'trade_window', 'save_window',
                'save_scene_window', 'spell_window',
                'saved_owner_items_window')):
            return
        if event.y * scale >= 630:
            return
        # Crop-zoom mapping in consistent units: the display shows the crop
        # region (scale-divided units) enlarged to the device photo. Widget
        # pixels scale into crop pixels, shift by the crop offset, then scale
        # BACK up to full-resolution world pixels. Points outside the live
        # photo are rejected before commanding.
        frame_size = holder.get('display_size')
        if frame_size is None:
            return
        if not (0 <= event.x < frame_size[0] and 0 <= event.y < frame_size[1]):
            return
        crop_w, crop_h, _, _ = viewport_geometry(viewport_size)
        disp_w, disp_h = frame_size
        if disp_w < 1 or disp_h < 1:
            return
        crop_x = (event.x * crop_w / disp_w
                  + (viewport['offset'][0] if viewport['offset'] else 0))
        crop_y = (event.y * crop_h / disp_h
                  + (viewport['offset'][1] if viewport['offset'] else 0))
        target = (int(crop_x * scale) // 12, int(crop_y * scale) // 9)
        if l13_movement.command(target, int(time.monotonic() * 1000)):
            viewport_command_notice_label.pack_forget()
            refresh()
        else:
            detail = (l13_movement.route_error
                      or 'Target is outside the native-proven L1_3 domain')
            viewport_command_notice_label.configure(
                text='Unsupported target: no command sent. ' + detail)
            viewport_command_notice_label.pack(before=viewport_controls)

    def toggle_route_control():
        enabled = not movement.route_world.frozen_occupancy_enabled
        if not movement.set_route_control(enabled):
            viewport_status_label.configure(
                text='Wait for arrival before changing world inputs. ' + movement.status())
            return
        route_control_button.configure(text=(
            'Disable frozen synthetic occupancy control' if enabled else
            'Enable frozen synthetic occupancy control (SW routes only)'))
        refresh()
    def movement_tick():
        import time
        if state['done'] or not root_alive():
            state['movement_after_id'] = None
            return
        now_ms = int(time.monotonic() * 1000)
        if state.get('npc_turn') is not None:
            # The stepped NPC turn owns the tick: one resumable item per
            # tick; the hero neither moves nor spends AP meanwhile.
            changed = _skirmish_ui().npc_turn_tick(now_ms)
        elif state.get('walk_command') is not None:
            # The stepped training walk owns the executor for this tick:
            # exactly one advance per tick, through the command only.
            changed = _skirmish_ui().walk_tick(now_ms)
        else:
            changed = movement.advance(now_ms)
        if state.get('hero_attack') is not None:
            # The hero counter-attack presentation advances on the SAME tick
            # and the same monotonic reading; a changed column asks for the
            # one repaint, a late tick only clears the record.
            if _skirmish_ui().hero_attack_tick(now_ms):
                changed = True
        camera_changed = movement.update_camera_follow(follow_ground_band)
        # RE-C027: the presentation observes the mover's OWN processed clock, so
        # a stationary idle keeps advancing its selected frames without
        # inventing a world tick; its frame change drives the repaint.
        presentation_changed = False
        if entity_presentation is not None:
            clock_ms = movement.tick_clock
            # The mover's own clock is None until its first command; while it is
            # absent the presentation holds its first admitted frame, then
            # restarts its phase from that clock's base. No tick is invented.
            presentation_changed = entity_presentation.update(
                movement.moving, movement.turning, movement.heading,
                0 if clock_ms is None else clock_ms)
            # The stance phase reads the SAME clock: a changed column asks
            # for the one repaint, nothing else is driven by it.
            if training_stance is not None and training_stance.update(
                    clock_ms, bool(state.get('skirmish_training'))):
                presentation_changed = True
            # Footstep trigger: presentation column advance while moving.
            # Surface enum = MHDR tile candidate bits16-23 (loader join);
            # enum->name order follows the native surface-name parser ids
            # ground8..snow14 (INFERENCE: enum+8 code join not located).
            if movement.moving and audio_backend is not None:
                col = entity_presentation._col
                if col != state.get('step_col'):
                    state['step_col'] = col
                    state['step_n'] = state.get('step_n', 0) + 1
                    try:
                        _tile = (movement.current_cell[0] // 2,
                                 movement.current_cell[1] // 2)
                        _cell = scene.cells_index.get(_tile)
                        _enum = ((_cell['units'][0][0] >> 16) & 0xff
                                 if _cell else 0)
                        _names = ('ground', 'grass', 'sand', 'wood',
                                  'stone', 'water', 'snow')
                        _surface = _names[_enum] if 0 <= _enum < 7 else 'ground'
                        _keys = anim_sfx(sounds_pak, _surface, _surface)
                        if _keys:
                            audio_backend.play_sample_ref(
                                _keys[state['step_n'] % len(_keys)])
                    except Exception:
                        pass
        if changed or camera_changed or presentation_changed:
            refresh()
        if not state['done'] and root_alive():
            state['movement_after_id'] = root.after(16, movement_tick)
        else:
            state['movement_after_id'] = None

    def l13_movement_tick():
        import time
        if state['done'] or not root_alive():
            state['movement_after_id'] = None
            return
        now_ms = int(time.monotonic() * 1000)
        if l13_movement.advance(now_ms):
            refresh()
        if not state['done'] and root_alive():
            state['movement_after_id'] = root.after(16, l13_movement_tick)
        else:
            state['movement_after_id'] = None

    root.bind_all('<Key>', on_key)
    root.bind_all('<KeyRelease>', on_dialogue_key_release, add='+')
    root.bind_all('<FocusOut>', on_dialogue_focus_out, add='+')
    state['map_default_cursor'] = str(label.cget('cursor'))
    if journal_hud_rect is not None or state.get('training_hero_attacks'):
        label.bind('<Motion>', on_image_motion)
        label.bind('<Leave>', on_image_leave)
    if (movement is not None or l13_movement is not None
            or journal_hud_rect is not None
            or inventory_hud_rect is not None):
        label.bind('<Button-1>', on_image_click)
    if movement is not None:
        state['movement_after_id'] = root.after(16, movement_tick)
    elif l13_movement is not None:
        state['movement_after_id'] = root.after(16, l13_movement_tick)
    for text, dx, dy in (
            ('Pan view left', -VIEWPORT_STEP, 0),
            ('Pan view right', VIEWPORT_STEP, 0),
            ('Pan view up', 0, -VIEWPORT_STEP),
            ('Pan view down', 0, VIEWPORT_STEP)):
        tkinter.Button(
            viewport_controls, text=text,
            command=lambda dx=dx, dy=dy: pan_viewport(dx, dy)).pack(
                side='left')
    follow_camera_button = tkinter.Button(
        viewport_controls, text='Enable camera follow (PORT_ONLY)',
        command=toggle_camera_follow)
    follow_camera_button.pack(side='left')
    update_follow_button()
    debug_layer_button = tkinter.Button(
        viewport_controls, text='Debug layer: off',
        command=toggle_debug_layer)
    debug_layer_button.pack(side='left')
    update_debug_layer_button()
    overview_button = None
    if movement is not None:
        overview_button = tkinter.Button(
            viewport_controls, text='Scene overview (PORT_ONLY)',
            command=lambda: open_scene_overview())
        overview_button.pack(side='left')

    travel_button = None
    kotar_button = None
    kotar_notice_label = None
    restart_button = None
    route_control_button = None
    checkpoint_load_button = None
    checkpoint_button = None
    checkpoint_slot1_button = None
    checkpoint_slot2_button = None
    checkpoint_destination_label = None
    checkpoint_preview_button = None
    checkpoint_summary_labels = {}
    checkpoint_status_label = None
    live_companion_order_label = None
    calculated_clock_status_label = None
    calculated_clock_toggle_button = None
    travel_notice_label = None
    journey_panel = {'window': None, 'session': None, 'label': None,
                     'status': None, 'choices': None, 'nonwalking_debt': False}
    journey_launcher = {'status': None}

    _GROUND_GOAL_UNSET = object()

    def _nonwalking_l10_2_panel(session):
        """A closed l10_2 session has no debug walker and must not gain one."""
        return (str(getattr(session, 'level', '')).casefold() == 'l10_2'
                and not getattr(session, 'walk_mode', False))

    def _nonwalking_panel(session):
        return (journey_panel.get('nonwalking_debt')
                or _nonwalking_l10_2_panel(session))

    def _walker_action_refused(action):
        if _nonwalking_panel(journey_panel.get('session')):
            journey_panel['status'].configure(
                text='Journey %s refused: this session is nonwalking' % action)
            return True
        return False

    def prepare_journey_panel(ground_goal_override=_GROUND_GOAL_UNSET):
        panel = journey_panel
        if panel['window'] is None or panel['session'] is None:
            return
        session = panel['session']
        sef_terminal = False
        if _nonwalking_panel(session):
            lvl_key = 'levels\\lvl\\%s.lvl' % session.level.casefold()
            sef_terminal = lvl_key not in session.levels.by_name
            if sef_terminal:
                from PIL import Image, ImageDraw as _ImageDraw
                from ui_font import ui_font as _ui_font
                frame = Image.new('RGB', (600, 180), (16, 16, 16))
                _ImageDraw.Draw(frame).text(
                    (16, 16),
                    'PORT_ONLY source-bound terminal view: %s has no '
                    'packaged .lvl; no actor, occupancy or player geometry '
                    'is invented.' % session.level,
                    fill=(220, 220, 220), font=_ui_font(12))
            else:
                from scene_render import load_scene as _load_journey_scene
                still = _load_journey_scene(session.levels,
                                            session.level.casefold(),
                                            session.levels, session.scripts,
                                            None)
                frame = compose(still, None, sprite, scale=5)
        else:
            frame = compose(session.walk_scene, session.walker, sprite, scale=5)
        from PIL import ImageDraw
        from ui_font import ui_font
        draw = ImageDraw.Draw(frame)
        marker_font = ui_font(10)
        markers = []
        rows = session.speaker_rows()
        exit_rows = list(session.exit_rows())
        marker_rows = [] if sef_terminal else rows
        marker_exits = [] if sef_terminal else exit_rows
        for row in marker_rows:
            world_x = row['position'][0] * 12 + 6
            world_y = row['position'][1] * 9 + 4
            image_x, image_y = world_x // 5, world_y // 5
            radius = 8
            box = [max(0, image_x - radius), max(0, image_y - radius),
                   min(frame.width - 1, image_x + radius),
                   min(frame.height - 1, image_y + radius)]
            draw.rectangle(box, outline=(255, 170, 40), width=2)
            label_text = row['display_name'][:28]
            text_width = draw.textlength(label_text, font=marker_font)
            text_x = box[2] + 2
            if text_x + text_width > frame.width - 1:
                text_x = box[0] - 2 - text_width
            text_x = max(0, min(int(text_x), int(frame.width - 1 - text_width)))
            text_y = max(0, min(image_y - 7, frame.height - 12))
            text_box = draw.textbbox((text_x, text_y), label_text,
                                     font=marker_font)
            draw.rectangle([text_box[0] - 1, text_box[1] - 1,
                            min(frame.width - 1, text_box[2] + 1),
                            min(frame.height - 1, text_box[3] + 1)],
                           fill=(16, 16, 16))
            draw.text((text_x, text_y), label_text, fill=(255, 220, 150),
                      font=marker_font)
            markers.append({'kind': 'actor',
                            'person_id': row['person_id'],
                            'position': list(row['position']),
                            'box': box, 'label': label_text,
                            'label_box': [int(text_box[0]), int(text_box[1]),
                                          int(text_box[2]), int(text_box[3])]})
        for exit_row in marker_exits:
            if not exit_row.get('executable') or not exit_row.get('point'):
                continue
            world_x, world_y = exit_row['point']
            image_x, image_y = world_x // 5, world_y // 5
            radius = 10
            box = [max(0, image_x - radius), max(0, image_y - radius),
                   min(frame.width - 1, image_x + radius),
                   min(frame.height - 1, image_y + radius)]
            draw.rectangle(box, outline=(70, 210, 235), width=2)
            draw.line((box[0], box[1], box[2], box[3]), fill=(70, 210, 235))
            draw.line((box[0], box[3], box[2], box[1]), fill=(70, 210, 235))
            label_text = 'EXIT %s %s' % (exit_row['target'],
                                         exit_row['script'])
            text_width = draw.textlength(label_text, font=marker_font)
            text_x = box[2] + 2
            if text_x + text_width > frame.width - 1:
                text_x = box[0] - 2 - text_width
            text_x = max(0, min(int(text_x), int(frame.width - 1 - text_width)))
            text_y = max(0, min(image_y - 7, frame.height - 12))
            text_box = draw.textbbox((text_x, text_y), label_text,
                                     font=marker_font)
            draw.rectangle([text_box[0] - 1, text_box[1] - 1,
                            min(frame.width - 1, text_box[2] + 1),
                            min(frame.height - 1, text_box[3] + 1)],
                           fill=(8, 20, 24))
            draw.text((text_x, text_y), label_text, fill=(150, 235, 245),
                      font=marker_font)
            markers.append({'kind': 'exit',
                            'script': exit_row['script'],
                            'target': exit_row['target'],
                            'entry_token': exit_row['entry_token'],
                            'point': list(exit_row['point']),
                            'command': list(exit_row['command']),
                            'box': box, 'label': label_text,
                            'label_box': [int(text_box[0]), int(text_box[1]),
                                          int(text_box[2]), int(text_box[3])]})
        goal = (panel.get('ground_goal')
                if ground_goal_override is _GROUND_GOAL_UNSET
                else ground_goal_override)
        if (goal is not None and not sef_terminal
                and goal.get('level') == session.level):
            goal_x = goal['cell'][0] * 12 + 6
            goal_y = goal['cell'][1] * 9 + 4
            gx, gy = goal_x // 5, goal_y // 5
            draw.rectangle([gx - 6, gy - 5, gx + 6, gy + 5],
                           outline=(255, 235, 70), width=2)
            draw.line((gx - 6, gy, gx + 6, gy), fill=(255, 235, 70))
            draw.line((gx, gy - 5, gx, gy + 5), fill=(255, 235, 70))
        view = session.view
        status = ('Nonwalking calculated Journey; no scene or player is '
                  'moved.' if _nonwalking_panel(session)
                  else session.walk_status())
        if view is not None:
            frame = overlay_dialogue(frame, tuple(view.get('lines') or ()),
                                     speaker=view.get('speaker'),
                                     fit_to_content=True)
            status += ' | page=%s' % view.get('phrase_key')
        photo = ImageTk.PhotoImage(frame)
        new_choices = tkinter.Frame(panel['choices'].master)
        try:
            if view is not None:
                for ordinal, key in enumerate(view.get('selectable_keys') or ()):
                    text = next((line for line in view.get('lines') or ()
                                 if line.startswith('%d.' % (ordinal + 1))),
                                'reply %d' % (ordinal + 1))

                    def choose(key=key):
                        choose_journey_reply(key)
                    tkinter.Button(new_choices, text=text, command=choose,
                                   wraplength=760).pack(anchor='w')
        except Exception:
            new_choices.destroy()
            raise
        # Post-install callbacks can refuse after the frame is rendered.
        # Capture every published field before mutation so a refusal leaves
        # the pre-existing panel, selectors and model state intact.
        # RE-C670 r5: also capture the visible widget contents the
        # refreshes rewrite (Journal/Party bodies, inventory and
        # recipient lists, detail text, total label) and keep the old
        # choices frame alive until every fallible refresh succeeds,
        # so a late refusal cannot strand the new Journal over the
        # old session or leave controls pointing at a destroyed frame.
        def _alive(widget):
            if widget is None:
                return False
            try:
                return bool(widget.winfo_exists())
            except Exception:
                return False

        def _capture_text(widget):
            if not _alive(widget):
                return None
            try:
                return (widget.get('1.0', 'end-1c'), widget.cget('state'))
            except Exception:
                return None

        def _capture_list(widget):
            if not _alive(widget):
                return None
            try:
                return (tuple(widget.get(0, 'end')),
                        tuple(widget.curselection()))
            except Exception:
                return None

        def _restore_text(widget, captured):
            if not _alive(widget) or captured is None:
                return
            text, state = captured
            widget.configure(state='normal')
            widget.delete('1.0', 'end')
            widget.insert('1.0', text)
            widget.configure(state=state)

        def _restore_list(widget, captured):
            if not _alive(widget) or captured is None:
                return
            items, selection = captured
            widget.delete(0, 'end')
            for item in items:
                widget.insert('end', item)
            if selection:
                widget.selection_set(tuple(selection))

        _total_widget = panel.get('inventory_total')
        _window_choices = {}
        for _attr in ('journey_actor_choice', 'journey_exit_choice'):
            _window_choices[_attr] = (
                (True, getattr(panel['window'], _attr))
                if hasattr(panel['window'], _attr) else (False, None))
        snapshot = {
            'window_choices': _window_choices,
            'choices': panel.get('choices'),
            'journal_text': _capture_text(panel.get('journal_body')),
            'journal_signature': panel.get('journal_signature'),
            'party_text': _capture_text(panel.get('party_body')),
            'party_signature': panel.get('party_signature'),
            'inventory_items': _capture_list(panel.get('inventory_list')),
            'inventory_selection': panel.get('inventory_selection'),
            'inventory_detail_text': _capture_text(
                panel.get('inventory_detail')),
            'inventory_total_text': (
                _total_widget.cget('text')
                if _alive(_total_widget) else None),
            'inventory_rows': panel.get('inventory_rows'),
            'inventory_signature': panel.get('inventory_signature'),
            'inventory_error': panel.get('inventory_error'),
            'recipient_items': _capture_list(panel.get('recipient_list')),
            'recipient_selection': panel.get('recipient_selection'),
            'recipient_rows': panel.get('recipient_rows'),
            'recipient_signature': panel.get('recipient_signature'),
            'recipient_error': panel.get('recipient_error'),
            'marker_level': panel.get('marker_level'),
            'markers': panel.get('markers'),
            'window_markers': getattr(panel['window'], 'journey_markers', None),
            'window_marker_level': getattr(
                panel['window'], 'journey_marker_level', None),
            'window_image_size': getattr(
                panel['window'], 'journey_image_size', None),
            'actor_rows': panel.get('actor_rows'),
            'actor_error': panel.get('actor_error'),
            'actor_choice': panel.get('actor_choice'),
            'exit_rows': panel.get('exit_rows'),
            'exit_error': panel.get('exit_error'),
            'exit_choice': panel.get('exit_choice'),
            'audio_view': panel.get('audio_view'),
            'audio_note': panel.get('audio_note'),
            'label_image': getattr(panel['label'], 'image', None),
            'status_text': panel['status'].cget('text'),
        }
        for key in ('actor_selector', 'exit_selector'):
            combo = panel.get(key)
            if combo is not None:
                snapshot[key + '_values'] = combo.cget('values')
                snapshot[key + '_current'] = combo.get()

        def restore_panel_state():
            panel['marker_level'] = snapshot['marker_level']
            panel['markers'] = snapshot['markers']
            panel['window'].journey_markers = snapshot['window_markers']
            panel['window'].journey_marker_level = (
                snapshot['window_marker_level'])
            panel['window'].journey_image_size = (
                snapshot['window_image_size'])
            for key in ('actor_rows', 'actor_error', 'actor_choice',
                        'exit_rows', 'exit_error', 'exit_choice',
                        'audio_view', 'audio_note'):
                panel[key] = snapshot[key]
            for key in ('actor_selector', 'exit_selector'):
                combo = panel.get(key)
                if combo is not None:
                    combo.configure(values=snapshot[key + '_values'])
                    combo.set(snapshot[key + '_current'])
            panel['label'].configure(image=snapshot['label_image'])
            panel['label'].image = snapshot['label_image']
            panel['status'].configure(text=snapshot['status_text'])
            # RE-C670 r5: restore the visible projections and their
            # backing rows/signatures; the old choices frame was not
            # destroyed (deferred below), so it is simply re-pointed.
            _restore_text(panel.get('journal_body'),
                          snapshot['journal_text'])
            panel['journal_signature'] = snapshot['journal_signature']
            _restore_text(panel.get('party_body'), snapshot['party_text'])
            panel['party_signature'] = snapshot['party_signature']
            _restore_list(panel.get('inventory_list'),
                          snapshot['inventory_items'])
            panel['inventory_selection'] = snapshot['inventory_selection']
            _restore_text(panel.get('inventory_detail'),
                          snapshot['inventory_detail_text'])
            if _total_widget is not None and (
                    snapshot['inventory_total_text'] is not None):
                _total_widget.configure(
                    text=snapshot['inventory_total_text'])
            panel['inventory_rows'] = snapshot['inventory_rows']
            panel['inventory_signature'] = snapshot['inventory_signature']
            panel['inventory_error'] = snapshot['inventory_error']
            _restore_list(panel.get('recipient_list'),
                          snapshot['recipient_items'])
            panel['recipient_selection'] = snapshot['recipient_selection']
            panel['recipient_rows'] = snapshot['recipient_rows']
            panel['recipient_signature'] = snapshot['recipient_signature']
            panel['recipient_error'] = snapshot['recipient_error']
            panel['choices'] = snapshot['choices']
            for _attr, (_existed, _value) in (
                    snapshot['window_choices'].items()):
                if _existed:
                    setattr(panel['window'], _attr, _value)
                elif hasattr(panel['window'], _attr):
                    delattr(panel['window'], _attr)

        try:
            panel['marker_level'] = session.level
            panel['markers'] = markers
            panel['window'].journey_markers = markers
            panel['window'].journey_marker_level = session.level
            panel['window'].journey_image_size = (frame.width, frame.height)
            if panel.get('actor_selector') is not None:
                refresh_actor_selector(rows=rows)
            if panel.get('exit_selector') is not None:
                refresh_exit_selector(rows=exit_rows)
            panel['label'].configure(image=photo)
            panel['label'].image = photo
            panel['status'].configure(text=status)
            update_journey_journal()
            old_choices = panel['choices']
            new_choices.pack(fill='x')
            # Dispatch only after the page and its reply controls are packed.
            note = ''
            if view is None:
                panel['audio_view'] = None
            elif (panel.get('audio_view') is not view
                  and os.environ.get('ZLATO2RE_JOURNEY_AUDIO', '1') == '1'):
                panel['audio_view'] = view
                note = play_view_audio(view, audio_backend)
                if note:
                    panel['status'].configure(text=status + note)
            panel['audio_note'] = note
            update_journey_inventory()
            update_journey_party()
            sync_journey_trade_preview()
            update_journey_recipients()
            # RE-C670 r5: every fallible refresh succeeded; only now
            # retire the old controls and publish the new frame.
            panel['choices'] = new_choices
            old_choices.destroy()
        except Exception:
            try:
                restore_panel_state()
            finally:
                if new_choices.winfo_exists():
                    new_choices.destroy()
            raise

    def render_journey_panel():
        try:
            prepare_journey_panel()
        except Exception as exc:
            journey_panel['status'].configure(
                text='Journey refused: %s' % exc)
            return False
        return True

    journey_reply_fields = (
        'view', 'closed_view', 'trade_preview', 'last_reply', 'committed',
        'quest_requests', 'hero_owner', 'script_owners', 'party',
        'party_result', 'policy_state', 'policy_result', 'delivery',
        'presentation', 'published', 'last_clear_header',
        'calculated_quests', 'calculated_diary', 'calculated_diary_rows')

    def choose_journey_reply(key, prefix='Journey refused'):
        """Commit a reply only when its new visible frame can be prepared.

        The panel prepares the next frame after `choose`. If that preparation
        fails, restoring the publication fields keeps the authored offer live
        instead of exposing a closed model behind the old photo and buttons.
        """
        session = journey_panel['session']
        if session is None:
            return False
        saved = {name: getattr(session, name)
                 for name in journey_reply_fields}
        prior_calls = journey_panel.get('reply_calls', 0)
        prior_result = journey_panel.get('last_reply_result')
        try:
            reply_result = commit_placed_reply(session, key, journey=True)
        except Exception as exc:
            journey_panel['status'].configure(text='%s: %s' % (prefix, exc))
            return False
        try:
            if os.environ.get('ZLATO2RE_TEST_JOURNEY_PREPARE_FAULT') == 'frame':
                os.environ['ZLATO2RE_TEST_JOURNEY_PREPARE_FAULT'] = 'consumed'
                raise RuntimeError('injected journey frame preparation failure')
            prepare_journey_panel()
        except Exception as exc:
            for name, value in saved.items():
                setattr(session, name, value)
            journey_panel['reply_calls'] = prior_calls
            journey_panel['last_reply_result'] = prior_result
            try:
                prepare_journey_panel()
            except Exception:
                pass
            journey_panel['status'].configure(
                text='%s: %s; the same offer is retained' % (prefix, exc))
            return False
        relations = list((reply_result or {}).get('tribe_relations')
                         or (getattr(session, 'closed_view', None) or {})
                         .get('tribe_relations') or ())
        if relations:
            journey_panel['status'].configure(
                text='Journey reply consumed: %d set-tribes-relation effect(s)'
                % len(relations))
        return True

    def journey_open_or_choose():
        session = journey_panel['session']
        if session is None:
            return
        if (journey_panel.get('motion') or {}).get('state') == 'MOVING':
            journey_panel['status'].configure(
                text='Journey action refused: stop the active ground route first')
            return
        if _nonwalking_panel(session):
            before = session._snapshot_transition()
            try:
                if session.view is None:
                    session.open()
                prepare_journey_panel()
            except Exception as exc:
                session._restore_transition(before)
                try:
                    prepare_journey_panel()
                except Exception:
                    pass
                journey_panel['status'].configure(
                    text='Journey open refused: %s' % exc)
            return
        before = session._snapshot_transition()
        before.update({
            'level': session.level,
            'target': session.target,
            'walk_scene': session.walk_scene,
            'walk_start': session.walk_start,
            'walk_origin_scene': session.walk_origin_scene,
            'walker_x': session.walker.x,
            'walker_y': session.walker.y,
        })
        try:
            if session.view is None:
                row = session.walk_nearest()[1]
                if row is None:
                    raise ValueError('no packaged speaker is within reach')
                session.walk_go(row[0], io.StringIO())
                session.walk_open()
            prepare_journey_panel()
        except Exception as exc:
            # The first actual frame is part of nearby admission: restore the
            # transition and walker so a refused compose cannot leave a hidden
            # live page or entry effects behind.
            session._restore_transition(before)
            session.level = before['level']
            session.target = before['target']
            session.walk_scene = before['walk_scene']
            session.walk_start = before['walk_start']
            session.walk_origin_scene = before['walk_origin_scene']
            session.walker.x = before['walker_x']
            session.walker.y = before['walker_y']
            try:
                prepare_journey_panel()
            except Exception:
                pass
            journey_panel['status'].configure(
                text='Journey refused: %s; the nearby page was not opened'
                % exc)
            return

    def journey_exit_lines():
        session = journey_panel['session']
        out = io.StringIO()
        session.print_exits(out)
        return [row.strip() for row in out.getvalue().splitlines()
                if row.strip().startswith('exit-select ')]

    def journey_list_exits():
        session = journey_panel['session']
        if session is None:
            return
        try:
            lines = journey_exit_lines()
        except Exception as exc:
            journey_panel['status'].configure(
                text='Journey exits refused: %s' % exc)
            return
        journey_panel['status'].configure(
            text='Journey exits (PORT_ONLY):\n%s'
                 % ('\n'.join(lines) if lines else 'none'))

    def set_exit_choice(choice):
        journey_panel['exit_choice'] = choice
        window = journey_panel.get('window')
        if window is not None:
            window.journey_exit_choice = choice

    def refresh_exit_selector(rows=None):
        combo = journey_panel.get('exit_selector')
        if combo is None:
            return
        session = journey_panel['session']
        previous_choice = journey_panel.get('exit_choice')
        journey_panel['exit_rows'] = []
        if session is None:
            combo.configure(values=())
            combo.set('')
            return
        rows = list(session.exit_rows() if rows is None else rows)
        labels = []
        for row in rows:
            label = '%s %s | entry=%s @%s' % (
                row['target'], row['script'], row['entry_token'],
                ('%d,%d' % tuple(row['entry_position']))
                if row['entry_position'] else 'unavailable')
            if row['executable']:
                label += ' | executable %s' % (row['command'][0],)
            else:
                label += ' | unavailable: %s%s' % (
                    row['support'],
                    (': ' + row['reason']) if row['reason'] else '')
            labels.append(label)
        journey_panel['exit_rows'] = [dict(row) for row in rows]
        combo.configure(values=tuple(labels))
        match = None
        if isinstance(previous_choice, dict):
            for index, row in enumerate(rows):
                if (row['script'] == previous_choice.get('script')
                        and row['target'] == previous_choice.get('target')
                        and row['entry_token'] == previous_choice.get('entry_token')
                        and tuple(row['command'])
                        == tuple(previous_choice.get('command') or ())):
                    match = index
                    break
        if match is None:
            set_exit_choice(None)
            combo.set('')
        else:
            row = rows[match]
            set_exit_choice({
                'script': row['script'], 'target': row['target'],
                'entry_token': row['entry_token'], 'command': row['command'],
                'executable': row['executable'], 'support': row['support'],
                'reason': row['reason']})
            combo.current(match)

    def journey_select_exit(_event=None):
        journey_gesture_break()
        combo = journey_panel.get('exit_selector')
        if combo is None:
            return
        index = combo.current()
        rows = journey_panel.get('exit_rows') or []
        if not 0 <= index < len(rows):
            set_exit_choice(None)
            return
        row = rows[index]
        set_exit_choice({
            'script': row['script'], 'target': row['target'],
            'entry_token': row['entry_token'], 'command': row['command'],
            'executable': row['executable'], 'support': row['support'],
            'reason': row['reason']})
        journey_panel['status'].configure(
            text='Journey exit selected: %s -> %s (%s)'
            % (row['target'], row['script'],
               'executable' if row['executable'] else 'unavailable'))

    def journey_take_exit_choice(choice, previous_choice=None,
                                 restore_previous=False):
        if (not journey_panel.get('nonwalking_debt')
                and _walker_action_refused('take exit')):
            return

        session = journey_panel['session']
        if session is None:
            return
        if (journey_panel.get('motion') or {}).get('state') == 'MOVING':
            journey_panel['status'].configure(
                text='Journey exit refused: stop the active ground route first')
            return
        if not isinstance(choice, dict):
            journey_panel['status'].configure(
                text='Journey exit refused: select a current-scene exit row')
            return
        keys = ('level', 'target', 'area_key', 'seed', 'entry_point',
                'walk_scene', 'walker', 'walk_start', 'walk_origin_scene',
                'hero_owner', 'committed', 'quest_requests',
                'calculated_quests', 'calculated_diary',
                'calculated_diary_rows', 'checkpoint_path', 'resumed', 'view',
                'closed_view', 'presentation', 'delivery', 'last_reply',
                '_speaker_close',
                'last_clear_header', 'published', 'trade_preview',
                'invocation_identity', '_journey_origin_start')
        missing = object()
        before = {key: getattr(session, key, missing) for key in keys}
        before_choice = (previous_choice if restore_previous
                         else journey_panel.get('exit_choice'))
        before_selector_state = {
            'exit_choice': before_choice,
            'actor_choice': journey_panel.get('actor_choice'),
            'exit_rows': journey_panel.get('exit_rows'),
            'actor_rows': journey_panel.get('actor_rows'),
            'actor_error': journey_panel.get('actor_error'),
        }
        before_goal = journey_panel.get('ground_goal')
        window = journey_panel.get('window')
        before_window_goal = getattr(window, 'ground_goal', None)
        exit_combo = journey_panel.get('exit_selector')
        actor_combo = journey_panel.get('actor_selector')
        before_exit_values = tuple(exit_combo['values']) if exit_combo else ()
        before_exit_index = exit_combo.current() if exit_combo else -1
        before_actor_values = tuple(actor_combo['values']) if actor_combo else ()
        before_actor_index = actor_combo.current() if actor_combo else -1
        if journey_panel.get('nonwalking_debt'):
            before_snapshot = None
            try:
                rows = session.exit_rows()
                matches = [row for row in rows
                           if row['script'] == choice['script']
                           and row['target'] == choice['target']
                           and row['entry_token'] == choice['entry_token']
                           and row['command'] == choice['command']]
                if not matches:
                    raise ValueError(
                        'selected exit is no longer in the current scene')
                row = matches[0]
                if not row['executable']:
                    raise ValueError('selected exit is unsupported: %s%s'
                                     % (row['support'],
                                        (': ' + row['reason'])
                                        if row['reason'] else ''))
                before_snapshot = session._snapshot_transition()
                session.travel_to(choice['target'], choice['script'])
                prepare_journey_panel()
                journey_panel['status'].configure(
                    text='Journey travelled %s -> %s without walking'
                         % (choice['target'], choice['script']))
            except Exception as exc:
                if before_snapshot is not None:
                    session._restore_transition(before_snapshot)
                journey_panel.update(before_selector_state)
                set_exit_choice(before_choice)
                journey_panel['status'].configure(
                    text='Journey exit refused: %s' % exc)
            return
        try:
            rows = session.exit_rows()
            matches = [row for row in rows
                       if row['script'] == choice['script']
                       and row['target'] == choice['target']
                       and row['entry_token'] == choice['entry_token']
                       and row['command'] == choice['command']]
            if not matches:
                raise ValueError(
                    'selected exit is no longer in the current scene')
            row = matches[0]
            if not row['executable']:
                raise ValueError(
                    'selected exit is unsupported: %s%s'
                    % (row['support'],
                       (': ' + row['reason']) if row['reason'] else ''))
            command = row['command']
            if command[0] != 'exit-select':
                raise ValueError(
                    'selected exit has no walk point command: %s' % (command,))
            session.exit_point(command[1], int(command[2]), int(command[3]))
            session.walk_exit_select(command[1], int(command[2]),
                                     int(command[3]), io.StringIO())
            journey_panel['ground_goal'] = None
            journey_panel['window'].ground_goal = None
            prepare_journey_panel()
            journey_panel['status'].configure(
                text='Journey exit %s -> %s; %s'
                % (choice['target'], command[1], session.walk_status()))
        except Exception as exc:
            for key, value in before.items():
                if value is missing:
                    if hasattr(session, key):
                        delattr(session, key)
                else:
                    setattr(session, key, value)
            journey_panel.update(before_selector_state)
            journey_panel['ground_goal'] = before_goal
            if window is not None:
                window.ground_goal = before_window_goal
            set_exit_choice(before_choice)
            if exit_combo is not None:
                exit_combo.configure(values=before_exit_values)
                if before_exit_index >= 0:
                    exit_combo.current(before_exit_index)
            if actor_combo is not None:
                actor_combo.configure(values=before_actor_values)
                if before_actor_index >= 0:
                    actor_combo.current(before_actor_index)
            journey_panel['status'].configure(
                text='Journey exit refused: %s' % exc)
            return

    def journey_take_exit():
        if (not journey_panel.get('nonwalking_debt')
                and _walker_action_refused('take exit')):
            return

        choice = journey_panel.get('exit_choice')
        session = journey_panel.get('session')
        bypass = False
        if session is not None and isinstance(choice, dict):
            level = session.level.casefold()
            script = choice.get('script')
            target = choice.get('target')
            bypass = (
                (level == 'l3_1'
                 and script in ('tg_exit_L3_3.scr', 'tg_exit_L3_2.scr')
                 and target in ('L3_3', 'L3_2'))
                or (level == 'l3_2'
                    and script == 'tg_exit_L3_1.scr'
                    and target == 'L3_1')
                or (level == 'l3_3'
                    and script == 'tg_exit_L3_1.scr'
                    and target == 'L3_1'))
        if (not journey_panel.get('nonwalking_debt') and bypass):
            journey_panel['status'].configure(
                text='Journey exit refused: use Approach selected exit to '
                'reach the live mask')
            return
        journey_take_exit_choice(choice)

    def journey_owners():
        open_journey_inventory()
        update_journey_recipients(force=True)

    def journey_dismiss():
        session = journey_panel['session']
        if session is None:
            return False
        saved = {name: getattr(session, name) for name in journey_reply_fields}
        try:
            session.dismiss()
            from placed_checkpoint import POST_8390_BRANCHES, POST_8390_TERMINAL
            if (getattr(session, 'last_reply', None)
                    not in POST_8390_BRANCHES
                    and getattr(session, 'last_reply', None)
                    not in POST_8390_TERMINAL):
                # A dismissal ends ordinary dialogue; a refined post-8390
                # reward branch must survive for strict schema26 Save.
                session.last_reply = None
        except Exception as exc:
            journey_panel['status'].configure(
                text='Journey dismiss refused: %s' % exc)
            return False
        try:
            prepare_journey_panel()
        except Exception as exc:
            for name, value in saved.items():
                setattr(session, name, value)
            try:
                prepare_journey_panel()
            except Exception:
                pass
            journey_panel['status'].configure(
                text='Journey dismiss refused: %s; the same offer is retained'
                % exc)
            return False
        status = ('closed page retained' if _nonwalking_panel(session)
                  else session.walk_status())
        journey_panel['status'].configure(
            text='Journey dismissed (PORT_ONLY); %s' % status)
        return True

    def journey_party_signature():
        session = journey_panel['session']
        if session is None:
            return None
        try:
            readout = session.party_readout()
        except Exception as exc:                      # noqa: BLE001
            return ('refused', str(exc))
        return (id(session), repr(readout))

    def update_journey_party(force=False):
        window = journey_panel.get('party_window')
        body = journey_panel.get('party_body')
        if window is None or body is None:
            return
        signature = journey_party_signature()
        if not force and signature == journey_panel.get('party_signature'):
            return
        text = ''
        error = None
        session = journey_panel['session']
        if session is not None:
            out = io.StringIO()
            try:
                session.print_party(out)
                text = out.getvalue()
            except Exception as exc:                  # noqa: BLE001
                error = str(exc)
        if session is None:
            text = 'Party unavailable: no installed journey session.'
        elif error is not None:
            text = 'Party refused: %s' % error
        body.configure(state='normal')
        body.delete('1.0', 'end')
        body.insert('1.0', text)
        body.configure(state='disabled')
        journey_panel['party_signature'] = signature

    def close_journey_party():
        window = journey_panel.get('party_window')
        journey_panel['party_window'] = None
        journey_panel['party_body'] = None
        journey_panel['party_signature'] = None
        if window is not None:
            try:
                window.destroy()
            except tkinter.TclError:
                pass

    def open_journey_party():
        if journey_panel['session'] is None:
            return
        window = journey_panel.get('party_window')
        if window is not None and window.winfo_exists():
            window.deiconify()
            window.lift()
            if (journey_panel.get('party_signature')
                    != journey_party_signature()):
                update_journey_party(force=True)
            return
        window = tkinter.Toplevel(journey_panel['window'])
        window.title('Journey party — installed roster (PORT_ONLY)')
        tkinter.Label(
            window,
            text=('Read-only installed party roster of this same journey '
                  'session. It follows authored changes and packaged travel '
                  'without replacing the journey status.'),
            justify='left', wraplength=620).pack(padx=10, pady=8)
        body = tkinter.Text(window, width=80, height=14, wrap='word',
                            state='disabled')
        body.pack(fill='both', expand=True, padx=10, pady=(0, 8))
        journey_panel['party_window'] = window
        journey_panel['party_body'] = body
        journey_panel['party_signature'] = None
        tkinter.Button(window, text='Close party',
                       command=close_journey_party).pack(pady=(0, 8))
        window.protocol('WM_DELETE_WINDOW', close_journey_party)
        update_journey_party(force=True)

    def journey_trade_preview():
        open_journey_trade_preview()

    def journey_journal_signature():
        session = journey_panel['session']
        if session is None:
            return None
        rows = tuple(getattr(session, 'calculated_diary_rows', ()) or ())
        return (getattr(session, 'calculated_diary', None) is not None,
                tuple((row.key, row.title, tuple(row.descriptions),
                       row.partition_word, row.date_text) for row in rows))

    def update_journey_journal(force=False):
        window = journey_panel.get('journal_window')
        body = journey_panel.get('journal_body')
        if window is None or body is None:
            return
        signature = journey_journal_signature()
        if not force and signature == journey_panel.get('journal_signature'):
            return
        rows = tuple(getattr(journey_panel['session'],
                             'calculated_diary_rows', ()) or ())
        installed = (journey_panel['session'].calculated_diary is not None
                     if journey_panel['session'] is not None else False)
        lines = []
        if not rows:
            lines.append('No installed journey diary in this session.'
                         if not installed else
                         'The installed journey diary has no localizable rows.')
        for row in rows:
            date = row.date_text or ''
            lines.append('%s%s' % ((date + ' ') if date else '', row.title))
            lines.extend('    ' + text for text in row.descriptions)
            if not row.descriptions:
                lines.append('    (no description)')
        body.configure(state='normal')
        body.delete('1.0', 'end')
        body.insert('1.0', '\n'.join(lines))
        body.configure(state='disabled')
        journey_panel['journal_signature'] = signature

    def close_journey_journal():
        window = journey_panel.get('journal_window')
        journey_panel['journal_window'] = None
        journey_panel['journal_body'] = None
        journey_panel['journal_signature'] = None
        if window is not None:
            try:
                window.destroy()
            except tkinter.TclError:
                pass

    def open_journey_journal():
        if journey_panel['session'] is None:
            return
        window = journey_panel.get('journal_window')
        if window is not None and window.winfo_exists():
            window.deiconify()
            window.lift()
            update_journey_journal(force=True)
            return
        window = tkinter.Toplevel(journey_panel['window'])
        window.title('Journey journal — installed diary (PORT_ONLY)')
        tkinter.Label(
            window,
            text=('Read-only installed calculated diary from this same '
                  'journey session. It remains available while movement '
                  'updates the journey status; viewing does not execute '
                  'quests or write files.'),
            justify='left', wraplength=620).pack(padx=10, pady=8)
        text_frame = tkinter.Frame(window)
        text_frame.pack(fill='both', expand=True, padx=10, pady=(0, 8))
        body = tkinter.Text(text_frame, width=80, height=14, wrap='word',
                            state='disabled')
        scroll = tkinter.Scrollbar(text_frame, orient='vertical',
                                   command=body.yview)
        body.configure(yscrollcommand=scroll.set)
        body.pack(side='left', fill='both', expand=True)
        scroll.pack(side='right', fill='y')
        journey_panel['journal_window'] = window
        journey_panel['journal_body'] = body
        journey_panel['journal_signature'] = None
        tkinter.Button(window, text='Close journal',
                       command=close_journey_journal).pack(pady=(0, 8))
        window.protocol('WM_DELETE_WINDOW', close_journey_journal)
        update_journey_journal(force=True)

    def journey_inventory_signature():
        session = journey_panel['session']
        if session is None:
            return None
        owner = getattr(session, 'hero_owner', None)
        if owner is None:
            return ('unavailable', None, ())
        current = getattr(owner, 'current_owner', None)
        items = tuple((item.kind, item.item_reference, item.amount)
                      for item in (getattr(current, 'items', ()) or ()))
        scripts = getattr(session, 'script_owners', None) or {}
        script_rows = tuple(
            (str(person), tuple(
                (getattr(item, 'kind', None),
                 getattr(item, 'item_reference', None),
                 getattr(item, 'amount', None))
                for item in (owned or ())))
            for person, owned in sorted(scripts.items(),
                                        key=lambda pair: str(pair[0])))
        return (id(owner), id(current), items, script_rows)

    def close_journey_inventory():
        window = journey_panel.get('inventory_window')
        journey_panel['inventory_window'] = None
        journey_panel['inventory_list'] = None
        journey_panel['inventory_detail'] = None
        journey_panel['inventory_total'] = None
        journey_panel['inventory_signature'] = None
        journey_panel['inventory_rows'] = ()
        journey_panel['inventory_selector_var'] = None
        journey_panel['inventory_selection'] = None
        journey_panel['inventory_error'] = False
        journey_panel['recipient_list'] = None
        journey_panel['recipient_rows'] = ()
        journey_panel['recipient_signature'] = None
        journey_panel['recipient_error'] = False
        journey_panel['recipient_selection'] = None
        if window is not None:
            try:
                window.destroy()
            except tkinter.TclError:
                pass

    def recipient_select(_event=None):
        recipient = journey_panel.get('recipient_list')
        detail = journey_panel.get('inventory_detail')
        rows = tuple(journey_panel.get('recipient_rows') or ())
        if recipient is None or detail is None or not rows:
            return
        selection = recipient.curselection()
        if not selection or selection[0] >= len(rows):
            journey_panel['recipient_selection'] = None
            return
        text = str(rows[selection[0]])
        journey_panel['recipient_selection'] = text
        detail.configure(state='normal')
        detail.delete('1.0', 'end')
        detail.insert('1.0', text)
        detail.configure(state='disabled')
    def inventory_select(_event=None):
        listing = journey_panel.get('inventory_list')
        detail = journey_panel.get('inventory_detail')
        rows = tuple(journey_panel.get('inventory_rows') or ())
        if listing is None or detail is None:
            return
        selected = listing.curselection()
        if len(selected) != 1 or not 0 <= selected[0] < len(rows):
            journey_panel['inventory_selection'] = None
            detail.configure(state='normal')
            detail.delete('1.0', 'end')
            detail.insert('1.0', 'Select one exact carried row to inspect it.')
            detail.configure(state='disabled')
            return
        row = rows[selected[0]]
        journey_panel['inventory_selection'] = (row['kind'], row['reference'])
        session = journey_panel['session']
        out = io.StringIO()
        try:
            session.print_item_detail(row['kind'], row['reference'], out)
        except Exception as exc:
            text = 'Item detail refused: %s' % exc
        else:
            text = out.getvalue()
        detail.configure(state='normal')
        detail.delete('1.0', 'end')
        detail.insert('1.0', text)
        detail.configure(state='disabled')

    def update_journey_inventory(force=False):
        window = journey_panel.get('inventory_window')
        listing = journey_panel.get('inventory_list')
        detail = journey_panel.get('inventory_detail')
        total_label = journey_panel.get('inventory_total')
        if window is None or listing is None or detail is None:
            return
        signature = journey_inventory_signature()
        if not force and signature == journey_panel.get('inventory_signature'):
            return
        journey_panel['inventory_selection'] = None
        listing.delete(0, 'end')
        detail.configure(state='normal')
        detail.delete('1.0', 'end')
        detail.configure(state='disabled')
        session = journey_panel['session']
        rows = None
        total = None
        error = None
        if session is not None and session.hero_owner is not None:
            try:
                rows = session._inventory_rows()
                total, _contributions = session._carried_total_with_contributions()
            except Exception as exc:                  # noqa: BLE001
                error = str(exc)
        if error is not None:
            listing.insert('end', 'Inventory refused: %s' % error)
            journey_panel['inventory_rows'] = ()
            journey_panel['inventory_signature'] = signature
            journey_panel['inventory_error'] = True
            total_label.configure(text='Carried total unavailable')
            return
        if session is None or session.hero_owner is None:
            listing.insert('end', 'Inventory unavailable: no earned or restored '
                                  'Hero owner exists.')
            journey_panel['inventory_rows'] = ()
            journey_panel['inventory_signature'] = signature
            journey_panel['inventory_error'] = False
            total_label.configure(text='Carried total unavailable')
            return
        rows = tuple(rows or ())
        journey_panel['inventory_rows'] = rows
        journey_panel['inventory_signature'] = signature
        journey_panel['inventory_error'] = False
        for ordinal, row in enumerate(rows, 1):
            name = row.get('packaged_name') or 'packaged name unavailable'
            listing.insert('end', '%d. %s  x%d' % (ordinal, name, row['amount']))
        if not rows:
            listing.insert('end', '(no owned records)')
        total_label.configure(
            text='Carried total: %d native units (%g kg) from %d owned row(s)'
            % (total, total / 10.0, len(rows)))

    def update_journey_recipients(force=False):
        recipient = journey_panel.get('recipient_list')
        if recipient is None:
            return
        signature = journey_inventory_signature()
        if not force and signature == journey_panel.get('recipient_signature'):
            return
        recipient.delete(0, 'end')
        detail = journey_panel.get('inventory_detail')
        if detail is not None:
            detail.configure(state='normal')
            detail.delete('1.0', 'end')
            detail.configure(state='disabled')
        journey_panel['recipient_rows'] = ()
        journey_panel['recipient_signature'] = signature
        journey_panel['recipient_error'] = False
        journey_panel['recipient_selection'] = None
        session = journey_panel['session']
        if session is None:
            recipient.insert('end', 'Recipient owners unavailable: no journey session.')
            journey_panel['recipient_error'] = True
            return
        out = io.StringIO()
        try:
            if os.environ.pop('ZLATO2RE_TEST_RECIPIENT_READ_FAULT',
                              None) == 'missing':
                raise OSError('injected recipient owner source failure')
            session.print_owners(out)
        except Exception as exc:                      # noqa: BLE001
            recipient.insert('end', 'Recipient owners refused: %s' % exc)
            journey_panel['recipient_error'] = True
            return
        body = out.getvalue()
        lines = tuple(line for line in body.splitlines() if line.strip())
        journey_panel['recipient_rows'] = lines
        for line in lines:
            recipient.insert('end', line)
        if not lines:
            recipient.insert('end', '(no recipient owner rows)')
    def open_journey_inventory():
        if journey_panel['session'] is None:
            return
        window = journey_panel.get('inventory_window')
        if window is not None and window.winfo_exists():
            if (journey_panel.get('inventory_error')
                    or journey_panel.get('inventory_signature')
                    != journey_inventory_signature()):
                update_journey_inventory(force=True)
            window.deiconify()
            return
        window = tkinter.Toplevel(journey_panel['window'])
        window.title('Journey inventory — carried items (PORT_ONLY)')
        tkinter.Label(
            window,
            text=('Read-only carried items of this journey\'s installed Hero '
                  'owner. Select one exact row to inspect its packaged detail. '
                  'No equipment, transfer or file write.'),
            justify='left', wraplength=620).pack(padx=10, pady=8)
        top = tkinter.Frame(window)
        top.pack(fill='both', expand=True, padx=10, pady=(0, 8))
        listing = tkinter.Listbox(top, width=52, height=12, exportselection=False)
        scroll = tkinter.Scrollbar(top, orient='vertical', command=listing.yview)
        listing.configure(yscrollcommand=scroll.set)
        listing.pack(side='left', fill='both', expand=True)
        scroll.pack(side='right', fill='y')
        total_label = tkinter.Label(window, anchor='w', justify='left')
        total_label.pack(fill='x', padx=10)
        selector_var = tkinter.StringVar(window)
        tkinter.Entry(window, textvariable=selector_var, width=18).pack(
            anchor='w', padx=10)
        tkinter.Button(window, text='Inspect exact selector',
                       command=journey_item_detail).pack(anchor='w', padx=10,
                                                         pady=(0, 8))
        recipient_frame = tkinter.Frame(window)
        recipient_frame.pack(fill='both', expand=True, padx=10, pady=(0, 8))
        recipient = tkinter.Listbox(recipient_frame, width=76, height=8,
                                    exportselection=False)
        recipient.pack(side='left', fill='both', expand=True)
        recipient.bind('<<ListboxSelect>>', recipient_select)
        tkinter.Label(window, text='Recipient owners (same session)',
                      anchor='w').pack(fill='x', padx=10)
        detail_frame = tkinter.Frame(window)
        detail_frame.pack(fill='both', expand=True, padx=10, pady=(0, 8))
        detail = tkinter.Text(detail_frame, width=76, height=12, wrap='word',
                              state='disabled')
        detail_scroll = tkinter.Scrollbar(detail_frame, orient='vertical',
                                          command=detail.yview)
        detail.configure(yscrollcommand=detail_scroll.set)
        detail.pack(side='left', fill='both', expand=True)
        detail_scroll.pack(side='right', fill='y')
        journey_panel['inventory_window'] = window
        journey_panel['inventory_list'] = listing
        journey_panel['inventory_detail'] = detail
        journey_panel['inventory_total'] = total_label
        journey_panel['inventory_signature'] = None
        journey_panel['inventory_selector_var'] = selector_var
        journey_panel['inventory_rows'] = ()
        journey_panel['recipient_list'] = recipient
        journey_panel['recipient_rows'] = ()
        journey_panel['recipient_signature'] = None
        journey_panel['recipient_error'] = False
        journey_panel['recipient_selection'] = None
        journey_panel['inventory_selection'] = None
        listing.bind('<<ListboxSelect>>', inventory_select)
        tkinter.Button(window, text='Inspect selected row',
                       command=inventory_select).pack(pady=(0, 8))
        tkinter.Button(window, text='Close inventory',
                       command=close_journey_inventory).pack(pady=(0, 8))
        window.protocol('WM_DELETE_WINDOW', close_journey_inventory)
        update_journey_inventory(force=True)
        update_journey_recipients(force=True)

    def close_journey_trade_preview(dismissed=False):
        journey_gesture_break()
        window = journey_panel.get('trade_window')
        preview = journey_panel.get('trade_preview_ref')
        if dismissed and preview is not None:
            journey_panel['trade_dismissed_ref'] = preview
        journey_panel['trade_window'] = None
        journey_panel['trade_list'] = None
        journey_panel['trade_detail'] = None
        journey_panel['trade_preview_ref'] = None
        journey_panel['trade_bounds'] = None
        if window is not None:
            try:
                window.destroy()
            except tkinter.TclError:
                pass

    def journey_trade_rows(page):
        session = journey_panel['session']
        preview = (session.trade_preview if session is not None else None)
        if preview is None:
            raise ValueError('there is no current trade request preview')
        bounds = session.trade_page_bounds(preview, page)
        rows = tuple(preview['rows'][bounds['first'] - 1:bounds['last']])
        return preview, bounds, rows

    def render_journey_trade_page(page):
        session = journey_panel['session']
        listing = journey_panel.get('trade_list')
        detail = journey_panel.get('trade_detail')
        page_var = journey_panel.get('trade_page_var')
        total_var = journey_panel.get('trade_page_text')
        if listing is None or detail is None:
            return False
        try:
            preview, bounds, rows = journey_trade_rows(page)
        except Exception as exc:
            # An out-of-range page is a refusal, not a new empty page: keep the
            # current rows, selection, detail and page controls usable.
            if total_var is not None:
                total_var.set('Trade preview refused: %s' % exc)
            current = journey_panel.get('trade_bounds')
            if page_var is not None and current is not None:
                page_var.set(str(current['page']))
            return False
        journey_panel['trade_bounds'] = bounds
        listing.delete(0, 'end')
        for ordinal, row in enumerate(rows, start=bounds['first']):
            label = row['packaged_name'] or '(no packaged item name)'
            reference = ('ref %s' % row['item_reference']
                         if row['item_reference'] is not None else 'ref unknown')
            listing.insert('end', '[%d] %s  %s  %s'
                           % (ordinal, row['id'], reference, label))
        detail.configure(state='normal')
        detail.delete('1.0', 'end')
        detail.insert('1.0', 'Select one visible global row to inspect it.')
        detail.configure(state='disabled')
        if page_var is not None:
            page_var.set(str(bounds['page']))
        if total_var is not None:
            total_var.set('rows %d..%d of %d (page %d/%d)'
                          % (bounds['first'], bounds['last'], bounds['total'],
                             bounds['page'], bounds['pages']))
        return True

    def journey_trade_select(_event=None):
        session = journey_panel['session']
        listing = journey_panel.get('trade_list')
        detail = journey_panel.get('trade_detail')
        bounds = journey_panel.get('trade_bounds')
        if session is None or listing is None or detail is None or bounds is None:
            return
        selected = listing.curselection()
        if len(selected) != 1:
            detail.configure(state='normal')
            detail.delete('1.0', 'end')
            detail.insert('1.0', 'Select one visible global row to inspect it.')
            detail.configure(state='disabled')
            return
        ordinal = bounds['first'] + selected[0]
        out = io.StringIO()
        try:
            session.print_trade_row(ordinal, out)
        except Exception as exc:
            text = 'Trade row refused: %s' % exc
        else:
            text = out.getvalue()
        detail.configure(state='normal')
        detail.delete('1.0', 'end')
        detail.insert('1.0', text)
        detail.configure(state='disabled')

    def journey_trade_page_step(delta):
        bounds = journey_panel.get('trade_bounds')
        if bounds is None:
            return
        page = max(1, min(bounds['pages'], bounds['page'] + delta))
        render_journey_trade_page(page)

    def journey_trade_page_go():
        page_var = journey_panel.get('trade_page_var')
        if page_var is None:
            return
        try:
            page = int(page_var.get())
        except (TypeError, ValueError):
            bounds = journey_panel.get('trade_bounds')
            if bounds is not None:
                page_var.set(str(bounds['page']))
            return
        render_journey_trade_page(page)

    def open_journey_trade_preview():
        session = journey_panel['session']
        if session is None:
            return
        preview = session.trade_preview
        if preview is None:
            journey_panel['status'].configure(
                text='Journey trade preview refused: there is no current '
                     'trade request preview')
            return
        window = journey_panel.get('trade_window')
        if window is not None and window.winfo_exists():
            if journey_panel.get('trade_preview_ref') is not preview:
                journey_panel['trade_preview_ref'] = preview
                render_journey_trade_page(1)
            window.deiconify()
            window.lift()
            return
        window = tkinter.Toplevel(journey_panel['window'])
        window.title('Journey trade request — read-only resource (PORT_ONLY)')
        binding_var = tkinter.StringVar(
            window,
            value='Trade request from %s (%s) -> %s'
            % (preview['display_name'] or preview['person_id'],
               preview['person_id'], preview['resource_member']))
        tkinter.Label(window, textvariable=binding_var,
                      justify='left', wraplength=640).pack(padx=10, pady=(8, 2))
        tkinter.Label(
            window,
            text=('Read-only inventory RESOURCE bound to the placed person '
                  'and accepted trade reply. No current stock, price, quantity, '
                  'buying or selling is implied.'),
            justify='left', wraplength=640).pack(padx=10, pady=8)
        controls = tkinter.Frame(window)
        controls.pack(fill='x', padx=10)
        page_var = tkinter.StringVar(window, value='1')
        total_var = tkinter.StringVar(window)
        tkinter.Button(controls, text='Previous page',
                       command=lambda: journey_trade_page_step(-1)).pack(side='left')
        tkinter.Button(controls, text='Next page',
                       command=lambda: journey_trade_page_step(1)).pack(side='left')
        tkinter.Entry(controls, textvariable=page_var, width=6).pack(side='left')
        tkinter.Button(controls, text='Go to page',
                       command=journey_trade_page_go).pack(side='left')
        tkinter.Label(controls, textvariable=total_var).pack(side='left', padx=8)
        body = tkinter.Frame(window)
        body.pack(fill='both', expand=True, padx=10, pady=(0, 8))
        listing = tkinter.Listbox(body, width=72, height=14,
                                  exportselection=False)
        scroll = tkinter.Scrollbar(body, orient='vertical',
                                   command=listing.yview)
        listing.configure(yscrollcommand=scroll.set)
        listing.pack(side='left', fill='both', expand=True)
        scroll.pack(side='right', fill='y')
        detail = tkinter.Text(window, width=88, height=10, wrap='word',
                              state='disabled')
        detail.pack(fill='both', expand=True, padx=10, pady=(0, 8))
        journey_panel['trade_window'] = window
        journey_panel['trade_list'] = listing
        journey_panel['trade_detail'] = detail
        journey_panel['trade_page_var'] = page_var
        journey_panel['trade_page_text'] = total_var
        journey_panel['trade_binding_text'] = binding_var
        journey_panel['trade_preview_ref'] = preview
        journey_panel['trade_dismissed_ref'] = None
        journey_panel['trade_bounds'] = None
        listing.bind('<<ListboxSelect>>', journey_trade_select)
        tkinter.Button(window, text='Inspect selected row',
                       command=journey_trade_select).pack(pady=(0, 6))
        tkinter.Button(window, text='Close trade preview',
                       command=lambda: close_journey_trade_preview(True)).pack(
                           pady=(0, 8))
        window.protocol('WM_DELETE_WINDOW',
                        lambda: close_journey_trade_preview(True))
        render_journey_trade_page(1)

    def sync_journey_trade_preview():
        session = journey_panel['session']
        preview = (session.trade_preview if session is not None else None)
        if preview is None:
            if journey_panel.get('trade_window') is not None:
                close_journey_trade_preview()
            journey_panel['trade_dismissed_ref'] = None
            return
        if preview is journey_panel.get('trade_dismissed_ref'):
            if journey_panel.get('trade_window') is not None:
                close_journey_trade_preview()
            return
        if preview is not journey_panel.get('trade_preview_ref'):
            if journey_panel.get('trade_window') is not None:
                close_journey_trade_preview()
            open_journey_trade_preview()

    def journey_text(action):
        session = journey_panel['session']
        if session is None:
            return
        if action == 'journal':
            open_journey_journal()
            return
        if action == 'inventory':
            open_journey_inventory()
            return


    def journey_step(dx, dy):
        journey_gesture_break()
        if _walker_action_refused('step'):
            return

        session = journey_panel['session']
        if session is None:
            return
        if (journey_panel.get('motion') or {}).get('state') == 'MOVING':
            journey_panel['status'].configure(
                text='Journey step refused: stop the active ground route first')
            return
        keys = ('level', 'target', 'area_key', 'seed', 'entry_point',
                'walk_scene', 'walker', 'walk_start', 'walk_origin_scene',
                'hero_owner', 'committed', 'quest_requests',
                'calculated_quests', 'calculated_diary',
                'calculated_diary_rows', 'checkpoint_path', 'resumed', 'view',
                'closed_view', 'presentation', 'delivery', 'last_reply',
                '_speaker_close',
                'last_clear_header', 'published', 'trade_preview',
                'invocation_identity', '_journey_origin_start')
        missing = object()
        before = {key: getattr(session, key, missing) for key in keys}
        walker_x, walker_y = session.walker.x, session.walker.y
        try:
            status = session.walk_step(dx, dy)
            prepare_journey_panel()
        except Exception as exc:
            session.walker.x, session.walker.y = walker_x, walker_y
            for key, value in before.items():
                if value is missing:
                    if hasattr(session, key):
                        delattr(session, key)
                else:
                    setattr(session, key, value)
            journey_panel['status'].configure(
                text='Journey step refused: %s' % exc)
            return
        journey_panel['status'].configure(
            text='Journey step (%d,%d): %s' % (dx, dy, status))

    def journey_local_map():
        journey_gesture_break()
        if _walker_action_refused('local map'):
            return

        session = journey_panel['session']
        if session is None:
            return
        try:
            body = session.walk_map()
        except Exception as exc:
            journey_panel['status'].configure(
                text='Journey map refused: %s' % exc)
            return
        journey_panel['status'].configure(
            text='Journey map (PORT_ONLY):\n%s' % body,
            font=('Consolas', 7))

    def journey_inventory_select_index(index):
        listing = journey_panel.get('inventory_list')
        rows = tuple(journey_panel.get('inventory_rows') or ())
        if listing is None or not 0 <= index < len(rows):
            raise ValueError('row is not present in the owned inventory view')
        listing.selection_clear(0, 'end')
        listing.selection_set(index)
        inventory_select()


    def journey_item_detail():
        """Select an exact owned row in the view; never write item text to status."""
        open_journey_inventory()
        wanted = (journey_panel.get('inventory_selector_var').get().strip()
                  if journey_panel.get('inventory_selector_var') is not None
                  else '')
        rows = tuple(journey_panel.get('inventory_rows') or ())
        try:
            if not wanted:
                if journey_panel.get('inventory_selection') is None:
                    raise ValueError('select one exact carried row in the view')
                return
            if ':' in wanted:
                kind_text, ref_text = wanted.split(':', 1)
                kind, reference = int(kind_text), int(ref_text)
                matches = [index for index, row in enumerate(rows)
                           if row['kind'] == kind
                           and row['reference'] == reference]
            elif wanted.isdigit() and 1 <= int(wanted) <= len(rows):
                matches = [int(wanted) - 1]
            else:
                matches = []
            if len(matches) != 1:
                raise ValueError('item selector %r is not one exact row of the '
                                 'current inventory' % wanted)
            journey_inventory_select_index(matches[0])
        except Exception as exc:
            detail = journey_panel.get('inventory_detail')
            if detail is not None:
                detail.configure(state='normal')
                detail.delete('1.0', 'end')
                detail.insert('1.0', 'Item detail refused: %s' % exc)
                detail.configure(state='disabled')


    def set_actor_choice(choice):
        journey_panel['actor_choice'] = choice
        window = journey_panel.get('window')
        if window is not None:
            window.journey_actor_choice = choice

    def refresh_actor_selector(error=None, rows=None):
        combo = journey_panel.get('actor_selector')
        if combo is None:
            return
        session = journey_panel['session']
        previous_choice = journey_panel.get('actor_choice')
        journey_panel['actor_rows'] = []
        try:
            if rows is None:
                rows = session.speaker_rows() if session is not None else []
            else:
                rows = list(rows)
        except Exception as exc:
            journey_panel['actor_error'] = str(exc)
            set_actor_choice(None)
            combo.configure(values=())
            combo.set('')
            raise PlacedSessionRefused(
                'actor row source failed: %s' % exc) from exc
        journey_panel['actor_error'] = error
        counts = {}
        for row in rows:
            counts[row['person_id']] = counts.get(row['person_id'], 0) + 1
        labels = []
        for row in rows:
            label = '%d,%d %s | %s | %s' % (
                row['position'][0], row['position'][1],
                row['display_name'], row['person_id'],
                row['dialogue_member'])
            if counts[row['person_id']] > 1:
                label += ' (duplicate person id)'
            labels.append(label)
        journey_panel['actor_rows'] = [dict(row) for row in rows]
        combo.configure(values=tuple(labels))
        match = None
        if isinstance(previous_choice, dict):
            for index, row in enumerate(rows):
                if (row['person_id'] == previous_choice.get('person_id')
                        and list(row['position'])
                        == list(previous_choice.get('position') or [])):
                    match = index
                    break
        if match is None:
            set_actor_choice(None)
            combo.set('')
        else:
            set_actor_choice({
                'person_id': rows[match]['person_id'],
                'position': list(rows[match]['position'])})
            combo.current(match)

    def journey_select_actor(_event=None):
        if (not journey_panel.get('nonwalking_debt')
                and _walker_action_refused('actor selection')):
            return

        journey_gesture_break()
        combo = journey_panel.get('actor_selector')
        if combo is None:
            return
        index = combo.current()
        rows = journey_panel.get('actor_rows') or []
        if not 0 <= index < len(rows):
            set_actor_choice(None)
            return
        row = rows[index]
        set_actor_choice({
            'person_id': row['person_id'],
            'position': list(row['position'])})
        journey_panel['status'].configure(
            text='Journey actor selected: %s at %d,%d'
            % (row['display_name'], row['position'][0], row['position'][1]))

    def journey_admit_selected_speaker():
        if not journey_panel.get('nonwalking_debt'):
            journey_panel['status'].configure(
                text='Journey speaker admission refused: not a nonwalking debt Journey')
            return
        choice = journey_panel.get('actor_choice')
        session = journey_panel['session']
        if session is None or not isinstance(choice, dict):
            journey_panel['status'].configure(
                text='Journey speaker admission refused: select a packaged row')
            return
        before = session._snapshot_transition()
        try:
            session.select_speaker_by_id(choice['person_id'])
            prepare_journey_panel()
            journey_panel['status'].configure(
                text='Journey speaker admitted: %s' % choice['person_id'])
        except Exception as exc:
            session._restore_transition(before)
            try:
                prepare_journey_panel()
            except Exception:
                pass
            journey_panel['status'].configure(
                text='Journey speaker admission refused: %s' % exc)

    def journey_go_actor_choice(choice, previous_choice=None,
                                restore_previous=False):
        if _walker_action_refused('go to actor'):
            return

        journey_actor_approach(choice, previous_choice=previous_choice,
                               restore_previous=restore_previous)

    def journey_go_selected_actor():
        if _walker_action_refused('go to actor'):
            return

        journey_go_actor_choice(journey_panel.get('actor_choice'))

    def journey_ground_endpoint(image_x, image_y):
        if _walker_action_refused('ground endpoint'):
            return None

        from scene_render import PERSON_UNIT, Player
        session = journey_panel['session']
        cell = (int(image_x) * 5 // 12, int(image_y) * 5 // 9)
        _step_x, _step_y = (PERSON_UNIT if session.walker.native
                            else (Player.STEP, Player.STEP))

        def lattice(coord, cell_index, cell_size):
            low = cell_index * cell_size
            high = low + cell_size - 1
            step, origin = ((_step_x, session.walker.x) if cell_size == 12
                            else (_step_y, session.walker.y))
            mod = origin % step
            choices = [value for value in range(low, high + 1)
                       if (value - mod) % step == 0]
            if not choices:
                return None
            target = image_x * 5 if cell_size == 12 else image_y * 5
            return min(choices, key=lambda value: abs(value - target))

        x = lattice(image_x, cell[0], 12)
        y = lattice(image_y, cell[1], 9)
        if x is None or y is None:
            return None
        return {'level': session.level, 'cell': list(cell),
                'endpoint': [x, y]}

    def journey_exit_plan(choice):
        if _walker_action_refused('exit plan'):
            return

        from scene_render import Player
        session = journey_panel['session']
        if session is None:
            return None
        if not isinstance(choice, dict):
            raise ValueError('select a current-scene exit row first')
        if session.view is not None:
            raise ValueError('dismiss the open page first')
        rows = session.exit_rows()
        matches = [row for row in rows
                   if row['script'] == choice['script']
                   and row['target'] == choice['target']
                   and row['entry_token'] == choice['entry_token']
                   and row['command'] == choice['command']]
        if not matches:
            raise ValueError('selected exit is no longer in the current scene')
        row = matches[0]
        if not row['executable']:
            raise ValueError('selected exit is unsupported: %s%s'
                             % (row['support'],
                                (': ' + row['reason']) if row['reason'] else ''))
        if row['command'][0] != 'exit-select':
            raise ValueError('selected exit has no walk point command')
        point = list(row['point'])
        from scene_render import PERSON_UNIT
        step_x, step_y = (PERSON_UNIT if session.walker.native
                          else (Player.STEP, Player.STEP))

        def nearest_lattice(coord, mod, step):
            lower = coord - ((coord - mod) % step)
            return min((lower, lower + step),
                       key=lambda value: abs(value - coord))

        base_x = point[0] - ((point[0] - session.walker.x % step_x)
                             % step_x)
        base_y = point[1] - ((point[1] - session.walker.y % step_y)
                             % step_y)
        candidates = []
        for dx in range(-40, 41):
            for dy in range(-40, 41):
                cx = base_x + dx * step_x
                cy = base_y + dy * step_y
                if cx < 0 or cy < 0 or cx >= session.walk_scene.width \
                        or cy >= session.walk_scene.height:
                    continue
                candidates.append((abs(cx - point[0]) + abs(cy - point[1]),
                                   cx, cy))
        cave_edge = (
            session.level.casefold() == 'l21_2'
            and row['script'] == 'tg_exit_L10_5.scr'
            and row['target'] == 'L10_5')
        l31_edge = (
            session.level.casefold() == 'l3_1'
            and row['script'] == 'tg_exit_L3_3.scr'
            and row['target'] == 'L3_3')
        l38_edge = (
            session.level.casefold() == 'l3_1'
            and row['script'] == 'tg_exit_L3_2.scr'
            and row['target'] == 'L3_2')
        l32_edge = (
            session.level.casefold() == 'l3_2'
            and row['script'] == 'tg_exit_L3_1.scr'
            and row['target'] == 'L3_1')
        l33_out = (
            session.level.casefold() == 'l3_3'
            and row['script'] == 'tg_exit_L3_1.scr'
            and row['target'] == 'L3_1')
        if cave_edge or l31_edge or l38_edge or l32_edge or l33_out:
            from travel import active_trigger_anchors
            _sx, _sy = ((12, 9) if session.walker.native
                        else (Player.STEP, Player.STEP))
            active = active_trigger_anchors(
                session.levels, session.level, row['script'], point,
                (session.walker.x, session.walker.y), _sx,
                session.walk_scene.width, session.walk_scene.height,
                step_y=_sy)
            anchors = active['anchors']
            if not anchors:
                raise ValueError(
                    'no active lattice candidate for the cave exit mask')
        else:
            anchors = [(cx, cy) for _distance, cx, cy in sorted(candidates)]
        plan = session._walk_plan_candidates(
            anchors, 'exit:%s' % row['target'],
            (point[0] // 12, point[1] // 9))
        x, y = plan['endpoint']
        cell = (x // 12, y // 9)
        steps = []
        for dx, dy, count in plan['runs']:
            steps.extend([(dx, dy)] * count)
        return {'kind': 'exit', 'level': plan['level'],
                'player': session.walker, 'source': plan['source'],
                'endpoint': [x, y], 'runs': [list(run) for run in plan['runs']],
                'steps': steps, 'cell': list(cell),
                'exit': {'script': row['script'], 'target': row['target'],
                         'entry_token': row['entry_token'],
                         'point': point, 'command': row['command']}}

    def journey_exit_approach():
        if _walker_action_refused('exit approach'):
            return

        session = journey_panel['session']
        if session is None:
            return False
        active = journey_panel.get('motion')
        moving = active is not None and active.get('state') == 'MOVING'
        if moving and active.get('kind') != 'ground':
            journey_panel['status'].configure(
                text='Journey exit approach refused: stop the active route first')
            return False
        try:
            plan = journey_exit_plan(journey_panel.get('exit_choice'))
        except Exception as exc:
            journey_panel['status'].configure(
                text='Journey exit approach refused: %s' % exc)
            return False
        return journey_publish_motion(plan, 'exit', active if moving else None)

    def journey_ground_plan(image_x, image_y):
        if _walker_action_refused('ground plan'):
            return

        from scene_render import PERSON_UNIT, Player
        session = journey_panel['session']
        if session is None:
            return None
        cell = (int(image_x) * 5 // 12, int(image_y) * 5 // 9)
        # The native walker moves on PERSON_UNIT=(12,9), not the legacy
        # square Player.STEP grid: an endpoint must keep the walker's own
        # residue on each axis or the exact planner cannot land on it.
        _step_x, _step_y = (PERSON_UNIT if session.walker.native
                            else (Player.STEP, Player.STEP))
        _doors = getattr(session.walk_scene, 'door_layer', None)
        if _doors is not None:
            for _dname, _drec in _doors.doors.items():
                if cell in _drec['cg'] and _drec['state'] is not None:
                    ranked = session.door_interaction_cells(_dname)
                    _ox, _oy = session.walker.x % 12, session.walker.y % 9
                    _anchors = [(c[0] * 12 + _ox, c[1] * 9 + _oy)
                                for c in ranked]
                    _plan = session._walk_plan_candidates(
                        _anchors, 'door:' + _dname, ranked[0])
                    _steps = []
                    for _dx, _dy, _cnt in _plan['runs']:
                        _steps.extend([(_dx, _dy)] * _cnt)
                    _ex, _ey = _plan['endpoint']
                    return {'level': session.level,
                            'cell': [_ex // 12, _ey // 9],
                            'endpoint': [_ex, _ey],
                            'source': list(_plan['source']),
                            'runs': [list(r) for r in _plan['runs']],
                            'steps': _steps, 'player': session.walker,
                            'door_interact': _dname}

        def lattice(coord, cell_index, cell_size, clicked):
            low = cell_index * cell_size
            high = low + cell_size - 1
            step, origin = ((_step_x, session.walker.x) if cell_size == 12
                            else (_step_y, session.walker.y))
            mod = origin % step
            choices = [value for value in range(low, high + 1)
                       if (value - mod) % step == 0]
            if not choices:
                return None
            return min(choices, key=lambda value: abs(value - clicked))

        x = lattice(image_x, cell[0], 12, image_x * 5)
        y = lattice(image_y, cell[1], 9, image_y * 5)
        if x is None or y is None:
            raise ValueError('no lattice endpoint in the clicked cell')
        if session.walker.blocked(x, y):
            raise ValueError('chosen cell endpoint is blocked')
        plan = session._walk_plan_goal(
            lambda px, py: (px, py) == (x, y),
            'ground:%d,%d' % cell, tuple(cell),
            exact_cell=(x // 12, y // 9))
        if plan['level'] != session.level or list(plan['endpoint']) != [x, y]:
            raise ValueError('ground plan endpoint does not match the goal')
        steps = []
        for dx, dy, count in plan['runs']:
            steps.extend([(dx, dy)] * count)
        return {'level': session.level, 'cell': list(cell),
                'endpoint': [x, y], 'source': list(plan['source']),
                'runs': [list(run) for run in plan['runs']],
                'steps': steps, 'player': session.walker}

    def journey_gesture_break():
        # RE-C667 r5 (3003): one consecutive-input boundary. Every
        # journey action other than the ground press that arms
        # pairing breaks it, by generation, not destination match.
        journey_panel['gesture_gen'] = journey_panel.get('gesture_gen', 0) + 1
        journey_panel.pop('last_ground_click', None)
        journey_panel.pop('last_door_press', None)

    def journey_cancel_motion(reason=None):
        # RE-C667 r2 (3000): a cancelled route must not leave a
        # stale double-click pairing behind for the next order.
        journey_gesture_break()
        motion = journey_panel.get('motion')
        if motion is None:
            return
        after_id = motion.get('after_id')
        if after_id is not None:
            try:
                journey_panel['window'].after_cancel(after_id)
            except tkinter.TclError:
                pass
            motion['after_id'] = None
        if motion.get('state') == 'MOVING':
            motion['state'] = 'STOPPED'
            if reason:
                motion['reason'] = reason
            motion.setdefault('events', []).append({
                'event': 'stop', 'reason': reason,
                'xy': [journey_panel['session'].walker.x,
                       journey_panel['session'].walker.y]})

    def journey_retire_token(token, reason, break_gesture=True):
        # RE-C667 r6 (3004): internal retirement of the previous
        # route during successful publication of the new press is
        # part of that press's own gesture - it must not break the
        # generation the new press owns. External retirements
        # (restart, load) are intervening actions and break it.
        if break_gesture:
            journey_gesture_break()
        if token is None:
            return
        after_id = token.get('after_id')
        if after_id is not None:
            try:
                journey_panel['window'].after_cancel(after_id)
            except tkinter.TclError:
                pass
            token['after_id'] = None
        if token.get('state') == 'MOVING':
            token['state'] = 'STOPPED'
            token['reason'] = reason
            token.setdefault('events', []).append({
                'event': 'stop', 'reason': reason,
                'xy': [journey_panel['session'].walker.x,
                       journey_panel['session'].walker.y]})

    def journey_set_motion(motion):
        journey_panel['motion'] = motion
        window = journey_panel.get('window')
        if window is not None:
            window.journey_motion = motion

    def journey_motion_status(prefix):
        motion = journey_panel.get('motion')
        session = journey_panel['session']
        if motion is None or session is None:
            return
        journey_panel['status'].configure(
            text='%s (PORT_ONLY) state=%s step=%d/%d xy=%d,%d goal=%d,%d pace=%s'
            % (prefix, motion['state'], motion.get('index', 0),
               len(motion['steps']), session.walker.x, session.walker.y,
               motion['endpoint'][0], motion['endpoint'][1],
               'run' if motion.get('interval_ms', 1200) < 1200 else 'walk'))

    def journey_finish_exit(motion):
        session = journey_panel['session']
        exit_choice = motion.get('exit') or {}
        try:
            rows = session.exit_rows()
        except Exception as exc:
            motion['state'] = 'STOPPED'
            motion['after_id'] = None
            motion['reason'] = 'arrival exit read refused: %s' % exc
            motion.setdefault('events', []).append({
                'event': 'arrival_read_refused',
                'stage': 'arrival_revalidation',
                'index': motion.get('index', 0),
                'level': session.level,
                'xy': [session.walker.x, session.walker.y],
                'error': str(exc)})
            journey_panel['status'].configure(
                text='Journey exit approach (PORT_ONLY) stopped at %s '
                'x=%d y=%d: arrival exit read refused: %s; the source '
                'endpoint is retained and the same exit can be approached '
                'again' % (session.level, session.walker.x, session.walker.y,
                           exc))
            return False
        matches = [row for row in rows
                   if row['script'] == exit_choice.get('script')
                   and row['target'] == exit_choice.get('target')
                   and row['entry_token'] == exit_choice.get('entry_token')
                   and row['command'] == exit_choice.get('command')
                   and row['executable']]
        if len(matches) != 1:
            motion['state'] = 'STOPPED'
            motion['after_id'] = None
            motion['reason'] = 'exit is no longer current at arrival'
            journey_panel['status'].configure(
                text='Journey exit approach (PORT_ONLY) refused arrival: %s'
                % motion['reason'])
            return False
        source_state = session._snapshot_transition()
        source_state.update({
            'level': session.level,
            'walk_scene': session.walk_scene,
            'walker': session.walker,
        })
        cave_edge = (
            session.level.casefold() == 'l21_2'
            and exit_choice.get('script') == 'tg_exit_L10_5.scr'
            and exit_choice.get('target') == 'L10_5')
        l31_edge = (
            session.level.casefold() == 'l3_1'
            and exit_choice.get('script') == 'tg_exit_L3_3.scr'
            and exit_choice.get('target') == 'L3_3')
        l38_edge = (
            session.level.casefold() == 'l3_1'
            and exit_choice.get('script') == 'tg_exit_L3_2.scr'
            and exit_choice.get('target') == 'L3_2')
        l32_edge = (
            session.level.casefold() == 'l3_2'
            and exit_choice.get('script') == 'tg_exit_L3_1.scr'
            and exit_choice.get('target') == 'L3_1')
        l33_out = (
            session.level.casefold() == 'l3_3'
            and exit_choice.get('script') == 'tg_exit_L3_1.scr'
            and exit_choice.get('target') == 'L3_1')
        arrived = [session.walker.x, session.walker.y]
        arrived_point = None
        if cave_edge or l31_edge or l38_edge or l32_edge or l33_out:
            try:
                arrived_point = session.exit_point(
                    exit_choice['script'], arrived[0], arrived[1])
            except Exception as exc:
                motion['state'] = 'STOPPED'
                motion['after_id'] = None
                motion['reason'] = 'arrival mask read refused: %s' % exc
                motion.setdefault('events', []).append({
                    'event': 'arrival_mask_refused', 'stage': 'arrival_point',
                    'index': motion.get('index', 0), 'level': session.level,
                    'xy': arrived, 'error': str(exc)})
                journey_panel['status'].configure(
                    text='Journey exit approach (PORT_ONLY) stopped at %s '
                    'x=%d y=%d: arrival mask read refused: %s; the source '
                    'endpoint is retained and the same exit can be approached '
                    'again' % (session.level, arrived[0], arrived[1], exc))
                return False
            if arrived_point.get('status') != 'hit':
                motion['state'] = 'STOPPED'
                motion['after_id'] = None
                motion['reason'] = (
                    'arrived player point %s is %s, not an active mask pixel'
                    % (arrived, arrived_point.get('status')))
                motion.setdefault('events', []).append({
                    'event': 'arrival_point_refused', 'stage': 'arrival_point',
                    'index': motion.get('index', 0), 'level': session.level,
                    'xy': arrived, 'status': arrived_point.get('status')})
                journey_panel['status'].configure(
                    text='Journey exit approach (PORT_ONLY) refused arrival: %s'
                    % motion['reason'])
                return False
            handoff_xy = arrived
        else:
            handoff_xy = [int(exit_choice['point'][0]),
                          int(exit_choice['point'][1])]
        try:
            session.walk_exit_select(exit_choice['script'],
                                     handoff_xy[0], handoff_xy[1],
                                     io.StringIO())
        except Exception as exc:
            motion['state'] = 'STOPPED'
            motion['after_id'] = None
            motion['reason'] = str(exc)
            journey_panel['status'].configure(
                text='Journey exit approach (PORT_ONLY) handoff refused: %s'
                % exc)
            return False
        motion['state'] = 'REACHED'
        motion['after_id'] = None
        try:
            prepare_journey_panel()
        except Exception as exc:
            session._restore_transition(source_state)
            motion['reason'] = str(exc)
            motion.setdefault('events', []).append({
                'event': 'exit_handoff_refused',
                'stage': 'destination_preparation',
                'target': exit_choice.get('target'),
                'level': session.level,
                'xy': [session.walker.x, session.walker.y],
                'error': str(exc)})
            journey_panel['status'].configure(
                text='Journey exit approach (PORT_ONLY) destination '
                'preparation refused at %s x=%d y=%d: %s; the source '
                'endpoint is retained and the same exit can be approached '
                'again' % (session.level, session.walker.x, session.walker.y,
                           exc))
            return False
        handoff_event = {
            'event': 'exit_handoff', 'target': exit_choice.get('target'),
            'level': session.level,
            'xy': [session.walker.x, session.walker.y]}
        if cave_edge or l31_edge or l38_edge or l32_edge or l33_out:
            handoff_event.update({
                'player_point': arrived,
                'player_point_status': arrived_point.get('status')})
        motion.setdefault('events', []).append(handoff_event)
        journey_panel['ground_goal'] = None
        journey_panel['window'].ground_goal = None
        journey_panel['status'].configure(
            text='Journey exit approach (PORT_ONLY) handed off target=%s '
            'script=%s' % (exit_choice.get('target'),
                           exit_choice.get('script')))
        return True

    def journey_toggle_door(motion):
        """Toggle the door a ground plan targeted, recording the outcome."""
        name = motion.get('door_interact')
        if not name:
            return None
        session = journey_panel['session']
        try:
            state = session._door_toggle(name)
            motion.setdefault('events', []).append({
                'event': 'door_toggle', 'door': name, 'state': state})
            return state
        except Exception as exc:
            motion.setdefault('events', []).append({
                'event': 'door_toggle_refused', 'door': name,
                'error': str(exc)})
            return None

    def journey_motion_tick(motion_token=None):
        motion = (journey_panel.get('motion') if motion_token is None
                  else motion_token)
        session = journey_panel['session']
        window = journey_panel.get('window')
        if motion is None or session is None or motion.get('state') != 'MOVING':
            return
        if journey_panel.get('motion') is not motion:
            return
        if window is None or not window.winfo_exists():
            motion['state'] = 'STOPPED'
            motion['after_id'] = None
            return
        if (motion['level'] != session.level
                or motion['player'] is not session.walker
                or motion.get('scene_id') != id(session.walk_scene)):
            motion['state'] = 'STOPPED'
            motion['after_id'] = None
            motion['reason'] = 'scene or player changed'
            return
        index = motion.get('index', 0)
        if index >= len(motion['steps']):
            motion['state'] = 'REACHED'
            motion['after_id'] = None
            journey_toggle_door(motion)
            prepare_journey_panel()
            journey_motion_status('Journey ground reached')
            return
        chunk = max(1, int(motion.get('chunk', 1)))
        end_index = min(index + chunk, len(motion['steps']))
        before_x, before_y = session.walker.x, session.walker.y
        before_index = motion['index']
        event_count = len(motion.setdefault('events', []))
        error_stage = 'walk'
        try:
            for step_index in range(index, end_index):
                dx, dy = motion['steps'][step_index]
                session.walk_run(dx, dy, 1)
                motion['index'] = step_index + 1
                motion['events'].append({
                    'event': 'step', 'index': motion['index'],
                    'xy': [session.walker.x, session.walker.y]})
            error_stage = 'presentation'
            prepare_journey_panel()
        except Exception as exc:
            attempted_index = motion['index']
            attempted_x, attempted_y = session.walker.x, session.walker.y
            session.walker.x, session.walker.y = before_x, before_y
            motion['index'] = before_index
            motion['state'] = 'STOPPED'
            motion['after_id'] = None
            motion['reason'] = str(exc)
            motion['error_stage'] = error_stage
            del motion['events'][event_count:]
            if error_stage == 'presentation':
                motion['events'].append({
                    'event': 'presentation_refused', 'stage': error_stage,
                    'index': before_index,
                    'attempted': [before_index + 1, attempted_index],
                    'attempted_xy': [attempted_x, attempted_y],
                    'xy': [before_x, before_y], 'error': str(exc)})
                journey_panel['status'].configure(
                    text='Journey %s (PORT_ONLY) refused presentation '
                    'after %d/%d steps at %d,%d: %s; the last presented '
                    'frame is retained and the same route can be selected '
                    'again' % (motion['kind'], before_index,
                               len(motion['steps']), before_x, before_y,
                               exc))
                return
            motion['events'].append({
                'event': 'failure', 'stage': error_stage,
                'index': before_index,
                'xy': [before_x, before_y], 'error': str(exc)})
            try:
                prepare_journey_panel()
            except Exception:
                pass
            journey_panel['status'].configure(
                text='Journey ground (PORT_ONLY) failed during %s after '
                '%d/%d steps at %d,%d: %s'
                % (error_stage, before_index, len(motion['steps']),
                   before_x, before_y, exc))
            return
        if motion['index'] >= len(motion['steps']) and motion['kind'] == 'exit':
            journey_finish_exit(motion)
            return
        if motion['index'] >= len(motion['steps']) and motion['kind'] == 'actor':
            journey_finish_actor(motion)
            return
        if motion['index'] >= len(motion['steps']):
            actual_cell = (session.walker.x // 12, session.walker.y // 9)
            if (actual_cell == tuple(motion['cell'])
                    and [session.walker.x, session.walker.y]
                    == motion['endpoint']):
                motion['state'] = 'REACHED'
                motion.setdefault('events', []).append({
                    'event': 'reached', 'index': motion['index'],
                    'xy': [session.walker.x, session.walker.y]})
                # The route ended: this is the arrival the door toggle
                # waits for (the top-of-tick branch never runs again).
                journey_toggle_door(motion)
            else:
                motion['state'] = 'STOPPED'
                motion['reason'] = 'actual endpoint/cell differs from the goal'
                motion.setdefault('events', []).append({
                    'event': 'stopped_mismatch', 'index': motion['index'],
                    'xy': [session.walker.x, session.walker.y]})
            motion['after_id'] = None
            journey_motion_status(
                'Journey ground reached' if motion['state'] == 'REACHED'
                else 'Journey ground stopped')
            return
        journey_motion_status(
            'Journey ground running'
            if motion.get('interval_ms', 1200) < 1200
            else 'Journey ground moving')
        try:
            motion['after_id'] = window.after(
                motion.get('interval_ms', 1200), journey_motion_tick, motion)
        except Exception as exc:
            # The presented chunk stays at its position; a missing next
            # callback must never leave a MOVING token behind.
            motion['state'] = 'STOPPED'
            motion['after_id'] = None
            motion['reason'] = 'next timer registration refused: %s' % exc
            motion.setdefault('events', []).append({
                'event': 'scheduling_refused',
                'index': motion['index'],
                'xy': [session.walker.x, session.walker.y],
                'error': str(exc)})
            journey_panel['status'].configure(
                text='Journey ground (PORT_ONLY) stopped after %d/%d steps '
                'at %d,%d: refused scheduling: %s'
                % (motion['index'], len(motion['steps']),
                   session.walker.x, session.walker.y, exc))
            return

    def journey_actor_plan(choice):
        if _walker_action_refused('actor plan'):
            return

        session = journey_panel['session']
        if session is None:
            return None
        if not isinstance(choice, dict):
            raise ValueError('select a current-scene actor row')
        if session.view is not None:
            raise ValueError('dismiss the open page first')
        rows = session.speaker_rows()
        matches = [row for row in rows
                   if row['person_id'] == choice['person_id']
                   and list(row['position']) == list(choice['position'])]
        if not matches:
            raise ValueError('selected actor is no longer in the current scene')
        if any(row['person_id'] == choice['person_id']
               for row in rows if row is not matches[0]):
            raise ValueError('person id %s is ambiguous in the current scene'
                             % choice['person_id'])
        plan = session.walk_plan(choice['person_id'])
        steps = []
        for dx, dy, count in plan['runs']:
            steps.extend([(dx, dy)] * count)
        return {'kind': 'actor', 'level': plan['level'],
                'player': session.walker, 'source': plan['source'],
                'endpoint': plan['endpoint'],
                'runs': [list(run) for run in plan['runs']],
                'steps': steps, 'person_id': matches[0]['person_id'],
                'position': list(matches[0]['position']),
                'display_name': matches[0]['display_name']}

    def journey_finish_actor(motion):
        session = journey_panel['session']
        if session is None:
            return False
        try:
            _cell, nearest = session.walk_nearest()
            if (nearest is None
                    or nearest[0] != motion['person_id']
                    or list(nearest[1]) != motion['position']):
                motion['state'] = 'STOPPED'
                motion['reason'] = 'selected actor is no longer nearest at arrival'
                motion['after_id'] = None
                journey_panel['status'].configure(
                    text='Journey actor (PORT_ONLY) refused arrival: %s'
                    % motion['reason'])
                return False
            before_open = session._snapshot_transition()
            session.walk_open()
        except Exception as exc:
            motion['state'] = 'STOPPED'
            motion['reason'] = str(exc)
            motion['after_id'] = None
            try:
                if 'before_open' in locals():
                    session._restore_transition(before_open)
                prepare_journey_panel()
            except Exception:
                pass
            journey_panel['status'].configure(
                text='Journey actor (PORT_ONLY) open refused: %s' % exc)
            return False
        motion['state'] = 'REACHED'
        motion['after_id'] = None
        try:
            prepare_journey_panel()
        except Exception as exc:
            # The page opened before its first frame. Restore the transition
            # (view/delivery and any authored party/item effects) while keeping
            # the reached walker and last presented arrival image.
            session._restore_transition(before_open)
            motion['reason'] = str(exc)
            motion.setdefault('events', []).append({
                'event': 'arrival_refused', 'stage': 'page_preparation',
                'person_id': motion['person_id'],
                'xy': [session.walker.x, session.walker.y],
                'error': str(exc)})
            try:
                prepare_journey_panel()
            except Exception:
                pass
            journey_panel['status'].configure(
                text='Journey actor (PORT_ONLY) page preparation refused at '
                '%d,%d: %s; the page was not opened and the same actor can be '
                'selected again'
                % (session.walker.x, session.walker.y, exc))
            return False
        motion.setdefault('events', []).append({
            'event': 'actor_opened', 'person_id': motion['person_id'],
            'xy': [session.walker.x, session.walker.y]})
        journey_panel['status'].configure(
            text='Journey actor (PORT_ONLY) opened page=%s person=%s xy=%d,%d%s'
            % (session.view['phrase_key'] if session.view else None,
               motion['person_id'], session.walker.x, session.walker.y,
               journey_panel.get('audio_note') or ''))
        return True

    JOURNEY_RUN_INTERVAL_MS = 600

    def journey_publish_motion(plan, title, previous_motion=None,
                               interval_ms=1200):
        if plan.get('kind', 'ground') != 'ground':
            # RE-C667 r3 (3001): a non-ground motion intervenes -
            # no stale double-click pairing may survive it.
            journey_gesture_break()
        session = journey_panel['session']
        window = journey_panel['window']
        before_goal = journey_panel.get('ground_goal')
        before_motion = journey_panel.get('motion')
        before_photo = getattr(journey_panel.get('label'), 'image', None)
        before_size = getattr(window, 'journey_image_size', None)
        motion = {'state': 'STAGING', 'kind': plan.get('kind', 'ground'),
                  'level': plan['level'], 'player': plan['player'],
                  'scene_id': id(session.walk_scene),
                  'source': list(plan['source']),
                  'cell': list(plan.get('cell') or []),
                  'endpoint': list(plan['endpoint']),
                  'runs': plan['runs'], 'steps': plan['steps'],
                  'chunk': (1 if plan.get('kind', 'ground') == 'ground'
                            else max(1, (len(plan['steps']) + 5) // 6)),
                  'index': 0, 'after_id': None, 'reason': None,
                  'person_id': plan.get('person_id'),
                  'position': list(plan.get('position') or []),
                  'display_name': plan.get('display_name'),
                  'door_interact': plan.get('door_interact'),
                  'interval_ms': (interval_ms
                                  if plan.get('kind', 'ground') == 'ground'
                                  else 1200),
                  'exit': plan.get('exit'),
                  'events': [{'event': 'plan', 'index': 0,
                              'kind': plan.get('kind', 'ground'),
                              'step_count': len(plan['steps']),
                              'source': list(plan['source']),
                              'endpoint': list(plan['endpoint'])}]}
        if motion['kind'] == 'ground' and plan['steps']:
            candidate_goal = {
                'level': plan['level'], 'cell': list(plan['cell']),
                'endpoint': list(plan['endpoint'])}
            try:
                ground_timer = window.after(motion['interval_ms'],
                                            journey_motion_tick, motion)
            except Exception as exc:
                motion['state'] = 'STOPPED'
                motion['reason'] = str(exc)
                journey_panel['status'].configure(
                    text='Journey %s (PORT_ONLY) refused scheduling: %s'
                    % (title, exc))
                return False
            try:
                prepare_journey_panel(ground_goal_override=candidate_goal)
            except Exception as exc:
                try:
                    window.after_cancel(ground_timer)
                except tkinter.TclError:
                    pass
                label = journey_panel.get('label')
                if label is not None and before_photo is not None:
                    label.configure(image=before_photo)
                    label.image = before_photo
                if before_size is not None:
                    journey_panel['window'].journey_image_size = before_size
                journey_panel['status'].configure(
                    text='Journey %s (PORT_ONLY) refused initial preparation: %s'
                    % (title, exc))
                return False
            journey_panel['ground_goal'] = candidate_goal
            journey_panel['window'].ground_goal = candidate_goal
            journey_set_motion(motion)
            motion['after_id'] = ground_timer
            if previous_motion is not None and previous_motion is not motion:
                journey_retire_token(previous_motion, 'retargeted',
                                     break_gesture=False)
            motion['state'] = 'MOVING'
            journey_motion_status('Journey %s moving' % title)
            return True
        journey_set_motion(motion)
        if motion['kind'] == 'ground':
            journey_panel['ground_goal'] = {
                'level': plan['level'], 'cell': plan['cell'],
                'endpoint': plan['endpoint']}
            journey_panel['window'].ground_goal = journey_panel['ground_goal']
        else:
            journey_panel['ground_goal'] = None
            journey_panel['window'].ground_goal = None
        early_timer = None
        if motion['kind'] == 'ground' and plan['steps']:
            try:
                early_timer = window.after(motion['interval_ms'],
                                           journey_motion_tick, motion)
            except Exception as exc:
                motion['state'] = 'STOPPED'
                motion['reason'] = str(exc)
                journey_panel['ground_goal'] = before_goal
                journey_panel['window'].ground_goal = before_goal
                journey_set_motion(before_motion)
                journey_panel['status'].configure(
                    text='Journey %s (PORT_ONLY) refused scheduling: %s'
                    % (title, exc))
                return False
        try:
            prepare_journey_panel()
        except Exception as exc:
            if early_timer is not None:
                try:
                    window.after_cancel(early_timer)
                except tkinter.TclError:
                    pass
                early_timer = None
            if motion['kind'] != 'ground':
                journey_panel['ground_goal'] = before_goal
                journey_panel['window'].ground_goal = before_goal
            journey_set_motion(before_motion)
            if motion['kind'] == 'ground':
                label = journey_panel.get('label')
                if label is not None and before_photo is not None:
                    label.configure(image=before_photo)
                    label.image = before_photo
                if before_size is not None:
                    journey_panel['window'].journey_image_size = before_size
            else:
                try:
                    prepare_journey_panel()
                except Exception:
                    pass
            journey_panel['status'].configure(
                text='Journey %s (PORT_ONLY) refused initial preparation: %s'
                % (title, exc))
            return False
        if motion['kind'] == 'actor' and not plan['steps']:
            if previous_motion is not None and previous_motion is not motion:
                journey_retire_token(previous_motion, 'retargeted',
                                     break_gesture=False)
            journey_finish_actor(motion)
            return True
        if motion['kind'] == 'exit' and not plan['steps']:
            if previous_motion is not None and previous_motion is not motion:
                journey_retire_token(previous_motion, 'retargeted',
                                     break_gesture=False)
            journey_finish_exit(motion)
            return True
        if not plan['steps']:
            if previous_motion is not None and previous_motion is not motion:
                journey_retire_token(previous_motion, 'retargeted',
                                     break_gesture=False)
            # Already on the interaction cell: the tick that would toggle
            # the door never runs, so do it here (terminal `door` parity).
            journey_toggle_door(motion)
            motion['state'] = 'REACHED'
            journey_motion_status('Journey ground reached')
            return True
        if early_timer is not None:
            motion['after_id'] = early_timer
            early_timer = None
        else:
            try:
                motion['after_id'] = window.after(
                    motion.get('interval_ms', 1200), journey_motion_tick, motion)
            except Exception as exc:
                motion['state'] = 'STOPPED'
                motion['reason'] = str(exc)
                journey_panel['ground_goal'] = before_goal
                journey_panel['window'].ground_goal = before_goal
                journey_set_motion(before_motion)
                if motion['kind'] == 'ground':
                    label = journey_panel.get('label')
                    if label is not None and before_photo is not None:
                        label.configure(image=before_photo)
                        label.image = before_photo
                    if before_size is not None:
                        journey_panel['window'].journey_image_size = before_size
                else:
                    try:
                        prepare_journey_panel()
                    except Exception:
                        pass
                journey_panel['status'].configure(
                    text='Journey %s (PORT_ONLY) refused scheduling: %s'
                    % (title, exc))
                return False
        if previous_motion is not None and previous_motion is not motion:
            journey_retire_token(previous_motion, 'retargeted',
                                     break_gesture=False)
        motion['state'] = 'MOVING'
        journey_motion_status('Journey %s moving' % title)
        return True

    def journey_actor_approach(choice, previous_choice=None,
                               restore_previous=False):
        if _walker_action_refused('actor approach'):
            return

        session = journey_panel['session']
        if session is None:
            return False
        combo = journey_panel.get('actor_selector')
        before_choice = (previous_choice if restore_previous
                         else journey_panel.get('actor_choice'))
        before_values = tuple(combo['values']) if combo else ()
        before_index = combo.current() if combo else -1
        before_value = combo.get() if combo else ''
        try:
            plan = journey_actor_plan(choice)
        except Exception as exc:
            journey_panel['actor_choice'] = before_choice
            if journey_panel.get('window') is not None:
                journey_panel['window'].journey_actor_choice = before_choice
            if combo is not None:
                combo.configure(values=before_values)
                if before_index >= 0:
                    combo.current(before_index)
                else:
                    combo.set(before_value)
            journey_panel['status'].configure(
                text='Journey actor refused: %s' % exc)
            return False
        active = journey_panel.get('motion')
        previous_motion = (active if active is not None
                           and active.get('state') == 'MOVING' else None)
        journey_panel['actor_choice'] = {
            'person_id': plan['person_id'],
            'position': list(plan['position'])}
        if journey_panel.get('window') is not None:
            journey_panel['window'].journey_actor_choice = {
                'person_id': plan['person_id'],
                'position': list(plan['position'])}
        if not journey_publish_motion(plan, 'actor', previous_motion):
            journey_panel['actor_choice'] = before_choice
            if journey_panel.get('window') is not None:
                journey_panel['window'].journey_actor_choice = before_choice
            if combo is not None:
                combo.configure(values=before_values)
                if before_index >= 0:
                    combo.current(before_index)
                else:
                    combo.set(before_value)
            return False
        return True

    def journey_ground_move(image_x, image_y, run=False):
        if _walker_action_refused('ground move'):
            return

        session = journey_panel['session']
        if session is None:
            return
        active = journey_panel.get('motion')
        moving = active is not None and active.get('state') == 'MOVING'
        try:
            plan = journey_ground_plan(image_x, image_y)
        except Exception as exc:
            # A refused press is still a player action: it breaks
            # any pairing (the live route itself survives).
            journey_gesture_break()
            journey_panel['status'].configure(
                text='Journey ground (PORT_ONLY) %srefused: %s'
                % ('retarget ' if moving else '', exc))
            return
        previous_motion = (active if moving else None)
        # RE-C667 (2998): a second press on the SAME open-ground goal
        # within 500 ms is the player's double-click: the republished
        # route (previous token retired, its timer cancelled) runs at
        # half interval. Manual monotonic detection, not Tk's
        # <Double-Button-1> (synthetic events carry time 0 and would
        # pair spuriously). Pace is local to this order (PORT_ONLY
        # ~2:1 from native 2984); the next ordinary order walks again.
        # RE-C667 r4 (3002): ownership rule, applied once. A pairing
        # is valid only when the previous ground press is the
        # immediately preceding player action: its motion is still
        # the panel's live MOVING ground token, the goal matches,
        # and the door identity matches (a door is not its approach
        # point). Any other publication, retirement, key action or
        # selection replaces/clears the token and so breaks pairing
        # structurally - no per-callback clear list to drift.
        _now = time.monotonic()
        _gen = journey_panel.get('gesture_gen', 0)
        # RE-C667 r5 (3003): one door toggle per uninterrupted fast
        # repeat, by door identity at any approach cell.
        _door_prev = journey_panel.get('last_door_press')
        if (plan.get('door_interact') and _door_prev is not None
                and _now - _door_prev[0] <= 0.5
                and _door_prev[1] == plan.get('door_interact')
                and _door_prev[2] == _gen):
            return
        _prev = journey_panel.get('last_ground_click')
        _token = journey_panel.get('motion')
        if (_prev is not None and _now - _prev[0] <= 0.5
                and _prev[1] == list(plan['cell'])
                and _prev[2] == list(plan['endpoint'])
                and _prev[3] == plan.get('door_interact')
                and _prev[5] == _gen
                and _prev[4] is _token
                and _token is not None
                and _token.get('state') == 'MOVING'
                and _token.get('kind') == 'ground'):
            run = True
            if plan.get('door_interact'):
                # Fast second press on the SAME door goal: the live
                # motion owns the single arrival toggle.
                return
        _interval = JOURNEY_RUN_INTERVAL_MS if run else 1200
        _ok = journey_publish_motion(
            plan, 'ground', previous_motion, interval_ms=_interval)
        _new_token = journey_panel.get('motion')
        if plan.get('door_interact') and _ok:
            journey_panel['last_door_press'] = (
                _now, plan.get('door_interact'), _gen)
        else:
            # RE-C667 r6 (3004): any other accepted/refused ground
            # press consumes a pending door-press guard. A door
            # approach, then a ground order elsewhere, then the
            # same door again is a new intentional order - the
            # stale guard must not discard it within the window.
            journey_panel.pop('last_door_press', None)
        if (_ok and _new_token is not None
                and _new_token.get('state') == 'MOVING'):
            journey_panel['last_ground_click'] = (
                _now, list(plan['cell']), list(plan['endpoint']),
                plan.get('door_interact'), _new_token, _gen)
        else:
            # A reached/zero-step or refused publication arms no
            # run pairing for the next press (door repeat above is
            # governed by door identity + generation instead).
            journey_panel.pop('last_ground_click', None)

    def journey_stop_motion():
        motion = journey_panel.get('motion')
        if motion is None or motion.get('state') != 'MOVING':
            journey_panel['status'].configure(
                text='Journey stop refused: no active ground route')
            return
        journey_cancel_motion('stopped by user')
        journey_motion_status('Journey ground stopped')

    def journey_marker_at(image_x, image_y):
        if _walker_action_refused('marker lookup'):
            return None

        return journey_map_marker_hit(journey_panel.get('markers') or (),
                                      image_x, image_y)

    def journey_marker_select(event):
        journey_gesture_break()
        if _walker_action_refused('marker selection'):
            return

        """Select a rendered current exit without walking or taking it."""
        session = journey_panel['session']
        if session is None:
            return
        if session.view is not None:
            journey_panel['status'].configure(
                text='Journey marker select refused: dismiss the open page first')
            return
        label = journey_panel.get('image_label')
        markers = journey_panel.get('markers') or ()
        image = getattr(label, 'image', None) if label is not None else None
        if label is None or image is None:
            journey_panel['status'].configure(
                text='Journey marker select refused: no current marker image')
            return
        image_width = image.width() if callable(image.width) else image.width
        image_height = image.height() if callable(image.height) else image.height
        offset_x = max(0, (label.winfo_width() - image_width) // 2)
        offset_y = max(0, (label.winfo_height() - image_height) // 2)
        image_x = int(event.x) - offset_x
        image_y = int(event.y) - offset_y
        if (image_x < 0 or image_y < 0
                or image_x >= image_width or image_y >= image_height):
            journey_panel['status'].configure(
                text='Journey marker select refused: click is outside the image')
            return
        marker, ambiguity = journey_marker_at(image_x, image_y)
        if ambiguity == 'icon':
            journey_panel['status'].configure(
                text='Journey marker select refused: ambiguous markers at %d,%d'
                % (image_x, image_y))
            return
        if ambiguity == 'label':
            journey_panel['status'].configure(
                text='Journey marker select refused: ambiguous marker labels '
                     'at %d,%d' % (image_x, image_y))
            return
        if marker is None:
            journey_panel['status'].configure(
                text='Journey marker select refused: no current exit marker')
            return
        if marker.get('kind') == 'actor':
            if (journey_panel.get('motion') or {}).get('state') == 'MOVING':
                # The active ground route owns the walker and the pending
                # goal: another selection could replace its target.
                journey_panel['status'].configure(
                    text='Journey actor select refused: stop the active '
                         'ground route first')
                return
            # One current speaker-row read validates the marker's person id
            # AND position; the same set backs the choice and the selector.
            try:
                speaker_rows = session.speaker_rows()
            except Exception as exc:
                journey_panel['status'].configure(
                    text='Journey marker select refused: current speakers '
                         'unavailable: %s' % exc)
                return
            actors = [row for row in speaker_rows
                      if row['person_id'] == marker['person_id']
                      and list(row['position']) == list(marker['position'])]
            if len(actors) != 1:
                journey_panel['status'].configure(
                    text='Journey marker select refused: actor %s is no '
                         'longer current at %s'
                    % (marker['person_id'], tuple(marker['position'])))
                return
            actor = actors[0]
            set_actor_choice(dict(actor))
            refresh_actor_selector(rows=speaker_rows)
            journey_panel['status'].configure(
                text='Journey actor selected: %s %s at %s; Go to selected '
                     'actor uses it, left-click still approaches'
                % (actor['display_name'], actor['person_id'],
                   tuple(actor['position'])))
            return
        if marker.get('kind') != 'exit':
            journey_panel['status'].configure(
                text='Journey marker select refused: marker is not an exit')
            return
        try:
            rows = session.exit_rows()
        except Exception as exc:
            journey_panel['status'].configure(
                text='Journey marker select refused: current exits unavailable: '
                     '%s' % exc)
            return
        matches = [row for row in rows
                   if row['script'] == marker['script']
                   and row['target'] == marker['target']
                   and row['entry_token'] == marker['entry_token']
                   and row['point'] == marker['point']
                   and row['executable']
                   and row['command'][0] == 'exit-select']
        if len(matches) != 1:
            journey_panel['status'].configure(
                text='Journey marker select refused: exit is no longer current')
            return
        row = matches[0]
        set_exit_choice({
            'script': row['script'], 'target': row['target'],
            'entry_token': row['entry_token'], 'command': row['command'],
            'executable': True, 'support': row['support'],
            'reason': row['reason']})
        refresh_exit_selector(rows)
        journey_panel['status'].configure(
            text='Journey exit selected: %s %s entry=%s point=%s; '
                 'Take selected exit remains separate'
            % (row['target'], row['script'], row['entry_token'],
               tuple(row['point'])))

    def journey_marker_click(event):
        if _walker_action_refused('marker click'):
            return

        session = journey_panel['session']
        if session is None:
            return
        if session.view is not None:
            journey_panel['status'].configure(
                text='Journey marker refused: dismiss the open page first')
            return
        label = journey_panel.get('image_label')
        markers = journey_panel.get('markers') or ()
        if label is None:
            journey_panel['status'].configure(
                text='Journey marker refused: no current marker image')
            return
        image = getattr(label, 'image', None)
        if image is None:
            journey_panel['status'].configure(
                text='Journey marker refused: no current marker image')
            return
        offset_x = max(0, (label.winfo_width() - image.width()) // 2)
        offset_y = max(0, (label.winfo_height() - image.height()) // 2)
        image_x = int(event.x) - offset_x
        image_y = int(event.y) - offset_y
        if (image_x < 0 or image_y < 0
                or image_x >= image.width() or image_y >= image.height()):
            journey_gesture_break()
            journey_panel['status'].configure(
                text='Journey ground (PORT_ONLY) refused: click is outside the image')
            return
        marker, ambiguity = journey_marker_at(image_x, image_y)
        if ambiguity == 'icon':
            journey_gesture_break()
            journey_panel['status'].configure(
                text='Journey marker refused: ambiguous actor markers at %d,%d'
                % (image_x, image_y))
            return
        if ambiguity == 'label':
            journey_gesture_break()
            journey_panel['status'].configure(
                text='Journey marker refused: ambiguous marker labels at %d,%d'
                % (image_x, image_y))
            return
        active_motion = journey_panel.get('motion') or {}
        if (marker is not None and active_motion.get('state') == 'MOVING'
                and active_motion.get('kind') != 'ground'):
            retarget_actor = (
                marker.get('kind') == 'actor'
                and active_motion.get('kind') == 'actor'
                and (marker.get('person_id') != active_motion.get('person_id')
                     or list(marker.get('position') or [])
                     != list(active_motion.get('position') or [])))
            if not retarget_actor:
                journey_panel['status'].configure(
                    text='Journey marker refused: stop the active route first')
                return
        if marker is None:
            journey_ground_move(image_x, image_y)
            return
        if marker.get('kind') == 'exit':
            try:
                rows = session.exit_rows()
            except Exception as exc:
                journey_panel['status'].configure(
                    text='Journey marker refused: exit rows unavailable: %s; '
                         'the current map and selection are unchanged' % exc)
                return
            matches = [row for row in rows
                       if row['script'] == marker['script']
                       and row['target'] == marker['target']
                       and row['entry_token'] == marker['entry_token']
                       and row['point'] == marker['point']
                       and row['executable']]
            if len(matches) != 1:
                journey_panel['status'].configure(
                    text='Journey marker refused: exit is no longer current')
                return
            previous_choice = getattr(journey_panel.get('window'),
                                      'journey_exit_choice', None)
            exit_combo = journey_panel.get('exit_selector')
            before_values = tuple(exit_combo['values']) if exit_combo else ()
            before_index = exit_combo.current() if exit_combo else -1
            before_value = exit_combo.get() if exit_combo else ''
            set_exit_choice({
                'script': matches[0]['script'],
                'target': matches[0]['target'],
                'entry_token': matches[0]['entry_token'],
                'command': matches[0]['command'],
                'executable': True, 'support': matches[0]['support'],
                'reason': matches[0]['reason']})
            if journey_exit_approach():
                return
            # A refused marker approach publishes no motion and must restore
            # both the backing choice AND the visible selector to its pre-click
            # state, including a late scheduling refusal after the plan built.
            set_exit_choice(previous_choice)
            if exit_combo is not None:
                exit_combo.configure(values=before_values)
                if before_index >= 0:
                    exit_combo.current(before_index)
                else:
                    exit_combo.set(before_value)
            return
        try:
            rows = session.speaker_rows()
        except Exception as exc:
            journey_panel['status'].configure(
                text='Journey marker refused: speaker rows unavailable: %s; '
                     'the current map and selection are unchanged' % exc)
            return
        matches = [row for row in rows
                   if row['person_id'] == marker['person_id']
                   and list(row['position']) == list(marker['position'])]
        if len(matches) != 1:
            journey_panel['status'].configure(
                text='Journey marker refused: actor row is no longer current')
            return
        previous_choice = getattr(journey_panel.get('window'),
                                  'journey_actor_choice', None)
        set_actor_choice({
            'person_id': matches[0]['person_id'],
            'position': list(matches[0]['position'])})
        journey_go_actor_choice(journey_panel['actor_choice'],
                                previous_choice=previous_choice,
                                restore_previous=True)

    def journey_list_speakers():
        session = journey_panel['session']
        if session is None:
            return
        out = io.StringIO()
        try:
            session.print_speakers(out)
            journey_panel['status'].configure(
                text='Journey speakers (PORT_ONLY):\n%s' % out.getvalue())
        except Exception as exc:
            journey_panel['status'].configure(text='Journey speakers refused: %s'
                                              % exc)

    def journey_readmit_post_8390():
        """Re-enter the earned capital boundary in the existing panel.

        This uses the same fresh capital launch and strict post-8390 reader as
        startup; it does not manufacture provenance or relax the guard. The
        shared Toplevel and Entry/Load controls remain in place.
        """
        journey_gesture_break()
        panel = journey_panel
        if not post_8390_resume or panel.get('window') is None:
            panel['status'].configure(
                text='Journey re-admission refused: no earned post-8390 panel')
            return
        session = panel.get('session')
        if session is None:
            panel['status'].configure(
                text='Journey re-admission refused: no active session')
            return
        if session.view is not None:
            panel['status'].configure(
                text='Journey re-admission refused: dismiss the open page first')
            return
        path_var = panel.get('path_var')
        path = path_var.get() if path_var is not None else journey_resume_path
        if not path:
            panel['status'].configure(
                text='Journey re-admission refused: no checkpoint path')
            return
        try:
            from placed_checkpoint import POST_8390_PROFILE
            from placed_checkpoint import document_profile, read_payload
            payload = read_payload(path)
            if document_profile(payload) != POST_8390_PROFILE:
                raise ValueError('checkpoint is not the closed post-8390 '
                                 'reward profile')
        except Exception as exc:
            panel['status'].configure(
                text='Journey re-admission refused: %s' % exc)
            return
        try:
            from placed_terminal import PlacedTerminalSession
            fresh = PlacedTerminalSession(level='l10_1', target=(14, 142),
                                          allow_tk=True)
            fresh.walk_enable()
            fresh.walk_load_post_8390_position(path, payload=payload,
                                               startup=True)
        except Exception as exc:
            panel['status'].configure(
                text='Journey re-admission refused: %s' % exc)
            return
        panel['session'] = fresh
        panel['inventory_signature'] = None
        panel['inventory_selection'] = None
        prepare_journey_panel()
        update_journey_inventory(force=True)
        update_journey_recipients(force=True)
        panel['status'].configure(
            text='Journey re-admitted at the earned capital boundary; '
                 'use Load to restore the selected checkpoint')

    def journey_restart():
        if _walker_action_refused('restart'):
            return

        session = journey_panel['session']
        if session is None:
            return
        active_motion = journey_panel.get('motion')
        before_goal = journey_panel.get('ground_goal')
        origin_present = hasattr(session, '_journey_origin_start')
        before = session._snapshot_transition()
        before.update({
            'level': session.level, 'target': session.target,
            'area_key': session.area_key, 'entry_point': session.entry_point,
            'walk_scene': session.walk_scene, 'walker': session.walker,
            'walker_xy': (session.walker.x, session.walker.y),
            'walker_scene': session.walker.scene,
            'walk_start': session.walk_start,
            'walk_origin_scene': session.walk_origin_scene,
            'resumed': session.resumed,
            'checkpoint_path': getattr(session, 'checkpoint_path', None),
            'invocation_identity': getattr(session, 'invocation_identity', None),
            '_journey_origin_start': getattr(session, '_journey_origin_start', None),
            '_journey_origin_present': origin_present,
        })
        try:
            session.walk_restart()
            journey_panel['ground_goal'] = None
            journey_panel['window'].ground_goal = None
            prepare_journey_panel()
        except Exception as exc:
            session._restore_transition(before)
            session.level = before['level']
            session.target = before['target']
            session.area_key = before['area_key']
            session.entry_point = before['entry_point']
            session.walk_scene = before['walk_scene']
            session.walker = before['walker']
            session.walker.x, session.walker.y = before['walker_xy']
            session.walker.scene = before['walker_scene']
            session.walk_start = before['walk_start']
            session.walk_origin_scene = before['walk_origin_scene']
            session.resumed = before['resumed']
            session.checkpoint_path = before['checkpoint_path']
            session.invocation_identity = before['invocation_identity']
            if before['_journey_origin_present']:
                session._journey_origin_start = before['_journey_origin_start']
            elif hasattr(session, '_journey_origin_start'):
                del session._journey_origin_start
            journey_panel['ground_goal'] = before_goal
            journey_panel['window'].ground_goal = before_goal
            try:
                prepare_journey_panel()
            except Exception:
                pass
            journey_panel['status'].configure(
                text='Journey restart refused: %s; the current journey is '
                'unchanged' % exc)
            return
        if active_motion is not None:
            journey_retire_token(active_motion, 'restart')
        journey_panel['status'].configure(
            text='Journey restarted at %d,%d' % (session.walker.x,
                                                 session.walker.y))

    def journey_save():
        session = journey_panel['session']
        if session is None:
            return
        active_motion = journey_panel.get('motion') or {}
        if (active_motion.get('state') == 'MOVING'
                and active_motion.get('kind') not in ('ground', 'actor', 'exit')):
            journey_panel['status'].configure(
                text='Journey save refused: stop the active route first')
            return
        path = journey_panel['path_var'].get().strip()
        if not path:
            journey_panel['status'].configure(
                text='Journey save refused: no checkpoint path')
            return
        try:
            from placed_checkpoint import is_cave_return_committed
            if (session.level.casefold() == 'l1_1'
                    and tuple(session.target) == (38, 51)
                    and session.committed.get('CryindgGuard_povtor') == 3.0):
                size = session.walk_save_guardian_position(path)
            elif (session.walk_companion_context() is not None
                  and session._checkpoint_profile(require_owner=True)
                  == 'companion'):
                size = session.walk_save_companion_position(path)
            elif (session.level.casefold() == 'l1_3'
                  and tuple(session.target) == (284, 68)
                  and session._checkpoint_profile(require_owner=True)
                  == 'farewell'):
                size = session.walk_save_position(path)
            elif (session.level.casefold() == 'l10_1'
                  and tuple(session.target) == (210, 125)
                  and session.entry_point is not None
                  and session.entry_point.get('name') == 'L10_1_e_L10_5'
                  and is_cave_return_committed(
                      dict(session.committed or {}))):
                size = session.walk_save_cave_returned_commander_position(path)
            elif (session.level.casefold() == 'l10_1'
                  and tuple(session.target) == (210, 125)
                  and session.entry_point is not None
                  and session.entry_point.get('name') == 'L10_1_e_L10_2'):
                size = session.walk_save_returned_commander_position(path)
            elif (not getattr(session, 'walk_mode', False)
                  and session._checkpoint_profile(require_owner=False)
                  == 'debt_repaid'):
                size = session.save(path)['bytes']
            elif session.level.casefold() == 'l10_2':
                size = session.walk_save_paid_l10_position(path)
            elif (session.level.casefold() == 'l10_5'
                  and session.entry_point is not None
                  and session.entry_point.get('name') == 'L10_5_e_L10_1'):
                size = session.walk_save_l10_5_position(path)
            elif (session.level.casefold() == 'l21_2'
                  and session.entry_point is not None
                  and session.entry_point.get('name') == 'L21_2_e_L10_2_1'
                  and session._checkpoint_profile(require_owner=True)
                  == 'post_audience'):
                size = session.walk_save_post_audience_position(path)
            elif (session.level.casefold() == 'l21_2'
                  and session.entry_point is not None
                  and session.entry_point.get('name') == 'L21_2_e_L10_2_1'
                  and session._checkpoint_profile(require_owner=True)
                  == 'palace_cave'):
                size = session.walk_save_palace_cave_position(path)
            elif (session.level.casefold() == 'l10_1'
                  and session._checkpoint_profile(require_owner=True)
                  == 'post_8390'):
                size = session.walk_save_post_8390_position(path)
            elif (session.level.casefold() == 'l10_1'
                  and session._checkpoint_profile(require_owner=True)
                  == 'post_7651'):
                size = session.walk_save_post_7651_position(path)
            elif (session.level.casefold() == 'l10_1'
                  and session._checkpoint_profile(require_owner=True)
                  == 'commander_close'):
                size = session.walk_save_commander_close_position(path)
            elif (session.level.casefold() == 'l21_2'
                  and session.entry_point is not None
                  and session.entry_point.get('name') == 'L21_2_e_L10_5'):
                size = session.walk_save_l21_2_position(path)
            elif (session.level.casefold() == 'l3_2'
                  and session.entry_point is not None
                  and session.entry_point.get('name') == 'L3_2_e_L3_1'
                  and session._checkpoint_profile() == 'p344_closed'):
                size = session.walk_save_p344_closed_position(path)
            elif (session.level.casefold() == 'l3_3'
                  and session.entry_point is not None
                  and session.entry_point.get('name') == 'L3_3_e_L3_1'
                  and session._checkpoint_profile() == 'l33_p333'):
                size = session.walk_save_l33_p333_position(path)
            else:
                size = session.walk_save_journey_position(path)
        except Exception as exc:
            journey_panel['status'].configure(
                text='Journey save refused: %s' % exc)
            return
        journey_panel['status'].configure(
            text='Journey saved %d bytes to %s' % (size, path))

    def journey_load():
        session = journey_panel['session']
        if session is None:
            return
        active_motion = journey_panel.get('motion') or {}
        moving = active_motion.get('state') == 'MOVING'
        if moving and active_motion.get('kind') not in (
                'ground', 'actor', 'exit'):
            journey_panel['status'].configure(
                text='Journey load refused: stop the active route first')
            return
        path = journey_panel['path_var'].get().strip()
        if not path:
            journey_panel['status'].configure(
                text='Journey load refused: no checkpoint path')
            return
        if session.view is not None:
            journey_panel['status'].configure(
                text='Journey load refused: cannot load while a page is open; '
                     'dismiss it first')
            return
        keys = ('level', 'target', 'area_key', 'seed', 'entry_point',
                'walk_scene', 'walker', 'walk_start', 'walk_origin_scene',
                'hero_owner', 'script_owners', 'committed', 'quest_requests',
                'calculated_quests', 'calculated_diary',
                'calculated_diary_rows', 'checkpoint_path', 'resumed', 'view',
                'closed_view', 'presentation', 'delivery', 'last_reply',
                '_speaker_close',
                '_save_dir', 'source_snapshot', 'rows', 'counts', 'session',
                'last_clear_header', 'published', 'trade_preview',
                'party', 'party_result', 'policy_state', 'policy_result',
                'invocation_identity', '_journey_origin_start')
        missing = object()
        before = {key: getattr(session, key, missing) for key in keys}
        before_mode = journey_panel.get('nonwalking_debt')
        before_goal = journey_panel.get('ground_goal')
        before_window_goal = getattr(journey_panel.get('window'),
                                     'ground_goal', None)
        panel_keys = ('marker_level', 'markers', 'actor_rows', 'actor_error',
                      'actor_choice', 'exit_rows', 'exit_error',
                      'exit_choice', 'audio_view', 'audio_note', 'choices')
        before_panel = {key: journey_panel.get(key) for key in panel_keys}
        before_window_markers = getattr(
            journey_panel.get('window'), 'journey_markers', None)
        before_window_marker_level = getattr(
            journey_panel.get('window'), 'journey_marker_level', None)
        before_window_image_size = getattr(
            journey_panel.get('window'), 'journey_image_size', None)
        before_label_image = getattr(journey_panel['label'], 'image', None)
        for key in ('actor_selector', 'exit_selector'):
            combo = journey_panel.get(key)
            if combo is not None:
                before_panel[key + '_values'] = combo.cget('values')
                before_panel[key + '_current'] = combo.get()
        try:
            from placed_checkpoint import (FAREWELL_WALK_PROFILE,
                                           GUARDIAN_WALK_PROFILE,
                                           CAVE_RETURN_WALK_PROFILE,
                                           DEBT_REPAID_PROFILE,
                                           L10_5_WALK_PROFILE,
                                           L21_2_WALK_PROFILE,
                                           PALACE_CAVE_WALK_PROFILE,
                                           POST_AUDIENCE_PROFILE,
                                           POST_7651_PROFILE,
                                           POST_8390_PROFILE,
                                           L33_P333_PROFILE,
                                           P344_CLOSED_PROFILE,
                                           COMMANDER_CLOSE_PROFILE,
                                           PAID_L10_PROFILE,
                                           RETURNED_COMMANDER_PROFILE,
                                           RETURNED_JOURNEY_PROFILE,
                                           WALKER_COMPANION_PROFILE,
                                           document_profile, read_payload)
            payload = read_payload(path)
            profile = document_profile(payload)
            if profile == DEBT_REPAID_PROFILE:
                session.resume(path, payload=payload)
                journey_panel['nonwalking_debt'] = True
                speaker_controls = journey_panel.get('speaker_controls')
                if speaker_controls is not None and not any(
                        getattr(w, 'cget', lambda _k: '')('text')
                        == 'Admit selected speaker'
                        for w in speaker_controls.winfo_children()):
                    tkinter.Button(
                        speaker_controls, text='Admit selected speaker',
                        command=journey_admit_selected_speaker).pack(side='left')
            elif profile == FAREWELL_WALK_PROFILE:
                session.walk_load_position(path, payload=payload)
            elif profile == GUARDIAN_WALK_PROFILE:
                session.walk_load_guardian_position(path, payload=payload)
            elif profile == PAID_L10_PROFILE:
                session.walk_load_paid_l10_position(path, payload=payload)
            elif profile == WALKER_COMPANION_PROFILE:
                session.walk_load_companion_position(path)
            elif profile == RETURNED_COMMANDER_PROFILE:
                session.walk_load_returned_commander_position(
                    path, payload=payload)
            elif profile == L10_5_WALK_PROFILE:
                session.walk_load_l10_5_position(path, payload=payload)
            elif profile == L21_2_WALK_PROFILE:
                session.walk_load_l21_2_position(path, payload=payload)
            elif profile == CAVE_RETURN_WALK_PROFILE:
                session.walk_load_cave_returned_commander_position(
                    path, payload=payload)
            elif profile == PALACE_CAVE_WALK_PROFILE:
                session.walk_load_palace_cave_position(
                    path, payload=payload)
            elif profile == RETURNED_JOURNEY_PROFILE:
                session.walk_load_returned_journey_position(
                    path, payload=payload)
            elif profile == POST_7651_PROFILE:
                session.walk_load_post_7651_position(
                    path, payload=payload)
            elif profile == POST_8390_PROFILE:
                session.walk_load_post_8390_position(
                    path, payload=payload)
            elif profile == COMMANDER_CLOSE_PROFILE:
                session.walk_load_commander_close_position(
                    path, payload=payload)
            elif profile == POST_AUDIENCE_PROFILE:
                session.walk_load_post_audience_position(
                    path, payload=payload)
            elif profile == L33_P333_PROFILE:
                session.walk_load_l33_p333_position(
                    path, payload=payload)
            elif profile == P344_CLOSED_PROFILE:
                session.walk_load_p344_closed_position(
                    path, payload=payload)
            else:
                session.walk_load_journey_position(path, payload=payload)
            journey_panel['ground_goal'] = None
            journey_panel['window'].ground_goal = None
            prepare_journey_panel()
        except Exception as exc:
            journey_panel['nonwalking_debt'] = before_mode
            if not before_mode:
                speaker_controls = journey_panel.get('speaker_controls')
                if speaker_controls is not None:
                    for widget in list(speaker_controls.winfo_children()):
                        try:
                            label = widget.cget('text')
                        except Exception:
                            continue
                        if label == 'Admit selected speaker':
                            widget.destroy()
            journey_panel['ground_goal'] = before_goal
            journey_panel['window'].ground_goal = before_window_goal
            for key, value in before.items():
                if value is missing:
                    if hasattr(session, key):
                        delattr(session, key)
                else:
                    setattr(session, key, value)
            journey_panel['window'].journey_markers = before_window_markers
            journey_panel['window'].journey_marker_level = (
                before_window_marker_level)
            journey_panel['window'].journey_image_size = (
                before_window_image_size)
            for key in panel_keys:
                journey_panel[key] = before_panel[key]
            for key in ('actor_selector', 'exit_selector'):
                combo = journey_panel.get(key)
                if combo is not None:
                    combo.configure(values=before_panel[key + '_values'])
                    combo.set(before_panel[key + '_current'])
            journey_panel['label'].configure(image=before_label_image)
            journey_panel['label'].image = before_label_image
            journey_panel['status'].configure(
                text='Journey load refused: %s' % exc)
            return
        if moving:
            journey_retire_token(active_motion, 'loaded')
        journey_panel['status'].configure(
            text='Journey loaded from %s' % path)

    def open_journey_panel(context='l1_3'):
        if journey_panel['window'] is not None:
            return
        from placed_terminal import PlacedTerminalSession
        journey_panel['nonwalking_debt'] = context == 'debt'
        try:
            if context == 'debt':
                session = PlacedTerminalSession(level='l10_1',
                                                target=(210, 125),
                                                allow_tk=True)
            elif context == 'l10_1':
                target = ((14, 142) if (commander_close_resume
                                        or post_8390_resume
                                        or post_7651_resume) else (210, 125))
                session = PlacedTerminalSession(level='l10_1',
                                                target=target,
                                                allow_tk=True)
            elif context == 'l2_2_1':
                session = PlacedTerminalSession(level='l2_2_1',
                                                target=(110, 63),
                                                allow_tk=True)
            elif context == 'l21_2':
                session = PlacedTerminalSession(level='l21_2',
                                                target=(325, 322),
                                                allow_tk=True)
            elif context == 'l10_2':
                session = PlacedTerminalSession(level='l10_2',
                                                target=(247, 129),
                                                allow_tk=True)
            elif context == 'l3_3':
                session = PlacedTerminalSession(level='l3_3',
                                                target=(173, 152),
                                                area_key='L3_1',
                                                allow_tk=True)
            elif context == 'l3_1':
                session = PlacedTerminalSession(level='l3_1',
                                                target=(194, 64),
                                                area_key='L3_1',
                                                allow_tk=True)
            elif context == 'l3_2':
                session = PlacedTerminalSession(level='l3_2',
                                                target=(110, 85),
                                                area_key='L3_1',
                                                allow_tk=True)
            else:
                session = PlacedTerminalSession(level='l1_3', target=(284, 68),
                                                allow_tk=True)
            resume_profile = None
            resume_applies = journey_resume_path is not None
            payload = None
            profile = None
            if journey_resume_path is not None:
                from placed_checkpoint import (FAREWELL_WALK_PROFILE,
                                               GUARDIAN_WALK_PROFILE,
                                               document_profile, read_payload)
                from placed_checkpoint import (CAVE_RETURN_WALK_PROFILE,
                                               DEBT_REPAID_PROFILE,
                                               L10_5_WALK_PROFILE,
                                               L21_2_WALK_PROFILE,
                                               PALACE_CAVE_WALK_PROFILE,
                                               POST_AUDIENCE_PROFILE,
                                               POST_8390_PROFILE,
                                               L33_P333_PROFILE,
                                               P344_CLOSED_PROFILE,
                                               COMMANDER_CLOSE_PROFILE,
                                               PAID_L10_PROFILE,
                                               RETURNED_COMMANDER_PROFILE,
                                               RETURNED_JOURNEY_PROFILE,
                                               POST_7651_PROFILE,
                                               WALKER_COMPANION_PROFILE)
                payload = journey_resume_payload
                if payload is None:
                    payload = read_payload(journey_resume_path)
                profile = document_profile(payload)
                resume_profile = profile
                if profile == DEBT_REPAID_PROFILE:
                    resume_applies = context == 'l10_2'
                elif profile == PALACE_CAVE_WALK_PROFILE:
                    resume_applies = context == 'l21_2'
                elif profile == FAREWELL_WALK_PROFILE:
                    resume_applies = context == 'l1_3'
                elif profile == L10_5_WALK_PROFILE:
                    resume_applies = context == 'l10_1'
                elif profile in (L21_2_WALK_PROFILE,
                                 CAVE_RETURN_WALK_PROFILE):
                    resume_applies = context == 'l10_1'
                elif profile == COMMANDER_CLOSE_PROFILE:
                    resume_applies = context == 'l10_1'
                elif profile == POST_AUDIENCE_PROFILE:
                    resume_applies = context == 'l21_2'
                elif profile == POST_8390_PROFILE:
                    resume_applies = context == 'l10_1'
                elif profile == L33_P333_PROFILE:
                    resume_applies = context == 'l3_3'
                elif profile == P344_CLOSED_PROFILE:
                    resume_applies = context == 'l3_2'
                elif profile == POST_7651_PROFILE:
                    resume_applies = context == 'l10_1'
            if context == 'l10_2':
                if journey_resume_path is not None:
                    if profile != DEBT_REPAID_PROFILE or not resume_applies:
                        raise PlacedSessionRefused(
                            'the repaid P552 journey requires the earned '
                            'schema24 repaid debt checkpoint')
                    session.resume(journey_resume_path, payload=payload)
                    # The restored repayment has no walker; its exact exits
                    # remain available through the same nonwalking gate used
                    # by the ordinary debt Journey.
                    journey_panel['nonwalking_debt'] = True
            elif context == 'debt':
                # Ordinary unloaded debt acquisition installs no mover and
                # performs no resume/walk setup; every handoff is direct.
                pass
            elif context == 'l3_3':
                if profile != L33_P333_PROFILE or not resume_applies:
                    raise PlacedSessionRefused(
                        'the closed L3_3 P333 journey requires its earned '
                        'schema28 checkpoint')
                session.walk_load_l33_p333_position(
                    journey_resume_path, payload=payload, startup=True)
            elif context == 'l3_2':
                if profile != P344_CLOSED_PROFILE or not resume_applies:
                    raise PlacedSessionRefused(
                        'the completed P344 L3_2 journey requires its earned '
                        'schema32 checkpoint')
                session.walk_load_p344_closed_position(
                    journey_resume_path, payload=payload, startup=True)
            elif context == 'l21_2':
                if profile not in (PALACE_CAVE_WALK_PROFILE,
                                   POST_AUDIENCE_PROFILE) or not resume_applies:
                    raise PlacedSessionRefused(
                        'the palace cave journey requires its earned cave '
                        'request checkpoint')
                if profile == POST_AUDIENCE_PROFILE:
                    session.walk_load_post_audience_position(
                        journey_resume_path, payload=payload, startup=True)
                else:
                    session.walk_load_palace_cave_position(
                        journey_resume_path, payload=payload, startup=True)
            else:
                session.walk_enable()
                if resume_applies:
                    if profile == FAREWELL_WALK_PROFILE:
                        session.walk_load_position(journey_resume_path,
                                                   payload=payload)
                    elif profile == GUARDIAN_WALK_PROFILE:
                        session.walk_load_guardian_position(
                            journey_resume_path, payload=payload)
                    elif profile == PAID_L10_PROFILE:
                        session.walk_load_paid_l10_position(
                            journey_resume_path, payload=payload)
                    elif profile == L10_5_WALK_PROFILE:
                        session.walk_load_l10_5_position(
                            journey_resume_path, payload=payload, startup=True)
                    elif profile == L21_2_WALK_PROFILE:
                        session.walk_load_l21_2_position(
                            journey_resume_path, payload=payload, startup=True)
                    elif profile == CAVE_RETURN_WALK_PROFILE:
                        session.walk_load_cave_returned_commander_position(
                            journey_resume_path, payload=payload, startup=True)
                    elif profile == WALKER_COMPANION_PROFILE:
                        session.walk_load_companion_position(
                            journey_resume_path, startup=True)
                    elif profile == RETURNED_COMMANDER_PROFILE:
                        session.walk_load_returned_commander_position(
                            journey_resume_path, payload=payload, startup=True)
                    elif profile == RETURNED_JOURNEY_PROFILE:
                        session.walk_load_returned_journey_position(
                            journey_resume_path, payload=payload)
                    elif profile == POST_8390_PROFILE:
                        session.walk_load_post_8390_position(
                            journey_resume_path, payload=payload, startup=True)
                    elif profile == POST_7651_PROFILE:
                        session.walk_load_post_7651_position(
                            journey_resume_path, payload=payload, startup=True)
                    elif profile == COMMANDER_CLOSE_PROFILE:
                        session.walk_load_commander_close_position(
                            journey_resume_path, payload=payload, startup=True)
                    else:
                        session.walk_load_journey_position(
                            journey_resume_path, payload=payload)
        except Exception as exc:
            set_port_status('Calculated journey refused: %s' % exc)
            return
        window = tkinter.Toplevel(root)
        window.title('zlato2re calculated journey (PORT_ONLY shared session)')
        window.geometry('1000x990')
        speaker_var = tkinter.StringVar(window)
        if checkpoint_path_explicit:
            journey_default_path = checkpoint_path
        elif (journey_resume_path is not None
              and (resume_profile != FAREWELL_WALK_PROFILE
                   or context == 'l1_3')):
            journey_default_path = journey_resume_path
        else:
            journey_default_path = os.path.join(
                _REPO, 'runs', 'port-checkpoints', 'journey-l1_2-v1.json')
        path_var = tkinter.StringVar(window, value=journey_default_path)
        exit_var = tkinter.StringVar(window)

        label = tkinter.Label(window)
        status_frame = tkinter.Frame(window)
        status_canvas = tkinter.Canvas(status_frame, height=104,
                                       highlightthickness=0)
        status_scroll = tkinter.Scrollbar(status_frame, orient='vertical',
                                          command=status_canvas.yview)
        status_canvas.configure(yscrollcommand=status_scroll.set)
        status = tkinter.Label(status_canvas, justify='left', wraplength=960,
                               anchor='nw')
        status_window = status_canvas.create_window((0, 0), window=status,
                                                    anchor='nw')

        def _status_region(_event=None):
            status_canvas.configure(scrollregion=status_canvas.bbox('all'))

        def _status_width(event):
            status_canvas.itemconfigure(status_window, width=event.width)
            _status_region()

        status.bind('<Configure>', _status_region)
        status_canvas.bind('<Configure>', _status_width)
        status.bind('<MouseWheel>', lambda event: status_canvas.yview_scroll(
            int(-event.delta / 120), 'units'))
        status_canvas.pack(side='left', fill='both', expand=True)
        status_scroll.pack(side='right', fill='y')
        window.journey_status = status
        window.journey_status_canvas = status_canvas
        control_canvas = tkinter.Canvas(window, highlightthickness=0)
        control_scroll = tkinter.Scrollbar(window, orient='vertical',
                                           command=control_canvas.yview)
        control_canvas.configure(yscrollcommand=control_scroll.set)
        control_body = tkinter.Frame(control_canvas)
        control_window = control_canvas.create_window(
            (0, 0), window=control_body, anchor='nw')

        def _control_region(_event=None):
            control_canvas.configure(scrollregion=control_canvas.bbox('all'))

        def _control_width(event):
            control_canvas.itemconfigure(control_window, width=event.width)
            _control_region()

        control_body.bind('<Configure>', _control_region)
        control_canvas.bind('<Configure>', _control_width)
        control_canvas.bind(
            '<MouseWheel>',
            lambda event: control_canvas.yview_scroll(
                int(-event.delta / 120), 'units'))
        window.journey_controls_canvas = control_canvas
        window.journey_controls_body = control_body
        window.columnconfigure(0, weight=1)
        window.rowconfigure(0, weight=3)
        window.rowconfigure(2, weight=2)
        label.grid(row=0, column=0, sticky='nsew')
        status_frame.grid(row=1, column=0, sticky='ew')
        control_canvas.grid(row=2, column=0, sticky='nsew')
        control_scroll.grid(row=2, column=1, sticky='ns')
        path_controls = tkinter.Frame(control_body)
        path_controls.pack(fill='x')
        exit_controls = tkinter.Frame(control_body)
        exit_controls.pack(fill='x')
        controls = tkinter.Frame(control_body)
        controls.pack(fill='x')
        journey_panel['speaker_controls'] = controls
        actions = tkinter.Frame(control_body)
        actions.pack(fill='x')
        motion_controls = tkinter.Frame(control_body)
        motion_controls.pack(fill='x')
        choices = tkinter.Frame(control_body)
        choices.pack(fill='x')
        tkinter.Entry(path_controls, textvariable=path_var, width=54).pack(side='left')
        tkinter.Button(path_controls, text='Save journey',
                       command=journey_save).pack(side='left')
        tkinter.Button(path_controls, text='Load journey',
                       command=journey_load).pack(side='left')
        tkinter.Button(controls, text='Open / nearest speaker',
                       command=journey_open_or_choose).pack(side='left')
        if journey_panel.get('nonwalking_debt'):
            tkinter.Button(controls, text='Admit selected speaker',
                           command=journey_admit_selected_speaker).pack(side='left')
        from tkinter import ttk
        exit_selector = ttk.Combobox(exit_controls, textvariable=exit_var,
                                     state='readonly', width=52)
        exit_selector.pack(side='left')
        exit_selector.bind('<<ComboboxSelected>>', journey_select_exit)
        tkinter.Button(exit_controls, text='List exits',
                       command=journey_list_exits).pack(side='left')
        tkinter.Button(exit_controls, text='Take selected exit',
                       command=journey_take_exit).pack(side='left')
        tkinter.Button(motion_controls, text='Stop',
                       command=journey_stop_motion).pack(side='left')
        tkinter.Button(motion_controls, text='Approach selected exit',
                       command=journey_exit_approach).pack(side='left')
        if getattr(session, 'walker', None) is not None:
            tkinter.Label(motion_controls,
                          text='Map: left-click walks; right-click selects an '
                               'exit or a speaker (no travel; Go uses the '
                               'speaker)').pack(side='left')
        tkinter.Button(exit_controls, text='Step up',
                       command=lambda: journey_step(0, -1)).pack(side='left')
        tkinter.Button(exit_controls, text='Step left',
                       command=lambda: journey_step(-1, 0)).pack(side='left')
        tkinter.Button(exit_controls, text='Step right',
                       command=lambda: journey_step(1, 0)).pack(side='left')
        tkinter.Button(exit_controls, text='Step down',
                       command=lambda: journey_step(0, 1)).pack(side='left')
        tkinter.Button(exit_controls, text='Local map',
                       command=journey_local_map).pack(side='left')

        from tkinter import ttk
        actor_selector = ttk.Combobox(controls, textvariable=speaker_var,
                                      state='readonly', width=52)
        actor_selector.pack(side='left')
        actor_selector.bind('<<ComboboxSelected>>', journey_select_actor)
        tkinter.Button(controls, text='Go to selected actor',
                       command=journey_go_selected_actor).pack(side='left')
        tkinter.Button(controls, text='List speakers',
                       command=journey_list_speakers).pack(side='left')
        tkinter.Button(actions, text='Party',
                       command=open_journey_party).pack(side='left')
        tkinter.Button(actions, text='Inventory',
                       command=open_journey_inventory).pack(side='left')
        tkinter.Button(actions, text='Recipient owners',
                       command=journey_owners).pack(side='left')
        tkinter.Button(actions, text='Trade preview',
                       command=journey_trade_preview).pack(side='left')
        tkinter.Button(actions, text='Journal',
                       command=lambda: journey_text('journal')).pack(side='left')
        tkinter.Button(actions, text='Dismiss',
                       command=journey_dismiss).pack(side='left')
        tkinter.Button(actions, text='Restart',
                       command=journey_restart).pack(side='left')
        if post_8390_resume:
            tkinter.Button(actions, text='Re-admit post-8390 capital',
                           command=journey_readmit_post_8390).pack(side='left')
        # RE-C667 r3 (3001): teach the gesture on the panel itself.
        # The window is grid-managed; the hint packs into the
        # pack-managed actions frame (a window-level pack mixed
        # managers and the exception was swallowed in r2).
        if getattr(session, 'walker', None) is not None:
            tkinter.Label(
                actions,
                text='Click open ground to walk; double-click it to run '
                     '(PORT_ONLY pace). Right-click selects a marker.').pack(fill='x')
        label.bind('<Button-1>', journey_marker_click)
        label.bind('<Button-3>', journey_marker_select)
        journey_panel.update({'window': window, 'session': session,
                              'label': label, 'image_label': label,
                              'status': status,
                              'choices': choices, 'speaker_var': speaker_var,
                              'path_var': path_var, 'exit_var': exit_var,

                              'actor_selector': actor_selector,
                              'audio_view': None, 'audio_note': '',
                              'actor_rows': [], 'actor_choice': None,
                              'actor_error': None,
                              'exit_selector': exit_selector,
                              'exit_rows': [], 'exit_choice': None,
                              'journal_window': None, 'journal_body': None,
                              'journal_signature': None,
                              'inventory_window': None, 'inventory_list': None,
                              'inventory_detail': None, 'inventory_total': None,
                              'inventory_signature': None, 'inventory_rows': (),
                              'inventory_selection': None,
                              'inventory_error': False,
                              'party_window': None, 'party_body': None,
                              'party_signature': None,
                              'trade_window': None, 'trade_list': None,
                              'trade_detail': None, 'trade_page_var': None,
                              'trade_page_text': None, 'trade_binding_text': None,
                              'trade_preview_ref': None, 'trade_bounds': None,
                              'trade_dismissed_ref': None})
        def _journey_closed(event):
            if event.widget is not window:
                return
            close_journey_journal()
            close_journey_inventory()
            close_journey_party()
            close_journey_trade_preview()
            journey_cancel_motion('panel closed')
            # Release only this panel's launcher slot. The receiver and child
            # views above have already been retired through their owners.
            if journey_panel.get('window') is window:
                journey_panel.update({
                    'window': None, 'session': None, 'label': None,
                    'image_label': None, 'status': None, 'choices': None,
                    'motion': None, 'ground_goal': None, 'audio_view': None,
                    'markers': (), 'marker_level': None, 'last_exit': None,
                    'actor_rows': (), 'actor_choice': None,
                    'actor_error': None, 'exit_rows': (), 'exit_choice': None})
        window.bind('<Destroy>', _journey_closed)
        if os.environ.get('ZLATO2RE_TK_UI') == '1':
            window.test_hooks = {
                'state': state,
                'session': session,
                'player': player,
                'movement': locals().get('movement'),
                'on_image_click': on_image_click,
                'toggle_inventory': toggle_inventory,
                'on_key': on_key,
                'inventory_hud_rect': inventory_hud_rect,
                'frame_size': lambda: holder.get('display_size'),
                'base_size': (static_hud_layer.size
                              if static_hud_layer is not None else None),
                'refresh_journey': prepare_journey_panel,
                'audio_backend': audio_backend,
            }
        def journey_authority_key(event):
            key = (getattr(event, 'keysym', '') or '').casefold()
            if key == 'd':
                status.configure(
                    text='Progression is in the calculated journey panel.')
                return 'break'
            if key == 'v':
                status.configure(
                    text='Inventory is in the calculated journey panel.')
                return 'break'
            return None
        window.bind('<KeyPress-d>', journey_authority_key)
        window.bind('<KeyPress-v>', journey_authority_key)
        held_journey_keys = set()
        journey_key_actions = {
            'up': lambda: journey_step(0, -1),
            'down': lambda: journey_step(0, 1),
            'left': lambda: journey_step(-1, 0),
            'right': lambda: journey_step(1, 0),
            'm': journey_local_map,
            'return': journey_open_or_choose,
        }
        for digit in '123456789':
            journey_key_actions[digit] = (
                lambda digit=digit: journey_choose_ordinal(int(digit)))

        def journey_choose_ordinal(ordinal):
            current = journey_panel['session']
            if current is None:
                return
            view = current.view
            selectable = tuple((view or {}).get('selectable_keys') or ())
            if view is None or not 1 <= ordinal <= len(selectable):
                status.configure(
                    text='Journey key refused: no current offered reply %d'
                    % ordinal)
                return
            choose_journey_reply(selectable[ordinal - 1],
                                 prefix='Journey key refused')

        def journey_key_press(event):
            key = (getattr(event, 'keysym', '') or '').casefold()
            # The physical M key reports keycode 77 but an untranslated '??'
            # keysym on this Tk/host. Accept that layout-independent keycode
            # only for the map action; this is not a native key-map claim.
            if key not in journey_key_actions and getattr(
                    event, 'keycode', None) == 77:
                key = 'm'
            if key not in journey_key_actions:
                return None
            try:
                editable = str(event.widget.winfo_class()).casefold() in (
                    'entry', 'tentry', 'text', 'ttext', 'spinbox', 'tspinbox',
                    'tcombobox')
            except Exception:
                editable = True
            if editable:
                return None
            if not _primary_key_event_allowed(event, window):
                return 'break'
            if key in held_journey_keys:
                return 'break'
            held_journey_keys.add(key)
            journey_gesture_break()
            journey_key_actions[key]()
            return 'break'

        def journey_key_release(event):
            key = (getattr(event, 'keysym', '') or '').casefold()
            if key not in journey_key_actions and getattr(
                    event, 'keycode', None) == 77:
                key = 'm'
            if key in journey_key_actions:
                held_journey_keys.discard(key)
                return 'break'
            return None

        def journey_focus_out(_event):
            held_journey_keys.clear()

        window.bind('<KeyPress>', journey_key_press, add='+')
        window.bind('<KeyRelease>', journey_key_release, add='+')
        window.bind('<FocusOut>', journey_focus_out, add='+')
        window.on_key = on_key
        try:
            prepare_journey_panel()
        except Exception as exc:
            # A refused first frame must not leave a half-open journey owning
            # the launcher slot. Destroy runs the same panel lifecycle.
            window.destroy()
            text = 'Calculated journey refused: %s' % exc
            if journey_launcher['status'] is not None:
                journey_launcher['status'].configure(text=text)
            set_port_status(text)
            return
        if journey_launcher['status'] is not None:
            journey_launcher['status'].configure(text='')

    if scene.name.casefold() == 'l3_1' and levels_pak is not None:
        tkinter.Button(details_parent if display_fit_mode else root,
                       text='Open calculated L3_1 journey (PORT_ONLY)',
                       command=lambda: open_journey_panel('l3_1')).pack()
    if scene.name.casefold() == 'l1_3' and levels_pak is not None:
        tkinter.Button(details_parent if display_fit_mode else root,
                       text='Open calculated journey (PORT_ONLY shared session)',
                       command=open_journey_panel).pack()
        tkinter.Button(details_parent if display_fit_mode else root,
                       text='Open l10_1 commander payment journey (PORT_ONLY)',
                       command=lambda: open_journey_panel('l10_1')).pack()
        tkinter.Button(details_parent if display_fit_mode else root,
                       text='Open l2_2_1 Zemfira companion journey (PORT_ONLY)',
                       command=lambda: open_journey_panel('l2_2_1')).pack()
        tkinter.Button(details_parent if display_fit_mode else root,
                       text='Open nonwalking debt Journey (PORT_ONLY)',
                       command=lambda: open_journey_panel('debt')).pack()
        if palace_cave_resume:
            tkinter.Button(
                details_parent if display_fit_mode else root,
                text='Open earned palace cave journey (PORT_ONLY)',
                command=lambda: open_journey_panel('l21_2')).pack()
        if post_audience_resume:
            tkinter.Button(
                details_parent if display_fit_mode else root,
                text='Open earned post-audience cave journey (PORT_ONLY)',
                command=lambda: open_journey_panel('l21_2')).pack()
        if post_7651_resume:
            tkinter.Button(
                details_parent if display_fit_mode else root,
                text='Open earned post-7651 Commander journey (PORT_ONLY)',
                command=lambda: open_journey_panel('l10_1')).pack()
        if commander_close_resume:
            tkinter.Button(
                details_parent if display_fit_mode else root,
                text='Open earned Commander close journey (PORT_ONLY)',
                command=lambda: open_journey_panel('l10_1')).pack()
        if post_8390_resume:
            tkinter.Button(
                details_parent if display_fit_mode else root,
                text='Open earned post-8390 reward journey (PORT_ONLY)',
                command=lambda: open_journey_panel('l10_1')).pack()
        if l33_p333_resume:
            tkinter.Button(
                details_parent if display_fit_mode else root,
                text='Open earned L3_3 P333 journey (PORT_ONLY)',
                command=lambda: open_journey_panel('l3_3')).pack()
        if p344_closed_resume:
            tkinter.Button(
                details_parent if display_fit_mode else root,
                text='Open completed P344 L3_2 journey (PORT_ONLY)',
                command=lambda: open_journey_panel('l3_2')).pack()
    if scene.name.casefold() == 'l10_2':
        tkinter.Button(
            details_parent if display_fit_mode else root,
            text='Open earned repaid P552 journey (PORT_ONLY)',
            command=lambda: open_journey_panel('l10_2')).pack()
        journey_launcher['status'] = tkinter.Label(
            details_parent if display_fit_mode else root, text='',
            wraplength=max(260, frame_width), justify='left', anchor='w')
        journey_launcher['status'].pack(fill='x')

    if travel_edge is not None and scene.name.casefold() != 'l1_3':
        travel_notice_label = tkinter.Label(
            details_parent if display_fit_mode else root,
            text=('PORT_ONLY explicit scene switch: loads packaged %s through '
                  '%s and resolves its named points_entrance record. It does '
                  'not require mover proximity, execute native trigger/map '
                  'dispatch, adjust occupancy, create/reposition the player, '
                  'or map the entry cell to viewer pixels.'
                  % (travel_edge.target_level, travel_edge.script_name)),
            wraplength=max(260, frame_width))
        travel_notice_label.pack()
        travel_button = tkinter.Button(
            details_parent if display_fit_mode else root,
            text=('PORT_ONLY: load %s scene via %s'
                  % (travel_edge.target_level, travel_edge.script_name)),
            command=run_port_only_scene_switch)
        travel_button.pack()
    if movement is not None:
        route_control_button = tkinter.Button(
            details_parent, text='Enable frozen synthetic occupancy control (SW routes only)',
            command=toggle_route_control)
        pack_content(route_control_button)
    if port_only_mode:
        if placed_session is None:
            tkinter.Button(
                details_parent, text='Run PORT_ONLY approach path',
                command=run_port_only_approach).pack()
        if state.get('placed_session') is not None:
            tkinter.Button(
                primary_action_buttons, text='Open nearby person [P]',
                command=open_placed_here).pack(side='left')
            tkinter.Button(
                primary_action_buttons, text='Dismiss [Esc]',
                command=dismiss_placed_page).pack(side='left')
            checkpoint_status_label = tkinter.Label(
                primary_controls_frame,
                text=('Calculated l10_1 commander session (PORT_ONLY). '
                      'Save/Load require a closed original profile within reach; '
                      'player/camera/world are not restored.'),
                wraplength=max(260, frame_width))
            checkpoint_status_label.pack()
            checkpoint_button = tkinter.Button(
                primary_action_buttons, text='Save Hero session (PORT_ONLY)',
                command=save_placed_session, state='disabled')
            checkpoint_button.pack(side='left')
            checkpoint_load_button = tkinter.Button(
                primary_action_buttons, text='Load Hero session (PORT_ONLY)',
                command=load_placed_session, state='disabled')
            checkpoint_load_button.pack(side='left')
    elif movement is None and not calculated_journey_available:
        kotar_button = tkinter.Button(
            primary_action_buttons if display_fit_mode else details_parent,
            text='Start admitted Kotar (packaged initial world state)',
            command=start_kotar_dialogue)
        pack_content(kotar_button,
                     side='left' if display_fit_mode else 'top')

        if dialogue_pages:
            kotar_notice_label = tkinter.Label(
                details_parent,
                text='Kotar state writes and the selected Hero item grant are '
                'calculated. Quest registration is consumed on the next port '
                'event turn with enqueue-time dates; close clears the presentation '
                'cache. Full Type12, completion invocation and native close/pause '
                'timing remain unsupported.',
                wraplength=max(260, frame_width))
            kotar_notice_label.pack()
            checkpoint_status_label = tkinter.Label(
                details_parent,
                text=('Resumed a calculated closed Kotar session (PORT_ONLY); '
                      'clock rebased. Load replaces only checkpointed Kotar '
                      'fields. Player/camera/world state is not restored; '
                      'this is not a native save.'
                      if resumed_session is not None else
                      'PORT_ONLY: save/load only at supported drained closed '
                      'boundaries. Load replaces checkpointed Kotar fields, '
                      'not player/camera/world state.'),
                wraplength=max(260, frame_width))
            checkpoint_status_label.pack()
            checkpoint_button = tkinter.Button(
                details_parent, text='Checkpoint waits for a drained closed Kotar session',
                command=save_kotar_checkpoint, state='disabled')
            checkpoint_button.pack()
            checkpoint_load_button = tkinter.Button(
                primary_action_buttons if display_fit_mode else details_parent,
                text='Load waits for a drained closed Kotar session',
                command=load_kotar_checkpoint, state='disabled')
            pack_content(checkpoint_load_button,
                         side='left' if display_fit_mode else 'top')
            restart_button = tkinter.Button(
                primary_action_buttons if display_fit_mode else details_parent,
                text='Restart waits for a drained closed Kotar session',
                command=restart_kotar_scenario, state='disabled')
            pack_content(restart_button,
                         side='left' if display_fit_mode else 'top')
    elif movement is not None:
        # RE-C042: the calculated RL_5 session's own PORT_ONLY checkpoint.
        # It preserves settled position, camera, heading and follow mode plus
        # the admitted party roster, dialogue overrides and stored policy.
        # It is not a native save or world restore.
        checkpoint_status_label = tkinter.Label(
            primary_controls_frame if movement is not None else details_parent,
            text=('Resumed a calculated RL_5 session (PORT_ONLY); position, '
                  'camera, heading, follow mode, roster, overrides and stored '
                  'policy were restored. Slot selection only changes the '
                  'Save/Load destination; Restart does not write either slot.'
                  if resumed_rl5_session is not None else
                  'PORT_ONLY RL_5 controls: select slot 1 or 2; Save/Load '
                  'target only the selected project-local file. Selection '
                  'and Restart do not write either checkpoint or alter the '
                  'live session.'),
            wraplength=max(260, frame_width))
        if movement is not None:
            checkpoint_status_label.pack(fill='x')
        else:
            checkpoint_status_label.pack()
        live_companion_order_label = tkinter.Label(
            primary_controls_frame if movement is not None else details_parent,
            text='', anchor='w', justify='left',
            wraplength=max(260, frame_width))
        live_companion_order_label.pack(fill='x')
        checkpoint_parent = (primary_controls_frame if movement is not None
                             else details_parent)
        checkpoint_destination_label = tkinter.Label(
            checkpoint_parent, text='', anchor='w', justify='left',
            wraplength=max(260, frame_width))
        checkpoint_destination_label.pack(fill='x')
        checkpoint_selector_frame = tkinter.Frame(checkpoint_parent)
        checkpoint_slot1_button = tkinter.Button(
            checkpoint_selector_frame, text='Select slot 1',
            command=lambda: select_rl5_checkpoint_slot(1), state='disabled')
        checkpoint_slot1_button.pack(side='left')
        checkpoint_slot2_button = tkinter.Button(
            checkpoint_selector_frame, text='Select slot 2',
            command=lambda: select_rl5_checkpoint_slot(2), state='disabled')
        checkpoint_slot2_button.pack(side='left')
        checkpoint_selector_frame.pack(fill='x')
        checkpoint_preview_button = tkinter.Button(
            checkpoint_selector_frame, text='Refresh saved previews',
            command=refresh_rl5_checkpoint_summaries, state='disabled')
        checkpoint_preview_button.pack(side='left')
        checkpoint_preview_frame = tkinter.LabelFrame(
            details_parent, text='RL_5 saved-content previews (PORT_ONLY)')
        tkinter.Label(
            checkpoint_preview_frame,
            text=('Last explicit Refresh only; these rows describe saved files, '
                  'not live state or guaranteed Load eligibility. Load always '
                  'rereads and validates current bytes.'),
            anchor='w', justify='left',
            wraplength=max(260, frame_width)).pack(fill='x')
        for preview_slot in (1, 2):
            summary_label = tkinter.Label(
                checkpoint_preview_frame,
                text=('Slot %d: Not inspected. Use Refresh saved previews.'
                      % preview_slot),
                anchor='w', justify='left',
                wraplength=max(260, frame_width))
            summary_label.pack(fill='x')
            checkpoint_summary_labels[preview_slot] = summary_label
        checkpoint_preview_frame.pack(fill='x')
        checkpoint_button = tkinter.Button(
            primary_action_buttons if movement is not None else details_parent,
            text='Save calculated RL_5 checkpoint (PORT_ONLY)',
            command=save_rl5_checkpoint, state='disabled')
        pack_content(checkpoint_button,
                     side='left' if movement is not None else 'top')
        checkpoint_load_button = tkinter.Button(
            primary_action_buttons if movement is not None else details_parent,
            text='Load waits for a settled synchronized closed RL_5 session',
            command=load_rl5_checkpoint, state='disabled')
        pack_content(checkpoint_load_button,
                     side='left' if movement is not None else 'top')
        restart_button = tkinter.Button(
            primary_action_buttons if movement is not None else details_parent,
            text='Restart calculated RL_5 scenario (PORT_ONLY)',
            command=restart_rl5_scenario, state='disabled',
            wraplength=max(160, frame_width // 2), justify='center')
        pack_content(restart_button,
                     side='left' if movement is not None else 'top')
    spell_button = tkinter.Button(
        details_parent,
        text='Preview BoilingBlood effect frames (PORT_ONLY)',
        command=open_spell_effect_preview)
    spell_button.pack()
    # RE-C040: the saved session Hero's own attribute record has its OWN
    # ordinary control and its OWN read-only label, independent of the
    # selected inventory record.
    session_hero_attributes_button = tkinter.Button(
        details_parent, text='Show saved Hero attributes (READ_ONLY)',
        command=toggle_session_hero_attributes)
    pack_content(session_hero_attributes_button)
    inventory_button = tkinter.Button(
        details_parent, text='Show inventory preview (PORT_ONLY)',
        command=toggle_inventory)
    if not calculated_journey_available:
        if dialogue_pages:
            pack_content(inventory_button)
        else:
            inventory_button.pack()
    quest_button = None
    if current_quests is not None and not calculated_journey_available:
        quest_button = tkinter.Button(
            primary_action_buttons if display_fit_mode else details_parent,
            text='Open storyline journal (calculated registrations)',
            command=open_quest_journal)
        pack_content(quest_button,
                     side='left' if display_fit_mode else 'top')
    battle_button = tkinter.Button(
        details_parent, text='Run demo battle (PORT_ONLY)',
        command=run_demo_battle)
    battle_button.pack()
    cast_button = tkinter.Button(
        details_parent, text='Cast demo spell (PORT_ONLY)',
        command=run_demo_cast)
    cast_button.pack()
    # the spellbook entry the next Cast uses: a real player control over
    # the ordered known entries, never hidden internal state
    cast_selector_label = tkinter.Label(
        details_parent, text='Spellbook entry (next cast):', anchor='w')
    cast_selector_label.pack(fill='x')
    cast_selector = tkinter.Listbox(details_parent, height=4,
                                    exportselection=False)
    cast_selector.pack(fill='x')

    def cast_selection_changed(_event=None):
        chosen = cast_selector.curselection()
        if chosen:
            state['cast_index'] = int(chosen[0])

    cast_selector.bind('<<ListboxSelect>>', cast_selection_changed)

    def sync_cast_selector():
        """The selector shows the ordered entries and marks the pending one.

        The saved cast record is the only source; a loaded save replaces
        the list, and an admitted cast advances the mark. A refused cast
        leaves the index (and so the selection) untouched.
        """
        cast_inputs = state.get('saved_cast')
        techs = (list(cast_inputs[4])
                 if cast_inputs is not None and len(cast_inputs) > 4 else [])
        if list(cast_selector.get(0, 'end')) != techs:
            cast_selector.delete(0, 'end')
            for name in techs:
                cast_selector.insert('end', name)
        if not techs:
            return
        index = state.get('cast_index', 0) % len(techs)
        current = cast_selector.curselection()
        if not current or current[0] != index:
            cast_selector.selection_clear(0, 'end')
            cast_selector.selection_set(index)
            cast_selector.see(index)

    sync_cast_selector()
    # In the RL_5 window these controls and the compact status sit in the
    # bar above the map; elsewhere they stay in the details pane.
    skirmish_host = skirmish_bar if skirmish_bar is not None else details_parent
    skirmish_side = 'left' if skirmish_bar is not None else 'top'
    skirmish_button = tkinter.Button(
        skirmish_host, text='Skirmish attack vs Ilon (PORT_ONLY)',
        command=run_skirmish_attack)
    skirmish_button.pack(side=skirmish_side)
    skirmish_end_button = tkinter.Button(
        skirmish_host, text='Skirmish end turn (PORT_ONLY)',
        command=run_skirmish_end_turn)
    skirmish_end_button.pack(side=skirmish_side)
    training_button = tkinter.Button(
        skirmish_host, text='Training skirmish: off',
        command=toggle_skirmish_training)
    training_button.pack(side=skirmish_side)
    state['battle_label'] = tkinter.Label(
        skirmish_host, text='', anchor='w', justify='left')
    state['battle_label'].pack(
        side=skirmish_side, fill='x' if skirmish_bar is not None else 'none',
        expand=skirmish_bar is not None)
    state['skirmish_report_label'] = tkinter.Label(
        details_parent, text='', anchor='w', justify='left')
    state['skirmish_report_label'].pack(fill='x')
    state['skirmish_lmb_hint'] = tkinter.Label(
        details_parent, text='', anchor='w', justify='left', fg='#555555')
    state['skirmish_lmb_hint'].pack(fill='x')
    if (dialogue_pages and display_fit_mode
            and not calculated_journey_available):
        calculated_clock_status_label = tkinter.Label(
            primary_controls_frame, anchor='w', justify='left',
            wraplength=max(260, frame_width))
        calculated_clock_status_label.pack(fill='x')
        calculated_clock_toggle_button = tkinter.Button(
            primary_action_buttons,
            text='Hold calculated clock (PORT_ONLY)',
            command=toggle_calculated_clock)
        calculated_clock_toggle_button.pack(side='left')
    # The affordance follows the actual availability: an explicit --save-file
    # installs the same entries as the browser callback, so the button is
    # enabled there too (the browser keeps enabling it after a load).
    saved_owner_items_button = tkinter.Button(
        details_parent, text='Show saved owner-item records (READ_ONLY)',
        command=open_saved_owner_items,
        state=('normal' if state.get('saved_wallet') is not None
               else 'disabled'))
    saved_owner_items_button.pack()
    tkinter.Button(
        details_parent, text='Browse save slots (READ_ONLY / PORT_ONLY)',
        command=open_save_browser).pack()
    if sef_inventory_records:
        tkinter.Button(
            details_parent, text='Show SEF inventory preview (PORT_ONLY)',
            command=open_trade_preview).pack()
    tkinter.Button(
        details_parent, text='Open global-map preview (PORT_ONLY)',
        command=open_global_map_preview).pack()
    tkinter.Button(
        viewport_controls, text='Quit viewer', command=quit_viewer).pack(
            side='right')

    if os.environ.get('ZLATO2RE_TK_FOCUS') == '1':
        root.focus_force()
    output_dir = _project_output_dir(out_dir)
    os.makedirs(output_dir, exist_ok=True)
    _overlay_static_hud(
        compose_world_view(),
        static_hud_layer).save(os.path.join(output_dir, 'play_start.png'))
    def clock_tick():
        if (calculated_journey_available or state['done']
                or state['game_clock'] is None):
            state['clock_after_id'] = None
            return
        state['game_clock'] = state['game_clock'].update(
            int(time.monotonic() * 1000))
        refresh_calculated_clock_controls()
        state['clock_after_id'] = root.after(50, clock_tick)

    if current_clock is not None and not calculated_journey_available:
        state['clock_after_id'] = root.after(50, clock_tick)

    refresh()
    refresh_kotar_admission_button()
    refresh_calculated_clock_controls()
    if display_fit_mode:
        root.bind('<Configure>', schedule_fitted_display_refresh, add='+')

    root.mainloop()
    if audio_backend is not None:
        audio_backend.close()
    final_frame = holder.get('frame')
    if final_frame is None:
        final_frame = _overlay_static_hud(
            compose_world_view(),
            static_hud_layer)
    final_frame.save(os.path.join(output_dir, 'play_last.png'))
    return player


def _project_output_dir(path):
    from pathlib import Path
    from automation.host_paths import immutable_input_roots

    output = Path(path).expanduser().resolve()
    project = Path(_REPO).resolve()
    if not output.is_relative_to(project):
        raise ValueError('output must stay inside the resolved project root')
    for key, root in immutable_input_roots().items():
        protected = Path(root).resolve()
        if output == protected or output.is_relative_to(protected):
            raise ValueError('output overlaps immutable input %s' % key)
    return os.fspath(output)


def _validated_stage2_capture(capture):
    """Accept only the screenshot-gated 31B4 -> 52 capture, not VM semantics."""
    from datetime import datetime
    from interaction import type12_dialogue_keys

    if (capture.get('status') != 'PROVEN_RUNTIME'
            or capture.get('run_id') != 'kotar-probe-lifetime-preflight-iter545'):
        raise ValueError('stage-2 selection lacks successful capture provenance')
    source, target = capture['record'], capture['next_record']
    def keys(record):
        return type12_dialogue_keys(bytes.fromhex(
            record['record_prefix_hex'] + record['reply_entries_hex']))
    if (keys(source) != (0x31b3, [0x31b4, 0x3aad])
            or keys(target) != (0x52, [0x31b7, 0x3aad])
            or source.get('selected_reply_key') != '0x31b4'
            or source.get('selection_transition', {}).get('transition_verified') is not True
            or target.get('selected_reply_key') is not None):
        raise ValueError('stage-2 captured edge disagrees with verified records')
    visible_rows = target.get('visible_reply_rows')
    visible_evidence = target.get('visible_reply_evidence', {})
    screenshot_path = (
        'runs/kotar-probe-lifetime-preflight-iter545/screenshots/'
        'step-026-kotar-stage3-after-31b4.png')
    artifacts = capture.get('artifact_sha256', {})
    if (not isinstance(visible_rows, list)
            or any(not isinstance(row, dict) for row in visible_rows)
            or [row.get('reply_key') for row in visible_rows]
            != [hex(key) for key in keys(target)[1]]
            or any(not isinstance(row.get('text'), str) or not row['text']
                   for row in visible_rows)
            or visible_evidence.get('path') != screenshot_path
            or visible_evidence.get('sha256') != artifacts.get(screenshot_path)
            or visible_evidence.get('sdb_resource')
            != 'sdb\\dialogs\\dialogsphrases.sdb'
            or visible_evidence.get('sdb_payload_sha256')
            != capture.get('sdb_payload_sha256')):
        raise ValueError('stage-3 visible replies lack screenshot-backed row evidence')
    hits = capture['post_record_hits']
    if (len(hits) != 2
            or {h['address'] for h in hits} != {'0x120c706c', '0x120a0f9c'}
            or len({h['record_ptr'] for h in hits}) != 1
            or not all(datetime.fromisoformat(capture['selection_utc'])
                       < datetime.fromisoformat(h['utc'])
                       < datetime.fromisoformat(capture['post_screen_utc'])
                       for h in hits)):
        raise ValueError('stage-2 paired records lack temporal association')
    return source, target


_KOTAR_CSCRIPT_RESOURCE = (
    'scripts\\dialogs\\l1_1\\l1_3.p1_kotar.d1.age.cs')

def _kotar_dialogue_binding(pak_levels, pak_scripts, level='l1_3'):
    """Resolve only the authored Kotar core trigger into the strict port slice.

    This binds the level's declared actor resource and scr_dialog key to the
    guarded RS_StartDialog call and exact packaged CScript.  It does not recover
    the engine's placement/interact admission rule; the viewer's entry control
    remains PORT_ONLY.
    """
    import re
    from dialogue_key import CALL, DialogueResolver
    from sef_text import persons_of

    if level.casefold() != 'l1_3':
        raise ValueError('the bounded dialogue binding supports only l1_3')
    actors = [person for person in persons_of(pak_levels, level)
              if str(person.get('resource', '')).casefold()
              == 'l1_3.p1_kotar']
    if len(actors) != 1 or 'position' not in actors[0]:
        raise ValueError('l1_3 must declare exactly one placed Kotar actor')
    actor = actors[0]
    target = actor['resource']
    key = actor.get('scr_dialog')
    if not isinstance(key, str) or not key:
        raise ValueError('Kotar actor lacks its declared scr_dialog reference')

    core = 'levels\\single\\l1_3\\scripts\\core.scr'
    if core not in pak_levels.by_name:
        raise ValueError('l1_3 scripted trigger source is unavailable')
    source = pak_levels.read(core).decode('cp1251', 'ignore')
    guarded = re.search(
        r'RS_IsPersonExistsI\s*\(\s*"l1_3"\s*,\s*"%s"\s*\)'
        % re.escape(target), source, re.IGNORECASE)
    calls = [(match.group(1), match.group(2))
             for match in CALL.finditer(source)]
    exact = [(entity, dialogue_key) for entity, dialogue_key in calls
             if entity.casefold() == target.casefold()
             and dialogue_key.casefold() == key.casefold()]
    if guarded is None or len(exact) != 1:
        raise ValueError(
            'Kotar core trigger no longer guards and starts its declared actor/key')

    resource, method = DialogueResolver(pak_scripts).resolve(key)
    if method != 'path' or resource is None:
        raise ValueError('Kotar scr_dialog does not resolve by exact dialogue path')
    if resource.casefold() != _KOTAR_CSCRIPT_RESOURCE.casefold():
        raise ValueError(
            'resolved CScript is outside the supported strict Kotar evaluator')
    return {
        'level': level.casefold(),
        'actor_resource': target,
        'dialogue_key': key,
        'caller': core,
        'caller_target': exact[0][0],
        'caller_key': exact[0][1],
        'script_resource': resource,
        'resolution': method,
        'admission': 'PORT_ONLY',
    }


def _kotar_script_nodes(pak_levels, pak_scripts, level='l1_3'):
    """Load the strict graph through its declared actor/caller resource link."""
    from cs_reader import read_cs
    binding = _kotar_dialogue_binding(pak_levels, pak_scripts, level)
    parsed = read_cs(pak_scripts.read(binding['script_resource']))
    if (parsed['tier'] != 'A' or parsed['end'] != parsed['size']
            or parsed['out_of_range_links']):
        raise ValueError('Kotar CScript graph is not a closed Tier-A stream')
    return parsed['nodes']


def _rl5_checkpoint_resource_blobs(native_snapshot_id=None):
    """Identity of the exact configured inputs used by an RL_5 session."""
    import json
    from automation.host_paths import resolve_host_path
    from save_browser import configured_save_slots

    blobs = {}
    data = pak_data_dir()
    for name in ('levels.pak', 'scripts.pak', 'sdb.pak'):
        with open(os.path.join(data, name), 'rb') as stream:
            blobs[name] = stream.read()

    project = resolve_host_path('project_root', must_exist=True)
    slots = [slot for slot in configured_save_slots()
             if slot.saved_area_key == 'RL_5']
    if len(slots) != 1:
        raise ValueError('expected one configured RL_5 save, found %d'
                         % len(slots))
    save_path = (resolve_host_path('authoritative_zlato2', must_exist=True)
                 / 'Saves' / slots[0].file_name)
    blobs['save:' + slots[0].file_name] = save_path.read_bytes()

    movement_name = 'slot1-rl5-movement.json'
    terrain_name = 'slot1-rl5-terrain-routing.json'
    snapshot_name = 'slot1-rl5-terrain-detours.json'
    scenario_dir = project / 'evidence' / 'scenarios'
    blobs['movement:' + movement_name] = (
        scenario_dir / movement_name).read_bytes()
    blobs['terrain:' + terrain_name] = (
        scenario_dir / terrain_name).read_bytes()
    snapshot_bytes = (scenario_dir / snapshot_name).read_bytes()
    blobs['snapshot:' + snapshot_name] = snapshot_bytes
    selected_snapshot_id = (
        native_snapshot_id
        or json.loads(snapshot_bytes.decode('utf-8'))[
            'viewer_occupancy_snapshot_id'])
    blobs['snapshot-id'] = str(selected_snapshot_id).encode('utf-8')

    from dialogue_text import ADMITTED_CAPTURE_PATH
    blobs['capture:' + ADMITTED_CAPTURE_PATH] = (
        project / ADMITTED_CAPTURE_PATH).read_bytes()
    return blobs

def _rl5_checkpoint_reentry_kind(party_members, session_overrides,
                                 policies, policy_flags):
    from dialogue_entry import ZEMFIRA_PARTY_FLAG, ZEMFIRA_PERSON_ID
    from party import POLICY_CODES

    members = tuple(party_members)
    if members not in ((), (ZEMFIRA_PERSON_ID,)):
        raise ValueError('checkpoint roster is outside the supported boundary')
    policy_state = dict(policies)
    flag_state = dict(policy_flags)
    policy_code = policy_state.get(ZEMFIRA_PERSON_ID)
    supported_codes = (
        POLICY_CODES['CMD_ALLY_DO_NOT_FIGHT'],
        POLICY_CODES['CMD_ALLY_ALL_TARGET'])
    if (policy_state != {ZEMFIRA_PERSON_ID: policy_code}
            or policy_code not in supported_codes):
        raise ValueError('checkpoint must retain a supported named ally order')
    if policy_code == POLICY_CODES['CMD_ALLY_DO_NOT_FIGHT']:
        if flag_state != {ZEMFIRA_PERSON_ID: 1}:
            raise ValueError('code-0 checkpoint must retain its supported flag 1')
    elif flag_state not in ({}, {ZEMFIRA_PERSON_ID: 1}):
        raise ValueError('code-1 checkpoint may retain only supported flag 1')

    overrides = dict(session_overrides)
    if not overrides:
        if members != (ZEMFIRA_PERSON_ID,):
            raise ValueError('checkpoint roster is outside the supported boundary')
        return 'authored_return'
    if (set(overrides) == {'L23_zevfira_povtor'}
            and type(overrides['L23_zevfira_povtor']) is float
            and overrides['L23_zevfira_povtor'] == 4.0):
        if members:
            raise ValueError('checkpoint roster is outside the supported boundary')
        return 'party_repeat'
    if (set(overrides) == {
            'L23_zevfira_povtor', ZEMFIRA_PARTY_FLAG}
            and type(overrides['L23_zevfira_povtor']) is float
            and overrides['L23_zevfira_povtor'] == 4.0
            and type(overrides[ZEMFIRA_PARTY_FLAG]) is float
            and overrides[ZEMFIRA_PARTY_FLAG] == 2.0):
        return 'party_repeat'
    if (set(overrides) in ({'L23_zevfira_povtor'},
                           {'L23_zevfira_povtor', ZEMFIRA_PARTY_FLAG})
            and type(overrides['L23_zevfira_povtor']) is float
            and overrides['L23_zevfira_povtor'] == 10.0
            and (ZEMFIRA_PARTY_FLAG not in overrides
                 or (type(overrides[ZEMFIRA_PARTY_FLAG]) is float
                     and overrides[ZEMFIRA_PARTY_FLAG] == 2.0))):
        if members != (ZEMFIRA_PERSON_ID,):
            raise ValueError('checkpoint roster is outside the supported boundary')
        return 'reunion'
    raise ValueError('checkpoint overrides are outside the supported close boundaries')


def _new_rl5_movement(native_snapshot_id):
    from ground_movement import GroundMovement
    return GroundMovement(use_native_occupancy=True,
                          native_snapshot_id=native_snapshot_id)


def _prepare_rl5_entity_presentation(binding, persons_pak, scripts_pak,
                                    movement):
    from entity_presentation import EntityPresentation
    if (binding is None or persons_pak is None or scripts_pak is None
            or movement is None):
        raise ValueError('the RL_5 actor presentation inputs are unavailable')
    candidate = EntityPresentation(binding).load(persons_pak, scripts_pak)
    candidate.update(movement.moving, movement.turning, movement.heading, 0)
    return candidate


def _rl5_fresh_session_fields(levels_pak, movement):
    from dialogue_entry import (
        ZEMFIRA_LEVEL, ZEMFIRA_PERSON_ID, zemfira_target_marker)
    from party import admitted_hero_party
    if levels_pak is None or movement is None:
        raise ValueError('fresh RL_5 startup needs packaged levels and movement')
    members = admitted_hero_party(
        levels_pak, ZEMFIRA_LEVEL, ZEMFIRA_PERSON_ID).members
    return {
        'dialogue_index': None,
        'dialogue_page_kind': None,
        'dialogue_page': None,
        'dialogue_admission': None,
        'dialogue_error': None,
        'dialogue_reply_selected': False,
        'dialogue_delivery': None,
        'fresh_restart_pending': False,
        'kotar_restart_inputs': None,
        'zemfira_target': zemfira_target_marker(movement.camera),
        'zemfira_target_camera': tuple(movement.camera),
        'zemfira_page': None,
        'zemfira_dismiss_button': None,
        'zemfira_save_rows': None,
        'zemfira_closed_reply': None,
        'zemfira_session_state': None,
        'hero_party_members': tuple(members),
        'zemfira_policies': None,
        'zemfira_policy_result': None,
        'zemfira_decisions': None,
    }


def _rl5_current_resource_blobs(native_snapshot_id, loaded_paks):
    resource_blobs = _rl5_checkpoint_resource_blobs(native_snapshot_id)
    if not isinstance(loaded_paks, tuple) or len(loaded_paks) != 3:
        raise ValueError('RL_5 needs the current levels/scripts/sdb packages')
    for name, pak in zip(
            ('levels.pak', 'scripts.pak', 'sdb.pak'), loaded_paks):
        if pak is None or pak.data != resource_blobs[name]:
            raise ValueError(
                'loaded %s differs from the current configured resource' % name)
    return resource_blobs

def _live_companion_order_text(members, policies):
    """Format the live admitted companion/order readout, read-only.

    RE-C095. This reads only the existing session roster and stored policy
    state: it never evaluates a decision, applies a command, admits a member
    or touches saves/checkpoints. An absent stored order is UNKNOWN, never an
    explicit code 0; a missing flag is not evaluated, never flag 0.
    """
    from dialogue_entry import ZEMFIRA_PERSON_ID
    roster = tuple(members) if members is not None else ()
    present = ZEMFIRA_PERSON_ID in roster
    membership = ('companion %s: present (%d companion(s): %s)'
                  % (ZEMFIRA_PERSON_ID, len(roster), ', '.join(roster))
                  if present else
                  'companion %s: absent (%d companion(s): %s)'
                  % (ZEMFIRA_PERSON_ID, len(roster),
                     ', '.join(roster) or 'none'))
    if policies is None:
        order = ('stored order: unavailable (no live policy state); '
                 'not code 0; flag=absent (not evaluated)')
    else:
        readback = policies.readback(ZEMFIRA_PERSON_ID)
        code = readback.get('policy_code')
        name = readback.get('policy_name')
        flag = readback.get('state_flag')
        if code is None:
            order = ('stored order: unknown (no stored order for %s); '
                     'not code 0; flag=%s (not evaluated)'
                     % (ZEMFIRA_PERSON_ID,
                        'absent' if flag is None else str(flag)))
        else:
            order = ('stored order: code %s (%s); flag=%s%s'
                     % (code, name or 'unnamed',
                        'absent' if flag is None else str(flag),
                        '; AI consequence unsupported'
                        if not readback.get('decision_supported') else
                        '; stored flee branch (calculated)'))
    presence = ('active member' if present else
                'absent; retained stored order is not an active member')
    return ('LIVE companion/order (PORT_ONLY; calculated session state, '
            'not a saved preview or native party HUD): %s; %s; %s.'
            % (membership, order, presence))


def _rl5_checkpoint_saved_summary(checkpoint):
    """Format only the source-backed saved fields shown by the RL_5 preview."""
    from dialogue_entry import ZEMFIRA_PERSON_ID

    companion_text = ', '.join(checkpoint.party_members) or 'none'
    order_code = checkpoint.policies.get(ZEMFIRA_PERSON_ID)
    order_flag = checkpoint.policy_flags.get(ZEMFIRA_PERSON_ID)
    overrides = ', '.join(
        '%s=%r' % (name, value)
        for name, value in sorted(checkpoint.session_overrides.items()))
    return (
        'cell=%s; camera=%s; companions=%s; %s order-code=%s; flag=%s; '
        'dialogue overrides=%s'
        % (checkpoint.cell, checkpoint.camera, companion_text,
           ZEMFIRA_PERSON_ID,
           'absent' if order_code is None else str(order_code),
           'absent' if order_flag is None else str(order_flag),
           overrides or 'none'))


def _rl5_fresh_restart_data(scene_name, native_snapshot_id, loaded_paks,
                            current_movement):
    """Prepare configured RL_5 startup data without presentation or checkpoint.

    RE-C096 r2. The data-only half of fresh restart: resource/pak checks,
    fresh movement, admitted session fields, configured-save agreement and
    the validated initial source page. No person art, entity presentation,
    GUI or Tk is required; the foreground-free terminal consumes this
    directly instead of the viewer entity pipeline.
    """
    import os
    from dialogue_entry import (
        ZEMFIRA_PARTY_FLAG, _save_rows_from_bytes,
        configured_area_save_rows, zemfira_entry_state)
    from pak_reader import Pak
    from party import native_party_result
    from interaction import DialoguePresentation

    if str(scene_name).casefold() != 'rl_5':
        raise ValueError('fresh scenario restart is supported only for RL_5')
    resource_blobs = _rl5_current_resource_blobs(
        native_snapshot_id, loaded_paks)
    fresh_levels = Pak(os.path.join(pak_data_dir(), 'levels.pak'))
    if fresh_levels.data != resource_blobs['levels.pak']:
        raise ValueError('configured levels.pak changed during restart preparation')

    fresh_movement = _new_rl5_movement(native_snapshot_id)
    if (current_movement is None
            or current_movement.native_snapshot_id != native_snapshot_id
            or fresh_movement.native_snapshot_id != native_snapshot_id
            or current_movement.scenario != fresh_movement.scenario
            or current_movement.use_native_occupancy is not True
            or fresh_movement.use_native_occupancy is not True):
        raise ValueError('configured RL_5 startup movement differs from this session')
    session_fields = _rl5_fresh_session_fields(fresh_levels, fresh_movement)
    members = session_fields['hero_party_members']
    if len(members) != 1:
        raise ValueError('configured admitted RL_5 roster is unsupported')

    save_payloads = [payload for name, payload in resource_blobs.items()
                     if name.startswith('save:')]
    if len(save_payloads) != 1:
        raise ValueError('expected one configured RL_5 save')
    save_rows = configured_area_save_rows('RL_5')
    if save_rows != _save_rows_from_bytes(save_payloads[0]):
        raise ValueError('configured RL_5 save changed during restart preparation')
    if (zemfira_entry_state(save_rows)[ZEMFIRA_PARTY_FLAG]
            != native_party_result(members)):
        raise ValueError(
            'configured party flag disagrees with the admitted roster')

    initial_page = _calculated_zemfira_page(
        loaded_paks[1], loaded_paks[2], save_rows, last_phrase=0.0,
        state_overrides=None, party_members=members)
    if (initial_page.get('source') != 'CSCRIPT_CALCULATED'
            or not initial_page.get('keys')):
        raise ValueError('configured RL_5 initial dialogue is unsupported')
    return {
        'movement': fresh_movement,
        'dialogue_presentation': DialoguePresentation(None),
        'session_fields': session_fields,
        'initial_page': initial_page,
        'save_rows': save_rows,
    }


def _rl5_fresh_restart_candidate(
        scene_name, native_snapshot_id, loaded_paks, persons_pak,
        binding, current_movement):
    """Prepare configured RL_5 startup state without reading a checkpoint."""
    data = _rl5_fresh_restart_data(
        scene_name, native_snapshot_id, loaded_paks, current_movement)
    entity_presentation = _prepare_rl5_entity_presentation(
        binding, persons_pak, loaded_paks[1], data['movement'])
    return {
        'movement': data['movement'],
        'entity_presentation': entity_presentation,
        'dialogue_presentation': data['dialogue_presentation'],
        'session_fields': data['session_fields'],
    }

def _rl5_checkpoint_candidate(path, native_snapshot_id, loaded_paks):
    from dialogue_entry import (
        ZEMFIRA_LEVEL, ZEMFIRA_PARTY_FLAG, ZEMFIRA_PERSON_ID,
        _save_rows_from_bytes, zemfira_entry_state, zemfira_target_marker)
    from pak_reader import Pak
    from party import (
        AllyPolicyState, admitted_hero_party, native_party_result)
    from rl5_checkpoint import Rl5SessionCheckpoint, load_checkpoint

    path = _project_output_dir(path)
    data = pak_data_dir()
    resource_blobs = _rl5_current_resource_blobs(
        native_snapshot_id, loaded_paks)
    restored = load_checkpoint(path, lambda: resource_blobs)
    if not isinstance(restored, Rl5SessionCheckpoint):
        raise ValueError('checkpoint returned an unsupported RL_5 session')

    fresh_levels = Pak(os.path.join(data, 'levels.pak'))
    if fresh_levels.data != resource_blobs['levels.pak']:
        raise ValueError('configured levels.pak changed during checkpoint preparation')
    configured_members = admitted_hero_party(
        fresh_levels, ZEMFIRA_LEVEL, ZEMFIRA_PERSON_ID).members
    if (len(configured_members) != 1
            or tuple(restored.party_members) not in ((), configured_members)):
        raise ValueError('checkpoint roster differs from the admitted RL_5 roster')
    reentry_kind = _rl5_checkpoint_reentry_kind(
        restored.party_members, restored.session_overrides,
        restored.policies, restored.policy_flags)

    save_payloads = [payload for name, payload in resource_blobs.items()
                     if name.startswith('save:')]
    if len(save_payloads) != 1:
        raise ValueError('expected one configured RL_5 save')
    rows = _save_rows_from_bytes(save_payloads[0])
    if (zemfira_entry_state(rows)[ZEMFIRA_PARTY_FLAG]
            != native_party_result(configured_members)):
        raise ValueError('configured party flag disagrees with the admitted roster')

    candidate_movement = _new_rl5_movement(native_snapshot_id)
    candidate_movement.restore_position(
        restored.world_position, restored.float_world, restored.camera,
        restored.heading, restored.camera_follow_enabled)
    if (tuple(candidate_movement.controlled.world_position)
            != tuple(restored.world_position)
            or tuple(candidate_movement.controlled.float_world)
            != tuple(restored.float_world)
            or tuple(candidate_movement.current_cell) != tuple(restored.cell)
            or tuple(candidate_movement.camera) != tuple(restored.camera)
            or candidate_movement.heading != restored.heading
            or candidate_movement.camera_follow_enabled
            is not restored.camera_follow_enabled
            or candidate_movement.destination is not None
            or candidate_movement.route
            or candidate_movement.route_error is not None
            or candidate_movement.moving
            or candidate_movement.turning
            or candidate_movement.tick_clock is not None):
        raise ValueError(
            'movement restore did not apply the complete settled checkpoint')

    policies = AllyPolicyState(
        dict(restored.policies), dict(restored.policy_flags))
    decisions = {}
    for person in tuple(restored.party_members):
        policies = policies.evaluate(person)
        readback = policies.readback(person)
        if readback.get('decision_supported'):
            decisions[person] = readback['decision']
    return {
        'movement': candidate_movement,
        'party_members': tuple(restored.party_members),
        'session_overrides': dict(restored.session_overrides),
        'policies': policies,
        'policy_result': None,
        'decisions': decisions,
        'save_rows': rows,
        'target': zemfira_target_marker(candidate_movement.camera),
        'reentry_kind': reentry_kind,
    }



def _kotar_checkpoint_resource_blobs(levels_pak, scripts_pak, sdb_pak,
                                    items_pak, item_references):
    """Hash only the exact packaged inputs that define this port session."""
    dialogue_resource = _kotar_dialogue_binding(
        levels_pak, scripts_pak)['script_resource']
    members = {
        'levels:levels\\lvl\\l1_3.lvl': (levels_pak, 'levels\\lvl\\l1_3.lvl'),
        'scripts:' + dialogue_resource: (scripts_pak, dialogue_resource),
        'scripts:scripts\\inventory\\hero_items.inv': (
            scripts_pak, 'scripts\\inventory\\hero_items.inv'),
        'sdb:sdb\\dialogs\\dialogsphrases.sdb': (
            sdb_pak, 'sdb\\dialogs\\dialogsphrases.sdb'),
        'sdb:sdb\\diary\\single_quest_tech.sdb': (
            sdb_pak, 'sdb\\diary\\single_quest_tech.sdb'),
        'sdb:sdb\\diary\\single_quest_lit.sdb': (
            sdb_pak, 'sdb\\diary\\single_quest_lit.sdb'),
        'sdb:sdb\\items\\tech_names.sdb': (
            sdb_pak, 'sdb\\items\\tech_names.sdb'),
    }
    result = {key: pak.read(member) for key, (pak, member) in members.items()}
    for reference in item_references:
        member = 'items\\data\\%d.itm' % reference
        result['items:' + member] = items_pak.read(member)
    return result

def _kotar_checkpoint_candidate(path, now_tick):
    """Build a strict candidate from freshly opened configured resources."""
    from kotar_checkpoint import KotarSessionCheckpoint, load_checkpoint
    from pak_reader import Pak

    path = _project_output_dir(path)
    data = pak_data_dir()
    levels = Pak(os.path.join(data, 'levels.pak'))
    scripts = Pak(os.path.join(data, 'scripts.pak'))
    sdb = Pak(os.path.join(data, 'sdb.pak'))
    items = Pak(os.path.join(data, 'items.pak'))
    candidate = load_checkpoint(
        path,
        lambda references: _kotar_checkpoint_resource_blobs(
            levels, scripts, sdb, items, references),
        now_tick)
    if not isinstance(candidate, KotarSessionCheckpoint):
        raise ValueError('checkpoint returned an unsupported session')
    return candidate


def _kotar_initial_world_inputs(pak_scripts):
    """Delegate to the shared packaged fresh-start declaration reader."""
    from dialogue_entry import kotar_initial_world_inputs
    return kotar_initial_world_inputs(pak_scripts)


def _kotar_initial_dismissal_ready(level, state, presentation):
    """Whether an unanswered, effect-free initial Kotar page may be dismissed."""
    delivery = state.get('dialogue_delivery')
    page = state.get('dialogue_page')
    return (
        str(level).casefold() == 'l1_3'
        and not state.get('done')
        and not state.get('scene_changed')
        and not state.get('walking')
        and state.get('dialogue_admission') == 'initial'
        and state.get('dialogue_index') == 0
        and state.get('dialogue_page_kind') == 'calculated'
        and state.get('dialogue_reply_selected') is False
        and isinstance(page, dict)
        and page.get('source') == 'CSCRIPT_CALCULATED'
        and page.get('selected_reply_key') is None
        and not page.get('state_writes')
        and not page.get('item_commands')
        and not page.get('deferred_commands')
        and not page.get('party_commands')
        and not page.get('policy_commands')
        and page.get('close_requested') is False
        and page.get('current_person_owner') is state.get('current_person_owner')
        and not presentation.closed
        and presentation.unsupported is None
        and presentation.content is page
        and delivery is not None
        and delivery.active
        and delivery.generation == presentation.cached_id
        and delivery.generation == presentation.mirror_id)

def _kotar_initial_reentry_ready(level, state, presentation):
    """Whether an explicitly dismissed first page can be source-reopened."""
    delivery = state.get('dialogue_delivery')
    return (
        str(level).casefold() == 'l1_3'
        and not state.get('done')
        and not state.get('scene_changed')
        and not state.get('walking')
        and state.get('dialogue_admission') == 'dismissed_initial'
        and state.get('dialogue_index') is None
        and state.get('dialogue_page_kind') is None
        and state.get('dialogue_page') is None
        and state.get('dialogue_reply_selected') is False
        and delivery is not None
        and not delivery.active
        and presentation.closed
        and presentation.unsupported is None
        and delivery.generation == presentation.cached_id
        and delivery.generation == presentation.mirror_id)


def _dialogue_callback_epoch_matches(callback_epoch, current_epoch):
    return callback_epoch is None or callback_epoch == current_epoch

def _dialogue_callback_epoch_is_current(callback_epoch, current_epoch):
    return callback_epoch is not None and callback_epoch == current_epoch


def _calculated_kotar_choice_index_allowed(index, admission):
    return (
        index in (0, 1, 2, 3, 4, 5)
        or (index == 'retained_repeat' and admission == 'retained_repeat')
        or (index == 'calculated_farewell' and admission == 'initial'))


def _dialogue_choice_keyboard_index_allowed(scene_name, index, admission):
    if not isinstance(scene_name, str):
        return False
    scene_key = scene_name.casefold()
    return (
        (scene_key == 'l1_3'
         and _calculated_kotar_choice_index_allowed(index, admission))
        or (scene_key == 'rl_5' and index == 'zemfira_initial'))

def _kotar_checkpoint_ready(level, state, presentation):
    script_state = state['script_state']
    delivery = state['dialogue_delivery']
    owner = state['current_person_owner']
    quests = state['current_quests']
    diary = state['current_diary']
    clock = state['game_clock']
    phase = state['dialogue_admission']
    return (
        str(level).casefold() == 'l1_3'
        and phase in ('closed_initial', 'closed_repeat')
        and not state['done'] and not state['scene_changed']
        and not state['walking'] and presentation.closed
        and presentation.unsupported is None
        and state['dialogue_index'] is None
        and state['dialogue_page_kind'] is None
        and state['dialogue_page'] is None
        and delivery is not None and not delivery.active
        and delivery.generation == presentation.cached_id
        and delivery.generation == presentation.mirror_id
        and script_state.get('L23_IvlisHome_HelpIvlis') == 0.0
        and script_state.get('Kotar_povtor') == (
            1.0 if phase == 'closed_initial' else 2.0)
        and script_state.get('L1_Svetlograd_n1_GetWeapon') == 0.0
        and script_state.get('L1_Svetlograd_s1_MainQuest') == 1.0
        and owner is not None
        and owner.current_owner.count_reference(1019) == 1
        and quests is not None and not quests.pending
        and diary is not None and quests.roots == diary.roots
        and clock is not None and clock.active is True)

def _prepare_kotar_checkpoint_replacement(level, state, presentation, restored):
    if not _kotar_checkpoint_ready(level, state, presentation):
        raise ValueError('session is not at a supported closed boundary')
    import kotar_checkpoint

    fields = kotar_checkpoint.prepare_live_fields(restored)
    return {
        'state': {
            'current_person_owner': fields['owner'],
            'script_state': fields['script_state'],
            'current_quests': fields['quests'],
            'current_diary': fields['diary'],
            'game_clock': fields['clock'],
            'dialogue_delivery': fields['delivery'],
            'dialogue_admission': fields['phase'],
            'dialogue_index': None,
            'dialogue_page_kind': None,
            'dialogue_page': None,
            'dialogue_error': None,
            'dialogue_choice_buttons': [],
            'dialogue_callback_epoch': state['dialogue_callback_epoch'] + 1,
            'dialogue_reply_selected': False,
            'kotar_dismiss_button': [],
            'kotar_dismiss_epoch': None,
            'inventory_inspection_selection': None,
            'journal_hint_hovered': False,
            'journal_hint_text': None,
        },
        'presentation_cached_id': fields['presentation_cached_id'],
        'presentation_mirror_id': fields['presentation_mirror_id'],
    }


def _publish_kotar_checkpoint_replacement(state, presentation, prepared):
    replacement = prepared['state']
    cached_id = prepared['presentation_cached_id']
    mirror_id = prepared['presentation_mirror_id']
    state.update(replacement)
    presentation.cached_id = cached_id
    presentation.mirror_id = mirror_id
    presentation.content = None
    presentation.unsupported = None


def _kotar_restart_delivery(delivery, presentation, *, active):
    if (delivery is None or delivery.active
            or not presentation.closed or presentation.unsupported is not None
            or not isinstance(delivery.generation, int)
            or isinstance(delivery.generation, bool)
            or not 0 <= delivery.generation <= 0xffffffff
            or delivery.generation != presentation.cached_id
            or delivery.generation != presentation.mirror_id):
        raise ValueError('Kotar restart requires an inactive synchronized closed delivery')
    from dialogue_delivery import DialogueDelivery
    return DialogueDelivery(delivery.generation, bool(active))


def _prepare_fresh_kotar_restart(scripts_pak, sdb_pak, items_pak, tick_ms):
    from game_clock import GameClock
    from inventory import (
        bind_fresh_hero_current_owner, initialize_fresh_hero_inventory)
    from quest_registration import DiaryRegistrations, QuestRegistrations
    owner = bind_fresh_hero_current_owner(
        initialize_fresh_hero_inventory(
            scripts_pak, sdb_pak, items_pak, world_level=0, rng_seed=1))
    initial_inputs = _kotar_initial_world_inputs(scripts_pak)
    quests = QuestRegistrations()
    diary = DiaryRegistrations()
    clock = GameClock.fresh(tick_ms=tick_ms)
    if (not initial_inputs or quests.pending or quests.roots
            or diary.roots or not clock.active):
        raise ValueError('fresh Kotar session preparation returned incomplete inputs')
    return {
        'owner': owner,
        'initial_inputs': initial_inputs,
        'quests': quests,
        'diary': diary,
        'clock': clock,
    }


def _commit_fresh_kotar_restart(level, state, presentation, prepared):
    if not _kotar_checkpoint_ready(level, state, presentation):
        return False
    required_inputs = {
        'L23_IvlisHome_HelpIvlis', 'Kotar_povtor',
        'L1_Svetlograd_n1_GetWeapon',
    }
    if (not isinstance(prepared, dict)
            or set(prepared) != {
                'owner', 'initial_inputs', 'quests', 'diary', 'clock'}
            or set(prepared['initial_inputs']) != required_inputs
            or prepared['owner'] is None
            or prepared['owner'] is state['current_person_owner']
            or prepared['quests'] is state['current_quests']
            or prepared['diary'] is state['current_diary']
            or prepared['clock'] is state['game_clock']
            or prepared['quests'].pending or prepared['quests'].roots
            or prepared['diary'].roots
            or prepared['quests'].roots != prepared['diary'].roots
            or prepared['clock'].active is not True):
        return False
    delivery = _kotar_restart_delivery(
        state['dialogue_delivery'], presentation, active=False)
    state.update({
        'current_person_owner': prepared['owner'],
        'script_state': {},
        'current_quests': prepared['quests'],
        'current_diary': prepared['diary'],
        'game_clock': prepared['clock'],
        'dialogue_delivery': delivery,
        'dialogue_admission': None,
        'dialogue_index': None,
        'dialogue_page_kind': None,
        'dialogue_page': None,
        'dialogue_error': None,
        'dialogue_choice_buttons': [],
        'dialogue_callback_epoch': state['dialogue_callback_epoch'] + 1,
        'dialogue_reply_selected': False,
        'kotar_dismiss_button': [],
        'kotar_dismiss_epoch': None,
        'fresh_restart_pending': True,
        'kotar_restart_inputs': prepared['initial_inputs'],
        'inventory_inspection_selection': None,
    })
    return True


def _kotar_restart_start_ready(level, state, presentation):
    delivery = state.get('dialogue_delivery')
    quests = state.get('current_quests')
    diary = state.get('current_diary')
    clock = state.get('game_clock')
    inputs = state.get('kotar_restart_inputs')
    required_inputs = {
        'L23_IvlisHome_HelpIvlis', 'Kotar_povtor',
        'L1_Svetlograd_n1_GetWeapon',
    }
    return (
        str(level).casefold() == 'l1_3'
        and state.get('fresh_restart_pending') is True
        and state.get('dialogue_admission') is None
        and not state.get('done') and not state.get('scene_changed')
        and not state.get('walking')
        and state.get('dialogue_index') is None
        and state.get('dialogue_page_kind') is None
        and state.get('dialogue_page') is None
        and state.get('dialogue_reply_selected') is False
        and presentation.closed and presentation.unsupported is None
        and delivery is not None and not delivery.active
        and delivery.generation == presentation.cached_id
        and delivery.generation == presentation.mirror_id
        and isinstance(inputs, dict) and set(inputs) == required_inputs
        and state.get('script_state') == {}
        and state.get('current_person_owner') is not None
        and quests is not None and not quests.pending and not quests.roots
        and diary is not None and quests.roots == diary.roots
        and clock is not None and clock.active is True)


def _calculated_kotar_page(pak_levels, pak_sdb, level, nodes, source_page,
                           selected_reply_key=None, audio_player=None,
                           current_person_owner=None, items_pak=None):
    """Calculate one supported Kotar output page from explicit reply state."""

    if level.lower() != 'l1_3' or nodes is None:
        raise ValueError('supported Kotar CScript graph is unavailable')
    source_keys = source_page.get('keys', ())
    selected = (source_page.get('selected_reply_key')
                if selected_reply_key is None else selected_reply_key)
    if len(source_keys) < 2 or selected is None:
        raise ValueError('source checkpoint lacks phrase/reply state')
    phrase_key = int(source_keys[0])
    selected_key = int(selected, 0) if isinstance(selected, str) else int(selected)
    if selected_key not in [int(key) for key in source_keys[1:]]:
        raise ValueError('selected reply is not offered by the source checkpoint')
    carried_state = source_page.get('script_state', {})
    if not isinstance(carried_state, dict):
        raise ValueError('source page script state is not a mapping')
    initial_state = {'LastPhrase': phrase_key, 'LastAnswer': selected_key}
    initial_state.update(carried_state)
    return _kotar_page_from_state(
        pak_levels, pak_sdb, level, nodes, initial_state, audio_player,
        current_person_owner, items_pak)




def effect_status_notes(view):
    """The naming half of the reply-handler status, without any mutation.

    Every carried effect family is named here so the handler cannot forget one
    when it grows: the branch condition and this list are checked together by
    `test_every_effect_family_routes_to_the_effect_branch`. Audio is named by
    `play_view_audio`, which also starts the worker, so it is not listed here.
    """
    notes = []
    if not view:
        return notes
    if view.get('trade_panel_requested'):
        notes.append('requested the trade panel (trade.scr preview)')
    if view.get('item_commands'):
        notes.append('%d authored item change(s)' % len(view['item_commands']))
    if view.get('party_commands'):
        notes.append('%d party change(s)' % len(view['party_commands']))
    if view.get('deferred_commands'):
        stages = [str(command.get('stage_reference'))
                  for command in view['deferred_commands']]
        notes.append('%d deferred quest request(s): %s'
                     % (len(stages), ', '.join(stages)))
    if view.get('state_writes'):
        notes.append('%d variable write(s): %s'
                     % (len(view['state_writes']),
                        ', '.join('%s=%g' % (name, value)
                                  for name, value in view['state_writes'][:4])))
    if view.get('tribe_relations'):
        notes.append('%d recorded tribe-relation change(s)'
                     % len(view['tribe_relations']))
    if view.get('person_parameters_set'):
        notes.append('%d recorded person-parameter set(s): %s'
                     % (len(view['person_parameters_set']),
                        ', '.join('%s=%g' % (command.get('parameter'),
                                             command.get('value'))
                                  for command in view['person_parameters_set'][:3])))
    return notes


def placed_reply_status(next_view, notes, audio_note=''):
    """The reply handler's status line, as a pure function.

    Extracted so the exact string the running viewer prints can be pinned
    headlessly: 1637 captured `placed dialogue: reply closed the conversation
    and 1 variable write(s): soul_povtor=2` from the live window, and this
    function is the only place that composes it.
    """
    if next_view.get('kind') == 'placed_close':
        return ('placed dialogue: reply closed the conversation and '
                + ', '.join(notes) + audio_note)
    return ('placed dialogue: page %d, %d replies; %s%s'
            % (next_view['phrase_key'], len(next_view['reply_keys']),
               ', '.join(notes), audio_note))


def apply_deferred_requests(state, commands):
    """Enqueue a placed view's deferred quest requests into the session surface.

    `QuestRegistrations.enqueue` already models the native registration buffer and
    accepts exactly this shape (`STAGE_ENABLE` with a root `reference` and a
    `stage_reference` child). The placed path never called it, so a recorded quest
    request was visible but never applied. A session without a quest surface, or a
    request the registrations refuse, is STATED — never silently dropped.
    """
    commands = tuple(commands or ())
    if not commands:
        return ''
    quests = state.get('quests')
    catalog = state.get('quest_catalog')
    clock = state.get('clock')
    if quests is None or catalog is None or clock is None:
        return (' (%d deferred quest request(s) not applied: no quest surface)'
                % len(commands))
    try:
        state['quests'] = quests.enqueue(commands, catalog, clock)
    except Exception as exc:                       # noqa: BLE001
        return (' (%d deferred quest request(s) refused: %s)'
                % (len(commands), exc))
    return ' (%d deferred quest request(s) queued)' % len(commands)


def play_view_audio(view, backend=None):
    """Play a placed view's recorded voice lines through the viewer's backend.

    Returns the status suffix, so a missing backend or an unresolvable reference
    is visible in the status line instead of silently dropping the line. The
    placed path recorded these references from the start and had no consumer.
    """
    references = tuple((view or {}).get('audio_commands') or ())
    if not references:
        return ''
    if backend is None:
        backend = state.get('audio_backend')
    if backend is None:
        return ' (%d voice line(s) not played: no audio backend)' % len(references)
    try:
        from placed_dialogue import play_placed_audio

        started = play_placed_audio(view, backend)
    except Exception as exc:                       # noqa: BLE001
        return ' (%d voice line(s) failed: %s)' % (len(references), exc)
    # A started worker is not a played line: the stream result arrives later, and
    # the measured worker failure (returncode 1, 'DARE stream cursor became
    # invalid') shows that reporting 'playing' here would be a claim this code
    # cannot make. Report what is known, and surface any finished worker error.
    results = tuple(getattr(backend, 'results', ()))
    failed = [result for result in results if result.get('returncode')]
    finished = [result for result in results
                if not result.get('returncode')
                and '"ended":true' in str(result.get('stdout', ''))]
    if failed:
        message = str(failed[-1].get('stderr', '')).strip()
        named = ''
        for phrase in ('DARE stream ended before reporting any position',
                       'DARE stream reported no position',
                       'DARE_StreamCreateFile failed',
                       'DARE stream cursor became invalid'):
            if phrase in message:
                named = ': ' + phrase
                break
        return (' (%d voice line(s) started; %d worker(s) failed%s)'
                % (len(started), len(failed), named))
    if finished:
        return (' (%d voice line(s) finished on the DARE worker)'
                % len(finished))
    below = measured_below_floor(references, backend)
    if below:
        return (' (%d voice line(s) started on the DARE worker; %d below the '
                'measured DARE byte proxy for the ~2 s duration floor, expected '
                'not to report a stable position)'
                % (len(started), below))
    return (' (%d voice line(s) started on the DARE worker; result not yet known)'
            % len(started))


def measured_below_floor(references, backend):
    """How many references are smaller than the smallest one DARE played.

    Iteration 1613 measured the split over the whole placed corpus: nothing at or
    below 34303 bytes played and everything at or above 43279 bytes did, so a
    resource below the floor is announced as expected to abort. The count is
    advisory — it never changes whether the line is attempted.
    """
    from dare_audio import MEASURED_PLAYBACK_FLOOR_BYTES

    reader = getattr(backend, 'reference_bytes', None)
    if reader is None:
        return 0
    count = 0
    for reference in references:
        try:
            size = reader(reference)
        except Exception:                          # noqa: BLE001
            continue
        if size is not None and size < MEASURED_PLAYBACK_FLOOR_BYTES:
            count += 1
    return count


def placed_effect_text(state):
    """The caption block for an applied placed effect, as the viewer renders it.

    Kept at module level so the consumer path is observable without a Tk window:
    the caption calls exactly this function. The carried total is computed from
    the state's binding when the cache is empty, and a missing or corrupt weight
    source leaves it unstated rather than showing a partial total.
    """
    applied = state.get('placed_applied_effect')
    if applied is None:
        return ''
    from placed_dialogue import placed_effect_caption

    binding = state.get('current_person_owner')
    items_pak = state.get('inventory_items_pak')
    carried = state.get('carried_weight_units')
    if carried is None and binding is not None and items_pak is not None:
        try:
            from inventory import carried_weight

            carried = carried_weight(binding.current_owner, items_pak)
            state['carried_weight_units'] = carried
        except (KeyError, OSError, ValueError):
            carried = None
    line = placed_effect_caption(*applied, carried=carried)
    return line + '\n' if line else ''


def _initial_kotar_page(pak_levels, pak_sdb, level, nodes, world_state,
                        audio_player=None, current_person_owner=None, items_pak=None):
    """Evaluate admitted initial entry with supplied world inputs and native reset."""
    if level.lower() != 'l1_3' or nodes is None or not isinstance(world_state, dict):
        raise ValueError('admitted Kotar entry or world inputs unavailable')
    initial_state = {**world_state, 'LastPhrase': 0, 'LastAnswer': 0}
    return _kotar_page_from_state(
        pak_levels, pak_sdb, level, nodes, initial_state, audio_player,
        current_person_owner, items_pak)


def _kotar_page_from_state(pak_levels, pak_sdb, level, nodes, initial_state,
                           audio_player, current_person_owner, items_pak):
    from cs_dialogue import evaluate_supported_dialogue
    from interaction import dialogue_content_for_keys

    result = evaluate_supported_dialogue(nodes, initial_state)
    if result['item_commands']:
        from inventory import apply_person_item_commands
        if items_pak is None:
            raise ValueError(
                'calculated item command requires active item templates')
        current_person_owner = apply_person_item_commands(
            current_person_owner, result['item_commands'], pak_sdb, items_pak)
    keys = ([] if result['phrase_key'] is None else
            [result['phrase_key'], *result['reply_keys']])
    rows = (dialogue_content_for_keys(
        pak_levels, pak_sdb, level, keys[0], keys[1:]) if keys else [])
    if len(rows) != len(keys) or any(row[2] is None for row in rows):
        raise ValueError('calculated CScript keys did not resolve to exact SDB text')
    audio_playbacks = []
    if audio_player is not None:
        from dare_audio import AudioPlaybackError
        for reference in result['audio_commands']:
            try:
                audio_playbacks.append(
                    audio_player.play_dialogue_ref(reference))
            except AudioPlaybackError as exc:
                audio_playbacks.append({
                    'reference': reference,
                    'status': 'UNAVAILABLE_PORT_ONLY_AUDIO',
                    'error': str(exc),
                })
    speakers = {row[0] for row in rows}
    if rows and len(speakers) != 1:
        raise ValueError('calculated dialogue keys resolved inconsistent speakers')
    return {
        'title': 'calculated from compiled Kotar CScript',
        'speaker': next(iter(speakers)) if speakers else None,
        'lines': [row[2] for row in rows],
        'keys': keys,
        'display_keys': keys,
        'selected_reply_key': None,
        'source': 'CSCRIPT_CALCULATED',
        'audio_commands': result['audio_commands'],
        'deferred_commands': result['deferred_commands'],
        'audio_playbacks': tuple(audio_playbacks),
        'script_state': {
            name: value for name, value in result['state'].items()
            if name not in ('LastPhrase', 'LastAnswer')
        },
        'state_writes': result['state_writes'],
        'item_commands': result['item_commands'],
        'current_person_owner': current_person_owner,
        'close_requested': result['close_requested'],
    }

def evaluate_zemfira_decisions(state):
    """The native's per-tick state decision for every party member.

    The native's decision WRITES the actor's state flag and the next
    evaluation READS the stored flag, so the flag is consumed by the
    production path and not by a reader that recomputes it. This is that
    production step: it evaluates every party member, keeps the stored
    flag in the session's policy state and publishes the decision of every
    member whose decision is decided into the session.

    The session therefore carries the consequence of the state transition,
    and a later entry, a close or a re-entry consumes the same stored
    state instead of recomputing a value.
    """
    stored = state.get('zemfira_policies')
    decisions = {}
    if stored is not None:
        for person in state.get('hero_party_members') or ():
            stored = stored.evaluate(person)
            result = stored.readback(person)
            if result.get('decision_supported'):
                decisions[person] = result['decision']
        state['zemfira_policies'] = stored
    state['zemfira_decisions'] = decisions
    return decisions


def apply_zemfira_branch(state, calculated):
    """Apply one calculated Земфира branch to the SESSION state.

    The state writes, the party commands and the ally-policy command of the
    branch are the authored effects. They are applied together, after the
    whole branch was calculated, so an unsupported operation cannot leave a
    partial mutation behind. The function is module level so a throwaway run
    can ablate ONLY this effect connection while the entry, the controls, the
    presentation and the movement stay.
    """
    from party import AllyPolicyState, HeroParty, apply_policy_command
    writes = dict(calculated.get('state_writes', ()))
    commands = tuple(calculated.get('party_commands', ()))
    policies = tuple(calculated.get('policy_commands', ()))
    session = dict(state['zemfira_session_state'] or {})
    session.update(writes)
    roster = HeroParty(tuple(state['hero_party_members'] or ()))
    for command in commands:
        roster, _changed = roster.apply(command)
    # The policy is resolved BEFORE anything is committed, so a refused
    # policy leaves no partial effect behind: no state write, no roster
    # change and no policy.
    stored = state['zemfira_policies'] or AllyPolicyState()
    result = None
    for command in policies:
        # The native selects the member BY THE NAME ARGUMENT
        # (FUN_14016c88 compares the name with the group members' name
        # records at +0x4c), not by the interlocutor.
        stored, result = apply_policy_command(
            roster.members, stored, command['policy'],
            person=command['person'])
    state['zemfira_session_state'] = session
    state['hero_party_members'] = roster.members
    if policies:
        state['zemfira_policies'] = stored
        state['zemfira_policy_result'] = result
    # The production step that CONSUMES the stored state flag: the native
    # evaluates the member on the next tick and the next evaluation reads
    # the stored flag, so the decision belongs to the session and not to a
    # reader that recomputes it.
    evaluate_zemfira_decisions(state)


def _expand_zemfira_lines(source_lines, hero_name=None, area_key='RL_5',
                         slot=1, save_values=None):
    """The presented page text: the native token expansion.

    The hero name comes from the ADMITTED CAPTURE with its session scope, so
    the value is never a hardcoded default: a missing capture, a missing
    value, an unsupported packaged token or a wrong-context capture fails
    closed and the page is not published with a guessed expansion.
    """
    from dialogue_text import (AdmittedCaptureError, SAVE_VALUE_TOKENS,
                               UnsupportedDialogueToken, expand_native_lines,
                               load_admitted_hero_name, token_names)
    if hero_name is None and not any(token_names(line) for line in source_lines):
        # No packaged token in this text: the admitted value is not needed
        # and the page does not depend on it.
        return list(source_lines)
    if hero_name is None:
        try:
            admitted = load_admitted_hero_name(area_key, slot, _REPO)
        except AdmittedCaptureError as error:
            raise ValueError('the admitted hero name is unavailable: %s'
                             % error) from error
        # The loaded capture must belong to THIS session: a capture of another
        # area or slot is a wrong-context value and is refused here, so no
        # foreign name can reach the presented text.
        if (admitted.get('area_key') != area_key
                or admitted.get('slot') != slot):
            raise ValueError(
                'the admitted hero name is of another context: %r'
                % (admitted,))
        hero_name = admitted['hero_name']
    if not isinstance(hero_name, str) or not hero_name:
        raise ValueError('the admitted hero name is missing')
    # Value tokens ('%%money', '%%price', '%%race_race') are expanded from the
    # admitted save's OWN variables when the caller supplied them; a token with
    # no admitted value still fails closed.
    values = {}
    for name in SAVE_VALUE_TOKENS:
        if name in (save_values or {}):
            values[name] = save_values[name]
    try:
        return expand_native_lines(source_lines, hero_name, values)
    except UnsupportedDialogueToken as error:
        raise ValueError('the packaged dialogue text is not expandable: %s'
                         % error) from error


def _hero_name_source(hero_name=None, area_key='RL_5', slot=1):
    """The attributable source of the presented hero name."""
    from dialogue_text import (ADMITTED_CAPTURE_FIELD, ADMITTED_CAPTURE_PATH,
                               AdmittedCaptureError, load_admitted_hero_name)
    if hero_name is not None:
        return 'supplied value (not the admitted capture)'
    try:
        load_admitted_hero_name(area_key, slot, _REPO)
    except AdmittedCaptureError as error:
        return 'unavailable: %s' % error
    return '%s#%s' % (ADMITTED_CAPTURE_PATH, ADMITTED_CAPTURE_FIELD)


def _calculated_zemfira_page(pak_scripts, pak_sdb, save_rows,
                             last_phrase=None, last_answer=None,
                             state_overrides=None, party_members=(),
                             hero_name=None):
    """Calculate a Земфира page from the authored graph.

    The page is produced by the strict evaluator from the exact packaged
    D143 graph and the persisted entry inputs; no captured page is replayed.
    A reply selection supplies the shown phrase and the selected reply key,
    which is how the authored script state advances. The speaker label is the
    level person record's display name, not a recovered native speaker
    attribution, and the reply rows are offered as calculated choices only:
    the native reply selection was never observed.
    """
    from dialogue_entry import (ZEMFIRA_DISPLAY_NAME, page_text,
                                zemfira_calculated_page)

    result = zemfira_calculated_page(pak_scripts, save_rows,
                                     last_phrase=last_phrase,
                                     last_answer=last_answer,
                                     state_overrides=state_overrides,
                                     party_members=party_members)
    keys = ([] if result['phrase_key'] is None else
            [result['phrase_key'], *result['reply_keys']])
    rows = page_text(pak_sdb, keys[0], keys[1:]) if keys else []
    if len(rows) != len(keys) or any(text is None for _key, text in rows):
        raise ValueError('calculated Zemfira keys did not resolve to exact SDB text')
    # The packaged SDB text keeps its '%%' tokens; the PRESENTED text is the
    # native expansion of the admitted session value. The raw text stays
    # separately attributable in the page record.
    source_lines = [text for _key, text in rows]
    lines = _expand_zemfira_lines(source_lines, hero_name,
                                  save_values=save_rows)
    return {
        'title': 'calculated from compiled Zemfira CScript',
        'speaker': ZEMFIRA_DISPLAY_NAME,
        'lines': lines,
        'source_lines': source_lines,
        'hero_name_source': _hero_name_source(hero_name),
        'keys': keys,
        'display_keys': keys,
        'selectable_keys': tuple(keys[1:]),
        'calculated_only_selectable_keys': tuple(keys[1:]),
        'selected_reply_key': last_answer,
        'source': 'CSCRIPT_CALCULATED',
        'audio_commands': result['audio_commands'],
        'deferred_commands': result['deferred_commands'],
        'audio_playbacks': (),
        'script_state': {
            name: value for name, value in result['state'].items()
            if name not in ('LastPhrase', 'LastAnswer')
        },
        'state_writes': result['state_writes'],
        'item_commands': result['item_commands'],
        'party_commands': result['party_commands'],
        'policy_commands': result['policy_commands'],
        'close_requested': result['close_requested'],
    }


def _observed_kotar_pages(pak_levels, pak_sdb, level):
    """Resolve resource-backed Kotar checkpoints for native anchoring."""
    import json
    from interaction import dialogue_phrase_keys, type12_dialogue_keys

    if level.lower() != 'l1_3':
        return []
    fixture_path = os.path.join(_REPO, 'evidence', 'scenarios',
                                'startup-kotar.json')
    with open(fixture_path, encoding='utf-8') as stream:
        fixture = json.load(stream)
    native = fixture['native']
    if native.get('status') != 'PROVEN_RUNTIME':
        raise ValueError('Kotar checkpoint lacks native runtime provenance')
    followup = native['followup_checkpoint']
    progression = followup['dialogue_page_progression']
    with open(os.path.join(_REPO, 'evidence', 'scenarios',
                           'kotar-stage2-selection.json'), encoding='utf-8') as stream:
        stage2 = json.load(stream)
    source, target = _validated_stage2_capture(stage2)
    import hashlib
    sdb = pak_sdb.read('sdb\\dialogs\\dialogsphrases.sdb')
    if hashlib.sha256(sdb).hexdigest() != stage2['sdb_payload_sha256']:
        raise ValueError('stage-2 phrase resource differs from validated capture')
    records = [
        ('captured Kotar checkpoint 1/4', native['type12_record'],
         native['checkpoint'], True),
        ('captured Kotar checkpoint 2/4', followup['type12_record'],
         followup, True),
        ('captured Kotar stage-2 verified reply', source,
         progression, True),
        ('captured Kotar phrase 0x52 with visible reply rows', target,
         {'visible_text': [stage2['next_visible_phrase']],
          'visible_reply_rows': target['visible_reply_rows']}, True),
    ]
    pages = []
    for index, (title, record_data, checkpoint, include_replies) in enumerate(records):
        record = (bytes.fromhex(record_data['record_prefix_hex'])
                  + bytes.fromhex(record_data['reply_entries_hex']))
        phrase_key, reply_keys = type12_dialogue_keys(record)
        expected_phrase = record_data.get('phrase_key')
        if expected_phrase is not None and phrase_key != int(expected_phrase, 0):
            raise ValueError('%s phrase key disagrees with captured bytes' % title)
        expected_replies = record_data.get('reply_keys_offered')
        if expected_replies is not None and [
                hex(key) for key in reply_keys] != expected_replies:
            raise ValueError('%s reply keys disagree with captured bytes' % title)
        selected = record_data.get('selected_reply_key')
        if selected is not None and int(selected, 0) not in reply_keys:
            raise ValueError('%s selected reply is not offered' % title)

        rows = dialogue_phrase_keys(pak_levels, pak_sdb, level, record)
        if len(rows) != 1 + len(reply_keys) or any(row[2] is None for row in rows):
            raise ValueError('%s keys did not resolve to SDB text' % title)
        speakers = {row[0] for row in rows}
        if len(speakers) != 1:
            raise ValueError('%s record resolved inconsistent speakers' % title)
        lines = [row[2] for row in rows]
        if index == 2 and rows[1][2] != stage2['visible_reply_text']:
            raise ValueError('stage-2 selected reply text differs from capture')
        if index == 3:
            if lines[0] != stage2['phrase_text']:
                raise ValueError('stage-3 phrase differs from validated resource')
            # Captured name substitution is playback, not native player identity.
            lines[0] = lines[0].replace('%%HeroName', stage2['captured_player_name'])
            visible_rows = checkpoint.get('visible_reply_rows', ())
            if ([row['reply_key'] for row in visible_rows]
                    != [hex(key) for key in reply_keys]
                    or [row['text'] for row in visible_rows]
                    != [row[2] for row in rows[1:]]):
                raise ValueError(
                    'stage-3 visible reply rows differ from screenshot-backed SDB text')
        if index == 2:
            # Only the selected, visible reply is supported on this page.
            lines = lines[:2]
            reply_keys = reply_keys[:1]
        if not include_replies:
            observed_texts = checkpoint.get('visible_text', ())
            if not observed_texts:
                raise ValueError('%s lacks captured visible text' % title)
            observed_phrase = ' '.join(observed_texts[0].split())
            resolved_phrase = ' '.join(lines[0].split())
            if observed_phrase not in resolved_phrase:
                raise ValueError(
                    '%s visible text does not match its resolved SDB phrase'
                    % title)
            lines = lines[:1]
        if index == 0 and '%%HeroName' in lines[0]:
            observed = ' '.join(checkpoint['visible_text'][0].split())
            if 'Вертас' not in observed:
                raise ValueError('captured player name is unavailable for substitution')
            lines[0] = lines[0].replace('%%HeroName .', 'Вертас.')
            lines[0] = lines[0].replace('%%HeroName', 'Вертас')
        pages.append({
            'title': title, 'speaker': next(iter(speakers)),
            'record': record,
            'lines': lines,
            'keys': ([phrase_key, *reply_keys] if include_replies
                     else [phrase_key]),
            'selected_reply_key': selected,
            'selection_transition_verified': (
                include_replies
                and (record_data.get('selection_transition') or {})
                .get('transition_verified') is True)})
        if pages[-1]['selection_transition_verified']:
            next_data = records[index + 1][1]
            next_key = type12_dialogue_keys(bytes.fromhex(
                next_data['record_prefix_hex'] + next_data['reply_entries_hex']))[0]
            pages[-1]['verified_edge'] = (phrase_key, int(selected, 0), next_key)
    return pages


def _kotar_native_anchor_records(pages):
    """Build unique native anchors and narrow selectable-row evidence."""
    import hashlib
    import json
    from pathlib import Path
    from interaction import type12_dialogue_keys

    with open(os.path.join(_REPO, 'evidence', 'scenarios',
                           'kotar-stage2-selection.json'),
              encoding='utf-8') as stream:
        stage2 = json.load(stream)
    captured_name = stage2.get('captured_player_name')
    if stage2.get('status') != 'PROVEN_RUNTIME' or not captured_name:
        raise ValueError('Kotar captured-name substitution lacks runtime provenance')
    with open(os.path.join(_REPO, 'evidence',
                           'client-dialogue-cs-20261004.json'),
              encoding='utf-8') as stream:
        ledger = json.load(stream)

    def record_bytes(data):
        return (bytes.fromhex(data['record_prefix_hex'])
                + bytes.fromhex(data.get('reply_entries_hex', '')))

    def screenshot_matches(screenshot):
        path = screenshot.get('path')
        digest = screenshot.get('sha256')
        if not path or not digest:
            return False
        file_path = Path(_REPO, path)
        return (file_path.is_file()
                and hashlib.sha256(file_path.read_bytes()).hexdigest() == digest)

    def validate_reply_capture(entry, data):
        phrase, replies = type12_dialogue_keys(record_bytes(data))
        rows = entry['visible_reply_rows']['rows']
        screenshot = entry['visible_reply_rows']['screenshot']
        if (phrase != int(data['phrase_key'], 0)
                or [hex(key) for key in replies]
                != data['reply_keys_in_record_order']
                or entry.get('status') != 'PROVEN_RUNTIME'
                or not screenshot.get('manually_confirmed')
                or not screenshot_matches(screenshot)
                or [row.get('reply_key') for row in rows]
                != [hex(key) for key in replies]
                or any(not (row.get('text_from_sdb') or row.get('text'))
                       or not (row.get('text_visible_in_capture') or row.get('text'))
                       for row in rows)):
            raise ValueError('native continuation row evidence is incomplete')
        for row in rows:
            visible = (row.get('text_visible_in_capture')
                       or row.get('text'))
            sdb_text = row.get('text_from_sdb') or row.get('text')
            if visible[:1].isdigit() and '. ' in visible:
                visible = visible.split('. ', 1)[1]
            if not sdb_text.startswith(visible):
                raise ValueError('captured visible reply is not an SDB text prefix')
        return phrase, replies, rows

    anchors = []
    selectable_by_index = {
        0: [int(pages[0]['selected_reply_key'], 0)],
        1: [0x3aad, 0x31ad],
        2: [0x31b4],
        3: [0x31b7],
    }
    stage3_evidence = ledger[
        'RUNTIME__KOTAR_TYPE12_STAGE3_VISIBLE_REPLY_31B7_20261009']
    stage3_data = stage3_evidence['preselection_type12']
    stage3_phrase, stage3_replies, stage3_rows = validate_reply_capture(
        stage3_evidence, stage3_data)
    if (stage3_phrase != 0x52 or stage3_replies != [0x31b7, 0x3aad]
            or record_bytes(stage3_data) != pages[3]['record']
            or [(row.get('text_from_sdb') or row.get('text'))
                for row in stage3_rows] != pages[3]['lines'][1:]
            or stage3_evidence['selection']['reply_key'] != '0x31b7'):
        raise ValueError('stage-3 native selection does not match the displayed record')
    stage3_next = stage3_evidence['postselection_transition']['next_type12']
    if (type12_dialogue_keys(record_bytes(stage3_next))[0] != 0x2a75
            or not screenshot_matches(
                stage3_evidence['postselection_transition']['screenshot'])):
        raise ValueError('0x31B7 native edge lacks its phrase-0x2A75 capture')

    for index, page in enumerate(pages):
        phrase, replies = type12_dialogue_keys(page['record'])
        display_keys = list(page['keys'])
        if (not display_keys or display_keys[0] != phrase
                or len(display_keys) != len(page['lines'])
                or len(set(display_keys)) != len(display_keys)
                or any(key not in [phrase, *replies] for key in display_keys)):
            raise ValueError('captured anchor visibility disagrees with raw type-12 keys')
        selectable = selectable_by_index.get(index, [])
        if any(key not in display_keys[1:] for key in selectable):
            raise ValueError('selectable native reply is not visibly offered')
        anchors.append({
            'record': page['record'],
            'display_keys': display_keys,
            'selectable_keys': selectable,
            'visible_text': list(page['lines']),
            'captured_player_name': captured_name,
            'viewer_index': index,
            'source': page['title'],
        })

    with open(os.path.join(_REPO, 'evidence', 'scenarios',
                           'kotar-farewell-0x3b2f.json'),
              encoding='utf-8') as stream:
        fixture = json.load(stream)
    record_data = fixture.get('record', {})
    record = (bytes.fromhex(record_data.get('record_prefix_hex', ''))
              + bytes.fromhex(record_data.get('reply_entries_hex', '')))
    phrase, replies = type12_dialogue_keys(record)
    visible_text = fixture.get('visible_text', ())
    if (fixture.get('status') != 'PROVEN_RUNTIME'
            or not fixture.get('sdb_backed')
            or phrase != int(record_data.get('phrase_key', '0'), 0)
            or [hex(key) for key in replies] != record_data.get(
                'reply_keys_offered')
            or len(visible_text) != 1 + len(replies)
            or captured_name not in ' '.join(visible_text)):
        raise ValueError('Kotar farewell anchor lacks a complete native visible-row/name contract')
    anchors.append({
        'record': record,
        'display_keys': [phrase, *replies],
        'selectable_keys': [],
        'visible_text': list(visible_text),
        'captured_player_name': captured_name,
        'viewer_index': None,
        'source': 'native farewell screenshot fixture',
    })

    continuation_specs = (
        ('RUNTIME__KOTAR_TYPE12_STAGE4_VISIBLE_REPLY_31C9_20261009',
         4, [0x31c9]),
        ('RUNTIME__KOTAR_TYPE12_STAGE5_VISIBLE_REPLY_3583_20261009',
         5, [0x3583]),
    )
    previous_record = stage3_next
    stage5_visible_content = ''
    for evidence_key, index, selectable in continuation_specs:
        entry = ledger[evidence_key]
        data = entry['preselection_type12']
        phrase, replies, rows = validate_reply_capture(entry, data)
        record = record_bytes(data)
        if record != record_bytes(previous_record) or replies != selectable:
            raise ValueError('continued native records do not form the verified choice chain')
        selection = entry.get('selection', {})
        transition = entry.get('postselection_transition', {})
        next_record = transition.get('next_type12', {})
        next_screenshot = transition.get('screenshot', {})
        next_phrase, next_replies = type12_dialogue_keys(
            record_bytes(next_record)) if next_record else (None, [])
        expected_next = (0, []) if index == 5 else (None, None)
        if (selection.get('reply_key') != hex(selectable[0])
                or not next_screenshot.get('renderable')
                or not screenshot_matches(next_screenshot)
                or (index == 4 and (next_phrase != 0x31ca
                                    or next_replies != [0x3583]))
                or (index == 5 and (next_phrase, next_replies) != expected_next)):
            raise ValueError('continued reply lacks its bounded native selection edge')
        anchors.append({
            'record': record,
            'display_keys': [phrase, *replies],
            'selectable_keys': selectable,
            'visible_text': [
                row.get('text_visible_in_capture') or row.get('text')
                for row in rows
            ],
            'captured_player_name': captured_name,
            'viewer_index': index,
            'source': evidence_key,
            'expected_reply_texts': {
                key: row.get('text_from_sdb') or row.get('text')
                for key, row in zip(replies, rows)
            },
        })
        if index == 4:
            stage5_visible_content = next_screenshot.get('visible_content', '')
            if captured_name not in stage5_visible_content:
                raise ValueError('stage-5 native screenshot lacks captured-name evidence')
        previous_record = next_record

    with open(os.path.join(_REPO, 'evidence', 'scenarios',
                           'kotar-dialogue-clear.json'),
              encoding='utf-8') as stream:
        clear_fixture = json.load(stream)
    clear_hex = clear_fixture['record_hex']
    clear_data = {
        'record_prefix_hex': clear_hex[:40],
        'reply_entries_hex': clear_hex[40:],
    }
    stage5_next = ledger[
        'RUNTIME__KOTAR_TYPE12_STAGE5_VISIBLE_REPLY_3583_20261009'
    ]['postselection_transition']['next_type12']
    if (clear_fixture.get('status') != 'PROVEN_RUNTIME'
            or record_bytes(stage5_next) != record_bytes(clear_data)):
        raise ValueError('captured 0x3583 route does not match the separate CLEAR fixture')
    anchors[-1]['visible_text'] = [stage5_visible_content]
    return anchors


def _anchor_calculated_kotar_page(page, anchors):
    """Match calculated keys to one native record without using its content."""
    from interaction import type12_dialogue_keys

    matches = []
    for anchor in anchors:
        phrase, replies = type12_dialogue_keys(anchor['record'])
        if [phrase, *replies] == list(page['keys']):
            matches.append(anchor)
    if len(matches) != 1:
        raise ValueError(
            'calculated CScript keys lack one unique independent native anchor')
    anchor = matches[0]
    display_keys = anchor['display_keys']
    if (not display_keys or display_keys[0] != page['keys'][0]
            or len(set(display_keys)) != len(display_keys)
            or any(key not in page['keys'] for key in display_keys)):
        raise ValueError('native visible-row contract does not fit calculated output')
    if (len(page['keys']) != len(page['lines'])
            or len(set(page['keys'])) != len(page['keys'])):
        raise ValueError('calculated dialogue keys are not uniquely rendered')
    line_by_key = dict(zip(page['keys'], page['lines']))
    display_lines = [line_by_key[key] for key in display_keys]
    for key, expected in anchor.get('expected_reply_texts', {}).items():
        if line_by_key.get(key) != expected:
            raise ValueError('calculated reply text differs from native SDB text evidence')
    if any('%%HeroName' in line for line in display_lines):
        captured_name = anchor.get('captured_player_name')
        if (not captured_name or not any(
                captured_name in text for text in anchor.get('visible_text', ()))):
            raise ValueError('native anchor does not support captured-name substitution')
        display_lines = [
            line.replace('%%HeroName ...', captured_name + ' ...')
                .replace('%%HeroName .', captured_name + '.')
                .replace('%%HeroName', captured_name)
            for line in display_lines]
    return ({
        **page,
        'display_keys': list(display_keys),
        'selectable_keys': list(anchor.get('selectable_keys', ())),
        'lines': display_lines,
    }, anchor)


def _calculated_kotar_early_farewell_choice(calculated, anchored_page, anchor):
    """Add the authored 0x3AAD reply only at its two verified port contexts.

    The new button is calculated PORT_ONLY input. It neither upgrades captured
    row visibility nor proves native reply selection.
    """
    contexts = {
        0x31b3: {
            'keys': [0x31b3, 0x31b4, 0x3aad],
            'viewer_index': 2,
            'source': 'captured Kotar stage-2 verified reply',
            'display_keys': [0x31b3, 0x31b4],
            'selectable_keys': [0x31b4],
        },
        0x52: {
            'keys': [0x52, 0x31b7, 0x3aad],
            'viewer_index': 3,
            'source': 'captured Kotar phrase 0x52 with visible reply rows',
            'display_keys': [0x52, 0x31b7, 0x3aad],
            'selectable_keys': [0x31b7],
        },
    }
    keys = list(calculated.get('keys', ()))
    if not keys or keys[0] not in contexts:
        return anchored_page, anchor
    context = contexts[keys[0]]
    if (keys != context['keys']
            or calculated.get('source') != 'CSCRIPT_CALCULATED'
            or anchor.get('viewer_index') != context['viewer_index']
            or anchor.get('source') != context['source']
            or anchor.get('display_keys') != context['display_keys']
            or anchor.get('selectable_keys') != context['selectable_keys']
            or anchored_page.get('keys') != context['keys']
            or anchored_page.get('display_keys') != context['display_keys']
            or anchored_page.get('selectable_keys') != context['selectable_keys']):
        raise ValueError('early farewell input lacks its exact native-anchored context')
    expected_state = {
        'L1_Svetlograd_n1_GetWeapon': 0.0,
        'Kotar_povtor': 1.0,
        'L23_IvlisHome_HelpIvlis': 0.0,
    }
    if (anchored_page.get('script_state') != expected_state
            or anchored_page.get('state_writes')
            or anchored_page.get('item_commands')
            or anchored_page.get('deferred_commands')
            or anchored_page.get('close_requested') is not False):
        raise ValueError('early farewell input has unexpected prior script effects')
    from inventory import ScriptPersonOwnerBinding

    owner = anchored_page.get('current_person_owner')
    if (not isinstance(owner, ScriptPersonOwnerBinding)
            or owner.person_name != 'Hero'
            or owner.current_owner.count_reference(1019) != 0):
        raise ValueError('early farewell input lacks the admitted fresh Hero owner')
    if len(keys) != len(calculated.get('lines', ())):
        raise ValueError('early farewell calculated lines do not match its keys')
    calculated_lines = dict(zip(keys, calculated['lines']))
    captured_name = anchor.get('captured_player_name')
    def normalize_captured_placeholder(line):
        if '%%HeroName' not in line:
            return line
        if not captured_name:
            raise ValueError('native anchor lacks a captured-name placeholder')
        return (line.replace('%%HeroName ...', captured_name + ' ...')
                .replace('%%HeroName .', captured_name + '.')
                .replace('%%HeroName', captured_name))
    for key, line in zip(context['display_keys'], anchored_page['lines']):
        if normalize_captured_placeholder(calculated_lines.get(key, '')) != line:
            raise ValueError('early farewell visible anchor text changed')
    display_keys = list(context['display_keys'])
    if 0x3aad not in display_keys:
        display_keys.append(0x3aad)
    if not calculated_lines.get(0x3aad):
        raise ValueError('early farewell reply text is not resource-calculated')
    selectable = [*context['selectable_keys'], 0x3aad]
    display_lines = dict(zip(context['display_keys'], anchored_page['lines']))
    display_lines[0x3aad] = calculated_lines[0x3aad]
    page = {
        **anchored_page,
        'display_keys': display_keys,
        'lines': [display_lines[key] for key in display_keys],
        'selectable_keys': selectable,
        'calculated_only_selectable_keys': [0x3aad],
        'calculated_only_early_farewell_context': keys[0],
    }
    return page, {**anchor, 'selectable_keys': selectable}


def _calculated_kotar_farewell_choice(
        pak_levels, pak_sdb, level, nodes, page, items_pak=None):
    """Expose only the fully calculated authored farewell action.

    The matching Type12 anchor establishes the visible row, not a selected
    native reply. This opt-in port action is separately gated on the complete
    resource route and its existing inventory/quest projections.
    """
    if page.get('keys') != [0x3B2F, 0x3583]:
        raise ValueError('calculated farewell action requires the authored 0x3B2F row')
    before = page.get('current_person_owner')
    if before is None or items_pak is None:
        raise ValueError('calculated farewell action requires owner and item templates')
    expected_state = dict(page['script_state'])
    expected_state['L1_Svetlograd_s1_MainQuest'] = 1.0
    expected_items = ({
        'command_id': 0x05000004,
        'person': 'Hero',
        'reference': 'QST_1_0_51',
        'amount': 1,
    },)
    expected_deferred = (
        {'command_id': 0x07000004, 'reference': 'road'},
        {'command_id': 0x07000001, 'reference': 'road',
         'stage_reference': 'road_1'},
    )
    result = _calculated_kotar_page(
        pak_levels, pak_sdb, level, nodes, page,
        selected_reply_key=0x3583, audio_player=None,
        current_person_owner=before, items_pak=items_pak)
    after = result.get('current_person_owner')
    if (result.get('source') != 'CSCRIPT_CALCULATED'
            or not result.get('close_requested')
            or result.get('keys')
            or result.get('script_state') != expected_state
            or result.get('state_writes') != (
                ('L1_Svetlograd_s1_MainQuest', 1.0),)
            or result.get('item_commands') != expected_items
            or result.get('deferred_commands') != expected_deferred
            or result.get('audio_commands')
            or after is None or before.current_owner.count_reference(1019) != 0
            or after.current_owner.count_reference(1019) != 1
            or after.current_owner.money != before.current_owner.money):
        raise ValueError(
            'farewell reply no longer matches the fully supported calculated effect route')
    return {
        **page,
        'selectable_keys': [0x3583],
        'calculated_only_selectable_keys': [0x3583],
        'farewell_reply_resource_calculated': True,
    }


def _calculated_retained_kotar_repeat(
        pak_levels, pak_sdb, level, nodes, retained_state, audio_player=None,
        current_person_owner=None, items_pak=None):
    """Admit one explicitly requested, resource-calculated retained repeat.

    This is not native actor/party admission and it does not manufacture a
    Type12 anchor. The exact visible row is gated by the Iteration951 native
    screenshot; the reply is offered only after its complete packaged route
    independently calculates the supported state increment and close.
    """
    if level.lower() != 'l1_3' or nodes is None:
        raise ValueError('retained Kotar CScript graph is unavailable')
    if not isinstance(retained_state, dict):
        raise ValueError('retained Kotar script state is not a mapping')
    expected = {
        'L23_IvlisHome_HelpIvlis': 0.0,
        'Kotar_povtor': 1.0,
        'L1_Svetlograd_n1_GetWeapon': 0.0,
        'L1_Svetlograd_s1_MainQuest': 1.0,
    }
    if any(retained_state.get(name) != value
           for name, value in expected.items()):
        raise ValueError('retained Kotar state differs from the calculated farewell boundary')
    from inventory import ScriptPersonOwnerBinding
    if (not isinstance(current_person_owner, ScriptPersonOwnerBinding)
            or current_person_owner.current_owner.count_reference(1019) != 1):
        raise ValueError('retained repeat requires the single calculated farewell owner item')
    if items_pak is None:
        raise ValueError('retained repeat requires the active item-template archive')

    reset_state = dict(retained_state)
    reset_state.update({'LastPhrase': 0, 'LastAnswer': 0})
    page = _kotar_page_from_state(
        pak_levels, pak_sdb, level, nodes, reset_state, audio_player,
        current_person_owner, items_pak)
    expected_lines = ['Не задерживайся здесь. ', 'Да, учитель...']
    if (page.get('source') != 'CSCRIPT_CALCULATED'
            or page.get('keys') != [0x3203, 0x321A]
            or page.get('lines') != expected_lines
            or page.get('state_writes')
            or page.get('deferred_commands')
            or page.get('item_commands')
            or page.get('close_requested')):
        raise ValueError(
            'retained repeat differs from the Iteration951 native visible row '
            'or has entry-side effects')

    selectable = list(page['keys'][1:])
    if selectable != [0x321A]:
        raise ValueError('retained repeat reply set differs from observed visible row')
    close_result = _calculated_kotar_page(
        pak_levels, pak_sdb, level, nodes, page,
        selected_reply_key=selectable[0], audio_player=None,
        current_person_owner=page['current_person_owner'], items_pak=items_pak)
    expected_state = dict(page['script_state'])
    expected_state['Kotar_povtor'] = 2.0
    if (close_result.get('source') != 'CSCRIPT_CALCULATED'
            or close_result.get('keys')
            or not close_result.get('close_requested')
            or close_result.get('state_writes') != (('Kotar_povtor', 2.0),)
            or close_result.get('script_state') != expected_state
            or close_result.get('audio_commands')
            or close_result.get('deferred_commands')
            or close_result.get('item_commands')
            or close_result.get('current_person_owner')
            is not page['current_person_owner']):
        raise ValueError(
            'retained repeat reply no longer calculates the supported close boundary')
    return {
        **page,
        'display_keys': list(page['keys']),
        'selectable_keys': selectable,
        'repeat_reply_resource_calculated': True,
    }


def _smoke(scene, sprite, pages, output_dir, scale=4):
    import hashlib
    from pathlib import Path
    from PIL import ImageChops, ImageStat

    output_dir = _project_output_dir(output_dir)
    os.makedirs(output_dir, exist_ok=True)
    player = Player(scene, 2088, 1566, native=True)
    background = compose(scene, None, None, scale)
    frame = compose(scene, player, sprite, scale)
    if frame.size != (scene.width // scale, scene.height // scale):
        raise AssertionError('scaled frame dimensions disagree with scene')
    if ImageChops.difference(background, frame).getbbox() is None:
        raise AssertionError('player composition did not alter the real scene')
    if not any(value > 0 for value in ImageStat.Stat(frame).stddev):
        raise AssertionError('rendered scene is blank')

    frame_path = os.path.join(output_dir, 'l1_3-scene-player.png')
    frame.save(frame_path)
    print('scene=%s source=authoritative_zlato2 size=%dx%d actors=%d '
          'resolved_actors=%d' %
          (scene.name, scene.width, scene.height, len(scene.persons),
           sum(bool(person.get('res_name')) for person in scene.persons)))
    print('frame=%s sha256=%s renderable=yes' %
          (frame_path, hashlib.sha256(Path(frame_path).read_bytes()).hexdigest()))

    for index, page in enumerate(pages):
        dialogue = compose_with_dialogue(
            scene, player, sprite, page['lines'], scale,
            speaker=page['speaker'])
        if ImageChops.difference(frame, dialogue).getbbox() is None:
            raise AssertionError('dialogue checkpoint did not alter the frame')
        path = os.path.join(output_dir, 'kotar-checkpoint-%d.png' % (index + 1))
        dialogue.save(path)
        print('%s speaker=%s keys=%s frame_sha256=%s' %
              (page['title'], page['speaker'],
               ','.join(hex(key) for key in page['keys']),
               hashlib.sha256(Path(path).read_bytes()).hexdigest()))
    print('playable resource smoke passed; process exits without game launch')

def self_check(scene, out_dir=OUT_DIR):
    """Headless verification: scripted keys move the player, bounds hold."""
    p = Player(scene, 2088, 1566, native=True)
    start = (p.x, p.y)

    path = apply_keys(p, ['right'] * 8)
    assert path[-1] == (start[0] + 8 * p.STEP, start[1]), \
        'right did not move 8 steps'
    assert all(b[0] - a[0] == p.STEP and a[1] == b[1]
               for a, b in zip(path, path[1:])), 'x stepped unevenly'

    q = Player(scene, 2000, 1566, native=True)
    walked = 0
    while q.step(-1, 0):
        walked += 1
        assert walked < 500, 'never hit a boundary'
    assert q.blocked(q.x - p.STEP, q.y), 'stopped with no blocking cell ahead'

    for x, y in path:
        assert 0 <= x < scene.width and 0 <= y < scene.height, 'left the frame'
        assert not scene.void_mask[y // SUB_Y][x // SUB_X], 'ended on void'

    os.makedirs(out_dir, exist_ok=True)
    shot = os.path.join(out_dir, 'input_frame.png')
    render_with_player(scene, shot, p.x, p.y)

    # Negative control: an unbound key must raise, not silently no-op.
    try:
        apply_keys(p, ['jump'])
    except KeyError:
        pass
    else:
        raise AssertionError('unbound key was accepted')

    print('8 x right: %s -> %s (STEP=%d)' % (start, path[-1], p.STEP))
    print('walked left %d steps before the void refused at x=%d' % (walked, q.x))
    print('frame: %s' % shot)
    print('input self-check passed')


_SPECIALISED_PLAY_LEVELS = frozenset({'l1_3', 'rl_5'})
"""Levels whose `--play` branch supplies inputs this generic bootstrap does not.

`l1_3` builds its observed Kotar pages plus the checkpoint/resume and smoke
inputs; `rl_5` builds the community movement plus the native snapshot. Letting
the generic PORT_ONLY branch take them would silently drop those inputs, so the
name test that used to gate PORT_ONLY survives HERE — as an exclusion, where it
is a fact about specialised code rather than an allowlist of one lucky level.
"""


def _port_only_eligible(level, scripts_pak):
    """True when `--play <level>` should use the generic PORT_ONLY bootstrap."""
    if str(level).casefold() in _SPECIALISED_PLAY_LEVELS:
        return False
    return _has_placed_dialogue(scripts_pak, level)


def _has_placed_dialogue(scripts_pak, level):
    """True when the level's packaged scripts carry a placed dialogue member.

    A level without one has nothing for the placed key to open, so the viewer
    keeps its plain mode instead of raising.
    """
    from dialogue_entry import dialogue_member_for_key
    from sef_text import level_inhabitants

    levels_pak = _levels_pak_for(level)
    if levels_pak is None:
        return False
    for row in level_inhabitants(levels_pak, level):
        key = row[4] if len(row) > 4 else None
        try:
            member = dialogue_member_for_key(key)
        except Exception:                      # noqa: BLE001
            continue
        try:
            scripts_pak.read(member)
        except Exception:                      # noqa: BLE001
            continue
        return True
    return False


def _levels_pak_for(level):
    from pak_reader import Pak

    return Pak(os.path.join(pak_data_dir(), 'levels.pak'))


def _approachable(scene):
    """Choose a walkable placement reachable by the port's heuristic helper.

    The seed must be clear of the port radius and have a legal debug-player
    path; neither property establishes native interaction semantics.
    """
    from interaction import REACH, nearest_placement
    steps = (REACH + 24) // Player.STEP
    for seed in scene.placements:
        sx = seed['x'] + steps * Player.STEP
        if sx >= scene.width:
            continue
        if nearest_placement(scene, sx, seed['y']) is not None:
            continue
        p = Player(scene, sx, seed['y'], native=True)
        ok = 0
        for _ in range(steps):
            if not p.step(-1, 0):
                break
            ok += 1
        if ok >= steps:
            return seed
    return None



def _lit_pixels(img, box):
    """Count bright text-panel pixels, excluding its dark background."""
    crop = img.crop(box).convert('RGB')
    return sum(1 for r, g, b in crop.getdata()
               if r > 200 and g > 180 and b > 120)


def slice_check(pak_scripts, level, scene, out_dir=OUT_DIR):
    """Verify the PORT_ONLY path: heuristic walk -> placement -> text panel.

    The displayed level-wide strings pass a Cyrillic-length filter. This
    verifies only the port's candidate-text rendering, not native speech,
    speaker mapping, placement association, trigger distance, or VM behavior.
    """
    from interaction import (REACH, dialogue_for_level, level_persons,
                            nearest_person)
    lines = dialogue_for_level(pak_scripts, level)
    assert lines, '%s has no person with prose' % level
    persons = level_persons(pak_scripts, level)
    assert persons, '%s has no person scripts' % level

    # Choose a PORT_ONLY placement candidate that can actually be approached:
    # several sit against void, and neighbours may make the initial position
    # already inside the helper's heuristic radius. Pick an east start that
    # is verifiably clear and has a walkable path back to the candidate.
    seed = _approachable(scene)
    assert seed is not None, (
        'no PORT_ONLY placement candidate in %s is approachable'
        % scene.name)
    path, hit = walk_from_outside_reach(scene, seed)
    assert hit is not None, 'port walk did not reach a placement candidate'
    assert (hit['x'], hit['y']) == (seed['x'], seed['y']), (
        'port helper selected id=%s (%d,%d), not seed id=%s (%d,%d)'
        % (hit['id'], hit['x'], hit['y'], seed['id'], seed['x'], seed['y']))
    p = Player(scene, path[-1][0], path[-1][1], native=True)
    sprite = _player_sprite()
    # Only the port helper's guarantee is relevant here: the START was outside
    # its radius, and the returned path contains actual debug-player steps.
    assert len(path) >= 2, 'port walk reached the candidate without movement'

    # Pixel control: "saved without throwing" is not "the line is visible".
    # Render the same frame with and without the dialogue and require the
    # panel region to actually change, so tofu boxes or a silently skipped
    # draw call cannot pass as a rendered panel.
    box = (12, 12, 700, 150)
    # Attribute the panel to the nearest RENDERED person: geometry, not a
    # native speaker claim. Falls back to no speaker line when nobody is
    # in reach (placements carry no names; honesty over completeness).
    who = nearest_person(scene, path[-1][0], path[-1][1])
    speaker = (who.get('display_name') or who.get('name')) if who else None
    with_text = compose_with_dialogue(scene, p, sprite, lines, 1, box,
                                      speaker=speaker)
    without = compose_with_dialogue(scene, p, sprite, [], 1, box)
    lit = _lit_pixels(with_text, box)
    dark = _lit_pixels(without, box)
    # The threshold counts only the ink colour, not the panel border, so the
    # delta is the glyphs themselves. Require a floor, not just >0: four lines
    # of Cyrillic produce well over a thousand pixels, so a handful of stray
    # antialiased border pixels cannot satisfy this.
    assert lit - dark >= 200, (
        'panel region changed by only %d px (%d vs %d) - text not drawn'
        % (lit - dark, lit, dark))

    os.makedirs(out_dir, exist_ok=True)
    shot = os.path.join(out_dir, 'slice_%s_dialogue.png' % level)
    with_text.save(shot)

    # These are candidates from the port's heuristic, not established speech.
    print('%s: %d persons, %d level-wide text candidates '
          '(Cyrillic-filter heuristic; names may pass it)' %
          (level, len(persons), len(lines)))
    print('port placement candidate at x=%d y=%d after %d debug steps'
          % (hit['x'], hit['y'], len(path)))
    for text in lines[:3]:
        print('   candidate text: %s' % text[:60])
    # The placed join, executed here so the SLICE run exercises the same code
    # path the viewer's key uses (`p`). Heuristic candidate text above is the
    # port's fallback; this is the authored page of the nearest placed person.
    try:
        from automation.host_paths import resolve_host_path
        from dialogue_entry import (configured_area_hero_skills,
                                    configured_area_save_inputs,
                                    level_person_names)
        from pak_reader import Pak
        from sdb_text import walk_sdb

        data = resolve_host_path('pak_data_dir', must_exist=True)
        levels = Pak(str(data / 'levels.pak'))
        sdb = Pak(str(data / 'sdb.pak'))
        texts = dict(walk_sdb(sdb.read(r'sdb\dialogs\dialogsphrases.sdb')))
        rows, counts = configured_area_save_inputs('RL_5')
        hero_skills = configured_area_hero_skills('RL_5')
        view = placed_view_at_player_pixels(
            levels, pak_scripts, texts, level, (hit['x'], hit['y']), rows,
            counts, level_person_names(levels), hero_skills=hero_skills)
        if view is None:
            print('placed dialogue at the candidate: nobody placed within reach')
        else:
            print('placed dialogue at the candidate: %s (%s) page %d, replies %s'
                  % (view['display_name'], view['person_id'],
                     view['phrase_key'], view['reply_keys']))
        # And the authored page of a placed person of this level, at that
        # person's own cell: the positive case for the same code path.
        from scene_render import PERSON_UNIT
        from sef_text import level_inhabitants

        people = level_person_names(levels)
        for row in level_inhabitants(levels, level):
            pixels = (row[1][0] * PERSON_UNIT[0], row[1][1] * PERSON_UNIT[1])
            try:
                person_view = placed_view_at_player_pixels(
                    levels, pak_scripts, texts, level, pixels, rows, counts, people,
                    hero_skills=hero_skills)
            except Exception:                       # noqa: BLE001
                continue
            if person_view is None:
                continue
            print('placed dialogue for %s (%s): page %d, replies %s'
                  % (person_view['display_name'], person_view['person_id'],
                     person_view['phrase_key'], person_view['reply_keys']))
            print('   page line: %s' % person_view['lines'][0][:60])
            # The HUD branch's own picture: the same compose_with_dialogue call
            # the viewer uses, with the placed view's lines and speaker.
            placed_frame = compose_with_dialogue(
                scene, p, sprite, person_view['lines'], 1, box,
                speaker=person_view['speaker'])
            placed_lit = _lit_pixels(placed_frame, box)
            blank_frame = compose_with_dialogue(scene, p, sprite, [], 1, box)
            placed_dark = _lit_pixels(blank_frame, box)
            assert placed_lit - placed_dark >= 200, (
                'placed panel region changed by only %d px'
                % (placed_lit - placed_dark))
            placed_shot = os.path.join(out_dir, 'slice_%s_placed.png' % level)
            placed_frame.save(placed_shot)
            print('   placed frame: %s (%d px of text)'
                  % (placed_shot, placed_lit - placed_dark))
            break
    except Exception as exc:                            # noqa: BLE001
        print('placed dialogue at the candidate: refused (%s)' % exc)
    print('frame: %s' % shot)
    return lines


def controls(pak_scripts, level, scene):
    """Negative controls for the PORT_ONLY slice helpers."""
    from interaction import REACH, dialogue_for_level, nearest_placement
    seed = _approachable(scene)
    assert seed is not None
    sx = seed['x'] + ((REACH + 24) // Player.STEP) * Player.STEP
    assert nearest_placement(scene, sx, seed['y']) is None, \
        'control 1: start must be outside the port heuristic radius'
    path, hit = walk_from_outside_reach(scene, seed)
    assert hit is not None and len(path) >= 2 and path[0] != path[-1], \
        'control 2: port debug walk must move to a placement candidate'
    assert nearest_placement(scene, 0, 0) is None, \
        'control 3: empty space must have no port placement candidate'
    lines = dialogue_for_level(pak_scripts, level)
    assert any(any(0x410 <= ord(ch) <= 0x44F for ch in t) for t in lines), \
        'control 4: candidate text must contain real Cyrillic'
    print('PORT_ONLY slice controls passed (4)')
    return lines


def main(argv=None):
    import argparse
    from scene_render import Pak, _appearance_paks, load_scene

    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--play', action='store_true',
                       help='open viewer: rl_5 native-supported movement, l93_4 PORT_ONLY interaction')
    modes.add_argument('--slice', action='store_true',
                       help='run PORT_ONLY l93_4 text-candidate interaction checks')
    modes.add_argument('--smoke', action='store_true',
                       help='render real l1_3 resources and captured Kotar pages')
    parser.add_argument('--scale', type=int)
    parser.add_argument('--output', default=OUT_DIR)
    parser.add_argument(
        '--checkpoint-path',
        help='project-local calculated l1_3, RL_5 or l10_1 owner-session checkpoint')
    parser.add_argument(
        '--resume-checkpoint',
        help='resume a validated PORT_ONLY l1_3, RL_5 or l10_1 owner-session checkpoint')
    parser.add_argument(
        '--native-snapshot',
        help='admit a labelled captured RL_5 command-time occupancy snapshot '
             '(default: the retained movement759 distinct snapshot)')
    parser.add_argument(
        '--training-mode', choices=('off', 'full'), default='off',
        help='PORT_ONLY training preset only: full turns ON --training-wear, '
             '--training-walk, --training-npc-walk, --training-npc-attacks, '
             '--training-hero-reactions and --training-hero-attacks; every '
             'individual flag keeps its own meaning and --training-route-preview '
             'stays separate (default off)')
    parser.add_argument(
        '--training-wear', action='store_true',
        help='RL_5 training only: draw the verified wear.pak static pose of '
             'the equipped hero instead of the controlled actor while the '
             'skirmish Training is active (default off)')
    parser.add_argument(
        '--training-walk', action='store_true',
        help='RL_5 training wear only: advance the hero ground command in '
             'the viewer tick by tick so the walk between the click and the '
             'arrival is drawn (default off: one synchronous move)')
    parser.add_argument(
        '--training-npc-walk', action='store_true',
        help='PORT_ONLY training: step the End turn NPC approach visibly '
             '(requires --play rl_5 --training-wear --training-walk)')
    parser.add_argument(
        '--training-npc-attacks', action='store_true',
        help='PORT_ONLY training: pace the NPC turn stage by stage - the '
             'attack decision, each attack result, then control returned '
             '(requires --training-npc-walk)')
    parser.add_argument(
        '--training-hero-reactions', action='store_true',
        help='PORT_ONLY training: show the equipped hero reacting to the '
             'executed hits (suffer) and to his death (die) in the result '
             'window (requires --training-npc-attacks)')
    parser.add_argument(
        '--training-hero-attacks', action='store_true',
        help='PORT_ONLY training: present the hero\'s already executed '
             'attack at Ilon as the 12-column ss_attack row (requires '
             '--training-hero-reactions)')
    parser.add_argument(
        '--training-route-preview', action='store_true',
        help='PORT_ONLY training: show walked cells and the predicted stop '
             'on hover (requires --play rl_5 --training-hero-attacks)')
    parser.add_argument(
        '--save-file',
        help='load ONE exact save file read-only into the viewer state '
             '(no slot is browsed, overwritten or substituted; the same '
             'parser as the save-browser load callback)')
    parser.add_argument('level', nargs='?')
    args = parser.parse_args(argv)
    if args.training_mode == 'full':
        # One shorthand for the verified training flag chain; it only sets
        # the very flags the checks below (and the viewer) already read.
        for name in ('training_wear', 'training_walk', 'training_npc_walk',
                     'training_npc_attacks', 'training_hero_reactions',
                     'training_hero_attacks'):
            setattr(args, name, True)
    default_level = 'l93_4' if args.slice else 'l1_3'
    level = args.level or default_level
    default_scale = 1 if args.play and level.lower() in ('rl_5', 'l10_1') else (7 if args.play else 4)
    scale = args.scale if args.scale is not None else default_scale
    if scale < 1:
        parser.error('--scale must be a positive integer')
    if args.resume_checkpoint is not None:
        # RE-C042: the calculated RL_5 session has its own strict PORT_ONLY
        # checkpoint profile, so the resume is admitted for it as well.
        if not args.play or level.casefold() not in ('l1_3', 'rl_5', 'l10_1',
                                                    'l10_2'):
            parser.error('--resume-checkpoint requires --play l1_3, rl_5, '
                         'l10_1 or l10_2')
    if args.checkpoint_path is not None:
        if not args.play or level.casefold() not in ('l1_3', 'rl_5', 'l10_1'):
            parser.error('--checkpoint-path requires --play l1_3, rl_5 or l10_1')
    if args.smoke and level.lower() != 'l1_3':
        parser.error('--smoke is pinned to the recovered l1_3 checkpoint')
    if args.native_snapshot is not None:
        if not args.play or level.lower() != 'rl_5':
            parser.error('--native-snapshot requires --play rl_5')
    if args.training_mode != 'off' and not (args.play
                                            and level.lower() == 'rl_5'):
        parser.error('--training-mode requires --play rl_5')
    if args.training_route_preview:
        if not args.play or level.lower() != 'rl_5':
            parser.error('--training-route-preview requires --play rl_5')
        if not args.training_hero_attacks:
            parser.error('--training-route-preview requires --training-hero-attacks')
    if args.training_wear and not (args.play and level.lower() == 'rl_5'):
        parser.error('--training-wear requires --play rl_5')
    if args.training_walk and not args.training_wear:
        parser.error('--training-walk requires --training-wear')
    if args.training_walk and not (args.play and level.lower() == 'rl_5'):
        parser.error('--training-walk requires --play rl_5')
    if args.training_npc_walk and not (args.training_wear
                                      and args.training_walk):
        parser.error('--training-npc-walk requires --training-wear '
                     '--training-walk')
    if args.training_npc_walk and not (args.play
                                      and level.lower() == 'rl_5'):
        parser.error('--training-npc-walk requires --play rl_5')
    if args.training_npc_attacks and not args.training_npc_walk:
        parser.error('--training-npc-attacks requires --training-npc-walk')
    if args.training_hero_reactions and not args.training_npc_attacks:
        parser.error(
            '--training-hero-reactions requires --training-npc-attacks')
    if args.training_hero_attacks and not args.training_hero_reactions:
        parser.error(
            '--training-hero-attacks requires --training-hero-reactions')
    explicit_save = None
    if args.save_file is not None:
        if not args.play:
            parser.error('--save-file requires --play')
        if (args.resume_checkpoint is not None
                or args.checkpoint_path is not None):
            parser.error('--save-file conflicts with '
                         '--checkpoint-path/--resume-checkpoint: one '
                         'session source at a time')
        from save_reader import SavError as _SavError
        try:
            explicit_save = explicit_save_entries(args.save_file)
        except (OSError, _SavError) as exc:
            parser.error('--save-file cannot be read: %s' % exc)

    resume_journey = False
    journey_payload = None
    direct_port_profile = None
    if args.resume_checkpoint is not None:
        try:
            from placed_checkpoint import (FAREWELL_WALK_PROFILE,
                                           JOURNEY_WALK_PROFILE,
                                           GUARDIAN_WALK_PROFILE,
                                           RETURNED_JOURNEY_PROFILE,
                                           PALACE_CAVE_WALK_PROFILE,
                                           POST_AUDIENCE_PROFILE,
                                           POST_8390_PROFILE,
                                           L33_P333_PROFILE,
                                           COMMANDER_CLOSE_PROFILE,
                                           DEBT_REPAID_PROFILE,
                                           CAVE_RETURN_WALK_PROFILE,
                                           L10_5_WALK_PROFILE,
                                           L21_2_WALK_PROFILE,
                                           PAID_L10_PROFILE,
                                           RETURNED_COMMANDER_PROFILE,
                                           WALKER_COMPANION_PROFILE,
                                           document_profile, read_payload)
            journey_payload = read_payload(args.resume_checkpoint)
            resume_journey = document_profile(journey_payload) in (
                FAREWELL_WALK_PROFILE, JOURNEY_WALK_PROFILE,
                GUARDIAN_WALK_PROFILE, RETURNED_JOURNEY_PROFILE,
                PALACE_CAVE_WALK_PROFILE, POST_AUDIENCE_PROFILE,
                POST_8390_PROFILE, CAVE_RETURN_WALK_PROFILE,
                L10_5_WALK_PROFILE, L21_2_WALK_PROFILE, PAID_L10_PROFILE,
                DEBT_REPAID_PROFILE, RETURNED_COMMANDER_PROFILE,
                WALKER_COMPANION_PROFILE, COMMANDER_CLOSE_PROFILE,
                L33_P333_PROFILE)
            direct_port_profile = document_profile(journey_payload)
        except Exception:
            resume_journey = False
            journey_payload = None
    data = pak_data_dir()
    levels = Pak(os.path.join(data, 'levels.pak'))
    scripts, persons = _appearance_paks()
    scene = load_scene(levels, level, levels, scripts_pak=scripts,
                       persons_pak=persons)

    if args.play:
        from interaction import dialogue_for_level

        # PORT_ONLY is a capability of the level, not a name: any level whose
        # scene offers a reachable placement AND whose packaged scripts carry
        # placed dialogue gets the same placed-dialogue key. l93_4 was the first
        # such level; pinning it by name made every other anchor unreachable
        # from the viewer (found when l3_3/l14_1 refused to open a page).
        seed = None if resume_journey else (
            _approachable(scene)
            if _port_only_eligible(level, scripts) else None)
        if (resume_journey and level.casefold() == 'l10_1'
                and direct_port_profile in (
                    POST_8390_PROFILE, COMMANDER_CLOSE_PROFILE)):
            seed = {'x': 0, 'y': 0}
        if seed is not None and level.casefold() == 'l10_1':
            from dialogue_entry import placed_person_entry
            from scene_render import PERSON_UNIT
            from interaction import REACH
            entry = placed_person_entry(
                levels, scripts, level, position=(210, 125))
            steps = (REACH + 24) // Player.STEP
            # Explicit PORT_ONLY player placement; the packaged speaker remains
            # separate, and every subsequent open resolves nearest from live XY.
            seed = {'x': entry['position'][0] * PERSON_UNIT[0] - steps * Player.STEP,
                    'y': entry['position'][1] * PERSON_UNIT[1]}
        if seed is not None:
            # The level-wide text candidates are a HEURISTIC list used only by
            # the `r` approach path; levels whose dialogue lives in packaged
            # `scripts\dialogs\*.cs` legitimately have none, and the placed key
            # (`p`) does not depend on them.
            text = dialogue_for_level(scripts, level)
            play(scene, scale, args.output,
                 port_only_seed=seed, port_only_text=text,
                 levels_pak=levels, scripts_pak=scripts,
                 persons_pak=persons,
                 checkpoint_path=args.checkpoint_path,
                 resume_checkpoint_path=args.resume_checkpoint,
                 resume_checkpoint_payload=journey_payload,
                 explicit_save=explicit_save,
                 training_wear=args.training_wear,
                 training_walk=args.training_walk,
                 training_npc_walk=args.training_npc_walk,
                 training_npc_attacks=args.training_npc_attacks,
                 training_hero_reactions=args.training_hero_reactions,
                 training_hero_attacks=args.training_hero_attacks,
                 training_route_preview=args.training_route_preview)
        else:
            sdb = Pak(os.path.join(data, 'sdb.pak'))
            pages = _observed_kotar_pages(levels, sdb, level)
            play(scene, scale, args.output, dialogue_pages=pages,
                 levels_pak=levels, scripts_pak=scripts,
                 persons_pak=persons, sdb_pak=sdb,
                 sdb_pak_path=os.path.join(data, 'sdb.pak'),
                 checkpoint_path=args.checkpoint_path,
                 resume_checkpoint_path=args.resume_checkpoint,
                 resume_checkpoint_payload=journey_payload,
                 native_snapshot_id=args.native_snapshot,
                 explicit_save=explicit_save,
                 training_wear=args.training_wear,
                 training_walk=args.training_walk,
                 training_npc_walk=args.training_npc_walk,
                 training_npc_attacks=args.training_npc_attacks,
                 training_hero_reactions=args.training_hero_reactions,
                 training_hero_attacks=args.training_hero_attacks,
                 training_route_preview=args.training_route_preview)
    elif args.smoke:
        pages = _observed_kotar_pages(
            levels, Pak(os.path.join(data, 'sdb.pak')), level)
        if len(pages) != 4:
            raise RuntimeError('expected four record-backed Kotar checkpoints')
        sprite = _player_sprite(Pak(os.path.join(data, 'engineres.pak')))
        _smoke(scene, sprite, pages, args.output, scale)
    elif args.slice:
        controls(scripts, level, scene)
        slice_check(scripts, level, scene)
    else:
        self_check(scene)


if __name__ == '__main__':
    main()