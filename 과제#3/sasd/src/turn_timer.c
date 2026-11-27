/* SA 2.3 Manage Turn Timer (REQ-13) */
#include "turn_timer.h"

#include <stddef.h>

void turn_timer_start(TurnTimer *timer)
{
    if (timer == NULL) {
        return;
    }
    timer->remaining = (uint8_t)TURN_DURATION_TICKS;
}

void turn_timer_consume(TurnTimer *timer)
{
    if (timer == NULL) {
        return;
    }
    if (timer->remaining > 0u) {
        timer->remaining--;
    }
}

bool turn_timer_complete(const TurnTimer *timer)
{
    if (timer == NULL) {
        return true;
    }
    return timer->remaining == 0u;
}
