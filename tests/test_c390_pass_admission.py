"""C390 r1: exact packed P252 stage-40 admission graph (PORT_ONLY static proof)."""
import hashlib
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

from automation.host_paths import resolve_host_path  # noqa: E402
from cs_reader import read_cs  # noqa: E402
from pak_reader import Pak  # noqa: E402
from tests.test_tk_journey_panel import _acquisition  # noqa: E402

P252 = 'scripts\\dialogs\\scen1\\l10_2_1.p252_canceler.d252.age.cs'
P251 = 'scripts\\dialogs\\scen1\\l10_2_1.p251_king.d251.age.cs'
P569 = 'scripts\\dialogs\\scen1\\l14.p569_invisible_mage.d569.age.cs'
VAR = b'L06_MarvCapital_s1_GetAmulet'


def target(value):
    return value[1] if isinstance(value, tuple) else value


def scalar_matches(nodes, value):
    """All-node matcher: any variable node adjacent to the requested literal."""
    found = []
    for index, node in enumerate(nodes):
        if node.s != VAR:
            continue
        for neighbour in nodes[max(0, index - 4):index + 5]:
            if neighbour.f64 == value:
                found.append(index)
                break
    return found


class TestC390AdmissionGraph(unittest.TestCase):
    def test_c390_exact_stage40_pass_graph_with_controls(self):
        data = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        scripts = Pak(os.path.join(data, 'scripts.pak'))
        p252 = read_cs(scripts.read(P252))['nodes']
        p251 = read_cs(scripts.read(P251))['nodes']
        p569 = read_cs(scripts.read(P569))['nodes']

        self.assertTrue(scalar_matches(p251, 41.0), 'P251 41 control')
        self.assertTrue(scalar_matches(p569, 42.0), 'P569 42 control')
        forties = scalar_matches(p252, 40.0)
        self.assertTrue(forties)

        last_answer = [index for index, node in enumerate(p252)
                       if node.tag == 7 and 16 in node.dword
                       and 20 in node.dword
                       and p252[target(node.dword[16])].s == b'LastAnswer'
                       and p252[target(node.dword[20])].f64 == 14512.0]
        self.assertEqual(last_answer, [794, 823])

        comparators = [index for index in forties
                       if any(parent.tag == 50 and index in (
                           target(parent.dword.get(16)),
                           target(parent.dword.get(20)))
                           for parent in p252)]
        self.assertEqual(comparators, [809, 838])
        writers = [index for index, node in enumerate(p252)
                   if node.tag == 48 and node.f64 == 83886081.0
                   and any(p252[child].s == b'QST_1_0_78'
                           for child in node.dwords)]
        self.assertEqual(writers, [813, 842])
        literals = {}
        for key in (14512.0, 14522.0, 14524.0):
            literals[str(int(key))] = [index for index, node
                                       in enumerate(p252)
                                       if node.f64 == key]
        self.assertEqual(literals, {
            '14512': [435, 796, 825, 876], '14522': [420, 454],
            '14524': [58, 427]})
        inbound = [index for index, node in enumerate(p252)
                   if node.tag == 7 and 16 in node.dword
                   and 20 in node.dword
                   and p252[target(node.dword[16])].s == b'LastAnswer'
                   and p252[target(node.dword[20])].f64 in
                   (14512.0, 14522.0, 14524.0, 2749.0, 12857.0)]
        self.assertEqual(len(inbound), 6)
        for parent_index, inner_index, writer_index in zip(
                (808, 837), (811, 840), writers):
            parent = p252[parent_index]
            self.assertEqual(parent.tag, 50)
            self.assertEqual(target(parent.dword[12]), inner_index)
            self.assertEqual(target(p252[inner_index].dword[20]),
                             writer_index)

        out_dir = os.path.join(_acquisition(), 'c390-admission-graph')
        os.makedirs(out_dir, exist_ok=True)
        manifest = {
            'members': {name: hashlib.sha256(scripts.read(name)).hexdigest()
                        for name in (P252, P251, P569)},
            'scalar_matches': {'P252_40': forties, 'P251_41':
                               scalar_matches(p251, 41.0),
                               'P569_42': scalar_matches(p569, 42.0)},
            'last_answer_14512': last_answer,
            'comparators': comparators,
            'pass_writers': writers,
            'status': 'source graph bound; no state seeded and no pass earned',
        }
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    unittest.main()
