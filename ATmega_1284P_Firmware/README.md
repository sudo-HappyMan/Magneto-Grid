# ATmega1284P motion firmware

`ATmega_1284P_Motion_Controller/ATmega_1284P_Motion_Controller.ino` is the current sketch for the tilt motor, SG90 gate, and magnet relay. Open the sketch folder in Arduino IDE so the folder and `.ino` names match.

The microcontroller is an **ATmega1284P at 16 MHz**. The physical board came from an Ender 3 v1.1.4, so its connector names still matter: X for the stepper, Z-MIN signal (PC4) for the servo signal, and Y-MIN (PC3) for the active-low relay. “ATmega1284P” is the firmware target; “Ender 3” describes the board carrying it. Keep the servo on its separate regulated 5 V supply with a common ground.

The serial protocol runs at 115200 baud. The main commands are `STATUS`, `CALJOG`, `ZERO`, `MOVE`, `HOME`, `TILT25`, `SPEED`, `GATE OPEN/CLOSE/ANGLE`, `MAGNET ON/OFF`, and `STOP`. The research console or `../Gate-Stepper-Control/motion_control.py` can send them. This sketch does not remember horizontal zero after power is removed.

The original board settings and wiring notes are in `../Research-Console/control_app/README.md`. Check actual connector markings before wiring; this folder name alone does not describe the board pinout.
