"""Reproduce Iteration865's script-money routing and mapped native contracts.

Research evidence only: this does not execute the game VM or restore actors.
Reads configured immutable inputs; writes bounded JSON under project_root/runs.
"""
import hashlib
import json
from pathlib import Path
import struct
import sys
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'replay'))
from automation.host_paths import assert_writable_target, resolve_host_path
from host_data import pak_data_dir
from pak_reader import Pak
from cs_reader import read_cs
from tools import pedis
from capstone import Cs, CS_ARCH_X86, CS_MODE_32

OUT = assert_writable_target(resolve_host_path('project_root') / 'runs/iteration865-money/contract.json')
TARGET = r'scripts\dialogs\l10_1\l10.p551_debted_woman.d551.age.cs'
MONEY_CODE = 0x05000008
COUNT_CODE = 0x05000002
SAY_CODE = 0x01000004


def linked(nodes, node, offset):
    link = node.dword.get(offset)
    if not isinstance(link, tuple):
        return None
    index = link[1]
    assert 0 <= index < len(nodes), (offset, index)
    return index


def describe(node, index):
    return {'index': index, 'tag': node.tag, 'f64': node.f64,
            'string': node.s.decode('cp1251') if node.s is not None else None,
            'fields': {str(k): v for k, v in node.dword.items()}}


def corpus():
    reports, opaque, assignments, examples = [], [], [], []
    predicates = Counter()
    for archive in ('scripts.pak', 'scripts.update.3.pak'):
        p = Pak(Path(pak_data_dir()) / archive)
        stats = {'archive': archive, 'sha256': hashlib.sha256(p.data).hexdigest(),
                 'entries': len(p), 'cs_streams': 0, 'decoded_streams': 0,
                 'decoded_nodes': 0, 'closed_streams': 0, 'D_Say_calls': 0,
                 'RS_GetMoney_calls': 0, 'RS_GetMoney_any_f64': 0,
                 'RS_GetItemCountI_calls': 0}
        for entry in p.entries:
            if not entry.name.endswith('.cs'):
                continue
            data = p.read(entry.name)
            decoded = read_cs(data)
            stats['cs_streams'] += 1
            if decoded['tier'] == 'B':
                opaque.append({'archive': archive, 'member': entry.name,
                               'sha256': hashlib.sha256(data).hexdigest()})
                continue
            assert decoded['end'] == decoded['size'] == len(data)
            stats['decoded_streams'] += 1
            stats['closed_streams'] += 1
            nodes = decoded['nodes']
            stats['decoded_nodes'] += len(nodes)
            for index, node in enumerate(nodes):
                stats['RS_GetMoney_any_f64'] += node.f64 == MONEY_CODE
                if node.tag == 48:
                    stats['D_Say_calls'] += node.f64 == SAY_CODE
                    stats['RS_GetMoney_calls'] += node.f64 == MONEY_CODE
                    stats['RS_GetItemCountI_calls'] += node.f64 == COUNT_CODE
                if node.tag == 50:
                    left, right = linked(nodes, node, 0x10), linked(nodes, node, 0x14)
                    if left is not None and right is not None and nodes[left].s == b'money' and nodes[right].tag == 48:
                        rhs = nodes[right]
                        args = [nodes[value[1]].s.decode('cp1251') if nodes[value[1]].s is not None else nodes[value[1]].f64
                                for offset, value in sorted(rhs.dword.items())
                                if offset >= 0x18 and isinstance(value, tuple)]
                        assignments.append({'archive': archive, 'member': entry.name,
                                            'node': index, 'code': int(rhs.f64), 'args': args})
                if 0 <= node.tag <= 20:
                    left, right = linked(nodes, node, 0x10), linked(nodes, node, 0x14)
                    if left is not None and right is not None and nodes[left].s == b'money' and nodes[right].tag == 24:
                        predicates[(archive, node.tag)] += 1
            if entry.name == TARGET:
                starts = [a['node'] for a in assignments if a['archive'] == archive and a['member'] == TARGET]
                assert starts
                picked = []
                for index, node in enumerate(nodes):
                    if node.tag != 10:
                        continue
                    left, right = linked(nodes, node, 0x10), linked(nodes, node, 0x14)
                    if left is not None and right is not None and nodes[left].s == b'money' and nodes[right].f64 == 499:
                        picked.append(index)
                assert picked
                indices = set(starts + picked)
                for index in list(indices):
                    indices.update(v[1] for v in nodes[index].dword.values() if isinstance(v, tuple))
                for index in list(indices):
                    indices.update(v[1] for k, v in nodes[index].dword.items() if isinstance(v, tuple) and k >= 0x18)
                examples.append({'archive': archive, 'member': TARGET,
                                 'sha256': hashlib.sha256(data).hexdigest(),
                                 'nodes': [describe(nodes[i], i) for i in sorted(indices)]})
        assert stats['D_Say_calls'] > 0 and stats['RS_GetItemCountI_calls'] > 0
        assert stats['RS_GetMoney_calls'] == stats['RS_GetMoney_any_f64'] == 0
        reports.append(stats)
    return {'archives': reports, 'opaque_not_covered_by_negative': opaque,
            'money_assignments': assignments, 'representative_consumers': examples,
            'money_numeric_predicates': [{'archive': a, 'tag': t, 'count': n}
                                         for (a, t), n in sorted(predicates.items())]}


def native():
    data, base, sections = pedis.load()
    md = Cs(CS_ARCH_X86, CS_MODE_32)
    def mapped(va, size):
        matches = [s for s in sections if s[1] <= va - base < s[1] + s[2]]
        assert len(matches) == 1
        name, rva, vsize, raw, rawsize = matches[0]
        delta = va - base - rva
        assert delta + size <= vsize and delta + size <= rawsize
        result = data[raw + delta:raw + delta + size]
        assert len(result) == size
        return result
    def block(va, size):
        raw = mapped(va, size)
        instructions = list(md.disasm(raw, va))
        assert sum(i.size for i in instructions) == size
        return {'va': hex(va), 'size': size, 'sha256': hashlib.sha256(raw).hexdigest(),
                'bytes': raw.hex(), 'instructions': [
                    {'va': hex(i.address), 'size': i.size, 'mnemonic': i.mnemonic, 'operands': i.op_str}
                    for i in instructions]}
    guard = block(0x14038c6c, 94)
    handler = block(0x14040d40, 88)
    count = block(0x1404c574, 282)
    person = block(0x1402914c, 290)
    registry = block(0x1404289b, 0x2a)
    literal_va = 0x14091884
    literal = mapped(literal_va, 32).split(b'\0', 1)[0].decode('ascii')
    assert literal == 'RS_GetItemCountI'
    assert any(i['mnemonic'] == 'push' and i['operands'] == '0x14040d40' for i in registry['instructions'])
    assert any(i['mnemonic'] == 'fild' and i['operands'] == 'dword ptr [esp]' for i in handler['instructions'])
    assert any(i['operands'] == 'edx, dword ptr [eax + 0xa8]' for i in count['instructions'])
    assert any(i['operands'] == 'edx, dword ptr [eax + 0xb0]' for i in count['instructions'])
    default = struct.unpack('<d', mapped(0x14091408, 8))[0]
    assert default == 0.0
    tag10 = struct.unpack('<I', mapped(0x14090680 + 10 * 4, 4))[0]
    assert tag10 == 0x1403ae1b
    comparison = block(tag10, 0x1403ae5d - tag10)
    assert any(i['mnemonic'] == 'fcompp' for i in comparison['instructions'])
    assert any(i['mnemonic'] == 'ja' and i['operands'] == '0x1403ae49' for i in comparison['instructions'])
    tag10_a = struct.unpack('<I', mapped(0x14090580 + 10 * 4, 4))[0]
    assert tag10_a == 0x1403a48a
    comparison_a = block(tag10_a, 66)
    assert any(i['mnemonic'] == 'fcompp' for i in comparison_a['instructions'])
    assert any(i['mnemonic'] == 'ja' and i['operands'] == '0x1403a4b8' for i in comparison_a['instructions'])
    return {'module': str(pedis.PATH), 'module_sha256': hashlib.sha256(data).hexdigest(),
            'sections': sections, 'argument_validator': guard, 'item_count_handler': handler,
            'owned_reference_sum': count, 'person_name_resolver': person, 'binding': registry,
            'binding_literal': literal, 'bad_signature_return': default,
            'numeric_dispatch_header': block(0x1403a914, 0x26),
            'tag10_comparison': comparison, 'tag10_other_family_comparison': comparison_a}


if __name__ == '__main__':
    result = {'iteration': 865, 'scope': 'All Tier-A streams in both installed script archives; six base Tier-B streams remain opaque.',
              'corpus': corpus(), 'native': native()}
    observation = json.loads((ROOT / 'runs/iteration864-wallet/observation.json').read_text(encoding='utf-8'))
    result['independent_actor_name_control'] = [
        {'phase': s['phase'], 'selected_key': s['script_actor_key'],
         'exact_name_hex': bytes.fromhex(s['actor_name_region']).split(b'\0', 1)[0].hex(),
         'item_references': [struct.unpack_from('<I', bytes.fromhex(i['raw_0xc0']), 0xa8)[0] for i in s['items']]}
        for s in observation['snapshots']]
    assert all(s['exact_name_hex'] == b'Hero'.hex() for s in result['independent_actor_name_control'])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'result': str(OUT), 'archives': result['corpus']['archives'],
                      'opaque': len(result['corpus']['opaque_not_covered_by_negative']),
                      'bad_signature_return': result['native']['bad_signature_return'],
                      'tag10': 'ordered left > right, numeric 0/1 in ST0',
                      'production_gameplay_changed': False}))
