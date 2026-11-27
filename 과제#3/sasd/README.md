# RVC Controller — SASD-Guided SDD (Team Project #3, PART 1)

Produced by Claude Code on 2026-11-17 with the project skills in `.agents/skills/` and the rules in `AGENTS.md`.
Inputs: `preliminary_requirements.md` (REQ-01 ~ REQ-19).

| Phase | Skill | Artifacts |
|---|---|---|
| SA | sa-event-list, sa-context-diagram, sa-dfd, sa-data-dictionary, sa-process-specification | `artifacts/SA/` (Event List, Context Diagram, DFD L0-L3, L4 FSM, Data Dictionary, Process Specification) |
| SD | sd-structured-chart | `artifacts/SD/transform_analysis.md`, `artifacts/SD/structure_chart.md` |
| TDD | impl-c-implementation, impl-tdd-development | `include/`, `src/`, `tests/`, `CMakeLists.txt`, `artifacts/Implementation/` |
| System test | systemtesting-simulator | `simulator/`, `artifacts/SystemTest/` |

## Build and unit tests (Windows, MSYS2 UCRT64)

```sh
export PATH=/c/msys64/ucrt64/bin:$PATH
cmake -S . -B build -G Ninja -DCMAKE_PREFIX_PATH=/c/msys64/ucrt64
cmake --build build
ctest --test-dir build --output-on-failure
```

## Web simulator

```sh
node simulator/server.js        # uses build/rvc_main.exe
# open http://localhost:8080
```

Select a scenario, then Start / Step / Step Back / Reset. The State Inspector shows every controller variable of the current tick; the history table lists all ticks. Map edit mode lets you add obstacles/dust, move the start and save the map as a custom scenario. Human verdicts (PASS / FAIL / INCONCLUSIVE) are saved to `artifacts/SystemTest/results/`.

URL parameters for reproducible views: `?scenario=ST-04&run=12&view=8`.

## Human approval gates

`AGENTS.md` requires human approval between phases. In this run the user delegated the whole flow to the agent ("일단 할 수 있는 곳까지 최대한 해주고 만약 뭘 추가로 해야한다면 그것도 너가 알아서 하고 나는 최종본만 제공해줘", 2026-11-17), so the gates were not exercised. Open human items: system-test verdicts (Pending), requirement questions A-01 ~ A-07.
