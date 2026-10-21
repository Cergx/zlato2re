"""Native-backed first fill of the fresh Hero current owner.

This calculates the selected path from resources, world scalar and RNG seed.
The viewer's seed is PORT_ONLY; native startup RNG provenance, random quantity
ranges, regeneration, item modifiers, quests and persistence remain unresolved.
"""
from dataclasses import dataclass
import struct

from inv_reader import HEADER_RE, ITEM_RE, parse_inv
from item_catalog import parse_tag4_item_record

_RAND_SCALE = struct.unpack('<f', bytes.fromhex('00010038'))[0]


class UnsupportedInventory(ValueError):
    pass


@dataclass(frozen=True)
class CurrentItem:
    kind: int
    item_reference: int
    amount: int
    raw_flags: int
    stack_limit: int


@dataclass(frozen=True)
class CurrentInventory:
    items: tuple[CurrentItem, ...]
    world_level: int
    rng_state_after_fill: int

    def count_reference(self, reference):
        total = sum(item.amount for item in self.items
                    if item.item_reference == reference) & 0xffffffff
        return total - 0x100000000 if total & 0x80000000 else total

    @property
    def money(self):
        total = sum(item.amount for item in self.items
                    if item.kind == 0x12) & 0xffffffff
        return total - 0x100000000 if total & 0x80000000 else total


def carried_weight(current_owner, items_pak):
    """The current owner's carried weight in the native 0.1 kg unit.

    The native's hero panel producer reads the actor's own carried total
    through the actor's virtual +0x3C accessor, and the retained native
    panel shows 0.1 kg for a hero whose carried records are the one-unit
    bracelet and the zero-unit money.

    This port's aggregate is the sum of the carried records' packaged
    weights in the native's own 0.1 kg unit. A record whose packaged weight
    RESOLVES to zero - the money among them - contributes nothing, which
    is how the money is excluded from the carry. A record whose weight
    source is MISSING or CORRUPT is a different case: the total is then
    incomplete, and this function FAILS CLOSED instead of returning a
    partial total that could pass for a complete one.

    Counting a record ONCE, instead of multiplying its weight by the
    stack amount, is a PORT-level choice: the retained oracle does not
    separate the two rules, because the admitted subset's money is
    weightless, so both rules give the same total there. The native's own
    per-record or per-unit rule lives in the engine's +0x3C accessor, which
    is not recovered.

    The maximum carry is NOT recovered and is not modelled here: the
    native's maximum is the actor's own attribute formula, and no
    denominator is fabricated here.
    """
    from item_catalog import resolve_item_weight

    total = 0
    for item in getattr(current_owner, 'items', ()):
        # No silent skip: a missing or corrupt weight source makes the
        # whole total unknown, and the caller must show that instead of a
        # partial total.
        weight = resolve_item_weight(items_pak, item.item_reference)
        total += weight.raw_units
    return total


@dataclass(frozen=True)
class ScriptPersonOwnerBinding:
    """Source-grounded script name bound to its current-owner projection.

    This is a portable name-to-owner association, not a native actor handle or
    claim of actor/client admission. The only recovered initializer identity
    currently supported is its literal fresh-branch name ``Hero``.
    """
    person_name: str
    current_owner: CurrentInventory

    def __post_init__(self):
        if self.person_name != 'Hero':
            raise UnsupportedInventory(
                'only the source-backed fresh Hero name is supported')
        if not isinstance(self.current_owner, CurrentInventory):
            raise UnsupportedInventory(
                'script person requires a calculated current owner')


def bind_fresh_hero_current_owner(current_owner):
    """Bind FUN_14018990's literal Hero name to its resource-produced owner."""
    return ScriptPersonOwnerBinding('Hero', current_owner)



def _f32(value):
    return struct.unpack('<f', struct.pack('<f', value))[0]


@dataclass
class NativeRandom32:
    """Server CRT rand and probability helper in observed x87 CW=0x007f mode."""
    state: int

    def next15(self):
        self.state = (self.state * 0x343fd + 0x269ec3) & 0xffffffff
        return (self.state >> 16) & 0x7fff

    def probability(self, value):
        value = _f32(value)
        if not value > 0:
            return False
        if value > 1:
            return True
        # PC24/round-to-nearest rounds fmuls BEFORE the strict comparison.
        # Draw32767 therefore produces exactly1 and fails even for p=1.
        return _f32(self.next15() * _RAND_SCALE) < value


def technical_item_references(payload):
    """Exact-closure SDB records, native provider's XOR-AA technical names."""
    offset = 4 if payload[:4] == b'SDB ' else 0
    result = {}
    while offset < len(payload):
        if offset + 8 > len(payload):
            raise ValueError('truncated technical-name header')
        reference, length = struct.unpack_from('<II', payload, offset)
        offset += 8
        if length > len(payload) - offset:
            raise ValueError('truncated technical name')
        name = bytes(value ^ 0xaa for value in payload[offset:offset + length]).decode('ascii')
        offset += length
        if name in result:
            raise ValueError('duplicate technical name: ' + name)
        result[name] = reference
    return result


def initialize_fresh_hero_inventory(scripts_pak, sdb_pak, items_pak, *,
                                    world_level, rng_seed):
    """FUN_140489EC's supported fresh, empty-owner subset.

    Caller supplies world+0x26c4 and the CRT seed at loader entry. Regeneration
    is sampled first even though its result cannot suppress an empty owner's
    first fill. Return the seed after all selected probability draws.
    """
    payload = scripts_pak.read(r'scripts\inventory\hero_items.inv')
    for line in payload.decode('cp1251').splitlines():
        line = line.split('//')[0].strip()
        if line and not (HEADER_RE.fullmatch(line) or ITEM_RE.fullmatch(line)):
            raise UnsupportedInventory('non-integer or unsupported inventory resource syntax')
    resource = parse_inv(payload)
    references = technical_item_references(sdb_pak.read(r'sdb\items\tech_names.sdb'))
    offset_values = resource['header'].get('level_offset', [0])
    if len(offset_values) != 1:
        raise UnsupportedInventory('non-scalar level_offset')
    if len(resource['items']) != 1:
        raise UnsupportedInventory('only the selected single-row Hero first fill is closed')
    rng = NativeRandom32(rng_seed)
    regeneration = resource['header'].get('regenerate_chance', [100])
    if len(regeneration) != 1:
        raise UnsupportedInventory('non-scalar regenerate_chance')
    rng.probability(0.01 * _f32(regeneration[0]))
    level = world_level + 1
    offset = offset_values[0]
    items = []
    for row in resource['items']:
        if len(row['nums']) != 5:
            raise UnsupportedInventory('inventory row is not the recovered five-column form')
        minimum_level, maximum_level, chance, minimum_quantity, maximum_quantity = row['nums']
        if not minimum_level + offset <= level <= maximum_level + offset:
            continue
        if not rng.probability(0.01 * _f32(chance)):
            continue
        if maximum_quantity > minimum_quantity:
            raise UnsupportedInventory('non-degenerate native quantity range is not recovered')
        quantity = minimum_quantity
        if quantity < 1:
            continue
        reference = references[row['id']]
        template = parse_tag4_item_record(items_pak.read(r'items\data\%d.itm' % reference))
        if template['template_id'] != reference:
            raise ValueError('technical-name/template identity mismatch')
        kind, flags, limit = template['unresolved_header']
        # Only the selected money constructor/insertion path is closed. Do not
        # silently extrapolate equipment, scripted/modifier or merge semantics.
        if kind != 0x12 or flags != 0xc0000000 or limit < 1:
            raise UnsupportedInventory('item is outside the recovered money first-fill path')
        while quantity:
            chunk = min(quantity, limit)
            items.append(CurrentItem(kind, reference, chunk, flags, limit))
            quantity -= chunk
    return CurrentInventory(tuple(items), world_level, rng.state)


def apply_person_item_commands(current_person_owner, commands, sdb_pak, items_pak):
    """Apply the closed item-command subset through an explicit Hero binding."""
    if not isinstance(current_person_owner, ScriptPersonOwnerBinding):
        raise UnsupportedInventory(
            'person item command requires an explicit name/current-owner binding')
    additions = []
    references = None
    for command in commands:
        if (command.get('command_id') != 0x05000004
                or command.get('person') != current_person_owner.person_name
                or command.get('amount') != 1
                or not isinstance(command.get('reference'), str)):
            raise UnsupportedInventory('unsupported person item command')
        if references is None:
            references = technical_item_references(
                sdb_pak.read(r'sdb\items\tech_names.sdb'))
        try:
            reference = references[command['reference']]
        except KeyError as error:
            raise UnsupportedInventory('unknown technical item name') from error
        template = parse_tag4_item_record(
            items_pak.read(r'items\data\%d.itm' % reference))
        if template['template_id'] != reference:
            raise UnsupportedInventory('technical-name/template identity mismatch')
        kind, flags, limit = template['unresolved_header']
        if kind != 0x19 or flags != 0x28 or limit != 1:
            raise UnsupportedInventory('item is outside the recovered cap-one grant path')
        additions.append(CurrentItem(kind, reference, 1, flags, limit))
    if not additions:
        return current_person_owner
    owner = current_person_owner.current_owner
    updated_owner = CurrentInventory(
        owner.items + tuple(additions), owner.world_level,
        owner.rng_state_after_fill)
    return ScriptPersonOwnerBinding(current_person_owner.person_name, updated_owner)
