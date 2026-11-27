# Preliminary Requirements

## 1. System Description

- REQ-01: An RVC automatically cleans and mops household surface.
- REQ-02: It goes straight forward while cleaning.
- REQ-03: If its sensors found an obstacle, it stops cleaning, turns aside left or right, and goes forward with cleaning.
- REQ-04: If there are obstacles in both front, left and right, it moves backward and turns aside left or right, and goes forward.
- REQ-05: If it detects dust, power up the cleaning for a while.
- REQ-06: We do not consider the detail design and implementation on HW controls.
- REQ-07: We only focus on the automatic cleaning function.

## 2. Additional Specifications (confirmed 2026-11-06)

### Sensor Inputs
- REQ-08: Front Sensor Input is delivered as an interrupt (event-driven, not periodic). Value: Boolean (true = obstacle in front).
- REQ-09: Left Sensor Input is delivered periodically, once every tick. Value: Boolean (true = obstacle on the left).
- REQ-10: Right Sensor Input is delivered periodically, once every tick. Value: Boolean (true = obstacle on the right).
- REQ-11: Dust Sensor Input is delivered periodically, once every tick. Value: Boolean (true = dust detected).

### Movement Rules
- REQ-12: When both a left turn and a right turn are possible (left and right are both clear), the RVC turns left. Left turn has priority over right turn.
- REQ-13: A turn (left or right) is performed for 3 ticks.
- REQ-14: Movement commands (Direction) are: Forward, Backward, Turn Left, Turn Right.

### Cleaner Rules
- REQ-15: The Cleaner mode is one of: clean_off, clean_on, clean_up.
- REQ-16: When dust is detected, the Cleaner operates in clean_up for 3 ticks.
- REQ-17: clean_off is used only while the RVC is moving backward or turning.
- REQ-18: While the RVC moves forward, the Cleaner is clean_on, or clean_up during the 3-tick dust period.

## 3. Additional Specification (user instruction, 2026-11-02)

Source: user prompt to the coding agent on 2026-11-02 — "후진할때는좌우가열릴때까지 / 후진한이후에회전을해야해"
(While moving backward, keep moving backward until left or right opens; turn after moving backward.)

- REQ-19: While moving backward (REQ-04), the RVC keeps moving backward until the left or the right side becomes clear. It then turns toward the clear side (REQ-12 left priority applies) and goes forward.
