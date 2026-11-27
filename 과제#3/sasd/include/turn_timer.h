/* Library module: SA 2.3 Manage Turn Timer (REQ-13) */
#ifndef TURN_TIMER_H
#define TURN_TIMER_H

#include "rvc_types.h"

#define TURN_DURATION_TICKS 3u

typedef struct {
    uint8_t remaining;
} TurnTimer;

void turn_timer_start(TurnTimer *timer);
void turn_timer_consume(TurnTimer *timer);
bool turn_timer_complete(const TurnTimer *timer);

#endif /* TURN_TIMER_H */
