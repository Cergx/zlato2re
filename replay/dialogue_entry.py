"""Source-backed initial dialogue contract for the registered RL_5 actor.

The slot1 RL_5 session shows three registered type2 entities; the client
entity ID2 is Земфира, whose person script
scripts\\persons\\l2_1.p143_zemfira.scr declares
res_name "L0.P1044_Zemfira". Her authored dialogue is the D143 graph:

  * the level person record levels\\single\\l2_2_1\\l2_2_1.sef gives the
    Земфира person scr_dialog "zlato_czen_1\\l2_1.p143_zemfira.d143.age",
    and the Server dialogue loader resolves that key through the packaged
    template scripts\\dialogs\\%s.cs into the exact member
    scripts\\dialogs\\zlato_czen_1\\l2_1.p143_zemfira.d143.age.cs;
  * the ally descriptor scripts\\ally_sprite.scr names the same graph in its
    trailing annotation //L2_1.P143_Zemfira.D143 (a comment, so it is a
    cross-reference and not the loader input).

The initial page is that graph entered with a fresh dialogue (LastPhrase 0)
and the two persisted L23 variables it reads on the initial path. Their values
come from the configured save; they are never defaulted. The calculated page
is compared against the independently observed native frame recorded in
evidence/product-iteration-1049.json.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from automation.host_paths import resolve_host_path

ZEMFIRA_RESOURCE = 'L0.P1044_Zemfira'
ZEMFIRA_PERSON_ID = 'L2_1.P143_Zemfira'
ZEMFIRA_LEVEL = 'l2_2_1'
ZEMFIRA_DISPLAY_NAME = 'Земфира'
ZEMFIRA_DIALOGUE_KEY = r'zlato_czen_1\l2_1.p143_zemfira.d143.age'
ZEMFIRA_DIALOGUE_MEMBER = (
    r'scripts\dialogs\zlato_czen_1\l2_1.p143_zemfira.d143.age.cs')
ZEMFIRA_WORLD_VARIABLES = ('L23_IvlisHome_HelpIvlis', 'L23_zevfira_povtor')
# The persisted script variable the D143 party branch reads. The re-entry
# page after the authored 900 reply is selected by 'HeroHasParty > 1.0', and
# the configured RL_5 save holds 2.0.
ZEMFIRA_PARTY_FLAG = 'HeroHasParty'
ZEMFIRA_ALLY_MEMBER = r'scripts\ally_sprite.scr'
ZEMFIRA_ALLY_ANNOTATION = 'L2_1.P143_Zemfira.D143'

# The registered actor's retained native capture. The slot1 RL_5 census
# (evidence/product-iteration-807.json, existing_native_capture) recorded
# client entity ID2 named Земфира with resource L0.P1044_Zemfira at world
# [774,796] (cell [64,88]) while the native camera origin was [176,294] and
# the captured viewport was 1024x720 - the same world/camera space the port's
# RL_5 movement model uses.
ZEMFIRA_ENTITY_ID = 2
ZEMFIRA_CAPTURE_WORLD = (774, 796)
ZEMFIRA_CAPTURE_CELL = (64, 88)
ZEMFIRA_CAPTURE_CAMERA = (176, 294)
ZEMFIRA_CAPTURE_VIEWPORT = (1024, 720)
ZEMFIRA_CAPTURE_SOURCE = (
    'evidence/product-iteration-807.json#existing_native_capture.observations'
    '.entity_id_2')
# PORT_ONLY marker radius in screen pixels. It is a viewer hit region, not a
# recovered native distance, radius or sprite.
ZEMFIRA_TARGET_HIT_RADIUS = 12
ZEMFIRA_TARGET_LABEL = 'Земфира (PORT_ONLY target marker)'


class DialogueEntryError(ValueError):
    """The authored dialogue or its entry inputs are not source-backed."""


def dialogue_member_for_key(key):
    """The packaged dialogue member the Server template names for a key.

    Server CBDialogServer::OpenDialog formats scripts\\dialogs\\%s.cs from the
    caller key, so the key is used verbatim and only the prefix and suffix
    are added.
    """
    if not isinstance(key, str) or not key or '\\' not in key:
        raise DialogueEntryError('dialogue key is not a scene-qualified path')
    if key.endswith('.cs') or '\\' not in key:
        raise DialogueEntryError('dialogue key is not a scene-qualified path')
    return 'scripts\\dialogs\\' + key + '.cs'


def placed_person_entry(pak_levels, pak_scripts, level, position=None,
                        display_name=None):
    """The authored dialogue of ONE placed person, from the level record.

    THIS IS THE GENERIC ENTRY. A dialogue key is not a speaker identity - 91 of
    the 261 levels put one key on several persons - while no two persons share a
    position in any level, so `position` is the identity and `display_name` is
    only a convenience for callers that have no coordinate.

    The level person record is the loader input; the ally annotation is only a
    cross-reference. The person id is joined to its person script, whose
    res_name is the client-side appearance resource of the registered actor.
    """
    from sef_text import level_inhabitants

    if (position is None) == (display_name is None):
        raise DialogueEntryError(
            'entry needs either a position or a display name, not both')
    rows = level_inhabitants(pak_levels, level)
    if position is not None:
        wanted = (int(position[0]), int(position[1]))
        rows = [row for row in rows if tuple(row[1]) == wanted]
    else:
        rows = [row for row in rows if row[3] == display_name]
    if len(rows) != 1:
        raise DialogueEntryError(
            'expected one person at %r in %s, found %d'
            % (position or display_name, level, len(rows)))
    person_id, placed, _direction, name, scr_dialog, tribe, _mover, inv = rows[0]
    if not scr_dialog:
        raise DialogueEntryError('person record carries no scr_dialog key')
    if '\\' not in scr_dialog:
        # Bare keys resolve verbatim at the dialogs root when the
        # packaged member exists there (the universal trader script);
        # dialogue_member_for_key itself stays scene-qualified only.
        member = 'scripts\\dialogs\\' + scr_dialog + '.cs'
        if member not in pak_scripts.by_name:
            raise DialogueEntryError(
                'dialogue key is not a scene-qualified path')
    else:
        member = dialogue_member_for_key(scr_dialog)
    if member not in pak_scripts.by_name:
        raise DialogueEntryError('authored dialogue member is not packaged')
    return {'person_id': person_id, 'position': list(placed),
            'display_name': name, 'scr_dialog': scr_dialog, 'tribe': tribe,
            'dialogue_member': member,
            # The SEF row's own inventory reference, forwarded verbatim. It is a
            # resource stem, not proof that the person is a merchant or that the
            # rows are owned/current stock.
            'inventory_reference': inv or None,
            'appearance_resource': person_script_resource(pak_scripts,
                                                          person_id)}


def authored_dialogue(pak_levels, pak_scripts, level=ZEMFIRA_LEVEL,
                      display_name=ZEMFIRA_DISPLAY_NAME):
    """Земфира's entry: the generic entry plus her two pinned identities."""
    entry = placed_person_entry(pak_levels, pak_scripts, level,
                               display_name=display_name)
    if entry['person_id'] != ZEMFIRA_PERSON_ID:
        raise DialogueEntryError('person id is not %s' % ZEMFIRA_PERSON_ID)
    resource = person_script_resource(pak_scripts, ZEMFIRA_PERSON_ID,
                                      expected=ZEMFIRA_RESOURCE)
    entry['appearance_resource'] = resource
    return entry


def hero_item_counts(world, sdb_pak):
    """The hero's owned-item counts by technical name.

    The saved wallet (`save_reader.load_hero_wallet`) holds each item's native
    count reference at +0xa8 and its signed amount at +0xb0; the packaged
    `sdb\\items\\tech_names.sdb` maps that reference to the technical name the
    scripts use. The join is checked by the coin: the kind-0x12 total the wallet
    computes itself must equal the count of the coin item it names, so a shifted
    or mis-keyed reference cannot pass silently.

    This is what `RS_GetItemCountI` and `RS_TestPersonHasItem` read: `money` in
    the graphs is the count of `MON_1_0_1`, not a separate purse.
    """
    from collections import Counter

    from inventory import technical_item_references
    from save_reader import load_hero_wallet

    wallet = load_hero_wallet(world)
    by_reference = Counter()
    for item in wallet.items:
        by_reference[item.item_reference] += item.amount
    references = technical_item_references(
        sdb_pak.read(r'sdb\items\tech_names.sdb'))
    name_of = {reference: name for name, reference in references.items()}
    counts, unresolved = {}, []
    for reference, amount in by_reference.items():
        name = name_of.get(reference)
        if name is None:
            unresolved.append(reference)
            continue
        counts[name.upper()] = counts.get(name.upper(), 0) + amount
    if unresolved:
        raise DialogueEntryError(
            'item references have no technical name: %r' % sorted(unresolved)[:5])
    coin = counts.get('MON_1_0_1', 0)
    if coin != wallet.money:
        raise DialogueEntryError(
            'coin count %d does not match the wallet total %d'
            % (coin, wallet.money))
    return counts


def native_reentry_state(page_keys, selected_key):
    """The script variables a native reply selection writes.

    The server's reply path (0x14043AA7) sets `LastAnswer` to the selected key
    through the variable manager at `[0x1407F9A0]` (vtable +0x1C, name + double),
    clears its close flag at `+0x5528`, and then calls 0x14043220, which sets
    `LastPhrase` to the phrase the page showed. So the two values are exactly
    "the page's first key" and "the key the player chose", and the next evaluation
    re-enters the graph with them.

    page_keys is the page's key list in page order (phrase first), so a caller
    cannot pass the two values in the wrong order by accident.
    """
    keys = tuple(page_keys or ())
    if not keys:
        raise DialogueEntryError('page has no phrase key')
    if selected_key not in keys[1:]:
        raise DialogueEntryError(
            'selected key %r is not a reply of this page' % (selected_key,))
    return {'LastPhrase': float(keys[0]), 'LastAnswer': float(selected_key)}


RS_PERSON_TRANSFER_ITEM = 0x05000001
RS_PERSON_TRANSFER_ALL_ITEMS = 0x05000003
RS_PERSON_ADD_ITEM = 0x05000004


_GRANTS_CACHE = {}
_PERSON_NAMES_CACHE = {}


def _cache_stamp(key):
    return {'kind': key[0], 'path': key[1] if len(key) > 1 else None,
            'size': key[2] if len(key) > 2 else None,
            'mtime_ns': key[3] if len(key) > 3 else None}


_CACHE_LOGIC_VERSION = 'v1'
_CACHE_PRODUCERS = {
    'grants': ('cs_reader.py', 'dialogue_entry.py'),
    'person-names': ('sef_text.py', 'dialogue_entry.py'),
}


def _pak_cache_file(key, kind):
    """Digest-keyed temp cache file shared across child processes.

    Children spawn fresh interpreters per acceptance run and would
    otherwise re-census every packaged script and re-parse every
    level .sef; the pak files are immutable inputs, and the stamp
    (realpath+size+mtime_ns) is revalidated on load, so a mutated or
    fault-injected copy at another path simply misses. The digest also
    covers the producer modules' bytes and a logic version, so a
    parser change can never be masked by a stale census.
    """
    import hashlib
    import os
    import tempfile
    if os.environ.get('ZLATO2RE_DISABLE_PAK_CACHE'):
        return None
    material = '%s-%s:%r' % (kind, _CACHE_LOGIC_VERSION, key)
    here = os.path.dirname(os.path.abspath(__file__))
    for module in _CACHE_PRODUCERS.get(kind, ()):
        try:
            with open(os.path.join(here, module), 'rb') as stream:
                material += hashlib.sha256(stream.read()).hexdigest()
        except OSError:
            material += ':missing:' + module
    digest = hashlib.sha256(material.encode('utf-8')).hexdigest()
    return os.path.join(tempfile.gettempdir(), 'zlato2re-pak-cache',
                        '%s-%s-%s.json' % (kind, _CACHE_LOGIC_VERSION, digest))


def _pak_cache_load(key, kind):
    path = _pak_cache_file(key, kind)
    if path is None:
        return None
    try:
        import json
        with open(path, encoding='utf-8') as stream:
            document = json.load(stream)
        if document.get('stamp') != _cache_stamp(key):
            return None
        return document['payload']
    except Exception:
        return None


def _pak_cache_store(key, kind, payload):
    path = _pak_cache_file(key, kind)
    if path is None:
        return
    try:
        import json
        import os
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + '.tmp%d' % os.getpid()
        with open(tmp, 'w', encoding='utf-8') as stream:
            json.dump({'stamp': _cache_stamp(key), 'payload': payload},
                      stream, ensure_ascii=False)
        os.replace(tmp, path)
    except Exception:
        pass


def _pak_cache_key(pak):
    """Content key for Pak caches: sessions construct a fresh Pak per
    snapshot, so identity misses every time; path+size+mtime is
    stable within a run (pak files are immutable inputs)."""
    import os
    try:
        st = os.stat(pak.path)
        return ('path', os.path.realpath(pak.path), st.st_size,
                st.st_mtime_ns)
    except Exception:
        return ('id', id(pak))


def packaged_item_grants(pak_scripts):
    """Memoized wrapper: corpus evaluations call this per entry, and
    the census re-reads every packaged .cs script each time
    (quadratic). Pak contents are immutable."""
    key = _pak_cache_key(pak_scripts)
    if key in _GRANTS_CACHE:
        return _GRANTS_CACHE[key]
    if len(_GRANTS_CACHE) >= 4:
        _GRANTS_CACHE.clear()
    cached = _pak_cache_load(key, 'grants')
    if cached is not None:
        result = set(map(tuple, cached))
        _GRANTS_CACHE[key] = result
        return result
    result = _packaged_item_grants_uncached(pak_scripts)
    _pak_cache_store(key, 'grants', sorted(map(list, result)))
    _GRANTS_CACHE[key] = result
    return result


def _packaged_item_grants_uncached(pak_scripts):
    """The (owner, item) pairs packaged scripts hand to a NON-hero actor.

    The four transfer commands take the destination as their second argument
    (`RS_PersonTransferItemI(from, to, item)`, `...AllItemsI(from, to)`) and
    `RS_PersonAddItem` takes the owner first, so the destination is the second
    or the first argument respectively. `RS_PersonAddItemToTrade` and
    `RS_PersonRemoveItemToTrade` only fill the trade window and are not grants.
    `RS_PersonRemoveItem` revokes, so it is not a grant either.

    A `(owner, '*')` pair means an all-items transfer to that owner, which can
    hand it any item and therefore keeps every item query order-dependent.
    """
    from cs_reader import read_cs

    pairs = set()
    for name in pak_scripts.by_name:
        if not name.lower().endswith('.cs'):
            continue
        try:
            nodes = read_cs(pak_scripts.read(name))['nodes']
        except Exception:
            continue
        for node in nodes:
            if node.tag != 48:
                continue
            try:
                command = int(node.f64)
            except Exception:
                continue
            if command not in (RS_PERSON_TRANSFER_ITEM,
                               RS_PERSON_TRANSFER_ALL_ITEMS,
                               RS_PERSON_ADD_ITEM):
                continue
            args = []
            for step in range(3):
                link = node.dword.get(0x18 + step * 4)
                if not link or link[0] != 'node':
                    break
                args.append(nodes[link[1]])
            texts = [arg.s.decode('cp1251', 'replace')
                     for arg in args
                     if arg.tag == 22 and isinstance(arg.s, bytes)]
            if command == RS_PERSON_ADD_ITEM and len(texts) >= 2:
                pairs.add((texts[0].upper(), texts[1].upper()))
            elif command == RS_PERSON_TRANSFER_ITEM and len(texts) >= 3:
                pairs.add((texts[1].upper(), texts[2].upper()))
            elif command == RS_PERSON_TRANSFER_ALL_ITEMS and len(texts) >= 2:
                pairs.add((texts[1].upper(), '*'))
    return pairs


_TECHNICAL_NAMES_CACHE = {}


def _known_technical_names(sdb_pak=None):
    """The packaged technical item names, as an uppercase set.

    Read once from `sdb\\items\\tech_names.sdb` through the configured pak data
    directory. A missing pak is a refusal, never an empty set that would let an
    unprefixed name through.
    """
    key = id(sdb_pak)
    if key in _TECHNICAL_NAMES_CACHE:
        return _TECHNICAL_NAMES_CACHE[key]
    import os

    from inventory import technical_item_references
    from pak_reader import Pak

    if sdb_pak is None:
        from automation.host_paths import resolve_host_path

        sdb_pak = Pak(os.path.join(
            os.fspath(resolve_host_path('pak_data_dir', must_exist=True)),
            'sdb.pak'))
    names = set(technical_item_references(
        sdb_pak.read(r'sdb\items\tech_names.sdb')))
    names = {name.upper() for name in names}
    _TECHNICAL_NAMES_CACHE[key] = names
    return names


def apply_item_commands(item_counts, commands, sdb_pak=None):
    """Apply recorded `RS_PersonAddItem`/transfer moves to the Hero item counts.

    The counts map is what `RS_GetItemCountI` reads (name -> amount), and the
    packaged moves name their item and amount. Applying them in order is the
    authored effect the dialogue produced, and it is the only inventory consumer
    the port can update without inventing a native record: the strict
    cap-one grant path (`apply_person_item_commands`) accepts only kind 0x19 items
    with flags 0x28, while the placed corpus moves money (`MON_1_0_1`, kind 0x12),
    swords (kind 0x00) and quest items with flags 0x80000028.

    A move naming another person is skipped (it is outside the Hero consumer), an
    unknown item name or a non-numeric amount refuses, and an outgoing move floors
    at zero.
    """
    counts = dict(item_counts or {})
    for command in commands or ():
        if not isinstance(command, dict):
            raise DialogueEntryError('item command is not a record')
        if command.get('person') != 'Hero':
            # The counts map is the HERO's inventory; a move naming another
            # person is outside this consumer (the provider's paired transfer is
            # the packaged shape `Hero in 1 / L4_1.P308_Provider out 1`).
            continue
        name = command.get('reference')
        if not isinstance(name, str) or not name:
            raise DialogueEntryError('item command has no item name')
        amount = command.get('amount')
        if not isinstance(amount, (int, float)) or isinstance(amount, bool):
            raise DialogueEntryError('item command amount is not a number')
        key = name.upper()
        if key not in counts:
            # A grant of an item the Hero does not carry yet: the name must be a
            # packaged technical name, because an invented one would fabricate a
            # count. The baseline is zero, which is what the count query would
            # have answered before the move.
            if key not in _known_technical_names():
                raise DialogueEntryError(
                    'item %r is not a packaged technical name' % name)
            if not amount:
                # A zero-amount grant of an item the Hero does not carry changes
                # nothing, and materialising a zero key would fake a change.
                continue
            counts[key] = 0
        direction = command.get('direction', 'in')
        delta = amount if direction == 'in' else -amount
        counts[key] = max(0, counts.get(key, 0) + delta)
    return counts


def hero_parameters(world):
    """The saved Hero sheet keyed by the native `RS_GetPersonParameterI` names.

    `read_hero_sheet` locates the client's own sheet in the BT_HERO root object
    and fails closed when the record is missing or ambiguous, so these are saved
    values. The native reader 0x140404F0 resolves INTELLIGENCE to the manager
    method 0x1400D4C0, which computes the person's stat; the saved sheet carries
    the same seven attributes the client displays, so a supplied sheet value is
    a measured save field and never an invented statistic.
    """
    from hero_record import ATTRIBUTE_DWORDS, read_hero_sheet

    sheet = read_hero_sheet(world)
    names = ('strength', 'constitution', 'dexterity', 'perception',
             'intelligence', 'wisdom', 'luck')
    return {name.upper(): float(sheet[ATTRIBUTE_DWORDS[name]])
            for name in names}


def kotar_initial_world_inputs(pak_scripts):
    """The packaged fresh-start numeric declarations of the l1_3 Kotar graph.

    Native FUN_140017E0 registers kind0 then sets the declared value. These are
    the initial inputs, not captured save slots or absent defaults.
    """
    required = {'L23_IvlisHome_HelpIvlis', 'Kotar_povtor',
                'L1_Svetlograd_n1_GetWeapon'}
    source = pak_scripts.read('scripts\\dialogs_special\\zlato_vars.scr')
    result = {}
    for line in source.decode('cp1251').splitlines():
        tokens = line.partition('//')[0].split()
        if len(tokens) < 2 or tokens[1] not in required:
            continue
        name = tokens[1]
        if (name in result or len(tokens) != 3 or tokens[0] != 'int'
                or re.fullmatch(r'[+-]?[0-9]+', tokens[2]) is None):
            raise ValueError('unsupported initial int declaration: %s' % name)
        value = int(tokens[2], 10)
        if not -(1 << 31) <= value < (1 << 31):
            raise ValueError('initial int outside native signed range: %s' % name)
        result[name] = float(value)
    if result.keys() != required:
        raise ValueError('packaged initial Kotar declarations are incomplete')
    return result


def placed_dialogue_page(pak_scripts, entry, save_rows, person_parameters=None,
                         state_overrides=None, party_members=(),
                         item_counts=None, level_persons=None,
                         dialog_enabled=None, random_seed=None,
                         days_from_beginning=None, hero_sheet_parameters=None,
                         day_night=None, item_grants=None):
    """Calculate the page of ANY placed person's authored dialogue.

    The generic counterpart of `zemfira_calculated_page`: the entry names the
    packaged member, the save supplies the script variable table, and
    `person_parameters` supplies what `RS_GetPersonParameterI` returns.
    """
    from cs_dialogue import evaluate_supported_dialogue, script_assigns_state
    from cs_reader import read_cs

    member = entry['dialogue_member'] if isinstance(entry, dict) else entry
    if member not in pak_scripts.by_name:
        raise DialogueEntryError('authored dialogue member is not packaged')
    try:
        parsed = read_cs(pak_scripts.read(member))
    except Exception as exc:
        raise DialogueEntryError('authored dialogue %s could not be read: %s'
                                 % (member, exc))
    state = {name: float(value) for name, value, _flags in save_rows}
    state['LastPhrase'] = 0.0
    state['LastAnswer'] = 0.0
    for name, value in (state_overrides or {}).items():
        if name not in state and not script_assigns_state(parsed['nodes'], name):
            raise DialogueEntryError('session state override %r is not an '
                                     'entry input' % name)
        state[name] = float(value)
    parameters = dict(hero_sheet_parameters or {})
    parameters.update(person_parameters or {})
    return evaluate_supported_dialogue(parsed['nodes'], state,
                                       party_members=party_members,
                                       person_parameters=parameters,
                                       item_counts=item_counts,
                                       level_persons=level_persons,
                                       dialog_enabled=dialog_enabled,
                                       random_seed=random_seed,
                                       days_from_beginning=days_from_beginning,
                                       day_night=day_night,
                                       item_grants=item_grants)


def level_person_names(pak_levels, levels=None):
    """Person ids by level name, upper-cased, for `RS_IsPersonExistsI`.

    The native handler calls 0x14036B58 with TWO string arguments - a level and a
    person - and returns the person's world index. Its value therefore depends on
    which persons a level places, which is exactly what that level's `.sef`
    carries. `levels` limits the scan; omitting it covers every packaged level.
    """
    from sef_text import level_inhabitants

    key = (_pak_cache_key(pak_levels),
           None if levels is None else frozenset(levels))
    if key in _PERSON_NAMES_CACHE:
        return dict(_PERSON_NAMES_CACHE[key])
    cached = _pak_cache_load(key, 'person-names')
    if cached is not None:
        names = {level: frozenset(members)
                 for level, members in cached.items()}
        if len(_PERSON_NAMES_CACHE) >= 4:
            _PERSON_NAMES_CACHE.clear()
        _PERSON_NAMES_CACHE[key] = names
        return dict(names)
    names = {}
    for member in pak_levels.by_name:
        if not member.lower().endswith('.sef'):
            continue
        parts = member.replace('/', '\\').split('\\')
        level = parts[-2] if len(parts) >= 2 else parts[-1][:-4]
        if levels is not None and level not in levels:
            continue
        try:
            rows = level_inhabitants(pak_levels, level, sef_name=member)
        except Exception:
            continue
        names[level.upper()] = frozenset(row[0].upper() for row in rows)
    _pak_cache_store(key, 'person-names',
                     {level: sorted(members)
                      for level, members in names.items()})
    if len(_PERSON_NAMES_CACHE) >= 4:
        _PERSON_NAMES_CACHE.clear()
    _PERSON_NAMES_CACHE[key] = names
    return dict(names)


def person_script_member(person_id):
    """The packaged person script the person id names."""
    if not isinstance(person_id, str) or not person_id.strip():
        raise DialogueEntryError('person id is not a name')
    return 'scripts\\persons\\' + person_id.lower() + '.scr'


def person_script_resource(pak_scripts, person_id, expected=None):
    """The res_name the person's own script declares."""
    member = person_script_member(person_id)
    if member not in pak_scripts.by_name:
        raise DialogueEntryError('person script is not packaged: %s' % member)
    text = pak_scripts.read(member).decode('cp1251')
    names = [line.split(':', 1)[1].strip().strip('"')
             for line in text.splitlines()
             if line.strip().startswith('res_name:')]
    if len(names) != 1:
        raise DialogueEntryError('person script does not declare one res_name')
    if expected is not None and names[0] != expected:
        raise DialogueEntryError('person script does not declare res_name %s'
                                 % expected)
    return names[0]


def verify_ally_cross_reference(pak_scripts):
    """The ally descriptor annotation that names the same graph.

    The annotation is a trailing comment, so it is a cross-reference only; the
    level person record is the loader input.
    """
    text = pak_scripts.read(ZEMFIRA_ALLY_MEMBER).decode('cp1251')
    lines = [line.strip() for line in text.splitlines()
             if ZEMFIRA_RESOURCE in line]
    if len(lines) != 1:
        raise DialogueEntryError('expected one %s ally descriptor, found %d'
                                 % (ZEMFIRA_RESOURCE, len(lines)))
    if ZEMFIRA_ALLY_ANNOTATION not in lines[0]:
        raise DialogueEntryError('ally descriptor no longer names the graph')
    return lines[0]


def zemfira_entry_state(save_rows):
    """Initial dialogue state for Земфира from persisted saved variables.

    A fresh dialogue enters with LastPhrase 0: the D143 root compares
    LastPhrase against 0 and the observed native page is only reachable on
    that branch. The two L23 variables are read from the save; an absent or
    non-numeric value fails closed instead of becoming zero.

    HeroHasParty is the script variable the D143 party branch reads (the
    re-entry page after the authored 900 reply is selected by
    'HeroHasParty > 1.0'). It is a persisted script variable, not the
    roster: the native remove command changes the party roster and does not
    change this variable.
    """
    if not isinstance(save_rows, dict):
        raise DialogueEntryError('saved variables are not a mapping')
    state = {}
    for name in ZEMFIRA_WORLD_VARIABLES + (ZEMFIRA_PARTY_FLAG,):
        if name not in save_rows:
            raise DialogueEntryError('saved variable %r is absent' % name)
        value = save_rows[name]
        if (not isinstance(value, (int, float)) or isinstance(value, bool)
                or not math.isfinite(value)):
            raise DialogueEntryError('saved variable %r is not finite numeric'
                                     % name)
        state[name] = float(value)
    if 'LastAnswer' not in save_rows:
        raise DialogueEntryError('saved variable LastAnswer is absent')
    answer = save_rows['LastAnswer']
    if (not isinstance(answer, (int, float)) or isinstance(answer, bool)
            or not math.isfinite(answer)):
        raise DialogueEntryError('saved variable LastAnswer is not finite numeric')
    state['LastAnswer'] = float(answer)
    state['LastPhrase'] = 0.0
    return state


def zemfira_graph(pak_scripts, member=ZEMFIRA_DIALOGUE_MEMBER):
    """Parse the exact packaged dialogue graph, or fail closed."""
    from cs_reader import CsError, read_cs

    raw = pak_scripts.read(member)
    try:
        parsed = read_cs(raw)
    except CsError as exc:
        # An unreadable packaged member must fail closed like every other
        # refused input: the reader raises CsError, which is not a
        # ValueError, so without this translation the refusal would escape
        # the callers' `except ValueError` and abort the session instead of
        # producing the visible error.
        raise DialogueEntryError(
            'the packaged dialogue graph could not be read: %s' % (exc,))
    if parsed.get('tier') != 'A':
        raise DialogueEntryError('dialogue graph is not a Tier-A stream')
    if parsed.get('end') != len(raw):
        raise DialogueEntryError('dialogue graph does not close exactly')
    if parsed.get('out_of_range_links'):
        raise DialogueEntryError('dialogue graph has out-of-range links')
    return parsed['nodes']


def zemfira_calculated_page(pak_scripts, save_rows, last_phrase=None,
                            last_answer=None, state_overrides=None,
                            party_members=()):
    """Calculate a Земфира page for an explicit dialogue state.

    The default state is the fresh entry: LastPhrase 0 with the persisted
    LastAnswer. A reply selection supplies the shown phrase and the selected
    reply key, which is how the native script state advances.

    party_members is the party roster of the session, so a party command
    measures its native result against the native party size.

    state_overrides carries the SESSION state of an earlier branch - the
    values the script wrote, not the persisted ones. The re-entry after the
    authored 900 reply must use them: the D143 root selects its party page
    by L23_zevfira_povtor == 4, and reseeding the persisted 10.0 would
    select the initial page instead. An override of an unknown variable, or
    a non-numeric one, fails closed.
    """
    from cs_dialogue import evaluate_supported_dialogue

    state = zemfira_entry_state(save_rows)
    if state_overrides:
        if not isinstance(state_overrides, dict):
            raise DialogueEntryError('session state overrides are not a mapping')
        for name, value in state_overrides.items():
            if name not in state:
                raise DialogueEntryError('session state override %r is not an '
                                         'entry input' % name)
            if (not isinstance(value, (int, float)) or isinstance(value, bool)
                    or not math.isfinite(value)):
                raise DialogueEntryError('session state override %r is not '
                                         'finite numeric' % name)
            state[name] = float(value)
    if last_phrase is not None:
        state['LastPhrase'] = float(last_phrase)
    if last_answer is not None:
        state['LastAnswer'] = float(last_answer)
    return evaluate_supported_dialogue(zemfira_graph(pak_scripts), state,
                                       party_members=party_members)


def zemfira_initial_page(pak_scripts, save_rows):
    """Calculate the Земфира initial page from the exact packaged graph.

    Returns the strict evaluator result: phrase_key, reply_keys and the
    calculated state. No reply is selected and no effect is applied.
    """
    return zemfira_calculated_page(pak_scripts, save_rows)


def page_text(pak_sdb, phrase_key, reply_keys):
    """Exact SDB text of the calculated page, in page order."""
    from sdb_text import phrase_by_key

    payload = pak_sdb.read('sdb\\dialogs\\dialogsphrases.sdb')
    return [(key, phrase_by_key(payload, key))
            for key in [phrase_key] + list(reply_keys)]


def _load_world(payload):
    from save_reader import load_world

    return load_world(payload)


def _save_rows_from_bytes(payload):
    from save_reader import load_vars, load_world

    _tag, world = load_world(payload)
    _count, rows = load_vars(world)
    return {name: value for name, value, _flags in rows}


def configured_area_save_rows(area_key='RL_5'):
    """The persisted variables of the unique configured save in one area.

    The RL_5 session is the slot whose BT_INFO area key is RL_5, so its
    persisted variables are the supported entry inputs. An absent or
    ambiguous area fails closed instead of falling back to another slot.
    """
    from save_browser import configured_save_slots

    matches = [slot for slot in configured_save_slots()
               if slot.saved_area_key == area_key]
    if len(matches) != 1:
        raise DialogueEntryError(
            'expected one configured %s save, found %d' % (area_key, len(matches)))
    path = (resolve_host_path('authoritative_zlato2', must_exist=True) / 'Saves'
            / matches[0].file_name)
    return _save_rows_from_bytes(path.read_bytes())


def _hero_skills(world):
    """Saved Hero skill slots (BT_HERO core dwords 11..42) or None."""
    try:
        from hero_core import parse_hero_core
        return tuple(int(v) for v in parse_hero_core(world)['skills'])
    except Exception:
        return None


def configured_area_hero_skills(area_key='RL_5'):
    """The saved Hero skill slots of one area's configured save.

    The REPUTATION writer's delta scaling (FUN_1400aa18 via FUN_1400cb64
    slots 2/3) reads these; a save without a readable hero core yields
    None and the writer simply does not scale.
    """
    from save_browser import configured_save_slots

    matches = [slot for slot in configured_save_slots()
               if slot.saved_area_key == area_key]
    if len(matches) != 1:
        raise DialogueEntryError(
            'expected one configured %s save, found %d' % (area_key, len(matches)))
    path = (resolve_host_path('authoritative_zlato2', must_exist=True) / 'Saves'
            / matches[0].file_name)
    _magic, world = _load_world(path.read_bytes())
    return _hero_skills(world)


def configured_area_save_inputs(area_key='RL_5'):
    """The persisted variables AND the hero's item counts of one area's save.

    The viewer's placed-dialogue join needs both: the variables the graph reads
    and the hero's item counts for `RS_GetItemCountI`. Both come from the same
    configured save, so a caller cannot mix two different sessions by accident.
    """
    from save_browser import configured_save_slots
    from pak_reader import Pak

    matches = [slot for slot in configured_save_slots()
               if slot.saved_area_key == area_key]
    if len(matches) != 1:
        raise DialogueEntryError(
            'expected one configured %s save, found %d' % (area_key, len(matches)))
    path = (resolve_host_path('authoritative_zlato2', must_exist=True) / 'Saves'
            / matches[0].file_name)
    from save_reader import load_vars

    payload = path.read_bytes()
    _magic, world = _load_world(payload)
    _count, rows = load_vars(world)
    sdb_pak = Pak(str(resolve_host_path('pak_data_dir', must_exist=True) / 'sdb.pak'))
    return rows, hero_item_counts(world, sdb_pak)


def configured_source_snapshot(area_key='L3_1', day_night=None,
                               days_from_beginning=None, random_seed=None,
                               *, save_dir=None):
    """One read of one configured save, with a stable payload identity."""
    import copy
    import hashlib
    import json
    from save_browser import configured_save_slots
    from save_reader import load_vars
    from pak_reader import Pak, shared_pak

    import os
    fault = os.environ.get('ZLATO2RE_TEST_SOURCE_FAULT')
    if fault == 'missing':
        raise DialogueEntryError('injected missing configured source')
    if fault == 'ambiguous':
        raise DialogueEntryError('injected ambiguous configured source')
    resolved = (configured_save_slots() if save_dir is None
                else configured_save_slots(save_dir))
    matches = [slot for slot in resolved
               if slot.saved_area_key == area_key]
    resolution_log = os.environ.get('ZLATO2RE_SOURCE_RESOLUTION_LOG')
    if resolution_log:
        with open(resolution_log, 'a', encoding='utf-8') as stream:
            stream.write('%d\n' % len(resolved))
    if len(matches) != 1:
        raise DialogueEntryError(
            'expected one configured %s save, found %d' % (area_key, len(matches)))
    if save_dir is None:
        save_dir = resolve_host_path('authoritative_zlato2', must_exist=True) / 'Saves'
    payload = (save_dir / matches[0].file_name).read_bytes()
    log = os.environ.get('ZLATO2RE_SOURCE_READ_LOG')
    if log:
        with open(log, 'a', encoding='utf-8') as stream:
            stream.write(hashlib.sha256(payload).hexdigest() + '\n')
    _magic, world = _load_world(payload)
    pak_root = resolve_host_path('pak_data_dir', must_exist=True)
    rows = load_vars(world)[1]
    counts = hero_item_counts(world, shared_pak(str(pak_root / 'sdb.pak')))
    if days_from_beginning is None or day_night is None:
        from date_epoch import _days_from_civil, day_night as _day_night
        from save_reader import load_info_clock
        _clock = load_info_clock(world)
        if days_from_beginning is None:
            days_from_beginning = float(
                _days_from_civil(_clock[0], _clock[1], _clock[2]))
        if day_night is None:
            day_night = _day_night(_clock[4], _clock[5], _clock[6])
    session = {
            'hero_sheet_parameters': hero_parameters(world),
            'item_grants': packaged_item_grants(
                shared_pak(str(pak_root / 'scripts.pak'))),
            'level_persons': level_person_names(
                shared_pak(str(pak_root / 'levels.pak'))),
            'dialog_enabled': {2: 100.0},
        'day_night': day_night,
        'days_from_beginning': days_from_beginning,
        'random_seed': random_seed,
    }
    save_identity = {
        'number': matches[0].number, 'file_name': matches[0].file_name,
        'area_key': matches[0].saved_area_key,
        'user_name': matches[0].user_name, 'caption': matches[0].caption,
        'row_tag': matches[0].row_tag, 'saved_time': matches[0].saved_time,
        'resolution_count': len(resolved),
    }
    identity = hashlib.sha256(payload).hexdigest()
    # The grants and level-person sets have process-randomized iteration order.
    derived = hashlib.sha256(json.dumps(
        {'save_identity': save_identity, 'identity': identity, 'rows': rows,
         'counts': counts, 'session': session}, sort_keys=True,
        ensure_ascii=False, default=sorted).encode('utf-8')).hexdigest()
    return {
        'identity': identity,
        'derived_identity': derived,
        'save_identity': save_identity,
        'file_name': matches[0].file_name,
        'rows': copy.deepcopy(rows),
        'counts': copy.deepcopy(counts),
        'session': copy.deepcopy(session),
        'hero_skills': _hero_skills(world),
    }


def configured_session_inputs(area_key='RL_5', day_night=None,
                             days_from_beginning=None, random_seed=None):
    """Every session input one configured save can supply, as call kwargs.

    The viewer's placed-dialogue join needs the same inputs the corpus harness
    uses, so they are assembled in one place: the Hero's saved sheet
    (`hero_parameters`), the packaged item-move census (`packaged_item_grants`),
    the level person table, the dialog flag and the caller's session values. A
    caller that supplies nothing still gets the save-derived parts and therefore
    cannot silently fall back to refusals the port has already solved.
    """
    from save_browser import configured_save_slots
    from pak_reader import Pak, shared_pak

    matches = [slot for slot in configured_save_slots()
               if slot.saved_area_key == area_key]
    if len(matches) != 1:
        raise DialogueEntryError(
            'expected one configured %s save, found %d' % (area_key, len(matches)))
    path = (resolve_host_path('authoritative_zlato2', must_exist=True) / 'Saves'
            / matches[0].file_name)
    payload = path.read_bytes()
    _magic, world = _load_world(payload)
    pak_root = resolve_host_path('pak_data_dir', must_exist=True)
    if days_from_beginning is None or day_night is None:
        from date_epoch import _days_from_civil, day_night as _day_night
        from save_reader import load_info_clock
        _clock = load_info_clock(world)
        if days_from_beginning is None:
            days_from_beginning = float(
                _days_from_civil(_clock[0], _clock[1], _clock[2]))
        if day_night is None:
            day_night = _day_night(_clock[4], _clock[5], _clock[6])
    return {
        'hero_sheet_parameters': hero_parameters(world),
        'item_grants': packaged_item_grants(shared_pak(str(pak_root / 'scripts.pak'))),
        'level_persons': level_person_names(shared_pak(str(pak_root / 'levels.pak'))),
        'dialog_enabled': {2: 100.0},
        'day_night': day_night,
        'days_from_beginning': days_from_beginning,
        'random_seed': random_seed,
    }


def zemfira_target_marker(camera):
    """The PORT_ONLY target marker of the registered Земфира actor.

    The marker carries the actor's retained native capture position and
    resolves it through the current camera, so it follows the viewport the
    same way a ground click does. It is a labelled viewer marker, not a
    native sprite, and it claims no native distance or hit geometry.
    """
    if not (isinstance(camera, (tuple, list)) and len(camera) == 2):
        raise DialogueEntryError('camera origin is not a pair')
    world_x, world_y = ZEMFIRA_CAPTURE_WORLD
    return {
        'entity_id': ZEMFIRA_ENTITY_ID,
        'resource': ZEMFIRA_RESOURCE,
        'display_name': ZEMFIRA_DISPLAY_NAME,
        'world_position': [world_x, world_y],
        'cell': list(ZEMFIRA_CAPTURE_CELL),
        'screen_point': [world_x - int(camera[0]), world_y - int(camera[1])],
        'hit_radius': ZEMFIRA_TARGET_HIT_RADIUS,
        'label': ZEMFIRA_TARGET_LABEL,
        'source': ZEMFIRA_CAPTURE_SOURCE,
        'policy': 'PORT_ONLY marker at the retained native capture position; '
                  'the live actor pose is not tracked and no native hit '
                  'geometry, distance or sprite is claimed.',
    }


def zemfira_target_hit(screen_x, screen_y, camera,
                        radius=ZEMFIRA_TARGET_HIT_RADIUS):
    """Whether a screen point falls inside the Zemfira target marker.

    The radius is a PORT_ONLY viewer hit region around the marker point.
    """
    marker = zemfira_target_marker(camera)
    target_x, target_y = marker['screen_point']
    if target_x < 0 or target_y < 0:
        return False
    if target_x >= ZEMFIRA_CAPTURE_VIEWPORT[0]:
        return False
    if target_y >= ZEMFIRA_CAPTURE_VIEWPORT[1]:
        return False
    return (abs(screen_x - target_x) <= radius
            and abs(screen_y - target_y) <= radius)
