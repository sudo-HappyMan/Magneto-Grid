"""Serve the sibling predictive model inside the research console."""
from __future__ import annotations

import sys
from dataclasses import asdict
from functools import lru_cache
from pathlib import Path
from release_paths import HOME

MODEL_ROOT = (HOME if getattr(sys, "frozen", False) else HOME.parent) / "Predictive-Network-Simulation"
OUTPUT_ROOT = MODEL_ROOT / "outputs"
DATA_ROOT = MODEL_ROOT / "data"


@lru_cache(maxsize=1)
def _model():
    if not MODEL_ROOT.is_dir():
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
    for seed in range(scenario.seed, scenario.seed + 20):
        options = asdict(scenario)
        options["seed"] = seed
        summary = simulate(topology, Scenario(**options), include_snapshots=False)["summary"]
        trials.append({"seed": seed, "delivered": summary["delivered"],
                       "in_network": summary["in_network"],
                       "waiting_at_source": summary["waiting_at_source"],
                       "mean_residence_s": summary["mean_network_residence_s_of_delivered"]})
    return {"scenario": asdict(scenario), "trials": trials}
