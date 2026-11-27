/* Central module: SA 3.1 Manage Power-Up Timer (3.1.1 Start, 3.1.2 Count Down) */
#ifndef POWERUP_H
#define POWERUP_H

#include "rvc_types.h"

#define POWERUP_DURATION_TICKS 3u

/* D3 Power-Up State */
typedef struct {
    uint8_t timer;
} PowerUpState;

void powerup_init(PowerUpState *state);

/* Returns Power-Up Active for the current tick (REQ-16, A-05, A-06). */
bool powerup_update(PowerUpState *state, bool dust_status, DrivingMode mode);

#endif /* POWERUP_H */
