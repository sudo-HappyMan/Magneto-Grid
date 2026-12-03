# MAGNETO-GRID v4 — Revision Pack

### Restructuring the project around a result worth repeating

**Date:** 16 September 2026
**Status:** Replaces §§1, 3.3, 4, 5, 7, 8.2, 12, 13, 14, 16, 17, 20, 22 of the v3 proposal. All other sections carry over unchanged.

---

## 0. What Changed, and Why

The v3 project was rigorous and would place. It could not win its category, for one structural reason: **its headline was a comparison.** "The buffered model predicts timing better than the unbuffered ones" is correct, honest, and unmemorable. Grand Award judges reward it; Best-of-Category judges need a sentence they would repeat to a colleague.

v4 makes three changes:

1. **Promotes the memorylessness test from a side-check to the primary physics question.** The whole hazard formalism rests on arch formation being memoryless. Under magnetically induced cohesion it may not be. Measuring where that assumption breaks is a clean, quantitative, self-contained soft-matter result that stands even if the cascade study underperforms.
2. **Adds a dimensionless collapse as the target output.** Not "which model is better" but "here is the parameter that tells you when storage can be ignored, and here is the curve."
3. **Corrects four overclaims** that would not survive cross-examination: the emergence claim, the "parameter-free" τ_fill claim, the novelty claim in §3.3, and the single-corridor capacity calibration.

| | v3 | v4 |
|---|---|---|
| Primary question | Which of three models fits? | When does the memoryless-hazard abstraction hold, and when does storage matter? |
| Headline output | Model ranking | A breakdown boundary and a collapse curve |
| Capacity calibration | 1 corridor | 12 corridors × 4 fields |
| τ_fill | "Strongest test, parameter-free" | Instrument validation; only failure is informative |
| Most likely outcome | "Timing was a bit off" | A measured value of λ_Bond at which memorylessness fails |

---

## 1. Revised Abstract

Models of cascading failure all assume a rule for how load redistributes when a component fails, and all of them assume the underlying failure process is memoryless. Neither assumption has been tested experimentally, because real networks cannot be failed repeatedly under controlled conditions.

This project builds a granular flow network in which both assumptions can be measured. Chrome steel spheres (d = 1.588 mm) flow under gravity through twelve corridors joining nine junctions on a 40° incline. Each corridor is an independent magnetic circuit whose applied field tunes its clogging capacity, making capacity a continuously variable, independently addressable parameter — which is what permits model discrimination.

Two measurements are primary. First, whether arch formation remains memoryless under field-induced cohesion: the distribution of particles passed before clogging is fitted to a discrete Weibull and tested for shape k = 1, per corridor, at four field levels. A departure from k = 1 locates the magnetic Bond number at which the standard hazard description of clogging fails.

Second, when network storage can be neglected. Corridors buffer beads behind arches; no standard cascade model has a storage term. Defining a dimensionless buffering parameter Π = N_max/(Φτ), the fractional timing error of unbuffered models is measured across topology, field, and corridor length, testing whether it collapses onto a single curve in Π.

Instrumentation is infrared through-beam particle counting with optical verification. Automated 25-second reset enables approximately 600 trials.

*(238 words)*

---

## 2. Revised Research Question (§4)

**Primary.** Under what conditions do the two core assumptions of network cascade models — memoryless component failure and negligible storage — hold in a physical conserved-flux network, and where do they break?

**Sub-questions.**
- (a) Does arch formation remain memoryless as field-induced cohesion increases, and if not, at what λ_Bond does it fail?
- (b) Does the timing error of storage-free models collapse onto a single curve in a dimensionless buffering parameter?
- (c) Does network topology modulate either effect?

**Why the restructure.** v3's primary question welded two separable questions together, and a judge would force a choice between them mid-interview. The new question is single, and topology becomes a manipulation serving it rather than a competing headline.

---

## 3. Corrected Claims

### 3.1 The emergence claim — narrow it

**v3 said:** "the redistribution rule is not assumed but emerges from mass conservation."

**Problem.** Conservation supplies one equation per node. It does not determine how flux splits between two *open* downstream edges. That split is constitutive — set by junction geometry, local packing, and incline — and the buffered model takes it from measurement.

**But the critique overstates slightly.** When one of two branches is blocked, conservation *does* force the outcome: all flux goes to the other. That case is not constitutive. The problem is confined to (i) the baseline split when both are open and (ii) junctions of degree three or more.

**Corrected wording:**

> "Redistribution following a blockage is forced by conservation at degree-2 junctions. The baseline flux split between open branches is a constitutive property of the junction, which we measure on the Y-junction in Track A, pre-register, and hold fixed. The project therefore measures its redistribution rule rather than imposing one, but does not claim to have eliminated it."

**Action:** measure the baseline split on the Y-junction, pre-register the value, freeze it. Improvising this answer at the table is the difference between a strong response and a visible retreat.

### 3.2 τ_fill — demote and reframe

**v3 said:** parameter-free prediction, strongest test, slope 2.2 mm⁻¹ from geometry alone.

**Problems, all valid.** $n_{\text{lin}} = W\phi_{2D}/(\pi d^2/4)$ uses $\phi_{2D} = 0.80$, an *assumed* packing fraction. §13 then measures $n_{\text{lin}}$ optically, making the test partly internal consistency. And fundamentally, $\tau_{\text{fill}} = $ queue length ÷ fill rate is bookkeeping: it must hold unless something else is going on.

**Corrected framing:**

> "τ_fill is an instrument-validation test, not a physical prediction. Given conservation it should hold identically; its value is that specific failure modes break it — junction occlusion, magnetic wall pinning, or partial arch collapse each produce a characteristic deviation. Passing it earns the right to interpret everything downstream. Failing it is the informative outcome."

**Delete** the phrase "computed from geometry alone" wherever it appears.

### 3.3 Novelty (§3.3) — make it defensible

**v3 said:** "No experiment connects these literatures."

**Problem.** There is active work on clogging in microfluidic channel networks, porous media, and multi-orifice silos. This claim will not survive an informed judge.

**Corrected wording:**

> "Clogging has been studied in single constrictions and, more recently, in fixed multi-channel geometries. What has not been available is a network in which each constriction's capacity is *independently and continuously addressable*, which is the precondition for discriminating between redistribution models rather than merely observing propagation. That capability is this project's contribution."

**Action:** complete and document the literature search before submission. State what you found, including near-misses. A student who says "here are the three closest papers and here is what mine does that they don't" scores higher than one who claims a vacuum.

---

## 4. New Primary Experiment: The Memorylessness Boundary

This is the most important addition in v4.

### 4.1 Why it is load-bearing, not optional

The hazard formalism $\lambda_e = \Phi_e/\langle s\rangle$ is valid **only if** arch formation is memoryless, i.e. $s$ (particles passed before a clog) is geometrically distributed. This is established for cohesionless flow (To et al.; Zuriguel et al.).

Under field-induced cohesion it may not hold. The field runs transverse across a channel 3.46 beads wide — the same direction an arch spans. At high field the mechanism plausibly shifts from stochastic geometric arching to **templated magnetic bridging**, which would be an aging process, not a memoryless one.

If memorylessness fails:
- $\langle s\rangle$ no longer defines a hazard rate
- the Cox covariate is misspecified
- H2–H4 inherit the error

**So this must be tested first, at all field levels, before any cascade data is interpreted.** v3 treated it as an assumption. v4 makes it a measurement.

### 4.2 Protocol

For each of 12 corridors × 4 field levels, collect ≥ 50 clog events, recording $s$ each time.

**Analysis:**

1. **Empirical hazard plot.** $h(n) = P(\text{clog at } n \mid \text{survived to } n)$ versus $n$. Flat = memoryless. Rising = aging (bridges building). **This is the poster figure** — it is immediately legible and a judge can read the result in three seconds.
2. **Formal test.** Fit a **discrete Weibull** distribution, which nests the geometric at shape $k = 1$. Test $H_0: k = 1$ by likelihood ratio, per corridor per field level, with BH correction.
3. **Locate the boundary.** Plot fitted $k$ against $\lambda_{\text{Bond}}$. If $k$ departs from 1 above some field, report that threshold with a confidence interval.

### 4.3 Why this is a better headline than v3's

| Outcome | Status |
|---|---|
| $k = 1$ throughout | The hazard formalism is *validated by measurement*, the magnetorheology objection dies at the table, and the cascade analysis proceeds on solid ground |
| $k > 1$ above some $\lambda_{\text{Bond}}$ | **"Field-induced cohesion breaks the memoryless statistics of granular arch formation above λ_Bond ≈ [value]"** — a clean, quantitative, self-contained soft-matter finding that does not depend on the cascade study working at all |

Both outcomes are publishable-shaped. That is what a primary result should look like.

### 4.4 Cost

12 × 4 × 50 = 2,400 clog events, automated. At roughly 10 s per clog-and-reset cycle for a single corridor this is ~7 hours unattended. **This is the highest-value use of the 25-second reset in the entire project** — and it simultaneously closes the per-edge capacity hole below.

---

## 5. Per-Edge Capacity Map (replaces §13 single-corridor calibration)

**The hole.** v3 calibrated $\langle s\rangle(B)$ on one corridor and applied it to twelve. At $R = 3.46$, $\langle s\rangle$ is steeply sensitive to $W$. The v3 tolerance target $\sigma(W)/W < 1.5\%$ corresponds to $\Delta R \approx 0.05$, plausibly a 10–20% swing in $\langle s\rangle$ — the same order as the magnetic tuning at low field. Edge-to-edge geometric heterogeneity is therefore confounded with topology, and treating it as a covariate does not eliminate it.

**The fix is free**, because §4.2 above already collects exactly this data. The memorylessness campaign *is* the per-edge capacity map.

**Deliverable:** a 12 × 4 matrix of $\langle s\rangle$ and fitted $k$, per corridor per field level, with confidence intervals. Also measure $W$ per corridor directly (microscope or calibrated photo) and regress $\langle s\rangle$ on $W$ to quantify the geometric sensitivity explicitly.

**Payoff:** topology effects become defensible rather than contestable, and you can answer "how do you know that's topology and not a slightly wider corridor?" with a number.

---

## 6. New Target Output: The Buffering Collapse

### 6.1 The parameter

Corridors buffer beads behind arches; no standard cascade model has a storage term. Define

$$\Pi = \frac{N_{\max}}{\Phi\,\tau}$$

where $N_{\max}$ is corridor buffer capacity (beads), $\Phi$ is flux (beads s⁻¹), and $\tau$ is the cascade timescale (s). $\Phi\tau$ is the number of beads passing during a cascade, so $\Pi$ is **buffer capacity relative to throughput over the event**.

Physical reading, which a judge will follow immediately:
- $\Pi \ll 1$ — buffers fill instantly; storage-free models should be accurate
- $\Pi \gg 1$ — buffers dominate; storage-free models should fail badly

### 6.2 The measurement

Plot fractional timing error of the unbuffered models (Motter–Lai, DC load flow) against $\Pi$, across every topology, field level, and corridor length. **If the conditions collapse onto one curve, you have not compared models — you have measured when storage can be ignored, as a number anyone modelling any conserved-flux network can apply.**

### 6.3 Achieving adequate Π range — the practical problem

$\Pi$ range from the v3 design alone is inadequate:

| Lever | Range | Notes |
|---|---|---|
| Field level (varies $\tau$ via capacity) | ~5× | Main lever |
| Inclination 35–55° (varies $\Phi$) | ~1.2× | $\Phi \propto \sqrt{g\sin\theta}$ — weak |
| **Combined** | **~6×** | **Sub-decade. Not enough for a convincing collapse.** |

**Recommended addition:** two extra inserts with corridor length $L = 15$ mm and $L = 40$ mm (same topology as T1, everything else identical). Since $N_{\max} \propto L$, this gives $N_{\max}$ from 33 to 88 beads — a further 2.7×.

$$\text{Combined range} \approx 16\times \quad (\text{just over one decade})$$

**Cost:** ~₹700 for two laser-cut inserts plus rail stock. Coils and yokes must be re-fitted for the new corridor lengths, adding perhaps 4 hours of build.

**Honest limitation to state:** one decade is enough for a collapse to be visible and testable, not enough to claim a scaling law. Say so before a judge does.

---

## 7. Revised Hypotheses (§5)

| | $H_0$ | $H_1$ | Test |
|---|---|---|---|
| **H1** Capacity control | $\langle s\rangle$ independent of $B$ | $\langle s\rangle$ decreases monotonically with $\lambda_{\text{Bond}}$ | Per-edge regression, 12 corridors |
| **H2 (primary)** Memorylessness | Discrete Weibull shape $k = 1$ at all field levels | $k \neq 1$ above some $\lambda_{\text{Bond}}$ | LRT per corridor-level, BH corrected |
| **H3 (primary)** Buffering collapse | Timing error uncorrelated with $\Pi$, or does not collapse | Timing error is a single monotone function of $\Pi$ | Collapse quality vs. per-condition fits |
| **H4** Topology | Throughput decay equal across matched topologies | Low-redundancy topologies collapse faster | Mixed-effects on $T(t)$ |
| **H5** Model discrimination | Buffered and unbuffered models score equally | Paired difference ≠ 0 | Paired bootstrap (see §8.2) |
| **H6** Propagation channel | Severed-corridor rate **equivalent** to zero-disturbance baseline | — | **TOST**, margin ±0.05 |
| **H7** Instrument validation | $\tau_{\text{fill}}$ deviates from $n_{\text{lin}}x/\Phi$ | — | Regression; gate, not a result |

**Note on H6.** v3's "we intend to fail to reject" is not a result — it is an underpowered test dressed as a control. A null claim requires a pre-specified equivalence margin and two one-sided tests. Pre-register the margin.

---

## 8. Revised Statistics (§14)

### 8.1 Corrected power

v3 claimed $n = 120$ per topology. That is correct for the *marginal* comparison only. With 3 topologies × 4 field levels = 12 cells, **interaction terms run on $n = 30$ per cell.** State both numbers. At $n = 30$, detectable effect at 80% power is $d \approx 0.74$ — adequate for a strong topology effect, underpowered for a subtle one. Say so.

### 8.2 Model comparison — supply the missing statistic

v3's "at least one significantly better by $\tau_b$ with bootstrap CIs" is three intervals side by side, not a model comparison.

**Correct approach.** For each trial $i$ and model $m$, compute a score $S_i^{(m)}$ — Kendall's $\tau_b$ of predicted versus observed failure order for ordering, and negative log-likelihood of observed inter-event times for timing. Then form **paired differences** $\Delta_i = S_i^{(\text{buffered})} - S_i^{(\text{Motter–Lai})}$ and test $H_0: E[\Delta] = 0$ by paired bootstrap and Wilcoxon signed-rank.

For three models: Friedman test across all three, then pairwise post-hoc with BH correction. For the timing comparison specifically, the **Diebold–Mariano** test is the standard forecast-comparison analogue and is worth naming.

### 8.3 Blocking against wear — design, don't covariate

v3 handled bead wear and humidity as drift covariates with baselines at start/middle/end. That detects drift but cannot separate it from experimental sequence.

**Fix: randomised complete block design.** Each block (one session) contains exactly one replicate of all 12 cells, randomised within block. Session enters as a random effect. Any monotone drift is then absorbed by the block term and is orthogonal to condition by construction. This costs nothing and removes a whole line of attack.

### 8.4 Carried forward unchanged

Cox PH with time-varying covariates and pre-registered fallback; BH correction across the pre-registered family; effect sizes and CIs throughout; no power-law or criticality claims.

---

## 9. Revised Experimental Programme (§12)

Four phases, in strict order. Each gates the next.

| Phase | Work | Duration | Gate |
|---|---|---|---|
| **0 — Discriminating power** | Simulate synthetic cascades from all three models using measured $\langle s\rangle(B)$ and $\Phi$; determine trials needed to separate them at $\lvert E\rvert = 12$. Compute edge connectivity, edge-disjoint source–sink path count, and algebraic connectivity for T1/T2/T3 to prove they differ. | 1 week, zero cost | If models are inseparable at $n = 360$, or if T1/T2/T3 are near-isomorphic, **change the design now** — add a topology, widen the field range, or alter the initiating-edge protocol |
| **1 — Capacity + memorylessness** | 12 corridors × 4 fields × ≥50 clogs. Produces the per-edge capacity map *and* the memorylessness boundary. | ~7 h automated | $k$ estimates with CIs; if $k \neq 1$ at high field, cap the cascade study's field range at the memoryless region and report the boundary as a primary result |
| **2 — Cascade study** | 3 topologies × 4 fields × 30 replicates, randomised complete block. | ~9 h | — |
| **3 — Π sweep** | Length-variant inserts × field × inclination, for the collapse. | ~4 h | — |

Plus ~120 control and ablation trials. **Total ≈ 600 trials, ~22 h of largely unattended operation.**

**Phase 0 is the highest-ROI item in the entire project.** It costs a week of compute and it converts "we compared three models" into "I established before running that 30 replicates per cell could resolve these, and here is the resolution limit of physical model discrimination at this network size." The second sentence survives caucusing.

---

## 10. Presentation Strategy (§22)

35 points. This section is now as important as the physics.

### 10.1 Title

Current title is accurate and tells a non-specialist nothing. Use a placeholder now and commit to a declarative title once data exists:

- **Placeholder:** *When Can a Cascade Model Ignore Storage? A Magnetically Tunable Granular Flow Network*
- **If H2 rejects:** *Field-Induced Cohesion Breaks the Memoryless Statistics of Granular Clogging*
- **If H3 collapses:** *A Dimensionless Criterion for Neglecting Storage in Cascade Models*

A title stating a finding beats one stating a topic.

### 10.2 The twenty-second problem

A judge sees steel balls rolling down a board and thinks "marble run." You have about twenty seconds to overwrite that.

> "Every model of blackouts, traffic jams, and supply-chain failures assumes a rule for where load goes when something breaks. Nobody has measured whether that rule is right, because you can't crash a power grid five hundred times. I built something I can crash five hundred times."

Then the hazard plot. Then the collapse.

### 10.3 Poster

Above the fold: the question, the empirical hazard plot (flat versus rising), and the collapse curve. Nothing else.

Below the fold and in the appendix binder: the ten controls, the uncertainty budget, the crosstalk matrix, the survival analysis. **They are why you win an argument, not how you start one.** Ten controls and an eight-row uncertainty table on 122 cm of board is wallpaper.

Keep the bill of materials off the poster except for one line: total cost. It reads as resourcefulness, not as an engineering project.

### 10.4 Drop the infrastructure framing as a *claim*

v3 §18 already concedes the mapping to power grids is by analogy of structure, not mechanism. Any judge who has worked on power systems will say so aloud, and you will spend interview minutes retreating from a claim the project never needed.

**Keep infrastructure as motivation for why the *modelling assumption* matters. Never as a claim about what your device represents.** The deflection:

> "I'm not extrapolating to a grid. I'm testing a modelling assumption. Storage either changes the predicted dynamics or it doesn't, and that's a question about the model, not the network size. At twelve edges, omitting it produces a timing error of [X]% at Π above [Y]. Anyone ignoring storage in a ten-thousand-edge network now has to explain why an effect measurable at twelve disappears at ten thousand."

Volunteer the finite-size caveat before the judge raises it. It scores better and it kills the follow-up.

### 10.5 Two practical traps

**Display and safety.** v3's demonstration plan depends on running live at the booth — stepper-driven rotation, an auger, a recirculating bead loop. ISEF display regulations restrict exposed moving parts and may restrict operating apparatus at the booth. **Verify the current Display and Safety rules early**, design the enclosure to satisfy them rather than retrofitting, and **build a high-quality video of a complete trial as the fallback.** Losing the live demo on judging day with no backup would cost most of the presentation advantage.

**Category reassignment.** The SRC assigns the category, not you. A board covered in coils, MOSFETs, and an Arduino has a real chance of landing in Engineering Technology or Materials, where the v3 §20 reasoning inverts and "what need does this solve?" becomes scoreable. Make the poster read as physics: dimensionless parameters and survival curves above the fold, hardware photos small and secondary.

---

## 11. Revised Expected Outcomes (§17)

| | Outcome | Assessment |
|---|---|---|
| **A** | $k = 1$ throughout; timing error collapses in $\Pi$ | **Best case.** Hazard formalism validated by measurement, plus a portable dimensionless criterion. This is the Best-of-Category scenario |
| **B** | $k > 1$ above a threshold $\lambda_{\text{Bond}}$ | **Also excellent.** A self-contained soft-matter finding that stands alone regardless of the cascade study |
| **C** | Collapse imperfect; models separable but $\Pi$ dependence noisy | Solid Grand Award result. Report the scatter honestly and the resolution limit from Phase 0 |
| **D** | Models indistinguishable at this network size | Phase 0 will have predicted this, which converts a disappointment into a measured statement about discrimination limits |
| **E** | H6 rejected (chassis propagation) | Invalidates the approach. Reported as such |

**Note that A and B are both strong, and they are mutually exclusive.** The project cannot produce a boring primary result. That is the point of the restructure.

---

## 12. Impact on Cost, Time, and Risk

**Cost:** +₹700 (two length-variant inserts). New total ≈ ₹13,700 all-in.

**Time:** +1 week (Phase 0 simulation, no hardware), +7 h automated running (Phase 1), +4 h (Phase 3), +4 h build for the extra inserts. Phase 0 runs in parallel with October fabrication.

**Risk changes:**
- Junction occlusion (v3 §16.1) — **unchanged, still the top gating risk**, still answered by the two-geometry Y-junction test in Track A
- Wall adhesion preventing reset (v3 §16.2) — unchanged
- **New:** if $k \neq 1$ at low field, the memoryless regime may be too narrow for a useful cascade study. Mitigation: Phase 1 runs before Phase 2 precisely so this is discovered in time to widen corridors or reduce field range
- **Reduced:** per-edge capacity heterogeneity, previously a live confound, is now measured out
- **Reduced:** the magnetorheology objection (v3 §16.4) is now answered with data rather than a caveat

---

## 13. Honest Ceiling Assessment

**What this restructure does.** It replaces a comparison with two candidate discoveries, closes the largest methodological hole at zero marginal cost, supplies the missing model-selection statistic, and fixes four overclaims that would not have survived cross-examination.

**What it does not do.** It does not guarantee a placement, and no design change can. The determinants that remain outside the document are whether the apparatus works, whether the data lands, and how the interview goes — the last of which is 35 points decided in about twelve minutes.

**Realistic position after these changes:** a genuine Grand Award contender with a real path to first or second, and — if outcome A or B lands cleanly and the collapse is convincing — a live but still minority chance at Best of Category. That is a substantial improvement on v3's ceiling, and it is as far as design alone can carry the project.

The remaining distance is execution and interview. Start rehearsing in January, not April.
