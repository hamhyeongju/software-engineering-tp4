/* SA 3.1 Manage Power-Up Timer: 3.1.1 Start Power-Up, 3.1.2 Count Down Power-Up */
#include "powerup.h"

#include <stddef.h>

void powerup_init(PowerUpState *state)
{
    if (state == NULL) {
        return;
    }
    state->timer = 0u;
}

bool powerup_update(PowerUpState *state, bool dust_status, DrivingMode mode)
{
    bool active;

    if (state == NULL) {
        return false;
    }
    if (mode != MODE_FORWARD) {
        state->timer = 0u;                               /* A-05, A-07 */
        return false;
    }
    if (dust_status) {
        state->timer = (uint8_t)POWERUP_DURATION_TICKS; /* 3.1.1, REQ-16, A-06 */
    }
    active = state->timer > 0u;                          /* 3.1.2 */
    if (active) {
        state->timer--;
    }
    return active;
}
