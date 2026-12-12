"""Apply router output + silkscreen to the board (stitching: kfill.py + stitch.py). Run with KiCad's python.

Usage: finish.py in.kicad_pcb tracks.json out.kicad_pcb
"""
import json, math, re, sys, os
import pcbnew as P

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[3]
src = open(sys.argv[1]).read()
src = re.sub(r'\n\t\(gr_text "Q1 V2 ISO.*?\n\t\)', '', src, flags=re.S)
open(OUT, 'w').write(src)
b = P.LoadBoard(OUT)
R = json.load(open(sys.argv[2]))
FM, TM = P.FromMM, P.ToMM
V = lambda x, y: P.VECTOR2I(FM(x), FM(y))
LAY = {0: P.F_Cu, 1: P.B_Cu}

# ---------------------------------------------------------------- tracks
for t in list(b.GetTracks()):
    b.Delete(t)
for l, n, x1, y1, x2, y2 in R['tracks']:
    s = P.PCB_TRACK(b)
    s.SetStart(V(x1, y1)); s.SetEnd(V(x2, y2)); s.SetWidth(FM(0.25))
    s.SetLayer(LAY[l]); s.SetNet(b.FindNet(n)); b.Add(s)


def via(x, y, net):
    v = P.PCB_VIA(b)
    v.SetPosition(V(x, y)); v.SetWidth(FM(0.6)); v.SetDrill(FM(0.3))
    v.SetLayerPair(P.F_Cu, P.B_Cu); v.SetNet(b.FindNet(net)); b.Add(v)


for x, y, n in R['vias']:
    via(x, y, n)

# J1 GND pins are boxed in by the USB/VBUS tracks (pin 7 is routed to pin 2): tie pin 2 to the pours
for (x1, y1), (x2, y2) in (((71.7, 48.49), (71.7, 45.5)),):
    s = P.PCB_TRACK(b)
    s.SetStart(V(x1, y1)); s.SetEnd(V(x2, y2)); s.SetWidth(FM(0.25))
    s.SetLayer(P.B_Cu); s.SetNet(b.FindNet('GND')); b.Add(s)
    via(x2, y2, 'GND')

# ---------------------------------------------------------------- silkscreen


def text(t, x, y, layer, size=1.0, bold=False, just=None):
    tx = P.PCB_TEXT(b)
    tx.SetText(t); tx.SetPosition(V(x, y)); tx.SetLayer(layer)
    tx.SetTextSize(V(size, size)); tx.SetTextThickness(FM(size * (0.2 if bold else 0.15)))
    if layer == P.B_SilkS:
        tx.SetMirrored(True)
    if just is not None:
        tx.SetHorizJustify(just)
    b.Add(tx)
    return tx


# key legends (front, inside the switch outline, below the stem)
import importlib.util
spec = importlib.util.spec_from_file_location('gf', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_firmware.py'))
gf = importlib.util.module_from_spec(spec); spec.loader.exec_module(gf)
LBL = {(r, c): l for r, c, x, y, w, h, l in gf.K}
LBL.update({(5, 1): 'Win', (5, 3): 'Alt', (4, 13): 'Up', (5, 12): 'Left', (5, 13): 'Down', (5, 14): 'Right'})
for f in b.GetFootprints():
    if not f.GetFPIDAsString().endswith('MX_PCB_1.00u'):
        continue
    m = [m for m in (re.match(r'D_R(\d+)C(\d+)', p.GetNetname()) for p in f.Pads()) if m][0]
    r, c = int(m.group(1)), int(m.group(2))
    ch = [p for p in f.Pads() if TM(p.GetDrillSize().x) > 3.5][0].GetPosition()
    text(LBL[(r, c)], TM(ch.x), TM(ch.y) + 5.6, P.F_SilkS, 1.0)
for f in b.GetFootprints():
    if f.GetReference() == 'ENC1':
        f.Value().SetVisible(False)
    if f.GetReference().startswith('TP'):
        f.Reference().SetVisible(False)

# Pico pin labels on the back, inside the module outline (like the micropad4x4 board)
PIN = {1: 'GP0', 2: 'GP1', 3: 'GND', 4: 'GP2', 5: 'GP3', 6: 'GP4', 7: 'GP5', 8: 'GND', 9: 'GP6', 10: 'GP7',
       11: 'GP8', 12: 'GP9', 13: 'GND', 14: 'GP10', 15: 'GP11', 16: 'GP12', 17: 'GP13', 18: 'GND', 19: 'GP14',
       20: 'GP15', 21: 'GP16', 22: 'GP17', 23: 'GND', 24: 'GP18', 25: 'GP19', 26: 'GP20', 27: 'GP21', 28: 'GND',
       29: 'GP22', 30: 'RUN', 31: 'GP26', 32: 'GP27', 33: 'GND', 34: 'GP28', 35: 'VREF', 36: '3V3', 37: '3V3E',
       38: 'GND', 39: 'VSYS', 40: 'VBUS'}
U1 = [f for f in b.GetFootprints() if f.GetReference() == 'U1'][0]
ys = sorted({TM(p.GetPosition().y) for p in U1.Pads()})
ymid = (ys[0] + ys[-1]) / 2
for p in U1.Pads():
    if not p.GetNumber().isdigit() or int(p.GetNumber()) > 40:  # 41-43 = SWD holes
        continue
    n = int(p.GetNumber()); x, y = TM(p.GetPosition().x), TM(p.GetPosition().y)
    t = text(PIN[n], x, y + (2.6 if y < ymid else -2.6), P.B_SilkS, 0.8)
    t.SetTextAngleDegrees(90)

# OSHW logo + credits on the back
logo = P.FootprintLoad(os.path.expanduser('~/Applications/KiCad.app/Contents/SharedSupport/footprints/Symbol.pretty'),
                       'OSHW-Logo2_14.6x12mm_SilkScreen')
logo.SetReference('LOGO1'); logo.Reference().SetVisible(False); logo.Value().SetVisible(False)
logo.SetBoardOnly(True); logo.SetExcludedFromBOM(True)
b.Add(logo)
logo.SetPosition(V(132, 141))
logo.Flip(logo.GetPosition(), P.FLIP_DIRECTION_LEFT_RIGHT)
text('Open Source\nHardware\nMIT License', 187, 139, P.B_SilkS, 1.2, bold=True)
text('JLCJLCJLCJLC', 187, 145.5, P.B_SilkS, 0.8)
text('Nibell  -  Q1 V2 ISO  Pico THT  v1.0  2026\ngithub.com/Nibell/Keyboards', 158.5, 157, P.B_SilkS, 1.0)

for z in b.Zones():
    z.SetIslandRemovalMode(0)
P.ZONE_FILLER(b).Fill(b.Zones())
P.SaveBoard(OUT, b)
print('tracks/silk done')
