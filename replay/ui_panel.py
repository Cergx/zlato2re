"""Native UI object-script reader: geometry + art + sounds for data-driven panels.

Native contract (PROVEN_STATIC: scripts\\ui\\*.scr OBJECT_START..OBJECT_END
blocks with OBJECT_TYPE/LEFT/TOP/WIDTH/HEIGHT/IMAGE_*/PLAY_ON_CLICK).
23 ui scripts; gpanel_new.scr holds 46 objects.
"""
import os
import re

_FIELD_RE = re.compile(r'^([A-Z_0-9]+)\s+(?:"([^"]*)"|(\S+))?', re.M)
_OBJECT_RE = re.compile(r'OBJECT_START(.*?)OBJECT_END', re.S)


def parse_objects(text):
    """[{FIELD: value}] in file order, one dict per OBJECT block.

    // comment lines are stripped first: gpanel block 33 is commented out
    # wholesale and must not parse as a live object.
    """
    text = re.sub(r'(?m)^\s*//.*$', '', text)
    out = []
    for m in _OBJECT_RE.finditer(text):
        rec = {}
        for f in _FIELD_RE.finditer(m.group(1)):
            rec[f.group(1)] = f.group(2) if f.group(2) is not None else (f.group(3) or '')
        if rec:
            out.append(rec)
    return out


def _int(rec, key, default=0):
    try:
        return int(rec.get(key, default))
    except (ValueError, TypeError):
        return default


def rect_of(rec):
    """(left, top, width, height) ints; missing geometry -> zeros."""
    return (_int(rec, 'OBJECT_LEFT'), _int(rec, 'OBJECT_TOP'),
            _int(rec, 'OBJECT_WIDTH'), _int(rec, 'OBJECT_HEIGHT'))


def gpanel_journal_control(scripts_pak):
    """Return the runtime-confirmed GPanel Journal control, or fail closed."""
    matches = [obj for obj in load_ui(scripts_pak, 'gpanel_new.scr')
               if obj.get('OBJECT_ID') == '5']
    if len(matches) != 1:
        return None
    control = matches[0]
    if (control.get('OBJECT_TYPE') != 'GUI_SIMPLE_BUTTON'
            or control.get('OBJECT_VISIBLE') != 'TRUE'
            or control.get('OBJECT_ENABLED') != 'TRUE'
            or rect_of(control) != (869, 637, 66, 23)
            or control.get('IMAGE_PRESSED')
            != 'engineres\\gpanel\\newbut1'
            or control.get('PLAY_ON_CLICK')
            != 'sounds\\ui\\panel\\journal'):
        return None
    return control


def gpanel_inventory_control(scripts_pak):
    """Return the source-identified GPanel object 1, or fail closed.

    Its ordinary response was confirmed separately in a source-pinned runtime
    observation. These declarations identify the visible hit; the click sound
    is not treated as an action callback.
    """
    matches = [obj for obj in load_ui(scripts_pak, 'gpanel_new.scr')
               if obj.get('OBJECT_ID') == '1']
    if len(matches) != 1:
        return None
    control = matches[0]
    if (control.get('OBJECT_TYPE') != 'GUI_SIMPLE_BUTTON'
            or control.get('OBJECT_VISIBLE') != 'TRUE'
            or control.get('OBJECT_ENABLED') != 'TRUE'
            or rect_of(control) != (12, 639, 63, 21)
            or control.get('IMAGE_PRESSED') != 'engineres\\gpanel\\but1'
            or control.get('PLAY_ON_CLICK')
            != 'sounds\\ui\\panel\\inventory'):
        return None
    return control


def gpanel_journal_hint_text(sdb_pak):
    """Resolve the unique native-confirmed Journal hint, or fail closed.

    Object 5 dispatches hint key 0x0d; its source is the exact
    ``sdb\\hints.sdb`` member. Duplicate, missing, or malformed data is not
    eligible for display.
    """
    try:
        from sdb_text import walk_sdb
        records = walk_sdb(sdb_pak.read('sdb\\hints.sdb'))
        matches = [text for key, text in records if key == 0x0d]
    except Exception:
        return None
    if len(matches) != 1 or not matches[0].strip():
        return None
    return matches[0]



#: Hero-sheet tag -> ``sdb\\user_interface.sdb`` key. Joined BY MEANING, never by
#: position: the native's attribute order is strength, constitution, dexterity,
#: perception, intelligence, wisdom, luck, while the label table lists Мудрость
#: (10) BEFORE Интеллект (11). A positional join would therefore swap the two.
CHARACTER_LABEL_KEYS = {
    'strength': 6, 'constitution': 7, 'dexterity': 8, 'perception': 9,
    'wisdom': 10, 'intelligence': 11, 'luck': 12,
    'experience': 15, 'reputation': 16,
}


def gpanel_character_labels(sdb_pak):
    """Exact Hero-sheet labels from the packaged interface table, or {}.

    Every tag resolves only when its key appears exactly once with non-empty
    text; a tag that does not resolve is ABSENT from the result, so a caller
    falls back to the tag instead of showing a plausible guess.
    """
    try:
        from sdb_text import walk_sdb_auto
        records, _key = walk_sdb_auto(
            sdb_pak.read(r'sdb\user_interface.sdb'))
    except Exception:
        return {}
    by_key = {}
    duplicated = set()
    for key, text in records:
        if key in by_key:
            duplicated.add(key)
        by_key[key] = text
    labels = {}
    for tag, key in CHARACTER_LABEL_KEYS.items():
        text = by_key.get(key)
        if key in duplicated or text is None or not text.strip():
            continue
        labels[tag] = text.strip()
    return labels


def fit_render_size(frame_size, max_display_size, render_scale=1):
    """Fit one rendered frame to a shared scale-1 reference without upscaling."""
    def valid_size(size):
        return (isinstance(size, (tuple, list)) and len(size) == 2
                and all(isinstance(value, int) and not isinstance(value, bool)
                        and value > 0 for value in size))

    if (not valid_size(frame_size) or not valid_size(max_display_size)
            or not isinstance(render_scale, int)
            or isinstance(render_scale, bool) or render_scale < 1):
        raise ValueError('frame, bounds, and render scale must be positive')
    width, height = frame_size
    max_width, max_height = max_display_size
    factor = min(1.0, max_width / (width * render_scale),
                 max_height / (height * render_scale))
    return max(1, int(width * factor)), max(1, int(height * factor))


def image_point_to_frame(image_rect, widget_x, widget_y):
    """Map a widget point to the actual image rectangle, or return None."""
    if (not isinstance(image_rect, (tuple, list)) or len(image_rect) != 4
            or any(not isinstance(value, int) or isinstance(value, bool)
                   for value in image_rect)):
        raise ValueError('image rectangle must be four integers')
    left, top, width, height = image_rect
    if width <= 0 or height <= 0:
        raise ValueError('image rectangle must have positive dimensions')
    if (not isinstance(widget_x, int) or isinstance(widget_x, bool)
            or not isinstance(widget_y, int) or isinstance(widget_y, bool)):
        raise ValueError('widget point must be two integers')
    if not (left <= widget_x < left + width
            and top <= widget_y < top + height):
        return None
    return widget_x - left, widget_y - top


def scaled_point_in_rect(rect, image_x, image_y, frame_size,
                         base_size=(1024, 768)):
    """Map a rendered-image point into the static HUD's source coordinates."""
    def valid_size(size):
        return (isinstance(size, (tuple, list)) and len(size) == 2
                and all(isinstance(value, int) and not isinstance(value, bool)
                        and value > 0 for value in size))

    if not valid_size(frame_size) or not valid_size(base_size):
        raise ValueError('frame and base sizes must be positive integer pairs')
    left, top, width, height = rect
    if width <= 0 or height <= 0:
        return False
    frame_width, frame_height = frame_size
    base_width, base_height = base_size
    x = image_x * base_width // frame_width
    y = image_y * base_height // frame_height
    return left <= x < left + width and top <= y < top + height



# Native item-icon slot unit (STRONG_INFERENCE: 932/1938 item icons are
# exactly 55x55; belt 730x66 ~ 13 slots, grid 270x320 ~ 4x5, drop 81x75
# fits one). No script declares slots; the engine sizes them from rects.
SLOT_PX = 55


def slots_of(rect, cell=SLOT_PX):
    """Slot rects tiling (left, top, width, height); partial edge cells
    are dropped, matching the engine fit (730//55=13, 270//55=4)."""
    left, top, width, height = rect
    cols, rows = width // cell, height // cell
    return [(left + c * cell, top + r * cell, cell, cell)
            for r in range(rows) for c in range(cols)]


def containers_of(objects):
    """GUI_DD_CONTAINER objects (the slot grids) in file order."""
    return [o for o in objects if o.get('OBJECT_TYPE') == 'GUI_DD_CONTAINER']


def render_panel(scripts_pak, items_pak, scr_name, icons=(), scale=1):
    """Render a script-defined panel's slot grids with icons in slots.

    Canvas 1024x768 (native gpanel coordinates top out ~920x760).
    `icons` are items.pak keys pasted left-to-right into the FIRST
    container's slots; empty slots get outlines only. Returns PIL Image.
    """
    from PIL import Image
    objs = load_ui(scripts_pak, scr_name)
    img = Image.new('RGB', (1024, 768), (8, 8, 16))
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    slots = []
    for o in containers_of(objs):
        slots.extend(slots_of(rect_of(o)))
    for (x, y, w, h) in slots:
        d.rectangle([x, y, x + w - 1, y + h - 1], outline=(210, 180, 90))
    import io
    for (x, y, w, h), key in zip(slots, icons):
        try:
            icon = Image.open(io.BytesIO(items_pak.read(key))).convert('RGB')
        except Exception:
            continue
        if icon.size != (w, h):
            continue  # only exact-unit icons sit in slots, no resampling
        img.paste(icon, (x, y))
    if scale != 1:
        img = img.resize((img.width // scale, img.height // scale),
                         Image.NEAREST)
    return img
def render_inventory_preview(scripts_pak, items_pak, scale=2):
    """Render inv_gui slots and a separate, viewer-only resource-art strip.

    The grid uses the existing 55px STRONG_INFERENCE. Sample artwork is
    placed outside every slot; neither the strip location nor its items are
    native inventory state.
    """
    import io
    from PIL import Image, ImageDraw

    if not isinstance(scale, int) or scale < 1:
        raise ValueError('scale must be a positive integer')
    img = render_panel(scripts_pak, items_pak, 'inv_gui.scr', scale=1)
    sample_keys = []
    for key in sorted(items_pak.by_name):
        if not key.lower().startswith('items\\res'):
            continue
        try:
            icon = Image.open(io.BytesIO(items_pak.read(key)))
        except Exception:
            continue
        if icon.size == (SLOT_PX, SLOT_PX):
            sample_keys.append(key)
            if len(sample_keys) == 3:
                break
    if len(sample_keys) != 3:
        raise ValueError('expected three resource-backed 55px art samples')

    draw = ImageDraw.Draw(img)
    draw.rectangle((304, 352, 552, 442), fill=(18, 18, 28),
                   outline=(210, 180, 90), width=2)
    draw.text((312, 356), 'ART SAMPLES - NOT PLAYER INVENTORY',
              fill=(255, 240, 190))
    for index, key in enumerate(sample_keys):
        icon = Image.open(io.BytesIO(items_pak.read(key))).convert('RGB')
        if icon.size != (SLOT_PX, SLOT_PX):
            raise ValueError('resource art changed size: %s %r'
                             % (key, icon.size))
        img.paste(icon, (312 + index * 63, 378))

    if scale != 1:
        img = img.resize((img.width // scale, img.height // scale),
                         Image.NEAREST)
    return img


def render_current_owner_records(base_preview, person_owner, items_pak,
                                 sdb_pak=None):
    """Append current-owner rows with separate exact art and guarded names.

    The live binding is read on every call. Name resolution is a bounded
    resource-derived PORT_ONLY join for kind/reference pairs 0x12/812 and
    0x19/1019; it does not infer native UI, slots, equipment, or actions.
    Missing name/art leaves the raw owner record visible.
    """
    import io
    from PIL import Image, ImageDraw, ImageFont

    from inventory import ScriptPersonOwnerBinding
    from item_catalog import resolve_item_display_name, resolve_item_icon

    if not isinstance(base_preview, Image.Image):
        raise TypeError('base_preview must be a PIL image')
    binding = (person_owner if isinstance(person_owner, ScriptPersonOwnerBinding)
               else None)
    records = binding.current_owner.items if binding is not None else ()
    side_width = 352
    header_height = 34
    row_height = 54
    content_rows = max(1, len(records)) if binding is not None else 1
    height = max(base_preview.height,
                 header_height + content_rows * row_height + 8)
    image = Image.new(
        'RGB', (base_preview.width + side_width, height), (12, 12, 20))
    image.paste(base_preview.convert('RGB'), (0, 0))
    draw = ImageDraw.Draw(image)
    left = base_preview.width
    try:
        name_font = ImageFont.truetype('arial.ttf', 10)
    except OSError:
        name_font = None
    draw.rectangle(
        (left + 4, 4, image.width - 5, height - 5),
        fill=(18, 18, 28), outline=(210, 180, 90), width=2)
    draw.text((left + 10, 10),
              'CALCULATED HERO OWNER / RESOURCE NAMES - PORT_ONLY',
              fill=(255, 240, 190))
    if binding is None:
        draw.text((left + 10, header_height + 6),
                  'Current-owner binding unavailable; no records shown.',
                  fill=(255, 210, 150))
        return image
    if not records:
        draw.text((left + 10, header_height + 6),
                  'No calculated current-owner records.',
                  fill=(225, 225, 235))
        return image

    for index, item in enumerate(records):
        top = header_height + index * row_height
        icon_error = None
        if items_pak is not None:
            try:
                icon = resolve_item_icon(items_pak, item.item_reference)
                art = Image.open(io.BytesIO(icon.image_bytes)).convert('RGB')
                art.thumbnail((30, 30), Image.NEAREST)
                image.paste(art, (left + 10, top + 5))
            except (KeyError, OSError, ValueError) as exc:
                icon_error = type(exc).__name__
        else:
            icon_error = 'resource pack unavailable'

        name_error = None
        try:
            if name_font is None:
                raise ValueError('Cyrillic font unavailable')
            if sdb_pak is None:
                raise ValueError('resource pack unavailable')
            display_name = resolve_item_display_name(
                sdb_pak, item.kind, item.item_reference)
            name_text = display_name.text
        except (KeyError, OSError, ValueError) as exc:
            name_error = type(exc).__name__
            name_text = 'localized display name unavailable (%s)' % name_error
        draw.text((left + 48, top + 2), name_text, font=name_font,
                  fill=(235, 235, 245))
        draw.text(
            (left + 48, top + 18),
            'kind=0x%08X reference=%d amount=%d'
            % (item.kind, item.item_reference, item.amount),
            fill=(210, 210, 220))
        if icon_error is not None:
            draw.text((left + 48, top + 35),
                      'matching art unavailable (%s)' % icon_error,
                      fill=(255, 190, 150))
    return image

def load_sef_inventory_rows(scripts_pak, scr_inv):
    """Resolve one SEF scr_inv stem to raw .inv rows; infer no fields."""
    back = chr(92)
    key = 'scripts' + back + 'inventory' + back + scr_inv + '.inv'
    if key not in scripts_pak.by_name:
        raise KeyError(key)
    from inv_reader import parse_inv
    return key, parse_inv(scripts_pak.read(key))['items']


def format_sef_inventory_rows(items):
    """Format only each resource row's raw ID and numeric tuple."""
    return ''.join('%s\t%s\n' % (item['id'], tuple(item['nums']))
                   for item in items)


def render_script_ui_preview(scripts_pak, engine_resources, script_name,
                             scale=2):
    """Render one OBJECT script's geometry and first declared resource art.

    Container borders use script rectangles without inferring slot sizes.
    Native image-state selection and transparency semantics remain UNKNOWN.
    """
    import io
    from PIL import Image, ImageDraw

    if (not isinstance(scale, int) or isinstance(scale, bool)
            or scale < 1):
        raise ValueError('scale must be a positive integer')
    objects = load_ui(scripts_pak, script_name)
    image = Image.new('RGB', (1024, 768), (8, 8, 16))
    draw = ImageDraw.Draw(image)
    for obj in containers_of(objects):
        x, y, width, height = rect_of(obj)
        if width > 0 and height > 0:
            draw.rectangle((x, y, x + width - 1, y + height - 1),
                           outline=(210, 180, 90))

    resource_names = {key.casefold(): key for key in engine_resources.by_name}
    art_fields = ('IMAGE_BASE', 'IMAGE_LIGHTED', 'IMAGE_PRESSED',
                  'IMAGE_ADDITIONAL')
    for obj in objects:
        reference = next((obj.get(field, '').strip()
                          for field in art_fields
                          if obj.get(field, '').strip()), '')
        if not reference:
            continue
        key = resource_names.get((reference + '.bmp').casefold())
        if key is None:
            raise KeyError(reference + '.bmp')
        x, y, width, height = rect_of(obj)
        art = Image.open(io.BytesIO(engine_resources.read(key))).convert('RGB')
        if art.size != (width, height):
            raise ValueError('%s geometry %r != script rect %r'
                             % (key, art.size, (width, height)))
        image.paste(art, (x, y))

    if scale != 1:
        image = image.resize((image.width // scale, image.height // scale),
                             Image.NEAREST)
    return image


def render_gpanel_static_layer(scripts_pak, engine_resources, scale=1):
    """Render bottom-band gpanel geometry/art as a transparent PORT_ONLY layer.

    Only OBJECT_VISIBLE=TRUE entries beginning at screen y=630 or lower are
    included. The first exact-size declared bitmap is an asset sample, not a
    recovered active image state. Image-state selection, dynamic slider
    values/positions, transparency/color-key rules, and native stacking remain
    UNKNOWN.
    """
    import io
    from PIL import Image, ImageDraw

    if (not isinstance(scale, int) or isinstance(scale, bool)
            or scale < 1):
        raise ValueError('scale must be a positive integer')
    objects = load_ui(scripts_pak, 'gpanel_new.scr')
    layer = Image.new('RGBA', (1024, 768), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    resource_names = {key.casefold(): key for key in engine_resources.by_name}
    art_fields = ('IMAGE_BASE', 'IMAGE_LIGHTED', 'IMAGE_PRESSED',
                  'IMAGE_ADDITIONAL')
    for obj in objects:
        if obj.get('OBJECT_VISIBLE') != 'TRUE':
            continue
        x, y, width, height = rect_of(obj)
        if y < 630 or width <= 0 or height <= 0:
            continue
        reference = next((obj.get(field, '').strip()
                          for field in art_fields
                          if obj.get(field, '').strip()), '')
        rendered = False
        if reference:
            key = resource_names.get((reference + '.bmp').casefold())
            if key is None:
                raise KeyError(reference + '.bmp')
            art = Image.open(
                io.BytesIO(engine_resources.read(key))).convert('RGBA')
            if art.size == (width, height):
                layer.paste(art, (x, y))
                rendered = True
        if not rendered:
            draw.rectangle((x, y, x + width - 1, y + height - 1),
                           outline=(210, 180, 90, 255), width=1)

    if scale != 1:
        layer = layer.resize((layer.width // scale, layer.height // scale),
                             Image.NEAREST)
    return layer


def render_trade_preview(scripts_pak, engine_resources, scale=2):
    """Render trade.scr as a static resource preview, not native trade."""
    return render_script_ui_preview(
        scripts_pak, engine_resources, 'trade.scr', scale)


def trade_preview_for_dialogue(view, scripts_pak, engine_resources, scale=2):
    """The `trade.scr` preview for a placed-dialogue view that asked for it.

    The evaluator records `RS_PassToTradePanel` as an effect; a view carrying that
    request is answered with the game's own trade resource preview, so the request
    becomes visible through an existing consumer instead of being a dropped flag.
    A view without the request returns None.
    """
    if not view or not view.get('trade_panel_requested'):
        return None
    return render_trade_preview(scripts_pak, engine_resources, scale)


def render_save_load_preview(scripts_pak, engine_resources, scale=2):
    """Render save_load_menu.scr button art; no save/load action is modeled."""
    return render_script_ui_preview(
        scripts_pak, engine_resources, 'save_load_menu.scr', scale)




def load_ui(scripts_pak, name):
    """Parse scripts\\ui\\<name>.scr from an open Pak; KeyError if absent."""
    back = chr(92)
    return parse_objects(scripts_pak.read(
        'scripts' + back + 'ui' + back + name).decode('cp1251', 'replace'))


def self_check():
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from pak_reader import Pak
    from host_data import pak_data_dir
    base = pak_data_dir()
    sp = Pak(os.path.join(base, 'scripts.pak'))
    objs = load_ui(sp, 'gpanel_new.scr')
    # 46 OBJECT_START markers; block 33 ('big hot slot') is commented out
    # with //, so 45 live objects. The reader correctly ignores comments.
    assert len(objs) == 45, ('objects', len(objs))
    b1 = [o for o in objs if o.get('OBJECT_ID') == '1'][0]
    assert rect_of(b1) == (12, 639, 63, 21), rect_of(b1)
    assert b1['OBJECT_TYPE'] == 'GUI_SIMPLE_BUTTON', b1['OBJECT_TYPE']
    assert b1['IMAGE_PRESSED'] == 'engineres\\gpanel\\but1', b1['IMAGE_PRESSED']
    assert b1['PLAY_ON_CLICK'] == 'sounds\\ui\\panel\\inventory', b1.get('PLAY_ON_CLICK')
    journal = gpanel_journal_control(sp)
    assert journal is not None, 'runtime-confirmed Journal object drifted'
    assert rect_of(journal) == (869, 637, 66, 23), rect_of(journal)
    assert journal['PLAY_ON_CLICK'] == 'sounds\\ui\\panel\\journal'
    # every object has a type and numeric geometry
    for o in objs:
        assert o.get('OBJECT_TYPE'), ('missing type', o.get('OBJECT_ID'))
        rect_of(o)
    # 23 ui scripts, but two grammars: OBJECT_START blocks (panels) vs
    # lowercase object:{...} animation stingers (main_menu_obj). This
    # reader covers the OBJECT grammar; every OBJECT script parses.
    n = 0
    for k in sp.by_name:
        if k.startswith('scripts\\ui') and 'OBJECT_START' in sp.read(k).decode('cp1251', 'replace'):
            assert parse_objects(sp.read(k).decode('cp1251', 'replace')), k
            n += 1
    assert n >= 20, ('ui OBJECT scripts', n)
    # slot layout from native rects: belt 13x1, grid 4x5, drop 1x1
    belts = slots_of((138, 696, 730, 66))
    assert len(belts) == 13, ('belt slots', len(belts))
    assert belts[0][:2] == (138, 696) and belts[-1][:2] == (138 + 12 * 55, 696)
    grids = slots_of((8, 296, 270, 320))
    assert len(grids) == 20, ('grid slots', len(grids))
    assert len(slots_of((19, 690, 81, 75))) == 1, 'drop is one slot'
    assert SLOT_PX == 55
    inv = load_ui(sp, 'inv_gui.scr')
    total = sum(len(slots_of(rect_of(o))) for o in containers_of(inv))
    assert total > 30, ('inv slots', total)
    print('ui_panel self_check OK: 45 gpanel objects, %d ui OBJECT scripts' % n)


if __name__ == '__main__':
    self_check()
