# Structure Chart

Generated with skill `sd-structured-chart` (Steps 3-7) from `transform_analysis.md` and the SA artifacts.

## 1. Objective
Represent the C function call hierarchy of the RVC Controller. `Main` is the root (C `main()`); `Controller` coordinates one tick.

## 2. Notation
| Element | Mermaid |
|---|---|
| Module | Rectangle [ ] |
| Library module | Subroutine [[ ]] |
| Module call | Arrow --> (label = data couples: ↓ passed down, ↑ returned) |
| Control couple | marked with ● in the label |
| Conditional call | ◇ in the label |
| Repeated call | ↻ in the label |

## 3. Module Hierarchy

```mermaid
flowchart TB
    Main["Main<br/>main()"]
    Init["Initialize Controller<br/>rvc_controller_init()"]
    FrontISR["Handle Front Interrupt<br/>rvc_controller_on_front_interrupt()"]
    Ctrl["Controller<br/>rvc_controller_tick()"]

    Sample["Acquire Sensor Inputs<br/>sensor_sample()"]
    Latch["Latch Front Interrupt<br/>sensor_latch_front()"]
    Avoid["Evaluate Avoidance Option<br/>avoidance_evaluate()"]
    Drive["Update Driving Mode<br/>driving_update()"]
    Detect["Detect Driving Event<br/>driving_detect_event()"]
    FSM["Driving Controller FSM<br/>driving_fsm_step()"]
    Timer[["Turn Timer<br/>turn_timer_*()"]]
    Power["Update Power-Up<br/>powerup_update()"]
    Dir["Generate Direction Command<br/>output_direction()"]
    Clean["Determine Cleaner Mode<br/>output_clean()"]

    Main -->|"↓ none ↑ controller"| Init
    Main -->|"◇ on interrupt ↓ front value"| FrontISR
    Main -->|"↻ every Tick ↓ left,right,dust ↑ Direction, Clean"| Ctrl
    FrontISR -->|"↓ front value"| Latch

    Ctrl -->|"↓ left,right,dust ↑ Obstacle Status, Dust Status"| Sample
    Ctrl -->|"↓ Obstacle Status ↑ Avoidance Option"| Avoid
    Ctrl -->|"↓ Avoidance Option ↑ Driving Mode"| Drive
    Ctrl -->|"↓ Dust Status, Driving Mode ↑ ● Power-Up Active"| Power
    Ctrl -->|"↓ Driving Mode ↑ Direction"| Dir
    Ctrl -->|"↓ Driving Mode, ● Power-Up Active ↑ Clean"| Clean

    Drive -->|"↓ Avoidance Option, ● Turn Complete ↑ ● Driving Event"| Detect
    Drive -->|"↓ ● Driving Event ↑ Driving Mode, ● Turn Start"| FSM
    Drive -->|"◇ ● Turn Start / consume ↑ ● Turn Complete"| Timer
```

## 4. Module Descriptions

| Module | C function | Responsibility | Called Modules |
|---|---|---|---|
| Main | `main()` (src/main.c) | Runs the controller: initializes it, forwards front interrupts, calls the controller once per Tick, emits outputs | Initialize Controller, Handle Front Interrupt, Controller |
| Initialize Controller | `rvc_controller_init()` | Sets initial state Forward, timers 0, front latch false (FSM T0) | — |
| Handle Front Interrupt | `rvc_controller_on_front_interrupt()` | Entry point for the front interrupt | Latch Front Interrupt |
| Controller | `rvc_controller_tick()` | Coordinates one tick in afferent → central → efferent order and records a state snapshot | Acquire Sensor Inputs, Evaluate Avoidance Option, Update Driving Mode, Update Power-Up, Generate Direction Command, Determine Cleaner Mode |
| Latch Front Interrupt | `sensor_latch_front()` | Store the front value (D1) | — |
| Acquire Sensor Inputs | `sensor_sample()` | Sample left/right/dust and compose Obstacle Status | — |
| Evaluate Avoidance Option | `avoidance_evaluate()` | Classify obstacles (left priority) | — |
| Update Driving Mode | `driving_update()` | One step of the driving control | Detect Driving Event, Driving Controller FSM, Turn Timer |
| Detect Driving Event | `driving_detect_event()` | Build the Driving Event from the option, state and Turn Complete | — |
| Driving Controller FSM | `driving_fsm_step()` | FSM transitions T1-T10 | — |
| Turn Timer (library) | `turn_timer_start/consume/complete()` | 3-tick timer | — |
| Update Power-Up | `powerup_update()` | Start / count down the 3-tick clean_up period | — |
| Generate Direction Command | `output_direction()` | Driving Mode → Direction | — |
| Determine Cleaner Mode | `output_clean()` | Driving Mode + Power-Up Active → Clean | — |

## 5. Module Interfaces

| Caller | Callee | Input Data | Output Data | Control Information |
|---|---|---|---|---|
| Main | Controller | left, right, dust (bool) | RvcOutput {direction, clean} | called every Tick (repeated) |
| Main | Handle Front Interrupt | front (bool) | — | conditional: only when an interrupt arrives |
| Handle Front Interrupt | Latch Front Interrupt | front (bool) | — | — |
| Controller | Acquire Sensor Inputs | left, right, dust | ObstacleStatus, dust_status | — |
| Controller | Evaluate Avoidance Option | ObstacleStatus | AvoidanceOption | — |
| Controller | Update Driving Mode | AvoidanceOption | DrivingMode | — |
| Controller | Update Power-Up | dust_status, DrivingMode | — | Power-Up Active (flag) |
| Controller | Generate Direction Command | DrivingMode | Direction | — |
| Controller | Determine Cleaner Mode | DrivingMode | CleanMode | Power-Up Active (flag) |
| Update Driving Mode | Detect Driving Event | AvoidanceOption, DrivingMode | — | Turn Complete in, Driving Event out |
| Update Driving Mode | Driving Controller FSM | — | DrivingMode | Driving Event in, Turn Start out |
| Update Driving Mode | Turn Timer | — | — | Turn Start in (conditional), Turn Complete out |

## 6. SA-to-SD Traceability

| SA Process ID | SA Process Name | SD Module | Design Rationale |
|---|---|---|---|
| 0 | RVC Controller | Main, Controller | Root and tick coordinator |
| 1.1 | Latch Front Interrupt | Handle Front Interrupt, Latch Front Interrupt | Interrupt path is separate from the periodic tick (REQ-08) |
| 1.2, 1.3, 1.4 | Sample Side/Dust Sensors, Compose Obstacle Status | Acquire Sensor Inputs | Cohesive afferent function; all executed once per tick |
| 2.1 | Evaluate Avoidance Option | Evaluate Avoidance Option | Pure function, easy to unit-test |
| 2.2 | Control Driving Mode | Update Driving Mode | Hides D2 Driving State |
| 2.2.1 | Detect Driving Event | Detect Driving Event | Separates event detection from control |
| 2.2.2 | Driving Controller | Driving Controller FSM | Implements Level 4 FSM |
| 2.3 | Manage Turn Timer | Turn Timer (library) | Reusable counter |
| 2.4 | Generate Direction Command | Generate Direction Command | Efferent |
| 3.1, 3.1.1, 3.1.2 | Manage / Start / Count Down Power-Up | Update Power-Up | Hides D3 Power-Up State |
| 3.2 | Determine Cleaner Mode | Determine Cleaner Mode | Efferent |

## 8. Design Validation
- Every SA process 0-3.x maps to at least one module (table 6): OK.
- Data Stores are hidden inside the modules that own them: D1 → sensor module, D2 → driving module, D3 → power-up module (information hiding).
- Modules communicate only by parameters/return values (data coupling); only Power-Up Active, Turn Start, Turn Complete and Driving Event are control couples, as in the DFD.
- Controller call order is consistent with the FSM: FSM step happens before Power-Up and output generation in the same tick.
- No module or behaviour beyond the SA artifacts was introduced.
