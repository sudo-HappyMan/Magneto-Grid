# Magneto-Grid: IR acquisition and research data

## Hardware and first use

1. Upload `mega_ir_controller/mega_ir_controller.ino` to **Arduino Mega 2560 / ATmega2560**.
   This sketch reads the existing receivers only: R1=A0, R2=A1, …, R12=A11.
   Keep the motion sketch on the ATmega1284P board. No serial cable between boards is required;
   connect both to the PC by USB and choose two different COM ports in the app.
2. Receivers need their **individual load resistors**, common ground, and voltages within
   0–5 V at the Mega inputs. Keep IR emitters on during calibration and trials. Firmware
   cannot substitute for load resistors. Avoid loose or floating analog connections.
3. Close Arduino Serial Monitor, stop any old Python app, and run `launch.bat`.
   Select the motion board in **ATmega 1284P** and the Mega in **Mega 2560**. The sensor
   connection checks a firmware signature before starting acquisition. Opening a USB
   connection can reset that board. A Mega reconnect starts a fresh three-second baseline capture.
4. Leave every corridor **empty**, keep all emitters **on**, and connect the Mega. The PC app
   automatically records each receiver's normal ADC reading for three seconds after the Mega
   handshake or reset. The print's acrylic cover stays in place. Use **Recalibrate empty
   track** in the IR screen after changing lighting, alignment, wiring or resistor values.
5. The app records mean and standard deviation for each A0–A11 input separately. It flags
   unstable or near-rail channels. It infers a falling bead signal unless the empty baseline
   is below 75 ADC counts, in which case it infers rising. This inference needs a physical
   check: release a few **separate** beads, watch each affected card's raw trace, and set
   that receiver's direction to **Falls with bead** or **Rises with bead** if Auto is wrong.
6. Confirm that the raw change crosses the displayed **Enter** threshold for each used
   corridor. If a ball passes visibly but the card never changes, the optical arrangement
   or threshold needs adjustment; those missing events cannot be repaired by the baseline.
   Use video to compare individual passages and estimate missed detections before IRIS claims.
7. Baselines and any manual direction selections are saved in `ir_calibration.json`, and
   the exact copy accompanies each trial. The application repeats the three-second baseline
   after every Mega connection. High impedance receiver circuits can still suffer ADC
   settling errors despite the discarded first conversion.

## Recording a real trial

Set the chassis inclination, establish zero, and close the feeder first. Enter a trial label,
baseline/blocked/control condition, target corridor, known input batch (leave blank if unknown),
measured field (leave blank if unmeasured), reset method and notes/video filename.

Start recording in **Trials & data**. If **Open feeder gate after recording begins** is checked,
the app first receives a sample, then sends the gate-open command. This requires a connected,
stationary motion board with zero set and the gate reported closed. Otherwise acquisition can
run with the Mega alone, which is useful for sensor validation.

The duration field automatically finishes recording after the requested sensor-time interval;
zero means finish manually. Finishing does not rotate the chassis or close the gate. Motion
position/calibration changes are blocked during recording; emergency Stop and gate controls
remain available. USB failure or a Mega reset ends the trial as **interrupted**. A process crash
leaves the raw files and an incomplete recording; do not treat it as a completed replicate.

The **Gate control** screen can issue a timed magnet pulse or an OFF command. For magnetic
block trials, enter a pulse duration and enable automatic gate release to pulse immediately
after the gate-open command. You can also leave the pulse at zero and activate it manually
while recording. Every activation is cut off by the Ender firmware after at most 2000 ms;
STOP and Finish & save request OFF. Put the camera filename in the notes. **Mark observed
clog** records your observation, not proof of its exact onset. PC command timestamps and
motion-board state are saved; neither measures the relay contact or magnetic field directly.

The relay input is on the original Ender board's **Y-stop signal pin, PC3**. This build
assumes HIGH=energized, LOW=off as wired by you. The coil has its own power path; only
the relay control input goes to PC3. Connect the relay module's signal reference to
the Ender board ground as its module requires. A 10 kΩ pull-down from the relay input
to ground keeps an active-high input low while the 1284P resets, if the module does not
already provide a defined off state. Verify relay polarity with the coil supply removed
before the first energized test. The physical coil position is manually changed between
target corridors and recorded in the target-corridor field.

## What is actually measured

| Output | Definition | Scientific interpretation |
|---|---|---|
| Raw ADC | Integer 0–1023 for each input | Preserved electrical evidence; not calibrated volts or flux |
| Normalized deviation | Signed `(ADC − baseline) / threshold_delta` | Positive means movement in the selected bead direction; 1.0 is the entry threshold |
| Beam state | Enter deviated at ≥1.0; return near baseline at ≤0.5 | Hysteresis avoids some boundary chatter; there is no 80 ms lockout |
| Blocked fraction | Observed time beyond baseline threshold / observed valid time | Local beam deviation proxy, not fraction of beads routed through the corridor |
| Interruptions | Clear→blocked transitions | Resolved optical events; touching/side-by-side beads can merge, and partial crossings can be missed |
| Interruption rate | Interruptions / observed seconds | Activity proxy; not beads/s, mass flux, or a conservation-law measurement |
| First activity | First observed blocked sample from recording start | Local arrival indicator; left censored if already blocked at the first sample |
| Blockage intervals | Start/end and observed duration of each blocked run | For blockage-duration analysis; censoring flags identify incomplete runs |
| Sustained blockage | Continuous observed blockage for the chosen threshold, default 1000 ms | Candidate queue/clog OR continuous dense flow; validate with video |
| First sustained onset | Start of the first run reaching the threshold | Candidate timing only; the event log also records its later confirmation time |
| Per-second series | Observed time, occupancy, interruptions and rate by corridor | Shows changes over time; bins with missing data have reduced coverage |

For each channel, the entry threshold differs from its three-second baseline by
`max(30 ADC counts, 6 × baseline SD)` in the selected direction. For low-noise channels,
this matches Prototype 1's 30-count entry and 15-count release. The return threshold is halfway
back to baseline. A baseline is accepted if it has at least 500 samples, SD ≤35 counts, and enough ADC headroom for twice the threshold
delta. These are provisional engineering rules, **not** a measured bead detection
sensitivity. The exact baselines, directions and rule are preserved with each trial.

The live **variable signal** label uses roughly the last second of raw readings. **Stable
occlusion** means a continuously deviated beam with little recent change; dense moving
beads can create the same trace. **Near baseline** means no detected local passage in that
window; it cannot establish that a corridor is starved, because an upstream clog also
leaves the downstream beam clear. Confirm these interpretations with video or additional
sensors.

## Timing and data quality

The Mega attempts one 12-channel scan every **2000 µs: 500 samples/s per channel**. It uses
ADC prescaler 64 and discards one conversion after each channel switch to improve settling.
Channels are sequential, not simultaneous; each frame includes its measured scan span.
Timestamps identify scan start, so R12 is sampled later than R1 within that span. Do not
claim the proposal's ±1 ms timing precision for this implementation. A single 3 mm bead can
block a beam for less than one 2 ms sample interval and be missed.

The 40-byte binary packet includes sequence number, Mega `micros()` timestamp and CRC16.
USB uses 250000 baud. No string formatting or classification delays run in the acquisition
loop. A full transmit buffer drops a frame rather than blocking sampling; missing sequence
numbers expose the loss. The PC unwraps the approximately 71.6-minute device clock rollover,
but a reset starts a new session and interrupts a running trial.

For integration, the previous beam state holds until the next sample. An interval with a
missing sequence number, nonpositive time, or more than 4 ms spacing is excluded from
observed time. Blockage intervals on either side are censored; they are never joined across
the gap. This avoids inventing observations during loss. A blocked first sample is left
censored and is not counted as a newly detected interruption. An unfinished last interval
is right censored. Raw data flushes approximately once per second and at finalization;
a sudden power/process failure may lose the last buffered data.

## Files saved for every trial

All are in `trials/<UTC trial ID>/`; **Data ZIP** downloads the folder.

- `raw.csv`: all accepted frames, device and host times, scan span, sequence gaps, CRC counter,
  R1–R12 raw values, and a threshold-exceeded bitmask (bit 0=R1).
- `metadata.json`: conditions, initial motion state, exact calibration/settings, quality flags,
  effective received scan rate, code hashes, completion/interruption reason. Source hashes
  describe local files; they do not prove which sketch was flashed to the boards.
- `events.csv`: sensor transitions/sustained candidates, operator marks, and motion commands/acks.
  For sensor events the sensor column is the event scan time. For operator/motion records
  it is the nearest previous received sensor time; the host elapsed time is also retained.
- `motion.csv`: motion-board reported angle, gate, zero, movement and magnet relay command
  state. Angles are step estimates; gate and relay states are commanded states, not feedback.
- `blockage_intervals.csv`: channel, start/end, duration, left/right censor flags and threshold flag.
- `summary.csv`: one row per corridor with occupancy, activity and timing metrics.
- `timeseries.csv`: one-second bins with actual observed time, ADC mean/span and a
  provisional signal hint (`variable_signal`, `stable_occlusion_candidate`,
  `near_baseline`, or `intermittent_deviation`). Low-coverage bins are flagged.
- `report.html`, `occupancy.svg`, `activity.svg`: printable results and vector plots generated
  solely from that trial. SVGs can be imported into a poster or presentation.
- **All trial summaries CSV** in the app combines completed/interrupted summaries and their
  condition labels. Keep the quality flags when selecting data for analysis.

## A defensible IRIS presentation

1. Validate individual passages against video to quantify missed/extra optical events over
   the speed range. Then validate dense-flow state classification separately; success with
   spaced beads does not validate dense-flow counting.
2. Use the same batch, gate release, observation duration, calibration and lighting for baseline
   and blocked conditions. Run independent repeats and randomize the order of target corridors.
3. Plot per-corridor blocked-time fractions and interruption-rate changes relative to repeated
   baseline trials. Report each trial as a replicate; 500 samples/s are not 500 independent experiments.
4. Use video to confirm candidate clogs and to establish true failure order. Distinguish a
   clear downstream sensor caused by an upstream blockage from an unoccupied working corridor.
5. Obtain actual bead counts/escape counts from a separately validated counting method.
   Do not use these IR interruption counts as the proposal's discrete-Weibull escape variable,
   or use beam occupancy to claim numerical flux conservation. A duration-based survival
   analysis is a different experiment and must retain censoring information.

Sources: [Arduino Mega 2560](https://docs.arduino.cc/hardware/mega-2560),
[Arduino analog inputs](https://docs.arduino.cc/learn/microcontrollers/analog-input).

## Verification status

The Mega sketch was compiled and uploaded to the detected Mega on COM5, and a live
five-second read of the earlier 250 Hz sketch received about 250 frames/s with zero missing sequences and zero CRC
errors. These checks are communication checks, not an optical calibration. The Ender
firmware with relay control compiled for MightyCore ATmega1284P, 16 MHz external clock,
Sanguino pinout; upload it with the bootloader and board settings you used for the
working tilt controller. Automated tests use explicitly synthetic
temporary signals with known occupancy and transitions, corrupted/split packets, gaps,
censoring and clock rollover. These tests verify the software, not sensor alignment, electrical
noise, missed high-speed beads or the validity of any research hypothesis. Real trial folders
are never populated with synthetic test data.

Ender Y-stop mapping source: [Creality Melzi board pin definitions](https://github.com/Creality3DPrinting/Ender-3/blob/master/Ender-3%20Firmware%20%28Marlin%29/Ender-3%20%28includes%20power%20failure%20resume-%20English%29/Marlin/pins_MELZI_CREALITY.h).
