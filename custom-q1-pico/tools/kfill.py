"""Add GND stitching vias (optional), fill zones with/without islands and dump the copper to JSON.
Run with KiCad's python: kfill.py board.kicad_pcb polys.json [vias.json]"""
import json, sys
import pcbnew as P

b = P.LoadBoard(sys.argv[1])
FM, TM = P.FromMM, P.ToMM
if len(sys.argv) > 3:
    for x, y in json.load(open(sys.argv[3])):
        v = P.PCB_VIA(b)
        v.SetPosition(P.VECTOR2I(FM(x), FM(y))); v.SetWidth(FM(0.6)); v.SetDrill(FM(0.3))
        v.SetLayerPair(P.F_Cu, P.B_Cu); v.SetNet(b.FindNet('GND')); b.Add(v)
zones = [z for z in b.Zones() if z.GetNetname() == 'GND']


def chain(c):
    return [(TM(c.CPoint(k).x), TM(c.CPoint(k).y)) for k in range(c.PointCount())]


def dump(layer):
    out = []
    for z in zones:
        if not z.IsOnLayer(layer):
            continue
        ps = z.GetFilledPolysList(layer)
        for i in range(ps.OutlineCount()):
            out.append([chain(ps.Outline(i))] + [chain(ps.Hole(i, j)) for j in range(ps.HoleCount(i))])
    return out


res = {}
for mode in (1, 0):
    for z in zones:
        z.SetIslandRemovalMode(mode)
    P.ZONE_FILLER(b).Fill(b.Zones())
    res['m%d' % mode] = {'F': dump(P.F_Cu), 'B': dump(P.B_Cu)}
res['gnd_vias'] = [(TM(t.GetPosition().x), TM(t.GetPosition().y)) for t in b.GetTracks()
                   if t.GetClass() == 'PCB_VIA' and t.GetNetname() == 'GND']
res['gnd_pads'] = [(TM(p.GetPosition().x), TM(p.GetPosition().y)) for p in b.GetPads()
                   if p.GetNetname() == 'GND' and p.GetAttribute() == P.PAD_ATTRIB_PTH]
json.dump(res, open(sys.argv[2], 'w'))
P.SaveBoard(sys.argv[1], b)
print('filled; GND vias', len(res['gnd_vias']))
