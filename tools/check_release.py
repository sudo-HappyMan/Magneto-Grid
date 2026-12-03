from pathlib import Path
import subprocess
import time
import urllib.request
import zipfile


root = Path(__file__).resolve().parents[1] / "Releases"
bundle = root / "MagnetoGrid-Console-Windows"
assert (bundle / "Predictive-Network-Simulation" / "outputs" / "report.html").is_file()
archive = root / "MagnetoGrid-Console-Windows.zip"
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert any(name.endswith("Predictive-Network-Simulation/outputs/report.html") for name in z.namelist())

p = subprocess.Popen([str(bundle / "MagnetoGrid-Console.exe"), "--no-browser", "--port", "8877"],
                     cwd=bundle, creationflags=subprocess.CREATE_NO_WINDOW)
try:
    for _ in range(50):
        try:
            home = urllib.request.urlopen("http://127.0.0.1:8877/", timeout=2)
            simulator = urllib.request.urlopen("http://127.0.0.1:8877/predictive/", timeout=2)
            assert home.status == simulator.status == 200
            print("Console and nested simulator: HTTP 200; ZIP valid")
            break
        except Exception:
            time.sleep(.5)
    else:
        raise RuntimeError("Console release did not start")
finally:
    p.terminate()
    p.wait(timeout=10)
