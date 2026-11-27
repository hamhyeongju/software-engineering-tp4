# DFD Level 4 — Driving Controller FSM (Process 2.2.2)

Inputs of 2.2.2: Driving Event (from 2.2.1, built from Avoidance Option + Turn Complete on each Tick).
Outputs: Driving Mode (→ 2.4 Direction, → 3 cleaner mode) and Turn Start (→ 2.3, loads Turn Timer = 3).
No Process Specification is written for this level.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> Forward : Initialize / Forward, clean_on

    Forward --> Forward : Tick [not Front] / Forward
    Forward --> TurningLeft : Tick [Front and not Left] / Turn Left, Turn Start
    Forward --> TurningRight : Tick [Front and Left and not Right] / Turn Right, Turn Start
    Forward --> Backward : Tick [Front and Left and Right] / Backward

    Backward --> Backward : Tick [Left and Right] / Backward
    Backward --> TurningLeft : Tick [not Left] / Turn Left, Turn Start
    Backward --> TurningRight : Tick [Left and not Right] / Turn Right, Turn Start

    TurningLeft --> TurningLeft : Tick [not TurnComplete] / Turn Left
    TurningRight --> TurningRight : Tick [not TurnComplete] / Turn Right
    TurningLeft --> Forward : Tick [TurnComplete] / apply Forward rules
    TurningRight --> Forward : Tick [TurnComplete] / apply Forward rules
```

Driving Mode → outputs: Forward → Direction=Forward, Clean=clean_on (clean_up while Power-Up Active); Backward → Backward, clean_off; TurningLeft → Turn Left, clean_off; TurningRight → Turn Right, clean_off (REQ-17, REQ-18).

## Transition Table

| # | Current State | Event | Condition | Action | Next State | Requirement |
|---|---|---|---|---|---|---|
| T0 | [*] | Initialize | — | Direction=Forward, Clean=clean_on | Forward | REQ-02 |
| T1 | Forward | Tick | not Front | Forward | Forward | REQ-02 |
| T2 | Forward | Tick | Front and not Left | Turn Left, Turn Start (Turn Timer=3) | TurningLeft | REQ-03, REQ-12, REQ-13 |
| T3 | Forward | Tick | Front and Left and not Right | Turn Right, Turn Start | TurningRight | REQ-03, REQ-13 |
| T4 | Forward | Tick | Front and Left and Right | Backward | Backward | REQ-04 |
| T5 | Backward | Tick | Left and Right | Backward | Backward | REQ-19 |
| T6 | Backward | Tick | not Left | Turn Left, Turn Start | TurningLeft | REQ-04, REQ-12, REQ-19 |
| T7 | Backward | Tick | Left and not Right | Turn Right, Turn Start | TurningRight | REQ-04, REQ-19 |
| T8 | TurningLeft | Tick | not TurnComplete | Turn Left | TurningLeft | REQ-13 |
| T9 | TurningRight | Tick | not TurnComplete | Turn Right | TurningRight | REQ-13 |
| T10 | TurningLeft / TurningRight | Tick | TurnComplete | apply T1-T4 in the same tick | Forward or next | REQ-03, REQ-13 |

## Priority and Validation

- Priority inside one tick: T10 (turn completion) is evaluated first, then the Forward rules T1-T4. Between T2/T3 and T6/T7 the left turn has priority (REQ-12).
- Conditions T1-T4, T5-T7 and T8-T10 are mutually exclusive and complete for each state: no missing or conflicting condition.
- All four states are reachable from the initial state and every state has an outgoing transition.
- A turn lasts exactly 3 ticks: Turn Start loads 3, every turning tick consumes 1, Turn Complete is raised at 0 (REQ-13).

## Reported Ambiguities (not silently resolved)

- A-03: No rear sensor is defined. If the RVC cannot physically move back (wall behind) while left and right stay blocked, the controller keeps commanding Backward (T5). Requirement gap — reported, not resolved.
- A-04: The requirements do not say whether the front obstacle is re-checked when a turn completes. T10 re-evaluates it in the same tick so the RVC never drives forward into a known obstacle.
