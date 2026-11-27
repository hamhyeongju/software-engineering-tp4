# System Context Diagram

Generated with skill `sa-context-diagram` from `preliminary_requirements.md` and `artifacts/SA/event_list.md`.
Every arrow label is an exact Event List entry.

```mermaid
flowchart LR
    FrontSensor["Front Sensor"]
    LeftSensor["Left Sensor"]
    RightSensor["Right Sensor"]
    DustSensor["Dust Sensor"]
    Clock["Clock"]
    System(("0<br/>RVC Controller"))
    Motor["Motor"]
    Cleaner["Cleaner"]

    FrontSensor -->|Front Sensor Input| System
    LeftSensor -->|Left Sensor Input| System
    RightSensor -->|Right Sensor Input| System
    DustSensor -->|Dust Sensor Input| System
    Clock -->|Tick| System
    System -->|Direction| Motor
    System -->|Clean| Cleaner
```

## Consistency Check with Event List

| Event | Direction | External Entity | Check |
|---|---|---|---|
| Front Sensor Input | in | Front Sensor | OK |
| Left Sensor Input | in | Left Sensor | OK |
| Right Sensor Input | in | Right Sensor | OK |
| Dust Sensor Input | in | Dust Sensor | OK |
| Tick | in | Clock (A-02) | OK |
| Direction | out | Motor | OK |
| Clean | out | Cleaner | OK |

7 events in the Event List, 7 labelled arrows in the diagram, no unlabelled arrows, exactly one system process.
