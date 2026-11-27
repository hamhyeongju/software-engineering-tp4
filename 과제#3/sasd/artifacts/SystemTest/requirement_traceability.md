# Requirement Traceability (System Test)

| Requirement | Scenarios | Unit tests (GoogleTest) | SA artifacts |
|---|---|---|---|
| REQ-01 | — | Clean output (A-01: mopping not separately specified) | Event List / DFD / P-Spec / FSM |
| REQ-02 | ST-01, ST-09, ST-10, ST-11, ST-12, ST-17 | ControllerTest.REQ02_*, DrivingFsm.T1 | Event List / DFD / P-Spec / FSM |
| REQ-03 | ST-01, ST-02, ST-03, ST-07, ST-09, ST-10, ST-11, ST-12, ST-15, ST-16, ST-17, ST-18 | ControllerTest.REQ03_*, Avoidance.REQ03_* | Event List / DFD / P-Spec / FSM |
| REQ-04 | ST-04, ST-08, ST-13, ST-14, ST-19, ST-20 | ControllerTest.REQ04_REQ19_*, Avoidance.REQ04_* | Event List / DFD / P-Spec / FSM |
| REQ-05 | ST-05, ST-06, ST-11 | ControllerTest.REQ05_* | Event List / DFD / P-Spec / FSM |
| REQ-06 | — | Scope (HW excluded), not testable | Event List / DFD / P-Spec / FSM |
| REQ-07 | — | Scope, not testable | Event List / DFD / P-Spec / FSM |
| REQ-08 | ST-02, ST-17, ST-18, ST-19 | SensorInput.REQ08_* | Event List / DFD / P-Spec / FSM |
| REQ-09 | ST-03, ST-12 | SensorInput.REQ09_* | Event List / DFD / P-Spec / FSM |
| REQ-10 | ST-03, ST-12 | SensorInput.REQ09_REQ10_REQ11_* | Event List / DFD / P-Spec / FSM |
| REQ-11 | ST-05 | SensorInput.REQ09_REQ10_REQ11_* | Event List / DFD / P-Spec / FSM |
| REQ-12 | ST-01, ST-02, ST-04, ST-10, ST-11, ST-13, ST-15, ST-17, ST-18, ST-19 | Avoidance.REQ12_*, ControllerTest.REQ12_* | Event List / DFD / P-Spec / FSM |
| REQ-13 | ST-01, ST-02, ST-03, ST-04, ST-08, ST-09, ST-10, ST-15, ST-16, ST-18 | TurnTimer.REQ13_*, DrivingUpdate.REQ13_* | Event List / DFD / P-Spec / FSM |
| REQ-14 | — | Output.REQ14_* | Event List / DFD / P-Spec / FSM |
| REQ-15 | — | Output.REQ17_REQ18_* | Event List / DFD / P-Spec / FSM |
| REQ-16 | ST-05, ST-06, ST-07, ST-11, ST-12, ST-14, ST-16 | PowerUp.REQ16_*, ControllerTest.REQ05_REQ16_* | Event List / DFD / P-Spec / FSM |
| REQ-17 | ST-01, ST-02, ST-03, ST-04, ST-07, ST-08, ST-11, ST-14, ST-20 | Output.REQ17_*, ControllerTest.REQ17_* | Event List / DFD / P-Spec / FSM |
| REQ-18 | ST-01, ST-05, ST-06, ST-16 | Output.REQ17_REQ18_* | Event List / DFD / P-Spec / FSM |
| REQ-19 | ST-04, ST-08, ST-13, ST-19, ST-20 | DetectEvent.REQ19_*, ControllerTest.REQ04_REQ19_* | Event List / DFD / P-Spec / FSM |

| Scenario | Essential Functions | Requirement IDs | SA Artifacts | Human Result |
|---|---|---|---|---|
| ST-01 | F1, F2, F5, F7, F8 | REQ-02, REQ-03, REQ-12, REQ-13, REQ-17, REQ-18 | FSM / Event List / Process Specification | Pending |
| ST-02 | F2, F5, F7, F8, F9 | REQ-03, REQ-08, REQ-12, REQ-13, REQ-17 | FSM / Event List / Process Specification | Pending |
| ST-03 | F3, F5, F7, F8, F10 | REQ-03, REQ-09, REQ-10, REQ-13, REQ-17 | FSM / Event List / Process Specification | Pending |
| ST-04 | F4, F2, F5, F7 | REQ-04, REQ-12, REQ-13, REQ-17, REQ-19 | FSM / Event List / Process Specification | Pending |
| ST-05 | F1, F6, F8, F10 | REQ-05, REQ-11, REQ-16, REQ-18 | FSM / Event List / Process Specification | Pending |
| ST-06 | F1, F6, F8, F10 | REQ-05, REQ-16, REQ-18 | FSM / Event List / Process Specification | Pending |
| ST-07 | F6, F2, F7, F5 | REQ-03, REQ-16, REQ-17 | FSM / Event List / Process Specification | Pending |
| ST-08 | F4, F3, F5, F7 | REQ-04, REQ-13, REQ-17, REQ-19 | FSM / Event List / Process Specification | Pending |
| ST-09 | F1, F3, F5, F8 | REQ-02, REQ-03, REQ-13 | FSM / Event List / Process Specification | Pending |
| ST-10 | F1, F2, F5, F7, F8 | REQ-02, REQ-03, REQ-12, REQ-13 | FSM / Event List / Process Specification | Pending |
| ST-11 | F1, F2, F3, F6, F7 | REQ-02, REQ-03, REQ-05, REQ-12, REQ-16, REQ-17 | FSM / Event List / Process Specification | Pending |
| ST-12 | F1, F6, F10, F2 | REQ-02, REQ-03, REQ-09, REQ-10, REQ-16 | FSM / Event List / Process Specification | Pending |
| ST-13 | F4, F2, F5, F7 | REQ-04, REQ-12, REQ-19 | FSM / Event List / Process Specification | Pending |
| ST-14 | F4, F6, F7, F10 | REQ-04, REQ-16, REQ-17 | FSM / Event List / Process Specification | Pending |
| ST-15 | F2, F5, F7, F8 | REQ-03, REQ-12, REQ-13 | FSM / Event List / Process Specification | Pending |
| ST-16 | F3, F5, F6, F8 | REQ-03, REQ-13, REQ-16, REQ-18 | FSM / Event List / Process Specification | Pending |
| ST-17 | F1, F2, F5, F9 | REQ-02, REQ-03, REQ-08, REQ-12 | FSM / Event List / Process Specification | Pending |
| ST-18 | F9, F2, F5, F8 | REQ-03, REQ-08, REQ-12, REQ-13 | FSM / Event List / Process Specification | Pending |
| ST-19 | F4, F2, F5, F9 | REQ-04, REQ-08, REQ-12, REQ-19 | FSM / Event List / Process Specification | Pending |
| ST-20 | F4, F7, F9 | REQ-04, REQ-17, REQ-19 | FSM / Event List / Process Specification | Pending |