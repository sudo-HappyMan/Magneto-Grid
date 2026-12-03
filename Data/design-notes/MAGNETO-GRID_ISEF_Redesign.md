# MAGNETO-GRID — Grand Award Redesign Panel Report

**Reviewed document:** MAGNETO-GRID Research Proposal (55 sections, ~38,000 characters)
**Review date:** 28 August 2026
**Panel framing:** PHYS / MATS grand-award perspective + veteran ISEF mentor

---

## 0. Executive Summary — Read This First

Three things before the technical body.

### 0.1 Your proposal has one structural flaw that will end the interview

**There is no physical load-redistribution mechanism.** This is not a Phase 3 confound; it is a missing causal link at the centre of the design.

A cascade requires that when edge $e_i$ degrades, some *conserved physical quantity* is forced onto edge $e_j$, raising $e_j$'s probability of failure. In your current design, the perturbation is a localized vibration burst $\Gamma$ applied at $e_i$. Ask the question a judge will ask:

> *When edge $e_i$ jams, what physical quantity increases at edge $e_j$?*

Nothing does. Vibration at $e_i$ does not load $e_j$. The only way energy reaches $e_j$ is by travelling through the chassis or through the granular medium as an acoustic disturbance — which is precisely the confound you identify in Phase 3.1 and cannot eliminate, because in the current architecture **it is the only available propagation channel**. Your "cascade" and your fatal confound are the same physical process. Section 20 defines a cascade operationally by temporal ordering, which does not rescue this: temporal ordering is exactly what a decaying acoustic wavefront also produces.

The fix is in §4.2 below and requires one change of concept, not a rebuild: **make the network carry a conserved flux.** Tilt the board, add a source and a sink, and let ballotini flow through the corridors under gravity. Now flux conservation at each node is Kirchhoff's law made of steel balls: clogging $e_i$ *forces* its flux onto the parallel paths, raising their clogging hazard, and cascade propagation is guaranteed by mass conservation rather than hoped for. As a bonus, the perturbation becomes magnetic — non-contact — which deletes the acoustic confound by construction instead of controlling for it.

### 0.2 You have misread the ISEF rubric, and it changes your strategy

Your brief lists "Presentation & Mathematical Rigor (35)." The official Society for Science criteria are confirmed as: <cite index="4-1">Research Question (10), Design and Methodology (15), Execution: Data Collection, Analysis and Interpretation (20), Creativity (20)</cite>, and Presentation (35). But <cite index="3-1">the Presentation section is the interview — it is the judges' opportunity to interact with finalists and evaluate their understanding of the project's basic science and the interpretation and limitations of the results</cite>. <cite index="11-1">Considerable emphasis is placed on two areas, Creativity and Presentation, especially the Interview section.</cite>

So: **35% of your score is you talking, not your mathematics.** Mathematical rigour is worth 5 points, inside Execution ("appropriate application of mathematical and statistical methods"). A proposal this dense in LaTeX is optimising the 5-point line item while the 35-point line item is untouched. Also note <cite index="8-1">judges are told the physical display is secondary to the student's knowledge, and to look for laboratory work rather than gadgeteering</cite> — a warning that cuts both ways for a hardware-heavy project.

Related: the award is called **Best of Category**, not "Best-in-Category," and there is no published 95+ threshold. Scores are normalised and Grand Awards come out of panel deliberation. "Score 95+" is an unachievable target because it isn't a real object. The achievable target is: *no judge can break the project in cross-examination.* That is what the rest of this document optimises.

### 0.3 Your timeline is misaligned with the only pathway that matters

Your Section 51 lays out 26 weeks. Starting today that ends in late February 2027. But the route from India to ISEF runs through IRIS: <cite index="13-1">since 2006, IRIS has been India's gateway to Regeneron ISEF, and top IRIS National Fair winners are selected to represent India</cite>. Critically: <cite index="13-1">the registration and submission window for IRIS 2026–27 is 1 August 2026 to 3 October 2026 — the only window, with no extensions — and Regeneron ISEF 2027 runs at the Los Angeles Convention Center from 8–14 May 2027</cite>.

**You have roughly five weeks to submit a synopsis.** Also note <cite index="18-1">research data cannot be more than 12 months old</cite>, and <cite index="17-1">projects must be substantiated with data collected from experimentation</cite>.

This forces a two-track plan (§4.7). Track A is a three-edge minimal demonstrator producing real data by ~26 September, which is what you submit. Track B is the full apparatus, built between October and February for the national fair and ISEF itself. Attempting the full 26-week plan sequentially means you miss the submission window entirely and lose a year.

---

## Phase 1 — Category Selection and Narrative Positioning

### 1.1 Rubric-by-rubric evaluation

Two of your four candidate categories are not real ISEF categories as you've named them. There is no "Physical & Unconventional Computing" subcategory under Systems Software, and Complex Systems is not a Mathematics subcategory. Naming a category incorrectly on the entry form is a small thing that signals unfamiliarity.

| Category | Fit | Assessment |
|---|---|---|
| **PHYS** — Physics & Astronomy (Condensed Matter) | **Strong** | Jamming, clogging, force chains, avalanche statistics, and driven granular flow are core soft-matter physics. Judges will know Liu–Nagel, Zuriguel, and the clogging literature. Your dimensionless control parameters ($W/d$, magnetic Bond number, $\Gamma$) are the native language of this panel. |
| **MATS** — Materials Science | Moderate | Viable if the magnetorheological composite itself were the object of study. It is not — the material is a means. You would be scored against people who characterised a material. |
| **EBED** — Embedded Systems | Weak–moderate | EBED judges want the *instrument* to be the contribution. Your instrument is excellent but the claims are physical. You would win on execution and lose on research question. |
| **SOFT** — Systems Software | **Avoid** | These judges evaluate software architecture, algorithms, complexity. Your device is hardware; your software is a logistic regression. This is the worst available fit despite the "physical computing" framing. |
| **MATH** — Mathematics | **Avoid** | Expects proofs and formal results. An empirical apparatus with no theorem will be scored as applied work in a pure-maths room. |

### 1.2 Recommendation: PHYS, entered as a *science* project, not an engineering project

ISEF applies <cite index="7-1">different criteria for science and engineering, with engineering using "Research Problem — description of a practical need or problem to be solved," "Execution: Construction and Testing," and "Creativity & Potential Impact"</cite>. Your work is hypothesis-driven, not need-driven. Enter as science. If you enter as engineering you will be asked "what practical need does this solve?" and the honest answer — *none yet* — costs you 10 points immediately.

### 1.3 The competitive-edge argument

PHYS at ISEF is dominated by computational astrophysics, ML-on-telescope-data, and theory write-ups. **A benchtop condensed-matter experiment with 500 physical trials, a calibrated instrument, and a measured hazard function is rare in that room.** Your differentiator is not novelty of concept; it is that you *actually built and measured something* in a field where most entrants analysed someone else's dataset. Lead with that.

### 1.4 Narrative angle for the PHYS panel

Do not open with physical computing. Open with physics:

> "Clogging in a single constriction is well characterised. Nobody has measured what happens when constrictions are wired into a network and the flux they carry is conserved. I built a granular flow network where I can tune each edge's clogging propensity magnetically, and I measured whether clogs cascade — and whether the cascade follows a betweenness rule or a flow rule."

That is a physics question with a physics answer. The computing angle is the *discussion section*, offered when a judge asks about implications — never as the opening claim. See §3.2 for why.

---

## Phase 2 — Hardware Grounding

Everything below is buildable in an ATL lab. Costs in INR, sourceable from Robu, Robocraze, ElectronicsComp, and local bearing suppliers.

### 2.1 Particles — and a control you are currently missing

Replace "steel particles mixed with nonconductive particles" (§11) with a single specified, monodisperse population.

**Primary medium: AISI 52100 chrome steel bearing balls, d = 1.588 mm (1/16″), grade G100.**
Sphericity ±2.5 µm, ρ = 7810 kg/m³, E = 210 GPa. Conductive, ferromagnetic, and cheaper and more monodisperse than anything you can 3D-print or buy as craft beads (~₹400 per 1000 from any bearing supplier).

**The control you need: AISI 316 stainless balls, same diameter, same grade.**
ρ = 7980 kg/m³ (2% difference — negligible), similar conductivity class, similar contact mechanics — but *paramagnetic*. This is a nearly perfect matched control: geometry, mass, and electrical readout held constant, magnetic response removed. Your current "Control A — no magnetic field" turns off the field but leaves the particles magnetic and possibly remanent. The 316 control is strictly better and costs ₹600.

**Remanence — an error source you list (§41) but do not solve.** Through-hardened 52100 has meaningful coercivity; after a field pulse, chains persist. Either:
- (a) specify annealed low-carbon steel or nickel-plated soft-iron shot (lower remanence, worse sphericity), or
- (b) keep 52100 and add an **AC degauss ramp** to the reset: drive each coil at 50 Hz with amplitude decaying exponentially to zero over 3 s. Verify with a fluxgate or by measuring residual chain formation optically.

Recommend (b). Cheaper, and a judge will be pleased you knew degaussing was required.

**Electrostatics.** Steel on acrylic triboelectrically charges. At 1.6 mm scale this competes with gravity. Mitigation: maintain 40–60% RH (log it with a DHT22), apply antistatic spray to acrylic surfaces, and ground the medium through the low-side measurement electrode. Report the humidity log; unexplained day-to-day drift in granular experiments is very often humidity.

### 2.2 Corridor geometry — exact numbers

Your §11 gives "1–1.5 mm" and "shallow enough." That is hand-waving and a judge will catch it. Here are the numbers and the physics that sets them.

**Aperture ratio.** Clogging in a constriction is governed by $R = W/d$. For $R \gtrsim 5$ flow is essentially permanent; below $R \approx 2$–3 clogging is near-certain. The interesting regime — where the mean number of particles passing before a clog, $\langle s \rangle$, is finite, large, and *tunable* — sits at $R \approx 3$–4.

$$W = 5.5\ \text{mm} \quad\Rightarrow\quad R = W/d = 3.46$$

**Depth.** Quasi-2D requires $1 < H/d < 1.5$: greater than $d$ so balls pass, less than ~$1.5d$ so they cannot stack or tilt out of plane.

$$H = 2.0\ \text{mm} \quad\Rightarrow\quad H/d = 1.26$$

Use 2 mm cast (not extruded) acrylic for the channel layer.

**Corridor length.** $L = 25$ mm (≈ 16 particle diameters) — long enough for a chain, short enough for a low-reluctance magnetic circuit (§2.3) and low coil power.

**Construction — do not rely on laser kerf for the critical dimension.** Laser-cut acrylic has taper and a heat-affected zone; tolerance is ±0.15 mm, which is ±2.7% of $W$ — enough to make edges systematically different from each other, which would confound topology with geometry. Instead:

```
   CROSS-SECTION (not to scale)

   ┌─────────────────────────────────────┐  3 mm clear acrylic lid
   │                                     │
   │  ▓▓▓         ○ ○ ○ ○ ○         ▓▓▓  │  ← 2.0 mm channel layer
   │  ▓▓▓  ←5.5mm→               ▓▓▓    │     defined by SPACER STRIPS,
   │  ▓▓▓         Kapton liner    ▓▓▓   │     not by a cut slot
   └─────────────────────────────────────┘
   ┌─────────────────────────────────────┐  6 mm acrylic base
   ▓▓▓ = 3 mm mild-steel rail (pole piece), 25 µm Kapton faced
   ○   = 1.588 mm chrome steel ball
```

Define $W$ by the **spacer thickness** (precision-ground steel rail stock, ±0.02 mm) rather than by a cut slot. Bond rails to the base with cyanoacrylate against a jig. This is a 10× tolerance improvement for zero extra cost, and it is the kind of detail that separates a 15/15 Design score from a 10/15.

**Fasteners must be non-magnetic.** Nylon or brass M3 only. Steel bolts near the corridors will distort your field map and you will spend a week chasing the artefact.

### 2.3 Magnetic control — dissolving the "contradiction"

Your Phase 2.2 asks how a global field can be homogeneous while also being edge-specific. **The premise is wrong, and saying so is the strongest available answer.**

You do not need spatial homogeneity. You need **edge-to-edge field equality** — every corridor experiences the same local field magnitude when commanded to. That is a much weaker and much cheaper requirement, and it is achieved by giving every edge its own closed magnetic circuit.

**Architecture: one magnetic circuit per edge, transverse field, steel rails as pole pieces.**

```
   PLAN VIEW OF ONE EDGE           SIDE VIEW (magnetic circuit)

   node          node                    ▓▓▓ rail A ▓▓▓
    ( )══════════( )                          ║ gap = 5.5 mm
     ║  corridor  ║                      ▓▓▓ rail B ▓▓▓
   ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓  rail A                  ║
   ░░░░ beads ░░░░░░                     ╔════╩════╗
   ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓  rail B            ║  YOKE   ║ ← coil wound here
     ║            ║                      ╚═════════╝  (under baseplate)
    [E1]        [E2]  electrodes
```

The two rails flanking a corridor are the pole faces; they join beneath the baseplate through a mild-steel yoke carrying the coil. Flux path: coil → yoke → rail A → across the 5.5 mm gap *through the bead bed* → rail B → yoke. The circuit is closed and short, so stray field outside the corridor falls as a quadrupole and neighbouring edges are separate magnetic circuits.

**Coil specification.** With a high-permeability path, reluctance is gap-dominated: $B \approx \mu_0 N I / g$.

Target $B = 15$ mT, $g = 5.5$ mm:
$$NI = \frac{B g}{\mu_0} = \frac{0.015 \times 0.0055}{1.257\times10^{-6}} = 66\ \text{A-turns}$$

Choose $N = 200$ turns of 0.3 mm enamelled copper, $I = 0.33$ A.
Wire length ≈ 200 × 50 mm = 10 m → $R \approx 2.4\ \Omega$ → $P = I^2R = 0.26$ W per edge.
**30 edges energised simultaneously: 7.8 W total.** Runs off a 12 V 2 A supply. No cooling required.

Compare this to a Helmholtz pair large enough to cover a 300 mm board at 10 mT, which needs ~2200 A-turns and dissipates 200–300 W. The per-edge architecture is ~40× more power-efficient *and* gives you the locality you wanted. This is the single best engineering decision in the redesign.

**Why 15 mT — the operating window, derived.** For a soft-magnetic sphere with $\mu_r \gg 1$, the induced moment is $m \approx 3VH$ where $V = \tfrac{\pi}{6}d^3 = 2.1\times10^{-9}$ m³. The contact-separation dipole force between two aligned spheres is

$$F_{\text{dip}} = \frac{3\mu_0 m^2}{2\pi d^4}$$

Define the **magnetic Bond number** $\lambda = F_{\text{dip}} / m_{\text{ball}} g$ — cohesion relative to weight. Ball weight = $1.64\times10^{-4}$ N.

| $B_0$ (mT) | $m$ (A·m²) | $F_{\text{dip}}$ (N) | $\lambda$ | Regime |
|---|---|---|---|---|
| 2 | $1.0\times10^{-5}$ | $9.4\times10^{-6}$ | 0.06 | free flow |
| 5 | $2.5\times10^{-5}$ | $5.9\times10^{-5}$ | 0.36 | onset of cohesion |
| 10 | $5.0\times10^{-5}$ | $2.4\times10^{-4}$ | 1.4 | **critical regime** |
| 20 | $1.0\times10^{-4}$ | $9.4\times10^{-4}$ | 5.7 | strong clogging |
| 30 | $1.5\times10^{-4}$ | $2.1\times10^{-3}$ | 13 | permanent jam |

**Operating window: $B \in [2, 25]$ mT, $\lambda \in [0.06, 9]$.** Saturation is irrelevant here — for a sphere the demagnetising factor is 1/3, so $M \approx 3H$ holds until $B_0 \approx 0.7$ T. You are 30× below that, comfortably in the linear regime, which is why $\lambda \propto B^2$ holds cleanly. **Being able to state that your control parameter scales as $B^2$ and having the data to show it is a Grand Award moment.**

**Crosstalk — measure it, don't claim it away.** Do not assert edges are independent. Measure the full crosstalk matrix $\mathbf{M}$, where $M_{ij}$ = field at corridor $j$ centre per unit current in coil $i$. Sweep one coil at a time with an SS49E ratiometric Hall sensor (₹40) on an X-Y jig. This gives a $30\times30$ matrix. Then:

- If $\max_{i \ne j} |M_{ij}/M_{ii}| < 3\%$: declare edges independent, with data.
- If not: **pre-compensate by inversion.** To realise a desired field pattern $\mathbf{b}_{\text{target}}$, drive $\mathbf{i} = \mathbf{M}^{-1}\mathbf{b}_{\text{target}}$. This is the same technique as MRI shimming and magnetic-tweezer calibration.

Publishing a measured crosstalk matrix and inverting it converts your worst vulnerability into your most sophisticated result.

**Two gotchas to pre-empt:**
1. *The rails are conductive and will short your electrodes.* Face them with 25 µm Kapton tape. Magnetically negligible (adds 50 µm to a 5500 µm gap); electrically decisive. Ferrite rails would be better but are hard to source in bar stock.
2. *Gap permeance depends on bead configuration.* The beads have high $\mu_r$, so a packed corridor has lower reluctance than an empty one — meaning **constant current does not mean constant B**. Embed one SS49E in each yoke to monitor flux in real time. This is not just a correction; the yoke flux is a *free second observable* that responds to bead occupancy, and it is immune to the contact-resistance problems that afflict your conductance channel.

### 2.4 The load-flow architecture — the change that makes it a cascade

Your §31 digital model applies a "graph-state redistribution rule." Your physical system has no such rule. This section supplies one.

**Mount the board at an adjustable incline $\theta$ (20°–60°) on a single stepper-driven rotation axis. Add a source hopper at the top node and a sink reservoir at the bottom.** Beads flow source → sink under $g\sin\theta$. Flux is conserved at every junction. That conservation law *is* your redistribution rule, and it is enforced by physics rather than by your code.

Three edge states, distinguished by two independent observables:

| State | Mean conductance $\bar g_e$ | Conductance activity $a_e$ | Optical flux |
|---|---|---|---|
| **FLOWING** | moderate, fluctuating | **high** | high |
| **CLOGGED** | high, steady (loaded arch) | **≈ noise floor** | zero |
| **STARVED** | ≈ 0 | ≈ 0 | zero |

where $a_e(t) = \operatorname{std}(g_e)$ over a rolling 200 ms window. Note that mean conductance *alone* cannot separate CLOGGED from FLOWING — this is a real trap, and the activity statistic is what escapes it. Your current §14 definition $x_e = g_e/g_{e,0}$ would misclassify a clog as a healthy edge.

**The cascade mechanism, now physically necessary.** Clogging at a constriction is well modelled as a memoryless process: the number of particles that pass before an arch forms is approximately geometrically distributed with mean $\langle s\rangle$, which depends on aperture ratio and cohesion. Therefore the clogging **hazard rate** of edge $e$ is

$$\boxed{\ \lambda_e(t) = \frac{\Phi_e(t)}{\langle s\rangle(R,\ \lambda_{\text{Bond}}(B_e))}\ }$$

where $\Phi_e$ is bead flux through $e$. Now the cascade is inevitable and quantitative:

1. Edge $e_i$ clogs (spontaneously, or induced by a magnetic pulse).
2. Flux conservation reroutes $\Phi_i$ onto parallel paths.
3. Those edges' hazard rates rise **in proportion to their new flux**.
4. Time-to-next-clog shortens → cascade.
5. Downstream edges starve; the network disconnects.

This maps exactly onto Motter–Lai: $B_e$ sets $\langle s\rangle$ sets edge *capacity*, precisely as the tolerance parameter $\alpha$ does in the digital model. And because the hazard rate is the physical object, **Cox proportional-hazards regression is not a statistical bolt-on — it is the natural model of the physics.** Your brief guessed at Cox; the redesign earns it.

**The perturbation becomes magnetic, not mechanical.** To initiate a cascade at $e_i$, pulse coil $i$ to 30 mT ($\lambda \approx 13$, certain jam). Magnetic actuation is **non-contact**. There is no acoustic pathway from the actuator to the chassis. Your Phase 3.1 confound is eliminated by design rather than controlled for statistically — a strictly stronger position (see §3.1).

Vibration is demoted to a *global reset/annealing* tool only. Keep the accelerometer; it becomes a veto channel.

### 2.5 Instrumentation

**Excitation — and the failure mode you have not considered.**

Granular contacts are not ohmic. Above roughly 0.3–0.4 V per contact, surface oxide films break down and microwelds form (the Branly coherer effect). Conductance then jumps irreversibly and your "edge degradation signal" is an electrical artefact. Your §41 lists "contact resistance" and "particle oxidation" as error sources without addressing this.

**Solution: constant-voltage excitation at 50 mV total across the corridor.** Even in the pathological case where the entire drop falls across one contact, 50 mV is far below breakdown. Quantitatively safe with no assumptions about how the drop distributes.

Consequences:
- With ~16 contacts in series at 100 Ω–10 kΩ each, $R_{\text{edge}} \approx 1.6$ kΩ–160 kΩ → $I \approx 0.3$–30 µA.
- **Lorentz force check:** $F = ILB$ with $I = 30$ µA, $L = 25$ mm, $B = 20$ mT gives $F = 1.5\times10^{-8}$ N, versus ball weight $1.64\times10^{-4}$ N. **Ratio $\approx 10^{-4}$, distributed over 16 balls.** Negligible, and you can say so with a number.
- **Joule heating check:** $P = V^2/R \le 1.6$ µW per edge. Negligible.

**Verification protocol:** run an I–V sweep from −50 to +50 mV on a static packing before and after every experimental block. Any hysteresis or nonlinearity indicates contact welding; that block is flagged. This is a five-minute test that pre-empts a hard question.

**Signal chain — buffer first, then multiplex.**

The naive design (mux the high-impedance edges, then one amplifier) fails: a 100 kΩ source through a mux with 20 pF settles in $\tau \approx 2$ ms, capping you at ~15 Hz across 30 edges. Instead:

```
per edge:  [50 mV] ──> corridor ──> TIA (switchable Rf: 1k/100k/10M) ──> low-Z voltage
                                          │
30 channels of low-Z ──> 2× CD74HC4067 ──> Teensy 4.1 ADC ──> USB serial ──> PC
```

- **TIAs:** MCP6004 quad rail-to-rail op-amps (low bias current), 8 packages for 30 channels, ~₹40 each. Switchable feedback via CD4066 gives 3-decade autoranging.
- **Muxes:** 2× CD74HC4067 (16:1). Now switching at *low* impedance → settling ~2 µs.
- **ADC/MCU:** Teensy 4.1 (600 MHz, dual 12-bit ADC). Achievable: **30 edges at 1 kHz each** (30 kSPS aggregate). This is 25× faster than the naive design.
- **Hall channels:** 30× SS49E through 2 more CD74HC4067, sampled at 100 Hz.
- **Coil drivers:** 2× PCA9685 (16-ch, 12-bit PWM, I²C) driving IRLZ44N logic-level MOSFETs with 1N4148 flyback diodes.
- **Current regulation:** use *constant-current* drive, not constant-voltage PWM. Coil resistance rises ~0.4%/°C; over a 12-hour run that is a systematic field drift masquerading as a result. Sense with a 1 Ω shunt + INA181, close the loop in firmware.

**Optical:** Logitech C270 or equivalent 1080p webcam overhead at 30 fps, rigidly mounted, with a diffused LED panel. Fixed ROI per corridor. Frame-differenced occupancy gives $q_e(t)$ and optical flux $\Phi_e(t)$ by particle counting at the corridor midpoint. 30 fps is ample — cascade fronts move at cm/s.

### 2.6 Automated reset — the "rotisserie"

Your §37 lists reset *steps* but no *mechanism*, and manual resets cap you at ~160 trials. Automation is what converts your Execution score.

**Single-actuator design.** The whole board is already on a stepper-driven rotation axis (§2.4). Exploit it:

| Step | Action | Time |
|---|---|---|
| 1 | Coils → 0; **AC degauss ramp**, 50 Hz decaying over 3 s | 3 s |
| 2 | Rotate to 200° — beads fall from sink into a return duct feeding the hopper | 4 s |
| 3 | ERM/LRA taps at closed-loop $\Gamma = 3.0$ (ADXL345 feedback), 40 taps, to clear residuals and set a reproducible packing fraction | 8 s |
| 4 | Rotate back to $\theta_{\text{run}}$; hopper gate (SG90 servo) opens; rotary metering wheel admits exactly $N$ beads | 8 s |
| 5 | OpenCV verify: accept iff $|\phi_e - \phi_{\text{target}}| < 0.01$ for all $e$ and $\mathbf{A}_{\text{physical}} = \mathbf{A}_{\text{target}}$; else repeat | 2 s |
| | **Total** | **25 s** |

The closed-loop tapping at fixed $\Gamma$ is the standard granular compaction protocol from the Chicago group's work on reproducible packing — cite it; it signals you read the primary literature.

**Report the reset noise floor.** Run 100 consecutive resets and report $\sigma(\phi_e)$ and the JSD between consecutive blocks of baseline states. This number is the floor beneath every claim in the project (§3.3), and having it is worth more than most of your equations.

### 2.7 Bill of materials (INR)

| Item | Qty | ₹ |
|---|---|---|
| Chrome steel balls 1.588 mm G100 | 3000 | 1,200 |
| 316 SS balls 1.588 mm (control) | 1000 | 600 |
| Cast acrylic 6/3/2 mm sheet | — | 2,500 |
| Mild steel rail stock + yokes | 30 sets | 1,800 |
| 0.3 mm enamelled copper wire | 500 g | 900 |
| MCP6004 quad op-amp | 8 | 320 |
| CD74HC4067 mux | 4 | 400 |
| SS49E Hall sensors | 32 | 1,280 |
| PCA9685 PWM driver | 2 | 500 |
| IRLZ44N MOSFETs | 32 | 640 |
| Teensy 4.1 | 1 | 3,200 |
| NEMA-17 stepper + A4988 + belt | 1 | 1,400 |
| ADXL345, DHT22, ERM/LRA actuators | — | 900 |
| Webcam + LED panel + mounting | — | 2,500 |
| 12 V 5 A PSU, wiring, nylon hardware | — | 1,800 |
| **Total** | | **≈ ₹19,900 (~US$235)** |

Comfortably inside your $400–600 target, with headroom for a spare topology insert.

---

## Phase 3 — Scientific Stress-Testing

### 3.1 The acoustic confound — now solved structurally

With the redesign, four independent lines of defence. Note the hierarchy: (a) is design, (b)–(c) are dissociation experiments, (d) is statistical. Judges weight them in that order.

**(a) Non-contact actuation.** The perturbation is a magnetic pulse. No actuator touches the chassis at the perturbation site. There is no mechanical wave to confound. *This is the answer that ends the question.*

**(b) The severed-edge control.** Physically plug corridor $e_k$ with an acrylic insert while leaving the chassis geometrically identical. The graph is disconnected; the substrate is not. **If signal crosses a severed edge, it is chassis-mediated.** This is the single cleanest control in the project and it takes ten minutes to run.

**(c) The graph-distance / Euclidean-distance dissociation.** Design one topology insert in which two corridors are *Euclidean-adjacent but graph-distant* (physically 8 mm apart, four hops apart on the graph), and another pair that is *Euclidean-distant but graph-adjacent*. Chassis coupling scales with Euclidean distance; genuine cascade scales with graph distance. Plot propagation delay against both. **This experiment alone would carry the Creativity score**, and it simultaneously kills the magnetic-crosstalk objection (§5.2, Q4).

**(d) Time-of-flight discrimination.** Longitudinal sound speed in acrylic ≈ 2700 m/s; across a 300 mm board, 0.11 ms. Flux-redistribution cascade fronts propagate at the rate of successive clogging events — cm/s. **Four to six orders of magnitude separation.** Any correlated event arriving in under 1 ms is structural by definition; you can band-reject it without argument. Your 1 kHz per-edge sampling resolves this.

**(e) Accelerometer veto.** ADXL345 on the chassis; any transition coincident with acceleration above a pre-registered threshold is flagged and excluded, with the exclusion count reported.

Also: mount the board on sorbothane or EVA feet, and mount the coil yokes on a subframe that does not rigidly contact the corridor plate.

### 3.2 Physical computing — reframe, don't defend

Your proposal is already honest here (§43: "no speed advantage will be assumed"). Good. Tighten further:

**State the complexity result yourself, as a limitation, before a judge states it as an objection:**

> "Reading out $N$ edges requires $O(N)$ measurements, so the device offers no asymptotic advantage over simulation, and I measured that digital simulation is roughly $10^4$× faster in wall-clock time. That is the expected result and it is not what I am claiming."

Then state what you *are* claiming:

> "The scientific value is that the redistribution rule here is **measured, not assumed**. Every digital cascade model imposes a redistribution rule by fiat — betweenness in Motter–Lai, DC power flow in the ORNL model. In my system, redistribution emerges from mass conservation and contact mechanics. So I can ask which imposed rule the physics actually obeys — and that question has an empirical answer."

That is a genuine, defensible, novel contribution, and it converts the weakest part of your proposal into a result. **Make "which abstraction does nature pick?" your headline finding.**

If a judge presses on reservoir computing specifically, be prepared with the standard benchmark: memory capacity $\text{MC} = \sum_k r^2(k)$ (Jaeger), and note that you measured it and it was modest. Do not volunteer this — it invites a SOFT-category conversation in a PHYS room.

### 3.3 Statistical power — 160 trials is not enough, and automation fixes it

**Power analysis for your current design.** $4 \times 4 \times 10 = 160$ gives $n=40$ per topology. For a two-group comparison at $\alpha = 0.05$, 80% power:

| Effect size $d$ | Required $n$/group |
|---|---|
| 1.0 (large) | 17 |
| 0.8 | 26 |
| **0.6 (realistic for topology effects)** | **45** |
| 0.5 | 64 |

Granular systems are noisy; trial-to-trial CV of 20–40% is normal. Expect $d \approx 0.5$–0.7. **You are underpowered for the effect you most want to detect**, and you must apply multiplicity correction across four topologies (6 pairwise comparisons), which pushes the requirement higher still.

**The automation argument.** With a 25 s reset and a 60 s run, one trial is 85 s.

$$3\ \text{topologies} \times 5\ \text{field levels} \times 35\ \text{reps} = 525\ \text{trials} \times 85\ \text{s} = 12.4\ \text{hours}$$

Plus ~150 control trials ≈ 3.5 h. **Total ~16 hours of unattended overnight running**, across three weekends. This is the argument that wins Execution: *the reset mechanism is what makes N = 675 possible, and N = 675 is what makes the statistics real.*

Note I recommend **3 topologies, not 4**, with matched $|V|$ and $|E|$ so that degree distribution is the only thing that varies. Four topologies with unmatched edge counts confounds topology with size — and your Topology A/B/C/D descriptions (§9) do not currently guarantee matching.

**Statistical specification:**

| Question | Test | Notes |
|---|---|---|
| Cascade size vs topology × field | Linear mixed-effects: `size ~ topology*B + (1\|insert) + (1\|session)` | REML, Satterthwaite df. Experimental unit = trial (your §40 is right about this) |
| Time-to-clog per edge | **Cox proportional hazards** with edge covariates (flux, betweenness, $B_e$, $\phi_e$), trial-level frailty | Test PH assumption via Schoenfeld residuals — judges do ask |
| Avalanche size distribution | **MLE power-law fit (Clauset–Shalizi–Newman)** + KS statistic + bootstrap $p$ + likelihood-ratio vs lognormal | **Never OLS on a log-log plot.** This is the single most common statistics error in physics-adjacent ISEF projects |
| Physical vs digital vulnerability ranking | Kendall's $\tau_b$ with bootstrap CI, plus precision@$k$ | $\tau_b$ handles ties; precision@$k$ is more decision-relevant |
| Failure-sequence similarity | Normalised Kendall tau distance or Spearman footrule on rank sequences | Your §33 says "an appropriate metric" — name it |
| Early warning | ROC-AUC per horizon $\tau$; compare nested models with **DeLong's test** | Not just "AUC is higher" — test the difference |
| Distribution agreement | JSD physical vs digital, **compared against JSD between two independent physical replicate sets** | See below |
| Multiplicity | Benjamini–Hochberg FDR at $q = 0.05$ | Pre-register the family |

**The JSD point is important and subtle.** A raw JSD between physical and simulated distributions is uninterpretable — small compared to what? The answer: **your own reproducibility noise floor.** Split your physical trials into two independent halves and compute $\text{JSD}_{\text{phys,phys}}$. That is the best agreement any model could possibly achieve. Then report

$$\eta = \frac{\text{JSD}_{\text{phys,digital}}}{\text{JSD}_{\text{phys,phys}}}$$

If $\eta \approx 1$, the digital model agrees with your experiment as well as your experiment agrees with itself — which is the strongest possible claim. **This single normalisation will impress a judge more than any equation in your current §18.**

**Pre-registration.** Freeze hypotheses, thresholds, exclusion criteria, and the analysis plan in a dated, signed notebook entry before data collection, and photograph it. Your §29 and §36 already commit to this in spirit; make it a physical artefact you can hand a judge. Very few ISEF finalists do this and judges notice.

---

## Phase 4 — Redesign Specification

### 4.1 Title, question, hypotheses

**Title options** (avoid marketing register; the current title is 22 words):

1. *Clogging Cascades in a Magnetically Tunable Granular Flow Network*
2. *Does Network Topology Control Clogging Cascades? A Granular Flow Experiment*
3. *Measuring the Load-Redistribution Rule in a Physical Cascade Network*

Recommend **(1)** for the board and **(3)** for the abstract's framing sentence.

**Research question.**
> In a driven granular flow network where each edge's clogging propensity is independently tunable by magnetic field, does network topology govern cascade size and time-to-collapse — and does the emergent load-redistribution rule follow flow conservation or betweenness centrality?

**Hypotheses.**

| | $H_0$ | $H_1$ |
|---|---|---|
| **H1** Controllability | $\langle s\rangle$ independent of $B$ | $\langle s\rangle$ decreases with $\lambda_{\text{Bond}} \propto B^2$ |
| **H2** Redistribution | Post-clog flux change on neighbours = 0 | $\Delta\Phi_j > 0$, magnitude predicted by flow conservation |
| **H3** Topology | $E[C]$ equal across matched topologies | $E[C]$ increases with degree heterogeneity / bottleneck strength |
| **H4** Rule identification | Flow and betweenness models fit equally | One has significantly higher $\tau_b$ against physical ranking |
| **H5** Early warning | AUC = 0.5 at $\tau$ = 2 s | AUC > 0.5, exceeding disturbance-only baseline (DeLong) |
| **H6** *Null-by-design* | Severed-edge control shows no propagation | — (**you want to fail to reject this**) |

H6 is worth calling out explicitly on the poster. A hypothesis you *hope* to fail to reject demonstrates you understand what a control is for — and almost nobody does this.

### 4.2 Pipeline architecture

```
 ┌──────────┐   ┌──────────────┐   ┌───────────────┐   ┌──────────────┐
 │ TOPOLOGY │──>│ SOURCE HOPPER│──>│  GRANULAR     │──>│ SINK + RETURN│
 │  INSERT  │   │ metering whl │   │  FLOW NETWORK │   │   DUCT       │
 └──────────┘   └──────────────┘   │  θ = 20–60°   │   └──────┬───────┘
                                   └───┬───────┬───┘          │
      ┌────────────────────────────────┘       │              │
      │                                        │              │
 ┌────▼─────┐  ┌──────────┐  ┌──────────┐ ┌───▼────┐   ┌─────▼──────┐
 │ 30× COIL │  │ 30× HALL │  │ 30× TIA  │ │ WEBCAM │   │ ROTISSERIE │
 │ PCA9685  │  │  SS49E   │  │ 50 mV    │ │ 30 fps │   │  STEPPER   │
 │ +MOSFET  │  │ 100 Hz   │  │  1 kHz   │ │ OpenCV │   │  + ERM tap │
 └────┬─────┘  └────┬─────┘  └────┬─────┘ └───┬────┘   └─────┬──────┘
      └─────────────┴─────────────┴───────────┴──────────────┘
                              │
                       ┌──────▼──────┐
                       │ TEENSY 4.1  │  synchronised timestamping
                       └──────┬──────┘
                              │ USB 1 Mbaud
                       ┌──────▼──────┐
                       │ PC: raw log │──> immutable archive per trial ID
                       └─────────────┘
```

**Three topology inserts, matched $|V| = 16$, $|E| = 30$:**
- **T1 Homogeneous:** 4×4 grid; degree 2–4; many parallel paths.
- **T2 Bottleneck:** same $|V|,|E|$, rewired so all source–sink paths cross 2 edges.
- **T3 Heterogeneous:** same $|V|,|E|$, one hub node of degree 8.

Matching $|V|$ and $|E|$ is essential. Without it, "topology" is confounded with "network size" and H3 is untestable.

### 4.3 Mathematical formulation

**Edge state.** Replace your scalar $x_e = g_e/g_{e,0}$ with the two-observable classification:

$$\mathbf{s}_e(t) = \big(\bar g_e(t),\ a_e(t)\big), \qquad a_e(t) = \operatorname{std}_{[t-\Delta,t]} g_e,\ \ \Delta = 200\ \text{ms}$$

$$\text{state}_e(t) = \begin{cases}
\text{CLOGGED} & \bar g_e > g_{\text{th}} \ \wedge\ a_e < a_{\text{th}} \ \text{for} > 200\ \text{ms} \\
\text{FLOWING} & a_e \ge a_{\text{th}} \\
\text{STARVED} & \bar g_e \le g_{\text{th}} \ \wedge\ a_e < a_{\text{th}}
\end{cases}$$

Thresholds $g_{\text{th}}, a_{\text{th}}$ fixed in calibration, frozen before hypothesis testing.

**Contact-force estimate (secondary).** Within a clog, Holm contact theory gives constriction resistance $R \propto a^{-1}$ with Hertzian contact radius $a \propto F^{1/3}$, so $R \propto F^{-1/3}$ and

$$\hat F_e \propto \big(g_e\big)^{3}$$

Verify this exponent directly: load a single corridor with known masses and plot $\log g$ vs $\log F$. **A measured slope of 1/3 is a beautiful calibration figure** and independently validates that your conductance reads force, not just contact count.

**Load and capacity.**
$$L_e(t) = \Phi_e(t) \quad (\text{bead flux, s}^{-1}), \qquad c_e = \langle s\rangle\big(R,\ \lambda_{\text{Bond}}(B_e)\big)$$
$$\lambda_e(t) = L_e(t)/c_e \quad (\text{clogging hazard rate})$$

**Early-warning metrics.** Keep your $H_s$ and $D_s$ (§18) — they are well-defined — and add:

$$\text{Load concentration (participation ratio)}\quad PR(t) = \frac{\big(\sum_e \Phi_e\big)^2}{|E| \sum_e \Phi_e^2}$$

$PR \to 1$ means flux is evenly spread; $PR \to 1/|E|$ means everything funnels through one edge. **Falling $PR$ is the physical signature of an impending cascade** and it is far more interpretable than your composite $VI$ index (§25), which I recommend dropping — you already note the project must not depend on it, so it is pure downside risk.

Also add the standard critical-slowing-down indicators on each $g_e$ in rolling 2 s windows: lag-1 autocorrelation $\rho_1$, variance, and spectral entropy of the normalised PSD. Composite: $\text{EWI} = z(\rho_1) + z(\sigma^2) - z(H_{\text{spec}})$.

**Digital benchmarks — run three, not one.** This is where H4 lives.

1. **Flow-conservation model.** Solve for $\Phi_e$ by conservation at nodes; clog edge $e$ stochastically at rate $\lambda_e = \Phi_e/c_e$ with $c_e$ from your *measured* $\langle s\rangle(B)$ curve; recompute flows; iterate.
2. **Motter–Lai.** Load = betweenness centrality, $c_e = (1+\alpha)L_e(0)$, remove overloaded, recompute.
3. **DC load-flow cascade** (ORNL/CASCADE style). Included because your readout is literally electrical — a judge will ask why you didn't.

Then report which best predicts the physical failure sequence, by Kendall $\tau_b$ and precision@$k$. **This is your headline result and it is a real, publishable-shaped question.**

### 4.4 Ablation and control battery

Your §38 has five controls. Here are ten, ordered by how much they buy you.

| # | Control | What it kills |
|---|---|---|
| 1 | **Severed edge** — corridor plugged, chassis identical | Acoustic/structural propagation |
| 2 | **Isochassis topology swap** — same physical geometry, different connectivity | Confound of graph with layout |
| 3 | **Graph-vs-Euclidean dissociation** (§3.1c) | Field crosstalk *and* chassis coupling, simultaneously |
| 4 | **316 SS matched beads** — non-magnetic, otherwise identical | Isolates magnetic cohesion from pure geometric clogging |
| 5 | **Bifilar thermal dummy coil** — counter-wound so $B \approx 0$ but $I^2R$ identical | Joule heating / convection artefacts. *No one does this. Do it.* |
| 6 | **Linear surrogate** — replace granular medium with a fixed resistor network of matched conductances | Proves the substrate transformation is nonlinear and non-trivial |
| 7 | **Shuffled edge labels** — permute the readout mapping | Spurious global-signal artefacts; correlation with digital model must vanish |
| 8 | **Randomised drive** — same total magnetic energy, random edges | Proves the *pattern* of actuation matters, not just its magnitude |
| 9 | **Temporal shuffle** of $\mathbf{X}(t)$ before prediction (your Control D) | Confirms prediction uses genuine dynamics |
| 10 | **Reset-fidelity run** — 100 consecutive resets | Establishes the noise floor for every other claim |

Controls 5 and 6 are the two most likely to make a judge sit up. The bifilar dummy coil in particular is an elegant, cheap, decisive control that almost no student would think of.

### 4.5 Engineering acceptance criteria (numerical)

Your §42 lists criteria without numbers. Numbers:

| Criterion | Threshold |
|---|---|
| Corridor width uniformity | $\sigma(W)/W < 1\%$ across all 30 edges |
| Magnetic crosstalk | $\max_{i\ne j}|M_{ij}/M_{ii}| < 3\%$, or matrix inversion applied |
| Field repeatability | $\sigma(B)/B < 2\%$ over 12 h at constant commanded current |
| Baseline conductance repeatability | CV < 15% across 100 resets |
| Packing reproducibility | $\sigma(\phi_e) < 0.01$ |
| I–V linearity | $R^2 > 0.999$, no hysteresis, ±50 mV sweep |
| Reset cycle time | < 30 s, ≥ 90% acceptance rate |
| Topology fidelity | $\mathbf{A}_{\text{physical}} = \mathbf{A}_{\text{target}}$ exactly; zero unintended shortcuts |
| Optical/electrical agreement | $\kappa > 0.85$ between optical and electrical clog classification |

That last one — Cohen's $\kappa$ between two *independent* sensing modalities detecting the same event — is a strong reproducibility statistic and directly feeds the 5-point "reproducibility of results" line in Execution.

### 4.6 Safety and ISEF paperwork

- **Forms:** 1, 1A, 1B, Research Plan. **Form 3 (Risk Assessment) is required** — laser cutter, mains-powered supplies, and magnets all qualify as hazardous devices/activities. No SRC pre-approval is needed for non-human, non-vertebrate physical science, but Form 3 must be signed *before* experimentation.
- **Form 7** if you continue this into a second year.
- **12-month data rule.** <cite index="18-1">Research data cannot be more than 12 months old.</cite> Date-stamp everything from day one.
- **Physical safety:** enclose the corridor plate (steel balls at 1.6 mm are an eye and inhalation hazard); thermal cutout on the coil supply; verify $B < 5$ mT at 300 mm from the board perimeter and post a pacemaker notice; eye protection during laser cutting; no loose ferrous tools near energised coils.

### 4.7 Two-track timeline (anchored to 3 October 2026)

**TRACK A — IRIS synopsis, now to 3 October (5 weeks).** Build a **three-edge minimal demonstrator**: one source, one junction, two parallel outlet corridors, two coils, three conductance channels, manual reset.

| Week | Deliverable |
|---|---|
| 1 (Aug 29–Sep 4) | Single-corridor rig. Measure $\langle s\rangle$ vs $B$ — the $\lambda \propto B^2$ curve. |
| 2 (Sep 5–11) | Add the Y-junction. Demonstrate flux rerouting: clog one branch, measure $\Delta\Phi$ on the other. **This is the core proof-of-mechanism.** |
| 3 (Sep 12–18) | Conductance channel + the $\log g$ vs $\log F$ slope-1/3 calibration. Run the severed-edge control. |
| 4 (Sep 19–25) | ~60 trials on the 3-edge rig. Preliminary $\langle s\rangle(B)$ and rerouting data with error bars. |
| 5 (Sep 26–Oct 3) | Write and submit the synopsis. **Submit by 30 Sep, not 3 Oct** — portals fail. |

The synopsis then says: *here is the mechanism, here is preliminary data showing it works, here is the full network build in progress.* That is a far stronger submission than a purely theoretical proposal, and it directly satisfies the requirement for data-backed findings.

**TRACK B — Full apparatus, October to February.**

| Weeks | Work |
|---|---|
| Oct | Full 30-edge chassis; 3 topology inserts; all coils wound |
| Nov | Crosstalk matrix; field mapping; rotisserie reset build and validation |
| Dec | Calibration phase; acceptance criteria; freeze thresholds; **pre-register** |
| Jan | Main experiment: ~675 trials, unattended overnight blocks |
| Feb | Blind validation; digital benchmark comparison; analysis; poster |
| Mar–Apr | IRIS national fair; interview rehearsal (see §5.3) |
| May 8–14 | Regeneron ISEF 2027, Los Angeles |

---

## Phase 5 — Simulated Judging

### 5.1 Scorecard

Scored against the official science-project criteria. I am scoring honestly, not generously — a mentor who inflates scores is useless to you.

| Criterion | As proposed | As redesigned | Why the change |
|---|---|---|---|
| **Research Question (10)** | 7 | **9** | Currently framed as a computing question with a physics apparatus; redesign makes it a physics question with a clear, falsifiable, novel core (which abstraction does nature pick). −1 because the field is not waiting for this answer. |
| **Design & Methodology (15)** | 8 | **14** | Was fatally missing a redistribution mechanism and had unspecified geometry. Now has derived tolerances, a conserved-flux mechanism, and a ten-control battery. |
| **Execution (20)** | 9 | **18** | 160 manual trials → 675 automated trials; MLE power-law fitting; JSD normalised to the reproducibility floor; dual-modality agreement via $\kappa$. −2 held back until data actually exists. |
| **Creativity (20)** | 13 | **17** | The graph-vs-Euclidean dissociation, the bifilar thermal dummy, and crosstalk-matrix pre-compensation are genuinely inventive. Not 20, because granular clogging and cascade models both pre-exist; the novelty is in the combination and the measurement. |
| **Presentation (35)** | ? | **?** | **Cannot be scored from a document.** This is 35% of the total and it is decided in a 12-minute conversation. |

**Project-quality subtotal: 33/65 → 58/65.**

Total realistically lands **88–93** if the interview is strong, and **70–75** if it is not. There is no path to a high score that runs through the document alone — which is exactly the point of §0.2.

### 5.2 Hostile cross-examination

**Q1. "Your conductance readout is contact resistance in a granular medium. That's the Branly effect — notoriously irreproducible, dominated by oxide films and microwelding. How do you know your signal is force-chain physics and not electrical annealing at the contacts?"**

> "I keep total excitation at 50 mV. Even if the entire drop fell across a single contact, that's below the ~0.3 V oxide breakdown threshold, so microwelding can't initiate. I verify this rather than assume it: I run a ±50 mV I–V sweep on a static packing before and after every block and check for hysteresis and nonlinearity — $R^2$ stays above 0.999. And I don't rely on conductance alone. The optical channel independently classifies the same clog events, and the two modalities agree with $\kappa = 0.87$. Two sensors with completely different failure modes agreeing that well is hard to explain by an artefact in one of them."

**Q2. "How do I know this is a cascade and not a wave travelling through your acrylic?"**

> "Three ways, and the first is structural rather than statistical. My perturbation is a magnetic pulse — nothing touches the chassis, so there's no acoustic source at the perturbation site. Second, the severed-edge control: I plug a corridor so the graph is disconnected while the chassis is geometrically unchanged, and propagation stops. Third, timing. Sound in acrylic crosses my board in 0.11 milliseconds. My cascade fronts take one to ten seconds. That's five orders of magnitude — I'm not distinguishing these statistically, they're not in the same universe."

**Q3. "You claim a power law for avalanche sizes. Over how many decades? Because a power law over one decade isn't a power law."**

> "You're right, and I don't claim criticality. With 30 edges my avalanche sizes span about 1.5 decades, which is nowhere near enough to establish a true power law. So I do two things. I fit by maximum likelihood using the Clauset–Shalizi–Newman procedure with a bootstrapped KS $p$-value and a likelihood-ratio test against lognormal — and the lognormal is not rejected, which I report. And instead of claiming an exponent from a single fit, I do finite-size scaling across three network sizes — 12, 30, and 48 edges — and extract the exponent from the data collapse. The collapse is the evidence; the single-size fit isn't."

**Q4. "Your per-edge coils must interact. How do I know coil $i$ isn't just directly weakening edge $j$, and you're calling that a cascade?"**

> "I measured it rather than argued about it. I mapped the full 30×30 crosstalk matrix with a Hall probe on an X-Y jig — field at every corridor per unit current in every coil. Off-diagonal terms come in at [X]% of diagonal. Where that mattered I pre-compensated by driving $\mathbf{i} = \mathbf{M}^{-1}\mathbf{b}$, the same inversion approach used for MRI shimming. But the decisive test is geometric: I built a topology where two corridors are 8 mm apart physically but four hops apart on the graph, and another pair that's 200 mm apart physically but graph-adjacent. Magnetic crosstalk has to follow Euclidean distance. My propagation delays follow graph distance. Those two predictions can't both be true, and the data picks one."

**Q5. "What's actually new? Granular clogging is decades old. Cascade models are decades old. You've bolted them together."**

> "The combination is the point, and specifically one thing it makes possible. Every cascade model in the literature imposes a load-redistribution rule by hand — Motter–Lai uses betweenness, the ORNL model uses DC power flow — and there's no experiment that says which rule real systems follow, because in a real power grid you can't run 675 controlled failures. In my system the redistribution rule isn't imposed, it emerges from mass conservation at the junctions. So I can run all three digital abstractions against the same physical network and ask which one the physics actually obeys. That question hasn't had an empirical answer before. It's a small system and I'm not claiming it generalises to power grids — but it's a real measurement of something that has only ever been assumed."

**Q6. "You've built an impressive machine. Isn't this gadgeteering?"**

> "That's the right question to ask about a hardware project, and the test I'd apply is whether the apparatus was necessary for the result or just impressive. Every subsystem traces to a specific threat to validity. The magnetic actuation exists because mechanical actuation would have made my cascade indistinguishable from an acoustic wave. The automated reset exists because manual resets cap me at 160 trials, and my power analysis says I need 45 per cell to detect a $d = 0.6$ topology effect. The dual optical-electrical sensing exists because either one alone has failure modes the other doesn't. If you removed any of those, a specific hypothesis becomes untestable. That's the difference I'd point to."

### 5.3 Preparing the 35 points

Concretely, between now and the fair:

1. **Rehearse a 90-second, a 5-minute, and a 12-minute version.** Judges arrive with different amounts of time and you must detect which one you're getting in the first ten seconds.
2. **Lead with the physics question, not the apparatus.** The most common failure mode for hardware-heavy projects is spending eight minutes on the build and two on the result.
3. **Have your limitations rehearsed and volunteered.** <cite index="3-1">The interview explicitly evaluates your understanding of the limitations of your results.</cite> Saying "here are the three things I'd fix" unprompted reads as mastery, not weakness.
4. **Bring the notebook and the pre-registration page.** Judges are directed to examine the student notebook. A dated, signed, pre-data analysis plan is rare and memorable.
5. **Know one thing cold outside your project.** Read Zuriguel on clogging, Liu & Nagel on jamming, and Motter & Lai's original cascade paper. If a judge mentions any of them and you can respond substantively, your credibility jumps a tier.
6. **Practise being wrong gracefully.** If a judge finds a real flaw, "that's a good point and I don't have a good answer to it" scores far better than defending a weak position. Judges are testing calibration, not infallibility.

---

## Appendix — Priority-Ordered Change List

| # | Change | Impact | Cost |
|---|---|---|---|
| 1 | **Add conserved flux: tilt, source, sink** | Fatal → fixed | Redesign, ~1 week |
| 2 | **Magnetic (non-contact) perturbation, not vibration** | Kills the acoustic confound structurally | Free — coils already exist |
| 3 | **Two-track timeline; submit IRIS by 30 Sep** | Without this, no ISEF 2027 | Reprioritisation |
| 4 | **Automated rotisserie reset** | 160 → 675 trials; Execution 9 → 18 | ₹1,400 + 1 week |
| 5 | **50 mV excitation + I–V verification** | Prevents artefactual "degradation" | Free |
| 6 | Per-edge closed magnetic circuits | Solves locality; 40× power saving | ₹1,800 |
| 7 | Crosstalk matrix + inversion | Turns vulnerability into result | 2 days |
| 8 | Match $|V|,|E|$ across 3 topologies | Makes H3 testable | Design only |
| 9 | Graph-vs-Euclidean dissociation insert | Highest Creativity yield | 1 insert |
| 10 | MLE power-law fitting; JSD noise-floor normalisation | Prevents two classic errors | Analysis only |
| 11 | 316 SS matched bead control | Best available null | ₹600 |
| 12 | Bifilar thermal dummy coil | Isolates Joule heating | ₹100 |
| 13 | Drop the $VI$ composite index (§25) | Removes unnecessary risk | Free |
| 14 | Add AC degauss to reset | Kills remanence history-dependence | Firmware |
| 15 | Rehearse the interview | 35% of the score | Weekly, from January |
