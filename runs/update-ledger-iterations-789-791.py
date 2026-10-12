import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from tools.evidence_write import get, put

LEDGER = ROOT / 'evidence' / 'client-dialogue-cs-20261004.json'
UPDATES = [
    ('PORT__ITERATION789_SLOT5_LOAD_OBSERVATION_20261013', 'evidence/product-iteration-789.json'),
    ('PORT__ITERATION790_SLOT5_L1_1_SCENE_VISUAL_MATCH_20261013', 'evidence/product-iteration-790.json'),
    ('PORT__ITERATION791_L1_1_TARGET_PERSON_DIALOGUE_JOIN_20261013', 'evidence/product-iteration-791.json'),
    ('PORT__ITERATION792_P618_L1_3_SCENE_OWNER_20261013', 'evidence/product-iteration-792.json'),
    ('PORT__ITERATION793_SLOT0_DOWN_PAN_NO_VIEW_SHIFT_20261013', 'evidence/product-iteration-793.json'),
]
for key, relative_path in UPDATES:
    product_path = ROOT / relative_path
    product = json.loads(product_path.read_text(encoding='utf-8'))
    if product.get('schema') != 'zlato2re.product-iteration.v1':
        raise ValueError('unexpected product schema in %s' % relative_path)
    put(key, product, path=str(LEDGER))
    if get(key, path=str(LEDGER)) != product:
        raise AssertionError('ledger readback mismatch for %s' % key)
    print('%s <- %s' % (key, relative_path))
