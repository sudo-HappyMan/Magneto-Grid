# C7 rerouting pilot from existing recordings

The project owner confirmed the corridor crossing events as accurate. One record per control log was selected from `full_grid_trials.json`, and outcomes use the manually audited end frame. C1 share is C1 crossings / (C1 + C7 crossings). Incomplete endings are preserved in the CSV but excluded from the chart comparison.

| Condition | Settled trials | Mean C1 share |
|---|---:|---:|
| No magnet | 10 | 50.8% |
| C7 magnet, clear ending | 5 | 51.7% |
| C7 magnet, retained group | 3 | 57.7% |

The retained-group mean exceeds the no-magnet mean by 6.9 percentage points. The three retained-group shares are 55.8%, 43.3%, 73.9%. An exploratory two-sided trial-level permutation test gives p = 0.287; this does **not** establish repeatable rerouting yet.

The C1+C7 file totals range from 26 to 152 although 160 beads were loaded. In 6 of 20 selected recordings, fewer than 80 crossings appear at these two lines. Accurate logged crossing events can still cover only part of a release. Before treating the shares as complete route fractions, determine whether the video window, line placement, or event definitions explain this coverage. Do not infer missing crossings as beads taking another path, since C1 and C7 are the two inlet branches.

The immediate next step is to reconcile crossing coverage with the 160-bead input, then collect more settled C7-retained trials under the same measured field and gate timing. Keep clear magnet runs as a separate condition.
