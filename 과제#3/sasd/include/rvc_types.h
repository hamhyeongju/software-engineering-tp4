/* Shared data types — defined from artifacts/SA/data_dictionary.md */
#ifndef RVC_TYPES_H
#define RVC_TYPES_H

#include <stdbool.h>
#include <stdint.h>

/* Direction (Event List output, REQ-14) */
typedef enum {
    DIR_FORWARD = 0,
    DIR_BACKWARD,
    DIR_TURN_LEFT,
    DIR_TURN_RIGHT
} Direction;

/* Clean (Event List output, REQ-15) */
typedef enum {
    CLEAN_OFF = 0,
    CLEAN_ON,
    CLEAN_UP
} CleanMode;

/* Driving Mode (D2, FSM states) */
typedef enum {
    MODE_FORWARD = 0,
    MODE_BACKWARD,
    MODE_TURNING_LEFT,
    MODE_TURNING_RIGHT
} DrivingMode;

/* Obstacle Status (1.4) */
typedef struct {
    bool front;
    bool left;
    bool right;
} ObstacleStatus;

/* Avoidance Option (2.1, revision R1) */
typedef enum {
    SIDE_LEFT_OPEN = 0,
    SIDE_RIGHT_OPEN,
    SIDE_BOTH_BLOCKED
} SideOption;

typedef struct {
    bool front_blocked;
    SideOption side;
} AvoidanceOption;

/* Driving Event (2.2.1 -> 2.2.2) */
typedef enum {
    EVT_PATH_CLEAR = 0,
    EVT_OBSTACLE_TURN_LEFT,
    EVT_OBSTACLE_TURN_RIGHT,
    EVT_ALL_BLOCKED,
    EVT_TURNING
} DrivingEvent;

/* Controller outputs for one tick */
typedef struct {
    Direction direction;
    CleanMode clean;
} RvcOutput;

#endif /* RVC_TYPES_H */
