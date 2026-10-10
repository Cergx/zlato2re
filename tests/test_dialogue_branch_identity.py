"""Cross-run byte identity for both stage-1 branch continuations.

The freshly observed break-time records (iterations 588/590) must equal the
fixture record bytes byte-for-byte: the 0x3aad-branch farewell record and the
0x31ad-branch stage-2 record. This locks the native-to-fixture correspondence
against drift; it is not a re-test of lifecycle transitions.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'replay'))
sys.path.insert(0, str(ROOT / 'tools'))


def breaktime_records(run_id):
    out = []
    path = ROOT / 'runs' / run_id / 'type12-breaktime.jsonl'
    with open(path, encoding='utf-8') as stream:
        for line in stream:
            line = line.strip()
            if line:
                out.append(json.loads(line)['break_time_record'])
    return out


class TestDialogueBranchIdentity(unittest.TestCase):
    def test_farewell_branch_bytes_match_fixture(self):
        records = breaktime_records('iteration588-stage1-proven')
        farewell = [r for r in records if r.get('phrase_u32') == '0x3b2f']
        self.assertEqual(len(farewell), 1)
        fixture = json.loads((ROOT / 'evidence' / 'scenarios' / 'kotar-farewell-0x3b2f.json').read_text(encoding='utf-8'))['record']
        self.assertEqual(farewell[0]['record_prefix_hex'], fixture['record_prefix_hex'])
        self.assertEqual(farewell[0]['reply_entries_hex'], fixture['reply_entries_hex'])
        self.assertEqual(farewell[0]['reply_keys_u32'], ['0x3583'])

    def test_stage2_branch_bytes_match_fixture(self):
        records = breaktime_records('iteration590-stage1-reply2')
        stage2 = [r for r in records if r.get('phrase_u32') == '0x31b3']
        self.assertEqual(len(stage2), 1)
        fixture = json.loads((ROOT / 'evidence' / 'scenarios' / 'kotar-stage2-selection.json').read_text(encoding='utf-8'))['record']
        self.assertEqual(stage2[0]['record_prefix_hex'], fixture['record_prefix_hex'])
        self.assertEqual(stage2[0]['reply_entries_hex'], fixture['reply_entries_hex'])
        self.assertEqual(stage2[0]['reply_keys_u32'], ['0x31b4', '0x3aad'])


if __name__ == '__main__':
    unittest.main()
