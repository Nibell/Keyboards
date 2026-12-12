"""Compute all placements for the Q1 Pico PCB in the Keychron CAD frame (mm, y up).
Writes layout.json consumed by gen_pcb.py (KiCad python)."""
import json, math, sys
import numpy as np
sys.path.insert(0, '/tmp/q1/gen')
from layout import SWITCHES, ENC, MX_PINS, STABS, MOUNT

OUT = {}
# ---------------------------------------------------------------- outline
wires = json.load(open('/tmp/q1/pcb.json'))['wires']
outline = max(wires, key=len)
segs = []
for s in outline:
    if s[0] == 'L':
        segs.append({'t': 'L', 'a': s[1:3], 'b': s[3:5]})
    else:
        segs.append({'t': 'A', 'a': s[4:6], 'm': s[8:10], 'b': s[6:8]})
OUT['outline'] = segs
poly = []
for s in segs:
    poly += [tuple(s['a'])] + ([tuple(s['m'])] if s['t'] == 'A' else []) + [tuple(s['b'])]


def inside(x, y, margin=0.0):
    # ray casting over segment soup (segments are a closed loop, unordered direction)
    c = False
    pts = [(s['a'], s['b']) if s['t'] == 'L' else None for s in segs]
    edges = []
    for s in segs:
        if s['t'] == 'L':
            edges.append((s['a'], s['b']))
        else:
            edges += [(s['a'], s['m']), (s['m'], s['b'])]
    for (x1, y1), (x2, y2) in edges:
        if (y1 > y) != (y2 > y):
            xi = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if xi > x:
                c = not c
    if not c:
        return False
    if margin > 0:
        for (x1, y1), (x2, y2) in edges:
            dx, dy = x2 - x1, y2 - y1
            L = dx * dx + dy * dy
            t = 0 if L == 0 else max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / L))
            if math.hypot(x - x1 - t * dx, y - y1 - t * dy) < margin:
                return False
    return True

# ---------------------------------------------------------------- matrix
ROWY = [(49.9, 0), (25.9, 1), (6.9, 2), (-2.7, 2), (-12.1, 3), (-31.1, 4), (-36.1, 4), (-50.1, 5), (-55.1, 5)]
def row_of(y):
    return min(ROWY, key=lambda r: abs(r[0] - y))[1]
numx = sorted(x for x, y, t in SWITCHES if abs(y - 25.9) < .1)
assert len(numx) == 15
keys = [dict(x=x, y=y, t=t) for x, y, t in SWITCHES] + [dict(x=ENC[0], y=ENC[1], t='E')]
for r in range(6):
    rk = sorted([k for k in keys if row_of(k['y']) == r], key=lambda k: k['x'])
    last = -1
    for i, k in enumerate(rk):
        ideal = min(range(15), key=lambda c: abs(numx[c] - k['x']))
        c = max(ideal, last + 1)
        c = min(c, 15 - (len(rk) - i))
        k['row'], k['col'] = r, c
        last = c
seen = set()
for k in keys:
    assert (k['row'], k['col']) not in seen, k
    seen.add((k['row'], k['col']))

# ---------------------------------------------------------------- Pico (under the PCB on a 2.54 header, components facing UP toward the PCB)
PICO_C, PICO_TH = (-96.0, 26.5), math.pi / 2
PICO_GAP = 3.0  # PCB bottom -> Pico top: 2.54 header plastic (2.5) + 0.5 shim; micro-USB stays on
def pico_xf(mx, my):
    """Pico model coords (component side up, y toward USB) -> CAD. Components face the PCB, so seen from above it is NOT mirrored."""
    lx, ly = mx, my
    c, s = math.cos(PICO_TH), math.sin(PICO_TH)
    return (PICO_C[0] + lx * c - ly * s, PICO_C[1] + lx * s + ly * c)
pico_pins = {}
for k in range(20):
    pico_pins[k + 1] = pico_xf(-8.89, 24.13 - 2.54 * k)
    pico_pins[40 - k] = pico_xf(8.89, 24.13 - 2.54 * k)
OUT['pico'] = dict(c=PICO_C, th=math.degrees(PICO_TH), pin1=pico_pins[1], pin20=pico_pins[20], pin40=pico_pins[40])
tp = {'TP2_DM': pico_xf(1, 24.3), 'TP3_DP': pico_xf(-1, 24.3), 'TP6_BOOT': pico_xf(-2.5, 12.5)}
OUT['pico_tp'] = tp
OUT['bootsel_cutout'] = None  # not needed with a 3 mm gap
OUT['pico_gap'] = PICO_GAP
G = np.load('/tmp/q1/picogrid.npz'); gx, gy, GH = G['xs'], G['ys'], G['H']
def pico_local(x, y):
    dx, dy = x - PICO_C[0], y - PICO_C[1]
    c, s = math.cos(-PICO_TH), math.sin(-PICO_TH)
    lx, ly = dx * c - dy * s, dx * s + dy * c
    return lx, ly  # model coords
def pico_height(x, y):
    mx, my = pico_local(x, y)
    if abs(mx) > 10.6 or abs(my) > 25.6:
        return None
    i = int(round((mx - gx[0]) / 0.5)); j = int(round((my - gy[0]) / 0.5))
    i = min(max(i, 0), len(gx) - 1); j = min(max(j, 0), len(gy) - 1)
    return float(GH[max(0, j - 1):j + 2, max(0, i - 1):i + 2].max())

# ---------------------------------------------------------------- fixed parts
J1_C = (-129.57, 47.7)            # 2x4 2.54 header (cable wires), between F1/F2
J1_PINS = {}
# PinHeader_2x04 local: pin1 (0,0), pin2 (2.54,0), pin3 (0,2.54)... (KiCad y down). Place pin1 top-left.
j1_origin = (J1_C[0] - 1.27, J1_C[1] + 3.81)
for n in range(8):
    col, row = n % 2, n // 2
    J1_PINS[n + 1] = (j1_origin[0] + 2.54 * col, j1_origin[1] - 2.54 * row)
OUT['j1'] = dict(origin=j1_origin, pins=J1_PINS)
TACT = {'SW_RST': (-67.42, -50.104), 'SW_BOOT': (-15.42, -50.104)}  # body centres in plate slots
OUT['tact'] = TACT
OUT['enc'] = ENC
OUT['mount'] = MOUNT
OUT['stabs'] = STABS
OUT['keys'] = keys

# ---------------------------------------------------------------- obstacle model
circles = []   # (x, y, r) copper/hole keepouts for THT pads (r already includes own size)
rects = []     # (x0, y0, x1, y1) top-side body keepouts
for k in keys:
    if k['t'] == 'E':
        continue
    x, y = k['x'], k['y']
    rects.append((x - 7.2, y - 7.2, x + 7.2, y + 7.2))
    circles.append((x, y, 2.0))
    for dx, dy in MX_PINS:
        circles.append((x + dx, y + dy, 1.1))
    for dx in (-5.08, 5.08):
        circles.append((x + dx, y, 0.85))
ex, ey = ENC
rects.append((ex - 6.6, ey - 8.3, ex + 6.6, ey + 8.6))
for x, y, d in STABS:
    circles.append((x, y, d / 2))
# stab housings (top side): pair holes sharing x (vertical housing) or y (ISO enter, horizontal housing)
pairs = {}
for x, y, d in STABS:
    pairs.setdefault(('x', round(x, 2)) if not (90 < x < 110 and -16 < y < 11) else ('y', round(y, 2)), []).append((x, y))
for (ax, v), pts in pairs.items():
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    if ax == 'x':
        rects.append((min(xs) - 3.5, min(ys) - 2.7, max(xs) + 3.5, max(ys) + 2.7))
    else:
        rects.append((min(xs) - 2.7, min(ys) - 3.5, max(xs) + 2.7, max(ys) + 3.5))
for x, y in MOUNT:
    circles.append((x, y, 2.6))
for p in J1_PINS.values():
    circles.append((p[0], p[1], 0.85))
rects.append((J1_C[0] - 2.6, J1_C[1] - 5.2, J1_C[0] + 2.6, J1_C[1] + 5.2))
for n, (x, y) in TACT.items():
    rects.append((x - 4.5, y - 2.2, x + 4.5, y + 2.2))
for p in pico_pins.values():
    circles.append((p[0], p[1], 0.8))

def free_point(x, y, r, extra_rects=()):
    if not inside(x, y, r + 0.8):
        return False
    for cx, cy, cr in circles:
        if math.hypot(x - cx, y - cy) < r + cr + 0.35:
            return False
    return True

def rect_hit(R, rs):
    return any(R[0] < q[2] and R[2] > q[0] and R[1] < q[3] and R[3] > q[1] for q in rs)

# ---------------------------------------------------------------- Pico-side pads (wires to TP2/TP3/TP6)
pico_rect = None
pc = [pico_xf(sx * 10.5, sy * 25.5) for sx in (-1, 1) for sy in (-1, 1)]
pico_rect = (min(p[0] for p in pc), min(p[1] for p in pc), max(p[0] for p in pc), max(p[1] for p in pc))
OUT['pico_rect'] = pico_rect
tpads = {}
for name, target in (('DM', tp['TP2_DM']), ('DP', tp['TP3_DP']), ('BOOT', tp['TP6_BOOT'])):
    best = None
    for gxx in np.arange(-150, -60, 0.25):
        for gyy in np.arange(0, 55, 0.25):
            if pico_rect[0] - 1.6 < gxx < pico_rect[2] + 1.6 and pico_rect[1] - 1.6 < gyy < pico_rect[3] + 1.6:
                continue
            if not free_point(gxx, gyy, 1.0):
                continue
            R = (gxx - 1.0, gyy - 1.0, gxx + 1.0, gyy + 1.0)
            if rect_hit(R, rects):
                continue
            d = math.hypot(gxx - target[0], gyy - target[1])
            if best is None or d < best[0]:
                best = (d, float(gxx), float(gyy))
    tpads[name] = best[1:]
    circles.append((best[1], best[2], 1.0))
    rects.append((best[1] - 1.0, best[2] - 1.0, best[1] + 1.0, best[2] + 1.0))
    print('pad', name, best)
OUT['tpads'] = tpads

# ---------------------------------------------------------------- diodes (DO-35, 7.62 mm, top side)
def diode_ok(cx, cy, horiz):
    hx, hy = (4.75, 1.15) if horiz else (1.15, 4.75)
    R = (cx - hx, cy - hy, cx + hx, cy + hy)
    if rect_hit(R, rects):
        return False
    pads = [(cx - 3.81, cy), (cx + 3.81, cy)] if horiz else [(cx, cy + 3.81), (cx, cy - 3.81)]
    for px, py in pads:
        if not free_point(px, py, 0.8):
            return False
        h = pico_height(px, py)
        if h is not None and h + 1.2 > PICO_GAP - 0.3:
            return False
    return True

diodes = []
for k in sorted(keys, key=lambda k: (-k['y'], k['x'])):
    x, y = k['x'], k['y']
    cands = []
    for dy in (9.5, -9.5, 10.5, -10.5, 8.6, -8.6, 12, -12):
        for dx in (0, -2, 2, -4, 4, -6, 6, -8, 8):
            cands.append((x + dx, y + dy, True))
    for dxs in (9.5, -9.5):
        for dy in (0, 2, -2, 4, -4):
            cands.append((x + dxs, y + dy, False))
    placed = None
    for cx, cy, hz in cands:
        if diode_ok(cx, cy, hz):
            placed = (cx, cy, hz); break
    if placed is None:
        print('NO DIODE SPOT', k); sys.exit(1)
    cx, cy, hz = placed
    # pad1 = cathode (K): choose the end nearer the switch's row side doesn't matter electrically
    k_pad = (cx - 3.81, cy) if hz else (cx, cy + 3.81)
    diodes.append(dict(row=k['row'], col=k['col'], c=(cx, cy), horiz=hz, k=k_pad))
    hx, hy = (4.75, 1.15) if hz else (1.15, 4.75)
    rects.append((cx - hx, cy - hy, cx + hx, cy + hy))
    pads = [(cx - 3.81, cy), (cx + 3.81, cy)] if hz else [(cx, cy + 3.81), (cx, cy - 3.81)]
    for px, py in pads:
        circles.append((px, py, 0.8))
OUT['diodes'] = diodes
json.dump(OUT, open('/tmp/q1/gen/layout.json', 'w'), indent=1)
print('keys', len(keys), 'diodes', len(diodes))
for r in range(6):
    print(r, ' '.join('%2d' % k['col'] for k in sorted([k for k in keys if k['row'] == r], key=lambda k: k['x'])))
