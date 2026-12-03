# Running the grid

Install `requirements.txt` and run `python app.py`, or double-click `launch.bat`. The app opens at `http://127.0.0.1:8765/`. Select the ATmega1284P board's COM port in the app. Phone recording needs ADB, USB debugging, and the stock Camera already set to 720p/120 fps slow motion.

Before a trial, set horizontal zero with the chassis level, check the gate and magnet state, enter the bead count, and check the shutter position in the Trials page. Recordings go to `../../results/captures/automated_trials` by default; `../../cv pipeline` handles analysis. Recheck zero after a board reset.

The servo signal uses Z-MIN (ATmega1284P PC4) and the magnet relay uses Y-MIN (PC3). Give the servo its own regulated 5 V supply with a common ground. These connector names come from the repurposed Ender 3 v1.1.4 board. I put the full wiring and timing notes in [controls.md](controls.md).

*The COM port got its own notes for a reason. :)*
