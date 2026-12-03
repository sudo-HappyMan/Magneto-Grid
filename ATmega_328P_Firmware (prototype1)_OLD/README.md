# ATmega328P-era prototype sketches

These are the older Y-junction and two-sensor experiments. They show the path from IR calibration and bead sensing toward the later video pipeline. They are **not** the current 12-corridor firmware, and the project no longer uses the IR sensors for the final grid.

Each sketch has its own Arduino-style folder. `Prototype1_IR_BeadSensingV2` is the latest two-sensor version here. The source files use `A0` and `A1`, so an Arduino Uno-class ATmega328P board is a plausible target, but this collection does not prove which exact board was used for every historical run. Check the pin mapping and servo wiring before uploading one to hardware.

The matching prototype data and early CV scripts are in `../Data/prototype-1`.
