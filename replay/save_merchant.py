"""Save-derived Gryn trade snapshot: instances decoded from a .sav chunk.

Provenance (2026-12-10 captures): slot8's L1_2 chunk carries the
L1_2.P388_Kojemyaka person record (inv008_weapon_trader) followed by 70
item records (magic 0x14092248, stride 196 + 20 per modifier) whose
uid/type/flags/base/amount/condition/modifiers match the captured runtime
seller container 70/70. The native loader therefore restores merchant
stock from the save at level load; the trade panel reads that container.
Runtime instance ids are allocation-dependent (slot8 capture: save ids
283..352 shown as 316..385), so this decoder joins on save records and
assigns port-internal buyer ids sequentially after the seller range.
"""
from __future__ import annotations

import hashlib
import os
import struct

from replay.save_reader import SavError, load, load_hero_wallet

MAX_SAVE_BYTES = 8 * 1024 * 1024
_RECORD_MAGIC = bytes.fromhex('48220914')
_RECORD_BASE = 196
_MODIFIER_BYTES = 20
_MAX_MODIFIERS = 64
_GRNY_PERSON = 'L1_2.P388_Kojemyaka'
_GRNY_CHUNK = 'L1_2'
_GRNY_REFERENCE = 'inv008_weapon_trader'
_AXE_REFERENCE = 491
_BUYER_CAPACITY = 10


class SaveMerchantError(ValueError):
    """The save does not carry the bounded Gryn inventory."""


def _u32(payload, offset):
    return struct.unpack_from('<I', payload, offset)[0]


def _i32(payload, offset):
    return struct.unpack_from('<i', payload, offset)[0]


def _parse_record(payload, offset):
    if payload[offset:offset + 4] != _RECORD_MAGIC:
        return None
    if offset + _RECORD_BASE > len(payload):
        raise SaveMerchantError('person inventory record is truncated')
    modifiers = _u32(payload, offset + 192)
    if modifiers > _MAX_MODIFIERS:
        raise SaveMerchantError('person inventory modifier count is unsupported')
    end = offset + _RECORD_BASE + modifiers * _MODIFIER_BYTES
    if end > len(payload):
        raise SaveMerchantError('person inventory record is truncated')
    record = {
        'save_id': _u32(payload, offset + 164),
        'kind': _u32(payload, offset + 8),
        'flags': _u32(payload, offset + 12),
        'base_price': _u32(payload, offset + 16),
        'reference': _u32(payload, offset + 168),
        'amount': _u32(payload, offset + 176),
        'durability': _u32(payload, offset + 180),
        'effects': [
            {'special_id': _u32(payload, offset + 196 + i * 20),
             # Client price loop loads this field with fild (signed):
             # 0x1206eac4 `fild dword ptr [edx + 4]`.
             'amount': _i32(payload, offset + 200 + i * 20),
             'flags': _u32(payload, offset + 204 + i * 20)}
            for i in range(modifiers)],
    }
    # reference 0 is a real packaged uid (e.g. BRL_1_01_1), not corruption.
    if record['save_id'] == 0 or record['amount'] == 0:
        raise SaveMerchantError('person inventory record identity is unsupported')
    return record, end - offset


def load_person_inventory(data, chunk=_GRNY_CHUNK, person_id=_GRNY_PERSON,
                          inventory_reference=None):
    """Decode one person's item records from a save level chunk.

    Returns (inventory_reference, records) for the unique person occurrence
    whose header names the expected inventory resource (explicit caller
    input, default the Gryn stem) and whose first record is the
    currency wallet. Raises SaveMerchantError otherwise.
    """
    expected_reference = inventory_reference or _GRNY_REFERENCE
    if len(data) > MAX_SAVE_BYTES:
        raise SaveMerchantError('save exceeds the bounded size')
    try:
        (_magic, _world), chunks = load(data)
    except SavError as exc:
        raise SaveMerchantError('save is not a readable Goldenland save') from exc
    payloads = [payload for name, _a, payload in chunks if name == chunk]
    if len(payloads) != 1:
        raise SaveMerchantError(
            'save carries %d %s chunks, expected one' % (len(payloads), chunk))
    payload = payloads[0]
    needle = person_id.encode('utf-8')
    candidates = []
    start = 0
    while True:
        at = payload.find(needle, start)
        if at < 0:
            break
        start = at + 1
        header = payload[at:at + 4096]
        reference = None
        if expected_reference.encode('utf-8') in header:
            reference = expected_reference
        if reference is None:
            continue
        offset = payload.find(_RECORD_MAGIC, at)
        records = []
        while offset >= 0:
            parsed = _parse_record(payload, offset)
            if parsed is None:
                break
            record, stride = parsed
            records.append(record)
            offset += stride
        if records and records[0]['reference'] == 812:
            candidates.append((reference, tuple(records)))
    if len(candidates) != 1:
        raise SaveMerchantError(
            'person %s inventory is not uniquely carried by the save' % person_id)
    reference, records = candidates[0]
    if len({record['save_id'] for record in records}) != len(records):
        raise SaveMerchantError('person inventory save ids are not unique')
    return reference, records


def _technical_name(reference):
    from automation.host_paths import resolve_host_path
    from inventory import technical_item_references
    from replay.pak_reader import Pak
    sdb_pak = Pak(str(resolve_host_path('pak_data_dir', must_exist=True)
                      / 'sdb.pak'))
    names = {ref: name for name, ref in technical_item_references(
        sdb_pak.read(r'sdb\items\tech_names.sdb')).items()}
    name = names.get(reference)
    if not name:
        raise SaveMerchantError(
            'packaged technical name for reference %d is unavailable' % reference)
    return name


def snapshot_from_save(data, *, merchant_person_id=None,
                       merchant_position=None, inventory_reference=None,
                       seller_owner_key=None, chunk=_GRNY_CHUNK):
    """Build a merchant TradeSnapshot whose instances come from a .sav.

    Defaults are the bounded Gryn capture (axe pair current
    instances); other merchants carry their amount==1 records with
    per-record technical names and no native-evaluation artifact.
    """
    from replay.trade_snapshot import (
        TRADE_INVENTORY_REFERENCE, TRADE_MERCHANT_PERSON_ID,
        TRADE_MERCHANT_POSITION, TradeSnapshot)
    person_id = merchant_person_id or TRADE_MERCHANT_PERSON_ID
    position = (list(merchant_position) if merchant_position is not None
                else list(TRADE_MERCHANT_POSITION))
    inventory_ref = inventory_reference or TRADE_INVENTORY_REFERENCE
    if seller_owner_key is None:
        if person_id != TRADE_MERCHANT_PERSON_ID:
            raise SaveMerchantError(
                'seller owner key must be supplied for a non-Gryn merchant')
        seller_owner_key = 138
    reference, records = load_person_inventory(
        data, chunk, person_id, inventory_ref)
    if reference != inventory_ref:
        raise SaveMerchantError(
            'person inventory reference is not the expected stock')
    wallets = [record for record in records if record['reference'] == 812]
    if len(wallets) != 1 or wallets[0] is not records[0]:
        raise SaveMerchantError('seller wallet record is not the first inventory row')
    gryn = person_id == TRADE_MERCHANT_PERSON_ID
    axes = [record for record in records if record['reference'] == _AXE_REFERENCE]
    if gryn and len(axes) != 2:
        raise SaveMerchantError(
            'expected the captured Gryn axe pair, found %d' % len(axes))
    (_magic, world), _chunks = load(data)
    hero_items = load_hero_wallet(world).items
    # Gryn captured path stays pinned to the bounded capacity 10;
    # other merchants derive capacity from the actual BT_HERO wallet
    # size plus the same headroom (builder surface, not a native claim).
    buyer_capacity = (_BUYER_CAPACITY
                      if person_id == TRADE_MERCHANT_PERSON_ID
                      else len(hero_items) + _BUYER_CAPACITY)
    if not hero_items or len(hero_items) > buyer_capacity:
        raise SaveMerchantError('hero wallet is outside the bounded buyer capacity')
    hero_wallets = [item for item in hero_items if item.kind == 0x12]
    if len(hero_wallets) != 1 or hero_wallets[0].amount < 0:
        raise SaveMerchantError('hero wallet money record is not unique')
    next_id = max(record['save_id'] for record in records) + 1
    buyer_ids = []
    buyer_known = []
    for item in hero_items:
        buyer_ids.append(next_id)
        buyer_known.append({'instance_id': next_id,
                            'reference': item.item_reference,
                            'amount': item.amount})
        next_id += 1
    wallet_index = hero_items.index(hero_wallets[0])
    axe_name = _technical_name(_AXE_REFERENCE) if gryn else None
    if gryn:
        instance_records = axes
    else:
        instance_records = [r for r in records if r['amount'] == 1]
    document = {
        'schema': 1,
        'merchant': {
            'person_id': person_id,
            'position': position,
            'inventory_reference': inventory_ref,
        },
        'buyer': {
            'owner_key': 171,
            'capacity': buyer_capacity,
            'wallet': {'instance_id': buyer_ids[wallet_index],
                       'reference': 812,
                       'amount': hero_wallets[0].amount},
            'inventory_instance_ids': buyer_ids,
            'complete_inventory': True,
            'known_items': buyer_known,
        },
        'seller': {
            'owner_key': seller_owner_key,
            'capacity': len(records),
            'wallet': {'instance_id': wallets[0]['save_id'],
                       'reference': 812,
                       'amount': wallets[0]['amount']},
            'inventory_instance_ids': [r['save_id'] for r in records],
            'complete_inventory': True,
            'known_items': [
                {'instance_id': r['save_id'], 'reference': r['reference'],
                 'amount': r['amount']} for r in records],
        },
        'current_instances': [
            {'instance_id': r['save_id'], 'reference': r['reference'],
             'kind': r['kind'], 'base_price': r['base_price'],
             'raw_flags': r['flags'], 'amount': r['amount'],
             'durability': r['durability'],
             'modifier_count': len(r['effects']),
             'effects': r['effects'],
             'technical_name': (axe_name if gryn
                                else _technical_name(r['reference']))}
            for r in instance_records],
        'price_inputs': {'price_skill': 0, 'addon_mode': False,
                         'special_perks': 0},
        'source_artifacts': {
            'save_person_inventory': (
                '%s %s records=%d sha256=%s' % (
                    chunk, person_id, len(records),
                    hashlib.sha256(data).hexdigest())),
            **({'native_price_evaluation': (
                'runs/20261210T164910Z-gryn-live-container/'
                'modifier-native-evaluation.json sha256 '
                '46d12e341fc680c1bb402c9d5c52dc44c06ff9bf873f21edcbc1eddb9dc6ec7e')} if gryn else {}),
        },
    }
    return TradeSnapshot.from_dict(document)


def generated_seller_records(data, *, level, rng, start_id=1,
                             stem='inv008_weapon_trader', chunk=_GRNY_CHUNK):
    """First-entry merchant stock records generated from an .inv stem.

    Default stem is Gryn's inv008; P662 uses inv019_alchemist_trader.
    Fail-closed precondition: the save carries no L1_2 chunk (native
    would restore stock from the save instead of generating). `rng`
    is the explicit caller RNG state at the loader's first roll
    (prologue entry roll consumes draw 1 in generate_stock_from_inv).
    Records mirror the save record shape with synthesized save_ids
    from `start_id`; base_price is tail dword 2 of the .itm record
    (slot8 join 70/70; see build_resource_item_templates).
    """
    if not stem or any(not (c.isalnum() or c == '_') for c in stem):
        raise SaveMerchantError(
            'inventory stem must be a plain member name: %r' % (stem,))
    if len(data) > MAX_SAVE_BYTES:
        raise SaveMerchantError('save exceeds the bounded size')
    try:
        (_magic, _world), chunks = load(data)
    except SavError as exc:
        raise SaveMerchantError('save is not a readable Goldenland save') from exc
    if any(name == chunk for name, _a, _p in chunks):
        raise SaveMerchantError(
            'save already carries %s chunk; stock is save-derived, '
            'not generated' % chunk)
    from automation.host_paths import resolve_host_path
    from replay.inv_reader import parse_inv
    from replay.merchant_generation import (
        build_resource_item_templates, generate_stock_from_inv)
    from replay.pak_reader import Pak
    pak_dir = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
    parsed = parse_inv(
        Pak(os.path.join(pak_dir, 'scripts.pak')).read(
            'scripts\\inventory\\%s.inv' % stem))
    templates, info = build_resource_item_templates(parsed, pak_dir)
    instances = generate_stock_from_inv(parsed, level, rng, templates)
    records = []
    for index, inst in enumerate(instances):
        uid, h0, h1, _h2, base = info[inst.tech]
        # 0x200 iff the mod filter ran (attempts >= 1): unconditional
        # store at filter finalize 0x140476e3 (`or [item+0xC],200h`);
        # slot8 join 31/31 modded carry it, 0/39 plain do not, and on
        # the seed-3 corpus attempted <=> records non-empty (138/138).
        # The create clone path (0x1404ea11) propagates the same bits
        # from the source item (arg2 flags+0xC).
        flags = (h1 & ~0x80) | (0x200 if inst.mod_attempts else 0)
        records.append({
            'save_id': start_id + index,
            'reference': uid,
            'technical_name': inst.tech,
            'kind': h0,
            'flags': flags,
            'base_price': base,
            'amount': inst.amount,
            'durability': inst.condition,
            'effects': [
                {'special_id': r[0], 'amount': r[1], 'flags': r[2]}
                for r in inst.mod_records],
        })
    return records

def snapshot_from_generated(data, *, level, rng, start_id=1,
                            stem='inv008_weapon_trader',
                            merchant_person_id=None, merchant_position=None,
                            inventory_reference=None, seller_owner_key=None,
                            chunk=_GRNY_CHUNK):
    """TradeSnapshot whose seller stock is generated at first entry.

    Seller wallet binds the first generated reference-812 (MON_1_0_1
    money) stack — the only ref-812 stack treated as wallet; other
    money stacks stay ordinary known items. UNTRACED GAP: generation
    yields several 812 stacks (control seed 3: six stacks
    642/759/1209/1803/1439/1640, sum 7492) while the slot8 save
    carries a single wallet record. The spawn insert path IS
    traced and has no merge-by-reference: registration callback
    [mgr+0xBC] (0x1404ea60) -> EXE stub 0x42ca30 -> 0x417dbc
    direct-index insert by instance id (descriptor+0), and
    sub_1404dbec is lookup-by-instance-id. Residual gap: whether
    the save writer or person-container membership later
    consolidates 812 stacks into one wallet record is untraced.
    The first-stack binding is an explicit
    approximation: seller.money may understate the native wallet
    if the stacks consolidate. current_instances holds only
    amount==1 generated records (TradeSnapshot singleton rule).
    Buyer ids are synthesized after the seller id range.
    """
    from replay.trade_snapshot import (
        TRADE_INVENTORY_REFERENCE, TRADE_MERCHANT_PERSON_ID,
        TRADE_MERCHANT_POSITION, TradeSnapshot)
    person_id = merchant_person_id or TRADE_MERCHANT_PERSON_ID
    position = (list(merchant_position) if merchant_position is not None
                else list(TRADE_MERCHANT_POSITION))
    inventory_ref = inventory_reference or TRADE_INVENTORY_REFERENCE
    if seller_owner_key is None:
        if person_id != TRADE_MERCHANT_PERSON_ID:
            raise SaveMerchantError(
                'seller owner key must be supplied for a non-Gryn merchant')
        seller_owner_key = 138
    records = generated_seller_records(
        data, level=level, rng=rng, start_id=start_id, stem=stem, chunk=chunk)
    wallets = [r for r in records if r['reference'] == 812]
    if not wallets:
        raise SaveMerchantError(
            'generated stock carries no reference-812 wallet stack')
    wallet = wallets[0]
    (_magic, world), _chunks = load(data)
    hero_items = load_hero_wallet(world).items
    # Gryn captured path stays pinned to the bounded capacity 10;
    # other merchants derive capacity from the actual BT_HERO wallet
    # size plus the same headroom (builder surface, not a native claim).
    buyer_capacity = (_BUYER_CAPACITY
                      if person_id == TRADE_MERCHANT_PERSON_ID
                      else len(hero_items) + _BUYER_CAPACITY)
    if not hero_items or len(hero_items) > buyer_capacity:
        raise SaveMerchantError('hero wallet is outside the bounded buyer capacity')
    hero_wallets = [item for item in hero_items if item.kind == 0x12]
    if len(hero_wallets) != 1 or hero_wallets[0].amount < 0:
        raise SaveMerchantError('hero wallet money record is not unique')
    next_id = max(record['save_id'] for record in records) + 1
    buyer_ids = []
    buyer_known = []
    for item in hero_items:
        buyer_ids.append(next_id)
        buyer_known.append({'instance_id': next_id,
                            'reference': item.item_reference,
                            'amount': item.amount})
        next_id += 1
    wallet_index = hero_items.index(hero_wallets[0])
    singletons = [r for r in records if r['amount'] == 1]
    document = {
        'schema': 1,
        'merchant': {
            'person_id': person_id,
            'position': position,
            'inventory_reference': inventory_ref,
        },
        'buyer': {
            'owner_key': 171,
            'capacity': buyer_capacity,
            'wallet': {'instance_id': buyer_ids[wallet_index],
                       'reference': 812,
                       'amount': hero_wallets[0].amount},
            'inventory_instance_ids': buyer_ids,
            'complete_inventory': True,
            'known_items': buyer_known,
        },
        'seller': {
            'owner_key': seller_owner_key,
            'capacity': len(records),
            'wallet': {'instance_id': wallet['save_id'],
                       'reference': 812,
                       'amount': wallet['amount']},
            'inventory_instance_ids': [r['save_id'] for r in records],
            'complete_inventory': True,
            'known_items': [
                {'instance_id': r['save_id'], 'reference': r['reference'],
                 'amount': r['amount']} for r in records],
        },
        'current_instances': [
            {'instance_id': r['save_id'], 'reference': r['reference'],
             'kind': r['kind'], 'base_price': r['base_price'],
             'raw_flags': r['flags'], 'amount': r['amount'],
             'durability': r['durability'],
             'modifier_count': len(r['effects']),
             'effects': r['effects'],
             'technical_name': r['technical_name']}
            for r in singletons],
        'price_inputs': {'price_skill': 0, 'addon_mode': False,
                         'special_perks': 0},
        'source_artifacts': {
            'generated_first_entry': (
                '%s level=%d records=%d draws=%d '
                'rng_state=%d sha256=%s' % (
                    stem, level, len(records), rng.draws, rng.state,
                    hashlib.sha256(data).hexdigest())),
        },
    }
    return TradeSnapshot.from_dict(document)

def load_trade_snapshot(path, *, generation_level=None, generation_seed=None,
                        generation_merchant='gryn'):
    """Load a snapshot from a JSON fixture, a .sav, or by generation.

    Generation (both level and seed given) builds the first-entry
    snapshot from a .sav that lacks the merchant chunk; its seller
    wallet is the first generated 812 stack and stays marked
    approximate in provenance. JSON inputs require no generation.
    """
    from pathlib import Path as _Path
    from replay.trade_snapshot import TradeSnapshot
    if (generation_level is None) != (generation_seed is None):
        raise SaveMerchantError(
            'generation level and seed must be given together')
    from replay.trade_snapshot import MERCHANT_REGISTRY
    if generation_merchant not in MERCHANT_REGISTRY:
        raise SaveMerchantError(
            'unknown generation merchant: %r' % (generation_merchant,))
    path = _Path(path)
    with path.open('rb') as stream:
        head = stream.read(19)
    if head == b'Goldenland II save ':
        with path.open('rb') as stream:
            data = stream.read(MAX_SAVE_BYTES + 1)
        if len(data) > MAX_SAVE_BYTES:
            raise SaveMerchantError('save exceeds the bounded size')
        entry = MERCHANT_REGISTRY[generation_merchant]
        if generation_level is None and generation_merchant != 'gryn':
            return snapshot_from_save(
                data,
                merchant_person_id=entry['person_id'],
                merchant_position=entry['position'],
                inventory_reference=entry['inventory_reference'],
                seller_owner_key=entry['seller_owner_key'],
                chunk=entry.get('chunk', _GRNY_CHUNK))
        if generation_level is not None:
            from replay.merchant_generation import MsvcRand
            if generation_merchant != 'gryn':
                return snapshot_from_generated(
                    data, level=generation_level,
                    rng=MsvcRand(generation_seed),
                    stem=entry['inventory_reference'],
                    merchant_person_id=entry['person_id'],
                    merchant_position=entry['position'],
                    inventory_reference=entry['inventory_reference'],
                    seller_owner_key=entry['seller_owner_key'],
                    chunk=entry.get('chunk', _GRNY_CHUNK))
            return snapshot_from_generated(
                data, level=generation_level, rng=MsvcRand(generation_seed))
        return snapshot_from_save(data)
    if generation_level is not None or generation_merchant != 'gryn':
        raise SaveMerchantError('generation requires a .sav snapshot source')
    return TradeSnapshot.from_path(path)
