# AION-P — Experimental (computational) validation report

**Scope.** These are *numerical* experiments on the reduced stochastic coupled-mode model (`03_mathematics.md`).
**No optical measurement was made.** Raw data: `results/results.json`. Logs: `results/log_full.txt`,
`results/log_supp.txt`. Reproduce with `python run_experiments.py && python run_supplementary.py` (about 25 min on 4 cores).

## 1. Protocol
* **Problem:** balanced min-bisection of connected G(N, 0.5) graphs with integer weights 1–3. Sizes N = 4…24,
  8 graphs per size, 64 independent restarts per method and graph. The ground truth is exact enumeration (up to 1.35 M balanced states at N = 24).
* **Success** means the best state seen by the electronic readout (sampled every 0.5 τ in the second part of the run) equals the
  optimum. The final-state success is reported separately.
* **Fair tuning:** each method gets a grid search on 3 *separate* N = 20 graphs (seeds 100–102). Grids were widened when the
  optimum sat on the edge of the grid (this happened for A). All methods get the same run length T = 200 photon lifetimes.
* **Controls:** `B_random` uses the same β magnitudes but random, state-independent feedback. `A_peak` is a fixed network at B's
  peak coupling ξ(1+β_max) = 32. `A_budget` is a fixed network on the same coupler budget as C. `B_strong` is the adaptive law
  given the strong-coupling range that A used.

## 2. Accuracy versus size (mean P_success over 8 graphs)

| N | A fixed (ξ=128) | A at B's peak (ξ=32) | B adaptive (ξ=8, peak 32) | B strong (ξ=32) | B random-feedback | A half couplers | C rewritable, half couplers | D: SA (Python) | D: Kernighan–Lin | D: spectral |
|---|---|---|---|---|---|---|---|---|---|---|
| 4 | 100% | 100% | 100% | 100% | 100% | 63% | 100% | 100% | 100% | 100% |
| 8 | 69% | 89% | 100% | 100% | 92% | 50% | 95% | 100% | 91% | 50% |
| 12 | 73% | 73% | 99% | 100% | 62% | 42% | 58% | 100% | 81% | 25% |
| 16 | 66% | 43% | 95% | 100% | 27% | 17% | 17% | 98% | 63% | 13% |
| 20 | 83% | 37% | 86% | 97% | 13% | 9% | 9% | 88% | 61% | 0% |
| 24 | 88% | 22% | 60% | 87% | 3% | 4% | 2% | 93% | 64% | 0% |

With n = 512 trials per cell, the Wilson 95% half-width is at most ±4.3 percentage points. Graph-to-graph spread is larger
(`results.json` holds the per-instance values).

**Findings**
1. **H1 (adaptation helps at equal coupling range): supported in simulation.** Compare B with A_peak at the same peak coupling of 32:
   B wins at every N ≥ 8, by up to 52 points at N = 16. B_strong wins against or ties the best-tuned A at every N.
2. **The benefit needs state-dependent feedback.** B_random collapses (3% at N = 24). The cause is not just extra
   or varying coupling.
3. **H2 (rewritable topology compensates for a coupler budget): rejected.** C on half the couplers performs at
   about the level of a static half-coupler network (2–17% for N ≥ 16). It recovers to 100% only when every coupler is
   present (budget sweep, N = 16: 17%/22%/15%/100% at 25/50/75/100%). Frustration-prioritised switching does not
   replace missing couplers.
4. **The tuned fixed network is non-monotonic in N.** A tuned at N = 20 scores only 66–73% at N = 8–16. Its best
   operating point depends on the problem size, which is a practical cost.
5. **The adaptive solution lives in the electronics.** B's *final* optical state is optimal in 87% of runs at N = 4,
   but only 1.2% at N = 20 and 0.6% at N = 24. The adaptive dynamics keep wandering, and the answer is the best transient
   that the readout logged. A's final state is about equal to its best state (88% at N = 24).
6. **No photonic variant beats simulated annealing on accuracy.** SA (200 sweeps, Python) reaches 88–100%.
   B_strong is comparable (87–100%).

## 3. Noise sensitivity (N = 16, 4 graphs × 64)

| Imperfection | A | B | C |
|---|---|---|---|
| Optical noise σ 0.001 → 0.3 | 98% → 97% | 100% → 99% | 25% → 18% |
| Coupler phase error 0.1 / 0.2 rad | 45% / 18% | 66% / 21% | 17% / 6% |
| Resonance detuning spread 1 γ / 3 γ | 92% / 74% | 92% / 22% | 26% / 18% |
| Detection noise 0.3 / 1.0 | 98% / 98% | 98% / 76% | 20% / 21% |
| **Coupler amplitude error 5% / 10%** | **11% / 1%** | **56% / 15%** | 16% / 10% |

* Optical noise up to 30× the default (which is already about 100× above the quantum level) barely matters.
* **Coupling programming accuracy is the decisive physical requirement.** Coupler amplitude errors of 5% (a typical
  uncalibrated MZI) destroy the fixed network and halve B's success. Phase errors of 0.1 rad have a similar effect.
  Large J errors change *which* state is the ground state, and no dynamics can correct that.
* B tolerates small errors better than A (it can re-weight constraints). It is more sensitive to large detuning
  and to detection noise, because its feedback reads noisy measurements.

## 4. Reconfiguration overhead
* **Feedback period (B, N = 16):** 0.1 τ: 100%, 0.5 τ: 100%, 2 τ: 91%, 10 τ: 23%, 50 τ: 21%.
  **The feedback period must be within about 2 photon lifetimes.** With Q = 10⁶ (τ = 1.6 ns), that means a ≤ 3 ns
  measure → compute → actuate loop, which is 30× faster than an assumed 100 ns FPGA loop. Without it, B gives no benefit over A.
* **Switch settling time (C):** 0 → 5 τ changes little (22% → 21%). It falls to 3% at 20 τ.
* **Coupler budget:** see finding 3.

## 5. Time and energy (N = 20; every hardware number is an assumption in `aionp/energy.py`)

| Platform | Variant | P_s | t_run | E_run | TTS₉₉ |
|---|---|---|---|---|---|
| Si (thermo-optic) | A | 81% | 33 ns | 0.36 µJ (74% heater power) | 91 ns |
| Si | B | 100% | 4.0 ms | 55 mJ | 4.0 ms |
| SiN | B | 100% | 40 ms | 0.79 J | 40 ms |
| TFLN (electro-optic) | A | 81% | 0.33 µs | 0.68 µJ | 0.9 µs |
| TFLN | B | 100% | 40 µs | 81 µJ | 40 µs |
| CPU, measured | exact enumeration | 100% | 85 ms | 1.3 J | 85 ms |
| CPU, measured | SA (Python) | 91% | 29 ms | 0.44 J | 57 ms |
| CPU, measured | Kernighan–Lin | 50% | 0.27 ms | 4 mJ | 1.8 ms |

Caveats, all of which favour the photonic numbers:
* The photonic run time **excludes loading J onto the chip**: about 10–100 µs of thermo-optic settling per problem on Si or SiN.
  It also excludes the chip I/O and calibration.
* The CPU baselines are unoptimised Python. Compiled SA, simulated bifurcation on a GPU, or METIS would be 10–1000× faster.
  They were not run here.
* The photonic energy covers the laser, holding power, ADC, DSP and switching at assumed values, so it is an order-of-magnitude figure only.

The modelled TFLN fixed network (A) is therefore fast at N = 20 (about 1 µs), *if* couplings could be programmed to
better than 1% and loaded in under 1 µs. Adaptation (B) costs 40–100× more time because of the electronic loop.

## 6. Negative results, stated plainly
1. Rewritable topology (C) does not work as proposed.
2. Adaptive coupling (B) only helps if the feedback is faster than about 2 photon lifetimes. Thermo-optic platforms cannot do this.
3. B's answers depend on electronic best-so-far tracking, so the optics alone does not "compute" the final result.
4. A dense penalty encoding of the balance constraint hurts every variant. At N = 8, 29% of the fixed network's best
   states are unbalanced (infeasible); at N = 12–16 the failures are mostly balanced but suboptimal cuts.
5. At N ≤ 24 the problem is trivially solved by exact enumeration in under 2 s. These sizes cannot show an advantage of any kind.

## 7. Threats to validity
* Reduced model: phenomenological cubic saturation, no pump depletion dynamics, no thermal nonlinearity, no
  pulse/round-trip structure, and feedback latency modelled as a sampling interval (not a delay).
* The tuning grid is finite, though the same procedure was used for every method.
* Random G(n, 0.5) instances only. Structured graphs may behave differently.
* The simulation step dt is chosen for stability (dt · rate ≤ 0.25). It was not tested for convergence at the strongest couplings
  (ξ = 128). Re-run with dt halved before quoting A's results.
