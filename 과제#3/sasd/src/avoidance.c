/* SA 2.1 Evaluate Avoidance Option */
#include "avoidance.h"

#include <stddef.h>

AvoidanceOption avoidance_evaluate(const ObstacleStatus *status)
{
    AvoidanceOption option = { false, SIDE_LEFT_OPEN };
    if (status == NULL) {
        return option;
    }
    option.front_blocked = status->front;
    if (!status->left) {
        option.side = SIDE_LEFT_OPEN;      /* left priority (REQ-12) */
    } else if (!status->right) {
        option.side = SIDE_RIGHT_OPEN;     /* REQ-03 */
    } else {
        option.side = SIDE_BOTH_BLOCKED;   /* REQ-04 */
    }
    return option;
}
