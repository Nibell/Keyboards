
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

Mounting holes and the OSHW logo come from KiCad's standard libraries. 3D models are in `extra/3dmodels/`.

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

- Install [QMK Firmware](https://docs.qmk.fm/#/newbs).
- Build and flash the firmware for your microcontroller:

  ```bash
  qmk compile -kb nibell/micropad4x4 -km default
  qmk flash -kb nibell/micropad4x4 -km default
  ```

## License

MIT – see the repo [LICENSE](../LICENSE).
