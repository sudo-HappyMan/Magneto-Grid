# ATmega1284P motion firmware

`atmega1284p_motion_control_firmware/atmega1284p_motion_control_firmware.ino` is the current sketch for the tilt motor, SG90 gate, and magnet relay. Open the sketch folder in Arduino IDE so the folder and `.ino` names match.

The microcontroller is an **ATmega1284P at 16 MHz**. The physical board came from an Ender 3 v1.1.4, so its connector names still matter: X for the stepper, Z-MIN signal (PC4) for the servo signal, and Y-MIN (PC3) for the active-low relay. “ATmega1284P” is the firmware target; “Ender 3” describes the board carrying it. Keep the servo on its separate regulated 5 V supply with a common ground.

The serial protocol runs at 115200 baud. The main commands are `STATUS`, `CALJOG`, `ZERO`, `MOVE`, `HOME`, `TILT25`, `SPEED`, `GATE OPEN/CLOSE/ANGLE`, `MAGNET ON/OFF`, and `STOP`. The research console sends these commands. This sketch does not remember horizontal zero after power is removed, so the it needs a calibration at every statup.

The original board settings and wiring notes are in `../research%20console/control_app/README.md`. Check actual connector markings before wiring; this folder name alone does not describe the board pinout.

*Labeling wires before unplugging them is just git commit for the physical world. I’m finally learning.*
