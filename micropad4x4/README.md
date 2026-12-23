# Micropad 4x4 – 16-key macropad, Raspberry Pi Pico, through-hole only

A 4 × 4 macropad (16 keys) in a **PCB sandwich**: switch plate, PCB and bottom plate, all made as PCBs and held
together with M3 standoffs. The controller is a **Raspberry Pi Pico (RP2040)**. Every part is through-hole, so it is easy
to hand-solder. Use it for shortcuts, macros, a numpad or gaming.

| Top | Bottom | 3D |
|---|---|---|
| ![](images/render-top.png) | ![](images/render-bottom.png) | ![](images/render-iso.png) |

| Built | PCB |
|---|---|
| ![](images/micorpad4x4.jpg) | ![](images/micorpad4x4-pcb.jpg) |

## Features

- **Compact**: 4 × 4 grid of MX switches – shortcuts, macros, numpad or a mini gaming keyboard.
- **Through-hole only**: DO-35 diodes and the Pico on pin headers – easy to hand-solder, no SMD.
- **Raspberry Pi Pico 1** as controller, on pin headers on the top of the PCB next to the keys.
- **QMK / VIA / Vial firmware** (`nibell/micropad4x4`), detected automatically in VIA.
- **PCB sandwich case**: switch plate and bottom plate are made as PCBs too – no 3D printing needed.
- **Open Source Hardware** (MIT) – OSHW logo, name and Pico pin names on the silkscreen.

## Getting Started

```bash
git clone https://github.com/Nibell/Keyboards.git
cd Keyboards/micropad4x4
```

## Specs

| | |
|---|---|
| Layout | 4 × 4 ortho, 16 × 1u MX (QMK `LAYOUT_ortho_4x4`) |
| Controller | Raspberry Pi Pico 1 (RP2040), on pin headers on the top of the PCB, USB at the edge |
| Matrix | 4 × 4, COL2ROW, 1N4148 DO-35 per key (on the back) |
| Pins | COL0–3 = GP2–GP5, ROW0–3 = GP10–GP13 |
| USB | Pico micro-USB, VID `0x4C4E`, PID `0xFEED` |
| PCB | 2-layer, 1.6 mm, 122.4 × 89.1 mm, 6 × M3 holes |
| Plates | Switch plate 89.1 × 89.1 mm (4 × M3), bottom plate 122.4 × 89.1 mm (6 × M3), both 1.6 mm PCBs |
| Firmware | QMK / VIA / Vial: `nibell/micropad4x4` (see *Firmware*) |

## Repository Structure

- **`micropad4x4.kicad_pro/_pcb/_sch`**: KiCad 10 project, schematic (+ `micropad4x4-schematic.pdf`) and lib tables.
  The board file contains all three layers of the sandwich: switch plate, PCB and bottom plate.
  Footprints, symbols and 3D models come from the repo's shared `../extra` libraries.
- **`images/`**: photos of the finished macropad and KiCad renders.
- **`production/V2/`, `production/V3/`**: Gerbers + drill (JLCPCB-ready) per layer: `Top` = switch plate,
  `Middle` = PCB (+ `bom.csv`, `positions.csv`), `Bottom` = bottom plate. V3 is the latest.
- **`3d/`**: `micropad4x4.step/.glb` – all three layers with Pico, switches and diodes.

To make another board the same way, see [docs/new-keyboard.md](../docs/new-keyboard.md).

## What to buy

Everything is through-hole. PCB references: `production/V3/Middle/bom.csv`.

| Qty | Part | Where |
|---|---|---|
| 1 each | Switch plate, PCB, bottom plate (`production/V3/Top`, `Middle`, `Bottom`) | [JLCPCB](https://jlcpcb.com) (min. 5 pcs each) |
| 1 | Raspberry Pi Pico 1 (RP2040) | [Raspberry Pi resellers](https://www.raspberrypi.com/products/raspberry-pi-pico/) |
| 2 | 1×20 pin header 2.54 mm, male (often ships with the Pico) | [AliExpress](https://www.aliexpress.com/w/wholesale-2.54mm-pin-header-1x20.html) |
| 16 | MX-style switch, 3- or 5-pin | any keyboard shop |
| 16 | 1N4148 diode, DO-35 axial | [AliExpress](https://www.aliexpress.com/w/wholesale-1n4148-do-35.html) |
| 16 | 1u MX keycaps | any keyboard shop |
| – | M3 standoffs + M3 screws for the plate holes (4 switch plate, 6 PCB/bottom plate) | [AliExpress](https://www.aliexpress.com/w/wholesale-m3-standoff-kit.html) |


Upload the three zips in `production/V3/` (`Top`, `Middle`, `Bottom`) to JLCPCB as three separate orders with the
defaults: 2 layers, 1.6 mm, HASL or ENIG. Black solder mask looks best. No assembly service is needed.
See *What to buy* for the parts.

## Build order

1. **Diodes** on the back of the PCB, next to each switch; cathode band → square pad marked **K**. Trim the leads on the top.
2. **Pico** on 2 × 20 pin headers on the top of the PCB, chip side up, USB toward the edge: solder the headers to the Pico,
   put it in the PCB and solder the pins from the back.
3. **Flash the firmware** (see *Firmware*) and test each key by shorting the switch pads with tweezers.
4. Put the **switches** through the switch plate, press them into the PCB and solder them.
5. Screw the **bottom plate** on with M3 standoffs, then fit the keycaps.

## Firmware

The firmware is the QMK keyboard **`nibell/micropad4x4`** (VID `0x4C4E`, PID `0xFEED`):

| | Repo | Path | Status |
|---|---|---|---|
| QMK (`default` keymap) | [qmk/qmk_firmware](https://github.com/qmk/qmk_firmware/tree/master/keyboards/nibell/micropad4x4) | `keyboards/nibell/micropad4x4` | merged ([#24662](https://github.com/qmk/qmk_firmware/pull/24662)) |
| VIA keymap | [the-via/qmk_userspace_via](https://github.com/the-via/qmk_userspace_via/tree/main/keyboards/nibell/micropad4x4) | `keyboards/nibell/micropad4x4/keymaps/via` | merged ([#33](https://github.com/the-via/qmk_userspace_via/pull/33)) |
| VIA definition | [the-via/keyboards](https://github.com/the-via/keyboards/tree/master/v3/nibell/micropad4x4) | `v3/nibell/micropad4x4/micropad4x4.json` | merged ([#2376](https://github.com/the-via/keyboards/pull/2376)) |
| Vial | [vial-kb/vial-qmk](https://github.com/vial-kb/vial-qmk/tree/vial/keyboards/nibell/micropad4x4) | `keyboards/nibell/micropad4x4/keymaps/vial` | PR open ([#1060](https://github.com/vial-kb/vial-qmk/pull/1060)) |

Until the Vial PR is merged, the `vial` keymap is on the
[`nibell/micropad4x4`](https://github.com/Nibell/vial-qmk/tree/nibell/micropad4x4) branch of Nibell/vial-qmk.
VIA ([usevia.app](https://usevia.app)) detects the board automatically.

Install [QMK](https://docs.qmk.fm/#/newbs), then compile:

```sh
qmk compile -kb nibell/micropad4x4 -km default   # QMK
qmk compile -kb nibell/micropad4x4 -km via       # VIA (qmk_userspace_via as QMK userspace)
make nibell/micropad4x4:vial                     # Vial, in vial-qmk
```

Flash:

```sh
qmk flash -kb nibell/micropad4x4 -km default
```

Or flash manually:
1. Get into the bootloader in one of these ways:
   * hold **BOOTSEL** on the Pico while plugging it in;
   * press the top-right key (`QK_BOOT`) on the default keymap's base layer.
2. The Pico shows up as the drive `RPI-RP2`.
3. Copy the `.uf2` file onto it.

Default keymap:
* layer 0 (base): NumLock, `QK_BOOT`, keys to switch to the other layers, `1`–`4`, RShift, RCtrl;
* layer 1: numpad;
* layer 2: mini keyboard (Esc, 1–3, Tab, QWE, ASD, Ctrl, C, R, Space);
* layer 3: F1–F12, and a key back to the base layer.

Vial unlock combo: **top-left + top-right key**.

## 3D models

`3d/micropad4x4.step` / `.glb` is the whole sandwich with the Pico, switches and diodes.

```sh
kicad-cli pcb export step --subst-models -o 3d/micropad4x4.step micropad4x4.kicad_pcb
kicad-cli pcb export glb  --subst-models -o 3d/micropad4x4.glb  micropad4x4.kicad_pcb
kicad-cli pcb render --side top -o images/render-top.png micropad4x4.kicad_pcb
```

## Schematic and libraries

`micropad4x4.kicad_sch` is in sync with the board: ERC 0 errors (the unused Pico pins have no-connect flags) and the DRC
schematic-parity check reports 0 issues.

The project uses the shared libraries in this repo's `extra/` folder, through relative lib tables next to the project
(`${KIPRJMOD}/../extra/...`), so open it from inside a clone of the whole Keyboards repo:

| Part | Library |
|---|---|
| Key switches | `MX:MX_PCB_1.00u` (symbol `extra:Placeholder_Keyswitch`) |
| Diodes | `Components:Diode_DO-35` (symbol `extra:Placeholder_Diode`) |
| Pico | `MCU:Raspberry_Pi_Pico` (symbol `extra:MCU_Raspberry_Pi_Pico`) |

Mounting holes (H1–H16) and the OSHW logo come from KiCad's standard libraries. They are marked *board only*, so they
are not in the schematic.

## Editing the PCB

Open `micropad4x4.kicad_pro` in KiCad 10 and edit it by hand; the workflow is in [docs/new-keyboard.md](../docs/new-keyboard.md).
DRC: 0 unconnected, 0 clearance errors. The remaining warnings are cosmetic: silk over copper, and the copper fills on the
two plates, which have no net on purpose.

## License

The PCB and firmware are MIT licensed (see the repo [LICENSE](../LICENSE)).
