# DFD Level 1

Decomposition of Process 0 into three major functions.

```mermaid
flowchart LR
    FrontSensor["Front Sensor"]
    LeftSensor["Left Sensor"]
    RightSensor["Right Sensor"]
    DustSensor["Dust Sensor"]
    Clock["Clock"]
    Motor["Motor"]
    Cleaner["Cleaner"]

    P1(("1<br/>Acquire Sensor Inputs"))
    P2(("2<br/>Control Driving"))
    P3(("3<br/>Control Cleaning"))
    D1[["D1 Sensor Status"]]
    D2[["D2 Driving State"]]
    D3[["D3 Power-Up State"]]

    FrontSensor -.->|Front Sensor Input| P1
    LeftSensor -->|Left Sensor Input| P1
    RightSensor -->|Right Sensor Input| P1
    DustSensor -->|Dust Sensor Input| P1
    Clock -.->|Tick| P1
    Clock -.->|Tick| P2
    Clock -.->|Tick| P3

    P1 <-->|Front Obstacle| D1
    P1 -->|Obstacle Status| P2
    P1 -->|Dust Status| P3
    P2 <-->|Driving Mode, Turn Timer| D2
    P2 -->|Driving Mode| P3
    P3 <-->|Power-Up Timer| D3
    P2 -->|Direction| Motor
    P3 -->|Clean| Cleaner
```

## Process Summary

| No. | Process | Responsibility | Requirements |
|---|---|---|---|
| 1 | Acquire Sensor Inputs | Latches the front interrupt value, samples left/right/dust every tick, produces Obstacle Status and Dust Status | REQ-08 ~ REQ-11 |
| 2 | Control Driving | Decides the driving mode (forward, turning, backward) and outputs Direction | REQ-02 ~ REQ-04, REQ-12 ~ REQ-14, REQ-19 |
| 3 | Control Cleaning | Decides the cleaner mode from driving mode and dust, outputs Clean | REQ-01, REQ-03, REQ-05, REQ-15 ~ REQ-18 |

## Balancing with Level 0

| Level 0 flow | Level 1 endpoint | Status |
|---|---|---|
| Front Sensor Input (in) | → 1 | preserved |
| Left Sensor Input (in) | → 1 | preserved |
| Right Sensor Input (in) | → 1 | preserved |
| Dust Sensor Input (in) | → 1 | preserved |
| Tick (in) | → 1, 2, 3 | preserved (distributed to three processes) |
| Direction (out) | 2 → | preserved |
| Clean (out) | 3 → | preserved |

New internal flows: Obstacle Status, Dust Status, Driving Mode. New Data Stores: D1, D2, D3.
