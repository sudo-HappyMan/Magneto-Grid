# Feeder and bottom receiver — 6 November 2026

Print ONE of each needed STL, at 100% scale, in its exported orientation.
Use the matching new feeder and gate parts together. The existing main base
accepts the receiver bridge at its existing holes.

| STL | Purpose / print orientation |
| --- | --- |
| `feeder.stl` | Revised holes and wider blade slot; flat underside on bed |
| `gate.stl` | Sliding blade with horn-pin slot; flat on bed |
| `gate_guide_cap.stl` | Gate roof and blade guides; flat underside on bed |
| `servo_gate_bracket.stl` | Upright SG90 mounting frame; exported front face on bed |
| `return_inlet_cap.stl` | Feeder tube connector; socket upward for printing |
| `outlet_receiver.stl` | 40 x 38 x 18 mm body; exported closed roof on bed |
| `outlet_receiver_lid.stl` | Bottom plate/tube connector; socket upward for printing, downward when installed |
| `outlet_mount_bridge.stl` | Uses the two existing base holes; flat side on bed |
| `dummy_plug.stl` | ONE plug for an unused 3.30 mm square core socket; duplicate in the slicer as needed |

Cut the revised `templates/feeder_lid2d.svg` from 3 mm clear acrylic at 1:1.
It is one service cover with notches for the servo bracket feet. The printed
guide cap now covers the downstream gate area.

Tube OD is confirmed as 20 mm. **Tube ID is still assumed to be 16 mm.**
Measure it and set `return_tube_id` in `magneto_grid_v2.scad` before printing
the two tube connectors and receiver body; regenerate those three STLs after
changing it. Both sockets are nominally 20.3 mm and have four radial 2.6 mm
M3 tap pilots plus four flange mounting holes.

The SG90 drives its ORIGINAL horn and an M2 pin 5 mm from the horn centre.
The pin runs in the horizontal blade slot. Nominal horn travel is +/-30
degrees around horizontal, producing 5 mm blade lift. Actual SG90 ear and
shaft positions must be checked on the bracket; centre and calibrate the servo
before connecting a loaded blade. See README.md for hardware and assembly.

The dummy plug has a 3.20 mm square stem, 6.0 mm insertion length and 6 x 6 x
1.5 mm flange. Its face sits flush with the ball floor when the flange rests
against the printed base's underside. Try one plug in the real base before
duplicating it; adjust `dummy_fit_clear` in OpenSCAD if needed.

The smaller receiver drains into the return tube during a trial. Provide
enough storage in the low section of the tube to hold the batch without
backing up into the network. Full automatic return has not been physically
validated by these CAD checks.

Previews: `renders/gate_closed.png`, `renders/gate_open.png`,
`renders/receiver_underside.png` and `renders/assembly.png`.
