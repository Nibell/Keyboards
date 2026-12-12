#include "quantum.h"

/* Stock Mac/Win slide switch on the USB-C daughterboard, wired to GP26 (pull-up, switch to GND).
 * Layer order in the keymaps: 0 MAC_BASE, 1 MAC_FN, 2 WIN_BASE, 3 WIN_FN.
 * If the switch reads backwards, swap the two GP26/GND wires or flip the ternary below. */
bool dip_switch_update_kb(uint8_t index, bool active) {
    if (!dip_switch_update_user(index, active)) {
        return false;
    }
    if (index == 0) {
        default_layer_set(1UL << (active ? 2 : 0));
    }
    return true;
}
