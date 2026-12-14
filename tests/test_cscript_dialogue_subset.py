"""Behavioral checks for the bounded l1_3 Kotar CScript slice."""
import copy
import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

from unittest.mock import patch
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from automation.host_paths import resolve_host_path
from cs_dialogue import (
    UnsupportedDialogueScript, _person_parameter_value,
    _write_person_parameter, evaluate_supported_dialogue)
from dialogue_delivery import DialogueDelivery
from game_clock import GameClock
from kotar_session import (
    drain_calculated_quest_registrations, prepare_calculated_kotar_close)
from quest_registration import (
    DiaryRegistrations, QuestCatalog, QuestRegistrations)
from input_play import (
    _anchor_calculated_kotar_page, _calculated_kotar_early_farewell_choice,
    _calculated_kotar_farewell_choice, _calculated_kotar_page,
    _calculated_retained_kotar_repeat,
    _kotar_dialogue_binding, _kotar_native_anchor_records,
    _kotar_script_nodes, _observed_kotar_pages, _initial_kotar_page,
    _kotar_initial_world_inputs, _kotar_initial_dismissal_ready,
    _kotar_initial_reentry_ready)
import input_play
from pak_reader import Pak
from inventory import (
    UnsupportedInventory, bind_fresh_hero_current_owner,
    initialize_fresh_hero_inventory)

def location_graph(word):
    def node(tag, value=None, text=None, links=None):
        return SimpleNamespace(tag=tag, f64=value, s=text, dword=links or {})
    def wrapper(left, right, after):
        return node(50, links={0x10: ('node', left), 0x14: ('node', right),
                               0x08: ('node', after), 0x0C: ('node', after)})
    return [
        wrapper(1, 2, 5), node(23, text=b'result'),
        node(48, float(0x07000008), links={0x18: ('node', 3), 0x1C: ('node', 4)}),
        node(22, text=b'L21_1'), node(24, float(word)),
        node(7, links={0x10: ('node', 6), 0x14: ('node', 7),
                       0x0C: ('node', 8), 0x08: ('node', 12)}),
        node(23, text=b'L21_1_state'), node(24, float(word & 0xffffffff)),
        wrapper(9, 10, 16), node(23, text=b'result'),
        node(48, float(0x01000004), links={0x18: ('node', 11)}), node(24, 111.0),
        wrapper(13, 14, 16), node(23, text=b'result'),
        node(48, float(0x01000004), links={0x18: ('node', 15)}), node(24, 222.0),
        node(49),
    ]


def predicate_graph(tag):
    def node(kind, value=None, text=None, links=None):
        return SimpleNamespace(tag=kind, f64=value, s=text, dword=links or {})
    def output(left, call):
        return node(50, links={0x10: ('node', left), 0x14: ('node', call),
                               0x08: ('node', 11), 0x0C: ('node', 11)})
    return [
        node(tag, links={0x10: ('node', 1), 0x14: ('node', 2),
                         0x0C: ('node', 3), 0x08: ('node', 7)}),
        node(23, text=b'L23_IvlisHome_HelpIvlis'), node(24, 7.0),
        output(4, 5), node(23, text=b'result'),
        node(48, float(0x01000004), links={0x18: ('node', 6)}), node(24, 111.0),
        output(8, 9), node(23, text=b'result'),
        node(48, float(0x01000004), links={0x18: ('node', 10)}), node(24, 222.0),
        node(49),
    ]


def or_graph(left_expected=7, right_expected=99, right_name=b'L23_IvlisHome_HelpIvlis'):
    """A graph whose entry is a native tag-0 OR node over two comparisons."""
    nodes = []

    def add(node):
        nodes.append(node)
        return len(nodes) - 1

    def node(kind, value=None, text=None, links=None):
        return SimpleNamespace(tag=kind, f64=value, s=text, dword=links or {})

    or_index = add(node(0))

    def compare(expected, name):
        name_index = add(node(23, text=name))
        number_index = add(node(24, float(expected)))
        return add(node(7, links={0x10: ('node', name_index),
                                  0x14: ('node', number_index)}))

    def say(key):
        result_index = add(node(23, text=b'result'))
        argument_index = add(node(24, float(key)))
        call_index = add(node(48, float(0x01000004),
                              links={0x18: ('node', argument_index)}))
        wrapper_index = add(node(50))
        nodes[wrapper_index].dword.update({0x10: ('node', result_index),
                                           0x14: ('node', call_index)})
        return wrapper_index

    left = compare(left_expected, b'L23_IvlisHome_HelpIvlis')
    right = compare(right_expected, right_name)
    true_branch = say(111)
    false_branch = say(222)
    nodes[or_index].dword.update({0x10: ('node', left), 0x14: ('node', right),
                                   0x0C: ('node', true_branch),
                                   0x08: ('node', false_branch)})
    return nodes


class TestKotarCscriptSubset(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = resolve_host_path('pak_data_dir', must_exist=True)
        cls.levels = Pak(data / 'levels.pak')
        cls.scripts = Pak(data / 'scripts.pak')
        cls.sdb = Pak(data / 'sdb.pak')
        cls.items = Pak(data / 'items.pak')
        cls.binding = _kotar_dialogue_binding(cls.levels, cls.scripts)
        cls.nodes = _kotar_script_nodes(cls.levels, cls.scripts)
        cls.pages = _observed_kotar_pages(cls.levels, cls.sdb, 'l1_3')
        cls.native = json.loads(
            (ROOT / 'evidence' / 'client-dialogue-cs-20261004.json')
            .read_text(encoding='utf-8')
        )['RUNTIME_ITERATION762_CSCRIPT_D_SAY_TYPE12_SOURCE']['runtime']['host_type12']

    def test_authored_actor_reference_matches_guarded_core_trigger_and_exact_asset(self):
        binding = self.binding
        self.assertEqual(binding['actor_resource'], 'L1_3.P1_Kotar')
        self.assertEqual(binding['caller_target'], binding['actor_resource'])
        self.assertEqual(binding['caller_key'].casefold(),
                         binding['dialogue_key'].casefold())
        self.assertEqual(binding['caller'],
                         'levels\\single\\l1_3\\scripts\\core.scr')
        self.assertEqual(binding['script_resource'],
                         input_play._KOTAR_CSCRIPT_RESOURCE)
        self.assertEqual(binding['resolution'], 'path')
        self.assertEqual(binding['admission'], 'PORT_ONLY')

    def test_actor_reference_and_trigger_mutations_fail_closed_before_consumer(self):
        class Overlay:
            def __init__(self, base, overrides):
                self.base = base
                self.entries = base.entries
                self.by_name = base.by_name
                self.overrides = overrides

            def read(self, name):
                return (self.overrides[name] if name in self.overrides
                        else self.base.read(name))

        sef_name = 'levels\\single\\l1_3\\l1_3.sef'
        sef = self.levels.read(sef_name)
        old_key = b'l1_1\\l1_3.p1_kotar.d1.age'
        self.assertIn(old_key, sef)
        changed_sef = sef.replace(old_key, b'l1_1\\unsupported.age', 1)
        self.assertNotEqual(changed_sef, sef)
        with self.assertRaises(ValueError):
            _kotar_dialogue_binding(
                Overlay(self.levels, {sef_name: changed_sef}), self.scripts)

        core_name = self.binding['caller']
        core = self.levels.read(core_name)
        old_call_key = b'L1_1\\L1_3.P1_Kotar.D1.age'
        self.assertIn(old_call_key, core)
        changed_core = core.replace(
            old_call_key, b'l1_1\\unsupported.age', 1)
        self.assertNotEqual(changed_core, core)
        with self.assertRaises(ValueError):
            _kotar_dialogue_binding(
                Overlay(self.levels, {core_name: changed_core}), self.scripts)

    def test_initial_compiled_page_matches_independent_native_header(self):
        import struct
        from dialogue_delivery import DialogueDelivery
        inputs = _kotar_initial_world_inputs(self.scripts)
        before = dict(inputs)
        page = _initial_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, inputs)
        self.assertEqual(page['keys'], self.pages[0]['keys'])
        delivery, header = DialogueDelivery(0, True).page(
            page['keys'][0], page['keys'][1:])
        self.assertEqual(header, self.pages[0]['record'][:12])
        self.assertEqual(struct.unpack_from('<I', header)[0], 1)
        self.assertTrue(delivery.active)
        self.assertEqual(inputs, before)
        self.assertEqual(page['script_state'], before)
        self.assertFalse(page['close_requested'])

    def test_initial_kotar_dismissal_requires_live_unsel_effect_free_page(self):
        from dialogue_delivery import DialogueDelivery
        from interaction import DialoguePresentation
        owner = object()
        page = {
            'source': 'CSCRIPT_CALCULATED',
            'selected_reply_key': None,
            'state_writes': (),
            'item_commands': (),
            'deferred_commands': (),
            'party_commands': (),
            'policy_commands': (),
            'close_requested': False,
            'current_person_owner': owner,
        }
        state = {
            'done': False, 'scene_changed': False, 'walking': False,
            'dialogue_admission': 'initial', 'dialogue_index': 0,
            'dialogue_page_kind': 'calculated', 'dialogue_page': page,
            'dialogue_reply_selected': False,
            'dialogue_delivery': DialogueDelivery(1, True),
            'current_person_owner': owner,
        }
        presentation = DialoguePresentation(1, content=page)
        self.assertTrue(_kotar_initial_dismissal_ready(
            'L1_3', state, presentation))
        self.assertFalse(_kotar_initial_dismissal_ready(
            'L1_2', state, presentation))
        for key, value in (
                ('dialogue_admission', 'closed_initial'),
                ('dialogue_index', 1),
                ('dialogue_reply_selected', True),
                ('scene_changed', True),
                ('walking', True),
                ('dialogue_delivery', DialogueDelivery(2, True))):
            with self.subTest(key=key, value=value):
                self.assertFalse(_kotar_initial_dismissal_ready(
                    'L1_3', {**state, key: value}, presentation))
        with_effect = {**page, 'deferred_commands': ({'reference': 'road'},)}
        self.assertFalse(_kotar_initial_dismissal_ready(
            'L1_3', {**state, 'dialogue_page': with_effect},
            DialoguePresentation(1, content=with_effect)))

    def test_dismissed_initial_reentry_requires_closed_synchronized_delivery(self):
        import struct
        from dialogue_delivery import DialogueDelivery
        from interaction import DialoguePresentation
        page = {'phrase': 0x40A2}
        presentation = DialoguePresentation(1, content=page)
        retired, clear = DialogueDelivery(1, True).dismiss_port_only()
        self.assertEqual(struct.unpack('<III', clear), (2, 0, 0))
        self.assertEqual(presentation.receive(
            clear, lambda _record: self.fail('clear must not resolve content')),
            'CLEARED')
        state = {
            'done': False, 'scene_changed': False, 'walking': False,
            'dialogue_admission': 'dismissed_initial',
            'dialogue_index': None, 'dialogue_page_kind': None,
            'dialogue_page': None, 'dialogue_reply_selected': False,
            'dialogue_delivery': retired,
        }
        self.assertTrue(_kotar_initial_reentry_ready(
            'l1_3', state, presentation))
        self.assertFalse(_kotar_initial_reentry_ready(
            'l1_3', {**state, 'dialogue_delivery': DialogueDelivery(2, True)},
            presentation))
        self.assertFalse(_kotar_initial_reentry_ready(
            'l1_3', state, DialoguePresentation(1, content=page)))

    def test_initial_entry_does_not_default_missing_world_inputs(self):
        inputs = _kotar_initial_world_inputs(self.scripts)
        for name in inputs:
            with self.subTest(missing=name), self.assertRaises(UnsupportedDialogueScript):
                _initial_kotar_page(
                    self.levels, self.sdb, 'l1_3', self.nodes,
                    {key: value for key, value in inputs.items() if key != name})

    def test_packaged_initial_inputs_reject_missing_ambiguous_or_invalid_ints(self):
        names = ('L23_IvlisHome_HelpIvlis', 'Kotar_povtor',
                 'L1_Svetlograd_n1_GetWeapon')
        declarations = ['int %s %s' % (name, value)
                        for name, value in zip(names, (-2147483648, 7, 2147483647))]
        def load(lines):
            archive = SimpleNamespace(
                read=lambda resource: ('\r\n'.join(lines)).encode('cp1251'))
            return _kotar_initial_world_inputs(archive)
        self.assertEqual(load(declarations),
                         dict(zip(names, (-2147483648.0, 7.0, 2147483647.0))))
        invalid = [
            declarations[1:],
            declarations + [declarations[0]],
            ['float %s 0' % names[0]] + declarations[1:],
            ['int %s 2147483648' % names[0]] + declarations[1:],
            ['int %s -2147483649' % names[0]] + declarations[1:],
            ['int %s 1.5' % names[0]] + declarations[1:],
        ]
        for lines in invalid:
            with self.subTest(declarations=lines), self.assertRaises(ValueError):
                load(lines)

    def test_strict_numeric_predicates_preserve_equality_boundary(self):
        for tag, cases in ((11, ((6,111),(7,222),(8,222))),
                           (10, ((6,222),(7,222),(8,111)))):
            for actual, phrase in cases:
                with self.subTest(tag=tag,actual=actual):
                    result=evaluate_supported_dialogue(predicate_graph(tag), {
                        'LastPhrase':0, 'LastAnswer':0,
                        'L23_IvlisHome_HelpIvlis':actual})
                    self.assertEqual(result['phrase_key'],phrase)
            with self.assertRaises(UnsupportedDialogueScript):
                evaluate_supported_dialogue(predicate_graph(tag), {
                    'LastPhrase':0, 'LastAnswer':0,
                    'L23_IvlisHome_HelpIvlis':float('nan')})

    def test_or_arm_evaluates_both_operands_and_takes_the_true_branch(self):
        state = {'LastPhrase': 0, 'LastAnswer': 0}
        with self.assertRaises(UnsupportedDialogueScript):
            evaluate_supported_dialogue(or_graph(), state)
        result = evaluate_supported_dialogue(
            or_graph(), {**state, 'L23_IvlisHome_HelpIvlis': 99.0})
        self.assertEqual(result['phrase_key'], 111)
        result = evaluate_supported_dialogue(
            or_graph(), {**state, 'L23_IvlisHome_HelpIvlis': 6.0})
        self.assertEqual(result['phrase_key'], 222)

    def test_or_does_not_read_unsupported_right_operand_when_left_true(self):
        nodes = or_graph(right_name=b'UnrecoveredVariable')
        state = {'LastPhrase': 0, 'LastAnswer': 0,
                 'L23_IvlisHome_HelpIvlis': 7.0}
        self.assertEqual(evaluate_supported_dialogue(nodes, state)['phrase_key'], 111)
        with self.assertRaises(UnsupportedDialogueScript):
            evaluate_supported_dialogue(nodes, {**state,
                                                'L23_IvlisHome_HelpIvlis': 6.0})

    def test_and_does_not_read_unsupported_right_operand_when_left_false(self):
        nodes=predicate_graph(11)
        nodes.extend((nodes[0], SimpleNamespace(
            tag=7,f64=None,s=None,dword={0x10:('node',14),0x14:('node',15)}),
            SimpleNamespace(tag=23,f64=None,s=b'UnrecoveredVariable',dword={}),
            SimpleNamespace(tag=24,f64=0.0,s=None,dword={})))
        nodes[0]=SimpleNamespace(tag=2,f64=None,s=None,dword={
            0x10:('node',12),0x14:('node',13),0x0C:('node',3),0x08:('node',7)})
        state={'LastPhrase':0,'LastAnswer':0,'L23_IvlisHome_HelpIvlis':7}
        self.assertEqual(evaluate_supported_dialogue(nodes,state)['phrase_key'],222)
        with self.assertRaises(UnsupportedDialogueScript):
            evaluate_supported_dialogue(nodes,{**state,'L23_IvlisHome_HelpIvlis':6})

    def test_compiled_graph_calculates_independent_native_stage1_keys(self):
        page = _calculated_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, self.pages[0])
        expected = [int(self.native['phrase_key'], 0)] + [
            int(key, 0) for key in self.native['reply_keys']]
        self.assertEqual(page['keys'], expected)
        self.assertEqual(page['keys'], self.pages[1]['keys'])
        self.assertTrue(all(text for text in page['lines']))
        # Calculated script state uses explicit input state and the compiled
        # graph; it is not copied from the captured Type12 record.
        self.assertEqual(page['source'], 'CSCRIPT_CALCULATED')
        self.assertEqual(page['audio_commands'], ('Kotar\\tak_vot.ogg',))
        self.assertEqual(page['audio_playbacks'], ())
        self.assertEqual(page['state_writes'], (('Kotar_povtor', 1.0),))
        self.assertEqual(page['script_state'], {'Kotar_povtor': 1.0})

    def test_supported_state_write_is_local_to_the_calculation(self):
        initial = {'LastPhrase': 0x40A2, 'LastAnswer': 0x3551}
        result = evaluate_supported_dialogue(self.nodes, initial)
        self.assertEqual(
            result['state_writes'], (('Kotar_povtor', 1.0),))
        self.assertEqual(result['state']['Kotar_povtor'], 1.0)
        self.assertEqual(initial, {'LastPhrase': 0x40A2, 'LastAnswer': 0x3551})

    def test_each_explicit_reply_id_matches_native_anchored_output(self):
        stage1 = _calculated_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, self.pages[0])
        anchors = _kotar_native_anchor_records(self.pages)

        farewell = _calculated_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, stage1,
            selected_reply_key=0x3AAD)
        farewell_page, farewell_anchor = _anchor_calculated_kotar_page(
            farewell, anchors)
        self.assertEqual(farewell_page['keys'], [0x3B2F, 0x3583])
        self.assertEqual(farewell_anchor['source'],
                         'native farewell screenshot fixture')
        self.assertEqual(farewell_page['display_keys'], [0x3B2F, 0x3583])
        self.assertEqual(len(farewell_page['lines']), 2)
        self.assertIn('Вертас', farewell_page['lines'][0])
        self.assertNotIn('%%HeroName', farewell_page['lines'][0])

        branch = _calculated_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, stage1,
            selected_reply_key=0x31AD)
        branch_page, branch_anchor = _anchor_calculated_kotar_page(
            branch, anchors)
        self.assertEqual(branch_page['keys'], [0x31B3, 0x31B4, 0x3AAD])
        self.assertEqual(branch_anchor['source'],
                         'captured Kotar stage-2 verified reply')
        self.assertEqual(branch_page['display_keys'], [0x31B3, 0x31B4])
        self.assertEqual(branch_page['lines'], self.pages[2]['lines'])
        self.assertEqual(branch_page['script_state'], {'Kotar_povtor': 1.0})

    def test_native_31b4_output_displays_rows_but_only_31b7_is_selectable(self):
        stage1 = _calculated_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, self.pages[0])
        anchors = _kotar_native_anchor_records(self.pages)
        stage2 = _calculated_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, stage1,
            selected_reply_key=0x31AD)
        stage2_page, stage2_anchor = _anchor_calculated_kotar_page(
            stage2, anchors)
        self.assertEqual(stage2_anchor['viewer_index'], 2)
        self.assertEqual(stage2_page['display_keys'], [0x31B3, 0x31B4])

        stage3 = _calculated_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, stage2_page,
            selected_reply_key=0x31B4)
        stage3_page, stage3_anchor = _anchor_calculated_kotar_page(
            stage3, anchors)
        self.assertEqual(stage3['keys'], [0x52, 0x31B7, 0x3AAD])
        self.assertEqual(stage3_anchor['source'],
                         'captured Kotar phrase 0x52 with visible reply rows')
        self.assertIsNone(self.pages[3]['selected_reply_key'])
        self.assertEqual(stage3_page['display_keys'], [0x52, 0x31B7, 0x3AAD])
        self.assertEqual(stage3_page['lines'], self.pages[3]['lines'])
        self.assertEqual(stage3_page['selectable_keys'], [0x31B7])

    def test_early_farewell_is_calculated_only_at_both_resource_contexts(self):
        anchors = _kotar_native_anchor_records(self.pages)
        fresh_owner = bind_fresh_hero_current_owner(
            initialize_fresh_hero_inventory(
                self.scripts, self.sdb, self.items, world_level=0, rng_seed=1))
        initial = _initial_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes,
            _kotar_initial_world_inputs(self.scripts),
            current_person_owner=fresh_owner, items_pak=self.items)
        stage1 = _calculated_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, initial,
            selected_reply_key=0x3551,
            current_person_owner=initial['current_person_owner'],
            items_pak=self.items)
        stage2 = _calculated_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, stage1,
            selected_reply_key=0x31AD,
            current_person_owner=stage1['current_person_owner'],
            items_pak=self.items)
        stage2_page, stage2_anchor = _anchor_calculated_kotar_page(
            stage2, anchors)
        choice_a, port_anchor_a = _calculated_kotar_early_farewell_choice(
            stage2, stage2_page, stage2_anchor)
        self.assertEqual(choice_a['display_keys'], [0x31B3, 0x31B4, 0x3AAD])
        self.assertEqual(choice_a['selectable_keys'], [0x31B4, 0x3AAD])
        self.assertEqual(choice_a['calculated_only_selectable_keys'], [0x3AAD])
        self.assertEqual(choice_a['calculated_only_early_farewell_context'], 0x31B3)
        self.assertEqual(choice_a['lines'][2], stage2['lines'][2])
        self.assertEqual(port_anchor_a['selectable_keys'], [0x31B4, 0x3AAD])

        stage3 = _calculated_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, stage2_page,
            selected_reply_key=0x31B4,
            current_person_owner=stage2_page['current_person_owner'],
            items_pak=self.items)
        stage3_page, stage3_anchor = _anchor_calculated_kotar_page(
            stage3, anchors)
        choice_b, port_anchor_b = _calculated_kotar_early_farewell_choice(
            stage3, stage3_page, stage3_anchor)
        self.assertEqual(choice_b['display_keys'], [0x52, 0x31B7, 0x3AAD])
        self.assertEqual(choice_b['selectable_keys'], [0x31B7, 0x3AAD])
        self.assertEqual(choice_b['calculated_only_selectable_keys'], [0x3AAD])
        self.assertEqual(choice_b['calculated_only_early_farewell_context'], 0x52)
        self.assertEqual(choice_b['lines'], stage3_page['lines'])
        self.assertEqual(port_anchor_b['selectable_keys'], [0x31B7, 0x3AAD])

        original_stage2_state = copy.deepcopy(stage2['script_state'])
        original_stage2_owner = copy.deepcopy(
            stage2['current_person_owner'].current_owner)
        original_stage2_deferred = copy.deepcopy(
            stage2.get('deferred_commands', ()))
        changed_state_page = {
            **stage2_page,
            'script_state': {**stage2['script_state'], 'Kotar_povtor': 0.0},
        }
        with self.assertRaises(ValueError):
            _calculated_kotar_early_farewell_choice(
                stage2, changed_state_page, stage2_anchor)
        with self.assertRaises(ValueError):
            _calculated_kotar_page(
                self.levels, self.sdb, 'l1_3', self.nodes, stage2_page,
                selected_reply_key=0xDEAD,
                current_person_owner=stage2['current_person_owner'],
                items_pak=self.items)
        with self.assertRaises(ValueError):
            _calculated_kotar_early_farewell_choice(
                stage2, stage2_page,
                {**stage2_anchor, 'viewer_index': stage3_anchor['viewer_index']})
        self.assertEqual(stage2['script_state'], original_stage2_state)
        self.assertEqual(
            stage2['current_person_owner'].current_owner, original_stage2_owner)
        self.assertEqual(
            stage2.get('deferred_commands', ()), original_stage2_deferred)
        branch_a = _calculated_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, choice_a,
            selected_reply_key=0x3AAD,
            current_person_owner=choice_a['current_person_owner'],
            items_pak=self.items)
        branch_b = _calculated_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, choice_b,
            selected_reply_key=0x3AAD,
            current_person_owner=choice_b['current_person_owner'],
            items_pak=self.items)
        for branch in (branch_a, branch_b):
            self.assertEqual(branch['keys'], [0x3B2F, 0x3583])
            self.assertEqual(branch['source'], 'CSCRIPT_CALCULATED')
            self.assertFalse(branch['state_writes'])
            self.assertFalse(branch['item_commands'])
            self.assertFalse(branch['deferred_commands'])
            self.assertFalse(branch['close_requested'])
            self.assertEqual(
                branch['current_person_owner'].current_owner.count_reference(1019), 0)
        for field in ('keys', 'lines', 'script_state', 'state_writes',
                      'item_commands', 'deferred_commands', 'close_requested'):
            self.assertEqual(branch_a[field], branch_b[field], field)

        terminal_pages = []
        for branch in (branch_a, branch_b):
            farewell_page, farewell_anchor = _anchor_calculated_kotar_page(
                branch, anchors)
            self.assertNotIn(0x3583, farewell_anchor['selectable_keys'])
            farewell_choice = _calculated_kotar_farewell_choice(
                self.levels, self.sdb, 'l1_3', self.nodes, farewell_page,
                items_pak=self.items)
            terminal = _calculated_kotar_page(
                self.levels, self.sdb, 'l1_3', self.nodes, farewell_choice,
                selected_reply_key=0x3583,
                current_person_owner=branch['current_person_owner'],
                items_pak=self.items)
            self.assertTrue(terminal['close_requested'])
            self.assertEqual(terminal['keys'], [])
            self.assertEqual(
                terminal['script_state']['L1_Svetlograd_s1_MainQuest'], 1.0)
            self.assertEqual(
                terminal['script_state']['L1_Svetlograd_n1_GetWeapon'], 0.0)
            self.assertEqual(
                terminal['current_person_owner'].current_owner.count_reference(1019), 1)
            self.assertEqual(terminal['current_person_owner'].current_owner.money, 1000)
            self.assertEqual([
                (command['command_id'], command['reference'],
                 command.get('stage_reference'))
                for command in terminal['deferred_commands']], [
                    (0x07000004, 'road', None),
                    (0x07000001, 'road', 'road_1')])
            terminal_pages.append(terminal)
        for field in ('keys', 'lines', 'script_state', 'state_writes',
                      'item_commands', 'deferred_commands', 'close_requested'):
            self.assertEqual(terminal_pages[0][field], terminal_pages[1][field], field)
        self.assertEqual(
            terminal_pages[0]['current_person_owner'].current_owner,
            terminal_pages[1]['current_person_owner'].current_owner)

    def test_calculated_farewell_grants_item_and_retains_pending_quests(self):
        anchors = _kotar_native_anchor_records(self.pages)
        stage1 = _calculated_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, self.pages[0])
        stage2 = _calculated_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, stage1,
            selected_reply_key=0x31AD)
        stage2_page, _ = _anchor_calculated_kotar_page(stage2, anchors)
        stage3 = _calculated_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, stage2_page,
            selected_reply_key=0x31B4)
        stage3_page, _ = _anchor_calculated_kotar_page(stage3, anchors)

        stage4 = _calculated_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, stage3_page,
            selected_reply_key=0x31B7)
        stage4_page, stage4_anchor = _anchor_calculated_kotar_page(
            stage4, anchors)
        self.assertEqual(stage4_page['keys'], [0x2A75, 0x31C9])
        self.assertEqual(stage4_anchor['viewer_index'], 4)
        self.assertEqual(stage4_page['selectable_keys'], [0x31C9])

        stage5 = _calculated_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, stage4_page,
            selected_reply_key=0x31C9)
        stage5_page, stage5_anchor = _anchor_calculated_kotar_page(
            stage5, anchors)
        self.assertEqual(stage5_page['keys'], [0x31CA, 0x3583])
        self.assertEqual(stage5_anchor['viewer_index'], 5)
        self.assertEqual(stage5_page['selectable_keys'], [0x3583])

        before = bind_fresh_hero_current_owner(
            initialize_fresh_hero_inventory(
                self.scripts, self.sdb, self.items, world_level=0, rng_seed=1))
        for unbound_owner in (None, before.current_owner):
            with self.assertRaises(UnsupportedInventory):
                _calculated_kotar_page(
                    self.levels, self.sdb, 'l1_3', self.nodes, stage5_page,
                    selected_reply_key=0x3583,
                    current_person_owner=unbound_owner, items_pak=self.items)
        self.assertEqual(before.current_owner.count_reference(1019), 0)
        terminal = _calculated_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, stage5_page,
            selected_reply_key=0x3583, current_person_owner=before, items_pak=self.items)
        self.assertEqual(terminal['script_state']['L1_Svetlograd_s1_MainQuest'], 1.0)
        self.assertTrue(terminal['close_requested'])
        self.assertEqual(terminal['keys'], [])
        after = terminal['current_person_owner']
        self.assertEqual(before.current_owner.count_reference(1019), 0)
        self.assertEqual(after.current_owner.count_reference(1019), 1)
        self.assertEqual(
            (before.current_owner.money, after.current_owner.money), (1000, 1000))
        self.assertEqual(
            after.current_owner.rng_state_after_fill,
            before.current_owner.rng_state_after_fill)
        self.assertEqual([
            (command['command_id'], command['reference'],
             command.get('stage_reference'))
            for command in terminal['deferred_commands']], [
                (0x07000004, 'road', None),
                (0x07000001, 'road', 'road_1')])
        self.assertNotIn('quest_state', terminal['script_state'])

    def test_retained_repeat_is_resource_calculated_and_reuses_only_retained_state(self):
        before = bind_fresh_hero_current_owner(
            initialize_fresh_hero_inventory(
                self.scripts, self.sdb, self.items, world_level=0, rng_seed=1))
        initial = _initial_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes,
            _kotar_initial_world_inputs(self.scripts),
            current_person_owner=before, items_pak=self.items)
        first = _calculated_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, initial,
            selected_reply_key=0x3551,
            current_person_owner=initial['current_person_owner'], items_pak=self.items)
        second = _calculated_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, first,
            selected_reply_key=0x3AAD,
            current_person_owner=first['current_person_owner'], items_pak=self.items)
        farewell_page, farewell_anchor = _anchor_calculated_kotar_page(
            second, _kotar_native_anchor_records(self.pages))
        self.assertEqual(farewell_page['keys'], [0x3B2F, 0x3583])
        self.assertNotIn(0x3583, farewell_anchor['selectable_keys'])
        farewell_choice = _calculated_kotar_farewell_choice(
            self.levels, self.sdb, 'l1_3', self.nodes, farewell_page,
            items_pak=self.items)
        self.assertEqual(farewell_choice['selectable_keys'], [0x3583])
        self.assertEqual(
            farewell_choice['calculated_only_selectable_keys'], [0x3583])
        farewell = _calculated_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, farewell_choice,
            selected_reply_key=0x3583,
            current_person_owner=second['current_person_owner'], items_pak=self.items)
        retained_person_owner = farewell['current_person_owner']
        retained_state = farewell['script_state']
        self.assertTrue(farewell['close_requested'])
        self.assertEqual(retained_state, {
            'L1_Svetlograd_n1_GetWeapon': 0.0,
            'Kotar_povtor': 1.0,
            'L23_IvlisHome_HelpIvlis': 0.0,
            'L1_Svetlograd_s1_MainQuest': 1.0,
        })
        self.assertEqual(retained_person_owner.current_owner.count_reference(1019), 1)

        with patch.object(
                input_play, '_anchor_calculated_kotar_page',
                side_effect=AssertionError('native anchor must not supply repeat page')):
            repeat = _calculated_retained_kotar_repeat(
                self.levels, self.sdb, 'l1_3', self.nodes, retained_state,
                current_person_owner=retained_person_owner, items_pak=self.items)
        self.assertEqual(repeat['keys'], [0x3203, 0x321A])
        self.assertEqual(repeat['lines'], ['Не задерживайся здесь. ', 'Да, учитель...'])
        self.assertEqual(repeat['state_writes'], ())
        self.assertEqual(repeat['item_commands'], ())
        self.assertEqual(repeat['deferred_commands'], ())
        self.assertIs(repeat['current_person_owner'], retained_person_owner)
        self.assertEqual(repeat['selectable_keys'], [0x321A])
        self.assertTrue(repeat['repeat_reply_resource_calculated'])

        reply = _calculated_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, repeat,
            selected_reply_key=0x321A,
            current_person_owner=retained_person_owner,
            items_pak=self.items)
        self.assertTrue(reply['close_requested'])
        self.assertEqual(reply['script_state']['Kotar_povtor'], 2.0)
        self.assertEqual(reply['item_commands'], ())
        self.assertEqual(reply['deferred_commands'], ())
        self.assertIs(reply['current_person_owner'], retained_person_owner)
        self.assertEqual(retained_person_owner.current_owner.count_reference(1019), 1)
        self.assertEqual(reply['script_state']['L1_Svetlograd_s1_MainQuest'], 1.0)
        self.assertEqual(reply['script_state']['L1_Svetlograd_n1_GetWeapon'], 0.0)
        self.assertEqual(reply['script_state']['L23_IvlisHome_HelpIvlis'], 0.0)

    def test_retained_repeat_rejects_a_non_farewell_state(self):
        state = _kotar_initial_world_inputs(self.scripts)
        with self.assertRaisesRegex(ValueError, 'farewell boundary'):
            _calculated_retained_kotar_repeat(
                self.levels, self.sdb, 'l1_3', self.nodes, state,
                current_person_owner=bind_fresh_hero_current_owner(
                    initialize_fresh_hero_inventory(
                        self.scripts, self.sdb, self.items,
                        world_level=0, rng_seed=1)),
                items_pak=self.items)
    def test_unoffered_user_reply_is_rejected(self):
        stage1 = _calculated_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, self.pages[0])
        with self.assertRaisesRegex(ValueError, 'not offered'):
            _calculated_kotar_page(
                self.levels, self.sdb, 'l1_3', self.nodes, stage1,
                selected_reply_key=0xBEEF)

    def test_unknown_state_predicate_is_rejected(self):
        nodes = copy.deepcopy(self.nodes)
        nodes[2].s = b'UnrecoveredVariable'
        with self.assertRaisesRegex(UnsupportedDialogueScript, 'state variable'):
            evaluate_supported_dialogue(
                nodes, {'LastPhrase': 0x40A2, 'LastAnswer': 0x3551})

    def test_unknown_command_is_rejected(self):
        nodes = copy.deepcopy(self.nodes)
        mutated = 0
        for node in nodes:
            if node.tag != 50:
                continue
            left_index = node.dword.get(0x10)
            right_index = node.dword.get(0x14)
            if not (isinstance(left_index, tuple) and isinstance(right_index, tuple)):
                continue
            left, right = nodes[left_index[1]], nodes[right_index[1]]
            if (left.tag == 23 and left.s == b'result' and right.tag == 48
                    and right.f64 == float(0x01000004)):
                right.f64 = float(0x01000009)
                mutated += 1
        self.assertGreater(mutated, 0, 'compiled graph has no D_Say command to mutate')
        with self.assertRaisesRegex(UnsupportedDialogueScript, 'unsupported command'):
            evaluate_supported_dialogue(
                nodes, {'LastPhrase': 0x40A2, 'LastAnswer': 0x3551})

    def test_missing_dialogue_state_is_rejected(self):
        with self.assertRaisesRegex(UnsupportedDialogueScript, 'LastAnswer'):
            evaluate_supported_dialogue(self.nodes, {'LastPhrase': 0x40A2})

    def test_quest_complete_is_deferred_without_mutating_vm_inputs(self):

        def node(tag, f64=None, text=None, links=None):
            return SimpleNamespace(
                tag=tag, f64=f64, s=text, dword=links or {})

        nodes = [
            node(50, links={
                0x10: ('node', 1), 0x14: ('node', 2),
                0x0C: ('node', 3), 0x08: ('node', 3)}),
            node(23, text=b'result'),
            node(48, f64=float(0x07000000),
                 links={0x18: ('node', 4), 0x1C: 0}),
            node(50, links={
                0x10: ('node', 5), 0x14: ('node', 6),
                0x0C: ('node', 7), 0x08: ('node', 7)}),
            node(22, text=b'armor'),
            node(23, text=b'result'),
            node(48, f64=float(0x01000004),
                 links={0x18: ('node', 8), 0x1C: 0}),
            node(49, links={0x0C: 0}),
            node(24, f64=float(0x40A2)),
        ]
        initial = {'LastPhrase': 0x31AD, 'LastAnswer': 0x3551}
        result = evaluate_supported_dialogue(nodes, initial)
        self.assertEqual(result['phrase_key'], 0x40A2)
        self.assertEqual(result['deferred_commands'], ({
            'command_id': 0x07000000,
            'reference': 'armor',
        },))
        self.assertEqual(result['state_writes'], ())
        self.assertNotIn('quest_state', result['state'])
        self.assertEqual(initial, {'LastPhrase': 0x31AD, 'LastAnswer': 0x3551})

        nodes[4].s = b'\xE9'
        with self.assertRaisesRegex(
                UnsupportedDialogueScript, 'reference is not ASCII'):
            evaluate_supported_dialogue(
                nodes, {'LastPhrase': 0x31AD, 'LastAnswer': 0x3551})

    def test_stage_complete_is_deferred_with_both_arguments(self):

        def node(tag, f64=None, text=None, links=None):
            return SimpleNamespace(
                tag=tag, f64=f64, s=text, dword=links or {})

        nodes = [
            node(50, links={
                0x10: ('node', 1), 0x14: ('node', 2),
                0x0C: ('node', 3), 0x08: ('node', 3)}),
            node(23, text=b'result'),
            node(48, f64=float(0x07000003),
                 links={0x18: ('node', 4), 0x1C: ('node', 5)}),
            node(50, links={
                0x10: ('node', 6), 0x14: ('node', 7),
                0x0C: ('node', 8), 0x08: ('node', 8)}),
            node(22, text=b'never'),
            node(22, text=b'never_7'),
            node(23, text=b'result'),
            node(48, f64=float(0x01000004),
                 links={0x18: ('node', 9), 0x1C: 0}),
            node(49, links={0x0C: 0}),
            node(24, f64=float(0x2337)),
        ]
        initial = {'LastPhrase': 0x31AD, 'LastAnswer': 0x3551}
        result = evaluate_supported_dialogue(nodes, initial)
        self.assertEqual(result['phrase_key'], 0x2337)
        self.assertEqual(result['deferred_commands'], ({
            'command_id': 0x07000003,
            'reference': 'never',
            'stage_reference': 'never_7',
        },))
        self.assertEqual(result['state_writes'], ())
        self.assertEqual(initial, {'LastPhrase': 0x31AD, 'LastAnswer': 0x3551})

        nodes[4].s = b'\xE9'
        with self.assertRaisesRegex(
                UnsupportedDialogueScript, 'reference is not ASCII'):
            evaluate_supported_dialogue(
                nodes, {'LastPhrase': 0x31AD, 'LastAnswer': 0x3551})

    def test_location_access_changes_following_branch_without_mutating_inputs(self):
        for word in (2, -1):
            initial = {'LastPhrase': 0, 'LastAnswer': 0,
                       'L21_1_state': 7.5, 'unrelated': 99.25}
            result = evaluate_supported_dialogue(location_graph(word), initial)
            self.assertEqual(result['phrase_key'], 111)
            self.assertEqual(result['state']['L21_1_state'], float(word & 0xffffffff))
            self.assertEqual(result['state']['unrelated'], 99.25)
            self.assertEqual(initial['L21_1_state'], 7.5)

    def test_location_access_requires_resolved_numeric_world_input(self):
        for value in (None, 'not numeric', float('nan')):
            initial = {'LastPhrase': 0, 'LastAnswer': 0}
            if value is not None:
                initial['L21_1_state'] = value
            with self.assertRaises(UnsupportedDialogueScript):
                evaluate_supported_dialogue(location_graph(2), initial)
        with self.assertRaises(UnsupportedDialogueScript):
            evaluate_supported_dialogue(location_graph(0x80000000),
                                        {'LastPhrase': 0, 'LastAnswer': 0, 'L21_1_state': 0.0})


    def test_shared_kotar_close_and_drain_keeps_same_owner_and_journal(self):
        import struct
        owner = bind_fresh_hero_current_owner(
            initialize_fresh_hero_inventory(
                self.scripts, self.sdb, self.items,
                world_level=0, rng_seed=1))
        page = _initial_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes,
            _kotar_initial_world_inputs(self.scripts),
            current_person_owner=owner, items_pak=self.items)
        self.assertEqual(page['keys'], [0x40A2, 0x3551])
        delivery = DialogueDelivery(0, True)
        delivery, _header = delivery.page(page['keys'][0], page['keys'][1:])

        terminal = None
        for reply in (0x3551, 0x31AD, 0x31B4, 0x31B7, 0x31C9, 0x3583):
            calculated = _calculated_kotar_page(
                self.levels, self.sdb, 'l1_3', self.nodes, page,
                selected_reply_key=reply,
                current_person_owner=page['current_person_owner'],
                items_pak=self.items)
            if calculated['close_requested']:
                terminal = calculated
                break
            page = calculated
            delivery, _header = delivery.page(
                page['keys'][0], page['keys'][1:])
        self.assertIsNotNone(terminal)
        self.assertEqual(owner.current_owner.count_reference(1019), 0)
        self.assertEqual(
            terminal['current_person_owner'].current_owner.count_reference(1019),
            1)
        self.assertEqual(terminal['current_person_owner'].current_owner.money, 1000)

        clock = GameClock.fresh(tick_ms=1000)
        quests = QuestRegistrations()
        diary = DiaryRegistrations()
        catalog = QuestCatalog.from_pak(self.sdb)
        with self.assertRaisesRegex(ValueError, 'quest catalog'):
            prepare_calculated_kotar_close(
                admission='initial', delivery=delivery, calculated=terminal,
                clock=clock, quests=quests, catalog=None, tick_ms=1000)
        self.assertTrue(delivery.active)
        self.assertEqual(quests.notification_count, 0)
        self.assertEqual(clock.snapshot()[:3], (1124, 5, 11))

        transition = prepare_calculated_kotar_close(
            admission='initial', delivery=delivery, calculated=terminal,
            clock=clock, quests=quests, catalog=catalog, tick_ms=1000)
        self.assertEqual(transition.admission_phase, 'closed_initial')
        self.assertEqual(transition.delivery.generation, delivery.generation + 1)
        self.assertFalse(transition.delivery.active)
        self.assertEqual(
            transition.close_header,
            struct.pack('<III', transition.delivery.generation, 0, 0))
        self.assertEqual(transition.clock.snapshot()[:3], (1124, 5, 11))
        self.assertEqual(transition.quests.notification_count, 2)
        self.assertEqual(transition.quests.roots, ())
        self.assertEqual(
            transition.current_person_owner.current_owner.count_reference(1019),
            1)
        self.assertEqual(owner.current_owner.count_reference(1019), 0)

        settled_quests, settled_diary, notifications = (
            drain_calculated_quest_registrations(
                transition.quests, diary))
        self.assertEqual(len(notifications), 2)
        self.assertEqual(settled_quests.pending, ())
        self.assertEqual(settled_quests.roots, settled_diary.roots)
        row, = settled_diary.storyline_rows(catalog)
        self.assertEqual(
            (row.key, row.title, row.descriptions, row.date_text),
            (482, catalog.text[482], (catalog.text[483],), '11.05.1124'))
        repeated = drain_calculated_quest_registrations(
            settled_quests, settled_diary)
        self.assertEqual(
            repeated, (settled_quests, settled_diary, ()))
        repeat_page = _calculated_retained_kotar_repeat(
            self.levels, self.sdb, 'l1_3', self.nodes,
            transition.script_state,
            current_person_owner=transition.current_person_owner,
            items_pak=self.items)
        repeat_delivery = DialogueDelivery(0, True)
        repeat_delivery, _header = repeat_delivery.page(
            repeat_page['keys'][0], repeat_page['keys'][1:])
        repeat_close = _calculated_kotar_page(
            self.levels, self.sdb, 'l1_3', self.nodes, repeat_page,
            selected_reply_key=0x321A,
            current_person_owner=transition.current_person_owner,
            items_pak=self.items)
        repeat_transition = prepare_calculated_kotar_close(
            admission='retained_repeat', delivery=repeat_delivery,
            calculated=repeat_close, clock=transition.clock,
            quests=settled_quests, catalog=catalog, tick_ms=1000)
        self.assertEqual(repeat_transition.admission_phase, 'closed_repeat')
        self.assertEqual(repeat_transition.script_state['Kotar_povtor'], 2.0)
        self.assertEqual(repeat_transition.quests.notification_count, 0)
        self.assertEqual(
            repeat_transition.current_person_owner.current_owner.count_reference(
                1019), 1)
        repeat_settled = drain_calculated_quest_registrations(
            repeat_transition.quests, settled_diary)
        self.assertEqual(
            repeat_settled, (settled_quests, settled_diary, ()))


def person_parameter_graph(parameter=b'REPUTATION'):
    """`slava = RS_GetPersonParameterI("Hero", <parameter>)` then D_Say(111)."""
    def node(kind, value=None, text=None, links=None):
        return SimpleNamespace(tag=kind, f64=value, s=text, dword=links or {})

    return [
        node(50, links={0x10: ('node', 1), 0x14: ('node', 2),
                        0x0C: ('node', 5), 0x08: ('node', 5)}),
        node(23, text=b'slava'),
        node(48, float(0x04000000), links={0x18: ('node', 3), 0x1C: ('node', 4)}),
        node(22, text=b'Hero'), node(22, text=parameter),
        node(50, links={0x10: ('node', 6), 0x14: ('node', 7),
                        0x0C: ('node', 9), 0x08: ('node', 9)}),
        node(23, text=b'result'),
        node(48, float(0x01000004), links={0x18: ('node', 8)}),
        node(24, 111.0),
        node(49),
    ]


class TestPersonParameterReader(unittest.TestCase):
    """The native `RS_GetPersonParameterI` name rule (Server.dll 0x140404F0).

    The handler initialises its result to 0.0 at 0x14040518 and compares the
    second argument against twelve names; an unrecognised name falls through to
    the epilogue at 0x14040937 and returns that 0.0. The packaged scripts contain
    exactly two such nodes (`REPUTATIUON`, l4_1 P313), so the port must write
    0.0 there instead of refusing the whole graph.
    """

    state = {'LastPhrase': 0.0, 'LastAnswer': 0.0}

    def test_an_unknown_parameter_name_yields_the_native_zero(self):
        result = evaluate_supported_dialogue(
            person_parameter_graph(b'REPUTATIUON'), dict(self.state))
        self.assertEqual(result['phrase_key'], 111)
        self.assertEqual(result['state_writes'], (('slava', 0.0),))

    def test_a_known_parameter_without_a_source_still_fails_closed(self):
        with self.assertRaises(UnsupportedDialogueScript) as caught:
            evaluate_supported_dialogue(
                person_parameter_graph(), dict(self.state))
        self.assertIn("no person parameter source for 'REPUTATION'",
                      str(caught.exception))

    def test_a_known_parameter_uses_the_supplied_value(self):
        result = evaluate_supported_dialogue(
            person_parameter_graph(), dict(self.state),
            person_parameters={'REPUTATION': 47.0})
        self.assertEqual(result['state_writes'], (('slava', 47.0),))


def random_range_graph(low, high):
    """`result = RS_GetRandMinMaxI(low, high)` then D_Say(111)."""
    def node(kind, value=None, text=None, links=None):
        return SimpleNamespace(tag=kind, f64=value, s=text, dword=links or {})

    return [
        node(50, links={0x10: ('node', 1), 0x14: ('node', 2),
                        0x0C: ('node', 6), 0x08: ('node', 6)}),
        node(23, text=b'result'),
        node(48, float(0x0700000A), links={0x18: ('node', 3), 0x1C: ('node', 4)}),
        node(24, float(low)), node(24, float(high)),
        node(49),
        node(50, links={0x10: ('node', 7), 0x14: ('node', 8),
                        0x0C: ('node', 10), 0x08: ('node', 10)}),
        node(23, text=b'result'),
        node(48, float(0x01000004), links={0x18: ('node', 9)}),
        node(24, 111.0),
        node(49),
    ]


class TestRandomRangeReader(unittest.TestCase):
    """`RS_GetRandMinMaxI` (0x0700000A, handler 0x14041BF8).

    The handler advances the MSVC LCG (0x1406C09F: state = state*0x343FD +
    0x269EC3, return (state>>16) & 0x7FFF) and returns
    `low + trunc((draw / 32768) * ((high - low) + 0.99999))`; when high <= low it
    returns low. The seed is caller-supplied because the native stream state is
    session state, not save state.
    """

    state = {'LastPhrase': 0.0, 'LastAnswer': 0.0}

    def test_the_draw_matches_the_native_formula(self):
        result = evaluate_supported_dialogue(
            random_range_graph(0, 7), dict(self.state), random_seed=12345)
        self.assertEqual(result['state_writes'], (('result', 1.0),))
        self.assertEqual(result['phrase_key'], 111)

    def test_the_range_is_inclusive_of_the_low_bound(self):
        result = evaluate_supported_dialogue(
            random_range_graph(5, 5), dict(self.state), random_seed=7)
        self.assertEqual(result['state_writes'], (('result', 5.0),))

    def test_without_a_stream_source_the_graph_fails_closed(self):
        with self.assertRaises(UnsupportedDialogueScript) as caught:
            evaluate_supported_dialogue(
                random_range_graph(0, 7), dict(self.state))
        self.assertIn('no random stream source', str(caught.exception))


def days_graph():
    """`x = RS_GetDaysFromBeginningI()` then D_Say(111)."""
    def node(kind, value=None, text=None, links=None):
        return SimpleNamespace(tag=kind, f64=value, s=text, dword=links or {})

    return [
        node(50, links={0x10: ('node', 1), 0x14: ('node', 2),
                        0x0C: ('node', 3), 0x08: ('node', 3)}),
        node(23, text=b'svet_tipmoney_time_now'),
        node(48, float(0x06000002), links={}),
        node(50, links={0x10: ('node', 4), 0x14: ('node', 5),
                        0x0C: ('node', 7), 0x08: ('node', 7)}),
        node(23, text=b'result'),
        node(48, float(0x01000004), links={0x18: ('node', 6)}),
        node(24, 111.0),
        node(49),
    ]


class TestDaysFromBeginningReader(unittest.TestCase):
    """`RS_GetDaysFromBeginningI` (0x06000002, handler 0x14040DE8).

    The handler takes no arguments, reads the clock object [0x14088E14] through
    its vtable +0x18 and calls 0x1405B140, returning the day count as a double.
    That count is clock/session state, so the caller supplies it; the arm refuses
    without a source instead of inventing a day.
    """

    state = {'LastPhrase': 0.0, 'LastAnswer': 0.0}

    def test_the_supplied_day_count_reaches_the_writer(self):
        result = evaluate_supported_dialogue(
            days_graph(), dict(self.state), days_from_beginning=5)
        self.assertEqual(result['state_writes'], (('svet_tipmoney_time_now', 5.0),))
        self.assertEqual(result['phrase_key'], 111)

    def test_without_a_clock_source_the_graph_fails_closed(self):
        with self.assertRaises(UnsupportedDialogueScript) as caught:
            evaluate_supported_dialogue(days_graph(), dict(self.state))
        self.assertIn('no clock source for the day count', str(caught.exception))


def tag15_store_graph():
    """`item = (a < b)` as a tag-50 store of a tag-15 comparison."""
    def node(kind, value=None, text=None, links=None):
        return SimpleNamespace(tag=kind, f64=value, s=text, dword=links or {})

    return [
        node(50, links={0x10: ('node', 1), 0x14: ('node', 2),
                        0x0C: ('node', 7), 0x08: ('node', 7)}),
        node(23, text=b'item'),
        node(15, links={0x10: ('node', 3), 0x14: ('node', 4),
                        0x0C: 0, 0x08: 0}),
        node(23, text=b'svet_tipmoney_time_now'),
        node(23, text=b'svet_tipmoney_time'),
        node(24, 111.0),
        node(49),
        node(49),
    ]


def call_operand_graph(command=0x04000000, number=40.0):
    """`if RS_GetPersonParameterI("Hero","REPUTATION") > <number>` -> D_Say."""
    nodes = []

    def node(kind, value=None, text=None, links=None):
        entry = SimpleNamespace(tag=kind, f64=value, s=text, dword=links or {})
        nodes.append(entry)
        return len(nodes) - 1

    def say(key):
        result_index = node(23, text=b'result')
        number_index = node(24, float(key))
        call_index = node(48, float(0x01000004),
                          links={0x18: ('node', number_index)})
        wrapper = node(50, links={0x10: ('node', result_index),
                                  0x14: ('node', call_index)})
        return wrapper, result_index

    compare = node(10)
    call = node(48, float(command))
    true_branch, true_result = say(111)
    false_branch, false_result = say(444)
    number_node = node(24, float(number))
    owner = node(22, text=b'Hero')
    parameter = node(22, text=b'REPUTATION')
    end = node(49)
    nodes[compare].dword.update({0x10: ('node', call), 0x14: ('node', number_node),
                                 0x0C: ('node', true_branch),
                                 0x08: ('node', false_branch)})
    nodes[call].dword.update({0x18: ('node', owner), 0x1C: ('node', parameter)})
    for branch in (true_branch, false_branch):
        nodes[branch].dword.update({0x0C: ('node', end), 0x08: ('node', end)})
    return nodes


class TestCallOperandsInPredicates(unittest.TestCase):
    """A command call may be a comparison operand (desperados, 6 packaged rows).

    Only `RS_GetPersonParameterI` appears as an inline call operand in the
    packaged graphs; it is resolved through the same person-parameter contract
    the tag-50 arm uses, including the native unknown-name 0.0.
    """

    state = {'LastPhrase': 0.0, 'LastAnswer': 0.0}

    def test_the_call_operand_is_compared_with_its_value(self):
        result = evaluate_supported_dialogue(
            call_operand_graph(), dict(self.state),
            person_parameters={'REPUTATION': 47.0})
        self.assertEqual(result['phrase_key'], 111)

    def test_a_lower_value_takes_the_other_branch(self):
        result = evaluate_supported_dialogue(
            call_operand_graph(number=80.0), dict(self.state),
            person_parameters={'REPUTATION': 47.0})
        self.assertEqual(result['phrase_key'], 444)

    def test_another_command_as_an_operand_stays_refused(self):
        with self.assertRaises(UnsupportedDialogueScript) as caught:
            evaluate_supported_dialogue(
                call_operand_graph(command=0x0700000A), dict(self.state),
                person_parameters={'REPUTATION': 47.0})
        self.assertIn('unsupported predicate call', str(caught.exception))


class TestTag21LiteralOperand(unittest.TestCase):
    """Tag 21 shares the tag-24 numeric payload (37 packaged nodes, 0.0/1.0).

    The packaged set is small and every value is 0 or 1, so the operand reads as
    a number; treating it as anything else would leave 24 predicate operands
    refused for no measured reason.
    """

    def test_tag21_compares_as_its_number(self):
        def node(kind, value=None, text=None, links=None):
            return SimpleNamespace(tag=kind, f64=value, s=text, dword=links or {})

        nodes = [
            node(7, links={0x10: ('node', 1), 0x14: ('node', 2),
                           0x0C: ('node', 3), 0x08: ('node', 4)}),
            node(23, text=b'flag'),
            node(21, 1.0),
            node(50, links={0x10: ('node', 5), 0x14: ('node', 6),
                            0x0C: ('node', 8), 0x08: ('node', 8)}),
            node(50, links={0x10: ('node', 5), 0x14: ('node', 7),
                            0x0C: ('node', 8), 0x08: ('node', 8)}),
            node(23, text=b'result'),
            node(48, float(0x01000004), links={0x18: ('node', 9)}),
            node(48, float(0x01000004), links={0x18: ('node', 10)}),
            node(49),
            node(24, 111.0),
            node(24, 222.0),
        ]
        state = {'LastPhrase': 0.0, 'LastAnswer': 0.0, 'flag': 1.0}
        self.assertEqual(
            evaluate_supported_dialogue(nodes, dict(state))['phrase_key'], 111)


class TestLessThanOperatorNodes(unittest.TestCase):
    """Tags 6 and 8 are `first < second` operators (FUN_1403A010 cases 0x6/0x8).

    Both cases evaluate the two children and return the FPU flag word of the
    comparison; a boolean consumer reads it as `first < second`. The packaged
    tag-8 site is `monkleader_povtor < 1` inside an AND, and the tag-6 sites are
    the same shape.
    """

    def graph(self):
        nodes = []

        def node(kind, value=None, text=None, links=None):
            entry = SimpleNamespace(tag=kind, f64=value, s=text, dword=links or {})
            nodes.append(entry)
            return len(nodes) - 1

        def say(key):
            result_index = node(23, text=b'result')
            number_index = node(24, float(key))
            call_index = node(48, float(0x01000004),
                              links={0x18: ('node', number_index)})
            return node(50, links={0x10: ('node', result_index),
                                   0x14: ('node', call_index)})

        entry = node(2)
        compare = node(8)
        name_index = node(23, text=b'povtor')
        number_index = node(24, 1.0)
        always = node(10)
        other_name = node(23, text=b'povtor')
        minus_one = node(24, -1.0)
        true_branch = say(111)
        false_branch = say(222)
        nodes[compare].dword.update({0x10: ('node', name_index),
                                     0x14: ('node', number_index)})
        nodes[always].dword.update({0x10: ('node', other_name),
                                    0x14: ('node', minus_one)})
        nodes[entry].dword.update({0x10: ('node', compare),
                                   0x14: ('node', always),
                                   0x0C: ('node', true_branch),
                                   0x08: ('node', false_branch)})
        end = node(49)
        for branch in (true_branch, false_branch):
            nodes[branch].dword.update({0x0C: ('node', end),
                                        0x08: ('node', end)})
        return nodes

    def test_tag8_behaves_as_less_than(self):
        state = {'LastPhrase': 0.0, 'LastAnswer': 0.0, 'povtor': 0.0}
        nodes = self.graph()
        self.assertEqual(
            evaluate_supported_dialogue(nodes, dict(state))['phrase_key'], 111)
        state['povtor'] = 1.0
        self.assertEqual(
            evaluate_supported_dialogue(nodes, dict(state))['phrase_key'], 222)


class TestUnregisteredCommandId(unittest.TestCase):
    """Command id 0 is not a registry id, so the native executor misses to 0.0.

    FUN_14039888 looks the id up in [0x14088DDC] through 0x14004F14 and, on a
    miss, returns the double at 0x14090530 = 0.0 without running a handler.
    """

    def test_id_zero_reads_as_zero_and_can_be_a_boolean_child(self):
        nodes = []

        def node(kind, value=None, text=None, links=None):
            entry = SimpleNamespace(tag=kind, f64=value, s=text, dword=links or {})
            nodes.append(entry)
            return len(nodes) - 1

        entry = node(0)               # OR: (id-0 call) or (povtor > -1)
        call = node(48, 0.0, links={0x18: ('node', node(24, 1.0))})
        compare = node(10)
        name = node(23, text=b'povtor')
        minus_one = node(24, -1.0)
        true_branch = node(50)
        false_branch = node(50)
        result = node(23, text=b'result')
        number = node(24, 111.0)
        say = node(48, float(0x01000004), links={0x18: ('node', number)})
        end = node(49)
        nodes[entry].dword.update({0x10: ('node', call), 0x14: ('node', compare),
                                   0x0C: ('node', true_branch),
                                   0x08: ('node', false_branch)})
        nodes[compare].dword.update({0x10: ('node', name), 0x14: ('node', minus_one)})
        for branch in (true_branch, false_branch):
            nodes[branch].dword.update({0x10: ('node', result),
                                        0x14: ('node', say),
                                        0x0C: ('node', end),
                                        0x08: ('node', end)})
        state = {'LastPhrase': 0.0, 'LastAnswer': 0.0, 'povtor': 0.0}
        self.assertEqual(
            evaluate_supported_dialogue(nodes, dict(state))['phrase_key'], 111)


class TestTestHeroHasPartyNameGate(unittest.TestCase):
    """`RS_TestHeroHasPartyName` needs three arguments; packaged calls pass one.

    The handler gate at 0x14041F31 pushes 3, and a count mismatch returns the
    double at 0x14091560 = 0.0, so the packaged single-argument form is 0.0.
    """

    def test_the_single_argument_form_is_the_gate_failure_value(self):
        nodes = []

        def node(kind, value=None, text=None, links=None):
            entry = SimpleNamespace(tag=kind, f64=value, s=text, dword=links or {})
            nodes.append(entry)
            return len(nodes) - 1

        wrapper = node(50)
        name = node(23, text=b'item')
        call = node(48, float(0x04000009))
        argument = node(22, text=b'L0.A40(b)_Sheep2')
        say_result = node(23, text=b'result')
        say_number = node(24, 111.0)
        say_call = node(48, float(0x01000004),
                        links={0x18: ('node', say_number)})
        say_wrapper = node(50)
        end = node(49)
        nodes[wrapper].dword.update({0x10: ('node', name), 0x14: ('node', call),
                                     0x0C: ('node', say_wrapper),
                                     0x08: ('node', say_wrapper)})
        nodes[call].dword.update({0x18: ('node', argument)})
        nodes[say_wrapper].dword.update({0x10: ('node', say_result),
                                         0x14: ('node', say_call),
                                         0x0C: ('node', end),
                                         0x08: ('node', end)})
        result = evaluate_supported_dialogue(
            nodes, {'LastPhrase': 0.0, 'LastAnswer': 0.0})
        self.assertEqual(result['state_writes'], (('item', 0.0),))
        self.assertEqual(result['phrase_key'], 111)


class TestDayOrNightArm(unittest.TestCase):
    """`RS_GetDayOrNight` reads the session clock slot, so the caller supplies it.

    Handler 0x14040D98 passes the no-argument gate and its success path at
    0x14040DAB calls the clock object's vtable slot +0xC, the same clock
    `RS_GetDaysFromBeginningI` reads at +0x18. A missing value fails closed
    instead of guessing day or night.
    """

    def test_the_flag_is_supplied_and_written_to_its_name(self):
        nodes = []

        def node(kind, value=None, text=None, links=None):
            entry = SimpleNamespace(tag=kind, f64=value, s=text, dword=links or {})
            nodes.append(entry)
            return len(nodes) - 1

        wrapper = node(50)
        name = node(23, text=b'daytime')
        call = node(48, float(0x06000000))
        say_result = node(23, text=b'result')
        say_number = node(24, 222.0)
        say_call = node(48, float(0x01000004),
                        links={0x18: ('node', say_number)})
        say_wrapper = node(50)
        end = node(49)
        nodes[wrapper].dword.update({0x10: ('node', name), 0x14: ('node', call),
                                     0x0C: ('node', say_wrapper),
                                     0x08: ('node', say_wrapper)})
        nodes[say_wrapper].dword.update({0x10: ('node', say_result),
                                         0x14: ('node', say_call),
                                         0x0C: ('node', end),
                                         0x08: ('node', end)})
        result = evaluate_supported_dialogue(
            nodes, {'LastPhrase': 0.0, 'LastAnswer': 0.0}, day_night=1.0)
        self.assertEqual(result['state_writes'], (('daytime', 1.0),))
        self.assertEqual(result['phrase_key'], 222)
        with self.assertRaises(UnsupportedDialogueScript) as caught:
            evaluate_supported_dialogue(
                nodes, {'LastPhrase': 0.0, 'LastAnswer': 0.0})
        self.assertIn('day/night', str(caught.exception))


class TestNonHeroItemGrantRule(unittest.TestCase):
    """A non-hero item answer is the item moves the run has applied so far.

    The census says whether such a move exists at all and gates the class; the
    evaluator applies `RS_PersonTransferItemI` / `RS_PersonAddItem` /
    `RS_PersonRemoveItem` in graph order, so a query that runs before the move
    sees 0. An all-items transfer cannot be enumerated and keeps a named refusal;
    without the census the class stays fail-closed.
    """

    def _graph(self, owner, item):
        nodes = []

        def node(kind, value=None, text=None, links=None):
            entry = SimpleNamespace(tag=kind, f64=value, s=text, dword=links or {})
            nodes.append(entry)
            return len(nodes) - 1

        wrapper = node(50)
        name = node(23, text=b'item')
        call = node(48, float(0x05000000))
        owner_node = node(22, text=owner.encode())
        item_node = node(22, text=item.encode())
        say_result = node(23, text=b'result')
        say_number = node(24, 333.0)
        say_call = node(48, float(0x01000004),
                        links={0x18: ('node', say_number)})
        say_wrapper = node(50)
        end = node(49)
        nodes[wrapper].dword.update({0x10: ('node', name), 0x14: ('node', call),
                                     0x0C: ('node', say_wrapper),
                                     0x08: ('node', say_wrapper)})
        nodes[call].dword.update({0x18: ('node', owner_node),
                                  0x1C: ('node', item_node)})
        nodes[say_wrapper].dword.update({0x10: ('node', say_result),
                                         0x14: ('node', say_call),
                                         0x0C: ('node', end),
                                         0x08: ('node', end)})
        return nodes

    def test_the_census_gates_the_class_and_the_run_decides_the_count(self):
        state = {'LastPhrase': 0.0, 'LastAnswer': 0.0}
        census = {('L11.P528_HUSTLER', 'QST_1_0_44')}
        result = evaluate_supported_dialogue(
            self._graph('L11.P528_Hustler', 'QST_1_0_44'), dict(state),
            item_grants=census)
        self.assertEqual(result['state_writes'], (('item', 0.0),))
        self.assertEqual(result['phrase_key'], 333)
        with self.assertRaises(UnsupportedDialogueScript) as caught:
            evaluate_supported_dialogue(
                self._graph('L11.P528_Hustler', 'QST_1_0_44'), dict(state),
                item_grants={('L11.P528_HUSTLER', '*')})
        self.assertIn('not enumerable', str(caught.exception))
        with self.assertRaises(UnsupportedDialogueScript) as caught:
            evaluate_supported_dialogue(
                self._graph('L11.P528_Hustler', 'QST_1_0_44'), dict(state))
        self.assertIn('is not the hero', str(caught.exception))

    def test_an_executed_move_before_the_query_sets_the_count(self):
        """The ledger, not the census, decides the number."""
        nodes = []

        def node(kind, value=None, text=None, links=None):
            entry = SimpleNamespace(tag=kind, f64=value, s=text, dword=links or {})
            nodes.append(entry)
            return len(nodes) - 1

        entry = node(49)          # tag 49 continuation at index 0
        say_number = node(24, 444.0)
        say_call = node(48, float(0x01000004),
                        links={0x18: ('node', say_number)})
        say_wrapper = node(50)
        end = node(49)
        for text, offset in ((b'MOVE', None),):
            pass
        move_args = [node(22, text=t) for t in (b'Hero', b'Hustler', b'STONE')]
        move_args.append(node(24, 2.0))
        move_call = node(48, float(0x05000001))
        for step, arg in enumerate(move_args):
            nodes[move_call].dword[0x18 + step * 4] = ('node', arg)
        move = node(50, links={0x10: ('node', node(24, 0.0)),
                               0x14: ('node', move_call),
                               0x0C: ('node', None), 0x08: ('node', None)})
        query_name = node(23, text=b'item')
        query_call = node(48, float(0x05000002))
        owner_node = node(22, text=b'Hustler')
        item_node = node(22, text=b'STONE')
        query = node(50, links={0x10: ('node', query_name),
                                0x14: ('node', query_call),
                                0x0C: ('node', say_wrapper),
                                0x08: ('node', say_wrapper)})
        nodes[query_call].dword.update({0x18: ('node', owner_node),
                                        0x1C: ('node', item_node)})
        nodes[move].dword[0x0C] = ('node', query)
        nodes[move].dword[0x08] = ('node', query)
        nodes[entry].dword[0x0C] = ('node', move)
        nodes[say_wrapper].dword.update({0x10: ('node', node(23, text=b'result')),
                                         0x14: ('node', say_call),
                                         0x0C: ('node', end),
                                         0x08: ('node', end)})
        result = evaluate_supported_dialogue(
            nodes, {'LastPhrase': 0.0, 'LastAnswer': 0.0},
            item_grants={('HUSTLER', 'STONE')})
        self.assertEqual(result['state_writes'], (('item', 2.0),))


class TestArithmeticOperators(unittest.TestCase):
    """The native operator cases 0x0E..0x11 are arithmetic, not comparisons.

    `FUN_1403A010` switches on `node+0x3C` through the table at 0x14090580:
    0x0E `faddp`, 0x0F `fsubrp st(1)`, 0x10 `fmulp`, 0x11 `fdiv` with a zero
    divisor answered by the constant at 0x14090550 (1e10). The store writes the
    operator's value.
    """

    def _graph(self, op, left, right):
        nodes = []

        def node(kind, value=None, text=None, links=None):
            entry = SimpleNamespace(tag=kind, f64=value, s=text, dword=links or {})
            nodes.append(entry)
            return len(nodes) - 1

        entry = node(49)
        name = node(23, text=b'item')
        left_node = node(24, float(left))
        right_node = node(24, float(right))
        operator = node(op, links={0x10: ('node', left_node),
                                   0x14: ('node', right_node)})
        store = node(50, links={0x10: ('node', name), 0x14: ('node', operator),
                                0x0C: ('node', None), 0x08: ('node', None)})
        say_number = node(24, 555.0)
        say_call = node(48, float(0x01000004),
                        links={0x18: ('node', say_number)})
        say_wrapper = node(50)
        end = node(49)
        nodes[entry].dword[0x0C] = ('node', store)
        nodes[store].dword[0x0C] = ('node', say_wrapper)
        nodes[store].dword[0x08] = ('node', say_wrapper)
        nodes[say_wrapper].dword.update({0x10: ('node', node(23, text=b'result')),
                                         0x14: ('node', say_call),
                                         0x0C: ('node', end),
                                         0x08: ('node', end)})
        return nodes

    def test_each_operator_writes_its_value(self):
        state = {'LastPhrase': 0.0, 'LastAnswer': 0.0, 'item': 0.0}
        cases = [(14, 7, 2, 9.0), (15, 7, 2, 5.0), (16, 7, 2, 14.0),
                 (17, 7, 2, 3.5), (17, 7, 0, 1e10)]
        for op, left, right, expected in cases:
            result = evaluate_supported_dialogue(
                self._graph(op, left, right), dict(state))
            self.assertEqual(result['state_writes'], (('item', expected),), (op, left, right))
            self.assertEqual(result['phrase_key'], 555)


class TestArithmeticCensus(unittest.TestCase):
    """The packaged operator surface, so a repack cannot shrink it silently.

    Measured over all 4485 `.cs` members: tag 14 has 157 nodes in 83 members,
    tag 15 has 344 in 118, tags 16 and 17 have one each, and tags 13/18 have no
    packaged node at all — so the implemented family covers every packaged
    operator. Reachability is a separate fact: the placed corpus evaluates tag 15
    twenty-three times, tags 16 and 17 once each, and tag 14 never, which is why
    the sum arm has a synthetic test and no placed page to observe it.
    """

    def test_the_packaged_operator_nodes_and_members(self):
        from cs_reader import read_cs
        from pak_reader import Pak

        import os
        from automation.host_paths import resolve_host_path

        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        nodes_by_tag, members_by_tag = {}, {}
        for name in scripts.by_name:
            if not name.lower().endswith('.cs'):
                continue
            parsed = read_cs(scripts.read(name))
            local = {}
            for node in parsed['nodes']:
                if 13 <= node.tag <= 18:
                    local[node.tag] = local.get(node.tag, 0) + 1
            for tag, count in local.items():
                nodes_by_tag[tag] = nodes_by_tag.get(tag, 0) + count
                members_by_tag[tag] = members_by_tag.get(tag, 0) + 1
        # Tier-B decode (rolling 0x59+pos) adds d588/d433 tag-14s.
        self.assertEqual(nodes_by_tag, {14: 159, 15: 344, 16: 1, 17: 1})
        self.assertEqual(members_by_tag, {14: 85, 15: 118, 16: 1, 17: 1})
        self.assertNotIn(13, nodes_by_tag)
        self.assertNotIn(18, nodes_by_tag)


class TestSetPersonParameter(unittest.TestCase):
    """`RS_SetPersonParameterI` writes the parameter table the reader consults.

    Handler 0x140409D4 passes its three-argument gate (`push 3; push 3`), maps the
    parameter name through the same literal table as the reader and writes the
    value; the packaged third argument is a VARIABLE in 223 of 234 calls, so it is
    read as an operand. A later read in the same run sees the written value.
    """

    def test_the_written_value_is_read_back(self):
        nodes = []

        def node(kind, value=None, text=None, links=None):
            entry = SimpleNamespace(tag=kind, f64=value, s=text, dword=links or {})
            nodes.append(entry)
            return len(nodes) - 1

        entry = node(49)
        setter = node(48, float(0x04000001),
                      links={0x18: ('node', node(22, text=b'Hero')),
                             0x1C: ('node', node(22, text=b'REPUTATION')),
                             0x20: ('node', node(24, 100.0))})
        reader = node(48, float(0x04000000),
                      links={0x18: ('node', node(22, text=b'Hero')),
                             0x1C: ('node', node(22, text=b'REPUTATION'))})
        threshold = node(24, 50.0)
        compare = node(7)                       # equality, the supported kind
        then_say = node(50)
        else_say = node(50)
        end = node(49)
        nodes[compare].dword.update({0x10: ('node', reader),
                                     0x14: ('node', threshold),
                                     0x0C: ('node', then_say),
                                     0x08: ('node', else_say)})
        for branch, key in ((then_say, 801.0), (else_say, 802.0)):
            number = node(24, key)
            say = node(48, float(0x01000004), links={0x18: ('node', number)})
            nodes[branch].dword.update({0x10: ('node', node(23, text=b'result')),
                                        0x14: ('node', say),
                                        0x0C: ('node', end),
                                        0x08: ('node', end)})
        guard = node(50)
        nodes[guard].dword.update({0x10: ('node', node(23, text=b'result')),
                                   0x14: ('node', setter),
                                   0x0C: ('node', compare),
                                   0x08: ('node', compare)})
        nodes[entry].dword[0x0C] = ('node', guard)
        result = evaluate_supported_dialogue(
            nodes, {'LastPhrase': 0.0, 'LastAnswer': 0.0},
            person_parameters={'REPUTATION': 7.0})
        # Native FUN_1400aa18 clamps the REPUTATION target to the channel
        # bound 50 (gv_addon default), so the operand 100.0 reads back 50.0.
        self.assertEqual(result['phrase_key'], 801)   # 50.0 == 50.0
        self.assertIn({'command_id': 0x04000001, 'effect': 'set-person-parameter',
                       'person': 'Hero', 'parameter': 'REPUTATION', 'value': 100.0},
                      result['policy_commands'])

    def test_reputation_write_clamps_to_native_bounds(self):
        params = {'REPUTATION': 7.0}
        _write_person_parameter(params, 'REPUTATION', 100.0)
        self.assertEqual(
            _person_parameter_value('REPUTATION', params), 50.0)

    def test_reputation_delta_scales_with_skill_slots(self):
        params = {'REPUTATION': 7.0, 'REPUTATION_SKILLS': (0, 0, 10, 0)}
        _write_person_parameter(params, 'REPUTATION', 20.0)
        self.assertEqual(params['REPUTATION'], 33.0)
        params = {'REPUTATION': 40.0, 'REPUTATION_SKILLS': (0, 0, 0, 10)}
        _write_person_parameter(params, 'REPUTATION', 10.0)
        self.assertEqual(params['REPUTATION'], -20.0)

    def test_reputation_addon_widens_bounds_and_halves_positive(self):
        params = {'REPUTATION': 7.0}
        _write_person_parameter(params, 'REPUTATION', 100.0, addon=True)
        self.assertEqual(params['REPUTATION'], 100.0)
        params = {'REPUTATION': 7.0}
        _write_person_parameter(params, 'REPUTATION', 100.0, addon=True,
                                person_flags=0x400000)
        # delta 93 halved (no skill doubling): 7 + 46 = 53.0
        self.assertEqual(params['REPUTATION'], 53.0)

    def test_reputation_addon_never_halves_negative_delta(self):
        params = {'REPUTATION': 7.0}
        _write_person_parameter(params, 'REPUTATION', -100.0, addon=True,
                                person_flags=0x400000)
        self.assertEqual(params['REPUTATION'], -100.0)

    def test_reputation_getter_clamps_and_writes_back(self):
        params = {'REPUTATION': 7.0, 'REPUTATION_SKILLS': (0, 0, 10, 0)}
        _write_person_parameter(params, 'REPUTATION', 100.0)
        self.assertEqual(params['REPUTATION'], 93.0)
        self.assertEqual(
            _person_parameter_value('REPUTATION', params), 50.0)
        self.assertEqual(params['REPUTATION'], 50.0)

    def test_an_unknown_parameter_name_writes_nothing(self):
        nodes = []

        def node(kind, value=None, text=None, links=None):
            entry = SimpleNamespace(tag=kind, f64=value, s=text, dword=links or {})
            nodes.append(entry)
            return len(nodes) - 1

        entry = node(49)
        setter = node(48, float(0x04000001),
                      links={0x18: ('node', node(22, text=b'Hero')),
                             0x1C: ('node', node(22, text=b'NOT_A_PARAMETER')),
                             0x20: ('node', node(24, 5.0))})
        number = node(24, 803.0)
        say = node(48, float(0x01000004), links={0x18: ('node', number)})
        finish = node(50)
        end = node(49)
        nodes[finish].dword.update({0x10: ('node', node(23, text=b'result')),
                                    0x14: ('node', say),
                                    0x0C: ('node', end),
                                    0x08: ('node', end)})
        guard = node(50)
        nodes[guard].dword.update({0x10: ('node', node(23, text=b'result')),
                                   0x14: ('node', setter),
                                   0x0C: ('node', finish),
                                   0x08: ('node', finish)})
        nodes[entry].dword[0x0C] = ('node', guard)
        result = evaluate_supported_dialogue(
            nodes, {'LastPhrase': 0.0, 'LastAnswer': 0.0},
            person_parameters={'REPUTATION': 7.0})
        self.assertEqual(result['phrase_key'], 803)
        self.assertEqual(result['policy_commands'], ())


class TestWritePersonParameter(unittest.TestCase):
    """Native dispatcher FUN_140409d4 write routing (mode=1 clone fold)."""

    def test_getter_only_names_write_nothing(self):
        params = {'EXPERIENCE': 40.0, 'MAXIMUM LIFE': 80.0}
        _write_person_parameter(params, 'EXPERIENCE', 999.0)
        _write_person_parameter(params, 'MAXIMUM LIFE', 10.0)
        self.assertEqual(params, {'EXPERIENCE': 40.0, 'MAXIMUM LIFE': 80.0})

    def test_strength_assigns_but_other_stats_spill_into_strength(self):
        params = {'STRENGTH': 10.0, 'DEXTERITY': 12.0, 'LUCK': 8.0}
        _write_person_parameter(params, 'DEXTERITY', 15.0)
        # +3 spills into the STRENGTH delta slot; DEXTERITY itself is unchanged.
        self.assertEqual(params['STRENGTH'], 13.0)
        self.assertEqual(params['DEXTERITY'], 12.0)
        _write_person_parameter(params, 'STRENGTH', 20.0)
        self.assertEqual(params['STRENGTH'], 20.0)
        _write_person_parameter(params, 'LUCK', 5.0)
        self.assertEqual(params['STRENGTH'], 17.0)   # -3 spill
        self.assertEqual(params['LUCK'], 8.0)

    def test_cap_refuses_out_of_range_targets(self):
        params = {'STRENGTH': 10.0, 'DEXTERITY': 12.0}
        _write_person_parameter(params, 'STRENGTH', 31.0)
        _write_person_parameter(params, 'DEXTERITY', 0.0)
        _write_person_parameter(params, 'LUCK', 99.0)
        self.assertEqual(params, {'STRENGTH': 10.0, 'DEXTERITY': 12.0})

    def test_unseeded_stat_folds_nothing(self):
        params = {'STRENGTH': 10.0}
        _write_person_parameter(params, 'WISDOM', 15.0)
        self.assertEqual(params, {'STRENGTH': 10.0})

    def test_energy_life_reputation_assign(self):
        params = {'ENERGY': 30.0, 'LIFE': 80.0, 'REPUTATION': 7.0}
        _write_person_parameter(params, 'ENERGY', 12.0)
        _write_person_parameter(params, 'LIFE', 0.0)
        _write_person_parameter(params, 'REPUTATION', 55.0)
        # REPUTATION is the percent channel: the target clamps to the
        # native bound 50 (FUN_1400aa18), it does not assign 55.
        self.assertEqual(params, {'ENERGY': 12.0, 'LIFE': 0.0,
                                  'REPUTATION': 50.0})


class TestScriptCreatedVariables(unittest.TestCase):
    """A script write may create a variable, like the native manager.

    The packaged repeat flags (`L10_ruler_povtor`, `L10_smith_povtor`, `uznik1`,
    `L11_ruler_povtor`, `L06_P16_Witch_povtor1`) are written and read inside their
    own graphs and none is in the save, so the first visit must create the value
    for the second visit to see it. A name that is not an identifier still refuses.
    """

    def test_the_second_visit_reads_the_created_value(self):
        nodes = []

        def node(kind, value=None, text=None, links=None):
            entry = SimpleNamespace(tag=kind, f64=value, s=text, dword=links or {})
            nodes.append(entry)
            return len(nodes) - 1

        entry = node(49)
        write = node(50)
        name = node(23, text=b'L10_ruler_povtor')
        value = node(24, 1.0)
        compare = node(7)
        read = node(23, text=b'L10_ruler_povtor')
        zero = node(24, 0.0)
        then_say = node(50)
        else_say = node(50)
        end = node(49)
        nodes[entry].dword[0x0C] = ('node', write)
        nodes[write].dword.update({0x10: ('node', name), 0x14: ('node', value),
                                   0x0C: ('node', compare),
                                   0x08: ('node', compare)})
        nodes[compare].dword.update({0x10: ('node', read), 0x14: ('node', zero),
                                     0x0C: ('node', then_say),
                                     0x08: ('node', else_say)})
        for branch, key in ((then_say, 901.0), (else_say, 902.0)):
            number = node(24, key)
            say = node(48, float(0x01000004), links={0x18: ('node', number)})
            nodes[branch].dword.update({0x10: ('node', node(23, text=b'result')),
                                        0x14: ('node', say),
                                        0x0C: ('node', end),
                                        0x08: ('node', end)})
        result = evaluate_supported_dialogue(nodes, {'LastPhrase': 0.0,
                                                     'LastAnswer': 0.0})
        self.assertEqual(result['state_writes'], (('L10_ruler_povtor', 1.0),))
        self.assertEqual(result['phrase_key'], 902)   # written 1.0 != 0.0

    def test_a_name_that_is_not_an_identifier_still_refuses(self):
        nodes = []

        def node(kind, value=None, text=None, links=None):
            entry = SimpleNamespace(tag=kind, f64=value, s=text, dword=links or {})
            nodes.append(entry)
            return len(nodes) - 1

        entry = node(49)
        write = node(50)
        end = node(49)
        nodes[entry].dword[0x0C] = ('node', write)
        nodes[write].dword.update({0x10: ('node', node(23, text=b'bad name!')),
                                   0x14: ('node', node(24, 1.0)),
                                   0x0C: ('node', end),
                                   0x08: ('node', end)})
        with self.assertRaises(UnsupportedDialogueScript) as caught:
            evaluate_supported_dialogue(nodes, {'LastPhrase': 0.0,
                                                'LastAnswer': 0.0})
        self.assertIn('unsupported state write', str(caught.exception))


class TestUnmodelledCommandDiagnostics(unittest.TestCase):
    """An unmodelled command names itself instead of failing on its arguments.

    The generic arm parsed arguments before deciding whether it models the
    command, so `RS_SetPersonParameterI` (three arguments) reported
    `command has too many arguments` and hid the real reason. `RS_PassToTradePanel`
    (no arguments) only opens the trade window and is recorded as an effect.
    """

    def _graph(self, command, arg_kinds):
        nodes = []

        def node(kind, value=None, text=None, links=None):
            entry = SimpleNamespace(tag=kind, f64=value, s=text, dword=links or {})
            nodes.append(entry)
            return len(nodes) - 1

        entry = node(49)                      # index 0: the evaluation entry
        call = node(48, float(command))
        for step, kind in enumerate(arg_kinds):
            argument = node(kind, 1.0, text=b'X' if kind == 22 else None)
            nodes[call].dword[0x18 + step * 4] = ('node', argument)
        say_number = node(24, 777.0)
        say = node(48, float(0x01000004), links={0x18: ('node', say_number)})
        finish = node(50)
        end = node(49)
        nodes[finish].dword.update({0x10: ('node', node(23, text=b'result')),
                                    0x14: ('node', say),
                                    0x0C: ('node', end),
                                    0x08: ('node', end)})
        effect = node(50)
        nodes[effect].dword.update({0x10: ('node', node(23, text=b'result')),
                                    0x14: ('node', call),
                                    0x0C: ('node', finish),
                                    0x08: ('node', finish)})
        nodes[entry].dword[0x0C] = ('node', effect)
        return nodes

    def _store_graph(self, right_kind, right_value=None, right_text=None):
        nodes = []

        def node(kind, value=None, text=None, links=None):
            entry = SimpleNamespace(tag=kind, f64=value, s=text, dword=links or {})
            nodes.append(entry)
            return len(nodes) - 1

        entry = node(49)
        say_number = node(24, 777.0)
        say = node(48, float(0x01000004), links={0x18: ('node', say_number)})
        finish = node(50)
        end = node(49)
        nodes[finish].dword.update({0x10: ('node', node(23, text=b'result')),
                                    0x14: ('node', say),
                                    0x0C: ('node', end),
                                    0x08: ('node', end)})
        store = node(50)
        nodes[store].dword.update(
            {0x10: ('node', node(23, text=b'W')),
             0x14: ('node', node(right_kind, right_value, text=right_text)),
             0x0C: ('node', finish),
             0x08: ('node', finish)})
        nodes[entry].dword[0x0C] = ('node', store)
        return nodes

    def test_the_tribes_relation_request_returns_the_constant(self):
        # Handler 0x14040078 works on globals and returns 0.0 (0x14091388) on
        # every path, so the port records the request and writes 0.0.
        result = evaluate_supported_dialogue(
            self._graph(0x03000002, (22, 22, 22)),
            {'LastPhrase': 0.0, 'LastAnswer': 0.0, 'result': 0.0})
        self.assertEqual(result['phrase_key'], 777)
        self.assertIn({'command_id': 0x03000002,
                       'effect': 'set-tribes-relation'},
                      result['policy_commands'])

    def test_the_two_argument_add_time_takes_the_gate_failure_value(self):
        # Handler 0x14040F34 gates on ZERO arguments while the packaged calls pass
        # two, so the gate fails and the handler returns 0.0 (0x14091448).
        result = evaluate_supported_dialogue(
            self._graph(0x06000003, (24, 24)),
            {'LastPhrase': 0.0, 'LastAnswer': 0.0, 'result': 0.0})
        self.assertEqual(result['phrase_key'], 777)
        self.assertEqual(result['state_writes'], (('result', 0.0),))

    def test_an_unmodelled_command_is_named(self):
        # `RS_GetPersonSkillI` 0x0400000C is still unmodelled; the assertion is about the
        # DIAGNOSTIC, so it must name the command rather than its arity.
        with self.assertRaises(UnsupportedDialogueScript) as caught:
            evaluate_supported_dialogue(self._graph(0x0400000C, (22, 22)),
                                        {'LastPhrase': 0.0, 'LastAnswer': 0.0})
        self.assertIn('0x0400000C', str(caught.exception))

    def test_the_trade_panel_request_is_recorded(self):
        result = evaluate_supported_dialogue(self._graph(0x0700000D, ()),
                                             {'LastPhrase': 0.0,
                                              'LastAnswer': 0.0})
        self.assertEqual(result['phrase_key'], 777)
        self.assertIn({'command_id': 0x0700000D, 'effect': 'trade-panel'},
                      result['policy_commands'])

    def test_the_del_person_request_is_recorded(self):
        # `RS_DelPerson` 0x04000006 takes one person reference (packaged:
        # the rouge pickpocket despawns itself); the port records it.
        nodes = self._graph(0x04000006, (22,))
        nodes[2].s = b'L2_1.P50_Burtun'
        result = evaluate_supported_dialogue(nodes, {'LastPhrase': 0.0,
                                                     'LastAnswer': 0.0})
        self.assertEqual(result['phrase_key'], 777)
        self.assertIn({'command_id': 0x04000006, 'effect': 'del-person',
                       'person': 'L2_1.P50_Burtun'},
                      result['policy_commands'])

    def test_the_add_person_1_request_is_recorded(self):
        # `RS_AddPerson_1` 0x04000002 takes mode/target/three numerics
        # (packaged: RANDOM/'',6,0,10000 ambush spawns); void, recorded.
        result = evaluate_supported_dialogue(
            self._graph(0x04000002, (22, 22, 24, 24, 24)),
            {'LastPhrase': 0.0, 'LastAnswer': 0.0})
        self.assertEqual(result['phrase_key'], 777)
        self.assertIn({'command_id': 0x04000002, 'effect': 'add-person',
                       'mode': 'X', 'target': 'X', 'a': 1, 'b': 1, 'c': 1},
                      result['policy_commands'])

    def test_the_add_person_2_request_is_recorded(self):
        # `RS_AddPerson_2` 0x04000003 takes person/x/y/direction/title/
        # party/dialogue/inventory (packaged: placed spawns with CP1251
        # titles); void, recorded.
        result = evaluate_supported_dialogue(
            self._graph(0x04000003, (22, 24, 24, 22, 22, 22, 22, 22)),
            {'LastPhrase': 0.0, 'LastAnswer': 0.0})
        self.assertEqual(result['phrase_key'], 777)
        self.assertIn({'command_id': 0x04000003, 'effect': 'add-person-2',
                       'person': 'X', 'x': 1, 'y': 1, 'direction': 'X',
                       'title': 'X', 'party': 'X', 'dialogue': 'X',
                       'inventory': 'X'},
                      result['policy_commands'])

    def test_the_set_special_perk_request_is_deferred(self):
        # `RS_SetSpecialPerk` 0x0700000C takes one numeric bitflag
        # (packaged: 1024/2048); deferred like AddExp.
        result = evaluate_supported_dialogue(
            self._graph(0x0700000C, (24,)),
            {'LastPhrase': 0.0, 'LastAnswer': 0.0})
        self.assertEqual(result['phrase_key'], 777)
        self.assertIn({'command_id': 0x0700000C, 'perk': 1},
                      result['deferred_commands'])

    def test_the_load_area_request_is_recorded(self):
        # `WD_LoadArea` 0x03000000 takes area/entry strings (packaged:
        # 'L11_1_1'/'l', 'GM' travel); void, recorded.
        result = evaluate_supported_dialogue(
            self._graph(0x03000000, (22, 22)),
            {'LastPhrase': 0.0, 'LastAnswer': 0.0})
        self.assertEqual(result['phrase_key'], 777)
        self.assertIn({'command_id': 0x03000000, 'effect': 'load-area',
                       'area': 'X', 'entry': 'X'},
                      result['policy_commands'])

    def test_the_registry_miss_writes_zero(self):
        # Command id 0 misses the native registry (49 packaged tag-50
        # nodes: result x44, barter scratch price x2 / pric x3): no
        # handler runs, the executor returns 0.0 AND the 0.0 is written.
        result = evaluate_supported_dialogue(
            self._graph(0, (22, 24)),
            {'LastPhrase': 0.0, 'LastAnswer': 0.0})
        self.assertEqual(result['phrase_key'], 777)
        self.assertEqual(result['policy_commands'], ())
        self.assertEqual(result['deferred_commands'], ())
        self.assertIn(('result', 0.0), result['state_writes'])

    def test_a_copy_write_stores_the_literal_or_variable(self):
        # tag-50 23/21 (literal, packaged 0.0/1.0) and 23/23 (variable
        # copy) write through _operand_value.
        for right_kind, right_value, right_text, seed, expect in (
                (21, 1.0, None, {}, 1.0), (23, None, b'K', {'K': 7.0}, 7.0)):
            nodes = self._store_graph(right_kind, right_value, right_text)
            state = {'LastPhrase': 0.0, 'LastAnswer': 0.0}
            state.update(seed)
            result = evaluate_supported_dialogue(nodes, state)
            self.assertEqual(result['phrase_key'], 777)
            self.assertIn(('W', expect), result['state_writes'])

    def test_a_non_hero_set_person_parameter_is_recorded_only(self):
        # Packaged: the circus kills artist3 (owner L0.P738_artist3,
        # LIFE=0). A non-hero owner is recorded for the world consumer;
        # the hero's sheet is untouched.
        nodes = self._graph(0x04000001, (22, 22, 24))
        nodes[2].s = b'L0.P738_artist3'
        nodes[3].s = b'LIFE'
        pp = {'LIFE': 20.0}
        result = evaluate_supported_dialogue(nodes, {'LastPhrase': 0.0,
                                                     'LastAnswer': 0.0},
                                             person_parameters=pp)
        self.assertEqual(result['phrase_key'], 777)
        self.assertIn({'command_id': 0x04000001,
                       'effect': 'set-person-parameter',
                       'person': 'L0.P738_artist3', 'parameter': 'LIFE',
                       'value': 1.0},
                      result['policy_commands'])
        self.assertEqual(pp, {'LIFE': 20.0})

    def test_the_set_weather_request_is_recorded(self):
        result = evaluate_supported_dialogue(
            self._graph(0x0700000B, (24,)),
            {'LastPhrase': 0.0, 'LastAnswer': 0.0})
        self.assertEqual(result['phrase_key'], 777)
        self.assertIn({'command_id': 0x0700000B, 'effect': 'set-weather',
                       'value': 1},
                      result['policy_commands'])

    def test_the_set_injured_request_is_recorded(self):
        result = evaluate_supported_dialogue(
            self._graph(0x07000013, (22, 24)),
            {'LastPhrase': 0.0, 'LastAnswer': 0.0})
        self.assertEqual(result['phrase_key'], 777)
        self.assertIn({'command_id': 0x07000013, 'effect': 'set-injured',
                       'person': 'X', 'value': 1},
                      result['policy_commands'])

    def test_the_set_undead_state_request_is_recorded(self):
        result = evaluate_supported_dialogue(
            self._graph(0x0700000F, (22, 24)),
            {'LastPhrase': 0.0, 'LastAnswer': 0.0})
        self.assertEqual(result['phrase_key'], 777)
        self.assertIn({'command_id': 0x0700000F, 'effect': 'set-undead-state',
                       'person': 'X', 'value': 1},
                      result['policy_commands'])

    def test_the_clear_event_request_is_deferred(self):
        nodes = self._graph(0x07000007, (24,))
        result = evaluate_supported_dialogue(
            nodes, {'LastPhrase': 0.0, 'LastAnswer': 0.0})
        self.assertEqual(result['phrase_key'], 777)
        self.assertIn({'command_id': 0x07000007, 'event': 1.0},
                      result['deferred_commands'])

    def test_the_cast_magic_request_is_recorded(self):
        result = evaluate_supported_dialogue(
            self._graph(0x02000002, (22, 24, 24)),
            {'LastPhrase': 0.0, 'LastAnswer': 0.0})
        self.assertEqual(result['phrase_key'], 777)
        self.assertIn({'command_id': 0x02000002, 'effect': 'cast-magic',
                       'spell': 'X', 'x': 1, 'y': 1},
                      result['policy_commands'])

    def test_the_set_visible_request_is_recorded(self):
        result = evaluate_supported_dialogue(
            self._graph(0x03000005, (22, 24)),
            {'LastPhrase': 0.0, 'LastAnswer': 0.0})
        self.assertEqual(result['phrase_key'], 777)
        self.assertIn({'command_id': 0x03000005, 'effect': 'set-visible',
                       'object': 'X', 'value': 1},
                      result['policy_commands'])

    def test_an_item_query_with_a_bad_shape_reads_zero(self):
        # Gate failure (packaged: d578 TestHasItem with 4 args vs the
        # 2-string spec; d311 tag-21 owner): the validator returns 0,
        # the handler returns 0.0 with no read.
        for kinds in ((22, 22, 22, 24), (21, 22)):
            nodes = self._graph(0x05000000, kinds)
            if kinds[0] == 21:
                nodes[2].f64 = 0.0
            result = evaluate_supported_dialogue(
                nodes, {'LastPhrase': 0.0, 'LastAnswer': 0.0})
            self.assertEqual(result['phrase_key'], 777)
            self.assertIn(('result', 0.0), result['state_writes'])

    def test_an_add_item_with_a_bad_shape_grants_nothing(self):
        # Gate failure (packaged: d313 4-arg call; d311 tag-21 owner):
        # no ledger, no record.
        for kinds in ((22, 22, 22, 24), (21, 22, 24)):
            nodes = self._graph(0x05000004, kinds)
            if kinds[0] == 21:
                nodes[2].f64 = 0.0
            result = evaluate_supported_dialogue(
                nodes, {'LastPhrase': 0.0, 'LastAnswer': 0.0},
                item_grants=set())
            self.assertEqual(result['phrase_key'], 777)
            self.assertEqual(result['item_commands'], ())

    def test_an_empty_del_person_is_recorded(self):
        # Packaged once (piven_slave node 114); the native handler passes
        # the empty reference through.
        nodes = self._graph(0x04000006, (22,))
        nodes[2].s = b''
        result = evaluate_supported_dialogue(nodes, {'LastPhrase': 0.0,
                                                     'LastAnswer': 0.0})
        self.assertEqual(result['phrase_key'], 777)
        self.assertIn({'command_id': 0x04000006, 'effect': 'del-person',
                       'person': ''},
                      result['policy_commands'])

if __name__ == '__main__':
    unittest.main()
