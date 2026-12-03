"""Serve the sibling predictive model inside the research console."""
from __future__ import annotations

import sys
from dataclasses import asdict
from functools import lru_cache
from pathlib import Path
from release_paths import HOME

MODEL_NAME = "Predictive-Network-Simulation"
inside = HOME / MODEL_NAME
beside = HOME.parent / MODEL_NAME
# I keep the simulator beside the repo during development. In the full ZIP
# it moves in with the console.
MODEL_ROOT = inside if inside.exists() or getattr(sys, "frozen", False) or not beside.exists() else beside
OUTPUT_ROOT = MODEL_ROOT / "outputs"
DATA_ROOT = MODEL_ROOT / "data"


def available():
    return all(path.is_file() for path in (
        OUTPUT_ROOT / "report.html",
        DATA_ROOT / "manifest.json",
        DATA_ROOT / "topology.json",
        MODEL_ROOT / "mgpredict" / "simulator.py",
    ))


@lru_cache(maxsize=1)
def _model():
    if not available():
        raise FileNotFoundError(f"Predictive model missing: {MODEL_ROOT}")
    if str(MODEL_ROOT) not in sys.path:
        sys.path.insert(0, str(MODEL_ROOT))
    from mgpredict.data import read_json, verify_snapshot
    from mgpredict.simulator import Scenario, simulate
    verify_snapshot(DATA_ROOT)
    return read_json(DATA_ROOT / "topology.json"), Scenario, simulate


def run(payload: dict, *, ensemble: bool = False) -> dict:
    topology, Scenario, simulate = _model()
    scenario = Scenario(**payload)
    scenario.validate(topology)
    if scenario.particles > 1000 or scenario.horizon_s > 30 or scenario.horizon_s / scenario.dt_s > 6000:
        raise ValueError("Viewer limit: 1000 particles, 30 seconds, 6000 steps")
    if not ensemble:
        return simulate(topology, scenario)
    trials = []
    # Keep the seeds repeatable. A lucky run should be easy to interrogate. :)
    for seed in range(scenario.seed, scenario.seed + 20):
        options = asdict(scenario)
        options["seed"] = seed
        summary = simulate(topology, Scenario(**options), include_snapshots=False)["summary"]
        trials.append({"seed": seed, "delivered": summary["delivered"],
                       "in_network": summary["in_network"],
                       "waiting_at_source": summary["waiting_at_source"],
                       "mean_residence_s": summary["mean_network_residence_s_of_delivered"]})
    return {"scenario": asdict(scenario), "trials": trials}
