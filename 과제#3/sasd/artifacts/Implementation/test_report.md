# Unit Test Report (TDD)

Generated with skill `impl-tdd-development`. Environment: GCC 15.2.0 (MSYS2 UCRT64), CMake + Ninja, GoogleTest (MSYS2 package), CTest, gcovr 8.8. Date: 2026-11-17.

## Red-Green-Refactor log

| Step | What was done | Result | Evidence |
|---|---|---|---|
| RED | Headers from the Structure Chart, 39 GoogleTest cases written first, all C functions as empty stubs | 35 of 39 tests failed (4 passed by coincidence of stub defaults), several SEGFAULT on the NULL snapshot | `ctest_red.log` |
| GREEN | Implemented the 7 C modules following the P-Specs and the FSM | 39 / 39 passed | `ctest_green.log` (first run) |
| REFACTOR / coverage | Coverage run showed branch 98.8 % (79/80): `driving_controller.c:97` (`trace == NULL`) was never taken. Added `DrivingUpdate.TraceIsOptional` | 40 / 40 passed, branch 100 % | `coverage_run.log`, `coverage/coverage.txt` |

## Final result

- Tests: **40 / 40 passed** (10 test suites) — `ctest_green.log`, `gtest_results.xml`
- Line coverage: **100.0 % (181 / 181)**; function coverage 100 % (21 / 21); branch coverage **100 % (80 / 80)** for `src/` without `src/main.c`
- `src/main.c` (simulator driver, I/O only) is excluded from coverage; it is exercised by the 20 system test scenarios.
- HTML report: `artifacts/Implementation/coverage/index.html`

## Requirement → test cases

| Requirement | Test cases |
|---|---|
| REQ-02 | ControllerTest.REQ02_InitialForwardWithCleaning, DrivingFsm.T1_ForwardStaysForward |
| REQ-03 | ControllerTest.REQ03_*, Avoidance.REQ03_RightWhenLeftBlocked, DrivingFsm.T2_T3_* |
| REQ-04 | ControllerTest.REQ04_REQ19_*, Avoidance.REQ04_AllBlocked, DrivingFsm.T4_T5_* |
| REQ-05, REQ-16 | ControllerTest.REQ05_REQ16_REQ18_*, PowerUp.REQ16_*, PowerUp.A06_* |
| REQ-08 | SensorInput.REQ08_FrontValueIsLatchedUntilNextInterrupt |
| REQ-09 ~ REQ-11 | SensorInput.REQ09_REQ10_REQ11_PeriodicValuesAreSampled |
| REQ-12 | Avoidance.REQ12_*, ControllerTest.REQ12_BackwardPrefersLeftWhenBothOpen |
| REQ-13 | TurnTimer.REQ13_*, DrivingUpdate.REQ13_TurnLastsExactlyThreeTicks |
| REQ-14 | Output.REQ14_DirectionMapping |
| REQ-15, REQ-17, REQ-18 | Output.REQ17_REQ18_CleanMapping, ControllerTest.REQ17_ObstacleCancelsPowerUp |
| REQ-19 | DetectEvent.REQ19_*, DrivingFsm.T6_T7_*, ControllerTest.REQ04_REQ19_* |
| FSM T1-T10 | DrivingFsm.* (one test per transition group) |
| A-04, A-05, A-06, A-07 | ControllerTest.A04_*, PowerUp.A05_A07_*, PowerUp.A06_* |

## How to reproduce

```sh
# MSYS2 UCRT64 tools on PATH (gcc, g++, ninja, gtest)
cmake -S . -B build -G Ninja -DCMAKE_PREFIX_PATH=/c/msys64/ucrt64
cmake --build build
ctest --test-dir build --output-on-failure
cmake -S . -B build-cov -G Ninja -DCMAKE_PREFIX_PATH=/c/msys64/ucrt64 -DENABLE_COVERAGE=ON
cmake --build build-cov --target coverage
```
