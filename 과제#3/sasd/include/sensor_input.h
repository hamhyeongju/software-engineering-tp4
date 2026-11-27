/* Afferent modules: SA 1.1 Latch Front Interrupt, 1.2-1.4 Acquire Sensor Inputs */
#ifndef SENSOR_INPUT_H
#define SENSOR_INPUT_H

#include "rvc_types.h"

/* D1 Sensor Status */
typedef struct {
    bool front_latched;
} SensorStatus;

void sensor_init(SensorStatus *status);

/* SA 1.1: store the value delivered by the front interrupt (REQ-08). */
void sensor_latch_front(SensorStatus *status, bool front);

/* SA 1.2-1.4: sample left/right/dust once per tick and compose Obstacle Status. */
ObstacleStatus sensor_sample(const SensorStatus *status, bool left, bool right,
                             bool dust, bool *dust_status);

#endif /* SENSOR_INPUT_H */
