# MAGNETO-GRID — Technical Audit and Feasibility Validation

### Conducted before any proposal rewrite, per instruction

**Date:** 28 August 2026
**Scope:** Every mechanism, assumption, and claimed effect in MAGNETO-GRID v2, audited from physics, electromagnetics, mechanics, materials, electronics, thermal, structural, safety, measurement, and experimental-design perspectives.
**Standard applied:** nothing is preserved because it sounds impressive.

**Epistemic tags used throughout:**
- **[EST]** — established science, textbook or well-replicated literature
- **[EST-EST]** — engineering estimate from established principles, order-of-magnitude reliable
- **[ASSUM]** — assumption requiring experimental verification before it can be relied on
- **[UNVERIFIED]** — claim I cannot check and neither should you, without doing the work

---

## Part A — Audit Verdicts at a Glance

| # | Item | Verdict | Action |
|---|---|---|---|
| A1 | No load-redistribution mechanism (v1) | **Was fatal** | Fixed by gravity-driven conserved flux |
| A2 | Square-grid topology on an incline | **Fatal as written** | Half the edges have zero drive. Rotate 45° |
| A3 | Steel pole pieces cause bead–wall adhesion | **Serious** | Mechanism is mixed, not pure cohesion. Reframe the claim |
| A4 | Granular electrical conductance as primary sensor | **Serious — replace** | Too fragile for an ATL lab. Use IR beam-break |
| A5 | 30 edges, 120 wire runs, 4-month build | **Not buildable** | Reduce to 12 edges |
| A6 | Bead budget / no recirculation | **Serious** | Trial exhausts supply. Add auger lift |
| A7 | Junction occlusion inverting the result | **Serious, unresolved** | Go/no-go test required before fabrication |
| A8 | B ≈ μ₀NI/g field prediction | **Unreliable** | Fringing derates 2–4×. Must measure |
| A9 | Cox proportional-hazards assumption | **At risk** | Queue memory breaks it. Pre-register fallback |
| A10 | Power, thermal, structural, safety | **Sound** | No changes needed |

Items validated as correct are in Part B; failures and required redesigns in Part C.

---

## Part B — Mechanisms That Survive Audit

### B1. Clogging regime selection — VALID

**What should happen.** For a constriction of width $W$ passing particles of diameter $d$, the aperture ratio $R = W/d$ determines whether flow is permanent or intermittent. Below $R \approx 2$–3 clogging is near-certain; above $R \approx 5$ flow is essentially permanent; between them, the number of particles $s$ passing before an arch forms is approximately geometrically distributed with a finite, tunable mean $\langle s\rangle$. **[EST]**

**Why.** An arch requires a mutually stabilising ring of particles spanning the aperture. The probability that a random configuration of arriving particles forms such a ring falls steeply with the number of particles needed to span. Because each arriving particle presents an independent opportunity, the process is memoryless and $s$ is geometric. **[EST]**

**Governing relationship.** $P(s > n) = (1-p)^n$, $\langle s\rangle = 1/p$, $p = p(R, \text{friction}, \text{cohesion})$.

**Chosen values.** $d = 1.588$ mm, $W = 5.50$ mm → $R = 3.46$. Sits in the intermittent regime by design.

**Measurable at school scale?** Yes. $\langle s\rangle$ in this regime is of order 10²–10³ particles, so a single corridor produces a clog every few seconds — countable by eye, camera, or beam-break. **[EST-EST]**

**What could prevent it.** Humidity-driven cohesion, electrostatic charging, or wall roughness shifting the effective $R$. All are controlled (§C6).

**Verdict: VALID. Retain.**

---

### B2. Quasi-2D confinement — VALID

$H/d = 2.00/1.588 = 1.26$. Greater than 1 so particles pass; below ~1.5 so they cannot stack or tilt out of plane. **[EST]** This keeps the packing a monolayer, makes optical observation unambiguous, and makes linear bead density calculable.

**Verdict: VALID. Retain.**

---

### B3. Magnetic Bond number scaling — VALID IN PRINCIPLE, MAGNITUDE UNCERTAIN

**What should happen.** A soft-ferromagnetic sphere in an applied field acquires an induced moment; neighbouring magnetised spheres interact, adding a cohesive (or repulsive, depending on geometry) force that modifies clogging propensity.

**Governing equations. [EST]**
For $\mu_r \gg 1$ and below saturation, $m \approx 3VH$ with $V = \tfrac{\pi}{6}d^3$.
Head-to-tail dipole force at contact: $F_{\text{dip}} = \dfrac{3\mu_0 m^2}{2\pi d^4}$.
Magnetic Bond number: $\lambda = F_{\text{dip}} / m_{\text{ball}}g$. Since $m \propto H \propto B$, **$\lambda \propto B^2$**.

**Saturation check. [EST]** Demagnetising factor for a sphere is $1/3$, so $M \approx 3H$ holds until $B_0 \approx M_s/3 \cdot \mu_0 \approx 0.7$ T. Operating range is ≤ 25 mT — a factor of ~30 below. Linear regime is safe.

**Estimated magnitudes. [EST-EST]** With $V = 2.1\times10^{-9}\ \mathrm{m^3}$ and ball weight $1.64\times10^{-4}$ N:

| $B_0$ | $\lambda$ |
|---|---|
| 5 mT | 0.36 |
| 10 mT | 1.4 |
| 20 mT | 5.7 |

**Measurable?** Yes — $\lambda \sim 1$ at 10 mT means magnetic force comparable to weight, which will visibly alter clogging. **[EST-EST]**

**Critical caveat. [ASSUM]** These numbers treat beads as isolated point dipoles in a uniform field. Real beads sit in near-contact chains adjacent to high-permeability walls, where local field concentration and image effects are significant. **The $B^2$ scaling should hold; the specific mT values could be off by a factor of 2–3 in either direction.** They are targets for calibration, not predictions to design around.

**Verdict: SCALING VALID. Absolute values require measurement. Retain with explicit calibration step.**

---

### B4. Conserved-flux redistribution via queue backfill — VALID

**What should happen.** Beads flow source→sink under gravity. When a corridor arches, arriving beads queue against the arch; the queue front propagates upward to the junction; the junction then delivers full flux to the alternate branch.

**Why it must happen. [EST]** Mass conservation. No bead moves uphill; the compaction front moves against the flow while individual particles only decelerate and stop.

**Governing relation, parameter-free. [EST-EST]**
Linear bead density $n_{\text{lin}} = \dfrac{W\phi_{2D}}{\tfrac{\pi}{4}d^2} = \dfrac{5.5 \times 0.80}{1.980} = 2.2\ \text{beads mm}^{-1}$

$$\tau_{\text{fill}} = \frac{n_{\text{lin}}\,x}{\Phi_A}$$

**This is the strongest single element of the project**: a quantitative prediction with *no free parameters*, both variables directly measurable. Plotting $\tau_{\text{fill}}$ against $x/\Phi$ should give slope 2.2 mm⁻¹.

**Verdict: VALID, and the best available validation test. Elevate to a primary result.**

---

### B5. Acoustic-confound rejection by timescale — VALID

Longitudinal sound speed in acrylic ≈ 2700 m s⁻¹ **[EST]**; across a 250 mm board, transit ≈ 0.09 ms. Cascade fronts are rate-limited by $\tau_{\text{fill}} \approx 0.04$–2 s. **Separation: three to four orders of magnitude, with a mechanistic explanation for the slow number.** Any correlated event under 1 ms is structural by definition.

Reinforced by non-contact magnetic actuation: no transducer touches the chassis at the perturbation site, so there is no acoustic source to begin with.

**Verdict: VALID. This confound is genuinely solved.**

---

### B6. Constant-head source via Janssen saturation — VALID

**What should happen.** A granular column's basal pressure saturates with depth because wall friction carries the excess load; discharge rate therefore becomes independent of fill height beyond a few container widths. **[EST — this is why an hourglass keeps time.]**

**Consequence.** A header reservoir maintained between $h_{\min}$ and $h_{\max}$ delivers stationary $\Phi_{in}$ without precise level control. This is more robust than rate-metering and requires no feedback loop.

**Verdict: VALID. Replaces the metering-wheel-as-flux-controller design, which was wrong (§C7).**

---

### B7. Power, thermal, structural, safety — SOUND

**Coil power. [EST-EST]** 12 coils × ~1.2 W = 14.4 W worst case, all energised. A 12 V 3 A supply is ample. Copper resistance drifts ~0.4%/°C, which is why constant-current drive is specified.

**Thermal.** 1.2 W in a coil with ~15 cm² surface area gives a modest steady-state rise (order 15–25 °C above ambient) **[EST-EST]**. No forced cooling needed; a thermal cutout is prudent, not essential.

**Structural.** Total moving mass (board + beads) under 2 kg. NEMA-17 with a belt reduction is heavily over-specified for this — good, since margin absorbs design error.

**Safety.** Excitation is low-voltage DC. Fields ≤ 25 mT locally, falling below 1 mT within ~10 cm **[EST-EST]** — far below any exposure concern, but a pacemaker notice is still appropriate. The real hazards are mechanical: 1.588 mm steel spheres are an eye and inhalation risk, and the rotating axis needs a guard.

**Verdict: SOUND. No redesign needed.**

---

## Part C — Failures, Impossibilities, and Required Redesigns

### C1. Square-grid topology does not flow — FATAL AS WRITTEN

**The error.** On an inclined plane, drive on a corridor scales as $\cos\alpha_e$, where $\alpha_e$ is the angle between corridor axis and downhill. A 4×4 square grid has **half its edges perpendicular to downhill** — those carry zero net driving force and will not flow at all.

The proposal specified exactly this for topology T1. As written, T1 is inert.

**Fix.** Rotate every lattice 45° into a diamond orientation. Every edge then sits at $\alpha = \pm45°$ with uniform drive $\cos 45° = 0.707$.

**New constraint:** $|\alpha_e| = 45° \pm 5°$ for every corridor in every insert. Any layout violating this is unusable regardless of its graph-theoretic appeal.

**Second-order consequence.** Junctions must drain, not store. Angle of repose for steel spheres ≈ 25–30° **[EST]**, so run inclination must satisfy $\theta \gtrsim 35°$. **Working tilt range narrows from 20°–60° to 35°–55°.**

**Third-order consequence.** Combined with matched $|V|$ and $|E|$, downhill-directedness, and draining junctions, the constraint set is demanding. **A degree-8 hub is probably not constructible** — eight corridors converging within 45° of downhill, all draining, without mutual occlusion, at 14 mm chamber scale. Cap maximum degree at 4 and state the geometric reason.

---

### C2. Steel pole pieces cause bead–wall adhesion — MECHANISM IS MIXED

**What I claimed.** Rails flanking each corridor act as pole faces, producing a transverse field that induces interparticle cohesion.

**What will actually happen. [EST]** A ferromagnetic sphere near a high-permeability surface experiences an image-dipole attraction toward that surface, plus a gradient force $F = \nabla(\mathbf{m}\cdot\mathbf{B})$ concentrated at pole-face edges. In a corridor only 3.46 beads wide, **every bead is near a rail.** All of them get pulled sideways against the walls.

**Consequence.** Increasing $B$ increases wall normal force, hence wall friction, hence clogging propensity — *in addition to* interparticle cohesion. The control parameter is a **mixture** of two mechanisms, not the pure cohesion the proposal implies.

**Is this fatal?** No — but the claim must change. The project does not need to isolate the microscopic mechanism. It needs **monotonic, reproducible, calibrated, per-edge control of clogging propensity**. A mixed mechanism delivers that.

**Required reframing.** Do not claim "we tune interparticle cohesion." Claim: *"applied field monotonically controls edge clogging capacity $c_e$ through a combination of interparticle cohesion and magnetically enhanced wall friction; we calibrate the combined effect and do not attempt to separate the contributions."* That is honest, defensible, and sufficient.

**Optional diagnostic** (elevates the project if it works): build two otherwise-identical corridors, one with steel rails and one with brass rails plus an external field, and compare $\langle s\rangle(B)$. The difference isolates the wall-adhesion contribution. This is a genuine, publishable-shaped sub-result.

**New risk. [ASSUM]** Wall adhesion may be *too* strong — beads could pin to walls and fail to release at reset. Mitigation: AC degauss ramp (50 Hz decaying over 3 s) plus tapping; cap operating field at whatever level still permits reliable clearing. **Must be tested in Track A before committing to the full build.**

---

### C3. Granular electrical conductance is the wrong sensor for an ATL lab — REPLACE

I recommended this earlier. On audit, I'm overturning it.

**Why it fails at school-lab scale.**
- Contact resistance in granular media spans several decades and is strongly non-stationary **[EST]**
- It is sensitive to humidity, oxide films, and surface contamination **[EST]**
- Above ~0.3–0.4 V per contact, oxide breakdown and microwelding (Branly effect) produce irreversible jumps **[EST]** — which is why the 50 mV limit existed
- Mitigating all of this needs 12 transimpedance amplifiers, autoranging, guarded switching, shielding, I–V verification protocols, and humidity control
- **Even done perfectly, the output is a noisy proxy for a quantity we can measure directly**

**Replacement: infrared through-beam sensors.**

An IR LED above the channel and a phototransistor below, beam passing vertically through the 2.0 mm channel. Steel beads are opaque; a bead in the beam blocks it.

```
        IR LED (in lid)
             ↓
   ═══════════════════════   lid
        ○  ●  ○  ○           beads in corridor
   ═══════════════════════   base
             ↓
      phototransistor
```

**Three-state classification, directly and digitally:**

| Beam signal | State |
|---|---|
| Chopping (pulses) | **FLOWING** — chop rate ∝ flux |
| Blocked continuously > 200 ms | **CLOGGED** |
| Clear continuously | **STARVED** |

**Why this is better on every axis:**

| | Conductance | IR beam-break |
|---|---|---|
| Channels needed | 12 TIA + autoranging | 24 LED/phototransistor pairs |
| Cost | ~₹1,500 | ~₹300 |
| Analogue front-end | Complex, guarded | Comparator (LM339) |
| Output | Noisy analogue, decades of range | Clean digital pulses |
| Branly effect | Must be actively prevented | **Does not exist** |
| Humidity sensitivity | High | None |
| Electrode fabrication | Required | None |
| Kapton lining of rails | Required | **No longer required** |
| Flux measurement | Indirect proxy | Direct particle counting |

**Timing check. [EST-EST]** Bead transit at ~0.12 m s⁻¹ over 1.588 mm ≈ 13 ms → chop frequency ≤ ~75 Hz per lane. A phototransistor plus comparator resolves this with enormous margin.

**One design detail:** a single beam samples one lateral lane of a 3.46-bead-wide corridor, so a bead could pass beside it. Use **two beams per corridor** at ~1/3 and ~2/3 width. Flux is then a calibrated sampled rate — calibrate against video bead-counting once, then use the beams.

**What is lost.** The Holm contact-resistance force estimate ($\hat F \propto g^3$) disappears. This was always a secondary, fragile result. If wanted, it can be done as a standalone bench calibration on a single corridor with a multimeter — outside the main experiment, where its noise cannot contaminate anything.

**Verdict: REPLACE. This is the single largest feasibility improvement in the audit.**

---

### C4. Thirty edges is not buildable — REDUCE TO TWELVE

**Honest labour estimate for 30 edges. [EST-EST]**

| Task | Unit time | × 30 |
|---|---|---|
| Wind and terminate coil | 25 min | 12.5 h |
| Fabricate and align magnetic circuit | 20 min | 10 h |
| Install and align 2 sensor pairs | 15 min | 7.5 h |
| Wire, test, debug channel | 20 min | 10 h |
| **Subtotal** | | **~40 h** |

Plus chassis, three inserts, source/sink, recirculation, reset mechanism, firmware, and calibration — realistically 120–180 hours total for one student alongside school. In an October–February window that is 8–12 hours per week with zero slack for failure. **Any subsystem needing a second iteration blows the schedule.**

**Reduce to 12 edges, $|V| = 9$.** Build labour drops to ~16 h for the per-edge work. Three matched topologies remain constructible:

| Insert | Structure | Character |
|---|---|---|
| **T1 Redundant** | Diamond lattice, degree 2–4, many parallel source–sink paths | High redundancy |
| **T2 Bottleneck** | Same $|V|,|E|$, all paths cross 2 shared edges | Low redundancy |
| **T3 Heterogeneous** | Same $|V|,|E|$, degree distribution skewed (max degree 4) | Tests flux concentration |

**Is 12 edges scientifically sufficient?** For the primary question — which redistribution abstraction the physics obeys — yes. Flow-conservation and betweenness models already produce *different* vulnerability rankings on a 12-edge directed lattice, which is all H4 requires.

**What is lost.** Avalanche-size distributions span < 1 decade. **Therefore: make no power-law or criticality claims.** This was already flagged; at 12 edges it becomes absolute. De-emphasise avalanche statistics entirely and let H2/H3/H4 carry the project.

---

### C5. Bead budget and recirculation — REQUIRED ADDITION

**The problem. [EST-EST]** Corridors must run congested to clog, so $\Phi_{in}$ is set by corridor capacity, not by choice. Estimating dense-flow velocity as $v \approx \sqrt{g_{\text{eff}}(W - kd)}$ with $g_{\text{eff}} = g\sin40°\cos45° \approx 4.5\ \mathrm{m\,s^{-2}}$ and $(W-kd) \approx 3.1$ mm gives $v \approx 0.12\ \mathrm{m\,s^{-1}}$, hence $\Phi \approx n_{\text{lin}} v \approx 260\ \mathrm{s^{-1}}$ free-discharge. In the clogging regime, time-averaged flux will be lower — plausibly 50–150 s⁻¹ — **but this is a factor-of-five uncertainty and must be measured, not assumed.**

At 100 s⁻¹ over a 60 s trial, 6,000 beads pass to the sink. Network storage is only 12 × 55 = 660 beads. **Without recirculation the source empties mid-trial and the experiment ends by exhaustion rather than by cascade.**

**Solution: 3D-printed auger lift.** A helical screw in an acrylic tube, sink → header, driven by an N20 gearmotor.

**Capacity check. [EST-EST]** Auger 18 mm bore, 15 mm pitch → swept volume 3,810 mm³/rev; at 40% fill and bead volume 2.1 mm³, that's ~725 beads/rev. **At just 10 rpm this delivers ~120 beads s⁻¹** — comfortably above requirement, with the motor loafing. Cost ≈ ₹600.

**Consequence:** bead population needs only ~2,500 (network storage + header + auger + transit), not 15,000. Saves ~₹5,000 and makes trial length independent of bead count.

**Also required:** an overflow return from header top to sink, so that when the network fully blocks, the header level stays bounded and the **upstream boundary condition remains constant throughout the trial**. Without it, late-cascade dynamics run under different conditions than early-cascade dynamics and timing data is not comparable within a trial.

---

### C6. Junction occlusion — UNRESOLVED, GO/NO-GO

**The risk.** If a backfilling corridor spills into the junction and obstructs the mouth of its sibling, a clog in A **starves** B instead of loading it — the exact inverse of the primary hypothesis, presenting as a convincing cascade while being a geometry artefact.

**Status: I cannot resolve this analytically.** It depends on junction geometry, local packing, and bead–wall friction in a regime where I would be guessing. **[ASSUM]**

**Mitigations to build in:**
- Junction chamber reduced from 22 mm to ≈ 14 mm (2.5 $W$) — large chambers act as reservoirs, which is what causes this
- A dividing lip between branch mouths so a backed-up A cannot geometrically reach B's entrance
- Run inclination ≥ 35° so junctions self-drain

**Required test, before any insert is fabricated:** build the Y-junction rig with **two interchangeable junction geometries** and compare directly. One extra laser-cut part. If both occlude, the architecture is wrong and must change — and finding that out in September costs a week rather than a season.

**This is the single highest-risk unresolved item in the project.**

---

### C7. Metering wheel as flux controller — WRONG, CORRECTED

I previously specified a rotary metering wheel running at constant rate during trials. **This would break the physics.** Clogging requires dense, congested flow; a metered stream well below gravitational capacity travels as dilute independent particles that pass through without arching.

**Correction:** the metering wheel maintains **header level**, not flux. Flux is set by the network under constant head (§B6). The wheel becomes a level-maintenance device with an optical high-limit cutoff to prevent jamming against a full header.

---

### C8. Field prediction is unreliable — CALIBRATE, DO NOT DESIGN AROUND

$B \approx \mu_0 NI/g$ assumes infinite core permeability and no fringing. Here the gap is 5.5 mm while pole-face height is only 2.0 mm — a 2.75:1 ratio at which flux bulges substantially rather than crossing uniformly. **[EST]**

**Realistic derating: 2–4×.** To achieve 15 mT actual, expect to need 130–260 A-turns rather than the ideal 66. Specify $N = 400$, $I$ up to 0.6 A, and **select the five operating field levels from a measured $B$-vs-$I$ curve**, not from the formula.

Three SS49E Hall sensors on a simple jig suffice for field mapping and crosstalk characterisation — **per-edge Hall monitoring (30 sensors) is deleted** as unnecessary complexity at 12 edges.

---

### C9. Statistical assumptions — ONE AT GENUINE RISK

Single-constriction clogging is memoryless, which justified the hazard-rate formalism. But at network level the system carries state in queue lengths $n_e(t)$, so an edge's hazard depends on accumulated history. **[EST-EST]**

**Consequences:**
- Covariates must be **time-varying**, not fixed
- The proportional-hazards assumption may fail outright
- **Pre-register the fallback** (accelerated failure time, or discrete-time hazard with lagged covariates) so that switching does not look like post-hoc test-shopping

**One benefit:** Cox's time-varying risk set handles *starved* edges natively — an edge with $\Phi_e = 0$ has zero hazard and drops out of the risk set, then re-enters if flux returns. This correctly excludes edges that were never at risk, which a naive cascade-size ratio would miscount as survivors.

---

### C10. Secondary error sources — CONTROLLED, NOT ELIMINATED

| Source | Magnitude | Mitigation |
|---|---|---|
| **Remanence** (52100 is through-hardened, retains magnetisation) **[EST]** | Would create trial-to-trial history dependence | AC degauss ramp in every reset; verify optically at zero field |
| **Electrostatics** (steel on acrylic charges triboelectrically; comparable to gravity at 1.6 mm scale) **[EST-EST]** | Day-to-day drift | 40–60% RH maintained and logged (DHT22); antistatic treatment |
| **Humidity → capillary bridges** | Increases cohesion independently of field | Logged as covariate; included in models |
| **Corridor width tolerance** | Laser kerf ±0.15 mm = ±2.7% of $W$ | Define $W$ by precision-ground spacer stock (±0.02 mm), not by cut slot |
| **Wear / bead surface change over 360 trials** | Unknown **[ASSUM]** | Re-run baseline calibration at start, middle, end; report drift |

---

## Part D — What the Audit Changes

**Deleted:** granular conductance sensing, 12 transimpedance amplifiers, autoranging, guarded switching, I–V verification protocol, Kapton rail lining, 30 per-edge Hall sensors, 18 of the 30 edges, metering-wheel flux control, all power-law and criticality claims.

**Added:** IR through-beam sensing (24 channels), auger recirculation, constant-head header with overflow return, junction dividing lip, 45° lattice rotation, $|\alpha_e|$ constraint, degauss ramp, pre-registered statistical fallback.

**Reframed:** the control-parameter claim, from "tunes interparticle cohesion" to "monotonically and reproducibly tunes edge clogging capacity by a calibrated mixed mechanism."

**Net effect on cost:** ₹19,900 → ≈ ₹12,000.
**Net effect on build labour:** ~150 h → ~70 h.
**Net effect on scientific validity:** improved. The deleted subsystems were the noisiest and most artefact-prone; the added ones are simpler and more directly measure the quantities of interest.

**Unresolved and gating:** junction occlusion (C6) and wall-adhesion release (C2). Both are answerable in Track A for the price of one week and one extra laser-cut part. Neither should be discovered in January.
