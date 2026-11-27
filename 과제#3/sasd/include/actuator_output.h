/* Efferent modules: SA 2.4 Generate Direction Command, 3.2 Determine Cleaner Mode */
#ifndef ACTUATOR_OUTPUT_H
#define ACTUATOR_OUTPUT_H

#include "rvc_types.h"

Direction output_direction(DrivingMode mode);
CleanMode output_clean(DrivingMode mode, bool powerup_active);

#endif /* ACTUATOR_OUTPUT_H */
