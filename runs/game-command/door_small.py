import struct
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
small = []
for base in common:
    oo = [r[base] for r in regs]
    ln = min(o[1] for o in oo)
    ds = []
    for f,(o,l) in zip(fs,oo): f.seek(o); ds.append(f.read(ln))
    hh = [(base+i,ds[0][i],ds[1][i]) for i in range(ln) if ds[0][i]==ds[2][i]==ds[3][i] and ds[0][i]!=ds[1][i]]
    if 0 < len(hh) <= 64: small.append((base, hh))
print('small regions:', len(small))
for base, hh in small:
    print('base=%08x nhit=%d' % (base, len(hh)))
    for a, o, c in hh[:16]: print('   %08x o=%02x c=%02x' % (a, o, c))
