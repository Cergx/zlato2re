"""Build a fresh Iteration 1119 RL_5 ordered checkpoint harness."""
import hashlib
from pathlib import Path

RUN = Path('runs/iteration1119-rl5-checkpoint-positive')
BASE = RUN / 'base_viewer_verify.py'
DEST = RUN / 'viewer_verify.py'
source = BASE.read_text(encoding='utf-8')
base_sha256 = hashlib.sha256(BASE.read_bytes()).hexdigest()


def sub(old, new, count=1):
    global source
    actual = source.count(old)
    assert actual == count, (actual, old[:100])
    source = source.replace(old, new, count)


sub('iteration1114-rl5-checkpoint-cross',
    'iteration1119-rl5-checkpoint-positive', count=2)
sub("        'iteration': 1114,\n        'cycle_id': 'RE-C042',\n        'revision': 1,",
    "        'iteration': 1119,\n        'cycle_id': 'RE-C042',\n        'revision': 2,")
sub("    out.mkdir(parents=True, exist_ok=True)",
    "    out.mkdir(parents=True, exist_ok=True)\n"
    "    acquisition_source_identity = source_identity()\n"
    "    acquisition_harness_sha256 = hashlib.sha256(\n"
    "        Path(__file__).read_bytes()).hexdigest()")
sub("        'source_identity': source_identity(),\n"
    "        'harness_sha256': hashlib.sha256(\n"
    "            Path(__file__).read_bytes()).hexdigest(),\n"
    "        'base_harness_sha256': hashlib.sha256(\n"
    "            Path('runs/iteration1109-ally-cancel-refusal/'\n"
    "                 'viewer_verify.py').read_bytes()).hexdigest(),",
    "        'source_identity_at_start': acquisition_source_identity,\n"
    "        'source_identity_at_exit': source_identity(),\n"
    "        'harness_sha256_at_start': acquisition_harness_sha256,\n"
    "        'harness_sha256_at_exit': hashlib.sha256(\n"
    "            Path(__file__).read_bytes()).hexdigest(),\n"
    "        'base_harness_sha256': '" + base_sha256 + "',")
DEST.write_text(source, encoding='utf-8')
print('base_harness_sha256', base_sha256)
print('built_harness_sha256', hashlib.sha256(DEST.read_bytes()).hexdigest())
print('written', DEST)
