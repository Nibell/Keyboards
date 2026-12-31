# Custom Q1 PCB – Keychron Q1 V2 ISO, Raspberry Pi Pico, through-hole only

A drop-in replacement PCB for the **Keychron Q1 V2 (knob version)**. It has a **Nordic/Swedish ISO** layout and uses only
**through-hole** parts. The controller is a **Raspberry Pi Pico (RP2040)**. There are no LEDs and no SMD parts: every part is solder-through-a-hole.

It reuses everything else from the stock keyboard: the case, plate, foams, gaskets, stabilizers, knob/encoder and the stock
USB-C + Mac/Win daughterboard with its cable.

Inspired by [nathantsai1/normalpad](https://github.com/nathantsai1/normalpad). The outline, mounting holes and switch
positions come from Keychron's published CAD
([Keychron-Keyboards-Hardware-Design](https://github.com/Keychron/Keychron-Keyboards-Hardware-Design)).

> Not affiliated with or endorsed by Keychron. "Compatible with Keychron Q1 V2." This repo contains no Keychron design
> files. The assemblies that use their geometry are regenerated locally from your own download (see *3D models*).

| Top | Bottom | 3D |
|---|---|---|
| ![](images/render-top.png) | ![](images/render-bottom.png) | ![](images/render-iso.png) |

## Features

- **Drop-in**: stock Q1 V2 knob outline, screw holes, switch/stab/encoder positions – reuse the case, plate, foams and daughterboard.
- **Through-hole only**: diodes, tact switches, headers – easy to hand-solder, 0 SMD pads.
- **Raspberry Pi Pico 1** as controller, mounted under the PCB.
- **QMK / VIA / Vial firmware** (`nibell/custom_q1_rp2040`) with stock-like Mac/Win layers and knob = volume.
- **Clean 2-layer routing**: rows on the top layer, columns on the bottom, 45° corners; solid GND on both layers stitched with ~360 vias.
- **Open Source Hardware** (MIT) – logo, credits and Pico pin names on the back silkscreen, key names on the front.

## Getting Started

```bash
git clone https://github.com/Nibell/Keyboards.git
cd Keyboards/custom-q1-rp2040
```

## Specs

| | |
|---|---|
| Layout | ISO 83 keys (75%), Q1 V2 knob: 2u Backspace, ISO Enter, 1.25u LShift + `<`, 6.25u space |
| Controller | Raspberry Pi Pico 1 (RP2040, non-W), mounted under the PCB, chip side facing the PCB, 3.0 mm gap |
| Matrix | 6 × 15, COL2ROW, 1N4148 DO-35 per key (83 incl. encoder push) |
| Pins | COL0–14 = GP0–14, ROW0–5 = GP15–20, encoder A/B = GP21/GP22, Mac/Win = GP26 |
| USB | Stock USB-C daughterboard → J1 → Pico TP2/TP3 (D−/D+). The Pico micro-USB still works too |
| PCB | 2-layer, 1.6 mm, GND pour on both layers tied together with stitching vias (no floating copper), 0 SMD pads, DRC clean (0 unconnected, 0 clearance errors) |
| Firmware | QMK / VIA / Vial: `nibell/custom_q1_rp2040` (see *Firmware*) |

## Repository Structure

- **`custom-q1-rp2040.kicad_pro/_pcb/_sch`**: KiCad 10 project, schematic (+ `custom-q1-rp2040-schematic.pdf`) and lib tables.
  Footprints, symbols and 3D models come from the repo's shared `../extra` libraries.
- **`images/`**: renders of the PCB and PCBA.
- **`production/V2/`**: `custom-q1-rp2040.zip` (Gerbers + drill, JLCPCB-ready), `bom.csv`, DRC/ERC reports,
  `print-1to1.pdf` (1:1 paper print for test fitting).
  `production/V1/` is the previous revision (diodes on top), kept for reference.
- **`3d/`**: `custom-q1-rp2040.step/.glb` – this PCB with Pico, headers, diodes and tacts (no Keychron geometry);
  `foam-cut.txt` – where to trim the stock foams; `foam-diode-slits.svg` – 1:1 template for the diode slits.

To make another board the same way, see [docs/new-keyboard.md](../docs/new-keyboard.md).

## What to buy

Everything is through-hole. Full list with references: `production/V2/bom.csv`.

| Qty | Part | Where |
|---|---|---|
| 1 | PCB (`production/V2/custom-q1-rp2040.zip`) | [JLCPCB](https://jlcpcb.com) (min. 5 pcs) |
| 1 | Raspberry Pi Pico (RP2040, **not** Pico W / Pico 2) | [Raspberry Pi resellers](https://www.raspberrypi.com/products/raspberry-pi-pico/) |
| 2 | 1×20 pin header 2.54 mm, male (often ships with the Pico) | [AliExpress](https://www.aliexpress.com/w/wholesale-2.54mm-pin-header-1x20.html) |
| 83 | 1N4148 diode, DO-35 axial (buy 100) | [AliExpress](https://www.aliexpress.com/w/wholesale-1n4148-do-35.html) |
| 2 | 6 × 3.5 mm tact switch, THT 2-pin, ~4.3 mm tall (RESET, BOOT) | [AliExpress](https://www.aliexpress.com/w/wholesale-6x3.5-tact-switch-2pin.html) |
| – | 0.14 mm² wire or thinner (Pico test points), 0.5 mm shim/Kapton | any |

Reused from the stock Q1 V2: case, plate, foams, gaskets, stabilizers, encoder + knob, USB-C/Mac-Win daughterboard +
cable, screws, keycaps and the **82 switches** (desolder them from the stock PCB, or buy new 3- or 5-pin MX switches).
Optional: a new EC11E encoder with a 20 mm shaft instead of desoldering the stock one.

### Estimated cost

Rough prices in SEK and EUR (1 EUR ≈ 11.5 SEK), including VAT and shipping to Sweden. Most parts come in packs, so there are spares.

| Item | ≈ SEK | ≈ EUR |
|---|---|---|
| PCB, JLCPCB 5 pcs (310 × 127 mm, 2 layers), incl. shipping + VAT | 400–600 | 35–52 |
| Raspberry Pi Pico (RP2040) | 50–70 | 4.5–6 |
| 1×20 pin headers (often included with the Pico) | 0–15 | 0–1.5 |
| 1N4148 (100-pack) | 20–30 | 2–3 |
| Tact switches (pack) | 15–20 | 1.5–2 |
| Thin wire, Kapton | 0–50 | 0–4.5 |
| **Total** | **≈ 500–800** | **≈ 45–70** |
| Optional: new EC11E encoder, 20 mm shaft | + 20–40 | + 2–3.5 |

The PCB is the largest cost, and JLCPCB's minimum order is 5 boards. Share the order with friends to make it cheaper.

## Ordering

Upload `production/V2/custom-q1-rp2040.zip` to JLCPCB with the defaults: 2 layers, 1.6 mm, HASL or ENIG. **Black solder mask** is recommended (looks like the micropad4x4).
Pick "Specify a location" for the order number – the `JLCJLCJLCJLC` text on the back marks the spot. Board size is about 310.5 × 126.9 mm.
No assembly service is needed. See `production/V2/bom.csv` for the parts.

### Paper test fit (before ordering)

Print `production/V2/print-1to1.pdf` at **100 % / Actual size** (not "fit to page") and check that the scale bar
measures 100 mm. Page 1 is the top view on A3; pages 2–3 are the same view as two A4 tiles (overlap them on the red
line and tape). Pages 4–6 are the mirrored bottom view (Pico, diodes) in the same layout. Cut out the outline, then lay it on
the plate and in the case. Check the screw holes, stab holes, the knob, J1 and the Pico pocket.

## Build order

1. **Desolder the encoder** from the stock PCB, or use a new EC11E with a 20 mm shaft.
2. **Diodes** on the **bottom side**, lying flat (cathode band → square pad, as on the bottom silk). Solder them from
   the top and **trim the leads flush** (the switches sit there). D19, D20 and D21 sit right at the Pico's edge, so keep
   them flat against the PCB. Solder all the diodes before the Pico.
3. **Tact switches** RESET and BOOT on the top side. They line up with the plate openings and can be pressed with a
   pin through the plate.
4. **Pico**:
   1. Solder 2 × 20 pin headers to the Pico, long pins toward the PCB.
   2. Put the Pico chip-side up against the PCB bottom on the headers, with a 0.5 mm shim between the plastic and the PCB so the gap is 3.0 mm.
   3. Solder the pins from the top and trim them flush on top. Also trim the header stubs under the Pico flush.
5. **Wire the Pico test points** with thin (0.05–0.14 mm²) wire to the pads next to it:
   * Pico **TP3 → DP** pad, Pico **TP2 → DM** pad (USB data to J1 / stock USB-C)
   * Pico **TP6 → BOOT** pad (BOOT tact on the PCB)

   Keep the D+/D− wires short and the same length.
6. **Encoder** from the top.
7. Fit the **stabs** to the plate, put the plate + plate foam on the PCB, and solder the **switches** last.

### J1 – stock daughterboard cable

| J1 pin | Signal | | J1 pin | Signal |
|---|---|---|---|---|
| 1 | VBUS | | 2 | GND |
| 3 | D+ | | 4 | D− |
| 5 | MAC/WIN (GP26) | | 6 | 3V3 |
| 7 | GND | | 8 | VBUS |

The stock 7-wire cable has no published pinout. **Identify each wire with a multimeter** against the USB-C connector on
the daughterboard (VBUS, GND, D+, D−) and against the Mac/Win slide switch. Then solder the wires to the J1 pads.

* J1 VBUS goes straight to the Pico VBUS pin (40), which is also the micro-USB 5 V, and D+/D− are shared with the
  micro-USB. **Never plug in the USB-C and the Pico micro-USB at the same time.**
* **Mac/Win switch:** wire its common pin to MAC/WIN (GP26) and one throw to GND. If Mac/Win reads backwards, swap the throw.
  Firmware: switch to GND = Windows layers.

### Foams

The stock foams are reused. `3d/foam-cut.txt` lists the small cut-outs:
* the bottom foams need a pocket for the Pico and a ~9 × 3 mm slit per diode (print
  [`3d/foam-diode-slits.svg`](3d/foam-diode-slits.svg) at 100 % as a template);
* the plate foam needs ISO openings and holes for the two tacts and J1 (or leave it out).

### Changes since V1

- Diodes moved to the bottom side (same holes, same firmware). D19/D20 moved 0.25 mm away from the Pico headers.
  The plate foam no longer needs diode slits; the case foam gets slits instead (`3d/foam-diode-slits.svg`).
- Silk "v2.0".

## Firmware

The firmware is the QMK keyboard **`nibell/custom_q1_rp2040`** (VID `0x4C4E`, PID `0x5131`), in the same places as the
[micropad4x4](../micropad4x4):

| | Repo | Path | Status |
|---|---|---|---|
| QMK (`default` keymap) | [qmk/qmk_firmware](https://github.com/qmk/qmk_firmware) | `keyboards/nibell/custom_q1_rp2040` | branch ready, PR after hardware test |
| VIA keymap | [the-via/qmk_userspace_via](https://github.com/the-via/qmk_userspace_via) | `keyboards/nibell/custom_q1_rp2040/keymaps/via` | branch ready, PR after QMK merge |
| VIA definition | [the-via/keyboards](https://github.com/the-via/keyboards) | `v3/nibell/custom_q1_rp2040/custom_q1_rp2040.json` | branch ready, PR after QMK merge |
| Vial | [vial-kb/vial-qmk](https://github.com/vial-kb/vial-qmk) | `keyboards/nibell/custom_q1_rp2040/keymaps/vial` | branch ready, PR after hardware test |

Until those are merged, the same files are on the `nibell/custom_q1_rp2040` branch of
[Nibell/qmk_firmware](https://github.com/Nibell/qmk_firmware/tree/nibell/custom_q1_rp2040),
[Nibell/qmk_userspace_via](https://github.com/Nibell/qmk_userspace_via/tree/nibell/custom_q1_rp2040),
[Nibell/via-keyboards](https://github.com/Nibell/via-keyboards/tree/nibell/custom_q1_rp2040) and
[Nibell/vial-qmk](https://github.com/Nibell/vial-qmk/tree/nibell/custom_q1_rp2040).
Before VIA lists the board, load the definition JSON in VIA's *Design* tab.

Install [QMK](https://docs.qmk.fm/#/newbs), then compile:

```sh
qmk compile -kb nibell/custom_q1_rp2040 -km default   # QMK
qmk compile -kb nibell/custom_q1_rp2040 -km via       # VIA (qmk_userspace_via as QMK userspace)
make nibell/custom_q1_rp2040:vial                     # Vial, in vial-qmk
```

Flash:

```sh
qmk flash -kb nibell/custom_q1_rp2040 -km default
```

Or flash manually:
1. Get into the bootloader in one of these ways:
   * hold **BOOT** and tap **RESET**;
   * double-tap **RESET**;
   * hold **Esc** while plugging in.
2. The Pico shows up as the drive `RPI-RP2`.
3. Copy the `.uf2` file onto it.

Keymap (like the stock Q1):
* layers MAC_BASE / MAC_FN / WIN_BASE / WIN_FN, picked by the Mac/Win switch;
* knob = volume (Fn + knob = brightness), knob press = mute.

Set your OS keyboard layout to **Swedish**: the firmware sends standard ISO positions, so Å/Ä/Ö/`<` print correctly.
Vial unlock combo: **Esc + Del**.

To change the firmware, edit the files directly in the `nibell/custom_q1_rp2040` branches listed above.

## 3D models

`3d/custom-q1-rp2040.step` is the bare assembly: the PCB with Pico, headers, diodes and tacts.

```sh
kicad-cli pcb export step --subst-models --component-filter 'D*,SW83,SW84,J1,TP*' custom-q1-rp2040.kicad_pcb -o 3d/custom-q1-rp2040.step
```

Assemblies with Keychron's stock case, plate, keycaps and foams are not redistributed here because of Keychron's license.

## Schematic and libraries

`custom-q1-rp2040.kicad_sch` is in sync with the board: ERC 0 errors, and the
DRC schematic-parity check only reports the Pico's three SWD pins, which have no pads on the board (see below).

The project uses the shared libraries in this repo's `extra/` folder, through relative lib tables next to the project
(`${KIPRJMOD}/../extra/...`), so open it from inside a clone of the whole Keyboards repo:

| Part | Library |
|---|---|
| Key switches | `MX:MX_PCB_1.00u` (symbol `extra:Placeholder_Keyswitch`) |
| Diodes | `Components:Diode_DO-35` (symbol `extra:Placeholder_Diode`) |
| Pico | `MCU:Raspberry_Pi_Pico_Flipped` (symbol `extra:MCU_Raspberry_Pi_Pico`) |

Everything else (tact switches, encoder, header, test points, mounting holes) comes from KiCad's standard libraries.

> **Pico footprint:** the board copy of `Raspberry_Pi_Pico_Flipped` has its SMD castellation pads and the three SWD pads
> removed. In the library footprint each SMD pad overlaps the opposite pin's hole when mounted this way (pin 1 ↔ 40 etc.),
> and the SWD pads collide with a switch. KiCad therefore reports a footprint/library mismatch on U1 –
> **do not "Update footprint from library" on U1**, it would bring the shorts back. SWD is not needed: flash over USB (BOOTSEL).

## Editing the PCB

Open `custom-q1-rp2040.kicad_pro` in KiCad 10 and edit it by hand; the workflow is in [docs/new-keyboard.md](../docs/new-keyboard.md).
Footprint positions come from the Keychron CAD and were checked against a real Q1 V2 ISO board.
Rows are on F.Cu, columns on B.Cu, GND pours on both layers with stitching vias.
Remaining DRC warnings are cosmetic (silk overlaps, the Pico courtyard under the switches by design,
and a few GND pads with one thermal spoke).

### Why some Pico pins are not grounded

Every unused copper area is GND. The unused Pico pins are deliberately left unconnected:
GP27, GP28, ADC_VREF, **3V3_EN** (tying it to GND turns the Pico's 3.3 V regulator off) and **VSYS** (GND here would short
the supply).

## License

The PCB and firmware are MIT licensed (see the repo [LICENSE](../LICENSE)). Keychron and Q1 are trademarks of Keychron.
