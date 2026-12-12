#!/usr/bin/env python3
"""Generate the firmware JSON for nibell/custom_q1_pico from one key table.

Positions are the stock Keychron Q1 V2 ISO knob layout (verified against the
switch centres in tools/layout.json).

Usage: python3 tools/gen_firmware.py [--qmk <keyboard dir>] [--vial <keyboard dir>] [--via <definition.json>]
  --qmk   writes <dir>/keyboard.json                 (qmk_firmware/keyboards/nibell/custom_q1_pico)
  --vial  writes keyboard.json + keymaps/vial/vial.json (+ config.h with a new UID if missing)
  --via   writes the VIA v3 definition                (the-via/keyboards v3/nibell/custom_q1_pico/custom_q1_pico.json)
"""
import argparse
import json
import os
import secrets

NAME = "custom_q1_pico"
VID, PID = "0x4C4E", "0x5131"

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
        "manufacturer": "nibell",
        "keyboard_name": "nibell/custom_q1_pico",
        "maintainer": "Linus Nibell",
        "processor": "RP2040",
        "bootloader": "rp2040",
        "usb": {"vid": VID, "pid": PID, "device_version": "1.0.0"},
        "diode_direction": "COL2ROW",
        "matrix_pins": {
            "cols": [f"GP{i}" for i in range(15)],
            "rows": [f"GP{i}" for i in range(15, 21)],
        },
        "encoder": {"rotary": [{"pin_a": "GP21", "pin_b": "GP22", "resolution": 4}]},
        "dip_switch": {"pins": ["GP26"]},
        "features": {
            "bootmagic": True,
            "extrakey": True,
            "mousekey": True,
            "nkro": True,
            "encoder": True,
            "dip_switch": True,
        },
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
        "name": "Custom Q1 Pico",
        "vendorId": VID,
        "productId": PID,
        "lighting": "none",
        "matrix": {"rows": 6, "cols": 15},
        "layouts": {"keymap": rows},
    }


def via_json():
    v = vial_json()
    return {"name": "nibell/" + NAME, "vendorId": VID, "productId": PID, "matrix": v["matrix"],
            "layouts": v["layouts"]}


def dump(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
        f.write("\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--qmk")
    ap.add_argument("--vial")
    ap.add_argument("--via")
    a = ap.parse_args()
    if a.qmk:
        dump(os.path.join(a.qmk, "keyboard.json"), keyboard_json())
    if a.vial:
        dump(os.path.join(a.vial, "keyboard.json"), keyboard_json())
        dump(os.path.join(a.vial, "keymaps", "vial", "vial.json"), vial_json())
        cfg = os.path.join(a.vial, "keymaps", "vial", "config.h")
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
    if a.via:
        dump(a.via, via_json())
    print("ok")


if __name__ == "__main__":
    main()
