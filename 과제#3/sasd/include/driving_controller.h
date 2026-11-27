/* Central modules: SA 2.2 Control Driving Mode (2.2.1 Detect Driving Event, 2.2.2 Driving Controller FSM) */
#ifndef DRIVING_CONTROLLER_H
#define DRIVING_CONTROLLER_H

#include "rvc_types.h"
#include "turn_timer.h"

/* D2 Driving State */
typedef struct {
    DrivingMode mode;
    TurnTimer turn_timer;
} DrivingState;

/* Information about one driving step, used for state inspection. */
typedef struct {
    DrivingMode previous_mode;
    DrivingEvent event;
    bool turn_complete;
    bool turn_start;
} DrivingTrace;

void driving_init(DrivingState *state);

/* SA 2.2.1 */
DrivingEvent driving_detect_event(DrivingMode mode, AvoidanceOption option, bool turn_complete);

/* SA 2.2.2 — Level 4 FSM. Sets *turn_start when a 3-tick turn begins. */
DrivingMode driving_fsm_step(DrivingMode mode, DrivingEvent event, bool *turn_start);

/* SA 2.2 — one tick of driving control; trace may be NULL. */
DrivingMode driving_update(DrivingState *state, AvoidanceOption option, DrivingTrace *trace);

#endif /* DRIVING_CONTROLLER_H */
