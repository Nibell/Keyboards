"""Pick GND stitching via positions from kfill.py output (venv python with shapely).
stitch.py polys.json vias.json [lattice_mm]
Every pour island (copper that only exists when islands are kept) gets vias to the connected pour on the
other layer; a lattice of vias ties the two main pours together. Prints remaining island area."""
import json, sys
import numpy as np
import shapely
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union

R = json.load(open(sys.argv[1]))
LAT = float(sys.argv[3]) if len(sys.argv) > 3 else 0
VR = 0.3 + 0.05  # via radius + margin; via must sit fully inside copper on both layers
MIN_SP = 3.0


def mp(lst):
    return unary_union([Polygon(p[0], p[1:]).buffer(0) for p in lst]) if lst else Polygon()


F0, B0, F1, B1 = mp(R['m0']['F']), mp(R['m0']['B']), mp(R['m1']['F']), mp(R['m1']['B'])
placed = [tuple(v) for v in R['gnd_vias']]
new = []


def far(x, y):
    return all((x - a) ** 2 + (y - c) ** 2 >= MIN_SP ** 2 for a, c in placed + new)


def candidates(region, step=0.25):
    region = region.buffer(-VR)
    if region.is_empty:
        return []
    x0, y0, x1, y1 = region.bounds
    xs, ys = np.meshgrid(np.arange(x0, x1 + step, step), np.arange(y0, y1 + step, step))
    xs, ys = xs.ravel(), ys.ravel()
    m = shapely.contains_xy(region, xs, ys)
    pts = np.c_[xs[m], ys[m]]
    if len(pts) == 0:
        return []
    # prefer points deep inside the region
    c = region.centroid
    d = shapely.distance(region.boundary, shapely.points(pts))
    order = np.argsort(-d + 0.01 * np.hypot(pts[:, 0] - c.x, pts[:, 1] - c.y))
    return pts[order]


left = 0.0
# pieces of the kept pour that are only tied to a lone pad/via and not to the main GND copper
pcs = [(L, Polygon(p[0], p[1:]).buffer(0)) for L in 'FB' for p in R['m0'][L]]
par = list(range(len(pcs)))


def root(i):
    while par[i] != i:
        i = par[i]
    return i


for x, y in [tuple(v) for v in R['gnd_vias']] + [tuple(v) for v in R.get('gnd_pads', [])]:
    hit = [i for i, (L, g) in enumerate(pcs) if g.distance(Point(x, y)) < 0.9]
    for h in hit[1:]:
        par[root(h)] = root(hit[0])
main = root(max(range(len(pcs)), key=lambda i: pcs[i][1].area))
mainF = unary_union([g for i, (L, g) in enumerate(pcs) if L == 'F' and root(i) == main])
mainB = unary_union([g for i, (L, g) in enumerate(pcs) if L == 'B' and root(i) == main])
for i, (L, g) in enumerate(pcs):
    if root(i) == main:
        continue
    for x, y in candidates(g.intersection(mainB if L == 'F' else mainF)):
        if far(x, y):
            new.append((round(float(x), 3), round(float(y), 3))); break
    else:
        left += g.area
        print('isolated GND piece', L, [round(v, 1) for v in g.bounds])
for isl_all, conn_self, conn_other in ((F1, F0, B0), (B1, B0, F0)):
    isl = isl_all.difference(conn_self.buffer(0.01))
    geoms = getattr(isl, 'geoms', [isl])
    for g in geoms:
        if g.is_empty or g.area < 1.0:
            continue
        want = max(1, int(g.area / 80) + 1)
        got = 0
        for x, y in candidates(g.intersection(conn_other)):
            if got >= want:
                break
            if far(x, y):
                new.append((round(float(x), 3), round(float(y), 3))); got += 1
        if got == 0:
            left += g.area
if LAT:
    both = F0.intersection(B0).buffer(-VR)
    x0, y0, x1, y1 = both.bounds
    for y in np.arange(y0 + LAT / 2, y1, LAT):
        for x in np.arange(x0 + LAT / 2, x1, LAT):
            for dx, dy in [(0, 0)] + [(a * s, b * s) for s in (0.5, 1, 1.5, 2, 2.5) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))]:
                if both.contains(Point(x + dx, y + dy)) and far(x + dx, y + dy):
                    new.append((round(float(x + dx), 3), round(float(y + dy), 3)))
                    break
json.dump(new, open(sys.argv[2], 'w'))
isl_area = F1.difference(F0.buffer(0.01)).area + B1.difference(B0.buffer(0.01)).area
print('new vias', len(new), 'island area mm2', round(isl_area, 1), 'unfixable', round(left, 1))
