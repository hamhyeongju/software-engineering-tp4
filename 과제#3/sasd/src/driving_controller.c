/* SA 2.2 Control Driving Mode: 2.2.1 Detect Driving Event, 2.2.2 Driving Controller (Level 4 FSM) */
#include "driving_controller.h"

#include <stddef.h>

static bool is_turning(DrivingMode mode)
{
    return (mode == MODE_TURNING_LEFT) || (mode == MODE_TURNING_RIGHT);
}

static DrivingEvent side_event(SideOption side)
{
    switch (side) {
    case SIDE_LEFT_OPEN:
        return EVT_OBSTACLE_TURN_LEFT;
    case SIDE_RIGHT_OPEN:
        return EVT_OBSTACLE_TURN_RIGHT;
    default:
        return EVT_ALL_BLOCKED;
    }
}

void driving_init(DrivingState *state)
{
    if (state == NULL) {
        return;
    }
    state->mode = MODE_FORWARD; /* FSM T0 */
    state->turn_timer.remaining = 0u;
}

DrivingEvent driving_detect_event(DrivingMode mode, AvoidanceOption option, bool turn_complete)
{
    if (is_turning(mode) && !turn_complete) {
        return EVT_TURNING;                 /* T8, T9 */
    }
    if (mode == MODE_BACKWARD) {
        return side_event(option.side);     /* T5-T7, REQ-19 */
    }
    if (!option.front_blocked) {
        return EVT_PATH_CLEAR;              /* T1, T10 */
    }
    return side_event(option.side);         /* T2-T4, T10 (A-04) */
}

DrivingMode driving_fsm_step(DrivingMode mode, DrivingEvent event, bool *turn_start)
{
    bool start = false;
    DrivingMode next = mode;

    switch (event) {
    case EVT_TURNING:
        next = mode;
        break;
    case EVT_PATH_CLEAR:
        next = MODE_FORWARD;
        break;
    case EVT_OBSTACLE_TURN_LEFT:
        next = MODE_TURNING_LEFT;
        start = true;
        break;
    case EVT_OBSTACLE_TURN_RIGHT:
        next = MODE_TURNING_RIGHT;
        start = true;
        break;
    case EVT_ALL_BLOCKED:
    default:
        next = MODE_BACKWARD;
        break;
    }
    if (turn_start != NULL) {
        *turn_start = start;
    }
    return next;
}

DrivingMode driving_update(DrivingState *state, AvoidanceOption option, DrivingTrace *trace)
{
    bool turn_complete;
    bool turn_start = false;
    DrivingEvent event;
    DrivingMode previous;

    if (state == NULL) {
        return MODE_FORWARD;
    }
    previous = state->mode;
    turn_complete = turn_timer_complete(&state->turn_timer);
    event = driving_detect_event(state->mode, option, turn_complete);
    state->mode = driving_fsm_step(state->mode, event, &turn_start);
    if (turn_start) {
        turn_timer_start(&state->turn_timer);
    }
    if (is_turning(state->mode)) {
        turn_timer_consume(&state->turn_timer);
    }
    if (trace != NULL) {
        trace->previous_mode = previous;
        trace->event = event;
        trace->turn_complete = turn_complete;
        trace->turn_start = turn_start;
    }
    return state->mode;
}
