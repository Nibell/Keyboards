"""Build 3D models of the custom Q1 V2 (ISO, knob) Pico PCB, alone and inside the stock keyboard.

Inputs : board.step   - KiCad STEP export of custom-q1-pico.kicad_pcb (kicad-cli pcb export step --subst-models)
         layout.json  - placements (tools/build_layout.py)
         pico.step    - KiCad's 3dmodels/Module.3dshapes/RaspberryPi_Pico.step
         shapes/      - Keychron Q1-V2-Full-Model-20211220.stp split into <index>.brep (see tools/README)
         parts.pkl    - [(name, bbox)] for those shapes
Outputs: <out>/<variant>.step (+ .glb, + .png preview) for every variant in VARIANTS, and foam-cut.txt

The Keychron model is the ANSI board, so for ISO:
  * plate      : ANSI-only switch/stab openings are filled, ISO-only ones cut (rest of the stock plate untouched)
  * keycaps    : stock caps re-used per row profile; widths that do not exist are stretched; ISO Enter = 1.5u + 1.25u cap
  * plate foam : extra openings for ISO switches/stabs + reliefs over diodes, tact switches and J1
  * bottom foams: pocket for the Pico
"""
import json, math, os, pickle, sys

from OCP.BRep import BRep_Builder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepBuilderAPI import BRepBuilderAPI_GTransform, BRepBuilderAPI_Transform
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepTools import BRepTools
from OCP.Bnd import Bnd_Box
from OCP.IFSelect import IFSelect_RetDone
from OCP.Message import Message_ProgressRange
from OCP.Quantity import Quantity_Color, Quantity_TOC_RGB
from OCP.RWGltf import RWGltf_CafWriter
from OCP.RWMesh import RWMesh_CoordinateSystem_Zup
from OCP.STEPCAFControl import STEPCAFControl_Reader, STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_AsIs
from OCP.TCollection import TCollection_AsciiString, TCollection_ExtendedString
from OCP.OCP.collections import IndexedDataMap_TCollection_AsciiString_TCollection_AsciiString as InfoMap
from OCP.OCP.collections import Sequence_TDF_Label as TDF_LabelSequence
from OCP.TDataStd import TDataStd_Name
from OCP.TDocStd import TDocStd_Document
from OCP.TopLoc import TopLoc_Location
from OCP.OCP.collections import List_TopoDS_Shape as TopTools_ListOfShape
from OCP.TopoDS import TopoDS_Compound, TopoDS_Shape
from OCP.XCAFDoc import XCAFDoc_ColorGen, XCAFDoc_DocumentTool
from OCP.gp import gp_Ax1, gp_Dir, gp_GTrsf, gp_Pnt, gp_Trsf, gp_Vec, gp_XYZ

KICAD_STEP, LAYOUT, PICO_STEP, SHAPES, PARTS, OUT = sys.argv[1:7]
os.makedirs(OUT, exist_ok=True)
L = json.load(open(LAYOUT))
PARTS_L = pickle.load(open(PARTS, 'rb'))
PCB_BOTTOM = 24.98                     # stock PCB bottom z in Keychron's frame
GAP = L.get('pico_gap', 3.0)
U = 19.0                               # Q1 key pitch in the CAD (measured)
PLATE_Z = (30.18, 31.68)               # plate sheet (below are only the gasket legs)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_firmware import K as KEYTABLE  # (row, col, x, y, w, h, label)

# ------------------------------------------------------------------ OCC helpers


def brep(i):
    """load a stock part with its placement baked into the geometry (glTF writers mis-handle nested locations)."""
    s = TopoDS_Shape(); BRepTools.Read_s(s, os.path.join(SHAPES, '%d.brep' % i), BRep_Builder())
    if not s.Location().IsIdentity():
        t = s.Location().Transformation()
        s = BRepBuilderAPI_Transform(s.Located(TopLoc_Location()), t, True).Shape()
    return s


def bbox(s):
    b = Bnd_Box(); BRepBndLib.Add_s(s, b); a, c = b.CornerMin(), b.CornerMax()
    return a.X(), a.Y(), a.Z(), c.X(), c.Y(), c.Z()


def box(x0, y0, z0, x1, y1, z1):
    return BRepPrimAPI_MakeBox(gp_Pnt(min(x0, x1), min(y0, y1), z0), gp_Pnt(max(x0, x1), max(y0, y1), z1)).Shape()


def cbox(cx, cy, w, h, z0, z1):
    return box(cx - w / 2, cy - h / 2, z0, cx + w / 2, cy + h / 2, z1)


def rbox(cx, cy, along, across, ang, z0, z1):
    """box centred at (cx,cy), `along` measured in direction ang (rad)."""
    b = cbox(0, 0, along, across, z0, z1)
    t = gp_Trsf(); t.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1)), ang)
    m = gp_Trsf(); m.SetTranslation(gp_Vec(cx, cy, 0))
    return BRepBuilderAPI_Transform(BRepBuilderAPI_Transform(b, t, True).Shape(), m, True).Shape()


def many(op, base, tools):
    if not tools:
        return base
    a = TopTools_ListOfShape(); a.Append(base)
    t = TopTools_ListOfShape()
    for s in tools:
        t.Append(s)
    o = op(); o.SetArguments(a); o.SetTools(t); o.SetRunParallel(True); o.Build()
    assert o.IsDone()
    return o.Shape()


def compound(shapes):
    c = TopoDS_Compound(); B = BRep_Builder(); B.MakeCompound(c)
    for s in shapes:
        B.Add(c, s)
    return c


def T(dx=0.0, dy=0.0, dz=0.0, rot=0.0, about=(0.0, 0.0)):
    """rotate `rot` rad about vertical axis through `about`, then translate."""
    r = gp_Trsf(); r.SetRotation(gp_Ax1(gp_Pnt(about[0], about[1], 0), gp_Dir(0, 0, 1)), rot)
    t = gp_Trsf(); t.SetTranslation(gp_Vec(dx, dy, dz))
    return t.Multiplied(r)


def centre(i):
    b = PARTS_L[i][1]
    return (b[0] + b[3]) / 2, (b[1] + b[4]) / 2, b[3] - b[0]


# ------------------------------------------------------------------ XCAF document
doc = TDocStd_Document(TCollection_ExtendedString('XmlXCAF'))
ST = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
CT = XCAFDoc_DocumentTool.ColorTool_s(doc.Main())


def name(lbl, n):
    TDataStd_Name.Set_s(lbl, TCollection_ExtendedString(n))


def proto(shape, n, rgb):
    lbl = ST.AddShape(shape, False)
    name(lbl, n)
    if rgb is not None:
        CT.SetColor(lbl, Quantity_Color(rgb[0], rgb[1], rgb[2], Quantity_TOC_RGB), XCAFDoc_ColorGen)
    return lbl


def read_into_doc(path):
    before = TDF_LabelSequence(); ST.GetFreeShapes(before)
    old = {before.Value(i).Tag() for i in range(1, before.Length() + 1)}
    r = STEPCAFControl_Reader(); r.SetColorMode(True); r.SetNameMode(True)
    assert r.ReadFile(path) == IFSelect_RetDone, path
    r.Transfer(doc)
    after = TDF_LabelSequence(); ST.GetFreeShapes(after)
    new = [after.Value(i) for i in range(1, after.Length() + 1) if after.Value(i).Tag() not in old]
    assert len(new) == 1, (path, len(new))
    return new[0]


COL = dict(case=(0.20, 0.21, 0.23), plate=(0.78, 0.79, 0.80), poron=(0.93, 0.93, 0.88), silicone=(0.25, 0.25, 0.27),
           polon=(0.88, 0.88, 0.82), gasket=(0.12, 0.12, 0.12), feet=(0.08, 0.08, 0.08), switch=(0.55, 0.08, 0.08),
           stab=(0.08, 0.08, 0.08), stem=(0.95, 0.95, 0.95), alpha=(0.16, 0.16, 0.17), mod=(0.42, 0.43, 0.45),
           accent=(0.90, 0.40, 0.10), knob=(0.75, 0.76, 0.78), dbpcb=(0.05, 0.05, 0.05), metal=(0.80, 0.80, 0.82),
           header=(0.05, 0.05, 0.05), spacer=(0.95, 0.95, 0.95), encoder=(0.30, 0.30, 0.32))

# placements: group -> [(label, trsf)]
G = {}


def put(group, lbl, trsf=None):
    G.setdefault(group, []).append((lbl, trsf or gp_Trsf()))


# ------------------------------------------------------------------ PCBA (board, Pico, header, encoder)
board = read_into_doc(KICAD_STEP)
name(board, 'Q1 Pico PCB (custom)')
put('pcba', board, T(-200, 100, PCB_BOTTOM))          # KiCad STEP: X=x_k, Y=-y_k, bottom z=0

pc = L['pico']
pico = read_into_doc(PICO_STEP)
name(pico, 'Raspberry Pi Pico (chip side up, on 3.0 mm header+shim)')
put('pcba', pico, T(pc['c'][0], pc['c'][1], PCB_BOTTOM - GAP - 1.0, math.radians(pc['th'])))

p1, p20, p40 = pc['pin1'], pc['pin20'], pc['pin40']
hdr = []
for a, b_ in ((p1, p20), (p40, (p20[0], p40[1]))):
    hdr.append(box(min(a[0], b_[0]) - 1.27, a[1] - 1.27, PCB_BOTTOM - GAP, max(a[0], b_[0]) + 1.27, a[1] + 1.27,
                   PCB_BOTTOM - GAP + 2.5))
put('pcba', proto(compound(hdr), '2x20 header plastic (2.5 mm) + 0.5 mm shim gap', COL['header']))
put('encoder', proto(brep(89), 'EC11 encoder (stock)', COL['encoder']))

# switches: Keychron's own switch model (part 294 at Esc) cloned to all ISO positions
SW_ESC = (-162.72298884669, 49.89616163634685)
sw = proto(brep(294), 'MX switch (stock)', COL['switch'])
iso_sw = [(k['x'], k['y']) for k in L['keys'] if k['t'] != 'E']
for x, y in iso_sw:
    put('switches', sw, T(x - SW_ESC[0], y - SW_ESC[1]))

# stabilisers: stock housing+stem (parts 181/182, Backspace left, hole frame origin (81.918,25.275) dir +y)
st_h = proto(brep(181), 'stab housing (stock)', COL['stab'])
st_s = proto(brep(182), 'stab stem (stock)', COL['stem'])
holes = L['stabs']
big = [h for h in holes if abs(h[2] - 4.0) < .01]
iso_stabs = []
for b_ in big:
    s_ = min((h for h in holes if abs(h[2] - 3.05) < .01),
             key=lambda h: abs(math.hypot(h[0] - b_[0], h[1] - b_[1]) - 15.35))
    mx, my = (b_[0] + s_[0]) / 2, (b_[1] + s_[1]) / 2
    ang = math.atan2(s_[1] - b_[1], s_[0] - b_[0]) - math.pi / 2
    iso_stabs.append((mx, my, ang))
for mx, my, ang in iso_stabs:
    for lbl in (st_h, st_s):
        r = gp_Trsf(); r.SetRotation(gp_Ax1(gp_Pnt(81.918, 25.275, 0), gp_Dir(0, 0, 1)), ang)
        t = gp_Trsf(); t.SetTranslation(gp_Vec(mx - 81.918, my - 25.275, 0))
        put('stabs', lbl, t.Multiplied(r))

# ------------------------------------------------------------------ ANSI (stock) vs ISO differences
ansi_sw = [centre(i)[:2] for i in range(len(PARTS_L)) if 'KEY_SWITCH' in PARTS_L[i][0]]
ansi_stabs = []
for i in range(173, 189, 2):     # WX_Z housings
    b = PARTS_L[i][1]
    ansi_stabs.append(((b[0] + b[3]) / 2, (b[1] + b[4]) / 2, (b[3] - b[0]) > (b[4] - b[1])))


def near(p, lst, tol=0.6):
    return any(math.hypot(p[0] - q[0], p[1] - q[1]) < tol for q in lst)


sw_ansi_only = [p for p in ansi_sw if not near(p, iso_sw)]
sw_iso_only = [p for p in iso_sw if not near(p, ansi_sw)]
iso_stab_h = []
for mx, my, ang in iso_stabs:   # housing centre is ~0.13 mm off the hole midpoint; tolerance covers it
    iso_stab_h.append((mx, my, ang))
st_ansi_only = [s for s in ansi_stabs if not near(s, [(m[0], m[1]) for m in iso_stab_h], 1.0)]
st_iso_only = [s for s in iso_stab_h if not near(s, [(a[0], a[1]) for a in ansi_stabs], 1.0)]
print('ANSI-only switches', len(sw_ansi_only), 'ISO-only', len(sw_iso_only),
      '| ANSI-only stabs', len(st_ansi_only), 'ISO-only', len(st_iso_only))

# ------------------------------------------------------------------ ISO plate (from the stock ANSI plate)
z0, z1 = PLATE_Z
plate = brep(82)
fill = [cbox(x, y, 17.0, 17.0, z0, z1) for x, y in sw_ansi_only]
fill += [cbox(x, y, 9.0 if not hz else 22.0, 22.0 if not hz else 9.0, z0, z1) for x, y, hz in st_ansi_only]
plate = many(BRepAlgoAPI_Fuse, plate, fill)
cut = [cbox(x, y, 14.0, 14.0, z0 - 1, z1 + 1) for x, y in sw_iso_only]
cut += [rbox(x, y, 7.0, 15.0, a + math.pi / 2, z0 - 1, z1 + 1) for x, y, a in st_iso_only]
plate = many(BRepAlgoAPI_Cut, plate, cut)
put('plate', proto(plate, 'plate, ISO (stock plate, openings adapted)', COL['plate']))

# ------------------------------------------------------------------ foams
pr = L['pico_rect']
pocket = box(pr[0] - 2.5, pr[1] - 2.5, 0, pr[2] + 2.5, pr[3] + 2.5, PCB_BOTTOM)
put('foam_bottom', proto(BRepAlgoAPI_Cut(brep(304), pocket).Shape(), 'case foam, PORON 3 mm (Pico pocket cut)', COL['poron']))
put('foam_bottom', proto(BRepAlgoAPI_Cut(brep(303), pocket).Shape(), 'bottom silicone pad (Pico pocket cut)', COL['silicone']))

fz0, fz1 = 26.0, 31.5
fc = [cbox(x, y, 15.0, 15.0, fz0, fz1) for x, y in sw_iso_only]
fc += [rbox(x, y, 7.5, 21.0, a + math.pi / 2, fz0, fz1) for x, y, a in st_iso_only]
for d in L['diodes']:
    fc.append(cbox(d['c'][0], d['c'][1], 11.0 if d['horiz'] else 3.5, 3.5 if d['horiz'] else 11.0, fz0, fz1))
for x, y in L['tact'].values():
    fc.append(cbox(x, y, 8.0, 5.5, fz0, fz1))
jp = list(L['j1']['pins'].values())
fc.append(box(min(p[0] for p in jp) - 2, min(p[1] for p in jp) - 2, fz0, max(p[0] for p in jp) + 2, max(p[1] for p in jp) + 2, fz1))
put('plate_foam', proto(many(BRepAlgoAPI_Cut, brep(84), fc), 'plate foam, POLON (slit for diodes/tacts/J1, ISO openings)', COL['polon']))

# ------------------------------------------------------------------ stock case parts
put('case_top', proto(brep(271), 'top case (stock)', COL['case']))
put('case_bot', proto(brep(272), 'bottom case (stock)', COL['case']))
for i in range(289, 293):
    put('feet', proto(brep(i), 'rubber foot (stock)', COL['feet']))
for i in range(273, 289):
    put('gaskets', proto(brep(i), 'gasket strip (stock)', COL['gasket']))
for i in (298, 299, 300):
    put('spacers', proto(brep(i), 'case spacer (stock)', COL['spacer']))
put('knob', proto(brep(297), 'knob (stock)', COL['knob']))
put('daughterboard', proto(brep(85), 'USB-C daughterboard PCB (stock)', COL['dbpcb']))
put('daughterboard', proto(brep(86), 'USB-C connector (stock)', COL['metal']))
put('daughterboard', proto(brep(87), 'Mac/Win switch (stock)', COL['metal']))
put('daughterboard', proto(brep(88), 'daughterboard cable connector (stock)', COL['dbpcb']))
put('daughterboard', proto(brep(295), 'Mac/Win slider cap (stock)', COL['case']))

# ------------------------------------------------------------------ keycaps (stock set A = parts 0..81, ANSI)
ENC = L['enc']
caps = [(i,) + centre(i) for i in range(82)]
caps = [c for c in caps if math.hypot(c[1] - ENC[0], c[2] - ENC[1]) > 2]     # no cap at the knob
kc_cache = {}


def cap_proto(idx, sx, colour):
    key = (idx, round(sx, 4), colour)
    if key not in kc_cache:
        s = brep(idx)
        if abs(sx - 1) > 1e-4:
            cx = centre(idx)[0]
            g = gp_GTrsf(); g.SetValue(1, 1, sx); g.SetTranslationPart(gp_XYZ(cx * (1 - sx), 0, 0))
            s = BRepBuilderAPI_GTransform(s, g, True).Shape()
        kc_cache[key] = proto(s, 'keycap (stock%s)' % (', stretched x%.2f' % sx if abs(sx - 1) > 1e-4 else ''), COL[colour])
    return kc_cache[key]


def place_cap(x, y, width_u, colour):
    wmm = width_u * 19.05 - 1.05
    row = [c for c in caps if abs(c[2] - y) < 3]
    exact = [c for c in row if abs(c[3] - wmm) < 0.8]
    if exact:
        c, sx = exact[0], 1.0
    else:
        c = min((c for c in row if abs(c[3] - 18.0) < 0.5), key=lambda c: abs(c[1] - x))
        sx = wmm / c[3]
    put('keycaps', cap_proto(c[0], sx, colour), T(x - c[1], y - c[2]))


ALPHA = set()
for c in range(13): ALPHA.add((1, c))
for c in range(1, 13): ALPHA.add((2, c))
for c in range(2, 14): ALPHA.add((3, c))
for c in range(1, 12): ALPHA.add((4, c))
ALPHA.add((5, 6))
kpos = {(k['row'], k['col']): (k['x'], k['y']) for k in L['keys']}
for r, c, _, _, w, h, lbl in KEYTABLE:
    if (r, c) == (0, 14):
        continue                                  # knob
    x, y = kpos[(r, c)]
    colour = 'accent' if (r, c) in ((0, 0), (2, 13)) else ('alpha' if (r, c) in ALPHA else 'mod')
    if (r, c) == (2, 13):                         # ISO Enter: 1.5u top part + 1.25u lower part
        place_cap(x - 0.125 * U, y + 0.5 * U, 1.5, colour)
        place_cap(x, y - 0.5 * U, 1.25, colour)
    else:
        place_cap(x, y, w, colour)

# ------------------------------------------------------------------ variants
ALL = ['case_bot', 'feet', 'foam_bottom', 'daughterboard', 'pcba', 'encoder', 'stabs', 'plate_foam', 'plate', 'gaskets',
       'spacers', 'switches', 'keycaps', 'knob', 'case_top']
EXPLODE = dict(feet=-25, case_bot=0, foam_bottom=25, daughterboard=25, pcba=55, encoder=55, stabs=55, plate_foam=80, plate=105,
               gaskets=105, spacers=105, switches=130, keycaps=160, knob=160, case_top=200)
VARIANTS = [
    ('q1-full', 'complete keyboard: every stock part + custom PCB', ALL, False),
    ('q1-no-keycaps', 'complete, keycaps removed', [g for g in ALL if g != 'keycaps'], False),
    ('q1-no-topcase', 'top case and keycaps removed (plate, switches, knob visible)',
     [g for g in ALL if g not in ('case_top', 'keycaps')], False),
    ('q1-bottom-pcba', 'bottom case + foams + custom PCBA only (shows the Pico pocket)',
     ['case_bot', 'feet', 'foam_bottom', 'daughterboard', 'pcba', 'encoder', 'stabs'], False),
    ('q1-internals', 'no case: foams, PCBA, plate, switches, keycaps, knob',
     [g for g in ALL if g not in ('case_top', 'case_bot', 'feet')], False),
    ('q1-pcba-switches', 'custom PCBA with switches, stabs and plate (no case, no foam)',
     ['pcba', 'encoder', 'stabs', 'plate', 'switches'], False),
    ('q1-pcba', 'custom PCBA only (PCB, diodes, tacts, Pico, header) - no Keychron geometry', ['pcba'], False),
    ('q1-exploded', 'exploded view of everything', ALL, True),
]

roots = {}
for vname, desc, groups, expl in VARIANTS:
    root = ST.NewShape()
    name(root, '%s - %s' % (vname, desc))
    for g in groups:
        for lbl, trsf in G.get(g, []):
            tr = trsf
            if expl:
                e = gp_Trsf(); e.SetTranslation(gp_Vec(0, 0, EXPLODE[g])); tr = e.Multiplied(trsf)
            ST.AddComponent(root, lbl, TopLoc_Location(tr))
    roots[vname] = root
ST.UpdateAssemblies()

# mesh every prototype once (for glTF + previews)
for vname, root in roots.items():
    if vname == 'q1-full':
        BRepMesh_IncrementalMesh(ST.GetShape_s(root), 0.08, False, 0.35, True)

for vname, root in roots.items():
    w = STEPCAFControl_Writer(); w.SetColorMode(True); w.SetNameMode(True)
    w.Transfer(root, STEPControl_AsIs)
    w.Write(os.path.join(OUT, vname + '.step'))
    gl = RWGltf_CafWriter(TCollection_AsciiString(os.path.join(OUT, vname + '.glb')), True)
    gl.ChangeCoordinateSystemConverter().SetInputCoordinateSystem(RWMesh_CoordinateSystem_Zup)
    gl.ChangeCoordinateSystemConverter().SetInputLengthUnit(0.001)
    seq = TDF_LabelSequence(); seq.Append(root)
    gl.Perform(doc, seq, None, InfoMap(), Message_ProgressRange())
    print('wrote', vname)

# ------------------------------------------------------------------ foam pocket instructions
with open(os.path.join(OUT, 'foam-cut.txt'), 'w') as f:
    left, top = -173.38, 61.66
    f.write('Bottom foams (3 mm PORON case foam + 1 mm silicone pad): cut a rectangular pocket for the Pico.\n'
            'Measured from the LEFT edge and the BACK (USB side) edge of the PCB outline, foam lying top-up:\n')
    f.write('  from left edge  %.1f .. %.1f mm\n' % (pr[0] - 2.5 - left, pr[2] + 2.5 - left))
    f.write('  from back edge  %.1f .. %.1f mm\n' % (top - (pr[3] + 2.5), top - (pr[1] - 2.5)))
    f.write('  size            %.1f x %.1f mm\n\n' % (pr[2] - pr[0] + 5, pr[3] - pr[1] + 5))
    f.write('Plate foam (POLON, between PCB and plate): the diodes, the two tact switches and J1 sit on top of\n'
            'the PCB, so either leave this foam out, or cut slits/holes at those spots (model q1-full shows the cuts).\n')
print(open(os.path.join(OUT, 'foam-cut.txt')).read())
