import struct
from collections import Counter
def regions(path):
    out = []
    with open(path,'rb') as f:
        while True:
            h = f.read(12)
            if not h: break
            base, ln = struct.unpack('<QI', h)
            out.append((base, f.tell(), ln)); f.seek(ln, 1)
    return out
names = ['open1','closed2','open3','open4']
regs = [dict((b,(o,l)) for b,o,l in regions(f'runs/game-command/door-{n}.bin')) for n in names]
common = sorted(set(regs[0]) & set(regs[1]) & set(regs[2]) & set(regs[3]))
fs = [open(f'runs/game-command/door-{n}.bin','rb') for n in names]
hist = Counter(); ex = {}
for base in common:
    oo = [r[base] for r in regs]
    ln = min(o[1] for o in oo)
    ds = []
    for f,(o,l) in zip(fs,oo): f.seek(o); ds.append(f.read(ln))
    n = 0; first = None
    for i in range(ln):
        a,b,c,e = ds[0][i],ds[1][i],ds[2][i],ds[3][i]
        if a==c==e and a!=b:
            n += 1
            if first is None: first = (base+i,a,b)
    if n: hist[base] = n; ex[base] = first
print('regions with hits:', len(hist))
for base,n in hist.most_common(25):
    a0,ao,ac = ex[base]
    print('  base=%08x size_hit=%d ex=%08x o=%02x c=%02x' % (base,n,a0,ao,ac))
