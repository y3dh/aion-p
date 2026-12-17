"""Benchmarking framework: run photonic-model variants and CPU baselines on the same
instances and report accuracy, time, energy, stability and overhead with uncertainty."""
import time
from dataclasses import replace, asdict
import numpy as np
from .coupling import ising_from_bisection
from .evolution import simulate, SimConfig
from .measurement import partition_quality
from . import baselines, energy


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (p, max(0.0, c - h), min(1.0, c + h))


def score_spins(W, s, opt):
    cut, imb = partition_quality(W, s)
    feas = imb == 0
    ok = feas & np.isclose(cut, opt)
    ratio = np.where(feas, opt / np.maximum(cut, 1e-12), 0.0)
    return ok, feas, ratio, cut


def run_photonic(W, opt, cfg: SimConfig, batch=64, seed=0, platform="TFLN"):
    J, lam = ising_from_bisection(W)
    t0 = time.perf_counter()
    out = simulate(J, cfg, batch=batch, rng=np.random.default_rng(seed))
    wall = time.perf_counter() - t0
    ok_b, feas_b, ratio_b, _ = score_spins(W, out["s_best"], opt)
    ok_f, feas_f, ratio_f, _ = score_spins(W, out["s_final"], opt)
    N = W.shape[0]
    cost = energy.photonic_run_cost(N, out["budget_links"], cfg.T, out["n_feedback"],
                                    out["n_switch"], platform, cfg.adaptive or cfg.rewrite,
                                    n_readouts=out["n_readouts"])
    p = ok_b.mean()
    return dict(success=float(p), success_ci=wilson(ok_b.sum(), batch),
                success_final=float(ok_f.mean()), feasible=float(feas_b.mean()),
                feasible_final=float(feas_f.mean()), ratio=float(ratio_b.mean()),
                sim_wall_per_trial=wall / batch, n_feedback=out["n_feedback"],
                n_switch=out["n_switch"], links=out["budget_links"],
                t_run=cost["t_run"], e_run=cost["e_total"], cost=cost,
                tts99=energy.tts(cost["t_run"], p), ets99=energy.tts(cost["e_total"], p))


def run_cpu(W, opt, n_sa=32, sa_sweeps=200, seed=0):
    res = {}
    bf = baselines.brute_force(W)
    res["exact"] = dict(success=1.0, t_run=bf["time"], e_run=energy.cpu_cost(bf["time"])["e_total"],
                        tts99=bf["time"], ets99=energy.cpu_cost(bf["time"])["e_total"], ratio=1.0)
    rng = np.random.default_rng(seed)
    sa = [baselines.simulated_annealing(W, sa_sweeps, rng=rng) for _ in range(n_sa)]
    ok = np.array([np.isclose(r["cut"], opt) for r in sa]); t = np.mean([r["time"] for r in sa])
    p = ok.mean()
    res["SA"] = dict(success=float(p), success_ci=wilson(ok.sum(), n_sa), t_run=t,
                     e_run=energy.cpu_cost(t)["e_total"], tts99=energy.tts(t, p),
                     ets99=energy.tts(energy.cpu_cost(t)["e_total"], p),
                     ratio=float(np.mean([opt / r["cut"] for r in sa])))
    kl = [baselines.kernighan_lin(W, seed=s) for s in range(8)]
    ok = np.array([np.isclose(r["cut"], opt) for r in kl]); t = np.mean([r["time"] for r in kl])
    p = ok.mean()
    res["KL"] = dict(success=float(p), success_ci=wilson(ok.sum(), 8), t_run=t,
                     e_run=energy.cpu_cost(t)["e_total"], tts99=energy.tts(t, p),
                     ets99=energy.tts(energy.cpu_cost(t)["e_total"], p),
                     ratio=float(np.mean([opt / r["cut"] for r in kl])))
    sp = baselines.spectral(W)
    p = float(np.isclose(sp["cut"], opt))
    res["spectral"] = dict(success=p, t_run=sp["time"], e_run=energy.cpu_cost(sp["time"])["e_total"],
                           tts99=energy.tts(sp["time"], p), ets99=energy.tts(energy.cpu_cost(sp["time"])["e_total"], p),
                           ratio=opt / sp["cut"])
    return res, bf
