# AION-P — Adaptive Interaction-based Optical Network (research package)

A speculative photonic computing architecture, investigated with explicit hypotheses, a stochastic coupled-mode
simulator, fair benchmarks and documented negative results. **Everything here is simulation and analysis; no optical
hardware was built or measured.**

**Live dashboard:** https://y3dh.github.io/aion-p/ (GitHub Pages, built from `dashboard/index.html`)

## Deliverables
| Deliverable | File |
|---|---|
| Scientific concept | `docs/01_concept.md` |
| Literature and prior-art review, novelty comparison | `docs/02_literature_prior_art.md` |
| Mathematical derivations (units, assumptions, labels) | `docs/03_mathematics.md` |
| Architecture diagrams and platform comparison | `docs/04_architecture.md` |
| Python simulator | `aionp/` (nodes, coupling, topology, evolution, measurement, problems, baselines, energy, benchmark) |
| Benchmarking framework | `aionp/benchmark.py`, `run_experiments.py`, `run_supplementary.py` |
| Visualisation dashboard | `dashboard/index.html` (built by `dashboard/build.py` from `results/results.json`) |
| Static figures | `figures/*.png` (`make_figures.py`) |
| Laboratory prototype design | `docs/06_prototype_design.md` |
| Experimental (computational) validation report | `docs/07_validation_report.md` |
| Commercialization assessment | `docs/08_commercialization.md` |
| Research roadmap | `docs/09_roadmap.md` |

## Headline results (N = 4–24, balanced graph bisection)
* Adaptive coupling (B) beats a fixed network **at equal coupling range** at every N ≥ 8. A state-independent random-feedback control fails, so the benefit
  comes from responding to the state.
* Rewritable topology on a coupler budget (C) **fails** (2–17% success at N ≥ 16).
* B needs feedback within about **2 photon lifetimes**, and its answer is the best *transient* that the electronics logged (its final optical state is optimal in
  under 2% of runs at N ≥ 20).
* **5% coupler amplitude error** breaks both A and B: calibration is the critical requirement.
* Simulated annealing in plain Python matches the best photonic accuracy. No variant shows a computational advantage at these sizes.
* No distinct computational principle was found; the mechanism matches existing constraint-weighting and amplitude-control methods.

## Run
```bash
pip install numpy scipy matplotlib networkx pytest
python -m pytest -q tests           # physics sanity checks
python run_experiments.py           # about 15 min on 4 cores; --quick for a short pass
python run_supplementary.py         # equal-coupling fairness controls
python make_figures.py && python dashboard/build.py
```
Units: time in photon lifetimes 1/γ. Hardware conversions and every cost assumption are in `aionp/energy.py`.
