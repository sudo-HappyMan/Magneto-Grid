# The Backfill Correction — Revised Redistribution Mechanism

### What was wrong, what replaces it, and what it costs

**Companion note to MAGNETO-GRID v2 Research Proposal**
28 August 2026

---

## 1. The Error

The proposal states, in §5.4 and again in §3.3 and §19, that clogging a corridor "necessarily reroutes its flux onto parallel paths." Read literally, that describes the beads in the clogged corridor moving somewhere else. They do not. They are downhill of an arch on an inclined plane, and there is no force available to move them back up to the junction.

The physical conclusion — that flux appears on the parallel path — is correct. The stated mechanism was wrong, and being wrong about the mechanism turns out to matter, because the correct mechanism has a time constant, a storage term, and a directionality that the proposal does not account for anywhere.

This note supplies the correction and works through everything downstream of it. Some of what follows strengthens the project. Some of it constrains the design in ways that require real rework before the topology inserts are cut. Both are laid out.

---

## 2. The Corrected Mechanism: Queue Backfill

Rerouting acts on the **incoming supply at the junction**, not on the inventory already committed downhill of the arch.

```
  t = 0                    t = t₁                    t = t₁ + τ_fill
  steady flow              arch forms                junction choked

     ↓ Φ_in                   ↓ Φ_in                    ↓ Φ_in
     ●  junction              ●                         ●
    ╱ ╲                      ╱ ╲                       ╱ ╲
   A   B                    A   B                     A   B
   ↓   ↓                    ↓   ↓                   ███│   ↓
  Φ/2 Φ/2                 queue │ Φ/2               FULL│  Φ_in
                          grows │                       │
                       ▓▓ arch  │                    ▓▓ │
                          ↓     ↓                    (no flow)
```

Sequence:

1. An arch forms in corridor A at distance $x$ from the junction mouth.
2. Beads still arriving behind it decelerate and pack against the arch. The queue front propagates **upward**, toward the junction — this is a compaction wave moving against the flow direction, not particle transport against gravity. Individual beads only ever move downhill or stop.
3. When the queue reaches the junction mouth, corridor A can accept no further beads.
4. The junction now delivers its entire incoming flux to B. $\Phi_B: \Phi_{in}/2 \rightarrow \Phi_{in}$.

Conservation is preserved and rerouting is real. The correction is that it is **delayed, and mediated by a filling process with its own dynamics**.

### 2.1 Backfill latency — derivation

Linear bead density in a monolayer corridor. With $W = 5.5$ mm, $H = 2.0$ mm, $d = 1.588$ mm and 2D packing fraction $\phi_{2D} \approx 0.80$:

$$n_{\text{lin}} = \frac{W \phi_{2D}}{\tfrac{\pi}{4}d^2} = \frac{5.5 \times 0.80}{1.980} \approx 2.2\ \text{beads mm}^{-1}$$

A full 25 mm corridor holds $N_{\max} \approx 55$ beads.

Beads required to backfill from arch position $x$ to the junction: $n_{\text{lin}} \cdot x$. Therefore

$$\boxed{\ \tau_{\text{fill}} = \frac{n_{\text{lin}}\, x}{\Phi_A}\ }$$

where $\Phi_A$ is the flux entering A at the moment of arching.

| Arch position $x$ | Beads to fill | $\tau_{\text{fill}}$ at $\Phi = 100\,\mathrm{s^{-1}}$ | at $\Phi = 30\,\mathrm{s^{-1}}$ |
|---|---|---|---|
| 2 mm (at mouth) | 4 | 0.04 s | 0.15 s |
| 12.5 mm (mid) | 28 | 0.28 s | 0.92 s |
| 25 mm (far end) | 55 | 0.55 s | 1.8 s |

**Operating range: $\tau_{\text{fill}} \approx 0.04$–2 s**, spanning roughly a factor of 13 depending on where the arch happens to nucleate.

### 2.2 This is a falsifiable prediction, and a good one

$\tau_{\text{fill}}$ should scale linearly with $x/\Phi_A$ with slope $n_{\text{lin}} \approx 2.2\ \mathrm{mm^{-1}}$ — a number computed from geometry alone, with no free parameters. Both $x$ (optically, from the frame where the arch appears) and $\tau_{\text{fill}}$ (from the flux step on the sibling corridor) are directly measurable.

Plotting measured $\tau_{\text{fill}}$ against $x/\Phi_A$ and recovering a slope of 2.2 would be a strong, parameter-free confirmation that the queueing picture is correct. It belongs in the Track A programme as a primary calibration result, and it is a better figure than anything currently in §9.

---

## 3. Three Consequences the Proposal Does Not Account For

### 3.1 The network has storage; none of the benchmark models do

Beads held behind arches are removed from circulation. Total beads are conserved; **circulating** flux is not. With 30 corridors at $N_{\max} = 55$, the network can sequester up to **1650 beads** — a large fraction of any reasonable working population.

Conservation at a node must therefore be written with a storage term:

$$\sum_{e \in \text{in}(v)} \Phi_e = \sum_{e \in \text{out}(v)} \Phi_e + \frac{dS_v}{dt}$$

Models 2 (Motter–Lai) and 3 (DC load flow) have no storage term at all — they redistribute instantaneously and conserve flow exactly. Model 1 as written in the proposal also omits it.

**This is the most consequential item in this note.** It means the physical system differs structurally from all three abstractions, in a way that is measurable rather than incidental. See §5.1.

### 3.2 The drive is directional, which constrains topology

On an inclined plane, the in-plane gravitational drive on a corridor scales with $\cos\alpha_e$, where $\alpha_e$ is the angle between the corridor axis and the downhill direction. A corridor perpendicular to downhill has **zero drive and will not flow**.

The proposal specifies T1 as a 4×4 square grid. Half its edges are perpendicular to downhill and would carry no flux at all. **As specified, T1 does not work.**

**Required fix: rotate all lattices 45°.** A square grid rotated into a diamond orientation puts every edge at $\alpha = \pm45°$ to downhill, giving uniform drive $\cos 45° = 0.71$ across every corridor. All three topology inserts must be redesigned as directed, downhill-oriented lattices with matched $|\alpha_e|$.

Constraint to add to §5.7: **$|\alpha_e| = 45° \pm 5°$ for every corridor in every insert.** Any layout that cannot satisfy this while preserving matched $|V|, |E|$ is not usable.

Secondary constraint: junctions must drain rather than store. For a packed group of steel spheres the angle of repose is ~25–30°, so the run inclination must satisfy $\theta \gtrsim 35°$. **This narrows the working tilt range from the proposed 20°–60° to roughly 35°–60°.**

### 3.3 Cascades can propagate upstream

If a queue backfills past the junction mouth and the junction itself fills, the blockage propagates into the **upstream** corridor feeding that junction. Cascade fronts therefore travel both downstream (via starvation) and upstream (via backpressure).

The proposal treats cascade as unidirectional. It is not. This needs to be in the model, in the analysis, and in the interview answers.

---

## 4. Required Changes to the Proposal

| Section | Change |
|---|---|
| **§3.3, §5.4, §19** | Replace "reroutes its flux" language with the queue-backfill mechanism. State $\tau_{\text{fill}}$ explicitly. |
| **§4, H2** | Revise to: $\Delta\Phi_j > 0$ **after a delay $\tau_{\text{fill}}$**, with $\tau_{\text{fill}} = n_{\text{lin}}x/\Phi$ as a parameter-free sub-prediction. |
| **§4, H4** | **Split into H4a (failure *ordering*) and H4b (failure *timing*)** — see §5.2 below. |
| **§5.2** | Junction chamber reduced from 22 mm (4$W$) to ≈ 14 mm (2.5$W$). Add a dividing lip between branch mouths. Junctions must drain, not store. |
| **§5.4** | Tilt range narrowed to 35°–60°. Metering wheel must run **continuously at constant rate during the trial**, not merely at reset — otherwise a draining hopper makes $\Phi_{in}$ non-stationary and every latency measurement is confounded. |
| **§5.7** | All three inserts redesigned as 45°-rotated directed lattices with $|\alpha_e| = 45° \pm 5°$. |
| **§6.3** | Add queue length $n_e(t)$ as the primary load variable. Add storage $S(t)$. Add throughput ratio $T(t)$ (§5.3). |
| **§7, Model 1** | Rewrite as a **finite-buffer queueing network**: each edge carries state $(\text{state}_e,\ n_e)$, blocks upstream at $n_e = N_{\max}$, and propagates backpressure. |
| **§9** | New criteria: junction does not occlude the alternate branch under full backfill; measured $\tau_{\text{fill}}$ slope $= 2.2 \pm 0.3\ \mathrm{mm^{-1}}$; $\Phi_{in}$ stationarity CV < 5% over 60 s. |
| **§10** | Add the upstream-propagation control (§5.5). |
| **§11.3** | Cox model requires **time-varying covariates** ($n_e(t)$, $\Phi_e(t)$), not fixed ones. PH assumption is now more likely to fail — see §6.4. |

---

## 5. Positive Outcomes

### 5.1 The storage gap is better novelty than the original H4

The original H4 asked which of three abstractions the physics obeys. The corrected picture suggests a more interesting answer: **possibly none of them, for a specific and identifiable reason.**

Motter–Lai and DC load flow both assume instantaneous, lossless redistribution. The physical system redistributes with latency $\tau_{\text{fill}}$ and sequesters mass in buffers. If the data show systematic timing deviations that a finite-buffer model captures and the standard models do not, the finding is:

> Standard cascade abstractions omit a storage term that a real conserved-flux network possesses, and this omission produces measurable errors in predicted cascade timing.

That is a sharper, more defensible, and more original claim than "flow conservation fits better than betweenness." It also generalises more credibly — buffering exists in real transport and supply networks too, and is routinely omitted from cascade models for tractability.

### 5.2 H4 splits into two independent results

Ordering and timing can now be tested separately:

- **H4a — ordering.** Does the model predict *which* edges fail and in what sequence? Measured by Kendall's $\tau_b$ and normalised tau distance.
- **H4b — timing.** Does it predict *when*? Measured by inter-event interval distributions and total time to collapse.

A plausible and genuinely interesting outcome is that Motter–Lai gets ordering approximately right while getting timing badly wrong, because ordering is topological and timing is buffer-limited. That is two publishable statements from one dataset instead of one, and it insulates the project against the boring outcome where all three models fit comparably on a single combined metric.

### 5.3 A continuous order parameter replaces a binary one

Because storage drains circulating flux, systemic collapse may arrive gradually rather than as a sharp disconnection event. This argues for replacing the binary collapse criterion with

$$T(t) = \frac{\Phi_{\text{out}}(t)}{\Phi_{\text{in}}}$$

the **throughput ratio**, running continuously from 1 to 0. This is strictly better than a threshold-crossing definition: it is a direct measure of functional loss, it has no arbitrary cutoff, and it gives the mixed-effects models a continuous response variable rather than a censored binary one — which recovers statistical power.

### 5.4 The time-of-flight argument gets stronger

$\tau_{\text{fill}} \approx 0.04$–2 s is now a *derived* quantity with a mechanism behind it, rather than an assumed cascade speed. Against 0.11 ms acoustic transit across the board, the separation is **three to four orders of magnitude, with a first-principles explanation for the slow number.** In cross-examination, "my cascade front is slow because it is rate-limited by filling a corridor at 2.2 beads per millimetre" is a far better answer than "empirically it seemed slow."

### 5.5 Upstream propagation is a control no artefact can mimic

Backpressure propagates upstream on the $\tau_{\text{fill}}$ timescale. Acoustic coupling is fast, symmetric, and geometry-dependent; it has no mechanism for producing a slow, directional, flux-dependent upstream front.

**New control (add to §10):** measure propagation delay separately for downstream (starvation) and upstream (backpressure) neighbours, and verify that upstream delay scales with $n_{\text{lin}}x/\Phi$ while acoustic prediction has no such dependence. Asymmetric, flux-scaled propagation is essentially impossible to produce by chassis coupling.

### 5.6 New observables, already instrumented

Queue length $n_e(t)$ and arch position $x$ are both directly visible to the existing camera, and $n_e$ is arguably a *better* load variable than flux for the Cox model — it is the actual physical accumulation, measured rather than inferred. No new hardware is required to capture either.

---

## 6. Negative Outcomes and New Risks

Presented without softening, because these are the ones that can cost you the project.

### 6.1 Junction occlusion can invert the predicted effect

If a backfilling corridor spills into the junction and obstructs the mouth of the alternate branch, a clog in A **starves** B rather than boosting it. This is the exact opposite of H2, and it would look superficially like a cascade while being a pure geometry artefact.

The 22 mm junction I originally specified makes this *more* likely, not less, because it is large enough to act as a reservoir. **This is the single most dangerous item in this note** and it must be tested explicitly on the Y-junction rig in Track A week 2, before any topology insert is cut. If junction geometry cannot be made to reliably avoid occlusion, the network architecture needs rethinking, not tuning.

### 6.2 Latency jitter adds variance to every timing measurement

Arch position is stochastic, so $\tau_{\text{fill}}$ varies by up to a factor of 13 trial to trial. Every timing-based measurement — inter-event intervals, time to collapse, H4b — inherits this spread. This directly reduces statistical power for H3, and the required $n$ per cell may exceed the 35 currently budgeted.

Partial mitigation: since $x$ is optically measurable, include it as a covariate rather than leaving it as unmodelled noise. That converts a variance problem into a covariate adjustment, but only if arch position is reliably detectable in every event — which is itself an assumption to test.

### 6.3 The bead budget constrains the experiment

Up to 1650 beads can be sequestered. The working population must substantially exceed this or the source runs dry before the network disconnects, and the trial ends by exhaustion rather than by cascade. Requires ≥ 3000 beads in circulation and continuous constant-rate metering. Budget the extra beads (trivial cost) and verify $\Phi_{in}$ stationarity as an acceptance criterion.

### 6.4 The Cox proportional-hazards assumption is now more fragile

Single-constriction clogging is memoryless, which is what justified the hazard-rate formalism. But at *network* level the system now carries state in the queue lengths $n_e(t)$, so an edge's hazard depends on accumulated history, not just instantaneous flux.

Consequences: covariates must be time-varying, and the proportional-hazards assumption may fail outright. Schoenfeld residual testing moves from a formality to a genuine gate. If PH fails, fall back to an accelerated failure time model or a discrete-time hazard model with lagged covariates — decide this in advance and pre-register the fallback, so it does not look like post-hoc test-shopping.

### 6.5 Topology design freedom is materially reduced

The $|\alpha_e| = 45°$ requirement, plus downhill-directedness, plus matched $|V|$ and $|E|$, plus draining junctions, is a demanding simultaneous constraint set. The T3 degree-8 hub in particular may not be realisable — eight corridors converging on one junction, all within 45° of downhill, all draining, without mutual occlusion, is geometrically tight and possibly impossible at this scale.

Be prepared to replace T3 with a lower-degree heterogeneous topology (maximum degree 5 or 6) and to state plainly that maximum degree was limited by drive-direction geometry. That is an honest constraint, and stating it is better than shipping an insert that does not flow.

### 6.6 The mechanism change invalidates part of the existing text

Sections 3.3, 5.2, 5.4, 5.7, 6.3, 7, 9, 10 and 11.3 all require revision, and hypothesis H2 and H4 need restatement. This is a substantial edit, not a patch — do it before the synopsis is written, not after.

---

## 7. Consequences for Track A

The Y-junction test in week 2 was scoped to demonstrate one thing (rerouting). It now tests **four**, and its priority rises accordingly:

1. **Does rerouting occur at all?** $\Delta\Phi_B > 0$ following a clog in A.
2. **Does junction geometry avoid occlusion?** — the go/no-go item. If A's backfill chokes B, the architecture is wrong and everything downstream changes.
3. **Does $\tau_{\text{fill}} = n_{\text{lin}}x/\Phi$ hold with slope 2.2?** Parameter-free validation of the mechanism.
4. **Does backpressure propagate upstream** on the predicted timescale?

Suggested revision to the Track A schedule: build the Y-junction rig with **two interchangeable junction geometries** (22 mm chamber vs 14 mm with dividing lip) so that item 2 is answered by direct comparison rather than by a single-condition guess. The extra cost is one laser-cut part.

If item 2 fails on both geometries, that is a genuine negative result about the architecture, discovered in September for the price of a week — which is exactly what Track A is for.

---

## 8. Summary

The mechanism as originally written was wrong; the conclusion it supported was right. The corrected queue-backfill picture is more specific, makes a parameter-free quantitative prediction, supplies two new observables at no hardware cost, strengthens the acoustic-confound defence, and points at a more original headline finding than the original H4.

It also introduces a design failure mode that can invert the primary result, narrows the usable tilt range, constrains topology design substantially enough that one of the three inserts may need redesigning, adds variance to every timing measurement, and puts the survival-analysis assumption at genuine risk.

On balance this is a better project than the one in the proposal — but only if the junction-occlusion test is run before anything is committed to fabrication. Everything else in this note is refinement. That one is a gate.
