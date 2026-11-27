# DFD Level 3

Processes selected for further decomposition:
- 2.2 Control Driving Mode — separate event detection (data processing) from the controller (control processing) so that the controller can be expressed as an FSM (Level 4).
- 3.1 Manage Power-Up Timer — separate starting the 3-tick power-up from counting it down (REQ-16).

The other Level 2 processes (1.1-1.4, 2.1, 2.3, 2.4, 3.2) are already primitive and are not decomposed.

## 3-1. Process 2.2 — Control Driving Mode

```mermaid
flowchart LR
    P21["from 2.1 Evaluate Avoidance Option"]
    P23["2.3 Manage Turn Timer"]
    Clock["Clock"]
    P24["to 2.4 / 3"]
    P221(("2.2.1<br/>Detect Driving Event"))
    P222(("2.2.2<br/>Driving Controller"))
    D2[["D2 Driving State"]]

    P21 -->|Avoidance Option| P221
    P23 -.->|Turn Complete| P221
    Clock -.->|Tick| P221
    P221 -.->|Driving Event| P222
    P222 <-->|Driving Mode| D2
    P222 -.->|Turn Start| P23
    P222 -->|Driving Mode| P24

    style P222 stroke-dasharray: 5 5
```

## 3-2. Process 3.1 — Manage Power-Up Timer

```mermaid
flowchart LR
    P1["from 1.3 Sample Dust Sensor"]
    P2["from 2.2 Control Driving Mode"]
    Clock["Clock"]
    P32["to 3.2 Determine Cleaner Mode"]
    P311(("3.1.1<br/>Start Power-Up"))
    P312(("3.1.2<br/>Count Down Power-Up"))
    D3[["D3 Power-Up State"]]

    P1 -->|Dust Status| P311
    P2 -->|Driving Mode| P311
    P2 -->|Driving Mode| P312
    P311 -->|Power-Up Timer| D3
    Clock -.->|Tick| P312
    D3 -->|Power-Up Timer| P312
    P312 -->|Power-Up Timer| D3
    P312 -->|Power-Up Active| P32
```

## Balancing with Level 2

| Parent | Parent I/O | Child coverage |
|---|---|---|
| 2.2 | in: Avoidance Option, Tick, Turn Complete; out: Driving Mode, Turn Start; store D2 | Avoidance Option, Turn Complete, Tick → 2.2.1; Driving Mode, Turn Start ← 2.2.2; D2 ↔ 2.2.2 |
| 3.1 | in: Dust Status, Driving Mode, Tick; out: Power-Up Active; store D3 | Dust Status, Driving Mode → 3.1.1; Tick, Driving Mode → 3.1.2; Power-Up Active ← 3.1.2; D3 ↔ 3.1.1, 3.1.2 |

New internal control flow: `Driving Event`. The Controller modelled at Level 4 is **2.2.2 Driving Controller**.
