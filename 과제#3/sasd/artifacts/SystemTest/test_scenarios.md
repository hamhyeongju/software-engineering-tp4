# RVC System Test Scenarios

Generated with skill `systemtesting-simulator` (template `test-scenarios.md`). Grid 10x10 (the template line "Grid: 15x15" contradicts the skill constraint "Use a 10x10 grid"; 10x10 is used). The outer border acts as a wall. Coordinates: x → right, y ↓ down. Max ticks ≤ 100.

## Essential Functions

| ID | Function |
|---|---|
| F1 | Straight forward cleaning |
| F2 | Front avoidance – left turn |
| F3 | Front avoidance – right turn |
| F4 | All-blocked backward until side opens |
| F5 | 3-tick turn |
| F6 | Dust power-up (3 ticks clean_up) |
| F7 | clean_off while backward/turning |
| F8 | Resume forward with clean_on |
| F9 | Front interrupt latch |
| F10 | Periodic side/dust sampling |

## ST-01 Straight run to the wall

- Initial Configuration: Grid 10x10 · RVC Start (4,8) · Direction N · Max Ticks 20
- Obstacles: none
- Dust: none
- Test Objectives: F1 Straight forward cleaning, F2 Front avoidance – left turn, F5 3-tick turn, F7 clean_off while backward/turning, F8 Resume forward with clean_on
- Requirement Traceability: REQ-02, REQ-03, REQ-12, REQ-13, REQ-17, REQ-18; SA: Event List, dfd_level_4_fsm.md, process_specification.md
- Expected Behavior: Moves forward with clean_on to y=0; at the wall turns left for 3 ticks with clean_off (both sides open → left), then goes forward west with clean_on.
- Human Evaluation: Result Pending · Evaluator: — · Observations: see test_results.md

## ST-02 Front obstacle, both sides open (left priority)

- Initial Configuration: Grid 10x10 · RVC Start (4,7) · Direction N · Max Ticks 15
- Obstacles: (4,3)
- Dust: none
- Test Objectives: F2 Front avoidance – left turn, F5 3-tick turn, F7 clean_off while backward/turning, F8 Resume forward with clean_on, F9 Front interrupt latch
- Requirement Traceability: REQ-03, REQ-08, REQ-12, REQ-13, REQ-17; SA: Event List, dfd_level_4_fsm.md, process_specification.md
- Expected Behavior: Stops cleaning in front of (4,3) at (4,4), turns left for 3 ticks, then moves west with clean_on.
- Human Evaluation: Result Pending · Evaluator: — · Observations: see test_results.md

## ST-03 Front and left blocked → right turn

- Initial Configuration: Grid 10x10 · RVC Start (4,7) · Direction N · Max Ticks 15
- Obstacles: (4,3), (3,4)
- Dust: none
- Test Objectives: F3 Front avoidance – right turn, F5 3-tick turn, F7 clean_off while backward/turning, F8 Resume forward with clean_on, F10 Periodic side/dust sampling
- Requirement Traceability: REQ-03, REQ-09, REQ-10, REQ-13, REQ-17; SA: Event List, dfd_level_4_fsm.md, process_specification.md
- Expected Behavior: At (4,4) front and left are blocked, right is open → Turn Right for 3 ticks, then forward east.
- Human Evaluation: Result Pending · Evaluator: — · Observations: see test_results.md

## ST-04 Dead end: backward until left opens

- Initial Configuration: Grid 10x10 · RVC Start (4,8) · Direction N · Max Ticks 25
- Obstacles: (4,2), (3,3), (3,4), (3,5), (5,3), (5,4), (5,5)
- Dust: none
- Test Objectives: F4 All-blocked backward until side opens, F2 Front avoidance – left turn, F5 3-tick turn, F7 clean_off while backward/turning
- Requirement Traceability: REQ-04, REQ-12, REQ-13, REQ-17, REQ-19; SA: Event List, dfd_level_4_fsm.md, process_specification.md
- Expected Behavior: At (4,3) all three sides blocked → Backward (clean_off) through (4,4),(4,5) until (4,6) where both sides open → Turn Left (left priority), then forward.
- Human Evaluation: Result Pending · Evaluator: — · Observations: see test_results.md

## ST-05 Dust on the path

- Initial Configuration: Grid 10x10 · RVC Start (4,8) · Direction N · Max Ticks 12
- Obstacles: none
- Dust: (4,6)
- Test Objectives: F1 Straight forward cleaning, F6 Dust power-up (3 ticks clean_up), F8 Resume forward with clean_on, F10 Periodic side/dust sampling
- Requirement Traceability: REQ-05, REQ-11, REQ-16, REQ-18; SA: Event List, dfd_level_4_fsm.md, process_specification.md
- Expected Behavior: At (4,6) dust detected → clean_up for exactly 3 ticks while moving forward, then clean_on.
- Human Evaluation: Result Pending · Evaluator: — · Observations: see test_results.md

## ST-06 Consecutive dust restarts power-up

- Initial Configuration: Grid 10x10 · RVC Start (4,8) · Direction N · Max Ticks 12
- Obstacles: none
- Dust: (4,6), (4,5)
- Test Objectives: F1 Straight forward cleaning, F6 Dust power-up (3 ticks clean_up), F8 Resume forward with clean_on, F10 Periodic side/dust sampling
- Requirement Traceability: REQ-05, REQ-16, REQ-18; SA: Event List, dfd_level_4_fsm.md, process_specification.md
- Expected Behavior: Dust at (4,6) and (4,5): clean_up starts at (4,6) and is extended by the second dust (A-06), 4 clean_up ticks in total, then clean_on.
- Human Evaluation: Result Pending · Evaluator: — · Observations: see test_results.md

## ST-07 Dust just before an obstacle

- Initial Configuration: Grid 10x10 · RVC Start (4,7) · Direction N · Max Ticks 15
- Obstacles: (4,2)
- Dust: (4,4)
- Test Objectives: F6 Dust power-up (3 ticks clean_up), F2 Front avoidance – left turn, F7 clean_off while backward/turning, F5 3-tick turn
- Requirement Traceability: REQ-03, REQ-16, REQ-17; SA: Event List, dfd_level_4_fsm.md, process_specification.md
- Expected Behavior: clean_up starts at (4,4); at (4,3) the front obstacle forces a turn and clean_off has priority (power-up cancelled, A-05).
- Human Evaluation: Result Pending · Evaluator: — · Observations: see test_results.md

## ST-08 Dead end: backward until right opens

- Initial Configuration: Grid 10x10 · RVC Start (4,8) · Direction N · Max Ticks 25
- Obstacles: (4,2), (3,3), (3,4), (3,5), (3,6), (5,3), (5,4)
- Dust: none
- Test Objectives: F4 All-blocked backward until side opens, F3 Front avoidance – right turn, F5 3-tick turn, F7 clean_off while backward/turning
- Requirement Traceability: REQ-04, REQ-13, REQ-17, REQ-19; SA: Event List, dfd_level_4_fsm.md, process_specification.md
- Expected Behavior: Backward from (4,3); at (4,5) left still blocked but right open → Turn Right for 3 ticks, then forward east.
- Human Evaluation: Result Pending · Evaluator: — · Observations: see test_results.md

## ST-09 Corner: wall in front and on the left

- Initial Configuration: Grid 10x10 · RVC Start (0,4) · Direction N · Max Ticks 15
- Obstacles: none
- Dust: none
- Test Objectives: F1 Straight forward cleaning, F3 Front avoidance – right turn, F5 3-tick turn, F8 Resume forward with clean_on
- Requirement Traceability: REQ-02, REQ-03, REQ-13; SA: Event List, dfd_level_4_fsm.md, process_specification.md
- Expected Behavior: Reaches (0,0); front and left are walls → Turn Right, then forward east along the top wall.
- Human Evaluation: Result Pending · Evaluator: — · Observations: see test_results.md

## ST-10 Empty room for 100 ticks

- Initial Configuration: Grid 10x10 · RVC Start (4,4) · Direction N · Max Ticks 100
- Obstacles: none
- Dust: none
- Test Objectives: F1 Straight forward cleaning, F2 Front avoidance – left turn, F5 3-tick turn, F7 clean_off while backward/turning, F8 Resume forward with clean_on
- Requirement Traceability: REQ-02, REQ-03, REQ-12, REQ-13; SA: Event List, dfd_level_4_fsm.md, process_specification.md
- Expected Behavior: Repeats forward → left turn at each wall; never enters a wall; cleaner is clean_on only while forward.
- Human Evaluation: Result Pending · Evaluator: — · Observations: see test_results.md

## ST-11 Dense obstacle field

- Initial Configuration: Grid 10x10 · RVC Start (4,4) · Direction N · Max Ticks 100
- Obstacles: (4,1), (1,2), (2,6), (3,5), (0,8), (6,9), (7,3), (8,6)
- Dust: (3,2), (2,4), (5,9)
- Test Objectives: F1 Straight forward cleaning, F2 Front avoidance – left turn, F3 Front avoidance – right turn, F6 Dust power-up (3 ticks clean_up), F7 clean_off while backward/turning
- Requirement Traceability: REQ-02, REQ-03, REQ-05, REQ-12, REQ-16, REQ-17; SA: Event List, dfd_level_4_fsm.md, process_specification.md
- Expected Behavior: Avoids every obstacle on its path (left turns, right turn when left is blocked), powers up on dust, never collides. (Revised v2: v1 obstacles were never on the path.)
- Human Evaluation: Result Pending · Evaluator: — · Observations: see test_results.md

## ST-12 Narrow corridor with dust

- Initial Configuration: Grid 10x10 · RVC Start (4,8) · Direction N · Max Ticks 15
- Obstacles: (3,2), (3,3), (3,4), (3,5), (3,6), (5,2), (5,3), (5,4), (5,5), (5,6)
- Dust: (4,4)
- Test Objectives: F1 Straight forward cleaning, F6 Dust power-up (3 ticks clean_up), F10 Periodic side/dust sampling, F2 Front avoidance – left turn
- Requirement Traceability: REQ-02, REQ-03, REQ-09, REQ-10, REQ-16; SA: Event List, dfd_level_4_fsm.md, process_specification.md
- Expected Behavior: Side obstacles alone do not trigger avoidance: goes straight through the corridor with clean_up at (4,4); turns only at the top wall.
- Human Evaluation: Result Pending · Evaluator: — · Observations: see test_results.md

## ST-13 Deep dead end (4 backward ticks)

- Initial Configuration: Grid 10x10 · RVC Start (4,9) · Direction N · Max Ticks 30
- Obstacles: (4,1), (3,2), (3,3), (3,4), (3,5), (5,2), (5,3), (5,4), (5,5)
- Dust: none
- Test Objectives: F4 All-blocked backward until side opens, F2 Front avoidance – left turn, F5 3-tick turn, F7 clean_off while backward/turning
- Requirement Traceability: REQ-04, REQ-12, REQ-19; SA: Event List, dfd_level_4_fsm.md, process_specification.md
- Expected Behavior: Backward from (4,2) for 4 ticks to (4,6) where both sides open → Turn Left.
- Human Evaluation: Result Pending · Evaluator: — · Observations: see test_results.md

## ST-14 Dust while backing (ignored)

- Initial Configuration: Grid 10x10 · RVC Start (4,8) · Direction N · Max Ticks 25
- Obstacles: (4,2), (3,3), (3,4), (3,5), (5,3), (5,4), (5,5)
- Dust: (4,3)
- Test Objectives: F4 All-blocked backward until side opens, F6 Dust power-up (3 ticks clean_up), F7 clean_off while backward/turning, F10 Periodic side/dust sampling
- Requirement Traceability: REQ-04, REQ-16, REQ-17; SA: Event List, dfd_level_4_fsm.md, process_specification.md
- Expected Behavior: Dust lies in the dead-end cell (4,3). At (4,3) the dust sensor is 1 but the RVC is backing, so the cleaner stays clean_off and the dust is not used (A-07). (Revised v2: in v1 the dust was cleaned on the way in.)
- Human Evaluation: Result Pending · Evaluator: — · Observations: see test_results.md

## ST-15 Second obstacle right after a turn

- Initial Configuration: Grid 10x10 · RVC Start (4,7) · Direction N · Max Ticks 20
- Obstacles: (4,3), (2,4)
- Dust: none
- Test Objectives: F2 Front avoidance – left turn, F5 3-tick turn, F7 clean_off while backward/turning, F8 Resume forward with clean_on
- Requirement Traceability: REQ-03, REQ-12, REQ-13; SA: Event List, dfd_level_4_fsm.md, process_specification.md
- Expected Behavior: Turns left at (4,4), moves to (3,4), meets (2,4) → turns left again (now heading south).
- Human Evaluation: Result Pending · Evaluator: — · Observations: see test_results.md

## ST-16 Right turn then dust

- Initial Configuration: Grid 10x10 · RVC Start (4,7) · Direction N · Max Ticks 18
- Obstacles: (4,3), (3,4)
- Dust: (6,4), (7,4)
- Test Objectives: F3 Front avoidance – right turn, F5 3-tick turn, F6 Dust power-up (3 ticks clean_up), F8 Resume forward with clean_on
- Requirement Traceability: REQ-03, REQ-13, REQ-16, REQ-18; SA: Event List, dfd_level_4_fsm.md, process_specification.md
- Expected Behavior: Right turn at (4,4), then forward east; clean_up starts at (6,4) and is extended at (7,4).
- Human Evaluation: Result Pending · Evaluator: — · Observations: see test_results.md

## ST-17 Start facing east toward an obstacle

- Initial Configuration: Grid 10x10 · RVC Start (4,4) · Direction E · Max Ticks 15
- Obstacles: (7,4)
- Dust: none
- Test Objectives: F1 Straight forward cleaning, F2 Front avoidance – left turn, F5 3-tick turn, F9 Front interrupt latch
- Requirement Traceability: REQ-02, REQ-03, REQ-08, REQ-12; SA: Event List, dfd_level_4_fsm.md, process_specification.md
- Expected Behavior: Moves east to (6,4); front interrupt from (7,4) → Turn Left (north) for 3 ticks.
- Human Evaluation: Result Pending · Evaluator: — · Observations: see test_results.md

## ST-18 Start facing a wall

- Initial Configuration: Grid 10x10 · RVC Start (4,9) · Direction S · Max Ticks 10
- Obstacles: none
- Dust: none
- Test Objectives: F9 Front interrupt latch, F2 Front avoidance – left turn, F5 3-tick turn, F8 Resume forward with clean_on
- Requirement Traceability: REQ-03, REQ-08, REQ-12, REQ-13; SA: Event List, dfd_level_4_fsm.md, process_specification.md
- Expected Behavior: Front interrupt is raised before tick 1 (wall south). Turn Left (to east) for 3 ticks, then forward.
- Human Evaluation: Result Pending · Evaluator: — · Observations: see test_results.md

## ST-19 Boxed in at start, one backward step

- Initial Configuration: Grid 10x10 · RVC Start (4,4) · Direction N · Max Ticks 12
- Obstacles: (4,3), (3,4), (5,4)
- Dust: none
- Test Objectives: F4 All-blocked backward until side opens, F2 Front avoidance – left turn, F5 3-tick turn, F9 Front interrupt latch
- Requirement Traceability: REQ-04, REQ-08, REQ-12, REQ-19; SA: Event List, dfd_level_4_fsm.md, process_specification.md
- Expected Behavior: All three sides blocked at tick 1 → one Backward step to (4,5), both sides open → Turn Left.
- Human Evaluation: Result Pending · Evaluator: — · Observations: see test_results.md

## ST-20 Fully enclosed (rear also blocked)

- Initial Configuration: Grid 10x10 · RVC Start (4,4) · Direction N · Max Ticks 20
- Obstacles: (4,3), (3,4), (5,4), (4,5)
- Dust: none
- Test Objectives: F4 All-blocked backward until side opens, F7 clean_off while backward/turning, F9 Front interrupt latch
- Requirement Traceability: REQ-04, REQ-17, REQ-19; SA: Event List, dfd_level_4_fsm.md, process_specification.md
- Expected Behavior: Requirements define no rear sensor (A-03). Expected: Backward with clean_off; what happens when it cannot move back is not specified.
- Human Evaluation: Result Pending · Evaluator: — · Observations: see test_results.md
