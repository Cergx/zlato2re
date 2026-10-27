import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from automation.host_paths import resolve_host_path

PROJECT = resolve_host_path('project_root', must_exist=True).resolve()
if PROJECT != ROOT:
    raise SystemExit('smoke script root differs from configured project_root')
RUN_DIR = PROJECT / 'runs' / 'iteration1280-c064-kotar-transition'
PROTECTED = tuple(resolve_host_path(name, must_exist=True).resolve()
                  for name in ('authoritative_zlato2', 'authoritative_dxwnd',
                               'legacy_zlato2'))
if not RUN_DIR.is_relative_to(PROJECT) or any(
        RUN_DIR.is_relative_to(root) for root in PROTECTED):
    raise SystemExit('run output is outside the writable project root')
RUN_DIR.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(PROJECT / 'replay'))

from dialogue_delivery import DialogueDelivery
from game_clock import GameClock
from host_data import pak_data_dir
from input_play import (
    _calculated_kotar_page, _calculated_retained_kotar_repeat,
    _initial_kotar_page, _kotar_initial_world_inputs, _kotar_script_nodes)
from inventory import (
    bind_fresh_hero_current_owner, initialize_fresh_hero_inventory)
from kotar_session import (
    drain_calculated_quest_registrations, prepare_calculated_kotar_close)
from pak_reader import Pak
from quest_registration import DiaryRegistrations, QuestCatalog, QuestRegistrations

if 'tkinter' in sys.modules:
    raise SystemExit('Tk was imported during foreground-free session setup')

pak_root = Path(pak_data_dir())
paks = {
    name: Pak(pak_root / filename)
    for name, filename in (
        ('levels', 'levels.pak'), ('scripts', 'scripts.pak'),
        ('sdb', 'sdb.pak'), ('items', 'items.pak'))
}
nodes = _kotar_script_nodes(paks['levels'], paks['scripts'])
owner = bind_fresh_hero_current_owner(
    initialize_fresh_hero_inventory(
        paks['scripts'], paks['sdb'], paks['items'],
        world_level=0, rng_seed=1))
page = _initial_kotar_page(
    paks['levels'], paks['sdb'], 'l1_3', nodes,
    _kotar_initial_world_inputs(paks['scripts']),
    current_person_owner=owner, items_pak=paks['items'])
if page['keys'] != [0x40A2, 0x3551]:
    raise AssertionError('packaged initial page differs from supported entry')

def describe(phase, result):
    return {
        'phase': phase,
        'source': result['source'],
        'phrase_and_reply_ids': result['keys'],
        'resource_text': result['lines'],
        'generated_state': result['script_state'],
    }

pages = [describe('initial', page)]
delivery = DialogueDelivery(0, True)
delivery, _header = delivery.page(page['keys'][0], page['keys'][1:])
selected = []
terminal = None
for reply in (0x3551, 0x31AD, 0x31B4, 0x31B7, 0x31C9, 0x3583):
    if reply not in page['keys'][1:]:
        raise AssertionError('selected reply is not in the current generated page')
    calculated = _calculated_kotar_page(
        paks['levels'], paks['sdb'], 'l1_3', nodes, page,
        selected_reply_key=reply,
        current_person_owner=page['current_person_owner'],
        items_pak=paks['items'])
    selected.append(reply)
    if calculated['close_requested']:
        terminal = calculated
        break
    page = calculated
    delivery, _header = delivery.page(page['keys'][0], page['keys'][1:])
    pages.append(describe('reply', page))
if terminal is None or selected != [0x3551, 0x31AD, 0x31B4, 0x31B7, 0x31C9, 0x3583]:
    raise AssertionError('supported farewell route did not reach its close')

clock = GameClock.fresh(tick_ms=1000)
catalog = QuestCatalog.from_pak(paks['sdb'])
transition = prepare_calculated_kotar_close(
    admission='initial', delivery=delivery, calculated=terminal,
    clock=clock, quests=QuestRegistrations(), catalog=catalog, tick_ms=1000)
quests, diary, notifications = drain_calculated_quest_registrations(
    transition.quests, DiaryRegistrations())
rows = diary.storyline_rows(catalog)
if len(rows) != 1 or (rows[0].key, rows[0].date_text) != (482, '11.05.1124'):
    raise AssertionError('same-session dated road Journal row did not settle')
if transition.current_person_owner.current_owner.count_reference(1019) != 1:
    raise AssertionError('calculated farewell did not grant exactly one item1019')

repeat = _calculated_retained_kotar_repeat(
    paks['levels'], paks['sdb'], 'l1_3', nodes, transition.script_state,
    current_person_owner=transition.current_person_owner, items_pak=paks['items'])
repeat_delivery = DialogueDelivery(0, True)
repeat_delivery, _header = repeat_delivery.page(
    repeat['keys'][0], repeat['keys'][1:])
repeat_close = _calculated_kotar_page(
    paks['levels'], paks['sdb'], 'l1_3', nodes, repeat,
    selected_reply_key=0x321A,
    current_person_owner=transition.current_person_owner,
    items_pak=paks['items'])
repeat_transition = prepare_calculated_kotar_close(
    admission='retained_repeat', delivery=repeat_delivery,
    calculated=repeat_close, clock=transition.clock, quests=quests,
    catalog=catalog, tick_ms=1000)
repeat_quests, repeat_diary, repeat_notifications = (
    drain_calculated_quest_registrations(repeat_transition.quests, diary))
if (repeat_transition.script_state['Kotar_povtor'] != 2.0
        or repeat_transition.current_person_owner.current_owner.count_reference(1019) != 1
        or repeat_notifications or repeat_quests != quests
        or repeat_diary != diary):
    raise AssertionError('retained repeat changed the earned owner or Journal')

code_files = (
    'replay/input_play.py', 'replay/kotar_session.py',
    'replay/quest_registration.py', 'replay/inventory.py',
    'replay/cs_dialogue.py', 'replay/dialogue_delivery.py',
    'replay/game_clock.py')
result = {
    'iteration': 1280,
    'cycle': 'RE-C064',
    'scope': 'foreground-free calculated producer/transition smoke; not terminal consumer acceptance',
    'admission': 'PORT_ONLY/calculated L1_3 Kotar',
    'tk_module_imported': 'tkinter' in sys.modules,
    'native_process_started': False,
    'selected_reply_ids': selected,
    'resource_pages': pages,
    'close': {
        'admission_phase': transition.admission_phase,
        'delivery_generation': transition.delivery.generation,
        'owner_item1019_count': transition.current_person_owner.current_owner.count_reference(1019),
        'owner_money': transition.current_person_owner.current_owner.money,
        'pending_registration_count': transition.quests.notification_count,
        'drained_notifications': len(notifications),
        'quest_diary_roots_equal': quests.roots == diary.roots,
        'journal': [
            {'key': row.key, 'title': row.title,
             'descriptions': list(row.descriptions), 'date': row.date_text}
            for row in rows],
    },
    'retained_repeat': {
        'page': describe('retained_repeat', repeat),
        'close_state': repeat_transition.script_state,
        'item1019_count': repeat_transition.current_person_owner.current_owner.count_reference(1019),
        'new_notifications': len(repeat_notifications),
        'journal_unchanged': repeat_diary == diary,
    },
    'source_sha256': {
        name + '.pak': hashlib.sha256(pak.data).hexdigest()
        for name, pak in paks.items()},
    'code_sha256': {
        name: hashlib.sha256((PROJECT / name).read_bytes()).hexdigest()
        for name in code_files},
}
(RUN_DIR / 'acceptance.json').write_text(
    json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(result, ensure_ascii=False, indent=2))
