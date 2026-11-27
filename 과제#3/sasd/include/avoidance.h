/* Central module: SA 2.1 Evaluate Avoidance Option */
#ifndef AVOIDANCE_H
#define AVOIDANCE_H

#include "rvc_types.h"

/* Classify the obstacle situation; left has priority over right (REQ-12). */
AvoidanceOption avoidance_evaluate(const ObstacleStatus *status);

#endif /* AVOIDANCE_H */
