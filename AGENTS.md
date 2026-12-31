# Agent instructions – Keyboards

Open-source keyboard PCBs made in KiCad 10, one folder per board. Humans follow [docs/new-keyboard.md](docs/new-keyboard.md).
**To create a new keyboard, use the `new-keyboard` skill: [.github/skills/new-keyboard/SKILL.md](.github/skills/new-keyboard/SKILL.md).**

## Repo layout (every board folder looks like `micropad4x4/` and `custom-q1-rp2040/`)

```
<board>/
  <board>.kicad_pro / .kicad_pcb / .kicad_sch / .kicad_prl
  <board>-schematic.pdf
  fp-lib-table, sym-lib-table      relative: ${KIPRJMOD}/../extra/...
  images/                          render-top.png, render-bottom.png, render-iso.png (+ photos)
  production/V<n>/                 <board>.zip (Gerbers + drill), bom.csv
  3d/                              <board>.step, <board>.glb
  README.md                        same sections as micropad4x4/README.md
extra/                             shared footprints, symbols, 3D models (ScottoKicad-based)
docs/                              human guides
```

- No generator scripts are committed (no `tools/`). Generate in a scratch folder and commit only the outputs.
- `.gitignore` and `LICENSE` (MIT) live at the repo root only.
- Add every new board to *Repository Structure* in the root `README.md`.
- Metric units in docs and BOMs (the builder is in Sweden): wire cross-sections in mm² (e.g. 0.14 mm²), never AWG.

## Rules

- KiCad 10 file format. Use the libraries in `extra/` (`MX`, `Components`, `MCU`, `Stabilizer`, `Hotswap`, symbols in `extra`)
  through project lib tables, plus KiCad's standard libraries. Never use absolute paths or `${EXTRA}`.
- Quality gates before committing a board: ERC 0 errors, DRC 0 unconnected / 0 clearance / 0 schematic-parity errors.
  Mounting holes and logos are *board only*. Unused controller pins get no-connect flags – never GND (`3V3_EN`, `VSYS`).
- Firmware is named `nibell/<board_snake_case>`. USB VID `0x4C4E` for all boards; each board gets a new, unused PID
  (taken: `0xFEED` micropad4x4, `0x5131` custom_q1_rp2040, `0x5132` custom_q1_super_mini_nrf52840).
- Firmware lives in sibling clones next to this repo (`../qmk_firmware`, `../qmk_userspace_via`, `../via-keyboards`,
  `../vial-qmk`, all forks under `Nibell`), on a branch `nibell/<board_snake_case>`.
  Wireless (ZMK) boards: ZMK module `../zmk-keyboard-nibell` (Nibell/zmk-keyboard-nibell, branch `main`), shield in
  `boards/shields/<board_snake_case>/`; built for use by `../zmk-config` (Nibell/zmk-config, made with ZMK CLI).
  No ZMK fork: new keyboards go in the module.
- **Commits and PRs in the firmware repos must not mention Copilot or AI and must not have a co-author trailer.**
  Author: `Nibell19 <nibell91@gmail.com>`. Don't open upstream PRs before the user has built and tested the hardware,
  unless the user says so.
- Don't redistribute third-party (e.g. Keychron) CAD geometry; `**/3d/with-stock-parts/` is gitignored.
