from pathlib import Path
import sys


def magneto_home():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[2]


HOME = magneto_home()
CONTROL = HOME / "Research-Console" / "control_app"
