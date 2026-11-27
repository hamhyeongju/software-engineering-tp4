# Process Specification

Generated with skill `sa-process-specification`, updated after each DFD level (0-3).
No specification is written for the Level 4 FSM (2.2.2 is described by `dfd_level_4_fsm.md`; its section here only defines its interface).

| Level | Processes |
|---|---|
| 0 | 0 |
| 1 | 1, 2, 3 |
| 2 | 1.1, 1.2, 1.3, 1.4, 2.1, 2.2, 2.3, 2.4, 3.1, 3.2 |
| 3 | 2.2.1, 2.2.2, 3.1.1, 3.1.2 |

---

## Level 0

### 0 RVC Controller
| Field | Description |
|---|---|
| Process ID | 0 |
| DFD Level | 0 |
| Parent Process | None |

- Purpose: Automatically clean while driving forward, avoid obstacles, and power up cleaning when dust is found.
- Inputs: Front Sensor Input, Left Sensor Input, Right Sensor Input, Dust Sensor Input, Tick
- Outputs: Direction, Clean
- Trigger: Front Sensor Input interrupt (latched); every Tick (decision)
- Processing Logic: On every Tick, decide Direction from the obstacle situation and the current driving state; decide Clean from the driving state and dust.
- Requirements: REQ-01 ~ REQ-19

---

## Level 1

### 1 Acquire Sensor Inputs
- Parent: 0 · Inputs: Front/Left/Right/Dust Sensor Input, Tick · Outputs: Obstacle Status, Dust Status · Store: D1
- Trigger: interrupt (front), Tick (left, right, dust)
- Logic: keep the last front interrupt value; on each Tick sample left/right/dust and produce Obstacle Status and Dust Status.
- Requirements: REQ-08 ~ REQ-11

### 2 Control Driving
- Parent: 0 · Inputs: Obstacle Status, Tick · Outputs: Direction, Driving Mode · Store: D2
- Trigger: every Tick
- Logic: classify the obstacle situation, update the driving state (forward / turning 3 ticks / backward), output Direction.
- Requirements: REQ-02 ~ REQ-04, REQ-12 ~ REQ-14, REQ-19

### 3 Control Cleaning
- Parent: 0 · Inputs: Dust Status, Driving Mode, Tick · Outputs: Clean · Store: D3
- Trigger: every Tick
- Logic: clean_off while backing/turning; clean_up for 3 ticks after dust while forward; otherwise clean_on.
- Requirements: REQ-01, REQ-03, REQ-05, REQ-15 ~ REQ-18

---

## Level 2

### 1.1 Latch Front Interrupt
- Parent: 1 · Input: Front Sensor Input · Output: Front Obstacle (→ D1)
- Trigger: when the front sensor interrupt is received
```
D1.Front Obstacle = Front Sensor Input
```
- Requirements: REQ-08

### 1.2 Sample Side Sensors
- Parent: 1 · Inputs: Left Sensor Input, Right Sensor Input, Tick · Outputs: Left Obstacle, Right Obstacle
- Trigger: every Tick
```
Left Obstacle  = Left Sensor Input
Right Obstacle = Right Sensor Input
```
- Requirements: REQ-09, REQ-10

### 1.3 Sample Dust Sensor
- Parent: 1 · Inputs: Dust Sensor Input, Tick · Output: Dust Status
- Trigger: every Tick
```
Dust Status = Dust Sensor Input
```
- Requirements: REQ-11

### 1.4 Compose Obstacle Status
- Parent: 1 · Inputs: Front Obstacle (D1), Left Obstacle, Right Obstacle · Output: Obstacle Status
- Trigger: every Tick, after 1.2
```
Obstacle Status = { front: D1.Front Obstacle, left: Left Obstacle, right: Right Obstacle }
```
- Requirements: REQ-03, REQ-04

### 2.1 Evaluate Avoidance Option
- Parent: 2 · Input: Obstacle Status · Output: Avoidance Option
- Trigger: every Tick
```
Avoidance Option.Front Blocked = front
IF not left       THEN Avoidance Option.Side Option = Left Open      (left priority, REQ-12)
ELSE IF not right THEN Avoidance Option.Side Option = Right Open
ELSE                   Avoidance Option.Side Option = Both Blocked   (REQ-04)
```
Revision R1 (SD review): changed from a single Enum to a record so that the Backward state can use the side evaluation (REQ-19).
- Requirements: REQ-03, REQ-04, REQ-12

### 2.2 Control Driving Mode (control process)
- Parent: 2 · Inputs: Avoidance Option, Turn Complete, Tick · Outputs: Driving Mode, Turn Start · Store: D2
- Trigger: every Tick
- Logic: refined at Level 3 (2.2.1, 2.2.2); behaviour = FSM in `dfd_level_4_fsm.md`.
- Requirements: REQ-02 ~ REQ-04, REQ-12, REQ-13, REQ-19

### 2.3 Manage Turn Timer
- Parent: 2 · Inputs: Turn Start, Tick · Output: Turn Complete · Store: D2.Turn Timer
```
ON Turn Start:  Turn Timer = 3
ON Tick while Driving Mode is TurningLeft or TurningRight:
    Turn Timer = Turn Timer - 1
Turn Complete = (Turn Timer == 0)
```
- Requirements: REQ-13

### 2.4 Generate Direction Command
- Parent: 2 · Input: Driving Mode · Output: Direction
```
Forward → Forward;  Backward → Backward;  TurningLeft → Turn Left;  TurningRight → Turn Right
```
- Requirements: REQ-14

### 3.1 Manage Power-Up Timer
- Parent: 3 · Inputs: Dust Status, Driving Mode, Tick · Output: Power-Up Active · Store: D3
- Logic: refined at Level 3 (3.1.1, 3.1.2).
- Requirements: REQ-05, REQ-16

### 3.2 Determine Cleaner Mode
- Parent: 3 · Inputs: Driving Mode, Power-Up Active · Output: Clean
```
IF Driving Mode != Forward THEN Clean = clean_off      (REQ-17)
ELSE IF Power-Up Active    THEN Clean = clean_up       (REQ-16, REQ-18)
ELSE                            Clean = clean_on       (REQ-02, REQ-18)
```
- Requirements: REQ-15 ~ REQ-18

---

## Level 3

### 2.2.1 Detect Driving Event
- Parent: 2.2 · Inputs: Avoidance Option, Turn Complete, Tick · Output: Driving Event
```
side_event = Left Open → Obstacle Turn Left; Right Open → Obstacle Turn Right; Both Blocked → All Blocked
IF Driving Mode is Turning AND not Turn Complete THEN Driving Event = Turning
ELSE IF Driving Mode is Backward THEN Driving Event = side_event                       (REQ-19)
ELSE IF not Front Blocked          THEN Driving Event = Path Clear                       (REQ-02)
ELSE                                    Driving Event = side_event                       (REQ-03, REQ-04, REQ-12)
(Turning with Turn Complete is handled like Forward — A-04)
```
- Requirements: REQ-03, REQ-04, REQ-12, REQ-13, REQ-19

### 2.2.2 Driving Controller (control process — Level 4 FSM)
- Parent: 2.2 · Input: Driving Event · Outputs: Driving Mode, Turn Start · Store: D2.Driving Mode
- Behaviour: see `dfd_level_4_fsm.md` (no P-Spec at Level 4).

### 3.1.1 Start Power-Up
- Parent: 3.1 · Inputs: Dust Status, Driving Mode · Output: Power-Up Timer (→ D3)
```
IF Driving Mode == Forward AND Dust Status THEN Power-Up Timer = 3     (REQ-16, A-06 restart)
```

### 3.1.2 Count Down Power-Up
- Parent: 3.1 · Inputs: Tick, Driving Mode, Power-Up Timer (D3) · Outputs: Power-Up Active, Power-Up Timer (→ D3)
```
IF Driving Mode != Forward THEN Power-Up Timer = 0                     (A-05)
Power-Up Active = (Power-Up Timer > 0)
IF Power-Up Active THEN Power-Up Timer = Power-Up Timer - 1             (consumed after this tick)
```
- Requirements: REQ-16, REQ-17

---

## Validation
- Every process of DFD Levels 0-3 has a section (18 processes): OK.
- Inputs/outputs match the diagrams and the Data Dictionary names: OK.
- Child logic refines the parent logic (e.g. 3.2 + 3.1.x = 3 Control Cleaning): OK.
- Ambiguities A-01 ~ A-07 are listed in the Event List, FSM and Data Dictionary.
