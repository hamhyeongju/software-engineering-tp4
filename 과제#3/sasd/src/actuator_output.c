/* SA 2.4 Generate Direction Command, 3.2 Determine Cleaner Mode */
#include "actuator_output.h"

Direction output_direction(DrivingMode mode)
{
    switch (mode) {
    case MODE_BACKWARD:
        return DIR_BACKWARD;
    case MODE_TURNING_LEFT:
        return DIR_TURN_LEFT;
    case MODE_TURNING_RIGHT:
        return DIR_TURN_RIGHT;
    case MODE_FORWARD:
    default:
        return DIR_FORWARD;
    }
}

CleanMode output_clean(DrivingMode mode, bool powerup_active)
{
    if (mode != MODE_FORWARD) {
        return CLEAN_OFF;                         /* REQ-17 */
    }
    return powerup_active ? CLEAN_UP : CLEAN_ON;  /* REQ-16, REQ-18 */
}
