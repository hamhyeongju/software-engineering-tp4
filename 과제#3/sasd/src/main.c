/*
 * Main module (Structure Chart root).
 * Runs the RVC controller as the back-end process of the web simulator.
 * Line protocol on stdin; one JSON object per response line on stdout:
 *   I              initialize controller           -> state
 *   F <0|1>        front sensor interrupt           -> {"ok":true}
 *   T <l> <r> <d>  one Tick with left/right/dust    -> state
 *   Q              quit
 */
#include <stdio.h>

#include "rvc_controller.h"

static const char *mode_name(DrivingMode m)
{
    static const char *names[] = { "Forward", "Backward", "TurningLeft", "TurningRight" };
    return ((unsigned)m < 4u) ? names[m] : "?";
}

static const char *dir_name(Direction d)
{
    static const char *names[] = { "Forward", "Backward", "Turn Left", "Turn Right" };
    return ((unsigned)d < 4u) ? names[d] : "?";
}

static const char *clean_name(CleanMode c)
{
    static const char *names[] = { "clean_off", "clean_on", "clean_up" };
    return ((unsigned)c < 3u) ? names[c] : "?";
}

static const char *event_name(DrivingEvent e)
{
    static const char *names[] = { "Path Clear", "Obstacle Turn Left", "Obstacle Turn Right",
                                   "All Blocked", "Turning" };
    return ((unsigned)e < 5u) ? names[e] : "?";
}

static const char *side_name(SideOption s)
{
    static const char *names[] = { "Left Open", "Right Open", "Both Blocked" };
    return ((unsigned)s < 3u) ? names[s] : "?";
}

static void print_state(const RvcSnapshot *s)
{
    if (s == NULL) {
        printf("{\"error\":\"no state\"}\n");
        return;
    }
    printf("{\"tick\":%u,\"front\":%d,\"left\":%d,\"right\":%d,\"dust\":%d,"
           "\"frontBlocked\":%d,\"sideOption\":\"%s\",\"event\":\"%s\","
           "\"previousState\":\"%s\",\"state\":\"%s\",\"turnStart\":%d,\"turnComplete\":%d,"
           "\"turnTimer\":%u,\"powerUpActive\":%d,\"powerUpTimer\":%u,"
           "\"direction\":\"%s\",\"clean\":\"%s\"}\n",
           (unsigned)s->tick, s->front, s->left, s->right, s->dust,
           s->option.front_blocked, side_name(s->option.side), event_name(s->event),
           mode_name(s->previous_mode), mode_name(s->mode), s->turn_start, s->turn_complete,
           (unsigned)s->turn_timer, s->powerup_active, (unsigned)s->powerup_timer,
           dir_name(s->output.direction), clean_name(s->output.clean));
}

int main(void)
{
    RvcController ctrl;
    char line[64];

    rvc_controller_init(&ctrl);
    while (fgets(line, sizeof(line), stdin) != NULL) {
        int a = 0;
        int b = 0;
        int c = 0;
        if (line[0] == 'I') {
            rvc_controller_init(&ctrl);
            print_state(rvc_controller_snapshot(&ctrl));
        } else if (line[0] == 'F' && sscanf(line + 1, "%d", &a) == 1) {
            rvc_controller_on_front_interrupt(&ctrl, a != 0);
            printf("{\"ok\":true}\n");
        } else if (line[0] == 'T' && sscanf(line + 1, "%d %d %d", &a, &b, &c) == 3) {
            (void)rvc_controller_tick(&ctrl, a != 0, b != 0, c != 0);
            print_state(rvc_controller_snapshot(&ctrl));
        } else if (line[0] == 'Q') {
            break;
        } else {
            printf("{\"error\":\"bad command\"}\n");
        }
        fflush(stdout);
    }
    return 0;
}
