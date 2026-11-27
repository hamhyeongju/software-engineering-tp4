/* Controller module: coordinates one tick (afferent -> central -> efferent), SA Process 0 */
#include "rvc_controller.h"

#include <stddef.h>
#include <string.h>

#include "avoidance.h"
#include "actuator_output.h"

void rvc_controller_init(RvcController *ctrl)
{
    if (ctrl == NULL) {
        return;
    }
    memset(ctrl, 0, sizeof(*ctrl));
    sensor_init(&ctrl->sensor);
    driving_init(&ctrl->driving);
    powerup_init(&ctrl->powerup);
    ctrl->last.mode = MODE_FORWARD;
    ctrl->last.previous_mode = MODE_FORWARD;
    ctrl->last.output.direction = DIR_FORWARD;
    ctrl->last.output.clean = CLEAN_ON;
}

void rvc_controller_on_front_interrupt(RvcController *ctrl, bool front)
{
    if (ctrl == NULL) {
        return;
    }
    sensor_latch_front(&ctrl->sensor, front);
}

RvcOutput rvc_controller_tick(RvcController *ctrl, bool left, bool right, bool dust)
{
    RvcOutput out = { DIR_FORWARD, CLEAN_OFF };
    ObstacleStatus obstacle;
    AvoidanceOption option;
    DrivingTrace trace;
    DrivingMode mode;
    bool dust_status = false;
    bool active;

    if (ctrl == NULL) {
        return out;
    }
    /* Afferent */
    obstacle = sensor_sample(&ctrl->sensor, left, right, dust, &dust_status);
    /* Central */
    option = avoidance_evaluate(&obstacle);
    mode = driving_update(&ctrl->driving, option, &trace);
    active = powerup_update(&ctrl->powerup, dust_status, mode);
    /* Efferent */
    out.direction = output_direction(mode);
    out.clean = output_clean(mode, active);

    ctrl->tick++;
    ctrl->last.tick = ctrl->tick;
    ctrl->last.front = obstacle.front;
    ctrl->last.left = obstacle.left;
    ctrl->last.right = obstacle.right;
    ctrl->last.dust = dust_status;
    ctrl->last.option = option;
    ctrl->last.event = trace.event;
    ctrl->last.previous_mode = trace.previous_mode;
    ctrl->last.mode = mode;
    ctrl->last.turn_start = trace.turn_start;
    ctrl->last.turn_complete = trace.turn_complete;
    ctrl->last.turn_timer = ctrl->driving.turn_timer.remaining;
    ctrl->last.powerup_active = active;
    ctrl->last.powerup_timer = ctrl->powerup.timer;
    ctrl->last.output = out;
    return out;
}

const RvcSnapshot *rvc_controller_snapshot(const RvcController *ctrl)
{
    if (ctrl == NULL) {
        return NULL;
    }
    return &ctrl->last;
}
