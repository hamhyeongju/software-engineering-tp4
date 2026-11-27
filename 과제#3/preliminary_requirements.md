## Inputs
- preliminary_requirements.md 
- artifacts/SA/event_list.md 
- artifacts/SA/context_diagram.md 
- artifacts/SA/data_dictionary.md (if available) 
- artifacts/sA/DFD/dfd_level_0.md (if available) 
- artifacts/SA/DFD/dfd_level_1.md (if available) 
- artifacts/SA/DFD/dfd_level_2.md (if available) 
- artifacts/SA/DFD/dfd_leve1_3.md (if available)

An RVC automatically cleans and mops household surface.
It goes straight forward while cleaning.
If its sensors found an obstacle, it stops cleaning, turns aside left or right, and goes forward with cleaning.
If there are obstacles in both front, left and right, it move backward and turn aside left or right, and goes 
forward.
If it detects dust, power up the cleaning for a while.
We do not consider the detail design and implementation on HW controls.
We only focus on the automatic cleaning function. 