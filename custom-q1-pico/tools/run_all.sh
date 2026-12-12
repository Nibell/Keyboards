#!/bin/bash
# Full pipeline: layout -> board -> GND pours -> grid router -> silk -> GND stitching -> DRC.
# Usage: run_all.sh <outdir>      (needs KiCad 10 and a python with numpy + shapely as $PY)
set -e
H=$(cd "$(dirname "$0")" && pwd); O=$(cd "$1" && pwd)
KPY=${KPY:-$HOME/Applications/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3}
CLI=${CLI:-$HOME/Applications/KiCad.app/Contents/MacOS/kicad-cli}
PY=${PY:-python3}
Q='wxApp\|swig/python\|found\.$'
# footprints/symbols come from the Keyboards repo's shared library (../../extra)
X=$(cd "$H/../../extra" && pwd)
[ -f "$O/custom-q1-pico.kicad_pro" ] || cp "$H/../custom-q1-pico.kicad_pro" "$O/"
for f in fp-lib-table sym-lib-table; do sed "s#\${KIPRJMOD}/../extra#$X#" "$H/../$f" > "$O/$f"; done
"$KPY" "$H/gen_pcb.py" "$H/layout.json" "$O/base.kicad_pcb" 2>&1 | grep -v "$Q" || true
"$KPY" "$H/gen_sch.py" "$O/base.kicad_pcb" "$O/custom-q1-pico.kicad_sch" 2>&1 | grep -v "$Q" || true
"$KPY" "$H/route.py" "$O/base.kicad_pcb" zones 2>&1 | grep -v "$Q" || true
"$KPY" "$H/export.py" "$O/base.kicad_pcb" "$O/board.json" 2>&1 | grep -v "$Q" || true
# rows on F.Cu, columns on B.Cu; COL0 first so the Pico pin-1 corner is not boxed in
FIRST=${FIRST:-COL0} "$PY" "$H/router.py" "$O/board.json" "$O/tracks.json" | grep -v '^routed\|^FAIL' || true
"$PY" -c "import json,sys; sys.exit('router failed' if json.load(open('$O/tracks.json'))['failed'] else 0)"
"$KPY" "$H/finish.py" "$O/base.kicad_pcb" "$O/tracks.json" "$O/custom-q1-pico.kicad_pcb" 2>&1 | grep -v "$Q" || true
V=
for i in 1 2 3; do
  "$KPY" "$H/kfill.py" "$O/custom-q1-pico.kicad_pcb" "$O/polys.json" ${V:+"$O/vias.json"} 2>&1 | grep -v "$Q" || true
  "$PY" "$H/stitch.py" "$O/polys.json" "$O/vias.json" $([ $i = 1 ] && echo 12); V=1
done
rm -f "$O/base.kicad_pcb" "$O/polys.json" "$O/vias.json"
python3 "$H/set_rules.py" "$O/custom-q1-pico.kicad_pro"
"$CLI" sch erc --format json -o "$O/erc.json" "$O/custom-q1-pico.kicad_sch" >/dev/null 2>&1 || true
"$CLI" pcb drc --refill-zones --schematic-parity --format json -o "$O/drc.json" "$O/custom-q1-pico.kicad_pcb" >/dev/null 2>&1 || true
