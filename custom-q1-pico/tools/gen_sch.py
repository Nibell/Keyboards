"""Generate custom-q1-pico.kicad_sch from the generated board and link every footprint to its symbol.

Usage (KiCad python): gen_sch.py <board.kicad_pcb> <out.kicad_sch>
The board is saved back with the symbol paths so DRC schematic parity / "Update PCB from schematic" work.
Symbols come from Keyboards/extra (extra.kicad_sym) plus KiCad's standard Device/Connector/power libraries.
"""
import os, re, sys, uuid
import pcbnew as P

BOARD, OUT = sys.argv[1], sys.argv[2]
EXTRA = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'extra')
STD = P.__file__.split('/Frameworks/')[0] + '/SharedSupport/symbols/'
if not os.path.isdir(STD):
    STD = os.environ.get('KICAD10_SYMBOL_DIR', '/usr/share/kicad/symbols') + '/'
LIBS = {'extra': os.path.join(EXTRA, 'symbols', 'extra.kicad_sym'),
        'Device': STD + 'Device.kicad_sym', 'Connector_Generic': STD + 'Connector_Generic.kicad_sym',
        'Connector': STD + 'Connector.kicad_sym', 'power': STD + 'power.kicad_sym'}
NS = uuid.UUID('6f1c7d2e-51a4-4c8e-9a43-0b6a3c1e9f10')
ROOT = str(uuid.uuid5(NS, 'root'))
PROJECT = os.path.splitext(os.path.basename(OUT))[0]


def uid(*k):
    return str(uuid.uuid5(NS, '/'.join(map(str, k))))


def block(s, head):
    i = s.index(head)
    d = 0
    for j in range(i, len(s)):
        d += s[j] == '('
        d -= s[j] == ')'
        if d == 0:
            return s[i:j + 1]


_cache, used, PIN_NAME = {}, {}, {}


def symdef(lib_id):
    """Return {pin number: (x, y)} and remember the symbol for lib_symbols."""
    if lib_id not in used:
        lib, name = lib_id.split(':')
        if LIBS[lib] not in _cache:
            _cache[LIBS[lib]] = open(LIBS[lib]).read()
        blk = block(_cache[LIBS[lib]], '(symbol "%s"' % name)
        assert '(extends' not in blk, lib_id
        pins = {}
        for m in re.finditer(r'\(pin \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+) [-\d.]+\)[\s\S]*?\(name "([^"]*)"[\s\S]*?\(number "([^"]*)"', blk):
            pins.setdefault(m.group(4), (float(m.group(1)), float(m.group(2))))
            PIN_NAME[(lib_id, m.group(4))] = m.group(3)
        used[lib_id] = (blk.replace('(symbol "%s"' % name, '(symbol "%s"' % lib_id, 1), pins)
    return used[lib_id][1]


def pin_xy(lib_id, num, sx, sy, rot):
    px, py = symdef(lib_id)[num]
    c, s = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[rot]
    return round(sx + px * c - py * s, 2), round(sy - (px * s + py * c), 2)


items = []


def font(hide=False, just=None):
    return '(effects (font (size 1.27 1.27))%s%s)' % (' (justify %s)' % just if just else '', ' (hide yes)' if hide else '')


def wire(a, b):
    items.append('(wire (pts (xy %g %g) (xy %g %g)) (stroke (width 0) (type default)) (uuid "%s"))'
                 % (a[0], a[1], b[0], b[1], uid('w', a, b)))


def label(name, x, y, ang=0):
    # global labels keep the PCB net names (local labels would become "/NAME")
    just = {0: 'left', 90: 'left', 180: 'right', 270: 'right'}[ang]
    items.append('(global_label "%s" (shape passive) (at %g %g %d) (fields_autoplaced yes) %s (uuid "%s")'
                 ' (property "Intersheetrefs" "${INTERSHEET_REFS}" (at %g %g 0) %s))'
                 % (name, x, y, ang, font(just=just), uid('l', name, x, y), x, y, font(hide=True)))


def noconn(x, y):
    items.append('(no_connect (at %g %g) (uuid "%s"))' % (x, y, uid('nc', x, y)))


def text(t, x, y, size=2.54):
    items.append('(text "%s" (exclude_from_sim no) (at %g %g 0) (effects (font (size %g %g)) (justify left bottom)) (uuid "%s"))'
                 % (t, x, y, size, size, uid('t', t)))


def symbol(lib_id, ref, value, fpid, sx, sy, rot=0, hide_value=False, board=True, bom=True):
    pins = symdef(lib_id)
    u = uid('s', ref)
    p = ['(symbol (lib_id "%s") (at %g %g %d) (unit 1) (exclude_from_sim no) (in_bom %s) (on_board %s) (dnp no) (uuid "%s")'
         % (lib_id, sx, sy, rot, 'yes' if board and bom else 'no', 'yes' if board else 'no', u),
         ('(property "Reference" "%s" (at %g %g 0) %s)' % (ref, sx + 2.54, sy - 1.27, font(just='left'))
          if rot == 90 else
          '(property "Reference" "%s" (at %g %g 0) %s)' % (ref, sx, sy - 6.35, font(hide=ref.startswith('#')))),
         '(property "Value" "%s" (at %g %g 0) %s)' % (value, sx, sy + 6.35, font(hide=hide_value)),
         '(property "Footprint" "%s" (at %g %g 0) %s)' % (fpid, sx, sy, font(hide=True)),
         '(property "Datasheet" "" (at %g %g 0) %s)' % (sx, sy, font(hide=True))]
    p += ['(pin "%s" (uuid "%s"))' % (n, uid('p', ref, n)) for n in pins]
    p.append('(instances (project "%s" (path "/%s" (reference "%s") (unit 1))))' % (PROJECT, ROOT, ref))
    items.append('\n  '.join(p) + ')')
    return u


b = P.LoadBoard(BOARD)
fps = {f.GetReference(): f for f in b.GetFootprints() if not f.IsBoardOnly()}
paths = {}


def place(ref, lib_id, sx, sy, rot=0, hide_value=False, labels=True):
    f = fps[ref]
    paths[ref] = symbol(lib_id, ref, f.GetValue(), f.GetFPIDAsString(), sx, sy, rot, hide_value,
                        bom=not f.IsExcludedFromBOM())
    pads = {p.GetNumber(): p.GetNetname() for p in f.Pads() if p.GetNumber()}
    for n in symdef(lib_id):
        x, y = pin_xy(lib_id, n, sx, sy, rot)
        net = pads.get(n, '')
        if not net:
            noconn(x, y)
            if n in pads:  # same name KiCad gives a no-connect pin on "Update PCB from Schematic"
                nn = P.NETINFO_ITEM(b, 'unconnected-(%s-%s-Pad%s)' % (ref, PIN_NAME[(lib_id, n)], n))
                b.Add(nn)
                for p in f.Pads():
                    if p.GetNumber() == n:
                        p.SetNet(nn)
        elif labels:
            label(net, x, y, 180 if x < sx else 0)
    return {n: pin_xy(lib_id, n, sx, sy, rot) for n in symdef(lib_id)}


# ------------------------------------------------------------------ key matrix (COL2ROW: COL -> switch -> diode A->K -> ROW)
X0, Y0, DX, DY = 30.48, 45.72, 25.4, 27.94
sw, dio = {}, {}
for ref, f in fps.items():
    nets = [p.GetNetname() for p in f.Pads()]
    d = next((re.match(r'D_R(\d+)C(\d+)', n) for n in nets if n.startswith('D_R')), None)
    if d:
        rc = (int(d.group(1)), int(d.group(2)))
        (dio if ref.startswith('D') else sw if ref.startswith('SW') else {})[rc] = ref
cols, rows = {}, {}
for (r, c), dref in sorted(dio.items()):
    X, Y = X0 + c * DX, Y0 + r * DY
    place(dref, 'extra:Placeholder_Diode', X + 5.08, Y + 8.89, 90, hide_value=True, labels=False)
    label('D_R%dC%d' % (r, c), X + 5.08, Y + 5.08)
    rows.setdefault(r, []).append((X + 5.08, Y + 12.7))
    if (r, c) in sw:
        place(sw[(r, c)], 'extra:Placeholder_Keyswitch', X + 2.54, Y + 2.54, 180, hide_value=True, labels=False)
        cols.setdefault(c, []).append((X, Y))
for r, pts in rows.items():
    start = (X0 - 7.62, pts[0][1])
    label('ROW%d' % r, *start, 180)
    for a, c2 in zip([start] + pts, pts):
        wire(a, c2)
for c, pts in cols.items():
    start = (pts[0][0], Y0 - 5.08)
    label('COL%d' % c, *start, 90)
    for a, c2 in zip([start] + pts, pts):
        wire(a, c2)
text('Key matrix 6 x 15, COL2ROW, 1N4148 per key (encoder push = R%dC%d)' % next(k for k in dio if k not in sw),
     X0 - 7.62, Y0 - 17.78)

# ------------------------------------------------------------------ controller and peripherals
XP = 449.58
text('Raspberry Pi Pico 1 (RP2040), mounted face-down under the PCB', XP - 30, 50.8)
place('U1', 'extra:MCU_Raspberry_Pi_Pico', XP + 20.32, 99.06, hide_value=True)
text('Stock Keychron knob encoder (push = matrix key)', XP - 30, 162.56)
place('ENC1', 'Device:RotaryEncoder_Switch_MP', XP, 180.34, hide_value=True)
text('Wires from the stock USB-C / Mac-Win daughterboard', XP - 30, 203.2)
place('J1', 'Connector_Generic:Conn_02x04_Odd_Even', XP, 218.44, hide_value=True)
text('Wire pads to the Pico test points (TP3 D+, TP2 D-, TP6 BOOTSEL)', XP - 30, 241.3)
for i, ref in enumerate(('TP1', 'TP2', 'TP3')):
    place(ref, 'Connector:TestPoint', XP - 10.16 + i * 25.4, 256.54, hide_value=True)
text('RESET / BOOT tact switches (under the spacebar)', XP - 30, 274.32)
place('SW83', 'extra:Placeholder_Switch', XP, 287.02)
place('SW84', 'extra:Placeholder_Switch', XP + 40.64, 287.02)
for i, n in enumerate(('GND', 'VBUS', '+3V3')):
    x, y = XP - 10.16 + i * 25.4, 314.96
    symbol('power:PWR_FLAG', '#FLG0%d' % (i + 1), 'PWR_FLAG', '', x, y, board=False)
    label(n, x, y)

missing = set(fps) - set(paths)
assert not missing, missing

out = ['(kicad_sch (version 20250114) (generator "gen_sch.py") (generator_version "10.0")',
       '(uuid "%s")' % ROOT, '(paper "A2")',
       '(title_block (title "Keychron Q1 V2 ISO - Raspberry Pi Pico THT PCB") (date "2026") (rev "1.0")'
       ' (company "github.com/Nibell/Keyboards") (comment 1 "Open Source Hardware - MIT License")'
       ' (comment 2 "Generated by tools/gen_sch.py from tools/layout.json"))',
       '(lib_symbols\n' + '\n'.join(v[0] for v in used.values()) + ')']
out += items
out.append('(sheet_instances (path "/" (page "1")))')
out.append('(embedded_fonts no))')
open(OUT, 'w').write('\n'.join(out) + '\n')

for ref, u in paths.items():
    f = fps[ref]
    f.SetPath(P.KIID_PATH('/' + u))
    f.SetSheetfile(os.path.basename(OUT))
    f.SetSheetname('Root')
P.SaveBoard(BOARD, b)
print('symbols', len(paths), 'lib symbols', len(used))
