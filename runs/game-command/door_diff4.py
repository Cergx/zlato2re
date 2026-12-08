import struct
def index(path):
    idx = {}; off = 0
    with open(path,'rb') as f:
        while True:
            h = f.read(12)
            if not h: break
            base, ln = struct.unpack('<QI', h)
            idx[base] = (off+12, ln); f.seek(ln, 1); off += 12+ln
    return idx
names = ['open1','closed2','open3','open4']
idx = [index(f'runs/game-command/door-{n}.bin') for n in names]
common = sorted(set(idx[0]) & set(idx[1]) & set(idx[2]) & set(idx[3]))
print('common regions:', len(common))
fs = [open(f'runs/game-command/door-{n}.bin','rb') for n in names]
hits = []
for base in common:
    offs = [ix[base] for ix in idx]
    ln = min(o[1] for o in offs)
    ds = []
    for f,(o,l) in zip(fs,offs): f.seek(o); ds.append(f.read(ln))
    d1,d2,d3,d4 = ds
    for i in range(ln):
        a,b,c,e = d1[i],d2[i],d3[i],d4[i]
        if a==c==e and a!=b: hits.append((base+i,a,b))
print('flag-pattern bytes:', len(hits))
seen = set(); shown = 0
for addr,a,b in hits:
    key = addr >> 12
    if key not in seen and shown < 40:
        seen.add(key); shown += 1
        print('  %08x: open=%02x closed=%02x' % (addr,a,b))
