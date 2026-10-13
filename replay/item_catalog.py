"""Data-driven item-template icon lookup for supported ``items.pak`` records.

The native Server resolver maps item key ``QST_1_0_51`` to template ID 1019.
The matching ``items\\data\\1019.itm`` record carries the resource path for
its inventory icon. This module resolves that real record-to-art join; it
neither grants ownership nor models slot placement, stacking, or native UI
sizing. Only the recovered tag-4 record shape is accepted; trailing item
fields remain opaque.
"""
from dataclasses import dataclass
import hashlib
import struct


class ItemTemplateError(ValueError):
    """The requested item template is malformed or outside the recovered slice."""


@dataclass(frozen=True)
class ItemIcon:
    template_id: int
    source_record: str
    tag: int
    unresolved_header: tuple
    puppet_path: str
    icon_path: str
    resource_member: str
    image_bytes: bytes

    @property
    def image_sha256(self):
        return hashlib.sha256(self.image_bytes).hexdigest()


def parse_tag4_item_record(data):
    """Parse the recovered tag-4 prefix and both length-prefixed CP1251 paths.

    Header dwords at offsets 8, 12 and 16 and all remaining bytes after the
    paths are returned without assigning semantics. Length fields count raw
    path bytes, not decoded characters.
    """
    data = bytes(data)
    if len(data) < 24:
        raise ItemTemplateError('truncated tag-4 item header')
    tag, template_id, h0, h1, h2 = struct.unpack_from('<IIIII', data)
    if tag != 4:
        raise ItemTemplateError('unsupported item record tag %d' % tag)
    offset = 20

    def read_path(label):
        nonlocal offset
        if len(data) - offset < 4:
            raise ItemTemplateError('truncated %s length field' % label)
        size, = struct.unpack_from('<I', data, offset)
        offset += 4
        if size > len(data) - offset:
            raise ItemTemplateError('truncated %s payload' % label)
        raw = data[offset:offset + size]
        offset += size
        try:
            return raw.decode('cp1251')
        except UnicodeDecodeError as exc:
            raise ItemTemplateError('invalid CP1251 %s' % label) from exc

    puppet_path = read_path('puppet path')
    icon_path = read_path('inventory icon path')
    return {
        'tag': tag,
        'template_id': template_id,
        'unresolved_header': (h0, h1, h2),
        'puppet_path': puppet_path,
        'icon_path': icon_path,
        'opaque_tail': data[offset:],
        'tail_offset': offset,
    }


def _resource_member(icon_path):
    normalized = icon_path.replace('/', '\\')
    parts = normalized.split('\\')
    if (not normalized or normalized.startswith('\\') or ':' in normalized
            or any(part in ('', '.', '..') for part in parts)):
        raise ItemTemplateError('unsafe or empty inventory icon path')
    return 'items\\res\\' + normalized.lower()


def resolve_item_icon(items_pak, template_id):
    """Resolve an actual template record to its existing ``items.pak`` image.

    The ID is data, not evidence that the player owns an instance. Callers
    must gate any inventory presentation on a recovered ownership/object
    state; native slot placement is intentionally not done here.
    """
    if (not isinstance(template_id, int) or isinstance(template_id, bool)
            or template_id < 0 or template_id > 0xffffffff):
        raise ValueError('template_id must be an unsigned 32-bit integer')
    source = 'items\\data\\%d.itm' % template_id
    if source not in items_pak.by_name:
        raise KeyError(source)
    parsed = parse_tag4_item_record(items_pak.read(source))
    if parsed['template_id'] != template_id:
        raise ItemTemplateError('%s embeds template ID %d, requested %d'
                                % (source, parsed['template_id'], template_id))
    member = _resource_member(parsed['icon_path'])
    if member not in items_pak.by_name:
        raise KeyError(member)
    return ItemIcon(
        template_id=template_id,
        source_record=source,
        tag=parsed['tag'],
        unresolved_header=parsed['unresolved_header'],
        puppet_path=parsed['puppet_path'],
        icon_path=parsed['icon_path'],
        resource_member=member,
        image_bytes=items_pak.read(member),
    )


def _self_check():
    import io
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from host_data import pak_data_dir
    from pak_reader import Pak
    from PIL import Image

    items = Pak(os.path.join(pak_data_dir(), 'items.pak'))
    icon = resolve_item_icon(items, 1019)
    assert icon.source_record == 'items\\data\\1019.itm'
    assert icon.template_id == 1019 and icon.tag == 4
    assert icon.unresolved_header == (25, 40, 1)
    assert icon.puppet_path == ''
    assert icon.icon_path == 'T_QUEST_ITEM\\QST_1_0_51.bmp'
    assert icon.resource_member == 'items\\res\\t_quest_item\\qst_1_0_51.bmp'
    assert len(icon.image_bytes) == 2012
    assert icon.image_sha256 == '726e7f5e77f3b83f2c3fabd038e8075bfa24a5b43c4d9151462442dd64ef76ce'
    image = Image.open(io.BytesIO(icon.image_bytes))
    assert image.size == (30, 30) and image.mode == 'P'

    record = items.read(icon.source_record)
    for cut in (0, 3, 20, 23, 24, 27, 54):
        try:
            parse_tag4_item_record(record[:cut])
            raise AssertionError('truncated item prefix accepted at %d' % cut)
        except ItemTemplateError:
            pass
    bad_tag = bytearray(record)
    struct.pack_into('<I', bad_tag, 0, 5)
    try:
        parse_tag4_item_record(bad_tag)
        raise AssertionError('unsupported record tag accepted')
    except ItemTemplateError:
        pass
    bad_length = bytearray(record)
    struct.pack_into('<I', bad_length, 24, 0xffffffff)
    try:
        parse_tag4_item_record(bad_length)
        raise AssertionError('truncated icon path accepted')
    except ItemTemplateError:
        pass
    try:
        resolve_item_icon(items, True)
        raise AssertionError('boolean template ID accepted')
    except ValueError:
        pass
    print('item_catalog self-check passed: native key/template/icon join for '
          'ID 1019; resolver does not model ownership or native slot layout')


if __name__ == '__main__':
    _self_check()
