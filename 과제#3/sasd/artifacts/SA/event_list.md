# Event List

Source: `preliminary_requirements.md` (REQ-01 ~ REQ-19). Generated with skill `sa-event-list`.

| Input/Output Event | Description |
|---|---|
| Front Sensor Input | Input (control, interrupt). Boolean obstacle signal from the front sensor, delivered as an interrupt whenever it is raised; true = obstacle in front. Triggers obstacle avoidance. (REQ-03, REQ-04, REQ-08) |
| Left Sensor Input | Input (data, periodic). Boolean obstacle value of the left side, sampled once every tick; true = obstacle on the left. Used to choose the turn direction and to detect that the left side opened while moving backward. (REQ-04, REQ-09, REQ-12, REQ-19) |
| Right Sensor Input | Input (data, periodic). Boolean obstacle value of the right side, sampled once every tick; true = obstacle on the right. (REQ-04, REQ-10, REQ-12, REQ-19) |
| Dust Sensor Input | Input (data, periodic). Boolean dust detection value, sampled once every tick; true = dust detected. Triggers the cleaning power-up. (REQ-05, REQ-11, REQ-16) |
| Tick | Input (temporal). Periodic clock event that drives sampling of the periodic sensors and counts the 3-tick turn and 3-tick power-up durations. (REQ-09 ~ REQ-11, REQ-13, REQ-16) |
| Direction | Output. Movement command sent to the motor every tick: Forward, Backward, Turn Left, Turn Right. (REQ-02 ~ REQ-04, REQ-12 ~ REQ-14, REQ-19) |
| Clean | Output. Cleaning mode command sent to the cleaner every tick: clean_off, clean_on, clean_up. (REQ-01, REQ-03, REQ-05, REQ-15 ~ REQ-18) |

## Event Classification

| Event | Category | Requirement |
|---|---|---|
| Front Sensor Input | Control event (interrupt) | REQ-08 |
| Left / Right / Dust Sensor Input | Flow-oriented event (periodic) | REQ-09 ~ REQ-11 |
| Tick | Temporal event | REQ-09 ~ REQ-11, REQ-13, REQ-16 |
| Direction, Clean | Flow-oriented output events | REQ-14, REQ-15 |

## Reported Ambiguities

- A-01: REQ-01 mentions mopping, but no separate mop command or mop mode is defined (REQ-15 defines only cleaner modes). Mopping is treated as part of the `Clean` output; no separate mop event is created.
- A-02: The source of `Tick` (clock) is not named in the requirements. It is modelled as an external Clock terminator.
