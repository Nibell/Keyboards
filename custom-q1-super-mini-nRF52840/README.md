# Custom Q1 SuperMini nRF52840 – Keychron Q1 V2 ISO, wireless ZMK, through-hole only

A wireless drop-in replacement PCB for the **Keychron Q1 V2 (knob version)**. It has a **Nordic/Swedish ISO** layout and only
**through-hole** parts on a bare 2-layer PCB (no assembly service). The controller is a **SuperMini nRF52840**
(nice!nano v2 clone) running **ZMK** over Bluetooth and USB-C, with a LiPo battery, an external SMA antenna and a status LED.

It reuses the stock case, plate, foams, gaskets, stabilizers, knob/encoder and the stock USB-C + Mac/Win daughterboard
with its cable. The Mac/Win switch becomes the power switch.

The wired sibling is [custom-q1-rp2040](../custom-q1-rp2040) (Raspberry Pi Pico, QMK/VIA/Vial).

> **Not yet tested on hardware.** Not affiliated with or endorsed by Keychron. "Compatible with Keychron Q1 V2." This repo
> contains no Keychron design files (see *3D models*).

| Top | Bottom | 3D |
|---|---|---|
| ![](images/render-top.png) | ![](images/render-bottom.png) | ![](images/render-iso.png) |

## Features

- **Drop-in**: stock Q1 V2 knob outline, screw holes, switch/stab/encoder positions.
- **Through-hole only**: 1N4148 DO-35 diodes, 2 × 74HC595 DIP-16, tact switch, headers. Easy to hand-solder.
- **Wireless**: SuperMini nRF52840 under the PCB, ZMK, 5 Bluetooth profiles + USB, ZMK Studio, battery % in the OS.
- **External antenna**: the SuperMini's chip antenna is swapped for a U.FL pigtail to an SMA bulkhead in the back wall
  (the aluminium case blocks the chip antenna).
- **LiPo 603450** (~1000 mAh) in a 3D-printed tray in a window cut in the case floor, charged over the stock USB-C.
- **Status LED** next to the antenna, at the same height as the USB-C port and the Mac/Win switch.

## Specs

| | |
|---|---|
| Layout | ISO 83 keys (75%), Q1 V2 knob: 2u Backspace, ISO Enter, 1.25u LShift + `<`, 6.25u space |
| Controller | SuperMini nRF52840 (normal ceramic-antenna version, chip antenna removed), under the PCB beside the spacebar |
| Matrix | 6 × 15, COL2ROW. Rows on GPIO, 15 columns from two daisy-chained 74HC595 on SPI |
| Pins | ROW0–5 = P0.31, P0.29, P0.02, P1.15, P1.13, P1.11; 595 SER/SRCLK/RCLK = P0.17/P0.20/P0.22; encoder A/B = P0.24/P1.00; LED = P0.06 |
| USB | Stock USB-C daughterboard → J1 → J2 → USB-C male plug breakout in the SuperMini's USB-C port |
| Power | 1S LiPo → J3 (B+/B−). Battery − goes through the Mac/Win switch (J1 pin 5) = power switch |
| PCB | 2-layer, 1.6 mm, GND pour on both layers with stitching vias, ~310.5 × 126.9 mm |
| Firmware | ZMK shield `custom_q1_super_mini_nrf52840`, USB `4C4E:5132` (see *Firmware*) |

## Repository Structure

- **`custom-q1-super-mini-nRF52840.kicad_pro/_pcb/_sch`**: KiCad 10 project, schematic (+ PDF) and lib tables
  (shared `../extra` libraries, like custom-q1-rp2040).
- **`images/`**: renders.
- **`production/V1/`**: `custom-q1-super-mini-nRF52840.zip` (Gerbers + drill, JLCPCB-ready), `bom.csv`, DRC/ERC reports.
- **`3d/`**: `custom-q1-super-mini-nRF52840.step/.glb` (PCB with SuperMini, 595s, diodes; no Keychron geometry),
  `foam-cut.txt` (foam cuts **and case mods**), `print/` (printed parts, STEP + STL).

## Ordering

Upload `production/V1/custom-q1-super-mini-nRF52840.zip` to JLCPCB with the defaults: 2 layers, 1.6 mm, HASL or ENIG,
no assembly. Pick "Specify a location" for the order number. Parts: `production/V1/bom.csv`.

## Printed parts (`3d/print/`)

| Part | Use |
|---|---|
| `battery-tray` | Holds the 603450 cell in the floor window; its roof stays under the PCB |
| `battery-lid` | Flush, replaceable lid under the case |
| `template-floor-window` | Lies on the case floor; scribe the 68 × 40 mm battery window |
| `template-back-drill` | Clamps on the outside of the top case back wall; guide for the SMA and LED holes |

PETG or ASA, 0.2 mm layers, 4 walls.

## Case mods

All measurements and steps are in [`3d/foam-cut.txt`](3d/foam-cut.txt):

1. **Battery window** in the floor (chain-drill + file, or mill), tray glued in, lid underneath.
2. **SMA + LED holes** in the top case back wall, right of the USB-C / Mac/Win recess, with `template-back-drill`:
   SMA 5.7 mm tapped 1/4"-36 UNS, LED 3.1 mm (flangeless 3 mm LED).
3. **Back pad**: trim 18 mm off the soft pad behind the back wall for the coax and LED wires.
4. **Foam cut-outs** for the SuperMini, 595s, battery tray and wires.

## Build order

1. **Antenna mod on the SuperMini** (the only fine soldering): desolder the ceramic chip antenna, cut the U.FL end
   off the pigtail and solder the 1.13 mm coax: centre conductor → RF feed pad, braid → the GND pad next to it.
   Keep the stripped part < 2 mm. Glue/tape the coax to the board as strain relief.
2. **Diodes** on the top side (cathode band → square pad). Trim everything above U1/U2/U3 flush.
3. **Under the PCB**: U2/U3 74HC595 (notch = square pad), C1/C2, R1, then the SuperMini on its pin headers,
   parts and USB-C facing down, ~0.5 mm gap (slide the plastic spacer off). Kapton over trimmed pins above it.
4. **RESET tact** (SW83) on top. Double-tap = UF2 bootloader.
5. **USB-C plug breakout** in the SuperMini's port, 4 short wires to J2 (V+, D−, D+, G).
6. **Encoder** from the top.
7. **Stock cable to J1** (identify each wire with a multimeter, as in custom-q1-rp2040):

   | J1 pin | Signal | | J1 pin | Signal |
   |---|---|---|---|---|
   | 1 | VBUS | | 2 | GND |
   | 3 | D+ | | 4 | D− |
   | 5 | Mac/Win wire = **battery −** | | 6 | VCC (3.3 V) |
   | 7 | GND | | 8 | VBUS |

   The Mac/Win switch connects its wire (J1 pin 5, battery −) to GND, so it switches the battery. If on/off is reversed,
   just flip the switch the other way – the position doesn't matter to the firmware.
8. **Battery** to J3 (B+, B−), **LED** to J4 (long leg → A), **SMA bulkhead** in the case, coax along the route
   in `foam-cut.txt` with slack so the top case can be lifted off.
9. Stabs on the plate, plate + foam on the PCB, **switches** last.

### Power and charging

- Mac/Win switch **on** = battery connected. **Off** = battery fully disconnected (storage/travel).
- The battery charges from the stock USB-C **only while the switch is on**. With the switch off and USB plugged in it
  still works as a wired keyboard.
- With the switch on, hold **Fn+Del** for 2 s to turn the keyboard off (soft-off); any key turns it on again. It also
  goes to deep sleep after 30 min idle. Both still charge on USB.

## Firmware

ZMK shield **`custom_q1_super_mini_nrf52840`** (board `nice_nano//zmk`, VID `0x4C4E`, PID `0x5132`), in the
[Nibell/zmk](https://github.com/Nibell/zmk/tree/nibell/custom_q1_super_mini_nrf52840) fork of
[zmkfirmware/zmk](https://github.com/zmkfirmware/zmk):

| | Repo | Path | Status |
|---|---|---|---|
| ZMK shield | [Nibell/zmk](https://github.com/Nibell/zmk) branch `nibell/custom_q1_super_mini_nrf52840` | `app/boards/shields/nibell/custom-q1-super-mini-nRF52840/` | branch ready, untested on hardware |

Download: Actions → **Build nibell keyboards** → `custom_q1_super_mini_nrf52840-nice_nano-zmk` (and
`settings_reset-nice_nano-zmk`). Double-tap RESET (or Fn+Esc), copy the `.uf2` to the drive.

Keymap (like the stock Q1, set the OS layout to **Swedish**):
- Win layer by default, Fn+M = Mac, Fn+W = Win.
- Fn+1..5 = Bluetooth profile, Fn+0 = clear profile, Fn+U = USB, Fn+B = Bluetooth.
- Knob = volume (Fn + knob = brightness). Caps Lock lights the status LED.
- ZMK Studio: Fn+Backspace unlocks, then https://zmk.studio over USB.

## 3D models

`3d/custom-q1-super-mini-nRF52840.step/.glb` is the bare PCB assembly. Assemblies with Keychron's case, plate, keycaps
and foams (built locally in `3d/with-stock-parts/`, gitignored) are not redistributed because of Keychron's license.

## Editing the PCB

Open `custom-q1-super-mini-nRF52840.kicad_pro` in KiCad 10 from inside a clone of the whole repo. The workflow is in
[docs/new-keyboard.md](../docs/new-keyboard.md). Remaining DRC items are cosmetic (silk overlaps, J1/J3 courtyards
under switches by design, a few GND pads with one thermal spoke); 0 unconnected, 0 clearance errors.

## License

MIT (see the repo [LICENSE](../LICENSE)). Keychron and Q1 are trademarks of Keychron.
