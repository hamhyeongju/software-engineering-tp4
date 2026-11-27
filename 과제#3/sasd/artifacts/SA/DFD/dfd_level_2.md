# DFD Level 2

One diagram per Level 1 parent process. `Control Driving Mode` (2.2) is a control process (drawn with a dashed border).

## 2-1. Process 1 — Acquire Sensor Inputs

```mermaid
flowchart LR
    FrontSensor["Front Sensor"]
    LeftSensor["Left Sensor"]
    RightSensor["Right Sensor"]
    DustSensor["Dust Sensor"]
    Clock["Clock"]
    P11(("1.1<br/>Latch Front Interrupt"))
    P12(("1.2<br/>Sample Side Sensors"))
    P13(("1.3<br/>Sample Dust Sensor"))
    P14(("1.4<br/>Compose Obstacle Status"))
    D1[["D1 Sensor Status"]]
    P2["to 2 Control Driving"]
    P3["to 3 Control Cleaning"]

    FrontSensor -.->|Front Sensor Input| P11
    P11 -->|Front Obstacle| D1
    D1 -->|Front Obstacle| P14
    LeftSensor -->|Left Sensor Input| P12
    RightSensor -->|Right Sensor Input| P12
    Clock -.->|Tick| P12
    Clock -.->|Tick| P13
    DustSensor -->|Dust Sensor Input| P13
    P12 -->|Left Obstacle, Right Obstacle| P14
    P14 -->|Obstacle Status| P2
    P13 -->|Dust Status| P3
```

## 2-2. Process 2 — Control Driving

```mermaid
flowchart LR
    P1["from 1 Acquire Sensor Inputs"]
    Clock["Clock"]
    Motor["Motor"]
    P3["to 3 Control Cleaning"]
    P21(("2.1<br/>Evaluate Avoidance Option"))
    P22(("2.2<br/>Control Driving Mode"))
    P23(("2.3<br/>Manage Turn Timer"))
    P24(("2.4<br/>Generate Direction Command"))
    D2[["D2 Driving State"]]

    P1 -->|Obstacle Status| P21
    P21 -->|Avoidance Option| P22
    Clock -.->|Tick| P22
    Clock -.->|Tick| P23
    P22 -.->|Turn Start| P23
    P23 -.->|Turn Complete| P22
    P23 <-->|Turn Timer| D2
    P22 <-->|Driving Mode| D2
    P22 -->|Driving Mode| P24
    P22 -->|Driving Mode| P3
    P24 -->|Direction| Motor

    style P22 stroke-dasharray: 5 5
```

## 2-3. Process 3 — Control Cleaning

```mermaid
flowchart LR
    P1["from 1 Acquire Sensor Inputs"]
    P2["from 2 Control Driving"]
    Clock["Clock"]
    Cleaner["Cleaner"]
    P31(("3.1<br/>Manage Power-Up Timer"))
    P32(("3.2<br/>Determine Cleaner Mode"))
    D3[["D3 Power-Up State"]]

    P1 -->|Dust Status| P31
    P2 -->|Driving Mode| P31
    Clock -.->|Tick| P31
    P31 <-->|Power-Up Timer| D3
    P31 -->|Power-Up Active| P32
    P2 -->|Driving Mode| P32
    P32 -->|Clean| Cleaner
```

## Balancing with Level 1

| Parent | Parent inputs | Parent outputs | Child coverage |
|---|---|---|---|
| 1 | Front/Left/Right/Dust Sensor Input, Tick | Obstacle Status, Dust Status | Front → 1.1; Left, Right, Tick → 1.2; Dust, Tick → 1.3; Obstacle Status ← 1.4; Dust Status ← 1.3 |
| 2 | Obstacle Status, Tick | Direction, Driving Mode | Obstacle Status → 2.1; Tick → 2.2, 2.3; Direction ← 2.4; Driving Mode ← 2.2 |
| 3 | Dust Status, Driving Mode, Tick | Clean | Dust Status, Driving Mode, Tick → 3.1; Driving Mode → 3.2; Clean ← 3.2 |

Flow decomposition mapping: `Obstacle Status` = Front Obstacle + Left Obstacle + Right Obstacle.
Data Store D2 `Driving State` is refined into Driving Mode + Turn Timer. Data Store D1 holds the latched Front Obstacle.
