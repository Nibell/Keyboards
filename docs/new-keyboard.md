# Making a new keyboard PCB

A step-by-step workflow for adding a new board to this repo with KiCad and the shared `extra/` libraries.
[micropad4x4](../micropad4x4) and [custom-q1-rp2040](../custom-q1-rp2040) were made this way. At the end you have a KiCad project,
JLCPCB files, and QMK, VIA and Vial firmware.

An AI coding agent can do the same steps for you: see [AGENTS.md](../AGENTS.md) and the
[`new-keyboard` skill](../.github/skills/new-keyboard/SKILL.md) (in Copilot CLI: `/new-keyboard`).

## 0. Before you start

- Tools: KiCad 10, Docker (for building QMK) and the `gh` CLI.
- Clone this repo. The new board gets its own folder next to the others, for example `Keyboards/my-board/`.
- Decide on:
  - **layout** (KLE, ISO or ANSI)
  - **switch** (MX, Choc or hotswap)
  - **controller** (for example a Raspberry Pi Pico)
  - **through-hole or SMD**
  - **case**: the stock case (for a drop-in PCB) or your own.

## 1. Collect the inputs

| What | From |
|---|---|
| Key positions and sizes | [keyboard-layout-editor.com](https://www.keyboard-layout-editor.com) (KLE JSON), or the stock case/plate CAD |
| Board outline, screw holes, USB or daughterboard position | Case CAD (STEP/DXF), e.g. [Keychron hardware](https://github.com/Keychron/Keychron-Keyboards-Hardware-Design) |
| Encoder and stabilizer positions | Case or plate CAD |
| Photo of the real board | Use it to check ISO Enter, split keys and the bottom row before ordering |

For a **drop-in replacement**, measure the stock PCB or its CAD. The outline, holes and switch centres must match to within 0.1 mm.

## 2. Create the project

1. `File → New Project` → `Keyboards/my-board/my-board.kicad_pro`. The project files go at the folder root, like micropad4x4.
2. Add **project-specific** library tables with paths relative to the project, so the repo works on any computer
   (copy `fp-lib-table` and `sym-lib-table` from custom-q1-rp2040):
   - Footprints: `MX` → `${KIPRJMOD}/../extra/footprints/MX.pretty`. Add `Components`, `MCU`, `Stabilizer`, `Hotswap` and any others the same way.
   - Symbols: `extra` → `${KIPRJMOD}/../extra/symbols/extra.kicad_sym`.
3. Board setup (`File → Board Setup`): 2 layers, 1.6 mm. JLCPCB's minimums are fine: track and clearance 0.2 mm,
   via 0.6/0.3 mm. Use 0.25 mm for signal tracks and 0.5 mm for power.

## 3. Schematic

| Part | Symbol | Footprint |
|---|---|---|
| Key switch | `extra:Placeholder_Keyswitch` | `MX:MX_PCB_1.00u` (or `MX_PCB_2.00u`, `MX_PCB_6.25u`, `MX_PCB_ISOEnter`, `Hotswap:…`, `Choc:…`) |
| Diode | `extra:Placeholder_Diode` | `Components:Diode_DO-35` (through-hole) or `Components:Diode_SOD-123` (SMD) |
| Pico | `extra:MCU_Raspberry_Pi_Pico` | `MCU:Raspberry_Pi_Pico` or `MCU:Raspberry_Pi_Pico_Flipped` (see the note below) |
| Reset/boot button | `extra:Placeholder_Switch` | KiCad `Button_Switch_THT:SW_PUSH_6mm` or similar |
| Encoder | KiCad `Device:RotaryEncoder_Switch` | KiCad `Rotary_Encoder:RotaryEncoder_Alps_EC11E-Switch_Vertical_H20mm` |

1. **Matrix**: one switch and one diode per key, wired **COL2ROW**: current flows column → switch → diode → row,
   with the diode cathode on the row.
   - Keep to at most 8 rows and about 16 columns.
   - Rows, columns, encoder and extras together must fit the controller's free pins.
2. Use **global labels** (`ROW0`, `COL0`, …) instead of wires across the sheet. This keeps it readable, and the net names match the board.
3. An encoder push button can sit in the matrix like any other key. Encoder A and B need their own pins; C goes to GND.
4. **Pin plan**: write it down before routing, for example `COL0–14 = GP0–14, ROW0–5 = GP15–20, ENC = GP21/22`.
   Assign pins in the order they sit along the controller's edge so the traces don't cross.
5. Do **not** connect unused Pico pins to GND:
   - `3V3_EN` to GND turns the regulator off.
   - `VSYS` to GND shorts the supply.

   Give them a no-connect flag instead.
6. Add `PWR_FLAG` on VBUS and GND, then run **ERC** (`Inspect → Electrical Rules Checker`) until it reports 0 errors.
7. `Tools → Annotate`, then `Tools → Update PCB from Schematic` (F8).

> **Pico footprint:** the `MCU:Raspberry_Pi_Pico*` footprints have SMD castellation pads as well as the holes.
> On the `_Flipped` variant (Pico chip-side down), each SMD pad lands on the *opposite* pin's hole and shorts it
> (pin 1 ↔ 40, and so on). To use it, delete the SMD and SWD pads on the board copy and never run "Update footprint from library"
> on that part (custom-q1-rp2040 does this). Flash over USB (BOOTSEL); SWD is not needed.

## 4. Placement

1. Set the grid to the key pitch: **19.05 mm** for MX, or **18 × 17 mm** for Choc. Use `Place → Grid Origin` at the top-left key.
2. Place each switch on its key centre:
   - x = column units × 19.05 mm and y = row units × 19.05 mm. A 1.5u key is centred at +0.75u.
   - Rotate 2u+ footprints so the stabilizer sits under the key.
   - For a drop-in, copy the centres from the stock CAD.
3. Put each diode next to its switch, all in the same orientation (cathode toward the row trace). This makes them easier to solder and check.
   On a drop-in with plate foam, put the THT diodes on the **bottom** (`F` flips them; keep the same holes). Solder them
   from the top and trim the leads flush. Cut a slit for each one in the case foam (`3d/foam-diode-slits.svg`).
   Keep diode bodies ≥ 0.2 mm from bottom parts such as the controller header plastic.
   - **Stabilizer wires** run over the stab screw-hole line. Keep top-side solder joints ±2.5 mm and top-side bodies
     ±1.3 mm away from the wire.
   - Wireless boards: put the battery and LEDs on JST PH 2.0 connectors, and a PTC fuse on battery + and on USB VBUS.
     Prefer KiCad's built-in footprints for these.
4. Controller: place it where the case has room. For a Pico under the PCB, check its height against the bottom case and the foam.
   Point USB toward the case opening or a daughterboard header.
5. Draw the outline on `Edge.Cuts` (import the DXF from the case CAD with `File → Import → Graphics`).
   Then add the screw holes (`MountingHole:MountingHole_2.2mm_M2` for M2) and the plate and stabilizer clearances.
6. Check in 3D (`Alt+3`) that switches, encoder and controller don't collide with the case.

## 5. Routing

1. **Rows on F.Cu (horizontal), columns on B.Cu (vertical).** This way the matrix routes with almost no vias.
2. Route the controller side first, fanning out from the controller pins in pin order.
3. Use 45° corners only (`Preferences → PCB Editor → Interactive Routing`: *Walk around*, 45°).
4. Route USB D+ and D− as a short, equal-length pair (90 Ω differential if it is long).
5. **Ground**:
   - Add a GND zone over the whole board on **both** layers (`Add Filled Zone`, net GND, clearance 0.3 mm).
   - Stitch the two layers together with GND vias every 10–15 mm and in every isolated copper island.
   - Fill (`B`). The DRC report lists any isolated copper; make sure no zone piece is left without a via.
6. Run **DRC** with *Test for parity between PCB and schematic* enabled, and report all severities. Target: **0 unconnected,
   0 clearance errors, 0 parity errors, 0 dangling tracks or vias**. Autorouters leave stubs; delete them, then check
   unconnected again.
   Silkscreen overlaps and courtyards inside switches are cosmetic.

## 6. Silkscreen

- Front:
  - key names or references next to each switch
  - a `K` or band at each diode cathode (on the diode side)
  - `+` and pin-1 marks.
- Back:
  - name, version, date
  - `github.com/Nibell/Keyboards`
  - licence (MIT)
  - Open Source Hardware logo (KiCad `Symbol:OSHW-Logo2_*`)
  - controller pin names next to the header.
- To place JLCPCB's order number yourself, put `JLCJLCJLCJLC` on the back silkscreen and pick *Specify a location* when ordering.

## 7. Production files

```sh
mkdir -p production/V1 images 3d /tmp/gerbers
kicad-cli pcb export gerbers -o /tmp/gerbers/ -l F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts my-board.kicad_pcb
kicad-cli pcb export drill   -o /tmp/gerbers/ --excellon-separate-th --generate-map --map-format gerberx2 my-board.kicad_pcb
(cd /tmp/gerbers && zip -q - *) > production/V1/my-board.zip
kicad-cli sch export bom -o production/V1/bom.csv my-board.kicad_sch
kicad-cli sch export pdf -o my-board-schematic.pdf my-board.kicad_sch
kicad-cli pcb render --side top    -o images/render-top.png    my-board.kicad_pcb
kicad-cli pcb render --side bottom -o images/render-bottom.png my-board.kicad_pcb
kicad-cli pcb export step --subst-models -o 3d/my-board.step my-board.kicad_pcb
```

On macOS, `kicad-cli` is at `/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli` (or under `~/Applications`).
Upload the zip to JLCPCB (2 layers, 1.6 mm, HASL or ENIG). Before paying, open it in JLCPCB's Gerber viewer and check every layer.
A new revision goes in `production/V2/`. Keep the old folder, bump the silk version and list *Changes since V1* in the README.

Also add `production/V<n>/print-1to1.pdf`: the top and the mirrored bottom view at 1:1 (A3 + A4 tiles) with a 100 mm
scale bar. Print it at 100 % and lay it in the case before ordering.

## 8. Firmware (QMK, VIA, Vial)

- **Name**: `nibell/<board>`, for example `nibell/custom_q1_rp2040`.
- **USB IDs**: VID **`0x4C4E`** for every board and a **new PID** for each one (micropad4x4 = `0xFEED`, custom_q1_rp2040 = `0x5131`, custom_q1_super_mini_nrf52840 = `0x5132`).
  VIA identifies the board by VID + PID.
- **Forks**: fork these and clone them next to this repo (in `Git/github/`):
  - `qmk/qmk_firmware`
  - `the-via/qmk_userspace_via`
  - `the-via/keyboards`. Name the fork `via-keyboards`, because `keyboards` clashes with this repo.
  - `vial-kb/vial-qmk`
- **Branches**: one per board, named `nibell/<board>`.

### QMK – `qmk_firmware/keyboards/nibell/<board>/`

| File | Contents |
|---|---|
| `keyboard.json` | `manufacturer "nibell"`, maintainer, processor `RP2040`, bootloader `rp2040`, USB VID/PID, `diode_direction COL2ROW`, `matrix_pins`, encoder, features, layouts (matrix + x/y/w/h per key) |
| `config.h`, `keyboard.c` | Only if needed (e.g. double-tap reset, a Mac/Win switch) |
| `keymaps/default/keymap.c` | Default keymap |
| `readme.md` | Copy `keyboards/nibell/micropad4x4/readme.md`: image (imgur), Keyboard Maintainer, Hardware Supported, Hardware Availability (link here), make example, bootloader section |

Every `.c` and `.h` file starts with:

```c
// Copyright <year> Linus Nibell (@Nibell)
// SPDX-License-Identifier: GPL-2.0-or-later
```

Build and lint in Docker, so no local toolchain is needed:

```sh
cd qmk_firmware
docker run --rm -v "$PWD":/qmk_firmware -w /qmk_firmware qmkfm/qmk_cli sh -c \
  "git config --global --add safe.directory '*'; qmk git-submodule; \
   qmk lint -kb nibell/<board> --strict && qmk compile -kb nibell/<board> -km default"
```

`qmk lint --strict` must pass. It typically complains about options that repeat a default, such as `debounce: 5`,
`bootmagic.matrix [0,0]` and `dynamic_keymap.layer_count 4`. Remove them.

### VIA

- **Keymap**: `qmk_userspace_via/keyboards/nibell/<board>/keymaps/via/`
  - `keymap.c`
  - `rules.mk` with `VIA_ENABLE = yes`, plus `ENCODER_MAP_ENABLE = yes` if the board has an encoder.
  - Build from `qmk_firmware` with the docker command above, adding
    `-v "$PWD/../qmk_userspace_via":/qmk_userspace -e QMK_USERSPACE=/qmk_userspace` and using `-km via`.
- **Definition**: `via-keyboards/v3/nibell/<board>/<board>.json`
  - Fields: `name`, `vendorId`, `productId`, `matrix`, `layouts.keymap`.
  - `layouts.keymap` is KLE rows with `"row,col"` for each key. Encoder positions are `"0,0\n\n\n\n\n\n\n\n\ne"` and `"0,1\n…\ne"`.
  - Validate with `npm ci --ignore-scripts && npx prettier --write v3/nibell/<board> && npx tsx scripts/build-all.ts`.
- **Test before merge**: in VIA, enable *Settings → Show Design tab* and load the JSON.

### Vial – `vial-qmk/keyboards/nibell/<board>/`

Branch from `vial`. Use the same files as QMK, plus `keymaps/vial/`:

- `keymap.c`
- `rules.mk` with `VIA_ENABLE = yes` and `VIAL_ENABLE = yes`
- `vial.json`: the VIA `layouts` block
- `config.h` with a random 8-byte `VIAL_KEYBOARD_UID` and an unlock combo.

Build with `make git-submodule && make nibell/<board>:vial` in the same Docker image.

### Pull requests

1. Build the board, then test **every key, the encoder and every switch** on the real hardware.
2. Put a photo on imgur and link it in `readme.md`.
3. Open the **QMK** PR (`[Keyboard] Add nibell/<board>`, target `master`) and the **Vial** PR (target `vial`).
4. Once QMK has merged, open the **VIA keymap** and **VIA definition** PRs. VIA only accepts boards that are already in QMK.
5. Link the firmware from the board's README (see custom-q1-rp2040 → *Firmware*).

### Wireless boards (ZMK)

A wireless board (nRF52840, e.g. SuperMini / nice!nano) uses **ZMK** instead of QMK/VIA/Vial. Example:
[custom-q1-super-mini-nRF52840](../custom-q1-super-mini-nRF52840). Not yet hardware-tested.

- **Module** (ZMK wants new keyboards as [modules](https://zmk.dev/docs/features/modules), not in ZMK itself):
  [Nibell/zmk-keyboard-nibell](https://github.com/Nibell/zmk-keyboard-nibell), cloned to `../zmk-keyboard-nibell`.
  One module for all boards; `zephyr/module.yml` sets `board_root: .`.
- **Shield**: `boards/shields/<shield>/` with `Kconfig.shield`, `Kconfig.defconfig`, `<shield>.overlay`,
  `<shield>-layouts.dtsi` (physical layout for ZMK Studio), `<shield>.keymap`, `<shield>.conf`, `<shield>.zmk.yml`.
  The shield ID is the board folder in snake_case. Add a row to the module README table.
- **USB/BT IDs** go in `<shield>.conf` (`CONFIG_USB_DEVICE_VID/PID/MANUFACTURER`, `CONFIG_BT_DIS_PNP_VID/PID`):
  ZMK's own Kconfig defaults win over `Kconfig.defconfig`. Choice symbols (e.g. `EC11_TRIGGER_GLOBAL_THREAD`) also
  have to be set in `.conf`.
- **Shift registers** (74HC595 for extra columns): `zmk,gpio-595` on SPI; keep VCC on (`EXT_POWER` disabled + GPIO hog)
  so a key can wake the board.
- **Module CI**: `build.yaml` (`nice_nano//zmk`, snippet `studio-rpc-usb-uart`, plus `settings_reset`) and
  `config/west.yml` (ZMK `main`) build every shield with ZMK's `build-user-config.yml`.
- **Your firmware**: [Nibell/zmk-config](https://github.com/Nibell/zmk-config), cloned to `../zmk-config`, made with
  [ZMK CLI](https://github.com/zmkfirmware/zmk-cli) (`uv tool install zmk`, then `zmk init`). The module is added with
  `zmk module add https://github.com/Nibell/zmk-keyboard-nibell main`; `zmk update` pulls a new module commit.
  Add a board with `zmk keyboard add -k <shield> -c nice_nano@2.0.0//zmk` (copies the keymap and `.conf` to `config/`
  for local changes), then add `snippet: studio-rpc-usb-uart` and a `settings_reset` entry to `build.yaml`.
  ZMK `main` is needed for `nice_nano//zmk`, but `zmk init` pins `v0.3`: set `revision: main` in `config/west.yml` and
  `build-user-config.yml@main` in `.github/workflows/build.yml` (the v0.3 workflow fails on `//` board names).
- **Publish**: ZMK has no official module list and takes no new keyboards, so there is no ZMK fork or PR. After a hardware
  test: add the GitHub topics `zmk-module` and `zmk-keyboard` to the module repo, and open the prepared PR to the community
  list [awesome-zmk](https://github.com/mctechnology17/awesome-zmk) from `../awesome-zmk` (fork `Nibell/awesome-zmk`,
  branch `nibell/<board_snake_case>`, entry under "Projects using ZMK closed-source or not upstreamed").

## 9. Board README

Copy the structure of [micropad4x4](../micropad4x4/README.md) or [custom-q1-rp2040](../custom-q1-rp2040/README.md):

- renders and features
- specs: layout, controller, matrix, pin map
- repository structure
- **what to buy**: table with qty, part and where to buy (+ what is reused from a stock case), from `bom.csv`
- estimated cost (SEK + EUR)
- ordering, paper test fit and build order (part side, polarity checks)
- changes since the previous version
- firmware
- licence.

Add the board to *Repository Structure* in the root [README](../README.md).

## Checklist

- [ ] ERC 0 errors; DRC 0 unconnected, 0 clearance and 0 parity errors
- [ ] No floating copper; both GND layers stitched
- [ ] Unused controller pins left unconnected (not GND)
- [ ] Footprints checked against a photo or the real case (ISO Enter, bottom row, holes, USB)
- [ ] No dangling tracks or vias
- [ ] Stabilizer wires clear; bottom parts clear the controller and case; foam slits match
- [ ] Wireless: fuses on BAT+ and VBUS, JST battery polarity checked
- [ ] Paper print test-fitted in the case
- [ ] Gerbers checked in JLCPCB's viewer
- [ ] Firmware: `qmk lint --strict` passes; `default`, `via` and `vial` compile
- [ ] Board built and tested before opening the PRs
