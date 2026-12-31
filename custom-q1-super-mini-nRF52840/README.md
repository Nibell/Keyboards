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
  The cell **plugs in** (JST PH 2.0) and can be unplugged through the tray lid.
- **PTC fuses** (resettable, 0.5 A) on battery + and on USB VBUS.
- **Status LED** next to the antenna, at the same height as the USB-C port and the Mac/Win switch.

## Specs

| | |
|---|---|
| Layout | ISO 83 keys (75%), Q1 V2 knob: 2u Backspace, ISO Enter, 1.25u LShift + `<`, 6.25u space |
| Controller | SuperMini nRF52840 (normal ceramic-antenna version, chip antenna removed), under the PCB beside the spacebar |
| Matrix | 6 × 15, COL2ROW. Rows on GPIO, 15 columns from two daisy-chained 74HC595 on SPI |
| Pins | ROW0–5 = P0.31, P0.29, P0.02, P1.15, P1.13, P1.11; 595 SER/SRCLK/RCLK = P0.17/P0.20/P0.22; encoder A/B = P0.24/P1.00; LED = P0.06 |
| USB | Stock USB-C daughterboard → J1 → J2 → USB-C male plug breakout in the SuperMini's USB-C port |
| Power | 1S LiPo → J3 (JST PH 2.0) → F1 (PTC 0.5 A) → B+. Battery − goes through the Mac/Win switch (J1 pin 5) = power switch. USB VBUS → F2 (PTC 0.5 A) → SuperMini |
| PCB | 2-layer, 1.6 mm, GND pour on both layers with stitching vias, ~310.5 × 126.9 mm |
| Firmware | ZMK shield `custom_q1_super_mini_nrf52840`, USB `4C4E:5132` (see *Firmware*) |

## Repository Structure

- **`custom-q1-super-mini-nRF52840.kicad_pro/_pcb/_sch`**: KiCad 10 project, schematic (+ PDF) and lib tables
  (shared `../extra` libraries, like custom-q1-rp2040).
- **`images/`**: renders.
- **`production/V2/`**: `custom-q1-super-mini-nRF52840.zip` (Gerbers + drill, JLCPCB-ready), `bom.csv`, DRC/ERC reports,
  `print-1to1.pdf` (1:1 paper print for test fitting).
  `production/V1/` is the previous revision (soldered battery wires, no fuses), kept for reference.
- **`3d/`**: `custom-q1-super-mini-nRF52840.step/.glb` (PCB with SuperMini, 595s, diodes; no Keychron geometry),
  `foam-cut.txt` (foam cuts **and case mods**), `print/` (printed parts, STEP + STL).

## What to buy

Everything on the PCB is through-hole. Full list with references: `production/V2/bom.csv`.

| Qty | Part | Where |
|---|---|---|
| 1 | PCB (`production/V2/custom-q1-super-mini-nRF52840.zip`, bare, no assembly) | [JLCPCB](https://jlcpcb.com) (min. 5 pcs) |
| 1 | SuperMini nRF52840 (nice!nano v2 clone, normal ceramic-antenna version) + 2 × 12 pin headers | [AliExpress](https://www.aliexpress.com/w/wholesale-supermini-nrf52840.html) |
| 2 | 74HC595 shift register, DIP-16 (SN74HC595N) | [AliExpress](https://www.aliexpress.com/w/wholesale-74hc595n-dip16.html) |
| 83 | 1N4148 diode, DO-35 axial (buy 100) | [AliExpress](https://www.aliexpress.com/w/wholesale-1n4148-do-35.html) |
| 2 | 100 nF ceramic capacitor, 2.5 mm pitch | [AliExpress](https://www.aliexpress.com/w/wholesale-100nf-ceramic-capacitor-104.html) |
| 1 | 1 kΩ resistor, 1/4 W axial | [AliExpress](https://www.aliexpress.com/w/wholesale-1k-resistor-1-4w.html) |
| 1 | 6 × 3.5 mm tact switch, THT 2-pin, ~4.3 mm tall (RESET) | [AliExpress](https://www.aliexpress.com/w/wholesale-6x3.5-tact-switch-2pin.html) |
| 1 | 3 mm flangeless LED, any colour | [AliExpress](https://www.aliexpress.com/w/wholesale-3mm-led-flat-top.html) |
| 1 | JST PH 2.0 2-pin pre-crimped pigtail, 10 cm (for the LED) | [AliExpress](https://www.aliexpress.com/w/wholesale-jst-ph-2.0-2pin-cable.html) |
| 2 | JST PH 2.0 2-pin **side-entry** header, THT (JST S2B-PH-K-S) – J3 battery, J4 LED | [AliExpress](https://www.aliexpress.com/w/wholesale-s2b-ph-k-s.html) |
| 2 | PTC resettable fuse 0.5 A hold, radial 5.1 mm, ≤ 7.4 × 12.7 × 3 mm (Bourns MF-RHT050 or Littelfuse RXEF050) | [AliExpress](https://www.aliexpress.com/w/wholesale-mf-rht050.html) |
| 1 | USB-C **male plug** breakout, 4 pads (VBUS/D−/D+/GND), max 10 mm wide / 3 mm thick | [AliExpress](https://www.aliexpress.com/w/wholesale-usb-type-c-male-plug-breakout-4p.html) |
| 1 | 1S LiPo **603450** (6 × 34 × 50 mm, ~1000 mAh) with protection PCB and a **JST PH 2.0** plug | [AliExpress](https://www.aliexpress.com/w/wholesale-603450-lipo-jst-ph-2.0.html) |
| 1 | U.FL (IPEX1) → SMA **female** bulkhead pigtail, 1.13 mm coax, 15–20 cm, long thread | [AliExpress](https://www.aliexpress.com/w/wholesale-ipex-to-sma-female-pigtail-1.13.html) |
| 1 | 2.4 GHz SMA **male** stub antenna, 2–3 dBi (SMA, not RP-SMA) | [AliExpress](https://www.aliexpress.com/w/wholesale-2.4ghz-sma-antenna-stub.html) |
| – | 5.7 mm drill + 1/4"-36 UNS tap, 3.1 mm drill, Kapton tape, 0.05–0.14 mm² wire | any |
| – | 3D prints from `3d/print/` (PETG or ASA) | own printer / print service |

Reused from the stock Q1 V2: case, plate, foams, gaskets, stabilizers, encoder + knob, USB-C/Mac-Win daughterboard +
cable (the Mac/Win switch becomes the power switch), screws, keycaps and the **82 switches** (desolder them from the
stock PCB, or buy new 3- or 5-pin MX switches).

### Estimated cost

Rough prices in SEK and EUR (1 EUR ≈ 11.5 SEK), including VAT and shipping to Sweden. Most parts come in packs, so there are spares.

| Item | ≈ SEK | ≈ EUR |
|---|---|---|
| PCB, JLCPCB 5 pcs (310 × 127 mm, 2 layers), incl. shipping + VAT | 400–600 | 35–52 |
| SuperMini nRF52840 | 40–70 | 3.5–6 |
| 74HC595 DIP-16 (10-pack) | 20–30 | 2–3 |
| 1N4148 (100-pack) | 20–30 | 2–3 |
| 100 nF caps + 1 kΩ resistor (packs) | 20–30 | 2–3 |
| Tact switch (pack) | 15–20 | 1.5–2 |
| 3 mm flangeless LED (pack) | 10–20 | 1–2 |
| JST PH 2.0 side-entry headers + pre-crimped pigtails (packs) | 40–70 | 3.5–6 |
| PTC fuses 0.5 A (pack) | 20–30 | 2–3 |
| USB-C male plug breakout | 15–25 | 1.5–2 |
| LiPo 603450 with JST PH plug | 60–100 | 5–9 |
| U.FL → SMA bulkhead pigtail + 2.4 GHz SMA stub antenna | 40–80 | 3.5–7 |
| 3D prints (filament) | 10–20 | 1–2 |
| **Total** | **≈ 700–1 100** | **≈ 60–95** |
| Tools if missing: 1/4"-36 UNS tap, 5.7 + 3.1 mm drills, Kapton | + 150–300 | + 13–26 |

The PCB is the largest cost, and JLCPCB's minimum order is 5 boards. Share the order with friends to make it cheaper.

## Ordering

Upload `production/V2/custom-q1-super-mini-nRF52840.zip` to JLCPCB with the defaults: 2 layers, 1.6 mm, HASL or ENIG,
no assembly. Pick "Specify a location" for the order number. Parts: `production/V2/bom.csv`.

### Paper test fit (before ordering)

Print `production/V2/print-1to1.pdf` at **100 % / Actual size** (not "fit to page") and check that the scale bar
measures 100 mm. Page 1 is the top view on A3; pages 2–3 are the same view as two A4 tiles (overlap them on the red
line and tape). Pages 4–6 are the mirrored bottom view (U1, U2/U3, J3/J4, F1/F2, diodes) in the same layout. Cut out
the outline, then lay it on the plate and in the case. Check the screw holes, stab holes, the knob, J1 and the
battery window.

## Printed parts (`3d/print/`)

| Part | Use |
|---|---|
| `battery-tray` | Holds the 603450 cell in the floor window; its roof stays under the PCB. The plug bay at its left end sits under J3 |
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
4. **Foam cut-outs** for the SuperMini, 595s, fuses, J4, battery tray and wires, plus a 9 × 3 mm slit per diode
   (print [`3d/foam-diode-slits.svg`](3d/foam-diode-slits.svg) at 100 % as a template). Plate foam: cut holes for
   SW83 and J1 (the only parts on top), or leave it out.

## Build order

1. **Antenna mod on the SuperMini** (the only fine soldering): desolder the ceramic chip antenna, cut the U.FL end
   off the pigtail and solder the 1.13 mm coax: centre conductor → RF feed pad, braid → the GND pad next to it.
   Keep the stripped part < 2 mm. Glue/tape the coax to the board as strain relief.
2. **Diodes** on the bottom side, lying flat (cathode band → square pad, as on the bottom silk). Trim the leads flush
   on top (switches sit there) and above U1/U2/U3.
3. **Under the PCB**: U2/U3 74HC595 (notch = square pad), C1/C2, R1, J3/J4 (JST PH, openings as on the silk),
   F1/F2 (PTC fuses: bend them flat onto their silk outline, ~3 mm high), then the SuperMini on its pin headers,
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
8. **Battery polarity check** before plugging in (JST PH batteries are not standardised): hold the plug as it will go
   into J3 and measure its contacts with a multimeter – **+** must meet J3's **+** pin (square pad, silk "+").
   If reversed, swap the two crimps in the plug (lift the latches with a needle). Then plug the battery into J3
   through the tray's plug bay. **LED**: solder the PH pigtail to the LED (long leg on the wire that lands on J4 **A**),
   heat-shrink, plug into J4. **SMA bulkhead** in the case, coax along the route
   in `foam-cut.txt` with slack so the top case can be lifted off.
9. Stabs on the plate, plate + foam on the PCB, **switches** last.

### Power and charging

- Mac/Win switch **on** = battery connected. **Off** = battery fully disconnected (storage/travel).
- The battery charges from the stock USB-C **only while the switch is on**. With the switch off and USB plugged in it
  still works as a wired keyboard.
- With the switch on, hold **Fn+Del** for 2 s to turn the keyboard off (soft-off); any key turns it on again. It also
  goes to deep sleep after 30 min idle. Both still charge on USB.

### Changes since V1

- J3 battery: JST PH 2.0 side-entry connector at the left end of the battery tray (was two solder pads).
- J4 LED: JST PH 2.0 connector + pigtail (was two solder pads).
- F1 (battery +) and F2 (USB VBUS): 0.5 A PTC fuses, laid flat.
- `battery-tray` has a plug bay under J3; the battery-wire foam cut-out is gone, F1/F2/J4 cut-outs changed.
- Diodes moved to the bottom side (same holes): no plate-foam slits; the case foam gets slits instead
  (`3d/foam-diode-slits.svg` template).
- U1, U2/U3, C1/C2 and D77 moved so that no solder joint or part sits under the spacebar stabilizer wire
  (it runs over the screw-hole line). The foam cut-outs for U1 and the 595s changed to match.
- Silk "v2.0". Same firmware, same USB ID.

## Firmware

ZMK shield **`custom_q1_super_mini_nrf52840`** (board `nice_nano//zmk`, VID `0x4C4E`, PID `0x5132`), in the ZMK module
[Nibell/zmk-keyboard-nibell](https://github.com/Nibell/zmk-keyboard-nibell):

| | Repo | Path | Status |
|---|---|---|---|
| ZMK module | [Nibell/zmk-keyboard-nibell](https://github.com/Nibell/zmk-keyboard-nibell) | `boards/shields/custom_q1_super_mini_nrf52840/` | builds, untested on hardware |
| ZMK config | [Nibell/zmk-config](https://github.com/Nibell/zmk-config) | `config/custom_q1_super_mini_nrf52840.keymap` / `.conf` | builds |

Own zmk-config with [ZMK CLI](https://github.com/zmkfirmware/zmk-cli) (ZMK `main`):

```sh
zmk module add https://github.com/Nibell/zmk-keyboard-nibell main
zmk keyboard add -k custom_q1_super_mini_nrf52840 -c nice_nano@2.0.0//zmk
```

Then add `snippet: studio-rpc-usb-uart` to the entry in `build.yaml`. A new `zmk init` config uses ZMK `v0.3`: change it to
`main` in `config/west.yml` and in `.github/workflows/build.yml` (`build-user-config.yml@main`).

Download: zmk-config Actions → latest run → `firmware` (`custom_q1_super_mini_nrf52840-nice_nano-zmk.uf2` and
`settings_reset-nice_nano-zmk.uf2`). Double-tap RESET (or Fn+Esc), copy the `.uf2` to the drive.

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
[docs/new-keyboard.md](../docs/new-keyboard.md). Remaining DRC items are cosmetic (silk overlaps, J1/J2 and J4/R1
courtyards by design, a few GND pads with one thermal spoke); 0 unconnected, 0 clearance errors, 0 parity issues.

## License

MIT (see the repo [LICENSE](../LICENSE)). Keychron and Q1 are trademarks of Keychron.
