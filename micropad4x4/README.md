
# Micropad 4x4 Keyboard

![Micropad 4x4](https://raw.githubusercontent.com/Nibell/Keyboards/refs/heads/main/micropad4x4/images/micorpad4x4.jpg)

## Features

- **Compact Design**: A 4x4 grid for 16 keys, perfect for shortcuts, macros, or gaming inputs.
- **Customizable Firmware**: Fully programmable using popular firmware like [QMK](https://qmk.fm/) or [VIA](https://usevia.app/).
- **Ease of Assembly**: Designed with hobbyists in mind; the build process is straightforward.
- **Versatile Use Cases**: Ideal for productivity software, video editing, music production, or gaming.
- **Open Source Hardware**: Modify the design to suit your specific needs.


## Repository Structure

- **`micropad4x4.kicad_pro/_pcb/_sch`**: KiCad 10 project with the schematic (also as `micropad4x4-schematic.pdf`) and lib tables.
  The board file contains all three sandwich layers: top plate, PCB and bottom plate.
- **`production/`**: Gerber and production files, one folder per layer (`Top`, `Middle` = the PCB, `Bottom`) for each revision.
- **`images/`**: photos of the finished macropad and KiCad renders (`render-top/bottom/iso.png`).
- **`3d/`**: `micropad4x4.step` / `.glb` – the whole board with Pico, switches and diodes.

## Schematic and libraries

The project uses the shared libraries in this repo's `extra/` folder through relative lib tables next to the project
(`${KIPRJMOD}/../extra/...`), so open it from inside a clone of the whole Keyboards repo:

| Part | Library |
|---|---|
| Key switches | `MX:MX_PCB_1.00u` (symbol `extra:Placeholder_Keyswitch`) |
| Diodes | `Components:Diode_DO-35` (symbol `extra:Placeholder_Diode`) |
| Pico | `MCU:Raspberry_Pi_Pico` (symbol `extra:MCU_Raspberry_Pi_Pico`) |

Mounting holes and the OSHW logo come from KiCad's standard libraries and are marked *board only* (not in the schematic).
3D models are in `extra/3dmodels/`. ERC: 0 errors (unused Pico pins have no-connect flags). DRC: 0 unconnected,
0 schematic-parity issues; the remaining warnings are silk-over-copper and the plates' unconnected copper fills.

To regenerate the 3D model and renders:

```sh
kicad-cli pcb export step --subst-models -o 3d/micropad4x4.step micropad4x4.kicad_pcb
kicad-cli pcb export glb  --subst-models -o 3d/micropad4x4.glb  micropad4x4.kicad_pcb
kicad-cli pcb render --side top -o images/render-top.png micropad4x4.kicad_pcb
```

See [docs/new-keyboard.md](../docs/new-keyboard.md) for the full workflow.


## Getting Started

### 1. Clone the Repository

To get started, clone the repository to your local machine:

```bash
git clone https://github.com/Nibell/Keyboards.git
cd Keyboards/micropad4x4
```

### 2. Gather Components

You’ll need:

- **PCB**: Fabricate the PCB using the provided Gerber files.
- **Microcontroller**: Raspberry Pi Pico.
- **Switches**: 16 mechanical switches of your choice.
- **Keycaps**: A 4x4 set.

### 3. Flash Firmware

| Firmware | Where | Status |
|---|---|---|
| QMK | [`keyboards/nibell/micropad4x4`](https://github.com/qmk/qmk_firmware/tree/master/keyboards/nibell/micropad4x4) | merged ([#24662](https://github.com/qmk/qmk_firmware/pull/24662)) |
| VIA keymap | [`qmk_userspace_via`](https://github.com/the-via/qmk_userspace_via/tree/main/keyboards/nibell/micropad4x4) | merged ([#33](https://github.com/the-via/qmk_userspace_via/pull/33)) |
| VIA definition | [`v3/nibell/micropad4x4`](https://github.com/the-via/keyboards/tree/master/v3/nibell/micropad4x4) | merged ([#2376](https://github.com/the-via/keyboards/pull/2376)) – detected automatically in [usevia.app](https://usevia.app) |
| Vial | [`vial-qmk`](https://github.com/vial-kb/vial-qmk/tree/vial/keyboards/nibell/micropad4x4) | PR open ([#1060](https://github.com/vial-kb/vial-qmk/pull/1060)) – adds the `vial` keymap |

Matrix: COL2ROW, columns GP2–GP5, rows GP10–GP13. USB VID `0x4C4E`, PID `0xFEED`.

Until the Vial PR is merged, the `vial` keymap is on the
[`nibell/micropad4x4`](https://github.com/Nibell/vial-qmk/tree/nibell/micropad4x4) branch of Nibell/vial-qmk.

Install [QMK](https://docs.qmk.fm/#/newbs), then compile:

```bash
qmk compile -kb nibell/micropad4x4 -km default   # QMK
qmk compile -kb nibell/micropad4x4 -km via       # VIA (qmk_userspace_via as QMK userspace)
make nibell/micropad4x4:vial                     # Vial, in vial-qmk
```

Flash:

```bash
qmk flash -kb nibell/micropad4x4 -km default
```

Or flash manually: hold **BOOTSEL** on the Pico while plugging it in (or press the top-right key, `QK_BOOT`, on the
default keymap), then copy the `.uf2` file to the `RPI-RP2` drive.

Vial unlock combo: **top-left + top-right key**.

## License

MIT – see the repo [LICENSE](../LICENSE).
