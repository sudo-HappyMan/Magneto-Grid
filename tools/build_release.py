"""Build the Windows console bundle. Run from the Magneto-Grid folder."""
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile


PROJECT = Path(__file__).resolve().parents[1]
SIMULATOR = PROJECT.parent / "Predictive-Network-Simulation"
BUILD = PROJECT / ".release-build"
RELEASES = PROJECT / "Releases"
BUNDLE = RELEASES / "MagnetoGrid-Console-Windows"
ICON = PROJECT / "assets" / "magneto_grid.ico"


def copy_some(source, target, keep):
    for path in source.rglob("*"):
        if path.is_file() and keep(path):
            dest = target / path.relative_to(source)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, dest)


def main():
    if not SIMULATOR.is_dir():
        raise SystemExit("Put Predictive-Network-Simulation beside Magneto-Grid first.")
    if not BUNDLE.resolve().is_relative_to(RELEASES.resolve()):
        raise SystemExit("Build folder must stay inside Releases.")
    if not ICON.is_file():
        raise SystemExit("Missing app icon. Run python tools/make_icon.py first.")
    if BUNDLE.exists() and any(BUNDLE.iterdir()):
        shutil.rmtree(BUNDLE)
    old_layout = RELEASES / "Predictive-Network-Simulation"
    if old_layout.exists():
        if not old_layout.resolve().is_relative_to(RELEASES.resolve()):
            raise SystemExit("Old release folder escaped Releases.")
        shutil.rmtree(old_layout)
    BUNDLE.mkdir(parents=True, exist_ok=True)
    BUILD.mkdir(exist_ok=True)

    app = PROJECT / "Research-Console" / "control_app"
    cmd = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean",
           "--onefile", "--console", "--name", "MagnetoGrid-Console",
           "--icon", str(ICON),
           "--distpath", str(BUNDLE), "--workpath", str(BUILD / "work"),
           "--specpath", str(BUILD),
           "--hidden-import", "cv2", "--hidden-import", "scipy.stats",
           "--hidden-import", "scipy.optimize", "--hidden-import", "matplotlib.pyplot",
           "--hidden-import", "PIL.Image", "--hidden-import", "imageio_ffmpeg",
           "--hidden-import", "send2trash",
           str(app / "app.py")]
    subprocess.run(cmd, check=True, cwd=PROJECT)

    control = BUNDLE / "Research-Console" / "control_app"
    control.mkdir(parents=True)
    for name in ("index.html", "styles.css", "app.js"):
        shutil.copy2(app / name, control / name)
    results = PROJECT / "Research-Console" / "iris_results"
    copy_some(results, BUNDLE / "Research-Console" / "iris_results",
              lambda p: "IRIS_JUDGES_PACK" not in p.parts and
              p.suffix.lower() in {".csv", ".json", ".png", ".jpg", ".jpeg", ".md", ".mp4"})
    cv = PROJECT / "CV"
    copy_some(cv, BUNDLE / "CV", lambda p: len(p.relative_to(cv).parts) == 1 and
              p.suffix.lower() in {".py", ".json", ".jpg", ".jpeg", ".png"})
    (BUNDLE / "CV" / "results").mkdir(parents=True, exist_ok=True)
    for folder in ("mgpredict", "data", "outputs", "configs"):
        source = SIMULATOR / folder
        copy_some(source, BUNDLE / "Predictive-Network-Simulation" / folder,
                  lambda p: p.suffix.lower() not in {".pyc", ".mp4"})
    ffmpeg = None
    try:
        import imageio_ffmpeg
        ffmpeg = Path(imageio_ffmpeg.get_ffmpeg_exe())
    except (ImportError, RuntimeError):
        pass
    if ffmpeg and ffmpeg.is_file():
        shutil.copy2(ffmpeg, BUNDLE / "ffmpeg.exe")
    (BUNDLE / "Data" / "captures" / "automated_trials").mkdir(parents=True)
    (BUNDLE / "README.txt").write_text(
        "MAGNETO-GRID research console\n\n"
        "Keep this folder together and run MagnetoGrid-Console.exe. "
        "The browser will open at http://127.0.0.1:8765/.\n"
        "Predictive-Network-Simulation is inside this folder.\n"
        "For physical trials, connect the ATmega1284P board and select its COM port. "
        "Phone capture also needs Android Platform-Tools (adb) and USB debugging.\n"
        "Original trial recordings are not included in this download. "
        "The Results tab includes selected processed clips and the saved research figures. "
        "Videos analyzed by visitors are saved separately and do not change those research results.\n",
        encoding="utf-8")
    archive = RELEASES / "MagnetoGrid-Console-Windows.zip"
    if archive.exists():
        archive.unlink()
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for path in BUNDLE.rglob("*"):
            if path.is_file():
                z.write(path, path.relative_to(RELEASES))
    print("Ready:", archive)


if __name__ == "__main__":
    main()
