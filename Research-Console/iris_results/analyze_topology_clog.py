"""Exploratory edge topology versus manually audited retained groups.

The graph is read from the printed chassis SCAD file; outcomes come from the
last-frame visual audit. This is a descriptive comparison, not a Motter-Lai fit.
"""
from __future__ import annotations

import csv
import json
import re
from collections import Counter, deque
from pathlib import Path

import matplotlib.pyplot as plt
from scipy.stats import binomtest, fisher_exact


HERE = Path(__file__).resolve().parent
SCAD = HERE.parent / "magneto_grid_v2.scad"
AUDIT = HERE / "end_frame_visual_audit.csv"


def shortest_paths(graph, source, target):
    distance = {source: 0}
    queue = deque([source])
    while queue:
        node = queue.popleft()
        for neighbor, _ in graph[node]:
            if neighbor not in distance:
                distance[neighbor] = distance[node] + 1
                queue.append(neighbor)

    def walk(node, path):
        if node == target:
            yield tuple(path)
        else:
            for neighbor, corridor in graph[node]:
                if distance.get(neighbor) == distance[node] + 1:
                    yield from walk(neighbor, path + [corridor])

    return list(walk(source, []))


def main():
    scad = SCAD.read_text(encoding="utf-8")
    match = re.search(r"\bedges\s*=\s*(\[.*?\]);", scad, flags=re.S)
    if match is None:
        raise RuntimeError("Cannot find corridor edges in SCAD")
    edges = {i + 1: tuple(pair) for i, pair in enumerate(json.loads(match.group(1)))}
    graph = {i: [] for i in range(9)}
    for corridor, (start, end) in edges.items():
        graph[start].append((end, corridor))
        graph[end].append((start, corridor))

    centrality = Counter()
    for source in range(9):
        for target in range(source + 1, 9):
            paths = shortest_paths(graph, source, target)
            for path in paths:
                for corridor in path:
                    centrality[corridor] += 1 / len(paths)
    centrality = {corridor: centrality[corridor] / 36 for corridor in edges}
    inlet_outlet_paths = shortest_paths(graph, 0, 8)
    inlet_outlet_share = {
        corridor: sum(corridor in path for path in inlet_outlet_paths) / len(inlet_outlet_paths)
        for corridor in edges
    }

    with AUDIT.open(encoding="utf-8", newline="") as stream:
        audit = list(csv.DictReader(stream))
    outcomes = {}
    for corridor in edges:
        settled = [row for row in audit if row["target"] == f"C{corridor}" and row["settled_end_recorded"] == "True"]
        successes = sum(row["visible_multi_bead_group"] == "True" for row in settled)
        outcomes[corridor] = (successes, len(settled))

    with (HERE / "topology_clog_comparison.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["corridor", "upstream_node", "downstream_node", "unweighted_edge_betweenness", "inlet_outlet_shortest_path_share", "visible_group", "settled_trials"])
        for corridor, (start, end) in edges.items():
            successes, trials = outcomes[corridor]
            writer.writerow([f"C{corridor}", f"N{start}", f"N{end}", round(centrality[corridor], 6), inlet_outlet_share[corridor], successes, trials])

    c6, n6 = outcomes[6]
    c7, n7 = outcomes[7]
    p_value = fisher_exact([[c6, n6 - c6], [c7, n7 - c7]], alternative="two-sided").pvalue
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 3.7), constrained_layout=True)
    for x, corridor in enumerate((6, 7)):
        successes, trials = outcomes[corridor]
        if trials:
            ci = binomtest(successes, trials).proportion_ci(method="exact")
            rate = successes / trials
            ax1.bar(x, rate, color=("#d9792f" if corridor == 6 else "#5287b7"), width=0.55)
            ax1.errorbar(x, rate, yerr=[[rate - ci.low], [ci.high - rate]], fmt="none", color="black", capsize=5)
            ax1.text(x, rate + 0.04, f"{successes}/{trials}", ha="center", va="bottom", fontsize=12, weight="bold")
    ax1.set_xticks([0, 1], ["C6", "C7"])
    ax1.set_ylim(0, 1.16)
    ax1.set_ylabel("Visible retained group / settled trials")
    ax1.set_title("Observed retention (exact 95% intervals)")
    ax2.bar([0, 1], [centrality[6], centrality[7]], color=["#d9792f", "#5287b7"], width=0.55)
    ax2.set_xticks([0, 1], ["C6", "C7"])
    ax2.set_ylim(0, 0.25)
    ax2.set_ylabel("Unweighted edge betweenness")
    ax2.set_title("Same topology score")
    for x, corridor in enumerate((6, 7)):
        ax2.text(x, centrality[corridor] + 0.006, f"{centrality[corridor]:.3f}", ha="center")
    fig.suptitle("C6 and C7: exploratory topology versus retention", weight="bold")
    fig.savefig(HERE / "10_c6_c7_topology_vs_clog.png", dpi=180)
    plt.close(fig)

    report = f"""# C6 versus C7: exploratory topology and retention comparison

From the printed chassis edges in `magneto_grid_v2.scad`, C6 connects N6–N8 and C7 connects N0–N1. Under an unweighted, undirected graph with all node pairs equally weighted and tied shortest paths split equally, both have **edge betweenness {centrality[6]:.6f}**. Each lies on **{inlet_outlet_share[6]:.0%} of the {len(inlet_outlet_paths)} shortest N0-to-N8 paths**.

The last-frame visual audit finds a retained group in **{c6}/{n6} settled C6 trials** and **{c7}/{n7} settled C7 trials**. The two-sided Fisher exact p-value is **{p_value:.3f}**. This post hoc comparison with small samples does not establish a reliable corridor difference; the exact 95% intervals are wide. Trials with incomplete endings are excluded. The outcome is visible retention, not a measured flow rate or exact retained count.

**Finding to test:** two corridors with equal simple topological betweenness may differ in clog susceptibility. Possible reasons include directed gravity flow, upstream traffic, junction geometry, core-to-bead gap, magnetic field at the contact point, and ordinary trial variability. The original [Motter–Lai overload model](https://arxiv.org/pdf/cond-mat/0301086) uses shortest-path *node* load and node capacity; this edge calculation is a simplified topology benchmark, not a direct validation or rejection of that model.

The user reports a 40 mT field. The saved project contains no field calibration table for C6 and C7, so use that value as a nominal setting until the field at each patch is documented. A controlled follow-up should alternate/randomize C6 and C7 trials, use the same coil and batch, measure the local field and gap, and score settled outcomes from blinded end frames.
"""
    (HERE / "topology_clog_comparison.md").write_text(report, encoding="utf-8")
    print(f"C6 {c6}/{n6}; C7 {c7}/{n7}; both betweenness {centrality[6]:.6f}; p={p_value:.6f}")


if __name__ == "__main__":
    main()
