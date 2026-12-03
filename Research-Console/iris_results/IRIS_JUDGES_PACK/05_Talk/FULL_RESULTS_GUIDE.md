# Magneto-Grid · IRIS results pack

## Where to start

Open the app's Results tab for the visual overview. This folder contains every plotted result and the underlying source tables.
The 85 Y-junction trial rows were extracted from Appendix A of the proposal into `unit_cell_trials.json`.
`full_grid_trials.json` indexes all processed 12-corridor trial records, with paths to source MP4s and review videos.
`source_tables/` holds copies of the current and early CV result tables; `proposal_figures/` holds the original proposal visuals.
`visual_evidence/` holds the three Y-junction demonstration videos and nine supplied stills.
The three small Y-junction demonstration MP4s are copied here. Full-grid trial MP4s remain in the video library to avoid duplicating hundreds of megabytes.

## Main findings

- Y-junction: 85 trials. Baseline Branch A share 54.1% (95% CI 53.5–54.8%). Equality with 50% is rejected in a two-sided test.
- Queue storage: 1.090 balls/mm (95% CI 1.071–1.109); centred R² 0.974 across 60 gated trials at three positions.
- Full grid: 41 unique control-logged videos: 10 no-magnet and 31 magnet-on.
- End-frame visual audit: 10/10 no-magnet recordings clear; 14 of 26 magnet recordings with a settled ending show a visible multi-bead group; 5 magnet recordings have incomplete endings.
- Exploratory one-sided Fisher comparison of settled end frames: p=0.0025. Treating all 5 incomplete magnet endings as clear still gives p=0.0075; neither test establishes causation without matched randomized controls.
- C6 versus C7 visible retention: 5/5 versus 3/8 settled endings (exploratory two-sided Fisher p=0.075). Their simple unweighted edge betweenness is the same, but the observed corridor difference is not statistically established.
- Dense groups: 11 settled magnet recordings have at least 20 individually visible beads in the last frame (conservative visual lower bound, not exact retained count).
- Experimenter correction: all recorded 12-corridor trials used exactly 160 balls, 25° tilt, and 3 s feeding. Earlier logged values are preserved in pre_correction fields; historical video filenames are unchanged.
- C7 magnet target, control-logged videos only: 10 runs; 5 settled clear, 3 settled with a visible group, 2 incomplete endings.
- C9 traffic pattern: C9 had fewer recorded crossings than C1 and C7 in all 10 no-magnet trials (medians 14, 59, 68.5, respectively). The only C9 magnet-on trial cleared, with 16 C9 events, close to its no-magnet median. Lower local traffic is a plausible explanation; a clog threshold remains untested.

## Interpretation limits

- On 2026-11-22 the experimenter corrected all recorded 12-corridor trials to exactly 160 loaded balls, 25° tilt, and 3 s feeding. Original logged values are preserved in pre_correction fields; historical filenames retain their original text.
- C6 versus C7 retention was compared after observing the corridor results; the two-sided p-value is 0.075, and target-specific fields/gaps were not independently documented.
- Retained-circle candidates have not been validated against labeled dense-clog frames.
- The manual audit records a visible bead group in the last available frame; incomplete endings do not establish a settled final state.
- Current trials do not support a Weibull fit or a Motter–Lai versus DC versus buffered-model ranking.
- The proposal describes a 40° and 12-coil design; the built full-grid trials used 25° and one movable magnet.

## Full-grid visual audit

Manual inspection of the last available annotated network frame for each unique control-logged recording; this records visible multi-bead groups, not exact counts or magnetic causation.

See `end_frame_visual_audit.csv` for one row per unique control log, with source end-frame paths and correction notes.
The two documented CV classification errors are illustrated in `08_cv_audit_examples.png`.

- No magnet: 10 settled clear, 0 settled with a visible group, 0 incomplete endings
- Magnet C3: 2 settled clear, 3 settled with a visible group, 2 incomplete endings
- Magnet C6: 0 settled clear, 5 settled with a visible group, 0 incomplete endings
- Magnet C7: 5 settled clear, 3 settled with a visible group, 2 incomplete endings
- Magnet C8: 2 settled clear, 3 settled with a visible group, 1 incomplete endings
- Other magnet: 3 settled clear, 0 settled with a visible group, 0 incomplete endings

## Qualitative visual evidence

These clips and stills are qualitative demonstrations. Static photographs alone do not establish magnet state, cause, persistence time, trial ID, or exact bead counts. Exported video playback time is not necessarily experiment time.

- The Y-junction baseline clip shows both branches carrying beads and clearing; the Gate 3 clip shows a stored queue in one branch while the alternate branch continues carrying beads.
- The gate-open clip shows the stored Gate 3 queue draining after release. This makes temporary storage and recovery visible, while the 85 trial rows supply the quantitative comparison.
- The 12-corridor photographs show accumulation in an upper corridor, along side corridors, and at the outlet throat. These are different retention locations. Outlet-junction arches should be recorded separately from queues at a target magnet patch.

- **Baseline flow through both branches** (`visual_evidence/BaselineFlow.mp4`): Beads leave the hopper and travel through both open branches; the network clears by the end of the clip.
- **Gate 3 queue and diversion** (`visual_evidence/Gaate3Blocked2.mp4`): A queue remains in the gated branch while beads continue through the open branch. The clip visually demonstrates storage and diversion.
- **Gate 3 queue release** (`visual_evidence/Gate3BlockOpen.mp4`): The previously stored queue drains after the gate is opened.
- **Baseline split still** (`visual_evidence/BaselineFlowSplit.png`): Both branches carry visible beads during an open-network run.
- **Gate 3 blocked-flow still** (`visual_evidence/Gate3BlockedFlow.png`): A dense queue is visible on one branch while the other branch carries flow.
- **Upper-corridor accumulation · overview** (`visual_evidence/clog(2).jpeg`): A dense retained group is visible in an upper corridor of the 12-corridor chassis.
- **Upper-corridor accumulation · close-up** (`visual_evidence/clog1.jpeg`): Close view of the same type of dense multi-row accumulation near a junction.
- **Outlet-junction accumulation · close-up** (`visual_evidence/stable_arch.jpeg`): Beads form a V-shaped retained group immediately upstream of the outlet throat.
- **Outlet-junction accumulation · overview** (`visual_evidence/stable_arch1.jpeg`): A similar outlet-junction group is visible with the downstream return channel in view.
- **Side-corridor retained group** (`visual_evidence/stable_arch2.jpeg`): Beads remain along a side corridor and around a bend; this is a distinct retention location from the outlet throat.
- **Small junction accumulation** (`visual_evidence/stable_arch3.jpeg`): A small group of beads sits beside a central junction and corridor patch.
- **Side-corridor accumulation · overview** (`visual_evidence/stable_arch4.jpeg`): A wider view of a retained group along a side corridor.

## Five processed trial examples

- **No magnet: clear** (`processed_trial_clips/01_20261120_214125_b423.mp4`): The network clears without the electromagnet.
- **C9 magnet: clear** (`processed_trial_clips/02_20261121_010057_885c.mp4`): The magnet is on at C9, but no group remains at the settled ending.
- **C6 magnet: retained** (`processed_trial_clips/03_20261121_003644_0b0e.mp4`): A visible multi-bead group remains at the settled ending.
- **C8 magnet: retained** (`processed_trial_clips/04_20261120_231756_4f07.mp4`): A visible multi-bead group remains at the settled ending.
- **C7 magnet: clear** (`processed_trial_clips/05_20261120_230138_58de.mp4`): The magnet is on at C7, but the network clears.

## Hypotheses

See `results_summary.json` or the app Results tab for each null, alternative and status.

## Source provenance

Y-junction data: MAGNETO-GRID - Research Proposal.pdf, Appendix A, pages 19–21.
Full-grid data: `magneto_grid/cv/results/processed_trials/` and `iris_20261120/` trial records.
All timing statements assume the phone capture was 120 fps; the exported video playback rate can differ.


## Added C7 crossing comparison

Six experimenter-supplied C7 crossing tables were added, yielding 16 C7 magnet and 10 no-magnet trials for the C1/(C1+C7) comparison. The six runs have no linked videos, logs or end-frame labels, so they do not change the 41 control-logged trial total or any retained-group count.
Mean trial-level C1 share: 50.8% without magnet, 50.1% with C7 magnet. Difference -0.7 percentage points; exploratory two-sided permutation p=0.844; bootstrap 95% interval -7.6 to +6.0 points. This does not demonstrate C7 rerouting. Excluding the two previously logged C7 recordings with incomplete end frames leaves a C7 mean of 51.4%; the interpretation is unchanged.
See `c7_crossing_comparison_26_trials.csv` for each trial, `12_c7_crossing_comparison.png` for the chart, and `manual_c7_trials/trial_*/crossings.csv` for the six split source blocks. The unchanged source is `source_tables/manually_supervised_6_trials.csv`.
The supplied CSV alone cannot establish whether a clog formed, when it formed, exact retained count, or field strength. C1+C7 event totals are not consistently 160, so the plotted ratio describes recorded events rather than a verified whole-batch split.
