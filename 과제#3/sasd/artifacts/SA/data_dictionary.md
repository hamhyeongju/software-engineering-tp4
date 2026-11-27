# Data Dictionary

Generated with skill `sa-data-dictionary`. Initialized from the Event List, then updated after DFD Level 0, 1, 2 and 3.
The "DFD Level" column records every level where the item appears.

## Update History

| Step | Trigger | Added / refined |
|---|---|---|
| 0 | Event List | 7 external events (section 1) |
| 1 | DFD Level 0 | Flow category of Front Sensor Input and Tick refined to Control |
| 2 | DFD Level 1 | Obstacle Status, Dust Status, Driving Mode; D1, D2, D3 |
| 3 | DFD Level 2 | Front/Left/Right Obstacle, Avoidance Option, Turn Start, Turn Complete, Turn Timer, Power-Up Timer, Power-Up Active; Obstacle Status decomposed |
| 4 | DFD Level 3 | Driving Event |
| 5 | SD review (R1) | Avoidance Option refined from Enum to Record; Driving Event value list fixed |

## 1. External Input/Output Events

| Input/Output Event | Description | Format / Type | Flow Category | Source | Destination | DFD Level | Requirement |
|---|---|---|---|---|---|---|---|
| Front Sensor Input | Front obstacle signal, delivered as an interrupt | Boolean (true = obstacle) | Control (interrupt) | Front Sensor | 0 / 1 / 1.1 | 0-2 | REQ-03, REQ-04, REQ-08 |
| Left Sensor Input | Left obstacle value, sampled every tick | Boolean (true = obstacle) | Data (periodic) | Left Sensor | 0 / 1 / 1.2 | 0-2 | REQ-09 |
| Right Sensor Input | Right obstacle value, sampled every tick | Boolean (true = obstacle) | Data (periodic) | Right Sensor | 0 / 1 / 1.2 | 0-2 | REQ-10 |
| Dust Sensor Input | Dust detection value, sampled every tick | Boolean (true = dust) | Data (periodic) | Dust Sensor | 0 / 1 / 1.3 | 0-2 | REQ-11 |
| Tick | Periodic clock event | Event | Control (temporal) | Clock | 0; 1, 2, 3; 1.2, 1.3, 2.2, 2.3, 3.1; 2.2.1, 3.1.2 | 0-3 | REQ-09 ~ REQ-11, REQ-13, REQ-16 |
| Direction | Movement command | Enum {Forward, Backward, Turn Left, Turn Right} | Data | 0 / 2 / 2.4 | Motor | 0-2 | REQ-14 |
| Clean | Cleaner mode command | Enum {clean_off, clean_on, clean_up} | Data | 0 / 3 / 3.2 | Cleaner | 0-2 | REQ-15 |

## 2. Internal Data and Control Flows

| Data Name | Description | Format / Type | Flow Category | Source | Destination | DFD Level | Requirement |
|---|---|---|---|---|---|---|---|
| Obstacle Status | Front + Left + Right Obstacle of the current tick | Record {front, left, right: Boolean} | Data | 1 / 1.4 | 2 / 2.1 | 1-2 | REQ-03, REQ-04 |
| Dust Status | Dust detected in the current tick | Boolean | Data | 1 / 1.3 | 3 / 3.1 / 3.1.1 | 1-3 | REQ-05, REQ-11 |
| Driving Mode | Current driving state of the controller | Enum {Forward, Backward, TurningLeft, TurningRight} | Data | 2 / 2.2 / 2.2.2 | 3, 2.4, 3.1, 3.2, 3.1.1, 3.1.2 | 1-3 | REQ-02 ~ REQ-04, REQ-17, REQ-18 |
| Front Obstacle | Latched front interrupt value | Boolean | Data | 1.1 (via D1) | 1.4 | 2 | REQ-08 |
| Left Obstacle | Left sample of the current tick | Boolean | Data | 1.2 | 1.4 | 2 | REQ-09 |
| Right Obstacle | Right sample of the current tick | Boolean | Data | 1.2 | 1.4 | 2 | REQ-10 |
| Avoidance Option | Result of evaluating the three obstacle values | Record {Front Blocked: Boolean, Side Option: Enum {Left Open, Right Open, Both Blocked}} | Data | 2.1 | 2.2 / 2.2.1 | 2-3 | REQ-03, REQ-04, REQ-12 |
| Turn Start | Request to start a 3-tick turn | Event | Control | 2.2 / 2.2.2 | 2.3 | 2-3 | REQ-13 |
| Turn Complete | The 3-tick turn has elapsed | Boolean | Control | 2.3 | 2.2 / 2.2.1 | 2-3 | REQ-13 |
| Turn Timer | Remaining turn ticks | Integer 0..3 | Data | 2.3 | D2 | 2 | REQ-13 |
| Power-Up Timer | Remaining clean_up ticks | Integer 0..3 | Data | 3.1 / 3.1.1, 3.1.2 | D3 | 2-3 | REQ-16 |
| Power-Up Active | Power-up period in progress | Boolean | Data | 3.1 / 3.1.2 | 3.2 | 2-3 | REQ-16, REQ-18 |
| Driving Event | Event presented to the Driving Controller each tick | Enum {Path Clear, Obstacle Turn Left, Obstacle Turn Right, All Blocked, Turning} | Control | 2.2.1 | 2.2.2 | 3 | REQ-03, REQ-04, REQ-12, REQ-13, REQ-19 |

## 3. Data Store Definitions

| Data Store | Description | Stored Data | Format / Type | DFD Level |
|---|---|---|---|---|
| D1 Sensor Status | Keeps the last front interrupt value until the next interrupt | Front Obstacle | Boolean | 1-2 |
| D2 Driving State | Controller state | Driving Mode, Turn Timer | Enum + Integer 0..3 | 1-3 |
| D3 Power-Up State | Cleaning power-up state | Power-Up Timer | Integer 0..3 | 1-3 |

## 4. Detailed Data Definitions

### Avoidance Option
- Description: Classification of the obstacle situation in the current tick.
- Format / Type: Record {Front Blocked: Boolean, Side Option: Enum}
- Possible Values: Front Blocked = front; Side Option = Left Open (not left) / Right Open (left and not right) / Both Blocked (left and right). Left Open has priority (REQ-12).
- Revision: first defined as a single Enum {Path Clear, Turn Left Possible, Turn Right Possible, All Blocked}. During Structured Design it was found that the Backward state needs the side evaluation even when the front is clear (REQ-19), which the single Enum loses. Refined to a record (SA revision R1).
- Source: 2.1 Evaluate Avoidance Option
- Destination: 2.2 Control Driving Mode / 2.2.1
- DFD Level: 2-3
- Requirement Reference: REQ-03, REQ-04, REQ-12

### Driving Mode
- Description: State of the Driving Controller FSM.
- Format / Type: Enum
- Possible Values: Forward, Backward, TurningLeft, TurningRight
- Source: 2.2.2 Driving Controller
- Destination: 2.4, 3.1, 3.2
- DFD Level: 1-3
- Requirement Reference: REQ-02 ~ REQ-04, REQ-13, REQ-19

### Turn Timer
- Description: Number of turning ticks left. Loaded with 3 by Turn Start, decremented once per turning tick.
- Format / Type: Integer
- Possible Values: 0, 1, 2, 3
- Source / Destination: 2.3 ↔ D2
- Requirement Reference: REQ-13

### Power-Up Timer
- Description: Number of clean_up ticks left. Loaded with 3 when dust is detected while driving forward.
- Format / Type: Integer
- Possible Values: 0, 1, 2, 3
- Source / Destination: 3.1.1, 3.1.2 ↔ D3
- Requirement Reference: REQ-16

## 5. Validation Result

- Every flow of DFD Levels 0-3 is defined (checked against each diagram): OK.
- Every Data Store (D1-D3) is defined: OK.
- Event List names are preserved unchanged: OK.
- No duplicate or conflicting definitions.

## 6. Reported Ambiguities

- A-05: REQ-16/REQ-17 do not say what happens to the power-up when the RVC starts backing or turning. Interpretation: clean_off has priority (REQ-17), and the Power-Up Timer is cleared when Driving Mode is not Forward.
- A-06: Dust detected again during clean_up — the requirements do not say whether to extend. Interpretation: the timer is reloaded to 3 (restart).
- A-07: Dust detected while not moving forward is not used (the cleaner is clean_off, REQ-17).
