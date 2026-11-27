"""Generate artifacts/SystemTest/*.md from simulator scenarios and exported traces.
Run from sasd/:  node -e "..." (dumps scenarios.json, see below) then  python tools/gen_systemtest_docs.py
"""
import json
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]
ST = ROOT / 'artifacts' / 'SystemTest'

subprocess.run(['node', '-e', "global.window={};require('./simulator/public/scenarios.js');"
                "require('fs').writeFileSync('artifacts/SystemTest/scenarios.json',"
                "JSON.stringify({functions:window.FUNCTIONS,scenarios:window.SCENARIOS},null,1))"],
               cwd=ROOT, check=True)
d = json.loads((ST / 'scenarios.json').read_text(encoding='utf-8'))
F, S = d['functions'], d['scenarios']

OBS = {
    'ST-01': 'Forward with clean_on t1-8 to (4,0); Turn Left with clean_off t9-11 (heading W); forward clean_on t12-15; second left turn at (0,0) t16-18; 0 collisions.',
    'ST-02': 'Stopped at (4,4) (front interrupt at t4); Turn Left t4-6 with clean_off; forward west with clean_on from t7; 0 collisions.',
    'ST-03': 'At (4,4) F=1, L=1, R=0 → Turn Right t4-6; forward east t7-11; 0 collisions.',
    'ST-04': 'All blocked at (4,3) → Backward t6-8 with clean_off to (4,6); both sides open → Turn Left t9-11; then forward. Matches REQ-04/19.',
    'ST-05': 'Dust at (4,6) detected at t3 → clean_up exactly t3-t5 (3 ticks), clean_on from t6.',
    'ST-06': 'Dust at (4,6) t3 and (4,5) t4 → clean_up t3-t6 (4 ticks, timer restarted), clean_on from t7.',
    'ST-07': 'clean_up at t4; front blocked at t5 → Turn Left with clean_off; power-up timer cleared to 0 (A-05).',
    'ST-08': 'Backward t6-7; at (4,5) L=1, R=0 → Turn Right t8-10; forward east from t11.',
    'ST-09': 'At (0,0) front and left are walls → Turn Right t5-7; forward east from t8.',
    'ST-10': 'Forward + left turn at every wall; 0 collisions; clean_on only while Forward. Observation: after the first wall the RVC only circles the perimeter; interior cells are never cleaned in 100 ticks.',
    'ST-11': 'v1: trace identical to ST-10, no obstacle was ever on the path (scenario defect). v2: left turns at (4,2),(2,2); right turn at (2,5) where left (3,5) is blocked; clean_up on dust at t7 and t13; 0 collisions in 100 ticks.',
    'ST-12': 'Side sensors L=1, R=1 for t2-t6 do not trigger avoidance; clean_up t5-t7 for dust at (4,4); left turn only at the top wall.',
    'ST-13': 'Backward t8-t11 (4 ticks) from (4,2) to (4,6); Turn Left t12-14.',
    'ST-14': 'v1: dust was cleaned on the way in, A-07 not exercised (scenario defect). v2: at t6 dust sensor = 1 in (4,3) while Backward → clean_off, dust not removed.',
    'ST-15': 'Turn Left at (4,4) t4-6; one forward step to (3,4); second Turn Left t8-10; heading S from t11.',
    'ST-16': 'Right turn t4-6; clean_up t9-t11 for dust (6,4),(7,4) (restart at t10); cancelled by the wall turn at t12.',
    'ST-17': 'Start heading E; front interrupt at (6,4) → Turn Left t3-5 (to N).',
    'ST-18': 'Front interrupt delivered before tick 1 (wall south) → Turn Left t1-3 (to E); forward from t4.',
    'ST-19': 't1 all blocked → Backward to (4,5); t2 both open → Turn Left t2-4.',
    'ST-20': 'Backward with clean_off for all 20 ticks; the RVC cannot move (rear obstacle) → 20 blocked moves. Requirement gap A-03 (no rear sensor, no rule for this case).',
}
VERDICT = {k: 'PASS (proposed)' for k in OBS}
VERDICT['ST-10'] = 'PASS (proposed), coverage concern'
VERDICT['ST-20'] = 'INCONCLUSIVE (proposed)'


def pts(lst):
    return ', '.join('(%d,%d)' % tuple(o) for o in lst) or 'none'


def main():
    out = ['# RVC System Test Scenarios', '',
           'Generated with skill `systemtesting-simulator` (template `test-scenarios.md`). Grid 10x10 (the template line "Grid: 15x15" '
           'contradicts the skill constraint "Use a 10x10 grid"; 10x10 is used). The outer border acts as a wall. '
           'Coordinates: x → right, y ↓ down. Max ticks ≤ 100.', '',
           '## Essential Functions', '', '| ID | Function |', '|---|---|']
    out += [f'| {k} | {v} |' for k, v in F.items()] + ['']
    for s in S:
        out += [f"## {s['id']} {s['name']}", '',
                f"- Initial Configuration: Grid 10x10 · RVC Start ({s['start'][0]},{s['start'][1]}) · Direction {s['dir']} · Max Ticks {s['ticks']}",
                f"- Obstacles: {pts(s['obstacles'])}",
                f"- Dust: {pts(s['dust'])}",
                f"- Test Objectives: {', '.join(f + ' ' + F[f] for f in s['functions'])}",
                f"- Requirement Traceability: {', '.join(s['reqs'])}; SA: Event List, dfd_level_4_fsm.md, process_specification.md",
                f"- Expected Behavior: {s['expected']}",
                '- Human Evaluation: Result Pending · Evaluator: — · Observations: see test_results.md', '']
    (ST / 'test_scenarios.md').write_text('\n'.join(out), encoding='utf-8')

    res = ['# System Test Results', '',
           'Execution: 2026-11-17, simulator `sasd/simulator` (Node back-end + C11 `rvc_main.exe`), headless Chrome via '
           '`report/tools/run_scenarios.js`. Per-tick traces: `artifacts/SystemTest/traces/ST-xx.json` '
           '(v1 traces of the revised scenarios: `traces_v1/`).', '',
           '> The skill makes the **human evaluator** the test oracle. The verdicts below are only the coding agent\'s proposed '
           'verdicts read from the traces. The human result stays **Pending** until a team member checks each scenario '
           'in the simulator and saves PASS / FAIL / INCONCLUSIVE.', '',
           '| Scenario | Ticks | Collisions | Dust cleaned | Agent observation | Proposed verdict | Human result |',
           '|---|---|---|---|---|---|---|']
    for s in S:
        t = json.loads((ST / 'traces' / f"{s['id']}.json").read_text(encoding='utf-8'))['trace']
        res.append(f"| {s['id']} | {t[-1]['tick']} | {t[-1]['collisions']} | {t[-1]['dustCleaned']} | {OBS[s['id']]} | {VERDICT[s['id']]} | Pending |")
    res += ['', '## Anomalies found during system testing', '',
            '| # | Scenario | Symptom | Cause | Action | Re-test |', '|---|---|---|---|---|---|',
            '| AN-1 | ST-11 v1 | Trace identical to the empty room ST-10; 0 avoidance events | Scenario design defect: none of the 8 obstacles lay on the wall-following path | Obstacles moved onto the path (scenarios.js, v2) | v2: 2 left turns, 1 right turn, 2 power-ups, 0 collisions |',
            '| AN-2 | ST-14 v1 | Dust under the backing path was already cleaned while going forward, so A-07 was not tested | Scenario design defect | Dust moved into the dead-end cell (4,3) (v2) | v2: dust sensor 1 while Backward → clean_off, dust kept |',
            '| AN-3 | ST-20 | Backward commanded for 20 ticks, 20 blocked moves | Requirement gap A-03: no rear sensor, no rule for "cannot move back" | Not fixed (would invent behaviour); reported as a requirement question | — |',
            '| AN-4 | ST-10 | Only the perimeter is cleaned in 100 ticks | Requirement-level limitation: REQ-02/03/12 give a deterministic wall-following pattern | Not fixed; reported as an improvement item | — |']
    (ST / 'test_results.md').write_text('\n'.join(res), encoding='utf-8')

    unit = {'REQ-02': 'ControllerTest.REQ02_*, DrivingFsm.T1', 'REQ-03': 'ControllerTest.REQ03_*, Avoidance.REQ03_*',
            'REQ-04': 'ControllerTest.REQ04_REQ19_*, Avoidance.REQ04_*', 'REQ-05': 'ControllerTest.REQ05_*',
            'REQ-08': 'SensorInput.REQ08_*', 'REQ-09': 'SensorInput.REQ09_*', 'REQ-10': 'SensorInput.REQ09_REQ10_REQ11_*',
            'REQ-11': 'SensorInput.REQ09_REQ10_REQ11_*', 'REQ-12': 'Avoidance.REQ12_*, ControllerTest.REQ12_*',
            'REQ-13': 'TurnTimer.REQ13_*, DrivingUpdate.REQ13_*', 'REQ-14': 'Output.REQ14_*', 'REQ-15': 'Output.REQ17_REQ18_*',
            'REQ-16': 'PowerUp.REQ16_*, ControllerTest.REQ05_REQ16_*', 'REQ-17': 'Output.REQ17_*, ControllerTest.REQ17_*',
            'REQ-18': 'Output.REQ17_REQ18_*', 'REQ-19': 'DetectEvent.REQ19_*, ControllerTest.REQ04_REQ19_*'}
    note = {'REQ-01': 'Clean output (A-01: mopping not separately specified)', 'REQ-06': 'Scope (HW excluded), not testable',
            'REQ-07': 'Scope, not testable'}
    tr = ['# Requirement Traceability (System Test)', '', '| Requirement | Scenarios | Unit tests (GoogleTest) | SA artifacts |', '|---|---|---|---|']
    for i in range(1, 20):
        r = f'REQ-{i:02d}'
        sc = [s['id'] for s in S if r in s['reqs']]
        tr.append(f"| {r} | {', '.join(sc) or '—'} | {unit.get(r, note.get(r, '—'))} | Event List / DFD / P-Spec / FSM |")
    tr += ['', '| Scenario | Essential Functions | Requirement IDs | SA Artifacts | Human Result |', '|---|---|---|---|---|']
    tr += [f"| {s['id']} | {', '.join(s['functions'])} | {', '.join(s['reqs'])} | FSM / Event List / Process Specification | Pending |" for s in S]
    (ST / 'requirement_traceability.md').write_text('\n'.join(tr), encoding='utf-8')
    print('scenarios', len(S), 'min functions/scenario', min(len(s['functions']) for s in S))


if __name__ == '__main__':
    main()
