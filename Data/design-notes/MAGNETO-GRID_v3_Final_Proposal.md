# Clogging Cascades in a Magnetically Tunable Granular Flow Network

### An Experimental Test of Load-Redistribution Models in a Physical Conserved-Flux System

**MAGNETO-GRID v3 — Complete Research Proposal**
Prepared 9 September 2026 · Supersedes v1 and v2
Build environment: ATL (Atal Tinkering Lab), school-level fabrication only

---

## 1. Abstract

Cascading failure occurs when a local disruption forces load onto neighbouring components, which then fail in turn. Every computational model of this process imposes a load-redistribution rule by assumption — betweenness centrality in the Motter–Lai model, DC power flow in engineering models. Which rule a real conserved-flux network obeys has not been measured, because controlled repeated failure of infrastructure is impossible.

This project builds a physical network where the redistribution rule is not assumed but emerges from mass conservation. Chrome steel spheres (d = 1.588 mm) flow under gravity through a quasi-two-dimensional lattice of 12 corridors joining 9 junctions, inclined at 40°. Each corridor is an independent magnetic circuit; an applied field monotonically controls that corridor's propensity to clog. Because bead flux is conserved, a clog forces arriving beads to queue, backfill to the junction, and reroute onto the parallel path — raising its clogging hazard and propagating the cascade.

Each corridor is monitored by paired infrared through-beam sensors giving direct particle counting and a three-state classification (flowing, clogged, starved), with an overhead camera recording arch position.

The primary measurement compares three cascade abstractions against measured physical failure sequences, testing which the physics obeys — and specifically whether the finite buffering present in a real granular network, absent from all three models, produces systematic timing errors.

*(241 words)*

---

## 2. Problem Statement

Models of cascading failure guide decisions about infrastructure resilience, yet the central assumption in every such model — how load redistributes when a component fails — is chosen by convention rather than measurement. The models disagree with each other about which components are critical, and there is no experimental system in which the question can be settled, because real networks cannot be failed repeatedly under controlled conditions.

---

## 3. Background and Scientific Basis

### 3.1 Cascade models

Network cascade models share a structure: assign each edge a load and a capacity, remove an edge, redistribute its load by some rule, remove any edge now over capacity, repeat. They differ almost entirely in the rule. Motter and Lai (2002) set load equal to betweenness centrality. Power-systems models such as the ORNL CASCADE model use DC load flow. Watts (2002) uses a fractional-threshold rule on neighbour states. These produce qualitatively different predictions about which edges are critical and whether hubs are protective or dangerous.

### 3.2 Clogging in constrictions

Independently, granular physics has characterised clogging in a single constriction in detail. For a bottleneck of width $W$ and particles of diameter $d$, the aperture ratio $R = W/d$ governs behaviour: below $R \approx 2$–3 clogging is near-certain, above $R \approx 5$ flow is essentially permanent, and between them the number of particles $s$ passing before an arch forms is approximately geometrically distributed with finite mean $\langle s\rangle$ (To et al. 2001; Zuriguel et al. 2014).

Because arch formation is memoryless, an edge carrying flux $\Phi$ has a well-defined clogging **hazard rate** $\lambda = \Phi/\langle s\rangle$ — precisely the load-over-capacity structure cascade models assume, but derived from contact mechanics rather than imposed.

### 3.3 Research gap

No experiment connects these literatures. Single-constriction clogging has not been studied in a network where each constriction's flux is set by conservation at shared junctions. Consequently there is no measurement of how clogging propagates through a conserved-flux network, and no empirical basis for choosing among redistribution rules.

*A documented literature search will be completed and its findings stated explicitly before submission, rather than asserting novelty unverified.*

---

## 4. Research Question

**Primary.** In a driven granular flow network where each edge's clogging propensity is independently tunable by magnetic field, does network topology govern cascade size and time to collapse — and does the emergent load-redistribution rule follow flow conservation or betweenness centrality?

**Secondary.** Does the finite buffering present in a physical flow network, and absent from standard cascade models, produce systematic errors in predicted cascade *timing* even where predicted *ordering* is correct?

---

## 5. Hypotheses

| | $H_0$ | $H_1$ |
|---|---|---|
| **H1** Control | $\langle s\rangle$ independent of $B$ | $\langle s\rangle$ decreases monotonically with $B$ |
| **H2** Rerouting | On clogging edge A, $\Delta\Phi_B = 0$ | $\Delta\Phi_B > 0$ after delay $\tau_{\text{fill}} = n_{\text{lin}}x/\Phi_A$, slope 2.2 mm⁻¹ |
| **H3** Topology | Throughput decay equal across matched topologies | Low-redundancy topologies collapse faster |
| **H4a** Ordering | Three models predict failure order equally well | At least one significantly better ($\tau_b$) |
| **H4b** Timing | Three models predict failure timing equally well | Buffered model significantly better |
| **H5** *Null by design* | Severed corridor → no propagation | *We intend to fail to reject this* |

H2 is the strongest test available: $\tau_{\text{fill}} = n_{\text{lin}}x/\Phi$ has **no free parameters**, with $n_{\text{lin}} = 2.2$ mm⁻¹ computed from geometry alone.

---

## 6. Objectives

1. Build a 12-edge inclined granular flow network with per-edge magnetic control.
2. Calibrate $\langle s\rangle$ versus applied field for a single corridor.
3. Verify the parameter-free backfill relation on a Y-junction.
4. Measure cascade propagation across three matched topologies.
5. Compare three digital abstractions against measured failure sequences, separating ordering from timing.
6. Establish reproducibility limits and report them as the floor for all claims.

---

## 7. Novelty

Stated conservatively. Neither granular clogging nor cascade modelling is new. The contributions are:

- **A network of constrictions with conserved flux** — clogging studied at network rather than single-bottleneck level.
- **Per-edge magnetic control of clogging capacity**, making capacity a continuously tunable, independently addressable experimental variable.
- **A measurement of which imposed redistribution rule the physics obeys**, and specifically whether the buffering term absent from all standard models matters.

The project does **not** claim computational advantage over simulation. Readout scales as $O(N)$ and digital simulation is expected to be orders of magnitude faster in wall-clock time. This is measured and reported as an expected negative result.

---

## 8. Theoretical Model

### 8.1 Control parameter

For a soft-ferromagnetic sphere with $\mu_r \gg 1$ below saturation, induced moment $m \approx 3VH$ with $V = \tfrac{\pi}{6}d^3 = 2.1\times10^{-9}\ \mathrm{m^3}$. Dipole force at contact:

$$F_{\text{dip}} = \frac{3\mu_0 m^2}{2\pi d^4}, \qquad \lambda_{\text{Bond}} = \frac{F_{\text{dip}}}{m_{\text{ball}}\,g} \propto B^2$$

Saturation is not approached: the demagnetising factor for a sphere is $1/3$, so linearity holds to $B_0 \approx 0.7$ T, some 30× above the operating range.

**Estimated magnitudes** (engineering estimate; ball weight $1.64\times10^{-4}$ N):

| $B_0$ | 5 mT | 10 mT | 20 mT |
|---|---|---|---|
| $\lambda_{\text{Bond}}$ | 0.36 | 1.4 | 5.7 |

**Scope of claim.** These treat beads as isolated dipoles in a uniform field; real beads sit in chains adjacent to high-permeability walls. The $B^2$ scaling should hold; absolute values may differ by a factor of 2–3. **Operating field levels will be selected from measured data, not from this table.**

Furthermore, because every bead in a 3.46-bead-wide corridor is adjacent to a pole face, applied field increases both interparticle cohesion **and** wall friction via image attraction. **This project does not claim to isolate the microscopic mechanism.** It claims — and verifies — monotonic, reproducible, calibrated per-edge control of clogging capacity $c_e$. Separating the two contributions is proposed as an optional diagnostic (§16.4).

### 8.2 Redistribution by queue backfill

When a corridor arches, beads already downhill of the arch do not move. Arriving beads queue against it, and the queue front propagates *upward* to the junction. Only then does the junction redirect flux.

Linear bead density: $n_{\text{lin}} = \dfrac{W\phi_{2D}}{\tfrac{\pi}{4}d^2} = \dfrac{5.5 \times 0.80}{1.980} = 2.2\ \text{beads mm}^{-1}$; a full 25 mm corridor holds ≈ 55 beads.

$$\tau_{\text{fill}} = \frac{n_{\text{lin}}\,x}{\Phi_A}$$

| Arch position $x$ | $\tau_{\text{fill}}$ at 100 s⁻¹ | at 30 s⁻¹ |
|---|---|---|
| 2 mm | 0.04 s | 0.15 s |
| 12.5 mm | 0.28 s | 0.92 s |
| 25 mm | 0.55 s | 1.8 s |

### 8.3 Conservation with storage

$$\sum_{e \in \text{in}(v)} \Phi_e = \sum_{e \in \text{out}(v)} \Phi_e + \frac{dS_v}{dt}$$

The storage term is the key structural difference from all three benchmark models, none of which has one. Total network storage capacity: 12 × 55 = 660 beads.

### 8.4 Hazard and capacity

$$L_e(t) = \Phi_e(t), \qquad c_e = \langle s\rangle(B_e), \qquad \lambda_e(t) = L_e(t)/c_e$$

with $\langle s\rangle(B)$ measured, not assumed. $B_e$ therefore plays the role of the Motter–Lai tolerance parameter.

### 8.5 Digital benchmark models

Three abstractions run against the identical graph, initiating edge, and measured parameters:

1. **Buffered flow model.** Flux by conservation at nodes; each edge has finite buffer $N_{\max} = 55$, blocks upstream when full, propagates backpressure; clogs stochastically at $\lambda_e = \Phi_e/c_e$ using measured $\langle s\rangle(B)$.
2. **Motter–Lai.** Load = betweenness centrality; $c_e = (1+\alpha)L_e(0)$; instantaneous redistribution.
3. **DC load flow.** Linear redistribution with proportional overload removal.

Models 2 and 3 have **no storage term**. Whether that omission matters is the secondary research question.

---

## 9. Design and Working Principle

### 9.1 Overview

```
            ┌──────────┐
            │  HEADER  │←──── auger lift ←──┐
            │ (const.  │                    │
            │  head)   │──overflow return──→│
            └─────┬────┘                    │
                  │ Φ_in                    │
       ╔══════════▼══════════╗              │
       ║   12-EDGE NETWORK   ║              │
       ║   diamond lattice   ║              │
       ║   all edges ±45°    ║              │
       ║   θ = 40° incline   ║              │
       ╚══════════╤══════════╝              │
                  │ Φ_out                   │
            ┌─────▼────┐                    │
            │   SINK   │────────────────────┘
            └──────────┘
```

### 9.2 Corridor geometry

| Parameter | Value | Basis |
|---|---|---|
| Particle diameter $d$ | 1.588 mm | Commercial monodisperse stock |
| Corridor width $W$ | 5.50 mm | $R = 3.46$; intermittent clogging regime |
| Corridor depth $H$ | 2.00 mm | $H/d = 1.26$; quasi-2D monolayer |
| Corridor length $L$ | 25 mm | ≈16$d$; short magnetic gap |
| Junction chamber | 14 mm (2.5$W$) | Small enough not to act as a reservoir |
| Edge orientation | $\vert\alpha_e\vert = 45° \pm 5°$ | Uniform gravitational drive on every edge |
| Run inclination $\theta$ | 40° (range 35–55°) | Above angle of repose so junctions self-drain |

**Critical construction note.** $W$ is defined by **spacer thickness**, not laser kerf. Laser-cut acrylic has ±0.15 mm tolerance (±2.7% of $W$), enough to make edges systematically unequal and confound topology with geometry. Precision-ground steel rail stock (±0.02 mm) is bonded to the base against an alignment jig, forming both corridor walls and magnetic pole faces.

**Why 45° rotation.** On an inclined plane, drive scales as $\cos\alpha_e$. A conventional square grid has half its edges perpendicular to downhill with **zero drive** — such a layout does not flow at all. Rotating into a diamond orientation gives every edge $\cos45° = 0.707$ uniformly.

```
   WRONG (square grid)          RIGHT (45° diamond)
   downhill ↓                   downhill ↓

   ●──●──●    ← zero drive          ●
   │  │  │                         ╱ ╲
   ●──●──●    ← zero drive        ●   ●
   │  │  │                         ╲ ╱ ╲
   ●──●──●                          ●   ●
                                     ╲ ╱
   half the edges inert           all edges at 45°
```

### 9.3 Magnetic subsystem

Each corridor's flanking rails act as pole faces, joined beneath the baseplate by a mild-steel yoke carrying the coil. Flux path: coil → yoke → rail A → across the gap through the bead bed → rail B → yoke. Circuits are short, closed, and separate.

```
     ▓▓▓ rail A ▓▓▓
          ║  gap = 5.50 mm (beads in gap)
     ▓▓▓ rail B ▓▓▓
          ║
     ╔════╩════╗
     ║  YOKE   ║ ← 400-turn coil, 0.3 mm enamelled Cu
     ╚═════════╝
```

| Quantity | Value |
|---|---|
| Turns $N$ | 400 |
| Wire | 0.3 mm enamelled copper |
| Coil resistance | ≈ 4.8 Ω |
| Drive current | 0–0.6 A (constant-current) |
| Power per coil | ≤ 1.7 W |
| **All 12 energised** | **≤ 20 W** |

**Field magnitude is not predicted, it is measured.** The ideal-gap formula $B = \mu_0NI/g$ assumes no fringing, but the gap (5.5 mm) exceeds the pole-face height (2.0 mm), so flux bulges substantially; realistic derating is 2–4×. Operating field levels are selected from a measured $B$-vs-$I$ curve using an SS49E Hall probe on a jig.

**Constant-current drive** is used rather than fixed PWM duty, because copper resistance rises ~0.4%/°C and voltage-mode drive would produce field drift over a long run indistinguishable from a result.

**Crosstalk** is measured, not asserted: field at every corridor for unit current in every coil, giving a 12×12 matrix. If off-diagonal terms exceed 3% of diagonal, drive currents are pre-compensated by inversion.

### 9.4 Sensing — infrared through-beam

An IR LED above the channel and a phototransistor below; steel beads block the beam as they pass.

```
        IR LED (in lid)
             ↓
   ═══════════════════════   lid
        ○  ●  ○  ○           beads in corridor
   ═══════════════════════   base
             ↓
      phototransistor
```

| Beam signal | State |
|---|---|
| Chopping | **FLOWING** (chop rate ∝ flux) |
| Blocked > 200 ms | **CLOGGED** |
| Clear | **STARVED** |

Two beams per corridor at ~1/3 and ~2/3 width, since one beam samples only one lateral lane of a 3.46-bead-wide channel. Flux is a calibrated sampled rate, calibrated once against video bead-counting.

**Timing adequacy.** Bead transit at ~0.12 m s⁻¹ over 1.588 mm ≈ 13 ms → chop frequency ≤ 75 Hz. A phototransistor and LM339 comparator resolve this with large margin. **Cheap components are scientifically adequate here; nothing is gained by more expensive sensing.**

**Why not electrical conductance.** Contact resistance in granular media spans decades, is non-stationary, is humidity-sensitive, and suffers irreversible microwelding above ~0.3 V per contact (Branly effect). Mitigating all of this would require twelve transimpedance amplifiers, autoranging, guarded switching, and a verification protocol — to produce a noisy *proxy* for a quantity beam-break measures directly. The optical route is cheaper, simpler, and cleaner. The `STARVED` state in particular is unambiguous optically and ambiguous electrically.

**Overhead camera** (1080p webcam, diffused LED panel, fixed ROI per corridor) records arch position $x$ and provides independent state validation. Agreement between optical and beam-break classification is reported as Cohen's $\kappa$.

### 9.5 Source, sink, and recirculation

**Constant-head header.** Discharge from a granular column becomes independent of fill height once depth exceeds a few widths, because wall friction saturates basal pressure — the same principle that makes an hourglass keep time. A header maintained between $h_{\min}$ and $h_{\max}$ therefore delivers stationary $\Phi_{in}$ with no feedback loop.

**Not a metering wheel.** Metering beads in at a fixed rate below gravitational capacity would produce dilute flow that passes through without arching, destroying the phenomenon under study. The wheel maintains level only, with an optical high-limit cutoff to prevent jamming against a full header.

**Auger recirculation.** Congested corridors imply $\Phi_{in}$ of order 50–150 s⁻¹, so a 60 s trial passes several thousand beads — far exceeding the 660-bead network storage. A 3D-printed helical auger (18 mm bore, 15 mm pitch) in an acrylic tube, driven by an N20 gearmotor, returns beads from sink to header. Swept volume is ~3,810 mm³/rev; at 40% fill and 2.1 mm³ per bead that is ~725 beads per revolution, so **10 rpm suffices** and the motor runs unstressed.

**Overflow return** from header top to sink keeps the upstream boundary condition constant even when the network fully blocks. Without it, late-cascade dynamics run under different conditions than early-cascade dynamics and within-trial timing is not comparable.

### 9.6 Automated reset

The board is already on a stepper-driven rotation axis for inclination control; the reset reuses it.

| Step | Action | Time |
|---|---|---|
| 1 | Coils to zero; AC degauss ramp (50 Hz, decaying over 3 s) | 3 s |
| 2 | Rotate to 200°; beads drain to hopper via return duct | 4 s |
| 3 | Closed-loop tapping at $\Gamma = 3.0$ (ADXL345 feedback), 40 taps | 8 s |
| 4 | Rotate to $\theta_{\text{run}}$; header refills; auger starts | 8 s |
| 5 | Verify: header level in range, all beams FLOWING, topology map correct | 2 s |
| | **Total** | **25 s** |

The degauss ramp is essential: 52100 steel is through-hardened and retains remanent magnetisation, which would otherwise create history dependence between trials.

### 9.7 Topology inserts

Three interchangeable inserts, **matched at $|V| = 9$, $|E| = 12$**, all satisfying $|\alpha_e| = 45° \pm 5°$.

| Insert | Structure | Character |
|---|---|---|
| **T1 Redundant** | Diamond lattice, many parallel source–sink paths | High redundancy |
| **T2 Bottleneck** | All paths cross two shared edges | Low redundancy |
| **T3 Heterogeneous** | Skewed degree distribution, max degree 4 | Flux concentration |

Maximum degree is capped at 4 because higher-degree junctions cannot simultaneously satisfy downhill-directedness, self-draining, and non-occlusion at 14 mm chamber scale. This is a geometric constraint and is stated as such rather than hidden.

**T4 dissociation insert** (control): contains one corridor pair Euclidean-adjacent but graph-distant, and one pair Euclidean-distant but graph-adjacent.

---

## 10. Bill of Materials

### Essential

| Item | Qty | ₹ |
|---|---|---|
| Chrome steel balls 1.588 mm G100 | 2500 | 1,000 |
| Cast acrylic 6 / 3 / 2 mm | — | 1,500 |
| Precision steel rail stock + yokes | 12 sets | 800 |
| 0.3 mm enamelled copper wire | 250 g | 450 |
| IR LEDs + phototransistors | 24 pairs | 300 |
| LM339 comparators | 4 | 60 |
| IRLZ44N MOSFETs | 12 | 240 |
| PCA9685 PWM driver | 1 | 250 |
| Arduino Mega 2560 | 1 | 900 |
| NEMA-17 + A4988 + belt/pulleys | 1 | 1,400 |
| N20 gearmotor (auger) | 1 | 250 |
| 12 V 5 A PSU | 1 | 700 |
| Wiring, nylon/brass hardware, connectors | — | 900 |
| **Essential subtotal** | | **₹8,750** |

### Optional / strengthening

| Item | ₹ |
|---|---|
| 316 SS matched control beads (500) | 400 |
| SS49E Hall sensors (3, field mapping) | 120 |
| ADXL345 accelerometer | 250 |
| DHT22 humidity/temperature | 150 |
| Spare topology insert | 500 |
| **Optional subtotal** | **₹1,420** |

### Likely already in an ATL lab
Webcam, LED panel, laser cutter, 3D printer, soldering station, multimeter, breadboards, jumper wires, hand tools, PC.

### Consumables
Acrylic cement, cyanoacrylate, PLA filament (~100 g), heat-shrink, solder, antistatic spray, Kapton tape. **≈ ₹800.**

### Realistic total
**Essential only: ≈ ₹8,750**
**With optional items and consumables: ≈ ₹11,000**
Contingency (coil rewinding, one re-cut insert): ₹2,000 → **≈ ₹13,000 all-in.**

**Cheaper alternatives:** ESP32 (₹400) replaces Arduino Mega if GPIO count suffices; salvaged transformer E-cores replace purchased yoke stock; a phone on a tripod replaces the webcam.

---

## 11. Construction Methodology

1. **Jig first.** Build the alignment jig before any corridor. Corridor width uniformity is the single most important mechanical tolerance in the project.
2. **Single corridor.** Base + rails + lid + 2 beam sensors + 1 coil. Validate everything here before replicating anything.
3. **Y-junction.** Add one junction and a second corridor. **Test both junction geometries** (§16.1).
4. **Coil production run.** Wind all 12 on a hand-winder with a turns counter; measure each resistance and reject outliers beyond ±5%.
5. **Chassis and rotation axis.** Frame, stepper mount, guarding, interlock.
6. **Header, sink, auger.** 3D-print the auger; test recirculation rate independently before integration.
7. **Insert fabrication.** Cut all three topologies only after step 3 passes.
8. **Wiring and firmware.** 24 sensor inputs, 12 PWM outputs, stepper, servos, logging.
9. **Calibration campaign** (§13).
10. **Pre-registration**, then main experiment.

---

## 12. Experimental Methodology

### 12.1 Variables

**Independent:** applied field per edge $B_e$ (4 levels, selected from measured $B$–$I$ curve); topology (T1/T2/T3); initiating edge; inclination $\theta$ (held at 40° except in the tilt sub-study).

**Dependent:** throughput ratio $T(t) = \Phi_{out}/\Phi_{in}$; failure sequence; time to each clog; $\tau_{\text{fill}}$; arch position $x$; cascade size; time to collapse.

**Controlled:** bead batch and count, corridor geometry, header level range, inclination, illumination, camera position, reset protocol, ambient RH (40–60%, logged), temperature (logged), coil drive current.

### 12.2 Design

$$3\ \text{topologies} \times 4\ \text{field levels} \times 30\ \text{replicates} = 360\ \text{trials}$$

Plus ≈ 120 control and ablation trials → **≈ 480 trials**. At 60 s run + 25 s reset = 85 s, the programme requires ≈ 11.3 hours of largely unattended operation, spread across weekends.

Trial order fully randomised; initiating edge randomised within a predefined eligible set.

### 12.3 Per-trial sequence

1. Automated reset to accepted baseline; rejected resets logged, not silently discarded.
2. Topology validation against target adjacency.
3. **Verify the initiating edge is FLOWING** — a clog in a starved edge produces no queue, no backfill, and no rerouting, and is causally inert.
4. Establish field; 5 s settle; record 10 s baseline flux.
5. Magnetic perturbation at initiating edge (max field, 500 ms).
6. Record 60 s or until termination.
7. **Termination:** $\Phi_{out} = 0$ sustained 5 s, **or** header level above $h_{\max}$ sustained. Log which triggered — these are different failure modes and the distinction is informative.
8. Archive raw data under unique trial ID.

### 12.4 Controls and ablations

| Control | Threat addressed |
|---|---|
| **Severed corridor** (plugged, chassis unchanged) | Chassis-mediated propagation (tests H5) |
| **Isochassis topology swap** | Graph confounded with physical layout |
| **Graph vs Euclidean dissociation** (T4) | Magnetic crosstalk and chassis coupling together |
| **316 SS matched beads** | Isolates magnetic effect from pure geometric clogging |
| **Bifilar thermal dummy coil** (counter-wound: $B\approx0$, same $I^2R$) | Joule heating artefacts |
| **Upstream/downstream asymmetry** | Backpressure scales with flux; acoustic coupling cannot |
| **Shuffled edge labels** | Spurious global-signal artefacts |
| **Randomised drive** (same energy, random edges) | Whether actuation *pattern* matters |
| **Zero-disturbance** | Spontaneous clog rate |
| **Reset fidelity** (100 consecutive resets) | Reproducibility noise floor |

**Time-of-flight discrimination.** Sound in acrylic crosses the board in ≈ 0.09 ms; cascade fronts are rate-limited by $\tau_{\text{fill}} \approx 0.04$–2 s. Any correlated event under 1 ms is structural by definition and is rejected without argument.

---

## 13. Calibration

Performed before any hypothesis test; all thresholds frozen afterward.

| Calibration | Method |
|---|---|
| $B$ vs coil current | SS49E Hall probe on jig; **operating levels chosen from this curve** |
| Crosstalk matrix (12×12) | Field at each corridor per unit current in each coil |
| $\langle s\rangle$ vs $B$, single corridor | Count beads passed between clogs, ≥ 50 clogs per field level |
| Beam chop rate → flux | Video bead-counting over 30 s at three flow rates |
| $n_{\text{lin}}$ | Direct optical count in a full corridor |
| $\Phi_{in}$ stationarity | 5 × 60 s runs; require CV < 5% |
| Reset reproducibility | 100 resets; report $\sigma$ of baseline flux |
| Optical vs beam-break agreement | Cohen's $\kappa$, target > 0.85 |

### Acceptance criteria (numerical, pre-specified)

| Criterion | Threshold |
|---|---|
| Corridor width uniformity | $\sigma(W)/W < 1.5\%$ |
| Magnetic crosstalk | < 3% off-diagonal, or inversion applied |
| Field repeatability | $\sigma(B)/B < 3\%$ over 8 h |
| $\Phi_{in}$ stationarity | CV < 5% over 60 s |
| Reset cycle | < 30 s, ≥ 90% acceptance |
| Topology fidelity | Exact match to target adjacency |
| Modality agreement | $\kappa > 0.85$ |
| $\tau_{\text{fill}}$ slope | $2.2 \pm 0.3$ mm⁻¹ |
| **Junction non-occlusion** | Clog in A must not reduce $\Phi_B$ (§16.1) |

---

## 14. Data Collection, Statistics, and Uncertainty

### 14.1 Recorded per trial

$[t,\ B_e,\ \text{beam}_{e,1}(t),\ \text{beam}_{e,2}(t),\ \Phi_e(t),\ \text{state}_e(t),\ \text{video},\ \text{header level},\ \text{RH},\ T_{\text{amb}}]$

Analysis operates on immutable raw data; derived datasets regenerable by a single script. Excluded trials remain archived with explicit reasons and are counted in all reporting.

### 14.2 Statistical tests

| Question | Method |
|---|---|
| Throughput decay vs topology × field | Linear mixed-effects: `T ~ topology*B + (1\|insert) + (1\|session)`, REML |
| Time to clog per edge | **Cox PH with time-varying covariates** ($\Phi_e(t)$, queue length, $B_e$), trial-level frailty |
| Backfill law (H2) | OLS of $\tau_{\text{fill}}$ on $x/\Phi$; test slope against predicted 2.2 mm⁻¹ |
| Model ordering (H4a) | Kendall's $\tau_b$ with bootstrap CI; precision@$k$ |
| Model timing (H4b) | Inter-event interval distributions; time-to-collapse comparison |
| Modality agreement | Cohen's $\kappa$ |
| Multiplicity | Benjamini–Hochberg FDR at $q = 0.05$ |

**Pre-registered fallback.** Queue lengths give the network memory, so the proportional-hazards assumption may fail. Schoenfeld residual testing is a genuine gate, and the fallback — accelerated failure time, or discrete-time hazard with lagged covariates — is registered in advance so that switching is not post-hoc test-shopping.

**Cox handles starved edges natively:** an edge with $\Phi_e = 0$ has zero hazard and leaves the risk set, re-entering if flux returns. This correctly excludes edges never at risk, which a naive cascade-size ratio would miscount as survivors.

**No power-law claims.** With 12 edges, avalanche sizes span less than one decade. No criticality or scaling-exponent claim will be made.

### 14.3 Power

For a two-group comparison at $\alpha = 0.05$, 80% power: $d = 0.8$ needs $n = 26$; $d = 0.6$ needs $n = 45$. The design gives $n = 120$ per topology, adequate for $d \approx 0.4$ after correction. **The automated reset is what makes this sample size attainable** — manual reset would cap the study near 150 trials.

### 14.4 Uncertainty budget

| Source | Type | Estimated magnitude | Treatment |
|---|---|---|---|
| Corridor width variation | Systematic | ±1.5% | Measured per edge; covariate |
| Field calibration | Systematic | ±5% | Hall probe accuracy; propagated |
| Beam→flux calibration | Systematic | ±8% | From video regression; propagated |
| Arch position resolution | Random | ±1 mm | Propagated into $\tau_{\text{fill}}$ |
| Clog time resolution | Random | ±5 ms | Beam sample rate; negligible |
| Trial-to-trial packing | Random | From reset study | Reported as noise floor |
| Humidity drift | Systematic | Logged | Covariate |
| Bead wear over 480 trials | Unknown | Baseline re-run at start/middle/end | Drift reported |

All results reported with effect sizes and confidence intervals, not significance alone.

### 14.5 Graphing plan

- $\langle s\rangle$ vs $B$ (log–log, testing $B^2$ scaling)
- $\tau_{\text{fill}}$ vs $x/\Phi$ with predicted slope 2.2 overlaid
- $T(t)$ decay curves by topology, with confidence bands
- Kaplan–Meier survival curves by field level
- Kendall's $\tau_b$ per model with bootstrap CIs (H4a)
- Predicted vs observed inter-event intervals per model (H4b)

---

## 15. Safety and Ethics

No human or vertebrate subjects; no hazardous chemicals or biological materials.

- **ISEF forms:** 1, 1A, 1B, Research Plan. **Form 3 (Risk Assessment) required** — laser cutter, mains supply, magnetic fields. Signed by the Designated Supervisor before experimentation. Form 7 if continued a second year.
- **Data currency:** research data must be under 12 months old at submission; date-stamp everything from day one.
- **Particle containment:** 1.588 mm steel spheres are an eye and inhalation hazard. Fully enclosed corridor plate, sealed return duct, handling over a tray.
- **Electrical:** 12 V DC, current-limited, fused per bank; thermal cutout above 50 °C.
- **Magnetic:** ≤ 25 mT locally, below 1 mT at ~10 cm; pacemaker notice posted; no loose ferrous tools near energised coils.
- **Mechanical:** rotation axis guarded; motion inhibited unless lid interlock closed.
- **Fabrication:** laser cutting supervised, with exhaust ventilation and eye protection.

---

## 16. Critical Feasibility and Scientific Risk Assessment

### 16.1 Junction occlusion — **highest risk, unresolved**

If a backfilling corridor spills into the junction and blocks its sibling's mouth, a clog in A **starves** B instead of loading it — the inverse of H2, presenting as a convincing cascade while being a geometry artefact.

This cannot be resolved analytically; it depends on junction geometry and local packing in a regime where estimation would be guesswork.

**Mitigation:** 14 mm chamber (not 22 mm — large chambers act as reservoirs), a dividing lip between branch mouths, inclination ≥ 35°. **Go/no-go test in Track A with two interchangeable junction geometries compared directly.** Cost: one extra laser-cut part. If both occlude, the architecture must change — and finding that out in September costs a week rather than a season.

### 16.2 Wall adhesion may prevent reset

Magnetically pinned beads may not release during reset, breaking reproducibility. **Mitigation:** AC degauss ramp plus tapping; cap operating field at the level that still permits reliable clearing. Determined empirically in Track A.

### 16.3 Field magnitude uncertain

Fringing derates the ideal-gap formula by an estimated 2–4×, and the dipole model may be off 2–3× in either direction. **Mitigation:** the design never depends on predicted values — operating levels come from a measured curve. If 25 mT proves insufficient to change $\langle s\rangle$ measurably, increase turns or narrow the corridor (raising baseline clogging so a smaller field change suffices).

### 16.4 Mechanism is mixed, not pure cohesion

Applied field increases both interparticle cohesion and wall friction. **Mitigation:** claim only calibrated control of $c_e$, not isolation of mechanism. **Optional strengthening experiment:** compare steel-rail and brass-rail corridors at matched field to separate the contributions — a genuine sub-result if it works.

### 16.5 Flux magnitude unknown within a factor of five

$\Phi_{in}$ could be 50–260 s⁻¹, which changes bead budget and $\tau_{\text{fill}}$ resolution. **Mitigation:** measure in Track A week 1 before sizing anything; auger recirculation makes the design tolerant either way.

### 16.6 Build schedule

Even at 12 edges, ~70 hours of build alongside school is demanding. **Mitigation:** single-corridor validation before replication; coils wound in one batch session; inserts cut only after the Y-junction passes.

### 16.7 Statistical assumption

PH may fail (§14.2). **Mitigation:** fallback pre-registered.

### 16.8 What would make this weak at ISEF

- Arriving with apparatus but no completed dataset — Execution is 20 points and cannot be earned by a plan
- Claiming power laws or criticality from 12 edges — **make no such claim**
- Claiming computational advantage — explicitly disclaimed
- Failing to explain why this matters beyond a benchtop demonstration
- Weak interview: Presentation is 35 points and is decided in conversation, not in this document

### 16.9 Fallback if the magnetic subsystem fails entirely

The core question can still be answered with **passive geometric heterogeneity**: corridors of differing widths give differing capacities. This loses dynamic control and controlled perturbation, and permits far fewer conditions, but preserves a publishable core. **The project is not single-point-of-failure on the magnets.**

---

## 17. Expected Results and Interpretation

Four outcomes, none of which is failure:

**A — Buffered flow model wins on timing, all models comparable on ordering.** The most likely and most interesting result: standard abstractions get *which* edges fail approximately right while getting *when* wrong, because ordering is topological and timing is buffer-limited. Supports the claim that omitting storage produces measurable timing errors.

**B — Flow conservation wins outright.** Evidence that conserved-flux cascade systems are poorly described by betweenness-based abstractions.

**C — Betweenness wins.** Genuinely surprising; would suggest topological position dominates local flux in determining vulnerability.

**D — Cascade demonstrated but models indistinguishable, or H5 rejected.** Either a measured limit on discriminating power at this network size, or evidence of chassis-mediated propagation invalidating the approach. Reported as such.

---

## 18. Applications and Limitations

**Potential applications.** Any conserved-flux network with finite buffering and stochastic blockage: silo and hopper batteries, powder-handling plant, pedestrian evacuation routes, particulate transport systems. The narrow, defensible contribution is *methodological* — a benchtop system in which redistribution-rule assumptions can be tested experimentally rather than assumed.

**Limitations, stated in advance:**
- 12 edges is small; avalanche sizes span < 1 decade, so **no criticality claims**
- Driving is gravitational, not demand-driven
- Failure is geometric arching, not thermal or electrical overload; mapping to infrastructure is by analogy of *structure*, not mechanism
- Readout is $O(N)$; no computational advantage, and this is measured and reported
- The control mechanism is mixed (cohesion + wall friction), not isolated
- Model–physics mismatch could reflect the abstraction, the physics, or the calibration

---

## 19. Future Improvements

Scale to 24–30 edges for finite-size scaling; brass-rail comparison to separate mechanisms; high-speed imaging of arch formation; two-species bead mixtures; and active feedback control testing whether targeted field increases can *arrest* a cascade in progress — the last being the most direct route toward practical relevance.

---

## 20. ISEF Category Recommendation

**Physics and Astronomy (PHYS)** — subcategory Condensed Matter and Materials, or Mechanics.

*The exact subcategory list should be verified against the current official ISEF category listing before entry, as subcategories are revised periodically.*

**Why this category.** The research question, the hazard-rate formalism, the dimensionless control parameters ($R$, $\lambda_{\text{Bond}}$, $\Gamma$), and the calibration protocol are all native soft-matter physics. Judges will know the jamming and clogging literature.

**Entered as a science project, not engineering.** The work is hypothesis-driven, not need-driven. Entering as engineering invites "what practical need does this solve?", where the honest answer — none yet — costs points against the Research Problem criterion.

**Why not the alternatives.** Materials Science would be right if the composite itself were the object of study; it is not. Embedded Systems judges want the instrument to be the contribution; here the instrument is a means. Systems Software judges evaluate architecture and algorithms, which this does not have. Mathematics expects proofs.

**Competitive strengths.** PHYS at ISEF is dominated by computational and observational work. A benchtop condensed-matter experiment with ~480 physical trials, a calibrated instrument, a parameter-free prediction, and a ten-control battery is comparatively rare in that room.

**What would make it stronger.** Completing the full dataset before the fair; obtaining a clean H4 result rather than an ambiguous one; running the brass-rail mechanism-separation experiment; and rehearsing the interview from January, since it carries 35 of 100 points.

**No guarantee is claimed.** No project design can guarantee an ISEF placement. This design aims for the strongest realistic competitive position; outcomes depend on execution quality, the dataset actually obtained, and interview performance.

---

## 21. Timeline

**Track A — preliminary data for submission (now to 3 October 2026)**

| Week | Deliverable |
|---|---|
| 9 – 13 Sep | Single-corridor rig; **measure $\Phi$**; begin $\langle s\rangle$ vs $B$ curve |
| 14 – 20 Sep | Y-junction; **junction occlusion go/no-go, two geometries**; rerouting demonstration |
| 21 – 26 Sep | $\tau_{\text{fill}}$ vs $x/\Phi$ slope test; wall-adhesion release test; ≈ 40 trials |
| 27 – 30 Sep | Write and **submit by 30 September** (window closes 3 October; portals fail) |

A prototype is not mandatory for IRIS submission, but data is repeatedly named as an expectation. One to two weeks of bench work converts the synopsis from a plan into a measured effect.

**Track B — full apparatus (October 2026 – February 2027)**

| Period | Work |
|---|---|
| October | 12-edge chassis; three inserts + T4; all coils wound |
| November | Crosstalk matrix; field mapping; auger, header, reset validation |
| December | Full calibration campaign; freeze thresholds; **pre-register** |
| January | Main experiment: ≈ 480 trials |
| February | Analysis; model comparison; poster; interview rehearsal begins |
| March – April | National fair; stress-test prototype for transport and live demonstration |
| 8 – 14 May 2027 | Regeneron ISEF, Los Angeles |

---

## 22. Final Feasibility Assessment

**Buildable?** Yes, at 12 edges, with ~70 hours of student build time using ATL-standard tools. The 30-edge version audited earlier was not.

**Affordable?** Yes. ≈ ₹8,750 essential, ≈ ₹13,000 all-in with contingency.

**Safe?** Yes, with enclosure and guarding. Low-voltage, low-field, low-power.

**Transportable and demonstrable?** Yes. Board footprint ≈ 300 × 250 mm; total mass under 3 kg; a complete trial runs in 85 seconds, so a live demonstration producing real data is practical at a judging table.

**Scientifically valid?** Yes, with three qualifications now explicit rather than hidden: the mechanism is mixed, field values must be measured rather than predicted, and junction occlusion must be ruled out before fabrication.

**Will it produce meaningful data?** Probably — contingent on §16.1. The parameter-free $\tau_{\text{fill}}$ prediction is the strongest single element and would stand as a genuine result even if the full cascade study underperformed.

**Honest overall judgement.** The concept is sound, the physics is established rather than speculative, and the redesign is buildable by a school student in an ATL lab. The gating uncertainties are experimental rather than theoretical, and all of them are answerable in one to two weeks of bench work in September. That is the right place for the risk to sit.

---

## 23. References

- Motter, A. E. & Lai, Y.-C. Cascade-based attacks on complex networks. *Phys. Rev. E* **66**, 065102(R) (2002).
- Watts, D. J. A simple model of global cascades on random networks. *PNAS* **99**, 5766 (2002).
- Dobson, I., Carreras, B. A., Lynch, V. E. & Newman, D. E. Complex systems analysis of series of blackouts. *Chaos* **17**, 026103 (2007).
- Liu, A. J. & Nagel, S. R. Jamming is not just cool any more. *Nature* **396**, 21 (1998).
- To, K., Lai, P.-Y. & Pak, H. K. Jamming of granular flow in a two-dimensional hopper. *Phys. Rev. Lett.* **86**, 71 (2001).
- Zuriguel, I. *et al.* Clogging transition of many-particle systems flowing through bottlenecks. *Sci. Rep.* **4**, 7324 (2014).
- Nowak, E. R., Knight, J. B., Ben-Naim, E., Jaeger, H. M. & Nagel, S. R. Density fluctuations in vibrated granular materials. *Phys. Rev. E* **57**, 1971 (1998).
- Clauset, A., Shalizi, C. R. & Newman, M. E. J. Power-law distributions in empirical data. *SIAM Review* **51**, 661 (2009).

*Each reference should be verified directly, and the results of an independent literature search on granular flow networks added, before submission.*
