# MAGNETO-GRID

I built MAGNETO-GRID to see where the load goes when one route clogs. The rig has 12 tilted corridors that carry steel beads. I can move an electromagnet between corridors, trigger it during a run, and use the camera to see where the beads pile up or take another route.

[Read my research paper](results/Research%20paper.pdf)

![MAGNETO-GRID research poster](results/poster.png)

- **Research Console** sends commands over USB serial to tilt the grid, move the feeder gate, and switch the magnet. With ADB set up, it can trigger the phone camera (I used OnePlus stock camera @120fps) and pull the recording back for analysis. [Console setup](research%20console/README.md)
- **Computer vision** uses OpenCV to line up the board in each 120 fps recording and follow visible bead candidates. It produces annotated clips and corridor activity tables. Crossing events count passages at a line, so the same bead can show up in several corridors. Touching beads can be hard to separate in crowded frames. [CV pipeline](cv%20pipeline/README.md)
- **Firmware** runs on an ATmega1284P and drives the stepper, servo, and relay for the electromagnet. I set horizontal zero on the rig (once at startup) before running trials. [Sketch and wiring](firmware/README.md)
- **Results and simulation** are two tabs in the app. The first shows the recorded trials. The second is optional and lets you try different closures and queue capacities. [Recorded results](results/README.md) · [Simulator repo](https://github.com/sudo-HappyMan/Predictive-Network-Simulation)

On Windows, download one of the release ZIPs and extract the entire folder. You can analyze a compatible MP4 without connecting the hardware. The [console guide](research%20console/README.md) covers both editions and running from source.

Built with Python, NumPy, OpenCV, SciPy, and an irresponsible number of late-night coffee cups. :)

[MIT License](LICENSE)
