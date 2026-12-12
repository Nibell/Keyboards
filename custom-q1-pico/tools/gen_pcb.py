"""Generate custom-q1-pico.kicad_pcb from layout.json. Run with KiCad's bundled python."""
import json, math, os, sys
import pcbnew as P

LIB = P.__file__.split('/Frameworks/')[0] + '/SharedSupport/footprints/'  # macOS KiCad.app
if not os.path.isdir(LIB):
    LIB = os.environ.get('KICAD10_FOOTPRINT_DIR', '/usr/share/kicad/footprints') + '/'
# shared keyboard libraries of the Keyboards repo (../../extra)
EXTRA = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'extra')
EXTRA_LIBS = ('MX', 'Components', 'MCU')
EXTRA_3D = '${KIPRJMOD}/../extra/3dmodels/'
L = json.load(open(sys.argv[1]))
OUTFILE = sys.argv[2]
OX, OY = 200.0, 100.0


def K(x, y):
    return P.VECTOR2I(P.FromMM(x + OX), P.FromMM(OY - y))


def mm(v):
    return (P.ToMM(v.x) - OX, OY - P.ToMM(v.y))


b = P.CreateEmptyBoard()
b.SetCopperLayerCount(2)
ds = b.GetDesignSettings()
ds.SetCopperLayerCount(2)
ds.m_TrackMinWidth = P.FromMM(0.2)
ds.m_MinClearance = P.FromMM(0.2)
ds.m_ViasMinSize = P.FromMM(0.6)
ds.m_MinThroughDrill = P.FromMM(0.3)
ds.m_CopperEdgeClearance = P.FromMM(0.3)
nc = ds.m_NetSettings.GetDefaultNetclass()
nc.SetTrackWidth(P.FromMM(0.25))
nc.SetClearance(P.FromMM(0.2))
nc.SetViaDiameter(P.FromMM(0.6))
nc.SetViaDrill(P.FromMM(0.3))

nets = {}


def net(name):
    if name not in nets:
        n = P.NETINFO_ITEM(b, name)
        b.Add(n)
        nets[name] = n
    return nets[name]


# ------------------------------------------------------------------ outline
def edge_line(a, c, layer=P.Edge_Cuts):
    s = P.PCB_SHAPE(b)
    s.SetShape(P.SHAPE_T_SEGMENT)
    s.SetStart(K(*a)); s.SetEnd(K(*c))
    s.SetLayer(layer); s.SetWidth(P.FromMM(0.1))
    b.Add(s)


for sg in L['outline']:
    if sg['t'] == 'L':
        edge_line(sg['a'], sg['b'])
    else:
        s = P.PCB_SHAPE(b)
        s.SetShape(P.SHAPE_T_ARC)
        s.SetArcGeometry(K(*sg['a']), K(*sg['m']), K(*sg['b']))
        s.SetLayer(P.Edge_Cuts); s.SetWidth(P.FromMM(0.1))
        b.Add(s)
# keep tracks >= 0.3 mm (+ half width) from the outline: Freerouting ignores the board edge clearance rule
for sg in L['outline']:
    if sg['t'] != 'L':
        continue
    (ax, ay), (bx, by) = sg['a'], sg['b']
    ln = math.hypot(bx - ax, by - ay)
    if ln < 0.01:
        continue
    nx, ny = -(by - ay) / ln * 0.45, (bx - ax) / ln * 0.45
    kz = P.ZONE(b)
    kz.SetIsRuleArea(True)
    kz.SetDoNotAllowTracks(True); kz.SetDoNotAllowVias(True); kz.SetDoNotAllowPads(False)
    kz.SetDoNotAllowZoneFills(False); kz.SetDoNotAllowFootprints(False)
    kz.SetLayerSet(P.LSET.AllCuMask())
    ko = kz.Outline(); ko.NewOutline()
    for x, y in ((ax + nx, ay + ny), (bx + nx, by + ny), (bx - nx, by - ny), (ax - nx, ay - ny)):
        ko.Append(K(x, y))
    b.Add(kz)

# ------------------------------------------------------------------ footprint helpers
def load(lib, name):
    path = os.path.join(EXTRA, 'footprints', lib + '.pretty') if lib in EXTRA_LIBS else LIB + lib + '.pretty'
    fp = P.FootprintLoad(path, name)
    assert fp is not None, name
    fp.SetFPID(P.LIB_ID(lib, name))
    return fp


def place(lib, name, ref, x, y, rot=0.0, back=False, value=None):
    fp = load(lib, name)
    b.Add(fp)
    fp.SetReference(ref)
    if value:
        fp.SetValue(value)
    fp.SetPosition(K(x, y))
    if back:
        fp.Flip(fp.GetPosition(), P.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetOrientationDegrees(rot)
    return fp


def pad(fp, num):
    ps = [p for p in fp.Pads() if p.GetNumber() == num]
    assert ps, (fp.GetReference(), num)
    return ps


def setnet(fp, num, name):
    for p in pad(fp, num):
        p.SetNet(net(name))


def npth(ref, x, y, d):
    fp = place('MountingHole', 'MountingHole_2.2mm_M2', ref, x, y, value='NPTH %.2f' % d)
    for p in fp.Pads():
        p.SetDrillSize(P.VECTOR2I(P.FromMM(d), P.FromMM(d)))
        p.SetSize(P.F_Cu, P.VECTOR2I(P.FromMM(d), P.FromMM(d)))
    for g in fp.GraphicalItems():
        g.SetLayer(P.F_Fab)
    fp.Reference().SetVisible(False)
    fp.Value().SetVisible(False)
    fp.SetBoardOnly(True)
    fp.SetExcludedFromBOM(True)
    return fp


def close(a, c, tol=0.02):
    return abs(a[0] - c[0]) < tol and abs(a[1] - c[1]) < tol


# ------------------------------------------------------------------ switches + diodes
GP_COL = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
GP_ROW = [15, 16, 17, 18, 19, 20]
GP_PIN = {0: 1, 1: 2, 2: 4, 3: 5, 4: 6, 5: 7, 6: 9, 7: 10, 8: 11, 9: 12, 10: 14, 11: 15, 12: 16, 13: 17,
          14: 19, 15: 20, 16: 21, 17: 22, 18: 24, 19: 25, 20: 26, 21: 27, 22: 29, 26: 31, 27: 32, 28: 34}

keys = L['keys']
dmap = {(d['row'], d['col']): d for d in L['diodes']}
swn = 0
for k in sorted(keys, key=lambda k: (k['row'], k['col'])):
    r, c = k['row'], k['col']
    an = 'D_R%dC%d' % (r, c)
    if k['t'] == 'E':
        enc = None  # placed below
        enc_an = an
        enc_col = c
    else:
        swn += 1
        fp = place('MX', 'MX_PCB_1.00u', 'SW%d' % swn, k['x'], k['y'], value='MX')
        assert close(mm(pad(fp, '2')[0].GetPosition()), (k['x'] + 2.54, k['y'] + 5.08))
        setnet(fp, '2', 'COL%d' % c)
        setnet(fp, '1', an)
        fp.Reference().SetVisible(False)
    d = dmap[(r, c)]
    dn = 'D%d' % (len([1 for f in b.GetFootprints() if f.GetReference().startswith('D') and f.GetReference()[1:].isdigit()]) + 1)
    fp = place('Components', 'Diode_DO-35', dn, d['k'][0], d['k'][1],
               rot=0 if d['horiz'] else 270, value='1N4148')
    p2 = mm(pad(fp, '2')[0].GetPosition())
    exp2 = (d['k'][0] + 7.62, d['k'][1]) if d['horiz'] else (d['k'][0], d['k'][1] - 7.62)
    assert close(p2, exp2), (dn, p2, exp2)
    setnet(fp, '1', 'ROW%d' % r)
    setnet(fp, '2', an)
    fp.Reference().SetVisible(False)

# ------------------------------------------------------------------ encoder (stock EC11, ABC toward the back)
ex, ey = L['enc']
fp = place('Rotary_Encoder', 'RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm', 'ENC1', 0, 0,
           value='EC11 (stock Q1 knob encoder)')
for rot in (0, 90, 180, 270):
    fp.SetOrientationDegrees(rot)
    mp = [mm(p.GetPosition()) for p in pad(fp, 'MP')]
    sh = ((mp[0][0] + mp[1][0]) / 2, (mp[0][1] + mp[1][1]) / 2)
    pc = mm(pad(fp, 'C')[0].GetPosition())
    if close((pc[0] - sh[0], pc[1] - sh[1]), (0, 7.5), 0.05):
        fp.SetPosition(K(ex - sh[0], ey - sh[1]))
        break
else:
    raise SystemExit('encoder orientation not found')
setnet(fp, 'A', 'ENC_A'); setnet(fp, 'B', 'ENC_B'); setnet(fp, 'C', 'GND')
setnet(fp, 'S1', 'COL%d' % enc_col); setnet(fp, 'S2', enc_an)
setnet(fp, 'MP', 'GND')

# ------------------------------------------------------------------ Pico (bottom, face down)
pc = L['pico']
fp = place('MCU', 'Raspberry_Pi_Pico_Flipped', 'U1', 0, 0, back=True,
           value='Raspberry Pi Pico (under PCB, chip side up, 3.0 mm header gap)')
# through-hole only: the castellation (SMD) pads of the flipped footprint sit on top of the opposite pin's hole
# (pad 1 on pad 40, ...) and would short them; the Pico is soldered through the header holes.
# The SWD holes (41-43) would land on SW20's pins, so they go too (SWD is not needed with the UF2 bootloader).
for p in list(fp.Pads()):
    if p.GetAttribute() == P.PAD_ATTRIB_SMD or p.GetNumber() in ('41', '42', '43'):
        fp.Remove(p)
# its pin names / outline would end up on the front silk under the switches; finish.py adds pin names on the back
for g in list(fp.GraphicalItems()):
    if g.GetLayer() == P.F_SilkS or (isinstance(g, P.PCB_TEXT) and g.GetLayer() == P.B_SilkS):
        fp.Remove(g)
for rot in (0, 90, 180, 270):
    fp.SetOrientationDegrees(rot)
    p1 = mm(pad(fp, '1')[0].GetPosition()); p40 = mm(pad(fp, '40')[0].GetPosition()); p20 = mm(pad(fp, '20')[0].GetPosition())
    want40 = (pc['pin40'][0] - pc['pin1'][0], pc['pin40'][1] - pc['pin1'][1])
    want20 = (pc['pin20'][0] - pc['pin1'][0], pc['pin20'][1] - pc['pin1'][1])
    if close((p40[0] - p1[0], p40[1] - p1[1]), want40, 0.05) and close((p20[0] - p1[0], p20[1] - p1[1]), want20, 0.05):
        fp.SetPosition(K(pc['pin1'][0] - p1[0], pc['pin1'][1] - p1[1]))
        break
else:
    raise SystemExit('pico orientation not found')
assert close(mm(pad(fp, '1')[0].GetPosition()), tuple(pc['pin1']), 0.02)
for g in range(len(GP_COL)):
    setnet(fp, str(GP_PIN[GP_COL[g]]), 'COL%d' % g)
for r in range(6):
    setnet(fp, str(GP_PIN[GP_ROW[r]]), 'ROW%d' % r)
setnet(fp, str(GP_PIN[21]), 'ENC_A'); setnet(fp, str(GP_PIN[22]), 'ENC_B')
setnet(fp, str(GP_PIN[26]), 'MACWIN')
for g in ('3', '8', '13', '18', '23', '28', '33', '38'):
    setnet(fp, g, 'GND')
setnet(fp, '30', 'RUN'); setnet(fp, '36', '+3V3'); setnet(fp, '40', 'VBUS')
PICO = fp

# ------------------------------------------------------------------ cable holes from stock daughterboard
J1_NETS = {1: 'VBUS', 2: 'GND', 3: 'DP', 4: 'DM', 5: 'MACWIN', 6: '+3V3', 7: 'GND', 8: 'VBUS'}
J1_LBL = {1: 'VBUS', 2: 'GND', 3: 'D+', 4: 'D-', 5: 'M/W', 6: '3V3', 7: 'GND', 8: 'VBUS'}
o = L['j1']['origin']
fp = place('Connector_PinHeader_2.54mm', 'PinHeader_2x04_P2.54mm_Vertical', 'J1', o[0], o[1],
           value='Wires from stock USB-C/MacWin board')
fp.Models().clear()  # bare wires, no header
for n in range(1, 9):
    assert close(mm(pad(fp, str(n))[0].GetPosition()), tuple(L['j1']['pins'][str(n)])), n
    setnet(fp, str(n), J1_NETS[n])

# ------------------------------------------------------------------ wire pads for Pico test points
for ref, name, nn in (('TP1', 'DP', 'DP'), ('TP2', 'DM', 'DM'), ('TP3', 'BOOT', 'BOOT')):
    x, y = L['tpads'][name]
    fp = place('TestPoint', 'TestPoint_THTPad_D2.0mm_Drill1.0mm', ref, x, y, value='wire to Pico ' +
               {'DP': 'TP3 (D+)', 'DM': 'TP2 (D-)', 'BOOT': 'TP6 (BOOTSEL)'}[name])
    setnet(fp, '1', nn)

# ------------------------------------------------------------------ RESET / BOOT tact switches under the spacebar
for ref, key, nn in (('SW83', 'SW_RST', 'RUN'), ('SW84', 'SW_BOOT', 'BOOT')):
    x, y = L['tact'][key]
    fp = place('Button_Switch_THT', 'SW_PUSH_1P1T_6x3.5mm_H4.3_APEM_MJTP1243', ref, x - 3.25, y,
               value='RESET' if 'RST' in key else 'BOOT')
    setnet(fp, '1', nn); setnet(fp, '2', 'GND')

# ------------------------------------------------------------------ mechanical holes
for i, (x, y) in enumerate(L['mount']):
    npth('H%d' % (i + 1), x, y, 2.3)
for i, (x, y, d) in enumerate(L['stabs']):
    npth('ST%d' % (i + 1), x, y, d)

# ------------------------------------------------------------------ silkscreen
def text(t, x, y, layer=P.F_SilkS, size=1.0, rot=0):
    tx = P.PCB_TEXT(b)
    tx.SetText(t); tx.SetPosition(K(x, y)); tx.SetLayer(layer)
    tx.SetTextSize(P.VECTOR2I(P.FromMM(size), P.FromMM(size)))
    tx.SetTextThickness(P.FromMM(size * 0.15))
    tx.SetTextAngleDegrees(rot)
    if layer in (P.B_SilkS,):
        tx.SetMirrored(True)
    b.Add(tx)


for n in range(1, 9):
    x, y = L['j1']['pins'][str(n)]
    dx = -2.6 if n % 2 else 2.6
    for lay in (P.F_SilkS, P.B_SilkS):
        text(J1_LBL[n], x + (dx if lay == P.F_SilkS else -dx) * 0 + dx, y, lay, 0.8)
for name, lbl in (('DP', 'D+'), ('DM', 'D-'), ('BOOT', 'BOOT')):
    x, y = L['tpads'][name]
    text(lbl, x, y + 1.9, P.B_SilkS, 0.8)
    text(lbl, x, y + 1.9, P.F_SilkS, 0.8)
text('Q1 V2 ISO  Pico THT  v1.0', -60, 58.5, P.B_SilkS, 1.5)
text('RESET', L['tact']['SW_RST'][0], L['tact']['SW_RST'][1] - 3.2, P.F_SilkS, 0.9)
text('BOOT', L['tact']['SW_BOOT'][0], L['tact']['SW_BOOT'][1] - 3.2, P.F_SilkS, 0.9)
pr = L['pico_rect']
text('PICO UNDER PCB, CHIP SIDE UP, 3.0 mm GAP', (pr[0] + pr[2]) / 2, pr[1] - 1.2, P.B_SilkS, 0.9)

P.SaveBoard(OUTFILE, b)
# resolve the extra 3D models relative to the project (no global ${EXTRA} path needed)
t = open(OUTFILE).read().replace('${EXTRA}/3dmodels/', EXTRA_3D)
open(OUTFILE, 'w').write(t)
print('footprints', len(b.GetFootprints()), 'nets', len(nets))
