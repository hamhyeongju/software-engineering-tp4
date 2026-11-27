# DFD Level 0

Generated with skill `sa-dfd` Step 1-2. The entire system is Process 0.
Control flows (dashed): `Front Sensor Input` (interrupt, REQ-08) and `Tick` (temporal event).

```mermaid
flowchart LR
    FrontSensor["Front Sensor"]
    LeftSensor["Left Sensor"]
    RightSensor["Right Sensor"]
    DustSensor["Dust Sensor"]
    Clock["Clock"]
    P0(("0<br/>RVC Controller"))
    Motor["Motor"]
    Cleaner["Cleaner"]

    FrontSensor -.->|Front Sensor Input| P0
    LeftSensor -->|Left Sensor Input| P0
    RightSensor -->|Right Sensor Input| P0
    DustSensor -->|Dust Sensor Input| P0
    Clock -.->|Tick| P0
    P0 -->|Direction| Motor
    P0 -->|Clean| Cleaner
```

## Consistency with Context Diagram

| Flow | Context Diagram | DFD Level 0 | Flow type |
|---|---|---|---|
| Front Sensor Input | in | in | Control (interrupt) |
| Left Sensor Input | in | in | Data |
| Right Sensor Input | in | in | Data |
| Dust Sensor Input | in | in | Data |
| Tick | in | in | Control (temporal) |
| Direction | out | out | Data |
| Clean | out | out | Data |

All 7 Context Diagram flows are preserved. No new external flow is introduced.
