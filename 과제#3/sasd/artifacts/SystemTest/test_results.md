# System Test Results

Execution: 2026-11-17, simulator `sasd/simulator` (Node back-end + C11 `rvc_main.exe`), headless Chrome via `report/tools/run_scenarios.js`. Per-tick traces: `artifacts/SystemTest/traces/ST-xx.json` (v1 traces of the revised scenarios: `traces_v1/`).

> The skill makes the **human evaluator** the test oracle. The verdicts below are only the coding agent's proposed verdicts read from the traces. The human result stays **Pending** until a team member checks each scenario in the simulator and saves PASS / FAIL / INCONCLUSIVE.

| Scenario | Ticks | Collisions | Dust cleaned | Agent observation | Proposed verdict | Human result |
|---|---|---|---|---|---|---|
| ST-01 | 20 | 0 | 0 | Forward with clean_on t1-8 to (4,0); Turn Left with clean_off t9-11 (heading W); forward clean_on t12-15; second left turn at (0,0) t16-18; 0 collisions. | PASS (proposed) | Pending |
| ST-02 | 15 | 0 | 0 | Stopped at (4,4) (front interrupt at t4); Turn Left t4-6 with clean_off; forward west with clean_on from t7; 0 collisions. | PASS (proposed) | Pending |
| ST-03 | 15 | 0 | 0 | At (4,4) F=1, L=1, R=0 → Turn Right t4-6; forward east t7-11; 0 collisions. | PASS (proposed) | Pending |
| ST-04 | 25 | 0 | 0 | All blocked at (4,3) → Backward t6-8 with clean_off to (4,6); both sides open → Turn Left t9-11; then forward. Matches REQ-04/19. | PASS (proposed) | Pending |
| ST-05 | 12 | 0 | 1 | Dust at (4,6) detected at t3 → clean_up exactly t3-t5 (3 ticks), clean_on from t6. | PASS (proposed) | Pending |
| ST-06 | 12 | 0 | 2 | Dust at (4,6) t3 and (4,5) t4 → clean_up t3-t6 (4 ticks, timer restarted), clean_on from t7. | PASS (proposed) | Pending |
| ST-07 | 15 | 0 | 1 | clean_up at t4; front blocked at t5 → Turn Left with clean_off; power-up timer cleared to 0 (A-05). | PASS (proposed) | Pending |
| ST-08 | 25 | 0 | 0 | Backward t6-7; at (4,5) L=1, R=0 → Turn Right t8-10; forward east from t11. | PASS (proposed) | Pending |
| ST-09 | 15 | 0 | 0 | At (0,0) front and left are walls → Turn Right t5-7; forward east from t8. | PASS (proposed) | Pending |
| ST-10 | 100 | 0 | 0 | Forward + left turn at every wall; 0 collisions; clean_on only while Forward. Observation: after the first wall the RVC only circles the perimeter; interior cells are never cleaned in 100 ticks. | PASS (proposed), coverage concern | Pending |
| ST-11 | 100 | 0 | 2 | v1: trace identical to ST-10, no obstacle was ever on the path (scenario defect). v2: left turns at (4,2),(2,2); right turn at (2,5) where left (3,5) is blocked; clean_up on dust at t7 and t13; 0 collisions in 100 ticks. | PASS (proposed) | Pending |
| ST-12 | 15 | 0 | 1 | Side sensors L=1, R=1 for t2-t6 do not trigger avoidance; clean_up t5-t7 for dust at (4,4); left turn only at the top wall. | PASS (proposed) | Pending |
| ST-13 | 30 | 0 | 0 | Backward t8-t11 (4 ticks) from (4,2) to (4,6); Turn Left t12-14. | PASS (proposed) | Pending |
| ST-14 | 25 | 0 | 0 | v1: dust was cleaned on the way in, A-07 not exercised (scenario defect). v2: at t6 dust sensor = 1 in (4,3) while Backward → clean_off, dust not removed. | PASS (proposed) | Pending |
| ST-15 | 20 | 0 | 0 | Turn Left at (4,4) t4-6; one forward step to (3,4); second Turn Left t8-10; heading S from t11. | PASS (proposed) | Pending |
| ST-16 | 18 | 0 | 2 | Right turn t4-6; clean_up t9-t11 for dust (6,4),(7,4) (restart at t10); cancelled by the wall turn at t12. | PASS (proposed) | Pending |
| ST-17 | 15 | 0 | 0 | Start heading E; front interrupt at (6,4) → Turn Left t3-5 (to N). | PASS (proposed) | Pending |
| ST-18 | 10 | 0 | 0 | Front interrupt delivered before tick 1 (wall south) → Turn Left t1-3 (to E); forward from t4. | PASS (proposed) | Pending |
| ST-19 | 12 | 0 | 0 | t1 all blocked → Backward to (4,5); t2 both open → Turn Left t2-4. | PASS (proposed) | Pending |
| ST-20 | 20 | 20 | 0 | Backward with clean_off for all 20 ticks; the RVC cannot move (rear obstacle) → 20 blocked moves. Requirement gap A-03 (no rear sensor, no rule for this case). | INCONCLUSIVE (proposed) | Pending |

## Anomalies found during system testing

| # | Scenario | Symptom | Cause | Action | Re-test |
|---|---|---|---|---|---|
| AN-1 | ST-11 v1 | Trace identical to the empty room ST-10; 0 avoidance events | Scenario design defect: none of the 8 obstacles lay on the wall-following path | Obstacles moved onto the path (scenarios.js, v2) | v2: 2 left turns, 1 right turn, 2 power-ups, 0 collisions |
| AN-2 | ST-14 v1 | Dust under the backing path was already cleaned while going forward, so A-07 was not tested | Scenario design defect | Dust moved into the dead-end cell (4,3) (v2) | v2: dust sensor 1 while Backward → clean_off, dust kept |
| AN-3 | ST-20 | Backward commanded for 20 ticks, 20 blocked moves | Requirement gap A-03: no rear sensor, no rule for "cannot move back" | Not fixed (would invent behaviour); reported as a requirement question | — |
| AN-4 | ST-10 | Only the perimeter is cleaned in 100 ticks | Requirement-level limitation: REQ-02/03/12 give a deterministic wall-following pattern | Not fixed; reported as an improvement item | — |