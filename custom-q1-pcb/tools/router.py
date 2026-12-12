"""Grid router for the Q1 Pico PCB: rows on F.Cu (horizontal), columns on B.Cu (vertical), 45-degree bends.

Usage: router.py board.json tracks.json
board.json comes from export.py (pads, outline in KiCad mm, y down).
"""
import json, math, heapq, sys, re
import numpy as np
import shapely
from shapely.geometry import Polygon

D = json.load(open(sys.argv[1]))
S = 0.5
TW, CLR, VIA_D = 0.25, 0.2, 0.6
M = 0.04  # safety margin
T_BAND = TW / 2 + CLR + TW / 2 + M          # other tracks keep this far from a track centreline
PAD_BAND = TW / 2 + CLR + M                 # track centreline from pad edge
HOLE_BAND = TW / 2 + 0.25 + M               # track centreline from NPTH edge
VIA_BAND = VIA_D / 2 + CLR + TW / 2 + M
EDGE = 0.3 + TW / 2 + 0.1

poly = Polygon(D['outline'])
minx, miny, maxx, maxy = poly.bounds
X0, Y0 = math.floor(minx) - 1, math.floor(miny) - 1
W = int((maxx + 1 - X0) / S) + 1
H = int((maxy + 1 - Y0) / S) + 1
GX = X0 + np.arange(W) * S
GY = Y0 + np.arange(H) * S
XX, YY = np.meshgrid(GX, GY)

nets = sorted({p['net'] for p in D['pads'] if p['net']})
NID = {n: i + 1 for i, n in enumerate(nets)}
NAME = {v: k for k, v in NID.items()}

blk = np.zeros((2, H, W), np.int32)       # 0 free, >0 owned by net, -1 blocked
viaok = np.ones((H, W), bool)             # vias not inside/near pads


def put(layers, sl, mask, nid):
    for l in layers:
        cur = blk[l][sl]
        new = np.where(~mask, cur, np.where((cur == 0) | (cur == nid), nid, -1))
        if nid == -1:
            new = np.where(mask, -1, cur)
        blk[l][sl] = new


def window(x0, y0, x1, y1, pad=1.5):
    i0 = max(0, int((x0 - pad - X0) / S)); i1 = min(W, int((x1 + pad - X0) / S) + 2)
    j0 = max(0, int((y0 - pad - Y0) / S)); j1 = min(H, int((y1 + pad - Y0) / S) + 2)
    return (slice(j0, j1), slice(i0, i1))


def pad_dist(p, sl):
    x, y = XX[sl], YY[sl]
    if p['shape'] == 'circle':
        return np.hypot(x - p['x'], y - p['y']) - p['r']
    dx = np.maximum(np.maximum(p['bx0'] - x, 0), x - p['bx1'])
    dy = np.maximum(np.maximum(p['by0'] - y, 0), y - p['by1'])
    inside = (dx == 0) & (dy == 0)
    d = np.hypot(dx, dy)
    # negative depth inside the rectangle
    depth = -np.minimum(np.minimum(x - p['bx0'], p['bx1'] - x), np.minimum(y - p['by0'], p['by1'] - y))
    return np.where(inside, depth, d)


# ---------------------------------------------------------------- static obstacles
inner = poly.buffer(-EDGE)
ok = shapely.contains_xy(inner, XX, YY)
blk[0][~ok] = -1; blk[1][~ok] = -1
viaok &= shapely.contains_xy(poly.buffer(-(0.3 + VIA_D / 2 + 0.1)), XX, YY)

pad_cells = {}   # pad index -> list of (iy, ix) interior cells
for i, p in enumerate(D['pads']):
    if p['npth']:
        sl = window(p['x'] - p['drill'] / 2, p['y'] - p['drill'] / 2, p['x'] + p['drill'] / 2, p['y'] + p['drill'] / 2)
        d = np.hypot(XX[sl] - p['x'], YY[sl] - p['y']) - p['drill'] / 2
        put((0, 1), sl, d < HOLE_BAND, -1)
        viaok[sl] &= ~(d < VIA_D / 2 + 0.25 + 0.1)
        continue
    sl = window(p['bx0'], p['by0'], p['bx1'], p['by1'])
    d = pad_dist(p, sl)
    nid = NID.get(p['net'], -1)
    put((0, 1), sl, d < PAD_BAND, nid)
    viaok[sl] &= ~(d < VIA_D / 2 + CLR + 0.15)
    inn = np.argwhere(d < -0.12)
    if len(inn) == 0:
        inn = np.argwhere(d == d.min())
    pad_cells[i] = [(int(a + sl[0].start), int(b + sl[1].start)) for a, b in inn]

BLK0, VIAOK0 = blk.copy(), viaok.copy()

# ---------------------------------------------------------------- A*
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
BEND = {0: 0.0, 1: 0.35, 2: 2.5, 3: 9.0, 4: 1e9}
CLASS = {
    #        layer:  (horiz, vert, diag)
    'row':   {0: (1.0, 1.8, 2.1), 1: (2.6, 2.6, 3.0)},
    'col':   {0: (2.6, 2.6, 3.0), 1: (1.5, 1.0, 1.9)},
    'stub':  {0: (1.0, 1.0, 1.05), 1: (1.15, 1.15, 1.2)},
    'other': {0: (1.2, 1.2, 1.3), 1: (1.0, 1.0, 1.1)},
}
VIA_COST = 14.0


def free(l, iy, ix, nid):
    v = blk[l, iy, ix]
    return v == 0 or v == nid


def via_free(iy, ix, nid):
    if not viaok[iy, ix]:
        return False
    for l in (0, 1):
        sub = blk[l, max(0, iy - 1):iy + 2, max(0, ix - 1):ix + 2]
        if not np.all((sub == 0) | (sub == nid)):
            return False
    return True


def astar(nid, srcs, tree, goal, cls, limit=6000000):
    cm = CLASS[cls]
    gx, gy = goal
    h = lambda iy, ix: math.hypot(GX[ix] - gx, GY[iy] - gy) / S * 1.15
    openq = []; g = {}; par = {}
    for (l, iy, ix) in srcs:
        s = (l, iy, ix, 8)
        g[s] = 0.0; par[s] = None
        heapq.heappush(openq, (h(iy, ix), 0.0, s))
    n = 0
    while openq:
        f, gc, s = heapq.heappop(openq)
        if gc > g.get(s, 1e18):
            continue
        l, iy, ix, d = s
        if tree[l, iy, ix]:
            path = []
            while s is not None:
                path.append(s); s = par[s]
            return path[::-1]
        n += 1
        if n > limit:
            return None
        for k, (dx, dy) in enumerate(DIRS):
            jx, jy = ix + dx, iy + dy
            if not (0 <= jx < W and 0 <= jy < H) or not free(l, jy, jx, nid):
                continue
            if dx and dy and not (free(l, iy, jx, nid) and free(l, jy, ix, nid)):
                continue
            mult = cm[l][2] if (dx and dy) else (cm[l][0] if dy == 0 else cm[l][1])
            step = (1.4142 if dx and dy else 1.0) * mult
            if d != 8:
                diff = abs(k - d); diff = min(diff, 8 - diff)
                step += BEND[diff]
            ns = (l, jy, jx, k)
            ng = gc + step
            if ng < g.get(ns, 1e18):
                g[ns] = ng; par[ns] = s
                heapq.heappush(openq, (ng + h(jy, jx), ng, ns))
        ol = 1 - l
        if free(ol, iy, ix, nid) and via_free(iy, ix, nid):
            ns = (ol, iy, ix, 8)
            ng = gc + VIA_COST
            if ng < g.get(ns, 1e18):
                g[ns] = ng; par[ns] = s
                heapq.heappush(openq, (ng + h(iy, ix), ng, ns))
    return None


def seg_mask(sl, ax, ay, bx, by):
    x, y = XX[sl], YY[sl]
    vx, vy = bx - ax, by - ay
    L2 = vx * vx + vy * vy
    t = np.clip(((x - ax) * vx + (y - ay) * vy) / L2, 0, 1) if L2 > 0 else 0
    return np.hypot(x - (ax + t * vx), y - (ay + t * vy))


tracks, vias = [], []


def commit(nid, pts):
    """pts: list of (layer, x, y) polyline with layer changes = vias."""
    for (l1, x1, y1), (l2, x2, y2) in zip(pts, pts[1:]):
        if l1 != l2:
            vias.append((x1, y1, NAME[nid]))
            sl = window(x1, y1, x1, y1)
            d = np.hypot(XX[sl] - x1, YY[sl] - y1)
            put((0, 1), sl, d < VIA_BAND, nid)
            viaok[sl] &= ~(d < VIA_D + 0.25)
            viaok[sl] |= False
            continue
        if (x1, y1) == (x2, y2):
            continue
        tracks.append((l1, NAME[nid], x1, y1, x2, y2))
        sl = window(min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))
        put((l1,), sl, seg_mask(sl, x1, y1, x2, y2) < T_BAND, nid)


def simplify(path):
    """Grid states -> polyline points (layer, x, y), merging collinear steps."""
    pts = [(path[0][0], GX[path[0][2]], GY[path[0][1]])]
    prev_dir = None
    for a, b in zip(path, path[1:]):
        if a[0] != b[0]:
            pts.append((b[0], GX[b[2]], GY[b[1]]))
            prev_dir = None
            continue
        dirn = (b[2] - a[2], b[1] - a[1])
        p = (b[0], GX[b[2]], GY[b[1]])
        if dirn == prev_dir and pts[-1][0] == b[0] and len(pts) >= 2 and pts[-2][0] == b[0]:
            pts[-1] = p
        else:
            pts.append(p)
        prev_dir = dirn
    return pts


# ---------------------------------------------------------------- nets / order
pads_by_net = {}
for i, p in enumerate(D['pads']):
    if p['net'] and not p['npth']:
        pads_by_net.setdefault(p['net'], []).append(i)


def cls_of(n):
    if n.startswith('ROW'): return 'row'
    if n.startswith('COL'): return 'col'
    if n.startswith('D_'): return 'stub'
    return 'other'


order = sorted([n for n in pads_by_net if n.startswith('D_')]) + \
        ['ROW%d' % i for i in range(6)] + ['COL%d' % i for i in range(14, -1, -1)] + \
        ['ENC_A', 'ENC_B', 'MACWIN', 'DP', 'DM', '+3V3', 'VBUS', 'RUN', 'BOOT', 'GND']
import os
base_order = order
first = [x for x in os.environ.get('FIRST', '').split(',') if x]
for attempt in range(6):
    order = [n for n in base_order if n.startswith('D_')] + first + \
            [n for n in base_order if not n.startswith('D_') and n not in first]
    blk[...] = BLK0; viaok[...] = VIAOK0
    tracks.clear(); vias.clear()
    failed = []
    for n in order:
        nid = NID[n]; cls = cls_of(n)
        idx = pads_by_net[n]
        if n == 'GND':  # GND is poured; only J1's pins (boxed in by USB/VBUS) get a track
            idx = [i for i in idx if D['pads'][i]['ref'] == 'J1']
        # merge pads of the same footprint pin group (e.g. J1 VBUS twice is fine - separate terminals)
        start = next((i for i in idx if D['pads'][i]['ref'] == 'U1'), idx[0])
        tree = np.zeros((2, H, W), bool)
        for (iy, ix) in pad_cells[start]:
            tree[:, iy, ix] = True
        tree_pts = [(D['pads'][start]['x'], D['pads'][start]['y'])]
        todo = [i for i in idx if i != start]
        while todo:
            # nearest terminal to the current tree (Prim)
            def dist(i):
                p = D['pads'][i]
                return min(math.hypot(p['x'] - a, p['y'] - b) for a, b in tree_pts)
            todo.sort(key=dist)
            i = todo.pop(0)
            p = D['pads'][i]
            if tree[0, pad_cells[i][0][0], pad_cells[i][0][1]]:
                continue
            goal = min(tree_pts, key=lambda q: math.hypot(p['x'] - q[0], p['y'] - q[1]))
            srcs = [(l, iy, ix) for (iy, ix) in pad_cells[i] for l in (0, 1)]
            path = astar(nid, srcs, tree, goal, cls)
            if path is None:
                failed.append((n, p['ref'], p['num'])); print('FAIL', n, p['ref'], p['num'], flush=True)
                continue
            pts = [(path[0][0], p['x'], p['y'])] + simplify(path)
            end = path[-1]
            for j in idx:
                if (end[1], end[2]) in pad_cells[j] and j != i:
                    q = D['pads'][j]; pts.append((end[0], q['x'], q['y'])); break
            commit(nid, pts)
            for s in path:
                tree[s[0], s[1], s[2]] = True
            for (iy, ix) in pad_cells[i]:
                tree[:, iy, ix] = True
            tree_pts += [(GX[s[2]], GY[s[1]]) for s in path[::6]] + [(p['x'], p['y'])]
        print('routed', n, flush=True)
    if not failed:
        break
    nf = list(dict.fromkeys(f[0] for f in failed))
    print('attempt', attempt, 'failed', nf, '- retrying with these first', flush=True)
    first = nf + [x for x in first if x not in nf]

json.dump(dict(tracks=tracks, vias=vias, failed=failed, grid=[X0, Y0, S, W, H]), open(sys.argv[2], 'w'))
np.save(sys.argv[2] + '.blk.npy', blk)
np.save(sys.argv[2] + '.viaok.npy', viaok)
print('tracks', len(tracks), 'vias', len(vias), 'failed', failed)
