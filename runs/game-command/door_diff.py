import struct, sys
def index(path):
    idx = {}; off = 0
    with open(path,'rb') as f:
        while True:
            h = f.read(12)
            if not h: break
            base, ln = struct.unpack('<QI', h)
            idx[base] = (off+12, ln); f.seek(ln, 1); off += 12+ln
    return idx
def span(path):
    with open(path,'rb') as f: return f.read()
i1, i2, i3 = (index(f'runs/game-command/door-{n}.bin') for n in ('open1','closed2','open3'))
common = sorted(set(i1) & set(i2) & set(i3))
print('common regions:', len(common))
f1, f2, f3 = (open(f'runs/game-command/door-{n}.bin','rb') for n in ('open1','closed2','open3'))
hits = []
for base in common:
    o1,l1 = i1[base]; o2,l2 = i2[base]; o3,l3 = i3[base]
    ln = min(l1,l2,l3)
    f1.seek(o1); d1 = f1.read(ln); f2.seek(o2); d2 = f2.read(ln); f3.seek(o3); d3 = f3.read(ln)
    for i in range(ln):
        a, b, c = d1[i], d2[i], d3[i]
        if a == c != b: hits.append((base+i, a, b))
print('door-pattern bytes:', len(hits))
seen = set()
for addr, a, b in hits[:40]:
    key = addr >> 12
    if key not in seen: seen.add(key); print('  %08x: open=%02x closed=%02x' % (addr, a, b))
