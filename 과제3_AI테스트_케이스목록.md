# 과제 #3 AI 테스트 케이스 목록 (PART 2 비교용)

> 출처: `과제#3/sasd/tests/test_controller.cpp` (10), `test_modules.cpp` (30) — **총 40 케이스**
> 프레임워크: GoogleTest (C++), SUT는 C11 (`extern "C"`로 include)
> ⚠️ **이 목록은 분석·비교 자료다. PART 1에서 이 케이스를 복사·개조해 쓰면 요건 위반.**

---

## 0. 요약

| 항목 | 값 |
|---|---|
| 총 케이스 | 40 |
| Controller 레벨 (`rvc_controller_tick` 등) | 10 |
| 모듈 레벨 (sensor/avoidance/timer/fsm/powerup/output) | 30 |
| REQ 번호를 이름에 표기 | 21 |
| FSM 전이 번호(T1~T10) 표기 | 6 |
| 표기 없는 케이스 (null 방어·경계) | 13 |
| 파일 | `test_controller.cpp`, `test_modules.cpp` |

---

## 1. Controller 레벨 — `test_controller.cpp`

Fixture: `rvc_controller_init(&c)` 후 `tick(l, r, d)` = `rvc_controller_tick(&c, l, r, d)`. 전방 센서는 `rvc_controller_on_front_interrupt(&c, bool)`로 주입.

| ID | 케이스 이름 | 대상 | 입력 | 기대 결과 | 근거 |
|---|---|---|---|---|---|
| C-01 | `REQ02_InitialForwardWithCleaning` | `rvc_controller_tick` | tick(0,0,0) 1회 | FORWARD, CLEAN_ON, tick==1 | REQ-02 |
| C-02 | `REQ03_REQ12_REQ13_FrontObstacleTurnsLeftForThreeTicksWithCleanOff` | tick | front=1 후 tick 3회, 이후 front=0 tick 1회 | 3회 모두 TURN_LEFT·CLEAN_OFF → 이후 FORWARD·CLEAN_ON | REQ-03/12/13 |
| C-03 | `REQ03_TurnsRightWhenLeftBlocked` | tick | front=1, tick(l=1, r=0, d=0) | TURN_RIGHT, mode==TURNING_RIGHT | REQ-03 |
| C-04 | `REQ04_REQ19_BackwardUntilSideOpensThenTurn` | tick | front=1 → tick(1,1,0); front=0 → tick(1,1,0)×2; tick(1,0,0)×3; tick(1,0,0) | BACKWARD·CLEAN_OFF → BACKWARD 유지 → TURN_RIGHT×3 → FORWARD | REQ-04/19 |
| C-05 | `REQ12_BackwardPrefersLeftWhenBothOpen` | tick | front=1, tick(1,1,0) 후 tick(0,0,0) | TURN_LEFT (양쪽 open 시 좌 우선) | REQ-12 |
| C-06 | `REQ05_REQ16_REQ18_DustGivesThreeTicksCleanUp` | tick | tick(0,0,1) 후 tick()×3 | CLEAN_UP×3 → CLEAN_ON | REQ-05/16/18 |
| C-07 | `REQ17_ObstacleCancelsPowerUp` | tick | tick(0,0,1) → front=1 → tick() | CLEAN_OFF, powerup_timer==0 | REQ-17 |
| C-08 | `A04_TurnCompletionRechecksFront` | tick | front=1, tick×3, tick() | 계속 TURN_LEFT, turn_start==true | A-04 |
| C-09 | `SnapshotRecordsInputsAndState` | `rvc_controller_snapshot` | front=1, tick(1,0,1) | front=T, left=T, right=F, dust=T, previous_mode=FORWARD, mode=TURNING_RIGHT, event=EVT_OBSTACLE_TURN_RIGHT, turn_timer=2, powerup_active=F | — (내부 상태 노출) |
| C-10 | `ControllerNull.NullControllerIsSafe` | init/tick/snapshot | controller=nullptr, front=true, tick(0,0,0) | FORWARD, CLEAN_OFF, snapshot==nullptr (크래시 없음) | — (null 방어) |

---

## 2. 모듈 레벨 — `test_modules.cpp`

### 2.1 SensorInput (SA 1.1~1.4)

| ID | 케이스 이름 | 대상 | 입력 | 기대 결과 | 근거 |
|---|---|---|---|---|---|
| M-01 | `REQ08_FrontValueIsLatchedUntilNextInterrupt` | `sensor_sample` / `sensor_latch_front` | sample(front=0) → latch(1) → sample×2 → latch(0) → sample | front: F → T → T → F (인터럽트 전까지 유지) | REQ-08 |
| M-02 | `REQ09_REQ10_REQ11_PeriodicValuesAreSampled` | `sensor_sample` | (l=1,r=0,dust=true) → (l=0,r=1,dust=false) | left/right/dust가 매 샘플마다 갱신 | REQ-09/10/11 |
| M-03 | `NullPointersAreIgnored` | `sensor_*` | 상태·dust 포인터 nullptr, (1,1,1) | front=F, left=T (크래시 없음) | — (null 방어) |

### 2.2 Avoidance (SA 2.1)

| ID | 케이스 이름 | 대상 | 입력 | 기대 결과 | 근거 |
|---|---|---|---|---|---|
| M-04 | `FrontClearIsNotBlocked` | `avoidance_evaluate` | {front=0, left=1, right=1} | front_blocked==false | — |
| M-05 | `REQ12_LeftHasPriorityWhenBothSidesOpen` | `avoidance_evaluate` | {1, 0, 0} | front_blocked, side=LEFT_OPEN | REQ-12 |
| M-06 | `REQ03_RightWhenLeftBlocked` | `avoidance_evaluate` | {1, 1, 0} | side=RIGHT_OPEN | REQ-03 |
| M-07 | `REQ04_AllBlocked` | `avoidance_evaluate` | {1, 1, 1} | side=BOTH_BLOCKED | REQ-04 |
| M-08 | `NullStatusIsTreatedAsClear` | `avoidance_evaluate` | nullptr | front_blocked=false, LEFT_OPEN | — (null 방어) |

### 2.3 TurnTimer (SA 2.3)

| ID | 케이스 이름 | 대상 | 입력 | 기대 결과 | 근거 |
|---|---|---|---|---|---|
| M-09 | `REQ13_CompletesAfterThreeConsumes` | `turn_timer_*` | start → consume×2 → consume → consume(초과) | 2회까지 미완료, 3회에 완료, 초과 시 remaining==0 (언더플로 없음) | REQ-13 |
| M-10 | `NullPointersAreIgnored` | `turn_timer_*` | nullptr | complete()==true, 크래시 없음 | — (null 방어) |

### 2.4 DetectEvent (SA 2.2.1)

| ID | 케이스 이름 | 대상 | 입력 | 기대 결과 | 근거 |
|---|---|---|---|---|---|
| M-11 | `ForwardPathClear` | `driving_detect_event` | (FORWARD, {0,BOTH}, turn_complete=true) | EVT_PATH_CLEAR | — |
| M-12 | `ForwardObstacleUsesSideOption` | `driving_detect_event` | (FORWARD,{1,LEFT},T), (FORWARD,{1,RIGHT},T), (FORWARD,{1,BOTH},T) | TURN_LEFT / TURN_RIGHT / ALL_BLOCKED | REQ-03/04 |
| M-13 | `TurningUntilComplete` | `driving_detect_event` | (TURNING_LEFT,{1,LEFT},F), (TURNING_RIGHT,{?,LEFT},F), (TURNING_LEFT,{0,LEFT},T) | EVT_TURNING ×2, EVT_PATH_CLEAR | REQ-13 |
| M-14 | `REQ19_BackwardUsesSidesEvenIfFrontClear` | `driving_detect_event` | (BACKWARD,{0,BOTH},T), (BACKWARD,{0,LEFT},T), (BACKWARD,{1,RIGHT},T) | ALL_BLOCKED / TURN_LEFT / TURN_RIGHT (전방 clear여도 측면 기준) | REQ-19 |

### 2.5 DrivingFsm (FSM T1~T10)

| ID | 케이스 이름 | 대상 | 입력 | 기대 결과 | 근거 |
|---|---|---|---|---|---|
| M-15 | `T1_ForwardStaysForward` | `driving_fsm_step` | (FORWARD, PATH_CLEAR, start=1) | FORWARD, start=false | T1 |
| M-16 | `T2_T3_ForwardToTurning` | `driving_fsm_step` | (FORWARD, TURN_LEFT), (FORWARD, TURN_RIGHT) | TURNING_LEFT / TURNING_RIGHT, start=true | T2·T3 |
| M-17 | `T4_T5_Backward` | `driving_fsm_step` | (FORWARD, ALL_BLOCKED, start=1), (BACKWARD, ALL_BLOCKED) | BACKWARD ×2, start=false | T4·T5 |
| M-18 | `T6_T7_BackwardToTurning` | `driving_fsm_step` | (BACKWARD, TURN_LEFT), (BACKWARD, TURN_RIGHT) | TURNING_LEFT / TURNING_RIGHT | T6·T7 |
| M-19 | `T8_T9_TurningKeepsTurning` | `driving_fsm_step` | (TURNING_LEFT, EVT_TURNING), (TURNING_RIGHT, EVT_TURNING) | 상태 유지, start=false | T8·T9 |
| M-20 | `T10_TurnCompleteGoesForward` | `driving_fsm_step` | (TURNING_LEFT, PATH_CLEAR) | FORWARD | T10 |
| M-21 | `NullTurnStartIsAllowed` | `driving_fsm_step` | (FORWARD, TURN_LEFT, start=nullptr) | TURNING_LEFT, 크래시 없음 | — (null 방어) |

### 2.6 DrivingUpdate (REQ-13, 3 tick)

| ID | 케이스 이름 | 대상 | 입력 | 기대 결과 | 근거 |
|---|---|---|---|---|---|
| M-22 | `REQ13_TurnLastsExactlyThreeTicks` | `driving_update` | {1,LEFT} → {1,LEFT} → {1,LEFT} → {0,LEFT} | TURNING_LEFT×3 (2번째는 event=TURNING) → FORWARD, turn_complete=true | REQ-13 |
| M-23 | `TraceIsOptional` | `driving_update` | {1,BOTH}, trace=nullptr | BACKWARD, 크래시 없음 | — (null 방어) |
| M-24 | `NullStateReturnsForward` | `driving_update` / `driving_init` | state=nullptr | FORWARD, init 무시 | — (null 방어) |

### 2.7 PowerUp (SA 3.1)

| ID | 케이스 이름 | 대상 | 입력 | 기대 결과 | 근거 |
|---|---|---|---|---|---|
| M-25 | `REQ16_ThreeTicksAfterDust` | `powerup_update` | dust: 0 → 1 → 0 → 0 → 0 (mode=FORWARD) | F → T → T → T → F (3 tick) | REQ-16 |
| M-26 | `A06_DustAgainRestartsTimer` | `powerup_update` | 1,0,1,0,0,0 | T,T,T,T,T,F (재감지 시 타이머 재시작) | A-06 |
| M-27 | `A05_A07_NotForwardCancelsAndIgnoresDust` | `powerup_update` | (1,FORWARD) → (0,TURNING_LEFT) → (1,BACKWARD) → (0,FORWARD) | T → F(timer=0) → F → F | A-05/A-07 |
| M-28 | `NullStateIsInactive` | `powerup_update` | state=nullptr, dust=1 | false | — (null 방어) |

### 2.8 Output (SA 2.4 / 3.2)

| ID | 케이스 이름 | 대상 | 입력 | 기대 결과 | 근거 |
|---|---|---|---|---|---|
| M-29 | `REQ14_DirectionMapping` | `output_direction` | FORWARD / BACKWARD / TURNING_LEFT / TURNING_RIGHT | DIR_FORWARD / DIR_BACKWARD / DIR_TURN_LEFT / DIR_TURN_RIGHT | REQ-14 |
| M-30 | `REQ17_REQ18_CleanMapping` | `output_clean` | (FORWARD,0) (FORWARD,1) (BACKWARD,1) (TURNING_LEFT,0) (TURNING_RIGHT,1) | CLEAN_ON / CLEAN_UP / CLEAN_OFF / CLEAN_OFF / CLEAN_OFF | REQ-17/18 |

---

## 3. PART 2에서 바로 쓸 관찰 포인트

사실만 정리(우열 판단 아님) — 보고서에서 "왜 그렇게 했는가"로 확장할 재료.

1. **테스트 단위가 모듈까지 내려감** — 40개 중 30개가 개별 모듈 함수(sensor/avoidance/timer/fsm/powerup/output) 단위. Controller 통합 테스트는 10개.
2. **null 방어 테스트 8개** (M-03, M-08, M-10, M-21, M-23, M-24, M-28, C-10). 명세에는 없는 케이스 → 코드 구조를 보고 추가한 성격.
3. **FSM 전이 T1~T10을 1:1로 테스트** (M-15~M-20) → SA 산출물의 전이표를 그대로 옮긴 흔적.
4. **경계 반복은 명시적** — 3 tick(turn/clean_up)을 루프 대신 손으로 나열.
5. **REQ 번호 추적률 27/40** — 이름에 요구사항·전이 ID를 붙임. 나머지 13개는 내부 상태·null 중심.
6. **프레임워크는 GoogleTest 하나** — CUnit에 해당하는 테스트는 없음(과제 #4에서 사람이 추가).
7. **assertion은 대부분 EXPECT_EQ 1~3개** — 스냅샷 케이스(C-09)만 9개.

---

## 4. 다음 단계

- [ ] 이 목록을 기준으로 PART 1의 TC 목록(TC-01~16)과 **1:1 대응표** 만들기 (같은 케이스 / 다른 케이스 구분)
- [ ] 과제 #3 테스트를 현재 코드에서 실행해 통과율·커버리지 기록 (기준선)
- [ ] 팀원3이 재구현할 경우, 새 코드에서 이 테스트가 컴파일되는지 확인 (안 되면 케이스 단위 비교로 전환)
