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

    This port's aggregate follows the NATIVE'S OWN RULE, recovered from the
    client actor proxy's carried-weight accessor (the vtable at 0x12131340
    written by the constructor FUN_120B3784, slot +0x3C -> FUN_120B096C):
    the accessor walks the actor's equipment containers and accumulates, for
    every carried record, THE ITEM'S PACKAGED WEIGHT TIMES THE ITEM'S
    AMOUNT. A record whose packaged weight RESOLVES to zero - the money
    among them - contributes nothing, which is how the money is excluded
    from the carry. A record whose weight source is MISSING or CORRUPT is a
    different case: the total is then incomplete, and this function FAILS
    CLOSED instead of returning a partial total that could pass for a
    complete one.

    The maximum carry is NOT recovered and is not modelled here: the
    native's maximum is the actor's own attribute formula, and no
    denominator is fabricated here.
    """
    return sum(carried_weights(current_owner, items_pak))


def carried_weights(current_owner, items_pak):
    """Each carried record's own units, in the owner's order.

    The total above is this list's sum, so a reader can re-add it. A record
    whose weight source is missing or corrupt raises here too: there is no
    partial list either.
    """
    from item_catalog import resolve_item_weight

    shares = []
    for item in getattr(current_owner, 'items', ()):
        weight = resolve_item_weight(items_pak, item.item_reference)
        shares.append(weight.raw_units * item.amount)
    return shares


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
    """Exact-closure SDB records, native provider's XOR-AA technical names.

    Uses the shared `sdb_text.walk_sdb` decoder so the container has ONE
    implementation: the inline copy that lived here was a second convention.
    The exact-EOF contract, the duplicate check and the error type are kept.
    """
    from sdb_text import XOR_KEY, walk_sdb

    result = {}
    for reference, name in walk_sdb(payload, XOR_KEY):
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


def apply_person_item_moves(current_person_owner, commands, sdb_pak, items_pak):
    """Create or merge the real current-owner records for a reply's Hero moves.

    This is a DIFFERENT path from `apply_person_item_commands`: that one models
    the fresh-branch cap-one grant, whose record is required to be kind 0x19 with
    flags 0x28 and limit 1. A recorded dialogue move carries no such restriction,
    and its record's own header is the packaged template's header — the same three
    fields the cap-one check compares, taken from `items\\data\\<ref>.itm` instead
    of being pinned to one constant triple. Nothing is invented: an item whose
    template does not parse, or whose technical name is unknown, refuses.

    A move naming another person is skipped (that inventory is not modelled), a
    zero amount is a no-op, and an outgoing move of an item the owner does not
    carry refuses rather than going negative.
    """
    if not isinstance(current_person_owner, ScriptPersonOwnerBinding):
        raise UnsupportedInventory(
            'person item move requires an explicit name/current-owner binding')
    owner = current_person_owner.current_owner
    items = list(owner.items)
    references = None
    for command in commands or ():
        if command.get('person') != current_person_owner.person_name:
            continue
        name = command.get('reference')
        amount = command.get('amount')
        if not isinstance(name, str) or not isinstance(amount, (int, float)) \
                or isinstance(amount, bool):
            raise UnsupportedInventory('item move needs a name and a number')
        if not amount:
            continue
        if references is None:
            references = technical_item_references(
                sdb_pak.read(r'sdb\items\tech_names.sdb'))
        try:
            reference = references[name]
        except KeyError as error:
            raise UnsupportedInventory('unknown technical item name') from error
        template = parse_tag4_item_record(
            items_pak.read(r'items\data\%d.itm' % reference))
        if template['template_id'] != reference:
            raise UnsupportedInventory('technical-name/template identity mismatch')
        kind, flags, limit = template['unresolved_header']
        direction = command.get('direction', 'in')
        index = next((position for position, item in enumerate(items)
                      if item.item_reference == reference), None)
        if direction == 'in':
            if index is None:
                items.append(CurrentItem(kind, reference, int(amount), flags, limit))
            else:
                item = items[index]
                items[index] = CurrentItem(item.kind, item.item_reference,
                                           item.amount + int(amount),
                                           item.raw_flags, item.stack_limit)
        else:
            if index is None:
                raise UnsupportedInventory(
                    'outgoing move of an item the owner does not carry')
            item = items[index]
            left = item.amount - int(amount)
            if left < 0:
                raise UnsupportedInventory('outgoing move exceeds the carried amount')
            if left == 0:
                del items[index]
            else:
                items[index] = CurrentItem(item.kind, item.item_reference, left,
                                           item.raw_flags, item.stack_limit)
    if tuple(items) == owner.items:
        return current_person_owner
    return ScriptPersonOwnerBinding(
        current_person_owner.person_name,
        CurrentInventory(tuple(items), owner.world_level,
                         owner.rng_state_after_fill))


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
