# SD-to-Implementation Traceability

Generated with skill `impl-c-implementation`. Every Structure Chart module is implemented as one C function; caller-callee relationships are preserved.

| Structure Chart module | C function | File | SA process | Called by (implemented) |
|---|---|---|---|---|
| Main | `main()` | src/main.c | 0 | — (process entry) |
| Initialize Controller | `rvc_controller_init()` | src/rvc_controller.c | 0 (FSM T0) | main |
| Handle Front Interrupt | `rvc_controller_on_front_interrupt()` | src/rvc_controller.c | 1.1 | main (on `F` command) |
| Controller | `rvc_controller_tick()` | src/rvc_controller.c | 0 | main (every `T` command) |
| Latch Front Interrupt | `sensor_latch_front()` | src/sensor_input.c | 1.1 | rvc_controller_on_front_interrupt |
| Acquire Sensor Inputs | `sensor_sample()` | src/sensor_input.c | 1.2, 1.3, 1.4 | rvc_controller_tick |
| Evaluate Avoidance Option | `avoidance_evaluate()` | src/avoidance.c | 2.1 | rvc_controller_tick |
| Update Driving Mode | `driving_update()` | src/driving_controller.c | 2.2 | rvc_controller_tick |
| Detect Driving Event | `driving_detect_event()` | src/driving_controller.c | 2.2.1 | driving_update |
| Driving Controller FSM | `driving_fsm_step()` | src/driving_controller.c | 2.2.2 (Level 4 FSM) | driving_update |
| Turn Timer (library) | `turn_timer_start/consume/complete()` | src/turn_timer.c | 2.3 | driving_update |
| Update Power-Up | `powerup_update()` | src/powerup.c | 3.1, 3.1.1, 3.1.2 | rvc_controller_tick |
| Generate Direction Command | `output_direction()` | src/actuator_output.c | 2.4 | rvc_controller_tick |
| Determine Cleaner Mode | `output_clean()` | src/actuator_output.c | 3.2 | rvc_controller_tick |

Additional (not in the Structure Chart, no behaviour): `sensor_init`, `driving_init`, `powerup_init` are initialisers called by `rvc_controller_init`; `rvc_controller_snapshot` is a read-only accessor for the simulator's State Inspector (the skill asks to expose internal state through a read-only interface).

## Data Store → owner (information hiding)

| SA Data Store | C structure | Owner module |
|---|---|---|
| D1 Sensor Status | `SensorStatus` | sensor_input.c |
| D2 Driving State | `DrivingState` (+ `TurnTimer`) | driving_controller.c / turn_timer.c |
| D3 Power-Up State | `PowerUpState` | powerup.c |

## Differences from the Structure Chart
- None in module hierarchy or call relationships.
- The FSM is implemented as event → next-state (`driving_fsm_step`); the turn-completion priority rule of the FSM (T10 before T1-T4) is realised in `driving_detect_event`, which is the SA split 2.2.1 / 2.2.2.
