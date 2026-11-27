// Controller-level tests derived from the Event List and requirements (one tick = one rvc_controller_tick call).
#include <gtest/gtest.h>

extern "C" {
#include "rvc_controller.h"
}

class ControllerTest : public ::testing::Test {
protected:
    RvcController c;
    void SetUp() override { rvc_controller_init(&c); }
    RvcOutput tick(bool l = false, bool r = false, bool d = false) { return rvc_controller_tick(&c, l, r, d); }
};

TEST_F(ControllerTest, REQ02_InitialForwardWithCleaning) {
    RvcOutput o = tick();
    EXPECT_EQ(DIR_FORWARD, o.direction);
    EXPECT_EQ(CLEAN_ON, o.clean);
    EXPECT_EQ(1u, rvc_controller_snapshot(&c)->tick);
}

TEST_F(ControllerTest, REQ03_REQ12_REQ13_FrontObstacleTurnsLeftForThreeTicksWithCleanOff) {
    rvc_controller_on_front_interrupt(&c, true);
    for (int i = 0; i < 3; ++i) {
        RvcOutput o = tick();
        EXPECT_EQ(DIR_TURN_LEFT, o.direction) << "tick " << i;
        EXPECT_EQ(CLEAN_OFF, o.clean);
    }
    rvc_controller_on_front_interrupt(&c, false);
    RvcOutput o = tick();
    EXPECT_EQ(DIR_FORWARD, o.direction);
    EXPECT_EQ(CLEAN_ON, o.clean);  // REQ-03: goes forward with cleaning
}

TEST_F(ControllerTest, REQ03_TurnsRightWhenLeftBlocked) {
    rvc_controller_on_front_interrupt(&c, true);
    EXPECT_EQ(DIR_TURN_RIGHT, tick(true, false).direction);
    EXPECT_EQ(MODE_TURNING_RIGHT, rvc_controller_snapshot(&c)->mode);
}

TEST_F(ControllerTest, REQ04_REQ19_BackwardUntilSideOpensThenTurn) {
    rvc_controller_on_front_interrupt(&c, true);
    EXPECT_EQ(DIR_BACKWARD, tick(true, true).direction);
    EXPECT_EQ(CLEAN_OFF, rvc_controller_snapshot(&c)->output.clean);
    rvc_controller_on_front_interrupt(&c, false);  // moved back, front no longer blocked
    EXPECT_EQ(DIR_BACKWARD, tick(true, true).direction);
    EXPECT_EQ(DIR_BACKWARD, tick(true, true).direction);
    EXPECT_EQ(DIR_TURN_RIGHT, tick(true, false).direction);  // right opened
    EXPECT_EQ(DIR_TURN_RIGHT, tick(true, false).direction);
    EXPECT_EQ(DIR_TURN_RIGHT, tick(true, false).direction);
    EXPECT_EQ(DIR_FORWARD, tick(true, false).direction);
}

TEST_F(ControllerTest, REQ12_BackwardPrefersLeftWhenBothOpen) {
    rvc_controller_on_front_interrupt(&c, true);
    tick(true, true);
    EXPECT_EQ(DIR_TURN_LEFT, tick(false, false).direction);
}

TEST_F(ControllerTest, REQ05_REQ16_REQ18_DustGivesThreeTicksCleanUp) {
    EXPECT_EQ(CLEAN_UP, tick(false, false, true).clean);
    EXPECT_EQ(CLEAN_UP, tick().clean);
    EXPECT_EQ(CLEAN_UP, tick().clean);
    EXPECT_EQ(CLEAN_ON, tick().clean);
}

TEST_F(ControllerTest, REQ17_ObstacleCancelsPowerUp) {
    tick(false, false, true);
    rvc_controller_on_front_interrupt(&c, true);
    RvcOutput o = tick();
    EXPECT_EQ(CLEAN_OFF, o.clean);
    EXPECT_EQ(0u, rvc_controller_snapshot(&c)->powerup_timer);
}

TEST_F(ControllerTest, A04_TurnCompletionRechecksFront) {
    rvc_controller_on_front_interrupt(&c, true);
    tick(); tick(); tick();  // 3 ticks turning left, front still blocked
    EXPECT_EQ(DIR_TURN_LEFT, tick().direction);  // new turn starts immediately
    EXPECT_TRUE(rvc_controller_snapshot(&c)->turn_start);
}

TEST_F(ControllerTest, SnapshotRecordsInputsAndState) {
    rvc_controller_on_front_interrupt(&c, true);
    tick(true, false, true);
    const RvcSnapshot *s = rvc_controller_snapshot(&c);
    EXPECT_TRUE(s->front);
    EXPECT_TRUE(s->left);
    EXPECT_FALSE(s->right);
    EXPECT_TRUE(s->dust);
    EXPECT_EQ(MODE_FORWARD, s->previous_mode);
    EXPECT_EQ(MODE_TURNING_RIGHT, s->mode);
    EXPECT_EQ(EVT_OBSTACLE_TURN_RIGHT, s->event);
    EXPECT_EQ(2u, s->turn_timer);
    EXPECT_FALSE(s->powerup_active);
}

TEST(ControllerNull, NullControllerIsSafe) {
    rvc_controller_init(nullptr);
    rvc_controller_on_front_interrupt(nullptr, true);
    RvcOutput o = rvc_controller_tick(nullptr, false, false, false);
    EXPECT_EQ(DIR_FORWARD, o.direction);
    EXPECT_EQ(CLEAN_OFF, o.clean);
    EXPECT_EQ(nullptr, rvc_controller_snapshot(nullptr));
}
