/* SA 1.1 Latch Front Interrupt, 1.2 Sample Side Sensors, 1.3 Sample Dust Sensor, 1.4 Compose Obstacle Status */
#include "sensor_input.h"

#include <stddef.h>

void sensor_init(SensorStatus *status)
{
    if (status == NULL) {
        return;
    }
    status->front_latched = false;
}

void sensor_latch_front(SensorStatus *status, bool front)
{
    if (status == NULL) {
        return;
    }
    status->front_latched = front; /* D1 Sensor Status (REQ-08) */
}

ObstacleStatus sensor_sample(const SensorStatus *status, bool left, bool right,
                             bool dust, bool *dust_status)
{
    ObstacleStatus obstacle;
    obstacle.front = (status != NULL) ? status->front_latched : false;
    obstacle.left = left;   /* REQ-09 */
    obstacle.right = right; /* REQ-10 */
    if (dust_status != NULL) {
        *dust_status = dust; /* REQ-11 */
    }
    return obstacle;
}
