# The EXE may travel. Its folders need to come along.
from pathlib import Path
import sys


# Windows shortcuts can start us from anywhere. The files always stay put.
def magneto_home():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[2]


HOME = magneto_home()
CONTROL = HOME / "research console" / "control_app"
