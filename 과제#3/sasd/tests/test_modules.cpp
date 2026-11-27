// Module-level unit tests derived from the Process Specifications (SA 1.x, 2.x, 3.x).
#include <gtest/gtest.h>

extern "C" {
#include "sensor_input.h"
#include "avoidance.h"
#include "turn_timer.h"
#include "driving_controller.h"
#include "powerup.h"
#include "actuator_output.h"
}

// ---------- SA 1.1-1.4 Sensor input (REQ-08 ~ REQ-11) ----------
TEST(SensorInput, REQ08_FrontValueIsLatchedUntilNextInterrupt) {
    SensorStatus s;
    sensor_init(&s);
    bool dust = true;
    EXPECT_FALSE(sensor_sample(&s, false, false, false, &dust).front);
    sensor_latch_front(&s, true);
    EXPECT_TRUE(sensor_sample(&s, false, false, false, &dust).front);
    EXPECT_TRUE(sensor_sample(&s, false, false, false, &dust).front);  // still latched
    sensor_latch_front(&s, false);
    EXPECT_FALSE(sensor_sample(&s, false, false, false, &dust).front);
}

TEST(SensorInput, REQ09_REQ10_REQ11_PeriodicValuesAreSampled) {
    SensorStatus s;
    sensor_init(&s);
    bool dust = false;
    ObstacleStatus o = sensor_sample(&s, true, false, true, &dust);
    EXPECT_TRUE(o.left);
    EXPECT_FALSE(o.right);
    EXPECT_TRUE(dust);
    o = sensor_sample(&s, false, true, false, &dust);
    EXPECT_FALSE(o.left);
    EXPECT_TRUE(o.right);
    EXPECT_FALSE(dust);
}

TEST(SensorInput, NullPointersAreIgnored) {
    sensor_init(nullptr);
    sensor_latch_front(nullptr, true);
    ObstacleStatus o = sensor_sample(nullptr, true, true, true, nullptr);
    EXPECT_FALSE(o.front);
    EXPECT_TRUE(o.left);
}

// ---------- SA 2.1 Evaluate Avoidance Option (REQ-03, REQ-04, REQ-12) ----------
TEST(Avoidance, FrontClearIsNotBlocked) {
    ObstacleStatus o{false, true, true};
    AvoidanceOption a = avoidance_evaluate(&o);
    EXPECT_FALSE(a.front_blocked);
}

TEST(Avoidance, REQ12_LeftHasPriorityWhenBothSidesOpen) {
    ObstacleStatus o{true, false, false};
    AvoidanceOption a = avoidance_evaluate(&o);
    EXPECT_TRUE(a.front_blocked);
    EXPECT_EQ(SIDE_LEFT_OPEN, a.side);
}

TEST(Avoidance, REQ03_RightWhenLeftBlocked) {
    ObstacleStatus o{true, true, false};
    EXPECT_EQ(SIDE_RIGHT_OPEN, avoidance_evaluate(&o).side);
}

TEST(Avoidance, REQ04_AllBlocked) {
    ObstacleStatus o{true, true, true};
    EXPECT_EQ(SIDE_BOTH_BLOCKED, avoidance_evaluate(&o).side);
}

TEST(Avoidance, NullStatusIsTreatedAsClear) {
    AvoidanceOption a = avoidance_evaluate(nullptr);
    EXPECT_FALSE(a.front_blocked);
    EXPECT_EQ(SIDE_LEFT_OPEN, a.side);
}

// ---------- SA 2.3 Turn Timer (REQ-13) ----------
TEST(TurnTimer, REQ13_CompletesAfterThreeConsumes) {
    TurnTimer t{0};
    EXPECT_TRUE(turn_timer_complete(&t));
    turn_timer_start(&t);
    EXPECT_FALSE(turn_timer_complete(&t));
    turn_timer_consume(&t);
    turn_timer_consume(&t);
    EXPECT_FALSE(turn_timer_complete(&t));
    turn_timer_consume(&t);
    EXPECT_TRUE(turn_timer_complete(&t));
    turn_timer_consume(&t);  // does not underflow
    EXPECT_EQ(0u, t.remaining);
}

TEST(TurnTimer, NullPointersAreIgnored) {
    turn_timer_start(nullptr);
    turn_timer_consume(nullptr);
    EXPECT_TRUE(turn_timer_complete(nullptr));
}

// ---------- SA 2.2.1 Detect Driving Event ----------
static AvoidanceOption opt(bool front, SideOption side) { return AvoidanceOption{front, side}; }

TEST(DetectEvent, ForwardPathClear) {
    EXPECT_EQ(EVT_PATH_CLEAR, driving_detect_event(MODE_FORWARD, opt(false, SIDE_BOTH_BLOCKED), true));
}
TEST(DetectEvent, ForwardObstacleUsesSideOption) {
    EXPECT_EQ(EVT_OBSTACLE_TURN_LEFT, driving_detect_event(MODE_FORWARD, opt(true, SIDE_LEFT_OPEN), true));
    EXPECT_EQ(EVT_OBSTACLE_TURN_RIGHT, driving_detect_event(MODE_FORWARD, opt(true, SIDE_RIGHT_OPEN), true));
    EXPECT_EQ(EVT_ALL_BLOCKED, driving_detect_event(MODE_FORWARD, opt(true, SIDE_BOTH_BLOCKED), true));
}
TEST(DetectEvent, TurningUntilComplete) {
    EXPECT_EQ(EVT_TURNING, driving_detect_event(MODE_TURNING_LEFT, opt(true, SIDE_LEFT_OPEN), false));
    EXPECT_EQ(EVT_TURNING, driving_detect_event(MODE_TURNING_RIGHT, opt(false, SIDE_LEFT_OPEN), false));
    EXPECT_EQ(EVT_PATH_CLEAR, driving_detect_event(MODE_TURNING_LEFT, opt(false, SIDE_LEFT_OPEN), true));
}
TEST(DetectEvent, REQ19_BackwardUsesSidesEvenIfFrontClear) {
    EXPECT_EQ(EVT_ALL_BLOCKED, driving_detect_event(MODE_BACKWARD, opt(false, SIDE_BOTH_BLOCKED), true));
    EXPECT_EQ(EVT_OBSTACLE_TURN_LEFT, driving_detect_event(MODE_BACKWARD, opt(false, SIDE_LEFT_OPEN), true));
    EXPECT_EQ(EVT_OBSTACLE_TURN_RIGHT, driving_detect_event(MODE_BACKWARD, opt(true, SIDE_RIGHT_OPEN), true));
}

// ---------- SA 2.2.2 Driving Controller FSM (dfd_level_4_fsm.md T1-T10) ----------
TEST(DrivingFsm, T1_ForwardStaysForward) {
    bool start = true;
    EXPECT_EQ(MODE_FORWARD, driving_fsm_step(MODE_FORWARD, EVT_PATH_CLEAR, &start));
    EXPECT_FALSE(start);
}
TEST(DrivingFsm, T2_T3_ForwardToTurning) {
    bool start = false;
    EXPECT_EQ(MODE_TURNING_LEFT, driving_fsm_step(MODE_FORWARD, EVT_OBSTACLE_TURN_LEFT, &start));
    EXPECT_TRUE(start);
    start = false;
    EXPECT_EQ(MODE_TURNING_RIGHT, driving_fsm_step(MODE_FORWARD, EVT_OBSTACLE_TURN_RIGHT, &start));
    EXPECT_TRUE(start);
}
TEST(DrivingFsm, T4_T5_Backward) {
    bool start = true;
    EXPECT_EQ(MODE_BACKWARD, driving_fsm_step(MODE_FORWARD, EVT_ALL_BLOCKED, &start));
    EXPECT_FALSE(start);
    EXPECT_EQ(MODE_BACKWARD, driving_fsm_step(MODE_BACKWARD, EVT_ALL_BLOCKED, &start));
}
TEST(DrivingFsm, T6_T7_BackwardToTurning) {
    bool start = false;
    EXPECT_EQ(MODE_TURNING_LEFT, driving_fsm_step(MODE_BACKWARD, EVT_OBSTACLE_TURN_LEFT, &start));
    EXPECT_TRUE(start);
    EXPECT_EQ(MODE_TURNING_RIGHT, driving_fsm_step(MODE_BACKWARD, EVT_OBSTACLE_TURN_RIGHT, &start));
}
TEST(DrivingFsm, T8_T9_TurningKeepsTurning) {
    bool start = true;
    EXPECT_EQ(MODE_TURNING_LEFT, driving_fsm_step(MODE_TURNING_LEFT, EVT_TURNING, &start));
    EXPECT_FALSE(start);
    EXPECT_EQ(MODE_TURNING_RIGHT, driving_fsm_step(MODE_TURNING_RIGHT, EVT_TURNING, &start));
}
TEST(DrivingFsm, T10_TurnCompleteGoesForward) {
    bool start = true;
    EXPECT_EQ(MODE_FORWARD, driving_fsm_step(MODE_TURNING_LEFT, EVT_PATH_CLEAR, &start));
}
TEST(DrivingFsm, NullTurnStartIsAllowed) {
    EXPECT_EQ(MODE_TURNING_LEFT, driving_fsm_step(MODE_FORWARD, EVT_OBSTACLE_TURN_LEFT, nullptr));
}

// ---------- SA 2.2 driving_update (REQ-13: 3 turning ticks) ----------
TEST(DrivingUpdate, REQ13_TurnLastsExactlyThreeTicks) {
    DrivingState d;
    driving_init(&d);
    DrivingTrace tr;
    EXPECT_EQ(MODE_TURNING_LEFT, driving_update(&d, opt(true, SIDE_LEFT_OPEN), &tr));
    EXPECT_TRUE(tr.turn_start);
    EXPECT_EQ(MODE_FORWARD, tr.previous_mode);
    EXPECT_EQ(MODE_TURNING_LEFT, driving_update(&d, opt(true, SIDE_LEFT_OPEN), &tr));
    EXPECT_EQ(EVT_TURNING, tr.event);
    EXPECT_EQ(MODE_TURNING_LEFT, driving_update(&d, opt(true, SIDE_LEFT_OPEN), &tr));
    EXPECT_EQ(MODE_FORWARD, driving_update(&d, opt(false, SIDE_LEFT_OPEN), &tr));
    EXPECT_TRUE(tr.turn_complete);
}
TEST(DrivingUpdate, TraceIsOptional) {
    DrivingState d;
    driving_init(&d);
    EXPECT_EQ(MODE_BACKWARD, driving_update(&d, opt(true, SIDE_BOTH_BLOCKED), nullptr));
}
TEST(DrivingUpdate, NullStateReturnsForward) {
    EXPECT_EQ(MODE_FORWARD, driving_update(nullptr, opt(true, SIDE_LEFT_OPEN), nullptr));
    driving_init(nullptr);
}

// ---------- SA 3.1 Power-Up (REQ-16, A-05, A-06) ----------
TEST(PowerUp, REQ16_ThreeTicksAfterDust) {
    PowerUpState p;
    powerup_init(&p);
    EXPECT_FALSE(powerup_update(&p, false, MODE_FORWARD));
    EXPECT_TRUE(powerup_update(&p, true, MODE_FORWARD));
    EXPECT_TRUE(powerup_update(&p, false, MODE_FORWARD));
    EXPECT_TRUE(powerup_update(&p, false, MODE_FORWARD));
    EXPECT_FALSE(powerup_update(&p, false, MODE_FORWARD));
}
TEST(PowerUp, A06_DustAgainRestartsTimer) {
    PowerUpState p;
    powerup_init(&p);
    powerup_update(&p, true, MODE_FORWARD);
    powerup_update(&p, false, MODE_FORWARD);
    EXPECT_TRUE(powerup_update(&p, true, MODE_FORWARD));
    EXPECT_TRUE(powerup_update(&p, false, MODE_FORWARD));
    EXPECT_TRUE(powerup_update(&p, false, MODE_FORWARD));
    EXPECT_FALSE(powerup_update(&p, false, MODE_FORWARD));
}
TEST(PowerUp, A05_A07_NotForwardCancelsAndIgnoresDust) {
    PowerUpState p;
    powerup_init(&p);
    powerup_update(&p, true, MODE_FORWARD);
    EXPECT_FALSE(powerup_update(&p, false, MODE_TURNING_LEFT));
    EXPECT_EQ(0u, p.timer);
    EXPECT_FALSE(powerup_update(&p, true, MODE_BACKWARD));
    EXPECT_FALSE(powerup_update(&p, false, MODE_FORWARD));
}
TEST(PowerUp, NullStateIsInactive) {
    powerup_init(nullptr);
    EXPECT_FALSE(powerup_update(nullptr, true, MODE_FORWARD));
}

// ---------- SA 2.4 / 3.2 Outputs (REQ-14 ~ REQ-18) ----------
TEST(Output, REQ14_DirectionMapping) {
    EXPECT_EQ(DIR_FORWARD, output_direction(MODE_FORWARD));
    EXPECT_EQ(DIR_BACKWARD, output_direction(MODE_BACKWARD));
    EXPECT_EQ(DIR_TURN_LEFT, output_direction(MODE_TURNING_LEFT));
    EXPECT_EQ(DIR_TURN_RIGHT, output_direction(MODE_TURNING_RIGHT));
}
TEST(Output, REQ17_REQ18_CleanMapping) {
    EXPECT_EQ(CLEAN_ON, output_clean(MODE_FORWARD, false));
    EXPECT_EQ(CLEAN_UP, output_clean(MODE_FORWARD, true));
    EXPECT_EQ(CLEAN_OFF, output_clean(MODE_BACKWARD, true));
    EXPECT_EQ(CLEAN_OFF, output_clean(MODE_TURNING_LEFT, false));
    EXPECT_EQ(CLEAN_OFF, output_clean(MODE_TURNING_RIGHT, true));
}
