# AION-P — Research roadmap

Each stage has an explicit **go / no-go criterion**. Failing one is a valid scientific outcome and should be published.

| # | Stage | Main outputs | Go / no-go criterion | Status |
|---|---|---|---|---|
| 1 | Literature review and mathematical foundations | `02_literature_prior_art.md`, `03_mathematics.md` | A mechanism that is distinct from CIM/CAC/breakout prior art can be stated | **Done. No distinct principle found; candidate engineering differences listed** |
| 2 | Four-node Python simulation | `aionp/` package, tests | Model reproduces analytic threshold and pitchfork; 4-node demo solved | **Done (simulation only)** |
| 3 | Computational benchmarking | `run_experiments.py`, `07_validation_report.md` | B or C beats a fairly tuned A **and** a digital baseline on some metric under realistic constraints | **Done. Mixed: B beats A only at equal peak coupling; no variant beats CPU baselines on time or energy at N ≤ 24** |
| 4 | Optical laboratory experiment (L1, then L2) | Measured thresholds, coupling phase calibration, 4-node success probability | Measured 4-node success probability matches simulation within error bars; loop latency measured | Not started |
| 5 | Integrated photonic prototype (L3, TFLN, EO couplers) | 8–16 node chip | Adaptive variant improves success at fixed peak coupling **on hardware**; feedback ≤ 2 photon lifetimes achieved | Not started; conditional on 4 |
| 6 | Scaling and performance validation | N ≥ 64 hardware or verified emulation | TTS/ETS competitive with simulated bifurcation on GPU/FPGA and with METIS-class partitioners | Not started; currently **unlikely** given O(N²) coupler scaling |
| 7 | Publication and intellectual-property assessment | Paper (including negative results), prior-art search | Freedom-to-operate review clears per-edge, budget-multiplexed adaptive coupling | Not started |

## Recommended next steps (in order of information per cost)

1. Swap the Python baselines for compiled ones (SA in C, METIS) and add simulated bifurcation on CPU or GPU. Today's CPU numbers flatter the photonic model.
2. Benchmark larger N (≥ 64) with sparse, structured graphs (for example, planted partitions). Instead of exact enumeration, use the best known solution from many SA runs as the reference.
3. Replace the penalty encoding with a constraint-preserving one (for example, a global balance feedback). The dense penalty dominates J and limits every photonic variant.
4. Model the electronic loop latency explicitly as a delay in the ODE (delay-differential equation), not only as a sampling interval.
5. Only then build L1 (about USD 30–80k), which retires the control-loop risk without chip fabrication.
