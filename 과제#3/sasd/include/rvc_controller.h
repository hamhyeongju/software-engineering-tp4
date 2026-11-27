/* Controller module (Structure Chart): coordinates one tick, SA Process 0 */
#ifndef RVC_CONTROLLER_H
#define RVC_CONTROLLER_H

#include "rvc_types.h"
#include "sensor_input.h"
#include "driving_controller.h"
#include "powerup.h"

/* Read-only snapshot of one tick, for state inspection in the simulator. */
typedef struct {
    uint32_t tick;
    bool front;
    bool left;
    bool right;
    bool dust;
    AvoidanceOption option;
    DrivingEvent event;
    DrivingMode previous_mode;
    DrivingMode mode;
    bool turn_start;
    bool turn_complete;
    uint8_t turn_timer;
    bool powerup_active;
    uint8_t powerup_timer;
    RvcOutput output;
} RvcSnapshot;

typedef struct {
    SensorStatus sensor;
    DrivingState driving;
    PowerUpState powerup;
    RvcSnapshot last;
    uint32_t tick;
} RvcController;

void rvc_controller_init(RvcController *ctrl);
void rvc_controller_on_front_interrupt(RvcController *ctrl, bool front);
RvcOutput rvc_controller_tick(RvcController *ctrl, bool left, bool right, bool dust);
const RvcSnapshot *rvc_controller_snapshot(const RvcController *ctrl);

#endif /* RVC_CONTROLLER_H */
