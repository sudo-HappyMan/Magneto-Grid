# Research console

This is the app I use during a trial: set the tilt, pulse the feeder gate, switch the magnet relay, record from the phone, and review the CV output. It also has a tab for the separate predictive network simulation.

Run `control_app/launch.bat`, then open `http://127.0.0.1:8765/`. Select the board's COM port in the app. The CV files are in `../CV`; recordings and trial logs are under `../Data`.

Board wiring and the trial sequence are in [control_app/README.md](control_app/README.md). My longer chassis and print notes are in [docs/BUILD_NOTES.md](docs/BUILD_NOTES.md); measured results are in `iris_results/`.
