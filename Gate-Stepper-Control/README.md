# Direct gate and stepper controls

This is a small serial terminal for the ATmega1284P firmware. It is useful when I want to check the tilt, gate, or relay without opening the full research console. The board still runs the same firmware in `../ATmega_1284P_Firmware`.

```powershell
python -m pip install -r requirements.txt
python motion_control.py --list
python motion_control.py --port COM6
```

Type `help` in the program. Set horizontal zero only when the chassis is physically level. The allowed move range is −40° to +40°. Opening the gate or switching on the magnet acts on the hardware immediately, so use an empty feeder while checking the controls. Only one program can use the COM port at a time.
