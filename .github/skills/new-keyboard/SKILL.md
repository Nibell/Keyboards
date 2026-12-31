---
name: new-keyboard
description: Create a new keyboard or macropad in the Nibell/Keyboards repo end to end – interview the user, generate the KiCad 10 project (schematic + PCB) with the shared extra/ libraries, pass ERC/DRC, export JLCPCB files, renders and 3D, write the README like micropad4x4, and prepare QMK, VIA and the firmware – QMK + VIA + Vial for RP2040 boards (like custom-q1-rp2040) or ZMK for wireless nRF52840 boards (like custom-q1-super-mini-nRF52840). Use when the user asks for a new keyboard, macropad, PCB, drop-in replacement PCB, or "a board like micropad4x4 / custom-q1-rp2040 / custom-q1-super-mini-nRF52840".
---

# New keyboard

You build a complete, ready-to-order keyboard in this repo. References – read them before you start:

- `AGENTS.md` – repo rules (layout, quality gates, VID/PID, commit rules). They are mandatory.
- `docs/new-keyboard.md` – the manual workflow; it explains every design rule used below.
- `micropad4x4/` – the template for folder layout, README and firmware (simple board, already merged in QMK/VIA).
- `custom-q1-rp2040/` – a large **wired** board (Raspberry Pi Pico 1 / RP2040, **QMK + VIA + Vial**): drop-in outline
  from a case CAD, ISO layout, GND pours + stitching. V2: diodes on the bottom, foam slit template, print PDF.
- `custom-q1-super-mini-nRF52840/` – the same drop-in as a **wireless** board (SuperMini nRF52840 + 2 × 74HC595, LiPo,
  SMA antenna, **ZMK**), with printed parts and case mods. V2: JST PH battery/LED connectors, PTC fuses on BAT+ and
  VBUS, diodes on the bottom, stab-wire clearance.
- Git commit `1c92788` and earlier: `custom-q1-rp2040/` was called `custom-q1-pico/` (firmware `nibell/custom_q1_pico`).
- Git commit `e7503be` – the removed `custom-q1-pico/tools/` pipeline (generators, router, schematic generator,
  firmware generator). Reference code only – extract it to a scratch folder, never commit it back:
  `git archive e7503be custom-q1-pico/tools | tar -x -C "$SCRATCH"`.

## Firmware stack = controller

The controller picked in the interview decides the firmware, and the board folder is named after it
(`custom-q1-<controller>`, `<name>-<controller>`):

| Controller | Folder like | Firmware | Template | Phase 7 |
|---|---|---|---|---|
| RP2040 (Raspberry Pi Pico 1, wired USB) | `custom-q1-rp2040` | QMK + VIA + Vial, `nibell/<snake>` | `custom-q1-rp2040`, `micropad4x4` | 7A |
| nRF52840 (SuperMini / nice!nano, Bluetooth + USB, battery) | `custom-q1-super-mini-nRF52840` | ZMK shield `<snake>` | `custom-q1-super-mini-nRF52840` | 7B |

Never mix them: no QMK/VIA/Vial for nRF52840 boards, no ZMK for RP2040 boards. `<snake>` = folder in lower snake_case
(`custom-q1-super-mini-nRF52840` → `custom_q1_super_mini_nrf52840`).

Work in phases. After each phase, verify it before moving on, and keep the user updated.

## Phase 1 – Interview

Ask **one question at a time**, each with your recommended answer (use the ask_user tool). Don't ask what you can find in
the repo. Resolve at least:

1. Controller (this picks the firmware stack, see the table above): RP2040 / Pico 1 wired (default) or nRF52840
   SuperMini wireless. Ask this first.
2. Board name: folder `kebab-case` ending in the controller (e.g. `numpad-rp2040`, `numpad-super-mini-nRF52840`),
   firmware `nibell/<snake>` (QMK) or shield `<snake>` (ZMK).
3. Layout: KLE JSON / ortho N×M / ISO or ANSI and size, or "drop-in for <keyboard>" (then: case CAD source – STEP/DXF –
   and a photo of the stock PCB).
4. Switches: MX soldered (`MX:MX_PCB_*`), MX hotswap (`Hotswap:*`), Choc (`Choc:*`/`Hotswap:Hotswap_Choc_*`).
5. Controller side/mounting (default: on pin headers, top side like micropad4x4; under the PCB for drop-ins like the
   Q1 boards). Wireless: battery size/place, power switch, antenna (case material – metal needs an external antenna).
6. Through-hole only (default, like both existing boards) or SMD allowed.
7. Part side. Drop-ins under a plate with plate foam default to **diodes and all other small parts on the bottom**;
   only parts that must be pressed or reached go on top (tacts, J1). This is how both Q1 V2 boards are built.
   Sandwich boards default to the top.
8. Wireless power (nRF52840): battery on a **JST PH 2.0 side-entry connector** (never soldered wires), a **PTC fuse** on
   battery + and on USB VBUS, a power switch, and off-board LEDs on a JST PH pigtail. Default: as in
   custom-q1-super-mini-nRF52840 V2.
9. Extras: rotary encoder(s), reset/boot tact switches, LEDs (default none), OLED.
10. Case: PCB sandwich like micropad4x4 (switch plate + PCB + bottom plate, M3) / stock case / none.
11. Firmware: RP2040 → QMK + VIA + Vial (default all three); nRF52840 → ZMK (+ ZMK Studio). Default keymap/layers.

Then write the plan (pin map, matrix, board size, file list) to the session plan and confirm it once with the user.

### Pin and matrix rules

- Matrix COL2ROW, one 1N4148 per key (`Components:Diode_DO-35` THT or `Components:Diode_SOD-123`).
- Square-ish matrix minimises pins: keys ≤ rows × cols. Pico has GP0–GP22 + GP26–GP28 usable. The SuperMini nRF52840
  has ~18 usable GPIOs (nice!nano pinout, `nice_nano//zmk`): for big matrices drive the columns with daisy-chained
  74HC595 on SPI (`zmk,gpio-595`) like custom-q1-super-mini-nRF52840. Avoid P0.09/P0.10 (NFC) and P1.01–P1.07 (bottom pads).
- Assign pins in the order they sit along the controller edge so traces don't cross
  (micropad4x4: cols GP2–GP5, rows GP10–GP13; custom-q1-rp2040: cols GP0–14, rows GP15–20, encoder GP21/22;
  custom-q1-super-mini-nRF52840: rows P0.31/P0.29/P0.02/P1.15/P1.13/P1.11, 595 SPI P0.17/P0.20/P0.22, encoder P0.24/P1.00).
- Never connect `3V3_EN`, `VSYS`, `RUN` or `ADC_VREF` to GND; unused pins get no-connect flags.
- Pick a new USB PID: check `../qmk_firmware/keyboards/nibell/*/keyboard.json`, `../via-keyboards/v3/nibell/*/*.json`,
  `../zmk-keyboard-nibell/boards/shields/*/*.conf` and the PIDs in `AGENTS.md`; VID is always `0x4C4E`.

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

### Drop-in fit rules (learned on the Q1 boards – check every one)

- **Stabilizer wires**: the wire (Ø1.6 mm, bottom ~0.8 mm above the PCB on the Q1) runs **over the stab screw-hole line**,
  not over the stem holes. Read it from the stab STEP. Nothing may sit in the wire band: no top-side part body within
  ±1.3 mm, and no top-side solder joint (that includes every bottom-mounted THT part) within ±2.5 mm of the wire.
  Check this with a script for every stab after placement and again after routing.
- **Parts on the bottom**: to flip a THT part but keep its holes, `Flip()` it, then try orientations 0/90/180/270 and
  `Move()` it until every pad number is back on its old position. Then check its body against everything else under the
  PCB, which is usually the controller: its **header plastic** (2.54 mm wide, centred on the pin row), USB connector
  and components. Leave ≥ 0.2 mm. custom-q1-rp2040 V2 had to move D19/D20 0.25 mm away from the Pico headers.
- **Case clearance**: load the case STEP/FCStd assembly and measure every part that is close to the case: the
  controller, battery, connectors, antenna and LEDs. Measure in Z too. If a hole has to go through the case, extend an
  existing cut-out when you can, so only one metal wall is drilled. Cut a foam slit or pocket for every bottom part
  (`3d/foam-cut.txt` + a 1:1 SVG template like `3d/foam-diode-slits.svg`: foam = PCB − outline origin, verified against
  every pad).
- Under-PCB controller: check its pins, the switch pins above it and the diode leads. All of them are trimmed flush.
  The README must say so.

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
   - **Footprints**: use KiCad's built-in library when the part exists there. Examples: `Package_DIP:DIP-16_W7.62mm`,
     `Capacitor_THT:C_Disc_*`, `Resistor_THT:R_Axial_DIN0207_*`, `Connector_JST:JST_PH_S2B-PH-K_1x02_P2.00mm_Horizontal`,
     `Fuse:Fuse_Bourns_MF-RHT050`, `Connector_PinHeader_2.54mm:*`. Use `extra/` only for keyboard-specific parts
     (switches, stabs, controllers, diodes).
   - Wireless power: battery + → PTC fuse (`F1`) → charger/BAT pin; USB VBUS → PTC fuse (`F2`). Battery and LED go on
     JST PH connectors with a `+` / pin-1 mark on the silkscreen. Put the polarity check in the build steps, because JST PH
     batteries are not standardised.
   - Silkscreen: back – board name, `v1.0 <year>`, `https://github.com/Nibell`, OSHW logo
     (`Symbol:OSHW-Logo2_14.6x12mm_SilkScreen`, ref `LOGO1`, board-only), controller pin names; diode side – `K` / band
     at the cathodes.
   - Replace `${EXTRA}/3dmodels/` with `${KIPRJMOD}/../extra/3dmodels/` in the saved file.
3. **Routing** – rows on F.Cu (horizontal), columns on B.Cu (vertical), 45° bends, 0.25 mm signal / 0.5 mm power,
   0.2 mm clearance. Small boards: route with a short script (straight row/column runs + fan-out to the controller,
   micropad4x4 is the model). Large boards: reuse `export.py` + `router.py` + `finish.py` from `e7503be`.
   Optional GND pours on both layers: then stitch them (`kfill.py` + `stitch.py`) until there is no isolated copper.
   Freerouting (`java -jar freerouting.jar -de b.dsn -do b.ses -mp 20`) gotchas:
   - `ImportSpecctraSES` replaces **all** tracks. Import a full route, never a partial reroute of locked tracks.
     Hand-place the few remaining segments instead.
   - It leaves dangling stubs. Run DRC with `--severity-all` and delete every `track_dangling` / `via_dangling`
     segment. Repeat until there are none, then check that `unconnected_items` is still 0. A stub can be the only
     link, so if it is, add a short track back.
   - Take `list(board.GetTracks())` once before removing items. Calling it again after a `Remove()` can crash SWIG.
4. **Schematic** – generate it from the board so it matches 1:1 (model: `gen_sch.py` in `e7503be`):
   symbols `extra:Placeholder_Keyswitch`, `extra:Placeholder_Diode`, `extra:MCU_Raspberry_Pi_Pico`,
   `extra:Placeholder_Switch`, `Device:RotaryEncoder_Switch`, global labels per net, `no_connect` on every unused
   controller pin, `PWR_FLAG` where a power net has no driver. Every footprint's `Footprint` field = its board FPID.
5. `<board>.kicad_pro` – copy `micropad4x4.kicad_pro`, rename, and set design rules (see `set_rules.py`).

### Gate (must pass before Phase 5)

```sh
$CLI sch erc --format json -o $SCRATCH/erc.json <board>/<board>.kicad_sch
$CLI pcb drc --refill-zones --schematic-parity --severity-all --format json -o $SCRATCH/drc.json <board>/<board>.kicad_pcb
```

ERC: 0 errors. DRC: 0 `unconnected_items`, 0 clearance/short/hole errors, 0 `schematic_parity`,
0 `track_dangling`/`via_dangling`, and the stabilizer-wire and bottom-part checks from Phase 3 pass. Courtyard overlaps
you have measured as physically fine are allowed; list them in the report. Other allowed warnings:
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

**1:1 paper print** `production/V<n>/print-1to1.pdf` (every board, so the user can test-fit before ordering):

1. Export two SVGs at scale 1, board area only, with real-size holes:
   - top: `$CLI pcb export svg --mode-single --layers Edge.Cuts,F.SilkS,F.Fab,F.Courtyard --sp --page-size-mode 2 --exclude-drawing-sheet --black-and-white --drill-shape-opt 2`
   - bottom: the same with `--mirror` and the `B.*` layers.
2. In a scratch venv, use `pymupdf` to place each SVG at 1:1:
   - on A3 landscape;
   - again as two A4 landscape tiles with 2 × 10 mm overlap and a red glue line.
3. Every page gets a header ("print at 100 % / Actual size"), a 100 mm scale bar and a 20 × 20 mm square.
4. Render a page and check that the page sizes are 420 × 297 mm / 297 × 210 mm.

**Revisions**: a change to built hardware goes in `production/V<n+1>/`. Keep the old folder, bump the silk version
(`v2.0`), and add a *Changes since V<n>* list to the README. Before anything is ordered, fixing in place is fine; say so.

## Phase 6 – README

Copy `micropad4x4/README.md` and keep **the same sections in the same order**: title, intro, image table
(`| Top | Bottom | 3D |`), Features, Getting Started, Specs, Repository Structure, What to buy, Ordering, Build order,
Firmware, 3D models, Schematic and libraries, Editing the PCB, License. Fill in real numbers from the board (size, holes,
pins, PID) – read them with pcbnew, don't guess. *What to buy* is a `| Qty | Part | Where |` table made from `bom.csv`
(PCB at JLCPCB, controller, every part with an AliExpress search link or shop) plus a line on what is reused from a stock
case; keep it in sync with `bom.csv`. Use metric units: wire in mm² (e.g. 0.14 mm²), never AWG. Board-specific subsections go under *Build order* or
*Editing the PCB*. Also add these subsections, like the Q1 boards:
- *Estimated cost* under *What to buy*: a `| Item | ≈ SEK | ≈ EUR |` table with packs, PCB ×5 incl. shipping + VAT, a total
  row and tools-if-missing. Say these are rough prices.
- *Paper test fit* under *Ordering*: how to print `print-1to1.pdf` and what to check.
- Foam / case-mod steps with the templates.
- Build steps that name the part side ("diodes on the **bottom**, trim leads flush on top"), the solder order (bottom parts
  before an under-PCB controller) and the battery polarity check.
- *Changes since V<n>* for a revision. Add the board to *Repository Structure* in the root `README.md`.

## Phase 7 – Firmware

Follow **7A** for RP2040 boards or **7B** for nRF52840 boards – never both.

### 7A – RP2040: QMK + VIA + Vial (template custom-q1-rp2040 / micropad4x4)

Sibling clones (fork under `Nibell` with `gh repo fork --clone` if missing, add `upstream` and block pushing to it with
`git remote set-url --push upstream no_push`; branches go to the fork only):
`../qmk_firmware` (qmk/qmk_firmware, `master`), `../qmk_userspace_via` (the-via/qmk_userspace_via, `main`),
`../via-keyboards` (the-via/keyboards, `master`), `../vial-qmk` (vial-kb/vial-qmk, `vial`).
In each: `git fetch upstream && git checkout -b nibell/<snake> upstream/<default branch>`.

Use `micropad4x4` (small) or `custom_q1_rp2040` (large, encoder, Mac/Win layers) as template in every repo
(`keyboards/nibell/<template>`, `v3/nibell/<template>`; custom_q1_rp2040 is on the `nibell/custom_q1_rp2040` branches
until it is merged):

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

### 7B – nRF52840: ZMK (template custom-q1-super-mini-nRF52840)

Details in "Wireless boards (ZMK)" in `docs/new-keyboard.md`. Tools: ZMK CLI (`uv tool install zmk`) and `../zmk-config`
(Nibell/zmk-config; if missing: `zmk init`, then set ZMK `main` in `config/west.yml` and the workflow, then
`zmk module add https://github.com/Nibell/zmk-keyboard-nibell main`). ZMK wants new keyboards as modules, so the shield goes in
the module `../zmk-keyboard-nibell` (Nibell/zmk-keyboard-nibell, branch `main`); there is no ZMK fork. Copy
`boards/shields/custom_q1_super_mini_nrf52840/` to `boards/shields/<snake>/` and rename the files:

| Path | Content |
|---|---|
| `boards/shields/<snake>/Kconfig.shield`, `Kconfig.defconfig` | `SHIELD_<SNAKE>`, keyboard name, `ZMK_KEYBOARD_NAME` (≤ 16 chars for BLE) |
| `…/<snake>.overlay`, `<snake>-layouts.dtsi` | kscan (rows, 595 columns or GPIO columns), encoder, LEDs, physical layout for ZMK Studio |
| `…/<snake>.keymap` | layers, BT/USB/output keys, `&soft_off`, Studio unlock, bootloader |
| `…/<snake>.conf` | USB/BT IDs (`CONFIG_USB_DEVICE_VID/PID/MANUFACTURER`, `CONFIG_BT_DIS_PNP_VID/PID`), soft-off, sleep, choice symbols |
| `…/<snake>.zmk.yml` | id, name, url to this repo's board folder, `requires: [pro_micro]` |
| `build.yaml` | add `nice_nano//zmk` + `<snake>` + `snippet: studio-rpc-usb-uart` |
| `README.md` | row in the shield table + keymap section |

Verify (all must pass):

```sh
cd ../zmk-keyboard-nibell
mkdir -p "$SCRATCH/zmkws"   # west workspace outside the repo (~4 GB)
docker run --rm -v "$SCRATCH/zmkws":/ws -v "$PWD/config":/ws/config:ro -v "$PWD":/ws/module:ro -w /ws zmkfirmware/zmk-build-arm:stable sh -c \
  "git config --global --add safe.directory '*'; [ -d .west ] || west init -l config; west update -n >/dev/null 2>&1; west zephyr-export >/dev/null; \
   west build -p -s zmk/app -d build -b nice_nano//zmk -S studio-rpc-usb-uart -- -DSHIELD=<snake> -DZMK_EXTRA_MODULES=/ws/module -DZMK_CONFIG=/ws/config && \
   grep -E 'USB_DEVICE_(VID|PID)|BT_DIS_PNP_(VID|PID)' build/zephyr/.config"
```

The `.config` must show VID `0x4C4E` and the new PID. Commit as `Nibell19 <nibell91@gmail.com>` (title like
`Add <snake> shield` + a body), **no Copilot/AI mention and no co-author trailer**, push `main`, and confirm the module's
**Build ZMK firmware** run is green. Then in `../zmk-config`: `zmk update`, `zmk keyboard add -k <snake> -c nice_nano@2.0.0//zmk`,
add `snippet: studio-rpc-usb-uart` to the new `build.yaml` entry (the zmk-config must use ZMK `main` in `config/west.yml` and
`build-user-config.yml@main` in `.github/workflows/build.yml`), commit (same author rules), push, confirm the run has the
`firmware` artifact with `<snake>-nice_nano-zmk.uf2`.
ZMK has no official module list. Add the board's entry to `../awesome-zmk` (fork `Nibell/awesome-zmk`, branch
`nibell/<snake>`, push to the fork only); open that PR and add the repo topics `zmk-module` / `zmk-keyboard` only after
the user has tested the hardware. Link the module and zmk-config in
the board README (*Firmware*).

## Phase 8 – Finish

1. Root `README.md` entry, board README firmware table (status QMK/VIA/Vial: "branch ready, PR after hardware test";
   ZMK: "builds, untested on hardware") and the *What to buy* table.
2. Re-run the Phase 4 gate; `git status` must show only the new board folder and the README change.
3. Commit in this repo (ask the user whether to add a Copilot co-author trailer – default none) and push.
4. Remove `$SCRATCH`.
5. Report: board summary (size, matrix, pins, PID), ERC/DRC result, files, firmware branches (QMK) or module +
   zmk-config commits (ZMK) + build results, and the user's remaining steps (order, build, test, photo → imgur, open
   the QMK/Vial/VIA PRs or the awesome-zmk PR + repo topics).
