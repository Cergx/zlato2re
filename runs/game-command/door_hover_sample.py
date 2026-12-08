import sys, time, ctypes
W = ctypes.windll.user32
class P(ctypes.Structure): _fields_ = [('x', ctypes.c_long), ('y', ctypes.c_long)]
hwnd = int(sys.argv[1]); dur = float(sys.argv[2]); out = sys.argv[3]
r = ctypes.wintypes.RECT(); W.GetWindowRect(hwnd, ctypes.byref(r))
ox, oy = r.left, r.top
t0 = time.time(); rows = []
while time.time() - t0 < dur:
    p = P(); W.GetCursorPos(ctypes.byref(p))
    rows.append((round(time.time()-t0,1), p.x-ox, p.y-oy))
    time.sleep(0.2)
with open(out, 'w') as f:
    for t,x,y in rows: f.write(f'{t} {x} {y}\n')
print('samples:', len(rows))
