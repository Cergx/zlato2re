"""Acceptance-gate regression for the supported Kotar native route."""
import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from automation.native_kotar_acceptance import (  # noqa: E402
    classify_route, multiset_delta, page_input_allowed, route_exit_code,
    target_input_allowed)


def _page(point=(351, 557)):
    return {'info': {
        'match': {'match': True, 'mean': 0.0, 'changed': 0.0},
        'text_match': {'match': True, 'mean': 0.0, 'changed': 0.0},
        'blocks': [{'y': [551, 558], 'dark_pixels': 208, 'point': list(point)}],
        'border': 138,
        'context': {'active': 1, 'generation': 1, 'caller': 22},
    }}


def _fixture():
    return {
        'owner_before': [[18, 812, 1000]],
        'closed': {
            'context': {'active': 0, 'generation': 4, 'caller': 4294967295},
            'border': 3,
            'owner_rows': [[18, 812, 1000], [25, 1019, 1]],
            'added': [[25, 1019, 1]],
            'removed': [],
        },
        'repeat': _page(),
        'owner_pre_repeat': [[18, 812, 1000], [25, 1019, 1]],
        'repeat_closed': {
            'context': {'active': 0, 'generation': 2, 'caller': 4294967295},
            'border': 3,
            'owner_rows': [[18, 812, 1000], [25, 1019, 1]],
            'added': [],
            'removed': [],
        },
    }

def _observe_only_fixture():
    info = _page()['info']
    info['context'].update({
        'status': 'empty', 'server_pointer': '0x3f90068', 'head': '0x0',
        'nodes': [], 'node_count': 0, 'keys': [], 'phrase_key': None,
        'reply_keys': [], 'max_nodes': 16,
    })
    return {
        'status': 'OBSERVED_ONLY',
        'stop_reason': 'first gated page captured; no reply input sent',
        'events': [],
        'stage0': {'info': info},
    }



class TestNativeKotarAcceptance(unittest.TestCase):
    def test_h1_requires_no_owner_delta_and_keeps_unobserved_distinct(self):
        verdict = classify_route(_fixture())
        self.assertEqual(verdict['verdict'], 'H1_NO_ITEM_DELTA')
        self.assertTrue(verdict['visual_reply']['page_matched'])
        self.assertEqual(verdict['owner_delta'], {'added': [], 'removed': []})
        self.assertEqual(verdict['executed_reply_id'], 'UNOBSERVED')
        self.assertEqual(verdict['Kotar_povtor'], 'UNOBSERVED')

    def test_h2_reports_owner_delta(self):
        route = _fixture()
        route['repeat_closed']['owner_rows'] = [[18, 812, 1000], [25, 1019, 2]]
        route['repeat_closed']['added'] = [[25, 1019, 1]]
        verdict = classify_route(route)
        self.assertEqual(verdict['verdict'], 'H2_ITEM_DELTA')
        self.assertEqual(verdict['owner_delta']['added'], [(25, 1019, 1)])

    def test_page_mismatch_refuses_result(self):
        route = _fixture()
        route['repeat']['info']['match']['match'] = False
        self.assertEqual(classify_route(route)['verdict'], 'REFUSED')

    def test_owner_before_repeat_mismatch_refuses_result(self):
        route = _fixture()
        route['owner_pre_repeat'] = [[18, 812, 1000]]
        self.assertEqual(classify_route(route)['verdict'], 'REFUSED')

    def test_initial_grant_mismatch_refuses_result(self):
        route = _fixture()
        route['closed']['owner_rows'] = [[18, 812, 1000]]
        self.assertEqual(classify_route(route)['verdict'], 'REFUSED')

    def test_multiset_delta_preserves_duplicate_rows(self):
        added, removed = multiset_delta(
            [[18, 812, 1000], [25, 1019, 1]],
            [[18, 812, 1000], [25, 1019, 1], [25, 1019, 1]])
        self.assertEqual(added, [(25, 1019, 1)])
        self.assertEqual(removed, [])
        added, removed = multiset_delta(
            [[18, 812, 1000], [25, 1019, 1], [25, 1019, 1]],
            [[18, 812, 1000], [25, 1019, 1]])
        self.assertEqual(added, [])
        self.assertEqual(removed, [(25, 1019, 1)])

    def test_unstable_repeat_sample_refuses(self):
        route = _fixture()
        route['repeat_closed']['stable'] = False
        self.assertEqual(classify_route(route)['verdict'], 'REFUSED')

    def test_route_exit_code_fails_stopped_or_refused(self):
        self.assertEqual(route_exit_code('H1_NO_ITEM_DELTA'), 0)
        self.assertEqual(route_exit_code('H2_ITEM_DELTA'), 0)
        self.assertEqual(route_exit_code('STOPPED'), 1)
        self.assertEqual(route_exit_code('REFUSED'), 1)
        self.assertEqual(route_exit_code('OBSERVED_ONLY'), 0)

    def test_observe_only_requires_page_and_no_reply_input(self):
        route = _observe_only_fixture()
        verdict = classify_route(route)
        self.assertEqual(verdict['verdict'], 'OBSERVED_ONLY')
        self.assertEqual(verdict['server_dialog']['status'], 'empty')
        self.assertFalse(verdict['reply_input_sent'])

        route['events'] = [{'key': 'DIK_1'}]
        self.assertEqual(classify_route(route)['verdict'], 'REFUSED')

        route = _observe_only_fixture()
        route['stage0']['info']['text_match']['match'] = False
        self.assertEqual(classify_route(route)['verdict'], 'REFUSED')

    def test_runner_check_observation_exit_codes(self):
        runner = os.path.join(_ROOT, 'tools', 'native_kotar_route.py')
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, 'observation.json')
            with open(path, 'w', encoding='utf-8') as handle:
                json.dump({'state_visual_route': _observe_only_fixture()}, handle)
            observed = subprocess.run(
                [sys.executable, runner, '--check-observation', path],
                capture_output=True, text=True)
            self.assertEqual(observed.returncode, 0, observed.stderr)
            self.assertEqual(json.loads(observed.stdout)['verdict'], 'OBSERVED_ONLY')

            with open(path, 'w', encoding='utf-8') as handle:
                json.dump({'state_visual_route': _fixture()}, handle)
            ok = subprocess.run([sys.executable, runner, '--check-observation', path],
                                capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stderr)
            self.assertEqual(json.loads(ok.stdout)['verdict'], 'H1_NO_ITEM_DELTA')
            route = _fixture()
            route['repeat']['info']['match']['match'] = False
            with open(path, 'w', encoding='utf-8') as handle:
                json.dump({'state_visual_route': route}, handle)
            refused = subprocess.run([sys.executable, runner, '--check-observation', path],
                                     capture_output=True, text=True)
            self.assertEqual(refused.returncode, 1, refused.stderr)

    def test_input_gates_refuse_blank_page_and_unstable_target(self):
        page = _page()[ 'info']
        self.assertTrue(page_input_allowed(page))
        blank = copy.deepcopy(page)
        blank['blocks'][0]['point'] = None
        self.assertFalse(page_input_allowed(blank))
        inactive = copy.deepcopy(page)
        inactive['context']['active'] = 0
        self.assertFalse(page_input_allowed(inactive))
        gate = {'first': {'valid': True, 'hit': 1}, 'second': {'valid': True, 'hit': 1},
                'stable': True, 'foreground': True,
                'context': {'active': 0}}
        self.assertTrue(target_input_allowed(gate))
        gate['second']['hit'] = 2
        self.assertFalse(target_input_allowed(gate))


if __name__ == '__main__':
    unittest.main(verbosity=2)
