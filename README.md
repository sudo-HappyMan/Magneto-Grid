# MAGNETO-GRID

This is the software and experimental record for my 12-corridor steel-ball network. I tilt the baseplate, create a local blockage with a movable electromagnet, and compare what the camera records with network models.

![Steel balls retained in a side corridor of the printed network](Data/visual-references/stable_arch2.jpeg)

I designed and printed the chassis, wired the motor and gate controls, wrote the trial software, and used slow-motion video to inspect how the balls moved. The separate [predictive network simulation](https://github.com/sudo-HappyMan/Predictive-Network-Simulation) is where I test possible explanations for the queues.

## What I measured

The earlier Y-junction study has 85 trials. Across 60 gated trials, stored queue size increased with gate distance; the fitted storage density was 1.090 balls/mm. The full-grid record has 41 unique control-logged videos: 10 without the magnet and 31 with it. In the end-frame audit, all 10 no-magnet runs cleared, while 14 of 26 magnet runs with a settled ending had a visible multi-ball group. Five magnet videos ended before a settled state could be judged.

Those observations do not, by themselves, prove that the magnet caused every retained group. The current full-grid trials were not matched randomized controls, and an end-frame group is not an exact count of trapped balls. The [results record](Research-Console/iris_results/README.md) gives the tables, checks, and limits behind these numbers. My [updated research proposal](Data/MAGNETO-GRID%20Research%20Proposal.pdf) explains the broader question and next experiments. The built full-grid trials used 160 balls, a 25° tilt, and three seconds of feeding; the earlier proposal describes a different design stage.

## What is here

- **Research-Console** runs trials, reviews the recordings, and shows the measured results.
- **CV** processes 120 fps videos and saves corridor data and review clips.
- **Gate-Stepper-Control** is a small serial controller for hardware checks.
- **ATmega_1284P_Firmware** is the current motor, gate, and relay sketch. `ATmega_328P_Firmware (prototype1)_OLD` holds earlier Y-junction work.
- **Data** has recordings, logs, tables, and research documents. **CAD** has print STLs and assembly models.

Start with `Research-Console/control_app/launch.bat`. The predictive network simulation is a separate project at `../Predictive-Network-Simulation/`; the console also opens it as a tab.

The Windows visitor package is `Releases/MagnetoGrid-Console-Windows.zip`. I build it with `python tools/build_release.py`; the ZIP is meant to be uploaded as a GitHub Release asset.

The original recordings and generated review videos are too large for the source repository. The smaller trial tables, figures, firmware, CAD exports, and analysis code are included here. The [Data folder](Data/README.md) explains what is local and what is published.

My original project files are available under the [MIT License](LICENSE).
