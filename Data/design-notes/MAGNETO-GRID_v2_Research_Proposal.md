# Clogging Cascades in a Magnetically Tunable Granular Flow Network

### Measuring the Load-Redistribution Rule in a Physical Cascade System

**Research Proposal — MAGNETO-GRID v2**
ISEF Category: Physics & Astronomy (Condensed Matter / Complex Systems) — science project
Prepared 28 August 2026

---

## 1. Abstract

*(250 words — ISEF limit)*

Cascading failure occurs when a local disruption forces load onto neighbouring components, which then fail in turn. Every computational model of this process imposes a load-redistribution rule by assumption — betweenness centrality in the Motter–Lai model, DC power flow in engineering models — and no experiment has established which rule real conserved-flux networks obey, because controlled repeated failure of an infrastructure network is impossible.

This project builds a physical network in which the redistribution rule is not assumed but emerges. Chrome steel spheres (d = 1.588 mm) flow under gravity through a quasi-two-dimensional lattice of 30 corridors joining 16 junctions. Each corridor is an independent magnetic circuit; a per-edge field of 2–25 mT tunes interparticle cohesion, and therefore that corridor's propensity to clog, through the magnetic Bond number λ ∝ B². Because bead flux is conserved at every junction, clogging one corridor necessarily reroutes its flux onto parallel paths, raising their clogging hazard. Cascades follow from mass conservation rather than from a programmed rule.

Each corridor's state is measured simultaneously by 1 kHz electrical conductance (50 mV excitation, below the oxide-breakdown threshold) and by 30 fps optical particle counting. An automated 25-second reset enables approximately 675 trials across three topologies matched in node and edge count.

The primary result will be a quantitative comparison of three cascade abstractions — flow conservation, Motter–Lai, and DC load flow — against the measured physical failure sequences, testing which imposed rule the physics actually obeys.

---

## 2. Research Question

**Primary question.**
In a driven granular flow network where each edge's clogging propensity is independently tunable by magnetic field, does network topology govern cascade size and time to collapse — and does the emergent load-redistribution rule follow flow conservation or betweenness centrality?

**Secondary question.**
Does the evolving multivariate physical state of the network contain information about impending systemic disconnection beyond that carried by the initiating disturbance alone?

The project makes no claim that the physical system computes faster or more accurately than digital simulation. It measures the opposite quantity: how well a digital abstraction reproduces a physical system whose redistribution rule was never programmed.

---

## 3. Background and Scientific Gap

### 3.1 Cascading failure models

Network cascade models share a common structure: assign each edge a load and a capacity, remove an edge, redistribute its load according to some rule, remove any edge now over capacity, repeat. The models differ almost entirely in the redistribution rule. Motter and Lai (2002) set load equal to betweenness centrality. Power-systems models such as the ORNL CASCADE model use DC load flow. Watts (2002) uses a fractional-threshold rule on neighbour states.

These rules produce qualitatively different predictions — about which edges are critical, about cascade size distributions, and about whether hubs are protective or dangerous. The choice between them is currently made on grounds of convenience or domain convention, not measurement.

### 3.2 Clogging in constrictions

Independently, the granular physics literature has characterised clogging in a single constriction in detail. For a bottleneck of width $W$ and particles of diameter $d$, the aperture ratio $R = W/d$ controls whether flow is permanent or intermittent. The number of particles $s$ that pass before an arch forms is approximately geometrically distributed, so clogging behaves as a memoryless process with a characteristic mean $\langle s \rangle(R)$ that diverges near $R \approx 5$ (To et al. 2001; Zuriguel et al. 2014).

Because the process is memoryless, an edge carrying flux $\Phi$ has a well-defined clogging hazard rate

$$\lambda = \frac{\Phi}{\langle s \rangle}$$

This is precisely the load-over-capacity structure that cascade models assume — but derived from contact mechanics rather than imposed.

### 3.3 The gap

No experiment connects these two literatures. Single-constriction clogging has never been studied in a *network* where the flux carried by each constriction is set by conservation at shared junctions. Consequently:

- there is no experimental measurement of how clogging events propagate through a conserved-flux network;
- there is no empirical basis for choosing among competing redistribution rules;
- the tunability that would make such an experiment possible — independent control of each constriction's capacity — has not previously been implemented.

This project supplies all three. The enabling technique is per-edge magnetic control of interparticle cohesion, which makes $\langle s \rangle$ — and therefore edge capacity — a continuously adjustable, independently addressable experimental variable.

### 3.4 What this project does not claim

It does not model any real infrastructure network. Thirty edges is small, the driving is gravitational rather than demand-driven, and the failure mode is geometric arching rather than thermal or electrical overload. The contribution is an experimental measurement of an abstraction's fidelity, at laboratory scale, under conditions where the ground truth is observable.

---

## 4. Hypotheses

All hypotheses are stated with explicit nulls and are frozen before data collection (§11.5).

**H1 — Controllability.**
$H_0$: mean particles-per-clog $\langle s \rangle$ is independent of applied field $B$.
$H_1$: $\langle s \rangle$ decreases monotonically with the magnetic Bond number $\lambda_{\mathrm{Bond}} \propto B^2$ over $B \in [2, 25]$ mT.

**H2 — Physical redistribution.**
$H_0$: when edge $e_i$ clogs, flux through parallel edges is unchanged, $\Delta\Phi_j = 0$.
$H_1$: $\Delta\Phi_j > 0$, with magnitude predicted by flux conservation at the shared junction.

**H3 — Topology dependence.**
$H_0$: expected cascade size $E[C]$ and time to systemic disconnection are equal across topologies matched in $|V|$ and $|E|$.
$H_1$: bottleneck and hub-dominated topologies produce larger $E[C]$ and shorter collapse times than the homogeneous topology under matched conditions.

**H4 — Rule identification (primary).**
$H_0$: flow-conservation, Motter–Lai, and DC load-flow models predict the physical edge-failure ranking equally well ($\tau_b$ statistically indistinguishable).
$H_1$: at least one abstraction predicts significantly better than the others.

**H5 — Early warning.**
$H_0$: ROC-AUC = 0.5 for predicting systemic disconnection at horizon $\tau$ = 2 s from the physical state vector.
$H_1$: AUC > 0.5, and significantly exceeds a disturbance-magnitude-only baseline (DeLong test).

**H6 — Propagation channel (null-by-design).**
$H_0$: with a corridor physically severed and the chassis geometrically unchanged, no secondary transitions occur beyond the baseline rate.
This hypothesis is one we expect and intend to *fail to reject*. Rejecting it would indicate chassis-mediated propagation and would invalidate H2–H5.

---

## 5. Apparatus

### 5.1 Granular medium

**Primary medium.** AISI 52100 chrome steel bearing balls, $d = 1.588$ mm (1/16″), grade G100 (sphericity ±2.5 µm), $\rho = 7810\ \mathrm{kg\,m^{-3}}$, $E = 210$ GPa. Chosen because a single population is simultaneously conductive (enabling electrical readout), soft-ferromagnetic (enabling magnetic cohesion control), and available in high monodispersity at low cost.

**Matched control medium.** AISI 316 stainless balls, identical diameter and grade, $\rho = 7980\ \mathrm{kg\,m^{-3}}$ (2% difference). Mechanically and electrically comparable but paramagnetic. This is a stricter null than simply setting $B = 0$, because it removes magnetic response including remanence while holding geometry and mass constant.

**Remanence management.** Through-hardened 52100 retains measurable remanent magnetisation after field application, which would introduce history dependence between trials. Every reset includes an AC degauss ramp: 50 Hz coil drive with amplitude decaying exponentially to zero over 3 s. Residual chain formation is verified optically at zero commanded field.

**Electrostatic control.** Steel on acrylic charges triboelectrically at a magnitude comparable to gravity at this particle scale. Relative humidity is held at 40–60% and logged continuously (DHT22); acrylic surfaces are treated with antistatic spray; the medium is grounded through the low-side measurement electrode. Humidity is recorded with every trial and included as a covariate.

**Pre-characterisation.** Before use: diameter distribution (100-ball micrometer sample), mass distribution, bulk conductivity, magnetisation curve, and batch identifier. Batches are not mixed.

### 5.2 Corridor geometry

Dimensions are derived from the clogging physics rather than chosen by convenience.

| Parameter | Value | Basis |
|---|---|---|
| Particle diameter $d$ | 1.588 mm | Commercial monodisperse stock |
| Corridor width $W$ | 5.50 mm | $R = W/d = 3.46$; places $\langle s \rangle$ in the finite, tunable regime between free flow ($R \gtrsim 5$) and certain clogging ($R \lesssim 2.5$) |
| Corridor depth $H$ | 2.00 mm | $H/d = 1.26$; quasi-2D — particles pass singly but cannot stack or tilt out of plane |
| Corridor length $L$ | 25 mm | ≈ 16$d$; long enough for a load-bearing chain, short enough for a low-reluctance magnetic gap |
| Junction chamber diameter | 22 mm | $4W$; permits rerouting without acting as a reservoir |

**Construction.** The critical dimension $W$ is defined by **spacer thickness, not laser kerf**. Laser-cut acrylic has taper and a heat-affected zone giving ±0.15 mm (±2.7% of $W$), which would make edges systematically unequal and confound topology with geometry. Instead, precision-ground steel rail stock (±0.02 mm) is bonded to a 6 mm cast acrylic base against an alignment jig; the rails form both the corridor walls and the magnetic pole faces (§5.3). A 3 mm clear acrylic lid is secured with **nylon and brass hardware only** — ferrous fasteners would distort the field map.

```
CROSS-SECTION THROUGH ONE CORRIDOR (not to scale)

  ┌──────────────────────────────────────────┐   3 mm clear lid
  │                                          │
  │  ▓▓▓▓        ○ ○ ○ ○ ○ ○ ○        ▓▓▓▓  │   2.0 mm channel
  │  ▓▓▓▓   ←──── 5.50 mm ────→       ▓▓▓▓  │
  └──────────────────────────────────────────┘   6 mm base
     ▲                                   ▲
   rail A (Kapton-faced)          rail B (Kapton-faced)
   = pole piece                   = pole piece
```

Rails are faced with 25 µm Kapton tape to prevent them shorting the electrical measurement. This adds 50 µm to a 5500 µm magnetic gap — negligible magnetically, decisive electrically.

### 5.3 Magnetic subsystem

**Design principle.** Spatial field homogeneity across the board is *not* required. What is required is **edge-to-edge field equality**: every corridor must experience the same local field when commanded to. This is a much weaker requirement and permits a far more efficient architecture.

**Per-edge closed magnetic circuit.** Each corridor's two flanking rails are joined beneath the baseplate by a mild-steel yoke carrying the drive coil. Flux path: coil → yoke → rail A → across the 5.5 mm gap through the bead bed → rail B → yoke. The circuit is short and closed, so the field is confined to the corridor and neighbouring corridors are electrically and magnetically separate circuits.

```
MAGNETIC CIRCUIT, END VIEW

        ▓▓▓ rail A ▓▓▓
             ║  gap = 5.50 mm, beads in gap
        ▓▓▓ rail B ▓▓▓
             ║
        ╔════╩════╗
        ║  YOKE   ║ ← 200-turn coil, 0.3 mm enamelled Cu
        ╚═════════╝
```

**Coil specification.** With a high-permeability path, reluctance is gap-dominated: $B \approx \mu_0 N I / g$. For $B = 15$ mT at $g = 5.5$ mm, $NI = 66$ A-turns.

| Quantity | Value |
|---|---|
| Turns $N$ | 200 |
| Wire | 0.3 mm enamelled copper |
| Coil resistance | ≈ 2.4 Ω |
| Drive current for 15 mT | 0.33 A |
| Power per edge | 0.26 W |
| **All 30 edges energised** | **7.8 W** |

For comparison, a Helmholtz pair producing 10 mT over a 300 mm board requires ≈ 2200 A-turns and dissipates 200–300 W. The per-edge architecture is roughly 40× more efficient and provides the locality the experiment requires.

**Operating window.** For a soft-magnetic sphere with $\mu_r \gg 1$, induced moment $m \approx 3VH$ with $V = \tfrac{\pi}{6}d^3 = 2.1\times10^{-9}\ \mathrm{m^3}$. The contact-separation dipole force is $F_{\mathrm{dip}} = 3\mu_0 m^2 / 2\pi d^4$. Defining the magnetic Bond number $\lambda_{\mathrm{Bond}} = F_{\mathrm{dip}} / m_{\mathrm{ball}}g$ with ball weight $1.64\times10^{-4}$ N:

| $B_0$ (mT) | $m$ (A·m²) | $F_{\mathrm{dip}}$ (N) | $\lambda_{\mathrm{Bond}}$ | Regime |
|---|---|---|---|---|
| 2 | $1.0\times10^{-5}$ | $9.4\times10^{-6}$ | 0.06 | free flow |
| 5 | $2.5\times10^{-5}$ | $5.9\times10^{-5}$ | 0.36 | cohesion onset |
| 10 | $5.0\times10^{-5}$ | $2.4\times10^{-4}$ | 1.4 | critical regime |
| 20 | $1.0\times10^{-4}$ | $9.4\times10^{-4}$ | 5.7 | strong clogging |
| 30 | $1.5\times10^{-4}$ | $2.1\times10^{-3}$ | 13 | permanent jam |

The demagnetising factor for a sphere is 1/3, so $M \approx 3H$ holds until $B_0 \approx 0.7$ T — 30× above the operating range. The system therefore remains firmly in the linear regime, and $\lambda_{\mathrm{Bond}} \propto B^2$ is a testable prediction, not an approximation.

**Crosstalk characterisation.** Edge independence will be measured, not asserted. A ratiometric Hall sensor (SS49E) on an X–Y jig maps the field at every corridor centre for unit current in every coil, yielding a $30 \times 30$ matrix $\mathbf{M}$ with $M_{ij}$ = field at corridor $j$ per unit current in coil $i$.

- If $\max_{i \neq j}|M_{ij}/M_{ii}| < 3\%$, edges are treated as independent and the matrix is reported.
- Otherwise, drive currents are pre-compensated by inversion: $\mathbf{i} = \mathbf{M}^{-1}\mathbf{b}_{\mathrm{target}}$, the technique used for MRI shim coils and magnetic tweezers.

**In-situ flux monitoring.** The beads have high permeability, so gap reluctance depends on bead occupancy — constant current does *not* guarantee constant $B$. One SS49E is embedded in each yoke and sampled at 100 Hz. This provides both a correction and an independent observable that responds to occupancy while being immune to the contact-resistance failure modes affecting the conductance channel.

**Current regulation.** Coils are driven at constant *current*, not constant PWM duty. Copper resistance rises ≈ 0.4%/°C; over a 12-hour unattended run, voltage-mode drive would produce a systematic field drift indistinguishable from a result. Current is sensed with a 1 Ω shunt and INA181 and regulated in firmware.

### 5.4 Drive and network flow

The board is mounted on a single stepper-driven rotation axis at adjustable inclination $\theta$ (20°–60°). A metered hopper feeds the source node; a reservoir collects at the sink. Beads flow under $g\sin\theta$.

**This is the central design feature.** Because bead flux is conserved at every junction, clogging one corridor *necessarily* reroutes its flux onto parallel paths, raising their hazard rate $\lambda_e = \Phi_e / \langle s \rangle$. Cascade propagation follows from mass conservation. No redistribution rule is programmed; the physics supplies one, and measuring which abstraction matches it is the object of the experiment.

**Perturbation is magnetic, not mechanical.** A cascade is initiated by pulsing coil $i$ to 30 mT ($\lambda_{\mathrm{Bond}} \approx 13$, near-certain arching). Magnetic actuation is non-contact: no transducer touches the chassis at the perturbation site, so there is no acoustic source and no structural wave to confound with genuine propagation. This eliminates the principal confound by construction rather than by statistical correction. Mechanical vibration is retained only as a global reset tool (§5.6).

### 5.5 Instrumentation

**Electrical excitation — 50 mV, and why.**
Granular contacts are not ohmic. Above roughly 0.3–0.4 V per contact, surface oxide films break down and microwelds form (the Branly coherer effect), producing irreversible conductance jumps that mimic structural transitions. Excitation is therefore held at **50 mV total across each corridor**. Even in the pathological case where the entire drop falls across a single contact, this is below breakdown — a bound that requires no assumption about how the drop distributes.

Consequences, with numbers:

| Check | Value | Comparison |
|---|---|---|
| Current | 0.3–30 µA | (16 contacts, 100 Ω–10 kΩ each) |
| Lorentz force $ILB$ | $1.5\times10^{-8}$ N | vs ball weight $1.64\times10^{-4}$ N → ratio $10^{-4}$, spread over 16 balls |
| Joule dissipation $V^2/R$ | ≤ 1.6 µW | Thermally negligible |

**Verification.** A ±50 mV I–V sweep on a static packing is run before and after every experimental block. Any hysteresis or departure from linearity ($R^2 < 0.999$) flags that block for exclusion.

**Signal chain — buffer first, then multiplex.** Multiplexing high-impedance sources directly would give $\tau \approx 2$ ms settling and cap the system near 15 Hz across 30 edges. Instead each corridor has a dedicated transimpedance amplifier converting to a low-impedance voltage before the mux:

```
[50 mV] → corridor → TIA (switchable Rf: 1k / 100k / 10M) → low-Z voltage
                                                                  │
   30 low-Z channels → 2× CD74HC4067 → Teensy 4.1 ADC → USB → PC archive
```

| Subsystem | Part | Rate |
|---|---|---|
| TIA | MCP6004 quad op-amp × 8, CD4066 autoranging | — |
| Conductance mux/ADC | 2× CD74HC4067 → Teensy 4.1 | **1 kHz per edge** (30 kSPS aggregate) |
| Yoke flux | 30× SS49E → 2× CD74HC4067 | 100 Hz per edge |
| Coil drive | 2× PCA9685 → IRLZ44N + 1N4148 | 12-bit PWM, current-regulated |
| Optical | 1080p webcam, diffused LED panel, fixed ROI per corridor | 30 fps |
| Chassis accelerometer | ADXL345 | 400 Hz |
| Environment | DHT22 | 1 Hz |

All channels are timestamped by the Teensy against a single clock; synchronisation error is measured and reported.

### 5.6 Automated reset

Manual reset caps the experiment near 160 trials. Automation is what makes the statistics viable (§11.2). The rotation axis already present for inclination control is reused:

| Step | Action | Time |
|---|---|---|
| 1 | Coils to zero; AC degauss ramp, 50 Hz decaying over 3 s | 3 s |
| 2 | Rotate to 200°; beads fall from sink through return duct into hopper | 4 s |
| 3 | Closed-loop tapping at $\Gamma = A\omega^2/g = 3.0$ (ADXL345 feedback), 40 taps — the standard granular compaction protocol for reproducible packing | 8 s |
| 4 | Rotate to $\theta_{\mathrm{run}}$; servo gate opens; rotary metering wheel admits exactly $N$ beads | 8 s |
| 5 | OpenCV verification: accept iff $|\phi_e - \phi_{\mathrm{target}}| < 0.01$ for all $e$ **and** $\mathbf{A}_{\mathrm{physical}} = \mathbf{A}_{\mathrm{target}}$; else repeat | 2 s |
| | **Total** | **25 s** |

**Reset noise floor.** Before the main experiment, 100 consecutive resets are run and $\sigma(\phi_e)$ and the Jensen–Shannon divergence between consecutive baseline blocks are reported. This quantity is the floor beneath every subsequent claim and is used explicitly in the analysis (§11.4).

### 5.7 Topology inserts

Three interchangeable corridor inserts, **matched in $|V| = 16$ and $|E| = 30$**, so that connectivity structure is the only variable. Unmatched edge counts would confound topology with network size and render H3 untestable.

| Insert | Structure | Expected character |
|---|---|---|
| **T1 Homogeneous** | 4×4 grid, degree 2–4 | Many parallel source–sink paths; high redundancy |
| **T2 Bottleneck** | Rewired so all source–sink paths cross two shared edges | Low redundancy; cascade expected to be abrupt |
| **T3 Heterogeneous** | Rewired to include one degree-8 hub | Tests whether hubs concentrate or distribute flux |

**T4 Dissociation insert** (control geometry, §10). Contains one pair of corridors that are Euclidean-adjacent (8 mm apart) but graph-distant (four hops), and one pair that is Euclidean-distant (200 mm) but graph-adjacent. Used to separate genuine graph-mediated propagation from any residual field or chassis coupling.

Held constant across inserts: chamber dimensions, particle batch and count, corridor cross-section, electrode geometry, illumination, camera position, coil hardware, inclination.

---

## 6. Definitions and Measurands

### 6.1 Edge state

Mean conductance alone cannot distinguish a clogged corridor from a flowing one — a loaded arch and a moving stream can carry similar average conductance. The discriminating statistic is conductance *activity*:

$$a_e(t) = \operatorname{std}_{[t-\Delta,\,t]} g_e, \qquad \Delta = 200\ \mathrm{ms}$$

$$\mathrm{state}_e(t) = \begin{cases}
\textbf{CLOGGED} & \bar g_e > g_{\mathrm{th}} \ \wedge\ a_e < a_{\mathrm{th}}\ \text{sustained} > 200\ \mathrm{ms}\\
\textbf{FLOWING} & a_e \geq a_{\mathrm{th}}\\
\textbf{STARVED} & \bar g_e \leq g_{\mathrm{th}} \ \wedge\ a_e < a_{\mathrm{th}}
\end{cases}$$

Thresholds $g_{\mathrm{th}}$ and $a_{\mathrm{th}}$ are fixed during calibration and frozen before hypothesis testing. The STARVED state is physically distinct and necessary: downstream corridors deprived of flux by an upstream clog must not be counted as failures.

The optical channel independently classifies the same three states from particle counting. Agreement between modalities is quantified by Cohen's $\kappa$ (target > 0.85) and reported as a primary reproducibility statistic.

### 6.2 Contact force estimate

Holm contact theory gives constriction resistance $R \propto a^{-1}$, and Hertzian mechanics gives contact radius $a \propto F^{1/3}$. Hence $R \propto F^{-1/3}$ and

$$\hat F_e \propto g_e^{\,3}$$

This exponent is verified directly by loading a single corridor with known masses and fitting $\log g$ against $\log F$; a measured slope of $1/3$ confirms that conductance reads contact force rather than merely contact count.

### 6.3 Load, capacity, hazard

$$L_e(t) = \Phi_e(t)\ \ (\text{bead flux, s}^{-1}), \qquad
c_e = \langle s\rangle\big(R,\ \lambda_{\mathrm{Bond}}(B_e)\big), \qquad
\lambda_e(t) = \frac{L_e(t)}{c_e}$$

$\langle s \rangle(B)$ is measured in single-corridor calibration and is the experimentally determined capacity function. Because the underlying clogging process is memoryless, $\lambda_e$ is a genuine hazard rate, which makes survival analysis (§11.3) the natural statistical model rather than an imported technique.

### 6.4 Network-level metrics

**Cascade size.** $C = N_{\mathrm{secondary\ clogs}} / N_{\mathrm{eligible\ edges}}$, with the initiating edge excluded from both.

**Failure sequence.** The ordered list $(e_{i_1}, e_{i_2}, \ldots)$ of clogging events, retained per trial for sequence comparison.

**Systemic collapse.** Requires both source–sink graph disconnection and global electrical continuity $C_I(t) = I(t)/I_0$ below $C_{\mathrm{crit}}$, each sustained for a predefined interval.

**Load concentration (participation ratio).**

$$PR(t) = \frac{\big(\sum_e \Phi_e\big)^2}{|E|\sum_e \Phi_e^2}$$

$PR \to 1$ indicates flux spread evenly across edges; $PR \to 1/|E|$ indicates funnelling through a single path. Falling $PR$ is the direct physical signature of an impending cascade and is more interpretable than any composite index.

**Spatial entropy and structural divergence.** Retained from the original formulation:

$$H_s(t) = -\frac{1}{\ln M}\sum_{k=1}^{M} p_k \ln p_k, \qquad
D_s(t) = \frac{\mathrm{JSD}(p_t \Vert p_0)}{\ln 2}$$

**Critical-slowing-down indicators.** On each $g_e$ in rolling 2 s windows: lag-1 autocorrelation $\rho_1$, variance $\sigma^2$, and spectral entropy $H_{\mathrm{spec}}$ of the normalised power spectral density. Composite:

$$\mathrm{EWI}(t) = z(\rho_1) + z(\sigma^2) - z(H_{\mathrm{spec}})$$

**Physical state vector.**

$$\mathbf{X}(t) = \big[\bar g_1 \ldots \bar g_E,\ a_1 \ldots a_E,\ \Phi_1 \ldots \Phi_E,\ PR,\ H_s,\ D_s,\ C_I\big]$$

Edge-resolved information is preserved rather than collapsed into a single hand-designed index, because the secondary question concerns whether the *distributed* state carries predictive information.

---

## 7. Digital Benchmark Models

Three abstractions are implemented independently against the identical graph, initiating edge, and measured parameters. Distinguishing among them is the primary result (H4).

**Model 1 — Flow conservation.** Solve for $\Phi_e$ by conservation at nodes given source rate and inclination; clog edge $e$ stochastically at rate $\lambda_e = \Phi_e/c_e$ using the *measured* $\langle s\rangle(B)$ curve; recompute flows; iterate to disconnection or steady state.

**Model 2 — Motter–Lai.** Load = edge betweenness centrality; capacity $c_e = (1+\alpha)L_e(0)$; remove overloaded edges; recompute; iterate.

**Model 3 — DC load flow.** Linear power-flow redistribution with proportional overload removal, in the style of the ORNL CASCADE model. Included because the readout is electrical and its omission would be an obvious gap.

Each model receives the same node count, edge list, topology, disturbance location, and experimentally calibrated edge parameters. Agreement is quantified by Kendall's $\tau_b$ on edge-vulnerability rankings, precision@$k$ on the top-$k$ most vulnerable edges, and normalised Kendall tau distance on failure sequences.

The purpose is explicitly *not* to force physical–digital agreement. The digital models are independent references whose relative fidelity is the measurement.

---

## 8. Experimental Design and Protocol

### 8.1 Main factorial

$$3\ \text{topologies} \times 5\ \text{field levels} \times 35\ \text{replicates} = 525\ \text{trials}$$

Field levels: $B \in \{2, 5, 10, 15, 20\}$ mT, fixed after calibration. Trial order fully randomised. Initiating edge randomised among a predefined eligible set within each topology. Plus ≈ 150 control and ablation trials (§10) → **≈ 675 trials**.

At 60 s run + 25 s reset = 85 s per trial, the main factorial requires ≈ 12.4 h and the full programme ≈ 16 h of unattended overnight operation across three weekends.

### 8.2 Per-trial sequence

1. Automated reset to accepted baseline $\mathcal{B}$ (§5.6); rejected resets logged, not silently discarded.
2. Topology validation: $\mathbf{A}_{\mathrm{physical}}$ measured electrically and optically; trial aborted on mismatch.
3. Baseline acquisition: 10 s of $g_e$, $\Phi_e$, yoke flux, humidity, chassis acceleration.
4. Field establishment at commanded $B$; 5 s settle; second baseline.
5. Steady-state flow established; $\Phi_e$ recorded for 10 s.
6. Magnetic perturbation pulse at the designated initiating edge (30 mT, 500 ms).
7. Continuous acquisition for 60 s or until systemic collapse.
8. Raw archive written with unique trial ID.

### 8.3 Blind validation

Trials are split **by whole trial**, never by frame. All thresholds, image-processing parameters, and model settings are frozen before the validation set is examined. Approximately 30% of trials, selected by pre-registered randomisation, are held out.

---

## 9. Calibration and Acceptance Criteria

No hypothesis is tested until the apparatus passes every criterion below. All are numerical and pre-specified.

| Criterion | Threshold |
|---|---|
| Corridor width uniformity | $\sigma(W)/W < 1\%$ across 30 edges |
| Magnetic crosstalk | $\max_{i\neq j}\lvert M_{ij}/M_{ii}\rvert < 3\%$, or matrix inversion applied |
| Field repeatability | $\sigma(B)/B < 2\%$ over 12 h at constant commanded current |
| I–V linearity | $R^2 > 0.999$, no hysteresis, ±50 mV |
| Baseline conductance repeatability | CV < 15% across 100 resets |
| Packing reproducibility | $\sigma(\phi_e) < 0.01$ |
| Reset cycle | < 30 s, ≥ 90% acceptance rate |
| Topology fidelity | $\mathbf{A}_{\mathrm{physical}} = \mathbf{A}_{\mathrm{target}}$ exactly; zero unintended shortcuts |
| Optical–electrical agreement | Cohen's $\kappa > 0.85$ |
| Contact-force calibration | $\log g$ vs $\log F$ slope $= 1/3 \pm 0.05$ |

Calibration curves established beforehand: $\langle s\rangle(B)$, $\lambda_{\mathrm{Bond}}(B)$, $\Phi(\theta)$, $g_e \leftrightarrow \Phi_e$ mapping, baseline variability $\sigma_e$, crosstalk matrix $\mathbf{M}$, reset acceptance probability.

---

## 10. Controls and Ablations

| # | Control | Threat addressed |
|---|---|---|
| 1 | **Severed edge** — corridor plugged, chassis geometrically identical | Acoustic / structural propagation (tests H6) |
| 2 | **Isochassis topology swap** — same physical geometry, different connectivity | Confound of graph with physical layout |
| 3 | **Graph vs Euclidean dissociation** (insert T4) | Magnetic crosstalk *and* chassis coupling simultaneously — both scale with Euclidean distance, genuine cascade with graph distance |
| 4 | **316 SS matched beads** | Separates magnetic cohesion from purely geometric clogging |
| 5 | **Bifilar thermal dummy coil** — counter-wound so $B \approx 0$ while $I^2R$ is identical | Joule heating and convection artefacts |
| 6 | **Linear surrogate** — granular medium replaced by fixed resistor network of matched conductance | Establishes the substrate transformation is nonlinear |
| 7 | **Shuffled edge labels** | Spurious global-signal artefacts; correlation with digital models must vanish |
| 8 | **Randomised drive** — same total magnetic energy applied at random edges | Establishes the actuation *pattern* matters, not merely its magnitude |
| 9 | **Temporal shuffle** of $\mathbf{X}(t)$ before prediction | Confirms prediction uses genuine dynamics |
| 10 | **Zero-disturbance** | Spontaneous drift and false-transition rate |
| 11 | **Reset fidelity** — 100 consecutive resets | Reproducibility noise floor for all claims |
| 12 | **Chassis accelerometer veto** | Any transition coincident with acceleration above a pre-registered threshold is flagged; exclusion count reported |

**Time-of-flight discrimination.** Longitudinal sound speed in acrylic is ≈ 2700 m s⁻¹, giving 0.11 ms across a 300 mm board. Cascade fronts propagate at the rate of successive clogging events, of order cm s⁻¹ — four to six orders of magnitude slower. At 1 kHz per-edge sampling, any correlated event arriving within 1 ms is structural by definition and is band-rejected without argument.

---

## 11. Statistical Analysis Plan

### 11.1 Experimental unit

The trial. Temporal frames within a trial are not independent replicates and are never treated as such.

### 11.2 Power

For a two-group comparison at $\alpha = 0.05$ and 80% power:

| Effect size $d$ | Required $n$ per group |
|---|---|
| 1.0 | 17 |
| 0.8 | 26 |
| 0.6 | 45 |
| 0.5 | 64 |

Granular systems typically show trial-to-trial CV of 20–40%, implying realistic $d \approx 0.5$–0.7 for topology effects. The design provides $n = 175$ per topology, which is adequate for $d \approx 0.35$ after Benjamini–Hochberg correction across the pre-registered family. The automated reset (§5.6) is what makes this sample size attainable.

### 11.3 Tests

| Question | Method |
|---|---|
| Cascade size vs topology × field | Linear mixed-effects: `size ~ topology*B + (1\|insert) + (1\|session)`, REML, Satterthwaite df |
| Time to clog, per edge | **Cox proportional hazards** with covariates (flux, betweenness, $B_e$, $\phi_e$, humidity) and trial-level frailty; PH assumption checked via Schoenfeld residuals |
| Avalanche size distribution | **MLE power-law fit (Clauset–Shalizi–Newman)**, KS statistic, bootstrap $p$, likelihood-ratio against lognormal and exponential. Log-log OLS is not used |
| Scaling exponent | Finite-size scaling collapse across $\lvert E\rvert = 12,\ 30,\ 48$; exponent extracted from the collapse, not from a single-size fit |
| Physical vs digital ranking (H4) | Kendall's $\tau_b$ with bootstrap CI; precision@$k$; pairwise model comparison |
| Failure sequence similarity | Normalised Kendall tau distance |
| Early warning (H5) | ROC-AUC per horizon $\tau \in \{0.5, 1, 2, 5\}$ s; nested model comparison by **DeLong's test** |
| Modality agreement | Cohen's $\kappa$ |
| Multiplicity | Benjamini–Hochberg FDR at $q = 0.05$ across the pre-registered family |

Effect sizes and confidence intervals accompany every significance test.

### 11.4 Distributional agreement, normalised

A raw Jensen–Shannon divergence between physical and simulated distributions is uninterpretable without a reference scale. The reference is the experiment's own reproducibility: physical trials are split into two independent halves and $\mathrm{JSD}_{\mathrm{phys,phys}}$ computed. This is the best agreement any model could achieve. The reported statistic is

$$\eta = \frac{\mathrm{JSD}_{\mathrm{phys,digital}}}{\mathrm{JSD}_{\mathrm{phys,phys}}}$$

$\eta \approx 1$ means the digital model agrees with the experiment as well as the experiment agrees with itself.

### 11.5 Pre-registration

Hypotheses, thresholds, exclusion criteria, the analysis-plan family, and the validation split are recorded in a dated, signed, photographed laboratory notebook entry before data collection begins. Excluded trials remain in the archive with an explicit exclusion reason.

---

## 12. Expected Outcomes

Four outcomes are scientifically informative; none is a failure of the project.

**Outcome A — Flow rule wins.** Physical failure sequences match the flow-conservation model significantly better than Motter–Lai or DC load flow. This would provide the first experimental evidence that conserved-flux cascade systems are poorly described by betweenness-based abstractions, with direct implications for how such models are selected.

**Outcome B — Betweenness rule wins.** Despite conservation holding locally, global failure ordering tracks betweenness centrality. This would be a genuinely surprising result suggesting topological position dominates local flux in determining vulnerability.

**Outcome C — Cascade without prediction.** Propagation is demonstrated (H2, H3 supported) but the physical state vector does not outperform disturbance-magnitude baselines (H5 not supported). This establishes the cascade while identifying a measured limit on early-warning extraction from this readout.

**Outcome D — No reproducible graph-mediated cascade.** Global rearrangement occurs without ordered propagation, or H6 is rejected. This would place an experimentally measured limitation on the architecture and would be reported as such.

The design is arranged so that each outcome is distinguishable from the others and none requires a positive result to be publishable at fair level.

---

## 13. Scope and Limitations

Stated in advance rather than defended on demand:

- **Thirty edges is small.** Avalanche sizes span ≈ 1.5 decades — insufficient to establish criticality. No power-law claim is made from a single network size; exponents come from finite-size collapse only.
- **The driving is gravitational**, not demand-driven. Real infrastructure networks have controllable sources; this one does not.
- **Failure is geometric arching**, not thermal or electrical overload. The mapping to power-grid failure is by analogy of *structure*, not of *mechanism*.
- **Readout scales as $O(N)$.** There is no computational advantage over simulation, and digital simulation is expected to be roughly $10^4\times$ faster in wall-clock time. This is measured and reported (§7) as an expected negative result, not avoided.
- **The digital models are abstractions**, so a mismatch may reflect the abstraction, the physics, or the parameter calibration. Model 1 is deliberately parameterised from measured $\langle s\rangle(B)$ to narrow this ambiguity.
- **Remanence, humidity, and contact chemistry** are controlled but not eliminated; each is logged as a covariate and included in the mixed-effects models.

---

## 14. Risk Assessment and Safety

- **Forms.** ISEF Forms 1, 1A, 1B and Research Plan. **Form 3 (Risk Assessment) is required** — laser cutting, mains-powered supplies, and magnetic fields are all hazardous-device/activity items. Form 3 must be signed by the Designated Supervisor before any experimentation. Form 7 if continued into a second year.
- **Data currency.** Research data must be no more than 12 months old at submission; all records are date-stamped from day one.
- **Particle containment.** 1.588 mm steel spheres are an eye and inhalation hazard. The corridor plate is fully enclosed; the return duct is sealed; loose beads are handled over a tray.
- **Electrical.** Excitation is 50 mV, current-limited. Coil supply is 12 V with a thermal cutout and per-bank fusing. Coil surface temperature monitored; auto-shutdown above 50 °C.
- **Magnetic.** Field verified below 5 mT at 300 mm from the board perimeter; pacemaker notice posted; no loose ferrous tools near energised coils.
- **Mechanical.** The rotation axis is guarded; motion is inhibited unless the lid interlock is closed.
- **Fabrication.** Laser cutting performed under supervision with local exhaust ventilation and eye protection.

---

## 15. Timeline

**Track A — preliminary data and submission (now to 3 October 2026).**
A three-edge demonstrator: one source, one junction, two parallel outlet corridors, two coils, three conductance channels, manual reset.

| Week | Deliverable |
|---|---|
| 29 Aug – 4 Sep | Single-corridor rig; measure $\langle s\rangle$ vs $B$; test the $\lambda_{\mathrm{Bond}} \propto B^2$ prediction |
| 5 – 11 Sep | Add Y-junction; demonstrate flux rerouting — clog one branch, measure $\Delta\Phi$ on the other (core proof of mechanism, H2) |
| 12 – 18 Sep | Conductance channel; $\log g$ vs $\log F$ slope-1/3 calibration; severed-edge control |
| 19 – 25 Sep | ≈ 60 trials on the three-edge rig; preliminary results with error bars |
| 26 – 30 Sep | Write and **submit synopsis by 30 September** (window closes 3 October; portals fail) |

**Track B — full apparatus (October 2026 to February 2027).**

| Period | Work |
|---|---|
| October | 30-edge chassis; three topology inserts plus T4; all coils wound |
| November | Crosstalk matrix; field mapping; rotisserie reset build and validation |
| December | Full calibration; acceptance criteria; freeze thresholds; **pre-register** |
| January | Main experiment: ≈ 675 trials in unattended overnight blocks |
| February | Blind validation; digital benchmark comparison; analysis; poster |
| March–April | National fair; interview preparation |
| 8–14 May 2027 | Regeneron ISEF, Los Angeles Convention Center |

---

## 16. Budget

| Item | Qty | ₹ |
|---|---|---|
| Chrome steel balls 1.588 mm G100 | 3000 | 1,200 |
| 316 SS balls 1.588 mm (matched control) | 1000 | 600 |
| Cast acrylic sheet, 6 / 3 / 2 mm | — | 2,500 |
| Mild steel rail stock and yokes | 30 sets | 1,800 |
| 0.3 mm enamelled copper wire | 500 g | 900 |
| MCP6004 quad op-amps | 8 | 320 |
| CD74HC4067 multiplexers | 4 | 400 |
| SS49E Hall sensors | 32 | 1,280 |
| PCA9685 PWM drivers | 2 | 500 |
| IRLZ44N MOSFETs | 32 | 640 |
| Teensy 4.1 | 1 | 3,200 |
| NEMA-17 stepper, A4988, belt and pulleys | 1 | 1,400 |
| ADXL345, DHT22, ERM/LRA actuators | — | 900 |
| Webcam, LED panel, mounting | — | 2,500 |
| 12 V 5 A PSU, wiring, nylon and brass hardware | — | 1,800 |
| **Total** | | **≈ ₹19,900 (~US$235)** |

Actual costs will be logged in the engineering notebook. Contingency of ₹5,000 held for a spare topology insert and coil rewinding.

---

## 17. Data Management

Every trial produces a synchronised raw record:

$$\big[\,t,\ B_e(t),\ g_e(t),\ \Phi_e(t),\ \text{yoke flux}_e(t),\ \text{frame}(t),\ a_{\mathrm{chassis}}(t),\ \mathrm{RH}(t)\,\big]$$

Raw video, electrical traces, actuator commands, Hall readings, accelerometer data, and derived features are retained under a unique trial identifier. Analysis code operates on immutable raw data; derived datasets are regenerable from raw by a single script. Excluded trials remain archived with an explicit exclusion reason and are counted in all reporting.

---

## 18. Starting Reading List

- Motter, A. E. & Lai, Y.-C. Cascade-based attacks on complex networks. *Phys. Rev. E* **66**, 065102(R) (2002).
- Watts, D. J. A simple model of global cascades on random networks. *PNAS* **99**, 5766 (2002).
- Dobson, I., Carreras, B. A., Lynch, V. E. & Newman, D. E. Complex systems analysis of series of blackouts. *Chaos* **17**, 026103 (2007).
- Liu, A. J. & Nagel, S. R. Jamming is not just cool any more. *Nature* **396**, 21 (1998).
- To, K., Lai, P.-Y. & Pak, H. K. Jamming of granular flow in a two-dimensional hopper. *Phys. Rev. Lett.* **86**, 71 (2001).
- Zuriguel, I. *et al.* Clogging transition of many-particle systems flowing through bottlenecks. *Sci. Rep.* **4**, 7324 (2014).
- Nowak, E. R., Knight, J. B., Ben-Naim, E., Jaeger, H. M. & Nagel, S. R. Density fluctuations in vibrated granular materials. *Phys. Rev. E* **57**, 1971 (1998).
- Falcon, E., Castaing, B. & Creyssels, M. Nonlinear electrical conductivity in a 1D granular medium. *Eur. Phys. J. B* **38**, 475 (2004).
- Holm, R. *Electric Contacts: Theory and Application*. Springer (1967).
- Scheffer, M. *et al.* Early-warning signals for critical transitions. *Nature* **461**, 53 (2009).
- Clauset, A., Shalizi, C. R. & Newman, M. E. J. Power-law distributions in empirical data. *SIAM Review* **51**, 661 (2009).

---

## 19. Summary Statement

MAGNETO-GRID v2 builds a granular flow network in which each edge's failure propensity is independently tunable by magnetic field and in which load redistribution is enforced by mass conservation rather than by a programmed rule. The architecture is:

$$\text{topology} \rightarrow \text{conserved granular flux} \rightarrow \text{clogging cascade} \rightarrow \text{dual-modality edge readout} \rightarrow \text{comparison against three abstractions}$$

The central measurement is not whether matter can compute, but which of the load-redistribution rules that cascade models assume is the one a physical conserved-flux network actually obeys. That question has never had an experimental answer, and this apparatus is designed to give one — or to establish, with measured controls and quantified noise floors, why it cannot.
