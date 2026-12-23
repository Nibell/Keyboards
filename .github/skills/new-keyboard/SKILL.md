---
name: new-keyboard
description: Create a new keyboard or macropad in the Nibell/Keyboards repo end to end – interview the user, generate the KiCad 10 project (schematic + PCB) with the shared extra/ libraries, pass ERC/DRC, export JLCPCB files, renders and 3D, write the README like micropad4x4, and prepare QMK, VIA and Vial firmware branches. Use when the user asks for a new keyboard, macropad, PCB, drop-in replacement PCB, or "a board like micropad4x4 / custom-q1-pico".
---

# New keyboard

You build a complete, ready-to-order keyboard in this repo. References – read them before you start:

- `AGENTS.md` – repo rules (layout, quality gates, VID/PID, commit rules). They are mandatory.
- `docs/new-keyboard.md` – the manual workflow; it explains every design rule used below.
- `micropad4x4/` – the template for folder layout, README and firmware (simple board, already merged in QMK/VIA).
- `custom-q1-pico/` – a large board: drop-in outline from a case CAD, ISO layout, GND pours + stitching.
- Git commit `e7503be` – the removed `custom-q1-pico/tools/` pipeline (generators, router, schematic generator,
  firmware generator). Reference code only – extract it to a scratch folder, never commit it back:
  `git archive e7503be custom-q1-pico/tools | tar -x -C "$SCRATCH"`.

Work in phases. After each phase, verify it before moving on, and keep the user updated.

## Phase 1 – Interview

Ask **one question at a time**, each with your recommended answer (use the ask_user tool). Don't ask what you can find in
the repo. Resolve at least:

1. Board name: folder `kebab-case` (e.g. `numpad-pico`), firmware `nibell/<snake_case>`.
2. Layout: KLE JSON / ortho N×M / ISO or ANSI and size, or "drop-in for <keyboard>" (then: case CAD source – STEP/DXF –
   and a photo of the stock PCB).
3. Switches: MX soldered (`MX:MX_PCB_*`), MX hotswap (`Hotswap:*`), Choc (`Choc:*`/`Hotswap:Hotswap_Choc_*`).
4. Controller and its side/mounting (default: Raspberry Pi Pico 1 on pin headers, top side like micropad4x4).
5. Through-hole only (default, like both existing boards) or SMD allowed.
6. Extras: rotary encoder(s), reset/boot tact switches, LEDs (default none), OLED.
7. Case: PCB sandwich like micropad4x4 (switch plate + PCB + bottom plate, M3) / stock case / none.
8. Firmware: QMK + VIA + Vial (default all three); default keymap/layers.

Then write the plan (pin map, matrix, board size, file list) to the session plan and confirm it once with the user.

### Pin and matrix rules

- Matrix COL2ROW, one 1N4148 per key (`Components:Diode_DO-35` THT or `Components:Diode_SOD-123`).
- Square-ish matrix minimises pins: keys ≤ rows × cols. Pico has GP0–GP22 + GP26–GP28 usable.
- Assign pins in the order they sit along the controller edge so traces don't cross
  (micropad4x4: cols GP2–GP5, rows GP10–GP13; custom-q1-pico: cols GP0–14, rows GP15–20, encoder GP21/22).
- Never connect `3V3_EN`, `VSYS`, `RUN` or `ADC_VREF` to GND; unused pins get no-connect flags.
- Pick a new USB PID: check `../qmk_firmware/keyboards/nibell/*/keyboard.json` and `../via-keyboards/v3/nibell/*/*.json`
  and the PIDs in `AGENTS.md`; VID is always `0x4C4E`.

## Phase 2 – Tooling

```sh
KAPP=$(ls -d ~/Applications/KiCad.app /Applications/KiCad.app /Applications/KiCad/KiCad.app 2>/dev/null | head -1)
CLI=$KAPP/Contents/MacOS/kicad-cli
KPY=$KAPP/Contents/Frameworks/Python.framework/Versions/Current/bin/python3   # has pcbnew
export KICAD10_3DMODEL_DIR=$KAPP/Contents/SharedSupport/3dmodels
SCRATCH=$(mktemp -d)                                                            # generators live here only
```

`$CLI --version` must be 10.x. For geometry work (outline parsing, routing, island detection) create a venv in
`$SCRATCH` with `numpy shapely`. Docker is needed for firmware builds (`qmkfm/qmk_cli`).

## Phase 3 – Layout

Produce one layout file in `$SCRATCH/layout.json` that every later step reads (format like the reference
`layout.json` in `e7503be`: `outline`, `keys[{x,y,w,row,col,rot}]`, `diodes`, `mount`, `stabs`, `pico`, `enc`, …).

- Key centres: `x = (col units + w/2) × 19.05`, `y = (row units + h/2) × 19.05` mm (MX). Choc: 18 × 17 mm.
- Stabilizers for keys ≥ 2u (`Stabilizer:Stabilizer_MX_<n>u` or the stab holes built into `MX:MX_PCB_<n>u`).
  ISO Enter: `MX:MX_PCB_ISOEnter*`.
- Drop-in: take switch centres, outline and holes from the case CAD (see `build_layout.py` in `e7503be`, which reads a
  KiCad/STEP-derived outline) and check them against the user's photo – ISO Enter, split keys and bottom row.
- Sandwich case: PCB outline + switch plate (14 × 14 mm cut-outs at every switch) + bottom plate, all in one board
  file side by side, with matching M3 holes – exactly like `micropad4x4.kicad_pcb`.

## Phase 4 – KiCad project

Create `<board>/` with:

1. `fp-lib-table` / `sym-lib-table` – copy from `micropad4x4/` and add any extra `.pretty` you use
   (`${KIPRJMOD}/../extra/footprints/<Lib>.pretty`).
2. **PCB** – write a pcbnew script (run with `$KPY`), modelled on `gen_pcb.py` in `e7503be`:
   - `pcbnew.FootprintLoad("<repo>/extra/footprints/<Lib>.pretty", name)`; set reference, value, position, orientation,
     `Flip()` for back-side parts; nets via `pcbnew.NETINFO_ITEM` + `pad.SetNet()`.
   - Nets: `ROW<n>`, `COL<n>`, `GND`, `VBUS`, encoder `ENC_A/ENC_B`; switch pin 1 → column, pin 2 → diode anode,
     diode cathode → row.
   - Outline on `Edge.Cuts`, mounting holes `MountingHole:MountingHole_3.2mm_M3_Pad_TopBottom` (or the case's size),
     both marked board-only (`SetBoardOnly`, `SetExcludedFromBOM`, `SetExcludedFromPosFiles`), refs `H1…`.
   - Silkscreen: back – board name, `v1.0 <year>`, `https://github.com/Nibell`, OSHW logo
     (`Symbol:OSHW-Logo2_14.6x12mm_SilkScreen`, ref `LOGO1`, board-only), controller pin names; front – `K` at cathodes.
   - Replace `${EXTRA}/3dmodels/` with `${KIPRJMOD}/../extra/3dmodels/` in the saved file.
3. **Routing** – rows on F.Cu (horizontal), columns on B.Cu (vertical), 45° bends, 0.25 mm signal / 0.5 mm power,
   0.2 mm clearance. Small boards: route with a short script (straight row/column runs + fan-out to the controller,
   micropad4x4 is the model). Large boards: reuse `export.py` + `router.py` + `finish.py` from `e7503be`.
   Optional GND pours on both layers: then stitch them (`kfill.py` + `stitch.py`) until there is no isolated copper.
4. **Schematic** – generate it from the board so it matches 1:1 (model: `gen_sch.py` in `e7503be`):
   symbols `extra:Placeholder_Keyswitch`, `extra:Placeholder_Diode`, `extra:MCU_Raspberry_Pi_Pico`,
   `extra:Placeholder_Switch`, `Device:RotaryEncoder_Switch`, global labels per net, `no_connect` on every unused
   controller pin, `PWR_FLAG` where a power net has no driver. Every footprint's `Footprint` field = its board FPID.
5. `<board>.kicad_pro` – copy `micropad4x4.kicad_pro`, rename, and set design rules (see `set_rules.py`).

### Gate (must pass before Phase 5)

```sh
$CLI sch erc --format json -o $SCRATCH/erc.json <board>/<board>.kicad_sch
$CLI pcb drc --refill-zones --schematic-parity --format json -o $SCRATCH/drc.json <board>/<board>.kicad_pcb
```

ERC: 0 errors. DRC: 0 `unconnected_items`, 0 clearance/short/hole errors, 0 `schematic_parity`. Allowed warnings:
silk overlaps, `lib_footprint_issues` from the CLI not having the global KiCad library table, and deliberately
net-less copper on plates. Fix and repeat until it passes. Also render and **look at** the images (Phase 5) – check
key spacing, diode orientation, controller position and that nothing sits off the board.

## Phase 5 – Outputs

```sh
cd <board> && mkdir -p production/V1 images 3d && G=$SCRATCH/gerbers && mkdir -p $G
$CLI pcb export gerbers -o $G/ -l F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts <board>.kicad_pcb
$CLI pcb export drill -o $G/ --excellon-separate-th --generate-map --map-format gerberx2 <board>.kicad_pcb
(cd $G && zip -q - *) > production/V1/<board>.zip
$CLI sch export bom -o production/V1/bom.csv <board>.kicad_sch
$CLI sch export pdf -o <board>-schematic.pdf <board>.kicad_sch
$CLI pcb render --side top    --quality high --width 1600 --height 1200 -o images/render-top.png    <board>.kicad_pcb
$CLI pcb render --side bottom --quality high --width 1600 --height 1200 -o images/render-bottom.png <board>.kicad_pcb
$CLI pcb render --perspective --rotate '-45,0,45' --quality high --width 1600 --height 1200 --zoom 0.9 -o images/render-iso.png <board>.kicad_pcb
$CLI pcb export step --subst-models -f -o 3d/<board>.step <board>.kicad_pcb
$CLI pcb export glb  --subst-models -f -o 3d/<board>.glb  <board>.kicad_pcb
```

Sandwich boards: one zip per layer in `production/V1/{Top,Middle,Bottom}/`, like `micropad4x4/production/V3/`
(to export a layer: save a copy of the board, delete the other two layers from the copy, then plot it).
View the renders and confirm all 3D models loaded (switches, diodes, controller).

## Phase 6 – README

Copy `micropad4x4/README.md` and keep **the same sections in the same order**: title, intro, image table
(`| Top | Bottom | 3D |`), Features, Getting Started, Specs, Repository Structure, Ordering, Build order, Firmware,
3D models, Schematic and libraries, Editing the PCB, License. Fill in real numbers from the board (size, holes,
pins, PID) – read them with pcbnew, don't guess. Board-specific subsections go under *Build order* or
*Editing the PCB*. Add the board to *Repository Structure* in the root `README.md`.

## Phase 7 – Firmware

Sibling clones (fork under `Nibell` with `gh repo fork --clone` if missing, add `upstream`):
`../qmk_firmware` (qmk/qmk_firmware, `master`), `../qmk_userspace_via` (the-via/qmk_userspace_via, `main`),
`../via-keyboards` (the-via/keyboards, `master`), `../vial-qmk` (vial-kb/vial-qmk, `vial`).
In each: `git fetch upstream && git checkout -b nibell/<snake> upstream/<default branch>`.

Use `micropad4x4` as template in every repo (`keyboards/nibell/micropad4x4`, `v3/nibell/micropad4x4`):

| Repo | Files |
|---|---|
| qmk_firmware | `keyboards/nibell/<snake>/keyboard.json`, `readme.md` (imgur image placeholder `IMGUR_LINK_HERE` until the user has a photo), `keymaps/default/keymap.c`, optional `config.h`/`<snake>.c` |
| qmk_userspace_via | `keyboards/nibell/<snake>/keymaps/via/keymap.c` + `rules.mk` (`VIA_ENABLE = yes`, `ENCODER_MAP_ENABLE = yes` with an encoder) |
| via-keyboards | `v3/nibell/<snake>/<snake>.json` – `name "nibell/<snake>"`, `vendorId`, `productId`, `matrix`, `layouts.keymap` (KLE with `"row,col"`) |
| vial-qmk | the QMK files + `keymaps/vial/{keymap.c, rules.mk (VIA_ENABLE, VIAL_ENABLE), vial.json, config.h}` – `VIAL_KEYBOARD_UID` = 8 random bytes (`python3 -c "import os;print(', '.join('0x%02X'%b for b in os.urandom(8)))"`), `VIAL_UNLOCK_COMBO_ROWS/COLS` = two corner keys |

`keyboard.json`: `manufacturer "nibell"`, `keyboard_name "nibell/<snake>"`, `maintainer "Linus Nibell"`,
`processor "RP2040"`, `bootloader "rp2040"`, `usb {vid 0x4C4E, pid, device_version 1.0.0}`, `diode_direction COL2ROW`,
`matrix_pins`, `encoder`, `features`, `layouts` with `matrix` + `x/y/w/h` matching the PCB. Don't set values that equal
QMK defaults (`debounce: 5`, `bootmagic.matrix [0,0]`, `dynamic_keymap.layer_count 4`) – lint rejects them.
`.c/.h` files start with `// Copyright <year> Linus Nibell (@Nibell)` + `// SPDX-License-Identifier: GPL-2.0-or-later`.

Verify (all must pass):

```sh
# QMK: lint + default keymap
cd ../qmk_firmware
docker run --rm -v "$PWD":/qmk_firmware -w /qmk_firmware qmkfm/qmk_cli sh -c \
  "git config --global --add safe.directory '*'; qmk git-submodule; \
   qmk lint -kb nibell/<snake> --strict && qmk compile -kb nibell/<snake> -km default"

# VIA keymap (userspace)
docker run --rm -v "$PWD":/qmk_firmware -w /qmk_firmware \
  -v "$PWD/../qmk_userspace_via":/qmk_userspace -e QMK_USERSPACE=/qmk_userspace qmkfm/qmk_cli sh -c \
  "git config --global --add safe.directory '*'; qmk compile -kb nibell/<snake> -km via"

# Vial
cd ../vial-qmk
docker run --rm -v "$PWD":/qmk_firmware -w /qmk_firmware qmkfm/qmk_cli sh -c \
  "git config --global --add safe.directory '*'; make git-submodule; make nibell/<snake>:vial"

# VIA definition
cd ../via-keyboards && npm ci --ignore-scripts && npx prettier --write v3/nibell/<snake> && npx tsx scripts/build-all.ts
```

Delete build artefacts (`*.uf2`, `.build/`) that are not gitignored. Commit in each repo as `Nibell19 <nibell91@gmail.com>`
(QMK message: `[Keyboard] Add nibell/<snake>`) **with no Copilot/AI mention and no co-author trailer**, and push the branch
to the fork. Don't open PRs until the user has tested the hardware; then the order is QMK + Vial first, VIA (keymap +
definition) only after QMK has merged. Put the compare links in the final report.

### Wireless (ZMK) branch

If the controller is an nRF52840 (SuperMini / nice!nano), skip QMK/VIA/Vial and follow "Wireless boards (ZMK)" in
`docs/new-keyboard.md`, using `../zmk` (fork of zmkfirmware/zmk) branch `<board-folder>` and
`app/boards/shields/nibell/custom-q1-super-mini-nRF52840/` as the template. Verify with a local Docker build
(`zmkfirmware/zmk-build-arm:stable`, `west init -l app && west update && west zephyr-export`, then `west build`),
check `.config` for the VID/PID, run ZMK's pre-commit, push, and confirm the fork's **Build nibell keyboards** run is green.
Same commit rules as the QMK repos.

## Phase 8 – Finish

1. Root `README.md` entry, board README firmware table (status: "branch ready, PR after hardware test").
2. Re-run the Phase 4 gate; `git status` must show only the new board folder and the README change.
3. Commit in this repo (ask the user whether to add a Copilot co-author trailer – default none) and push.
4. Remove `$SCRATCH`.
5. Report: board summary (size, matrix, pins, PID), ERC/DRC result, files, firmware branches + build results, and the
   user's remaining steps (order, build, test, photo → imgur, open PRs).
