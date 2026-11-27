# Transform Analysis

Generated with skill `sd-structured-chart` Step 2 from the SA artifacts (DFD Level 3 focus).

## 1. Objective
Identify Afferent Flow, Central Transformation and Efferent Flow in the DFD hierarchy of the RVC Controller.

## 2. Transform Regions

### Afferent Flow (Input)

| Process ID | Process Name | Input | Output |
|---|---|---|---|
| 1.1 | Latch Front Interrupt | Front Sensor Input | Front Obstacle (D1) |
| 1.2 | Sample Side Sensors | Left Sensor Input, Right Sensor Input, Tick | Left Obstacle, Right Obstacle |
| 1.3 | Sample Dust Sensor | Dust Sensor Input, Tick | Dust Status |
| 1.4 | Compose Obstacle Status | Front/Left/Right Obstacle | Obstacle Status |

### Central Transformation (Process)

| Process ID | Process Name | Input | Output |
|---|---|---|---|
| 2.1 | Evaluate Avoidance Option | Obstacle Status | Avoidance Option |
| 2.2.1 | Detect Driving Event | Avoidance Option, Turn Complete | Driving Event |
| 2.2.2 | Driving Controller (FSM) | Driving Event | Driving Mode, Turn Start |
| 2.3 | Manage Turn Timer | Turn Start, Tick | Turn Complete |
| 3.1.1 | Start Power-Up | Dust Status, Driving Mode | Power-Up Timer |
| 3.1.2 | Count Down Power-Up | Tick, Driving Mode, Power-Up Timer | Power-Up Active |

### Efferent Flow (Output)

| Process ID | Process Name | Input | Output |
|---|---|---|---|
| 2.4 | Generate Direction Command | Driving Mode | Direction |
| 3.2 | Determine Cleaner Mode | Driving Mode, Power-Up Active | Clean |

## 3. Transform Boundaries

- Afferent-to-Central Boundary: between 1.4/1.3 and 2.1/3.1.1. At this point the raw sensor events are turned into the most abstract inputs: **Obstacle Status** and **Dust Status**.
- Central-to-Efferent Boundary: between 2.2.2/3.1.2 and 2.4/3.2. At this point the decision is complete: **Driving Mode** and **Power-Up Active**; afterwards only the encoding into commands remains.
- Boundary Data Flows: Obstacle Status, Dust Status (in); Driving Mode, Power-Up Active (out).
- Boundary Control Flows: Front Sensor Input (interrupt, enters the afferent side and is stored in D1); Tick (drives the whole chain once per cycle).

Rationale: 1.x only convert sensor values without decisions; 2.1-3.1.2 contain every decision rule (REQ-03, 04, 12, 13, 16, 19); 2.4 and 3.2 only map the decision to output enums (REQ-14, REQ-15, REQ-17).

## 4. Transform Analysis Diagram

```mermaid
flowchart LR
    subgraph A["Afferent Flow (Input)"]
        direction TB
        P11["1.1 Latch Front Interrupt"]
        P12["1.2 Sample Side Sensors"]
        P13["1.3 Sample Dust Sensor"]
        P14["1.4 Compose Obstacle Status"]
    end

    subgraph C["Central Transformation"]
        direction TB
        P21["2.1 Evaluate Avoidance Option"]
        P221["2.2.1 Detect Driving Event"]
        P222["2.2.2 Driving Controller (FSM)"]
        P23["2.3 Manage Turn Timer"]
        P311["3.1.1 Start Power-Up"]
        P312["3.1.2 Count Down Power-Up"]
    end

    subgraph E["Efferent Flow (Output)"]
        direction TB
        P24["2.4 Generate Direction Command"]
        P32["3.2 Determine Cleaner Mode"]
    end

    P11 -->|Front Obstacle| P14
    P12 -->|Left/Right Obstacle| P14
    P14 -->|Obstacle Status| P21
    P13 -->|Dust Status| P311
    P21 -->|Avoidance Option| P221
    P23 -.->|Turn Complete| P221
    P221 -.->|Driving Event| P222
    P222 -.->|Turn Start| P23
    P222 -->|Driving Mode| P311
    P311 -->|Power-Up Timer| P312
    P222 -->|Driving Mode| P24
    P312 -->|Power-Up Active| P32
    P222 -->|Driving Mode| P32
```
