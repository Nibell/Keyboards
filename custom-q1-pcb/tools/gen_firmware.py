#!/usr/bin/env python3
"""Generate keyboard.json + vial.json for the custom Q1 Pico PCB from one key table.

Positions are the stock Keychron Q1 V2 ISO knob layout (verified against the
switch centres in tools/layout.json). Usage: python3 tools/gen_firmware.py
"""
import json
import os
import secrets

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB = os.path.join(ROOT, "firmware", "custom_q1_pico")

# (row, col, x, y, w, h, label)
K = []
def add(r, c, x, y, w=1, h=1, lbl=""):
    K.append((r, c, x, y, w, h, lbl))

r0 = ["Esc", "F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9", "F10", "F11", "F12"]
r0x = [0, 1.25, 2.25, 3.25, 4.25, 5.5, 6.5, 7.5, 8.5, 9.75, 10.75, 11.75, 12.75]
for c, (x, l) in enumerate(zip(r0x, r0)):
    add(0, c, x, 0, lbl=l)
add(0, 13, 14, 0, lbl="Del")
add(0, 14, 15.25, 0, lbl="Knob")

r1 = ["§", "1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "+", "´"]
for c, l in enumerate(r1):
    add(1, c, c, 1.25, lbl=l)
add(1, 13, 13, 1.25, w=2, lbl="Bksp")
add(1, 14, 15.25, 1.25, lbl="PgUp")

add(2, 0, 0, 2.25, w=1.5, lbl="Tab")
for c, l in enumerate("QWERTYUIOPÅ¨", start=1):
    add(2, c, c + 0.5, 2.25, lbl=l)
add(2, 13, 13.75, 2.25, w=1.25, h=2, lbl="Enter")
add(2, 14, 15.25, 2.25, lbl="PgDn")

add(3, 0, 0, 3.25, w=1.75, lbl="Caps")
for i, l in enumerate("ASDFGHJKLÖÄ"):
    add(3, 2 + i, 1.75 + i, 3.25, lbl=l)
add(3, 13, 12.75, 3.25, lbl="'")
add(3, 14, 15.25, 3.25, lbl="Home")

add(4, 0, 0, 4.25, w=1.25, lbl="Shift")
add(4, 1, 1.25, 4.25, lbl="<")
for i, l in enumerate(["Z", "X", "C", "V", "B", "N", "M", ",", ".", "-"]):
    add(4, 2 + i, 2.25 + i, 4.25, lbl=l)
add(4, 12, 12.25, 4.25, w=1.75, lbl="Shift")
add(4, 13, 14.25, 4.5, lbl="Up")

add(5, 0, 0, 5.25, w=1.25, lbl="Ctrl")
add(5, 1, 1.25, 5.25, w=1.25, lbl="Win/Opt")
add(5, 3, 2.5, 5.25, w=1.25, lbl="Alt/Cmd")
add(5, 6, 3.75, 5.25, w=6.25, lbl="Space")
add(5, 9, 10, 5.25, lbl="AltGr")
add(5, 10, 11, 5.25, lbl="Fn")
add(5, 11, 12, 5.25, lbl="Ctrl")
add(5, 12, 13.25, 5.5, lbl="Left")
add(5, 13, 14.25, 5.5, lbl="Down")
add(5, 14, 15.25, 5.5, lbl="Right")

assert len(K) == 83 and len({(k[0], k[1]) for k in K}) == 83


def keyboard_json():
    layout = []
    for r, c, x, y, w, h, l in K:
        e = {"label": l, "matrix": [r, c], "x": x, "y": y}
        if w != 1:
            e["w"] = w
        if h != 1:
            e["h"] = h
        layout.append(e)
    return {
        "manufacturer": "custom",
        "keyboard_name": "Q1 V2 Pico (THT)",
        "maintainer": "custom",
        "processor": "RP2040",
        "bootloader": "rp2040",
        "usb": {"vid": "0xFEED", "pid": "0x5131", "device_version": "1.0.0"},
        "diode_direction": "COL2ROW",
        "matrix_pins": {
            "cols": [f"GP{i}" for i in range(15)],
            "rows": [f"GP{i}" for i in range(15, 21)],
        },
        "debounce": 5,
        "encoder": {"rotary": [{"pin_a": "GP21", "pin_b": "GP22", "resolution": 4}]},
        "dip_switch": {"pins": ["GP26"]},
        "dynamic_keymap": {"layer_count": 4},
        "features": {
            "bootmagic": True,
            "extrakey": True,
            "mousekey": True,
            "nkro": True,
            "encoder": True,
            "dip_switch": True,
        },
        "bootmagic": {"matrix": [0, 0]},
        "layouts": {"LAYOUT_iso_83": {"layout": layout}},
    }


def vial_json():
    """KLE rows; KLE advances y by 1 per row and every "y" prop shifts the rest of the layout."""
    rows, cur_y = [], -1.0
    for r in range(6):
        ks = sorted([k for k in K if k[0] == r], key=lambda k: k[2])
        cur_y += 1
        row, cx = [], 0.0
        for (rr, c, x, y, w, h, l) in ks:
            props = {}
            if abs(y - cur_y) > 1e-6:
                props["y"] = round(y - cur_y, 3)
                cur_y = y
            if abs(x - cx) > 1e-6:
                props["x"] = round(x - cx, 3)
            if w != 1:
                props["w"] = w
            if h != 1:
                props["h"] = h
            if (rr, c) == (2, 13):  # ISO Enter
                props.update({"w": 1.25, "h": 2, "w2": 1.5, "h2": 1, "x2": -0.25})
            if props:
                row.append(props)
            row.append(f"{rr},{c}")
            cx = x + w
        rows.append(row)
    # rotary encoder 0: CCW / CW, drawn right of the knob
    rows[0] += [{"x": 0.25}, "0,0\n\n\n\n\n\n\n\n\ne", "0,1\n\n\n\n\n\n\n\n\ne"]
    return {
        "name": "Q1 V2 Pico (THT)",
        "vendorId": "0xFEED",
        "productId": "0x5131",
        "lighting": "none",
        "matrix": {"rows": 6, "cols": 15},
        "layouts": {"keymap": rows},
    }


def main():
    with open(os.path.join(KB, "keyboard.json"), "w") as f:
        json.dump(keyboard_json(), f, indent=4, ensure_ascii=False)
        f.write("\n")
    with open(os.path.join(KB, "keymaps", "vial", "vial.json"), "w") as f:
        json.dump(vial_json(), f, indent=4, ensure_ascii=False)
        f.write("\n")
    cfg = os.path.join(KB, "keymaps", "vial", "config.h")
    if not os.path.exists(cfg):
        uid = ", ".join(f"0x{b:02X}" for b in secrets.token_bytes(8))
        with open(cfg, "w") as f:
            f.write(
                "#pragma once\n\n"
                f"#define VIAL_KEYBOARD_UID {{{uid}}}\n\n"
                "/* Unlock combo: Esc + Del */\n"
                "#define VIAL_UNLOCK_COMBO_ROWS { 0, 0 }\n"
                "#define VIAL_UNLOCK_COMBO_COLS { 0, 13 }\n"
            )
    print("ok")


if __name__ == "__main__":
    main()
