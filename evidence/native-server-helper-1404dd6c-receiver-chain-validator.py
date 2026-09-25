import hashlib, json, re
from pathlib import Path

source = Path('evidence/native-server-full-disassembly-20260916.txt')
artifact = Path('evidence/native-server-helper-1404dd6c-receiver-chain-20260916.json')
t = source.read_text(encoding='utf-8')
data = json.loads(artifact.read_text(encoding='utf-8'))
expected = {
 '1404e076': '8b 0d f8 8d 08 14',
 '1404e07c': '83 c1 24',
 '1404e07f': 'e8 14 2f fe ff',
 '1404e095': '89 44 24 0c',
 '1404e0a8': '8b 74 24 0c',
 '1404e0e1': '89 74 24 14',
 '1404e13a': '8d 70 24',
 '1404e1b8': '50',
 '1404e1b9': '8b 4c 24 10',
 '1404e1bd': 'e8 22 10 00 00',
 '1404e1af': '8b d8',
 '1404e1b1': '3b d8',
 '1404e1b3': '72 0d',
 '1404e1b5': '8d 43 0a',
 '1404e202': '8b 1d f8 8d 08 14',
 '1404e208': '8b 43 2c',
 '1404e20b': '8d 4b 24',
 '1404e212': '6a 0a',
 '1404e214': 'e8 cb 0f 00 00',
 '1404f2e9': '89 5d 0c',
 '1404f2ec': '89 45 08',
}
for address, bytes_ in expected.items():
    assert re.search(rf'^{address}:\s+{re.escape(bytes_)}\s+', t, re.M), address
assert data['scope']['receiver'] == '[global]+0x24'
assert any('0x1404F1E4 writes allocated/copy buffer to receiver+0x0C' in x for x in data['classification']['PROVEN'])
chain = ' '.join(data['chain'])
assert '0x1404E0E1 saves it at pre-push stack slot [esp+0x14]' in chain
assert '0x1404E1B9 reads the shifted saved receiver' in chain
assert 'first statically proven' not in json.dumps(data)
blob = json.dumps(data)
assert 'first-free-bit index' in blob
assert 'not proven to compute a global popcount or total occupied-bit count' in blob
assert 'number of occupied bits' not in blob
assert data['derived_from'][0]['sha256'] == hashlib.sha256(source.read_bytes()).hexdigest()
print(json.dumps({'status':'passed','initializer':'0x1404F1E4','writes':['receiver+0x0C','receiver+0x08'],'argument':10}))
