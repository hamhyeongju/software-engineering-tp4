# RVC Controller

30×30 grid 기반 Robot Vacuum Cleaner 자동 청소 제어기와 웹 시뮬레이터입니다.

## 실행

웹 시뮬레이터는 `web/index.html`을 브라우저로 열면 됩니다. `RUN SCENARIO`를 누르면 RVC가 매 100ms마다 이동하며 위치, 방향, 회피 행동, 전원 모드를 표시합니다.

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
```

## Code coverage

GCC 또는 Clang과 `gcovr`가 설치된 환경에서는 다음 명령으로 커버리지를 측정합니다.

```sh
cmake -S . -B build-coverage -DENABLE_COVERAGE=ON
cmake --build build-coverage
cmake --build build-coverage --target coverage
```

`coverage` 타깃은 전체 단위 테스트를 실행하고 소스 라인 커버리지가 90% 미만이면 실패합니다.

Google Test가 시스템에 설치되어 있을 때 `tests/test_rvc.cpp`가 빌드됩니다. CMake가 Google Test를 찾지 못하면 웹 시뮬레이터와 C 라이브러리 구성은 유지되고 테스트 타깃만 생략됩니다.

## 시나리오

1. 직진 주행 — 장애물 없이 전진
2. 전방 장애물 / 좌회전 — 왼쪽이 비어 있을 때 좌회전
3. 전방 장애물 / 우회전 — 왼쪽이 막혔을 때 우회전
4. 3면 장애물 탈출 — 후진 후 방향 전환
5. 먼지 감지 — 3 tick 동안 BOOST 모드
6. 벽면 통과 — 주기적 수직 장애물
7. 코너 턴 — 경계/장애물 회피
8. 지그재그 룸 — 복수 벽 구간 통과
9. 복합 장애물 — 밀도 높은 장애물 환경
10. 종합 테스트 — 전체 움직임 확인

## 구조

- `include/rvc.h`, `src/rvc.c`: 하드웨어와 독립적인 자동 청소 의사결정 코어
- `tests/test_rvc.cpp`: 이동, 회피, 3면 탈출, 먼지 부스트 단위 테스트
- `web/`: 결과를 즉시 볼 수 있는 브라우저 기반 시스템 테스트 UI
