# Research Console

I use the console to control the rig and check the recordings afterward. You can also open Video Analysis with a saved clip and no hardware.

## Windows releases

On the [Releases page](https://github.com/sudo-HappyMan/Magneto-Grid/releases), look under **Assets**:

- **Magneto-Grid-ResearchConsole.zip** includes the controls, video analysis, and published results.
- **Magneto-Grid-Full_ResearchConsole.zip** includes those features and the predictive model.

Extract the whole ZIP into a folder you can write to, such as Documents. Open the extracted edition folder and run the EXE with the matching name. Keep the folders that came with the EXE beside it. The console opens at http://127.0.0.1:8765/.

## Add the model later

1. Open [Predictive-Network-Simulation](https://github.com/sudo-HappyMan/Predictive-Network-Simulation) and choose **Code → Download ZIP**.
2. Extract it and rename the extracted folder to `Predictive-Network-Simulation`. Check that `mgpredict`, `data`, and `outputs` are directly inside that folder.
3. Put the folder next to `Magneto-Grid-Console.exe`. If you are running from source, put it inside the MAGNETO-GRID project root beside `research console` and `cv pipeline`.
4. Restart the console and open **Predictive model**.

## Run from source

Use **Code → Download ZIP** on the MAGNETO-GRID repo and extract it. From the extracted project root:

```powershell
python -m pip install -r "research console/control_app/requirements.txt"
python "research console/control_app/app.py"
```

For the physical rig, connect the controller via USB and select its COM port. See the [wiring and trial notes](control_app/controls.md) and [recording checklist](video-setup.md).