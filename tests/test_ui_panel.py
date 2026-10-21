"""replay/ui_panel.self_check() promoted to a regression.

The OBJECT-script reader is the native contract behind every port panel:
gpanel_new.scr holds 45 live objects (46 markers minus commented block 33),
button 1 sits at (12,639,63,21) with its art and click sound, and 22 of 23
ui scripts use the OBJECT grammar (main_menu_obj is a distinct lowercase
stinger grammar, out of scope). These facts must stay pinned: a regex that
stops stripping // comments resurrects block 33, and a grammar drift that
silently drops scripts shrinks coverage with a green run.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.normpath(os.path.join(HERE, '..', '.tmp'))
os.makedirs(TMP, exist_ok=True)
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from pak_reader import Pak  # noqa: E402
from ui_panel import load_ui, parse_objects, rect_of  # noqa: E402

_ROOT = os.path.dirname(HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from automation.host_paths import resolve_host_path
BASE = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))


def scripts_pak():
    return Pak(os.path.join(BASE, 'scripts.pak'))


class TestUiPanel(unittest.TestCase):

    def test_gpanel_object_count_pins_live_blocks(self):
        """45 live objects: 46 markers minus commented block 33."""
        objs = load_ui(scripts_pak(), 'gpanel_new.scr')
        self.assertEqual(len(objs), 45)

    def test_button_1_geometry_art_and_sound(self):
        b1 = [o for o in load_ui(scripts_pak(), 'gpanel_new.scr')
              if o.get('OBJECT_ID') == '1'][0]
        self.assertEqual(rect_of(b1), (12, 639, 63, 21))
        self.assertEqual(b1['OBJECT_TYPE'], 'GUI_SIMPLE_BUTTON')
        self.assertEqual(b1['IMAGE_PRESSED'], 'engineres\\gpanel\\but1')
        self.assertEqual(b1['PLAY_ON_CLICK'], 'sounds\\ui\\panel\\inventory')

    def test_commented_block_33_stays_dead(self):
        """A regex that stops stripping // resurrects block 33 -> 46."""
        objs = load_ui(scripts_pak(), 'gpanel_new.scr')
        ids = [o.get('OBJECT_ID') for o in objs]
        self.assertNotIn('33', ids)

    def test_every_live_object_typed_with_numeric_geometry(self):
        for o in load_ui(scripts_pak(), 'gpanel_new.scr'):
            self.assertTrue(o.get('OBJECT_TYPE'), o.get('OBJECT_ID'))
            rect_of(o)

    def test_all_object_grammar_scripts_parse(self):
        """22 scripts carry OBJECT_START; each must yield >=1 object."""
        sp = scripts_pak()
        names = [k for k in sp.by_name
                 if k.startswith('scripts\\ui')
                 and 'OBJECT_START' in sp.read(k).decode('cp1251', 'replace')]
        self.assertGreaterEqual(len(names), 20)
        for k in names:
            short = k.split('\\')[-1]
            self.assertTrue(load_ui(sp, short), k)

    def test_stinger_grammar_is_out_of_scope(self):
        """main_menu_obj.scr uses lowercase object:{} - must NOT parse."""
        sp = scripts_pak()
        self.assertEqual(
            parse_objects(sp.read('scripts\\ui\\main_menu_obj.scr').decode(
                'cp1251', 'replace')), [])

    def test_trade_panel_shape_and_art(self):
        """trade.scr: 64 objects (43 buttons, 14 checks, 7 containers);
        all 49 art refs resolve into engineres.pak."""
        import collections
        sp = scripts_pak()
        objs = load_ui(sp, 'trade.scr')
        self.assertEqual(len(objs), 64)
        self.assertEqual(collections.Counter(
            o.get('OBJECT_TYPE') for o in objs),
            {'GUI_SIMPLE_BUTTON': 43, 'GUI_CHECK_BUTTON': 14,
             'GUI_DD_CONTAINER': 7})
        base = BASE
        from pak_reader import Pak as _Pak
        ep = _Pak(os.path.join(base, 'engineres.pak'))
        low = {k.lower() for k in ep.by_name}
        imgs = {v.strip() for o in objs
                for k in ('IMAGE_BASE', 'IMAGE_LIGHTED', 'IMAGE_PRESSED',
                          'IMAGE_ADDITIONAL')
                for v in [(o.get(k) or '')] if v.strip()}
        self.assertEqual(len(imgs), 49)
        missing = [v for v in imgs
                   if v.lower() not in low
                   and (v + '.csx').lower() not in low
                   and (v + '.bmp').lower() not in low]
        self.assertEqual(missing, [])

    def test_trade_service_buttons_join_flags_and_bytes(self):
        """The 5 trade_panel flags each own one button (IDs 43-47) with one
        click sound, and every sound resolves to bytes. exchange~=change
        is the join's only naming edge (flag `change`, sound `exchange`)."""
        from sound_map import resolve as _resolve
        sp = scripts_pak()
        objs = {o.get('OBJECT_ID'): o for o in load_ui(sp, 'trade.scr')}
        expect = {'43': ('repair', 'repair'),
                  '44': ('exchange', 'change'),
                  '45': ('identifying', 'identification'),
                  '46': ('charging', 'charging'),
                  '47': ('rem_curse', 'take_off_curse')}
        base = BASE
        from pak_reader import Pak as _Pak
        sop = _Pak(os.path.join(base, 'sounds.pak'))
        for bid, (sound, flag) in expect.items():
            o = objs[bid]
            self.assertEqual(o.get('OBJECT_TYPE'), 'GUI_SIMPLE_BUTTON')
            self.assertEqual(o.get('PLAY_ON_CLICK'),
                             'sounds\\ui\\trade\\' + sound)
            self.assertTrue(len(_resolve(
                sop, 'sounds\\ui\\trade\\' + sound)) > 0)
        # The flag side is the person grammar, not a copy of this table.
        from person_script import _TRADE_KEYS
        self.assertEqual({f for _, f in expect.values()}, set(_TRADE_KEYS))

    def test_render_panel_slots_and_icons(self):
        """Native-rect slot grids render; icons land in slots 1:1.

        A/B on inv_gui: 3 real 55x55 icons change ~9k px; a bogus key
        changes nothing (negative control: no resampling, no crash).
        """
        from ui_panel import render_panel, slots_of, rect_of, containers_of, load_ui
        from pak_reader import Pak
        base = BASE
        sp = Pak(os.path.join(base, 'scripts.pak'))
        ip = Pak(os.path.join(base, 'items.pak'))
        import struct
        icons = []
        for k in sorted(ip.by_name):
            if not k.startswith('items\\res'):
                continue
            raw = ip.read(k)
            if raw[:2] == b'BM' and struct.unpack_from('<ii', raw, 18) == (55, 55):
                icons.append(k)
                if len(icons) == 3:
                    break
        self.assertEqual(len(icons), 3)
        full = render_panel(sp, ip, 'inv_gui.scr', icons=icons)
        bare = render_panel(sp, ip, 'inv_gui.scr')
        bogus = render_panel(sp, ip, 'inv_gui.scr', icons=('nope.bmp',))
        import numpy as np
        a = np.array(full.convert('RGB'), dtype=int)
        b = np.array(bare.convert('RGB'), dtype=int)
        c = np.array(bogus.convert('RGB'), dtype=int)
        self.assertGreater((abs(a - b).sum(axis=2) > 30).sum(), 1000)
        self.assertEqual((abs(c - b).sum(axis=2) > 30).sum(), 0)


    def test_trade_preview_pastes_script_art_at_its_native_rect(self):
        import io
        from PIL import Image
        from pak_reader import Pak
        from ui_panel import load_ui, rect_of, render_trade_preview

        scripts = scripts_pak()
        resources = Pak(os.path.join(BASE, 'engineres.pak'))
        preview = render_trade_preview(scripts, resources, scale=1)
        self.assertEqual(preview.size, (1024, 768))
        obj = next(o for o in load_ui(scripts, 'trade.scr')
                   if o.get('OBJECT_ID') == '3')
        rect = rect_of(obj)
        expected = Image.open(io.BytesIO(
            resources.read('engineres\\trade\\inv_left.bmp'))).convert('RGB')
        self.assertEqual(
            preview.crop((rect[0], rect[1], rect[0] + rect[2],
                          rect[1] + rect[3])).tobytes(),
            expected.tobytes())

    def test_trade_preview_joins_l62_sef_resource_and_keeps_raw_rows(self):
        from pak_reader import Pak
        from sef_text import level_inhabitants
        from ui_panel import (format_sef_inventory_rows,
                             load_sef_inventory_rows)

        scripts = scripts_pak()
        levels = Pak(os.path.join(BASE, 'levels.pak'))
        person = next(p for p in level_inhabitants(levels, 'l6_2')
                      if p[7])
        key, rows = load_sef_inventory_rows(scripts, person[7])
        self.assertEqual(
            key, 'scripts\\inventory\\inv020_caster_trader.inv')
        self.assertEqual(len(rows), 205)
        visible_rows = format_sef_inventory_rows(rows).splitlines()
        self.assertEqual(len(visible_rows), len(rows))
        self.assertEqual(
            visible_rows[0], 'MON_1_0_1\t(1, 10, 100, 500, 1000)')
        self.assertEqual(
            visible_rows[-1], 'SCR_6_0_15\t(30, 100, 50, 1, 10)')

    def test_save_load_preview_pastes_close_art_at_native_rect(self):
        import io
        from PIL import Image
        from pak_reader import Pak
        from ui_panel import load_ui, rect_of, render_save_load_preview

        scripts = scripts_pak()
        resources = Pak(os.path.join(BASE, 'engineres.pak'))
        preview = render_save_load_preview(scripts, resources, scale=1)
        self.assertEqual(preview.size, (1024, 768))
        obj = next(o for o in load_ui(scripts, 'save_load_menu.scr')
                   if o.get('OBJECT_ID') == '1')
        rect = rect_of(obj)
        expected = Image.open(io.BytesIO(resources.read(
            'engineres\\interface\\save_load_menu\\close_up.bmp'))).convert(
                'RGB')
        self.assertEqual(
            preview.crop((rect[0], rect[1], rect[0] + rect[2],
                          rect[1] + rect[3])).tobytes(),
            expected.tobytes())

    def test_gpanel_static_layer_uses_declared_art_and_skips_dynamic_state(self):
        """The PORT_ONLY HUD uses script geometry without assigning slider values."""
        import io
        from PIL import Image
        from pak_reader import Pak
        from ui_panel import (load_ui, rect_of,
                              render_gpanel_static_layer)

        scripts = scripts_pak()
        resources = Pak(os.path.join(BASE, 'engineres.pak'))
        layer = render_gpanel_static_layer(scripts, resources)
        self.assertEqual(layer.size, (1024, 768))
        self.assertEqual(layer.mode, 'RGBA')

        button = next(o for o in load_ui(scripts, 'gpanel_new.scr')
                      if o.get('OBJECT_ID') == '1')
        x, y, width, height = rect_of(button)
        expected = Image.open(io.BytesIO(resources.read(
            'engineres\\gpanel\\but1.bmp'))).convert('RGBA')
        self.assertEqual(
            layer.crop((x, y, x + width, y + height)).tobytes(),
            expected.tobytes())

        # Invisible status-bar controls are omitted, not assigned a display state.
        hidden = (804, 531)
        self.assertEqual(layer.getpixel(hidden)[3], 0)

        # The dynamic slider above the HUD band is omitted entirely; no knob or
        # value is guessed from the mismatched image/track dimensions.
        self.assertEqual(layer.getpixel((745, 546))[3], 0)
        self.assertEqual(layer.getpixel((755, 616))[3], 0)

        # A visible image-less HUD control contributes only its declared rect.
        self.assertEqual(layer.getpixel((17, 674)), (210, 180, 90, 255))
        self.assertEqual(layer.getpixel((45, 700))[3], 0)

    def test_inventory_preview_keeps_art_samples_out_of_slots(self):
        from PIL import ImageChops, ImageStat
        from pak_reader import Pak
        from ui_panel import (containers_of, load_ui, rect_of,
                              render_inventory_preview, render_panel,
                              slots_of)

        sp = Pak(os.path.join(BASE, 'scripts.pak'))
        ip = Pak(os.path.join(BASE, 'items.pak'))
        bare = render_panel(sp, ip, 'inv_gui.scr')
        preview = render_inventory_preview(sp, ip, scale=1)
        self.assertEqual(preview.size, (1024, 768))

        sample_box = (312, 378, 501, 433)
        sample_diff = ImageChops.difference(
            preview.crop(sample_box), bare.crop(sample_box))
        self.assertGreater(ImageStat.Stat(sample_diff.convert('L')).sum[0],
                           10000)

        for obj in containers_of(load_ui(sp, 'inv_gui.scr')):
            for x, y, width, height in slots_of(rect_of(obj)):
                self.assertEqual(
                    preview.getpixel((x + width // 2, y + height // 2)),
                    (8, 8, 16))
                self.assertFalse(
                    x < sample_box[2] and x + width > sample_box[0]
                    and y < sample_box[3] and y + height > sample_box[1])


    def test_current_owner_records_refresh_and_use_exact_template_art(self):
        import io

        from PIL import Image, ImageChops
        from inventory import (CurrentInventory, CurrentItem,
                               bind_fresh_hero_current_owner)
        from item_catalog import resolve_item_icon
        from ui_panel import render_current_owner_records

        items = Pak(os.path.join(BASE, 'items.pak'))
        base = Image.new('RGB', (80, 60), (3, 4, 5))
        empty_inventory = CurrentInventory((), 0, 0x12345678)
        empty_binding = bind_fresh_hero_current_owner(empty_inventory)
        empty_view = render_current_owner_records(base, empty_binding, items)

        granted_inventory = CurrentInventory((
            CurrentItem(0x19, 1019, 1, 0x28, 1),
        ), 0, 0x12345678)
        granted_binding = bind_fresh_hero_current_owner(granted_inventory)
        granted_view = render_current_owner_records(
            base, granted_binding, items)

        self.assertEqual(empty_binding.current_owner, empty_inventory)
        self.assertEqual(granted_binding.current_owner, granted_inventory)
        icon = resolve_item_icon(items, 1019)
        expected = Image.open(io.BytesIO(icon.image_bytes)).convert('RGB')
        expected.thumbnail((30, 30), Image.NEAREST)
        self.assertIsNone(
            ImageChops.difference(
                granted_view.crop((90, 39, 120, 69)), expected).getbbox())
        self.assertIsNotNone(
            ImageChops.difference(empty_view, granted_view).getbbox())
        invalidated_view = render_current_owner_records(base, None, items)
        self.assertIsNotNone(
            ImageChops.difference(granted_view, invalidated_view).getbbox())
        self.assertNotEqual(
            invalidated_view.crop((90, 39, 120, 69)), expected)

        unsupported_inventory = CurrentInventory((
            CurrentItem(0x19, 0xffffffff, 2, 0, 1),
        ), 0, 0x12345678)
        unsupported_view = render_current_owner_records(
            base, bind_fresh_hero_current_owner(unsupported_inventory), items)
        self.assertEqual(
            unsupported_view.crop((90, 39, 120, 69)).getcolors(maxcolors=901),
            [(900, (18, 18, 28))])
        row_text = unsupported_view.crop((128, 37, 400, 74))
        row_background = Image.new('RGB', row_text.size, (18, 18, 28))
        self.assertIsNotNone(
            ImageChops.difference(row_text, row_background).getbbox())


    def test_live_owner_names_use_exact_keyed_resource_and_fail_closed(self):
        import struct

        from PIL import Image, ImageDraw, ImageChops, ImageFont
        from inventory import (CurrentInventory, CurrentItem,
                               bind_fresh_hero_current_owner)
        from item_catalog import (
            ItemTemplateError, resolve_item_display_name,
        )
        from ui_panel import render_current_owner_records

        items = Pak(os.path.join(BASE, 'items.pak'))
        sdb = Pak(os.path.join(BASE, 'sdb.pak'))
        names = (
            resolve_item_display_name(sdb, 0x12, 812),
            resolve_item_display_name(sdb, 0x19, 1019),
        )
        self.assertEqual(
            [(name.template_id, name.record_key, name.source_record,
              name.raw_cp1251, name.text, name.evidence_level)
             for name in names],
            [(812, 812, r'sdb\items\lit_names.sdb',
              bytes.fromhex('6e4f47564942'), 'Деньги',
              'STRONG_INFERENCE; native lookup unproven'),
             (1019, 1019, r'sdb\items\lit_names.sdb',
              bytes.fromhex('6b5a4a5b414f588a6a414e4a474a'),
              'Браслет Алдана',
              'STRONG_INFERENCE; native lookup unproven')])

        owner = CurrentInventory((
            CurrentItem(0x12, 812, 1000, 0, 1),
            CurrentItem(0x19, 1019, 1, 0x28, 1),
        ), 0, 0x12345678)
        binding = bind_fresh_hero_current_owner(owner)
        base = Image.new('RGB', (80, 60), (3, 4, 5))
        rendered = render_current_owner_records(base, binding, items, sdb)
        draw = ImageDraw.Draw
        for index, (name, item) in enumerate(zip(names, owner.items)):
            top = 34 + index * 54
            name_crop = rendered.crop((128, top + 2, 408, top + 15))
            expected_name = Image.new('RGB', (280, 13), (18, 18, 28))
            draw(expected_name).text(
                (0, 0), name.text, font=ImageFont.truetype('arial.ttf', 10),
                fill=(235, 235, 245))
            self.assertIsNone(
                ImageChops.difference(name_crop, expected_name).getbbox())

            detail = 'kind=0x%08X reference=%d amount=%d' % (
                item.kind, item.item_reference, item.amount)
            detail_crop = rendered.crop((128, top + 18, 408, top + 32))
            expected_detail = Image.new('RGB', (280, 14), (18, 18, 28))
            draw(expected_detail).text(
                (0, 0), detail, fill=(210, 210, 220))
            self.assertIsNone(
                ImageChops.difference(
                    detail_crop, expected_detail).getbbox())

        invalidated = render_current_owner_records(base, None, items, sdb)
        self.assertIsNotNone(
            ImageChops.difference(rendered, invalidated).getbbox())
        with self.assertRaises(ItemTemplateError):
            resolve_item_display_name(sdb, 0x19, 812)

        class CorruptSdb:
            def read(self, member):
                self.asserted_member = member
                bad_text = b'wrong'
                return b'SDB ' + struct.pack('<II', 812, len(bad_text)) + bad_text

        corrupt = CorruptSdb()
        with self.assertRaises(ItemTemplateError):
            resolve_item_display_name(corrupt, 0x12, 812)
        self.assertEqual(corrupt.asserted_member, r'sdb\items\lit_names.sdb')

        wrong_kind_owner = CurrentInventory((
            CurrentItem(0x19, 812, 1000, 0, 1),
        ), 0, 0x12345678)
        wrong_kind_view = render_current_owner_records(
            base, bind_fresh_hero_current_owner(wrong_kind_owner), items, sdb)
        self.assertIsNotNone(
            ImageChops.difference(rendered.crop((128, 36, 408, 49)),
                                  wrong_kind_view.crop((128, 36, 408, 49)))
            .getbbox())


    def test_item1019_description_is_exact_packaged_detail_with_fail_closed_controls(self):
        import hashlib
        import struct

        from item_catalog import (
            ItemTemplateError, resolve_item_inspection_detail,
        )

        sdb = Pak(os.path.join(BASE, 'sdb.pak'))
        detail = resolve_item_inspection_detail(sdb, 0x19, 1019)
        expected = (
            'Когда-то в древности, златогорские торговцы использовали '
            'специальные магические браслеты, позволяющие им '
            'беспрепятственно проходить через ворота, ведущие в Марвию. '
            'Этот браслет сначала принадлежал купцу по имени Алдан, а '
            'потом достался Великим Героям.')
        self.assertEqual(detail.name.text, 'Браслет Алдана')
        self.assertEqual(detail.source_record, r'sdb\items\descriptions.sdb')
        self.assertEqual(detail.record_key, 1019)
        self.assertEqual(detail.description, expected)
        self.assertEqual(
            hashlib.sha256(detail.raw_cp1251).hexdigest(),
            '391d1b900c9b2d9997c934851cb37626'
            'dff448a1fbeff1669c32723c605ed94a')
        self.assertIn('matches one PROVEN_RUNTIME native hover',
                      detail.evidence_level)
        self.assertFalse(hasattr(detail, 'weight'))
        self.assertFalse(hasattr(detail, 'rarity'))

        with self.assertRaises(ItemTemplateError):
            resolve_item_inspection_detail(sdb, 0x12, 812)
        with self.assertRaises(ItemTemplateError):
            resolve_item_inspection_detail(sdb, 0x19, 812)

        class MutatedDescriptionSdb:
            def read(self, member):
                payload = sdb.read(member)
                if member != r'sdb\items\descriptions.sdb':
                    return payload
                changed = bytearray(payload)
                offset = 4 if changed[:4] == b'SDB ' else 0
                while offset < len(changed):
                    key, size = struct.unpack_from('<II', changed, offset)
                    start = offset + 8
                    if key == 1019:
                        changed[start + size - 1] ^= 1
                        return bytes(changed)
                    offset = start + size
                raise AssertionError('description key 1019 is absent')

        with self.assertRaisesRegex(ItemTemplateError, 'raw record'):
            resolve_item_inspection_detail(MutatedDescriptionSdb(), 0x19, 1019)

    def test_the_carried_weight_sums_the_current_owner_records(self):
        from inventory import (apply_person_item_commands,
                               bind_fresh_hero_current_owner, carried_weight,
                               initialize_fresh_hero_inventory,
                               technical_item_references)

        items = Pak(os.path.join(BASE, 'items.pak'))
        sdb = Pak(os.path.join(BASE, 'sdb.pak'))
        scripts = scripts_pak()

        owner = initialize_fresh_hero_inventory(
            scripts, sdb, items, world_level=0, rng_seed=0)
        binding = bind_fresh_hero_current_owner(owner)
        # The fresh owner carries the money only, and the money has no
        # weight, so nothing is carried.
        self.assertEqual(carried_weight(binding.current_owner, items), 0)

        references = technical_item_references(
            sdb.read(r'sdb\items\tech_names.sdb'))
        granted_name = next(name for name, template in references.items()
                            if template == 1019)
        granted = apply_person_item_commands(
            binding,
            ({'command_id': 0x05000004, 'person': 'Hero', 'amount': 1,
              'reference': granted_name},),
            sdb, items)
        # The granted bracelet is one native unit (0.1 kg) and it is
        # counted once, not multiplied by the stack amount.
        self.assertEqual(carried_weight(granted.current_owner, items), 1)
        # An invalidated owner carries nothing.
        self.assertEqual(carried_weight(None, items), 0)

    def test_the_carried_weight_multiplies_the_weight_by_the_amount(self):
        # The native's own accessor (the client actor proxy's vtable slot
        # +0x3C, FUN_120B096C) accumulates the item's packaged weight TIMES
        # the item's amount for every carried record.
        from inventory import CurrentInventory, CurrentItem, carried_weight

        items = Pak(os.path.join(BASE, 'items.pak'))
        one = CurrentInventory((CurrentItem(0x19, 1019, 1, 0x28, 1),), 0, 0)
        stack = CurrentInventory((CurrentItem(0x19, 1019, 3, 0x28, 1),), 0, 0)
        self.assertEqual(carried_weight(one, items), 1)
        self.assertEqual(carried_weight(stack, items), 3)

    def test_the_hero_sheet_reads_the_packaged_hero_script(self):
        # The native client reads scripts\hero.scr and takes the "Default"
        # block: strength 5, constitution 5, dexterity 5, perception 5,
        # intelligence 5, wisdom 5, luck 5, reputation 0, experience 0.
        from hero_attributes import read_hero_attributes

        values = read_hero_attributes(scripts_pak())
        self.assertEqual(values['block'], 'Default')
        self.assertEqual(values['script'], r'scripts\hero.scr')
        self.assertEqual(values['strength'], 5)
        self.assertEqual(values['constitution'], 5)
        self.assertEqual(values['dexterity'], 5)
        self.assertEqual(values['perception'], 5)
        self.assertEqual(values['intelligence'], 5)
        self.assertEqual(values['wisdom'], 5)
        self.assertEqual(values['luck'], 5)
        self.assertEqual(values['reputation'], 0)
        self.assertEqual(values['experience'], 0)

    def test_the_hero_sheet_is_admitted_for_the_hero_owner_only(self):
        # A foreign owner is refused, not given the Hero's values.
        from hero_attributes import sheet_for_owner

        values, reason = sheet_for_owner(scripts_pak(), 'Hero')
        self.assertIsNotNone(values)
        self.assertIsNone(reason)
        values, reason = sheet_for_owner(scripts_pak(), 'L1_3.P1_Kotar')
        self.assertIsNone(values)
        self.assertIn('not the native Hero name', reason)

    def test_the_hero_sheet_fails_closed_on_a_missing_source(self):
        # A missing packaged source is refused: no plausible default.
        from hero_attributes import HeroAttributesError, read_hero_attributes

        class _NoScriptPak:
            by_name = {}

            def read(self, name):
                raise KeyError(name)

        with self.assertRaises(HeroAttributesError):
            read_hero_attributes(_NoScriptPak())

    def test_the_hero_sheet_never_produces_a_capacity(self):
        # The sheet publishes the native's own attribute values only. The
        # maximum carry needs the effective values, the derived base and the
        # modifier rows, which are not recovered, so no denominator is
        # modelled here.
        from hero_attributes import read_hero_attributes

        values = read_hero_attributes(scripts_pak())
        for key in values:
            self.assertNotIn('maximum', key.casefold())
            self.assertNotIn('capacity', key.casefold())
        self.assertNotIn('maximum', str(values).casefold())

    def test_the_carried_weight_fails_closed_on_a_failed_weight_source(self):
        # A missing or corrupt per-item weight source makes the WHOLE total
        # unknown: the aggregate must not return a partial total that could
        # pass for a complete one.
        from inventory import (CurrentInventory, CurrentItem, carried_weight)

        items = Pak(os.path.join(BASE, 'items.pak'))
        owner = CurrentInventory(
            (CurrentItem(0x19, 1019, 1, 0x28, 1),
             CurrentItem(0x19, 0x7FFFFFF, 1, 0x28, 1)),
            0, 0)
        with self.assertRaises(KeyError):
            carried_weight(owner, items)

    def test_item1019_weight_is_the_packaged_stat_tail_value(self):
        import struct

        from item_catalog import (
            ItemTemplateError, parse_tag4_item_record, resolve_item_weight,
            resolve_item_weight_line,
        )

        items = Pak(os.path.join(BASE, 'items.pak'))
        sdb = Pak(os.path.join(BASE, 'sdb.pak'))

        weight = resolve_item_weight(items, 1019)
        self.assertEqual(weight.source_record, r'items\data\1019.itm')
        self.assertEqual(weight.raw_units, 1)
        self.assertEqual(weight.unit, '0.1 kg')
        self.assertEqual(weight.kilograms, 0.1)
        self.assertEqual(resolve_item_weight_line(sdb, weight), 'Вес: 0.1 кг')
        self.assertIn("native 0.1 kg unit", weight.evidence_level)

        # The money is the informative control: its packaged weight is zero
        # units, so it has no weight line and never borrows the bracelet's.
        money = resolve_item_weight(items, 812)
        self.assertEqual(money.source_record, r'items\data\812.itm')
        self.assertEqual(money.raw_units, 0)
        self.assertEqual(money.kilograms, 0.0)

        # A wrong weight source must make the observing value check fail: the
        # supported member is pinned by its exact bytes, so a corrupted stat
        # tail leaves the weight UNSUPPORTED instead of rendering a different
        # number.
        record = items.read(r'items\data\1019.itm')
        parsed = parse_tag4_item_record(record)
        weight_offset = parsed['tail_offset'] + 12

        class MutatedItemsPak:
            def __init__(self, pak):
                self._pak = pak
                self.by_name = pak.by_name

            def read(self, member):
                payload = self._pak.read(member)
                if member != r'items\data\1019.itm':
                    return payload
                changed = bytearray(payload)
                struct.pack_into('<I', changed, weight_offset, 21)
                return bytes(changed)

        with self.assertRaisesRegex(ItemTemplateError, 'raw record'):
            resolve_item_weight(MutatedItemsPak(items), 1019)

        # A missing pak is unsupported, not an uncaught error.
        with self.assertRaises(ItemTemplateError):
            resolve_item_weight(None, 1019)

        # Restored production input passes the same observing check again.
        self.assertEqual(
            resolve_item_weight_line(sdb, resolve_item_weight(items, 1019)),
            'Вес: 0.1 кг')

        with self.assertRaises(ItemTemplateError):
            resolve_item_weight_line(None, weight)
        with self.assertRaises(ItemTemplateError):
            resolve_item_weight_line(sdb, 'not a weight')

if __name__ == '__main__':
    unittest.main()
