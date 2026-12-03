# MAGNETO-GRID research console

I use this app to run the physical grid and check the recordings afterward.
It talks to the ATmega1284P board that moves the tilt motor, feeder gate and
electromagnet relay. The **Video analysis** page accepts a 120 fps MP4, then
saves a trial summary, corridor activity graph, review video and CSV files.
Enter the number of balls loaded before choosing a video. Mark the count
exact only if the batch was counted. The board controls stay usable while
video analysis runs in the background. Videos and results are stored under
`../cv/uploads/` and `../cv/results/processed_trials/`.
The Video Analysis page also lists saved analyses from other collections,
including `../cv/results/iris_20261120/`.

## OnePlus 5T USB recording

Install Google's Android SDK Platform-Tools so `adb.exe` is at
`C:\Users\aarus\Downloads\platform-tools\adb.exe`, or set `MAGNETO_ADB` to
its full path. On the phone, enable USB debugging and authorize this PC.
Leave the stock Camera app open in **720p/120 fps Slow Motion**. ADB does not
select that proprietary mode for you.

In the Trials page, click **Refresh phone screen**, then click the red video
shutter in the displayed image once to save its position. This calibration
click does not touch the phone. Complete the trial setup and click **Record +
run trial + transfer + analyze**. The board tilts with the gate closed and
waits for the camera. The app starts recording, waits 0.5 seconds, releases
the gate. Without a magnet, it sends the camera stop tap as soon as the board
reports the gate closed. With a magnet, the board closes the gate and switches
off the magnet after the 3-second feed; the app then sends the camera stop tap.
It pulls the new MP4 from `/sdcard/DCIM/Camera`, saves it in the PC folder shown
in the Trials page, and queues CV analysis. The default folder is
`../../Data/captures/automated_trials`.
Change it in **Save original MP4 files to** and click **Save recording folder**.
The no-magnet stop uses the board event without a second screenshot check.
USB and Android response still add a short delay; this is not a frame-exact
hardware trigger.
Each filename includes trial ID, loaded count and quality, magnet mode or
corridor, and the programmed tilt angle. The trial log records the full video
path. After transfer, check **I checked that the feeder is empty** and click
**Confirm feeder empty + update analysis** to allow a derived outlet estimate.
Use **Return to 0° for refill** after the trial. The app says when the chassis
is horizontal, the gate is closed, and the magnet is off; then refill and
confirm the loaded batch for the next run. Recheck horizontal zero after a
board power cycle or reconnect. Physical bead refilling and moving the coil
between corridors remain manual.
Do one dry run and check the transferred MP4 before a long series;
stock Camera shutter behavior and save latency vary by phone software.
The final review video plays in the page; a browser-compatible H.264 copy is
saved beside the original OpenCV overlay. Install the updated requirements
to include the bundled FFmpeg fallback.

A local Python + HTML/CSS/JavaScript application for the original Creality
Ender 3 v1.1.4 board. It controls the X-connector tilt stepper and one SG90
feeder gate servo. The old LCD is not used.

## 1. Wire the SG90

**Turn off board and servo power before rewiring.** This sketch uses the
unused **Z-MIN endstop signal contact** as a 5 V logic output, mapped to
ATmega1284P **PC4**. The X motor remains on the Ender board's X connector.
The Z-MIN endstop switch must be disconnected from this contact.

| SG90 lead | Connection |
| --- | --- |
| Orange/yellow signal | Z-MIN **signal / S** contact on the Ender board (PC4) |
| Red power | **External regulated 5 V**, rated around **2 A** |
| Brown/black ground | External supply ground **and** Ender board ground |

The servo draws short current spikes when starting or pushing the gate. For a
brief, unloaded horn test, you can try the ISP 5 V and GND pins if the board
is powered normally and you watch for resets or a drop in the 5 V rail. Do
not rely on that connection for the loaded gate unless you measure and verify
the board's available 5 V current. Never connect the servo to the board's
24 V motor supply. If using a 24 V-to-5 V buck converter, its
5 V output goes to the servo, while its ground also joins the board ground.
Do not tie the buck converter's +5 V to the board's +5 V rail. Check the
**actual board markings** for signal and ground; do not infer pin order from
the connector's position. The [legacy Ender 3 pin map](https://github.com/Klipper3d/klipper/blob/master/config/printer-creality-ender3-2018.cfg)
assigns Z-MIN to PC4. [TowerPro lists 4.8 V operation](https://towerpro.com.tw/product/sg90-7/)
and indicates roughly 0.5–2 A operating current in its support response,
which is why the servo gets a separate supply.

The sketch again uses the original Arduino Servo angle commands that moved
your servo: **OPEN = 0°** and **CLOSED = 43°**, with the library's
544–2400 µs mapping. Test both commands with the
servo horn detached from the printed gate first. Reattach only after checking
that the blade moves freely and the horn does not press into a hard stop.
After each close command, the sketch sends holding pulses for 600 ms, then
stops the servo signal to eliminate holding-position hunting. The open
position remains actively driven. The app reports the signal as ACTIVE or
RELEASED. Set `RELEASE_CLOSED_SERVO_AFTER_SETTLE` to `false` if your gate
does not stay closed when the signal is released. With the signal released,
the servo no longer provides holding torque; verify that a full feeder load
cannot move the gate or pass a 3 mm bead before running unattended trials.
The **Feed balls** Quick Action alternates the chosen low and high angles,
holding each position for 0.12 seconds until the button is pressed again.
The default range is **23°–26°**. The Feeder gate panel has separate low and
high angles for Quick Actions and automated trials; save them there to keep
the settings across app restarts. Stopping commands the gate closed at **43°**.
The app sends these commands to the connected board;
keep its browser tab open while pulsing. The board's direct `GATE FEED` serial
command is separate and still uses 28° for 0.1 seconds, then 0°.

## 2. Upload the ATmega1284P sketch

Open `../../ATmega_1284P_Firmware/ATmega_1284P_Motion_Controller/ATmega_1284P_Motion_Controller.ino` in Arduino IDE.
It is for **ATmega1284P, 16 MHz, original v1.1.4 board, X motor port, and
Sanguino pinout**. Use the board/bootloader settings that successfully
uploaded your previous tilt sketch. Before uploading, copy your already
calibrated values for `DIR_HIGH_FOR_UP`, `DRIVE_RATIO`, and `ANGLE_CAL` into
the new sketch. The included values are the original defaults.

The Arduino Servo library is bundled with the Arduino IDE installation. The
sketch compiled here using MightyCore ATmega1284P, external 16 MHz clock,
Sanguino pinout. Recheck the board settings and physical zero after uploading.

## 3. Run the PC app

From this directory in PowerShell:

```powershell
python -m pip install -r requirements.txt
python app.py
```

The app opens `http://127.0.0.1:8765/` in your browser. It binds to your
own PC only. Select the ATmega1284P board's COM port in the app, then connect.
After installing the requirement once, you can also double-click `launch.bat`.

The **Predictive model** tab opens the simulator inside this app. The full-screen
link opens it in a new browser tab. To run the simulator on its own, use
`..\..\..\Predictive-Network-Simulation\launch.bat` (port 8766). If the measured
trial tables change, rebuild the model from its folder with
`python -m mgpredict build --source ..\Magneto-Grid\Research-Console`, then refresh this page.
Refresh the port list after plugging in USB. Close Arduino Serial Monitor
first, since only one application can use the COM port at a time. Connecting
usually resets the board, so establish horizontal zero again afterward.

## 4. Use the controls

1. On **Calibration**, jog the chassis in small steps while watching it.
   Verify physical horizontal with an inclinometer or level, wait for it to
   stop, then click **Set horizontal zero**. **Start recalibration** clears a
   previous zero and stops the motor before a new reference is set.
2. **Home position** returns to the recorded 0° horizontal position.
   **Trial tilt** moves to +25°.
3. **Manual motion** accepts targets from **−40° to +40°**. Negative angles
   run the stepper in the opposite direction. Changing the number or slider
   does not move the motor until **Move to target** is clicked.
4. **Stepper speed** accepts 1–100% and starts at 100% after board reset.
   The maximum is 12°/second; watch for missed steps at this speed.
   **Stop motion** holds the present position.
5. **Feeder gate** commands OPEN at 0° or CLOSED at 43°. Its manual slider
   sends a whole-number 0–43° angle when released.
6. **Quick Actions** includes 0°, +25°, −40°, gate toggle, adjustable feed pulses,
   and an electromagnet toggle. Magnet ON stays active until OFF or STOP.
7. **Electromagnet control** switches the active-low relay on Y-stop signal
   PC3: **LOW = ON; HIGH = OFF**. The sketch drives HIGH at startup. The
   displayed state is the board's commanded state,
   not physical confirmation that the relay contact switched.

## 5. Automated 25° trials

Upload this updated sketch before using **Automated trials**. The page checks
that the board is connected, the horizontal reference is set, and the motor
is stationary. Confirm the physical level, loaded feeder, bead count (mark
estimated or exact), and whether the electromagnet is installed. For a magnet
trial, choose the corridor on the photograph of the printed network and
confirm the core and relay are attached there. The board has no sensors to
independently verify those physical conditions.

Press **Record + run trial + transfer + analyze**. The board closes
the gate, sets stepper speed to 100%, tilts to +25°, waits 1 second after the
commanded position is reached, then waits for the camera. The app starts
recording and sends the release command 0.5 seconds later. The board pulses
the gate between the saved automated feed angles (default 23° and 26°) every
0.12 seconds for 3 seconds in every trial, and switches
the relay ON with the first gate movement when requested. At the feed timeout,
it commands the gate closed at 43° and switches the magnet OFF. The current phase and
remaining time appear in the app. The board runs the sequence after the
release command, even if the browser loses contact. STOP aborts the
trial, stops tilt motion, turns the relay OFF and commands the gate closed.
Run metadata is saved as `trial_logs/<trial-id>.json`, including bead count
quality and corridor, for matching to manually recorded videos. The video
analysis page remains a separate offline step.

To remove a recent processed trial, select it under **Processed trials** and
click **Move selected trial to Recycle Bin**. The confirmation lists the local
MP4, analysis folder, and matching control log when present. Shared reports
are rebuilt from the remaining trials. The archived IRIS collection is
protected from deletion in this control app.

During reset and bootloader startup the PC3 pin may float before the sketch
starts. If the relay activates in that interval, use a suitable pull-up on
the relay input so its default state is OFF, and verify this with the coil
disconnected before an unattended trial.

If the servo jitters while connected to the ISP 5 V rail, test it from a
separate regulated 5 V supply with grounds connected. A servo tester may
have a stronger supply and different pulse endpoints. Also check whether the
printed gate binds or forces the horn against a stop. Stable pulses cannot
guarantee the exact physical angle: an SG90 has no position feedback to the
controller.

The displayed tilt is calculated from commanded steps. The system cannot
detect missed steps, manual movement while unpowered, or the servo's actual
position. The angle limits are software limits relative to the recorded zero;
provide physical travel stops for the rotating assembly. `Home position` is
a return to the recorded zero, **not** sensor-based homing after a reset.

The browser app reports `ZERO UNKNOWN` after a reset. Move and Home controls
stay unavailable until horizontal zero is recorded. Servo controls remain
available without tilt zero. If the app sees no COM ports, check the USB cable,
board power, and Windows Device Manager, then use **Refresh ports**.
