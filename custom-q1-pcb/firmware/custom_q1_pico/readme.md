# custom_q1_pico

Through-hole replacement PCB for the Keychron Q1 V2 (ISO, knob) driven by a Raspberry Pi Pico (RP2040).

* Matrix: COL2ROW, cols GP0–GP14, rows GP15–GP20
* Encoder: GP21 / GP22, push = matrix 0,14
* Mac/Win switch: GP26 (dip switch, pull-up)

Make example (vial-qmk): `make custom_q1_pico:vial`

Bootloader: hold BOOT and tap RESET, or double-tap RESET, or hold Esc while plugging in.
