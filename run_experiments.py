"""Run every AION-P experiment and write results/results.json + figures.
Usage: python run_experiments.py [--quick]"""
import sys, json, time, itertools
from dataclasses import replace, asdict
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
import multiprocessing as mp
from aionp import SimConfig, simulate, ising_from_bisection, demo_graph_4, random_weighted_graph
from aionp.baselines import brute_force
from aionp.benchmark import run_photonic, run_cpu
from aionp import energy

QUICK = "--quick" in sys.argv
B = 32 if QUICK else 64
T = 200.0
R = {"meta": {"date": time.strftime("%Y-%m-%d"), "batch": B, "T": T, "quick": QUICK,
              "units": "time in photon lifetimes 1/gamma; physical times use energy.PLATFORMS"}}

POOL = None
def pmap(fn, items):
    # fresh fork each stage so workers see globals defined so far (tuned configs etc.)
    with mp.get_context("fork").Pool(os.cpu_count()) as P:
        return P.map(fn, items, chunksize=1)

def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)

# ------------------------------------------------------------------ 1. tuning
TUNE_N = 20
tune_graphs = [random_weighted_graph(TUNE_N, seed=s) for s in (100, 101, 102)]
tune_opt = [brute_force(W)["cut"] for W in tune_graphs]

def tscore(cfg):
    return float(np.mean([run_photonic(W, o, cfg, batch=32, seed=7)["success"]
                          for W, o in zip(tune_graphs, tune_opt)]))

grids = {
    "A": [SimConfig(T=T, xi=xi, p_end=p) for xi, p in itertools.product([2, 8, 16, 32, 64, 128], [0.5, 1.0])],
    "A_budget": [SimConfig(T=T, xi=xi, p_end=p, budget=0.5) for xi, p in itertools.product([2, 8, 16, 32, 64, 128], [0.5, 1.0])],
    "B": [SimConfig(T=T, xi=xi, p_end=p, adaptive=True, eta=e, kappa=k)
          for xi, p, e, k in itertools.product([2, 8], [0.5, 1.2], [0.3, 1.0], [0.02, 0.1])],
}
best = {}
R["tuning"] = {"N": TUNE_N, "seeds": [100, 101, 102], "grid": {}}
for name, grid in grids.items():
    scores = pmap(tscore, grid)
    for cfg, sc in zip(grid, scores):
        R["tuning"]["grid"].setdefault(name, []).append({"xi": cfg.xi, "p_end": cfg.p_end, "eta": cfg.eta,
                                                         "kappa": cfg.kappa, "score": sc})
    best[name] = grid[int(np.argmax(scores))]
    log("tuned", name, max(scores), best[name].xi, best[name].p_end, best[name].eta, best[name].kappa)
# C and the random-feedback control inherit B's tuned law; C tunes its topology schedule
cgrid = [replace(best["B"], xi=xi, budget=0.5, rewrite=True, rewrite_interval=ri, switch_time=1.0)
         for xi, ri in itertools.product([best["B"].xi, 2 * best["B"].xi, 4 * best["B"].xi], (2, 5, 20))]
cs = pmap(tscore, cgrid)
best["C"] = cgrid[int(np.argmax(cs))]
R["tuning"]["grid"]["C"] = [{"xi": c.xi, "rewrite_interval": c.rewrite_interval, "score": s} for c, s in zip(cgrid, cs)]
best["B_random"] = replace(best["B"], adaptive_mode="random")
log("tuned C", max(cs), best["C"].xi, best["C"].rewrite_interval)
R["configs"] = {k: asdict(v) for k, v in best.items()}

# ------------------------------------------------------------------ 2. four-node demo
W4 = demo_graph_4(); J4, lam4 = ising_from_bisection(W4); bf4 = brute_force(W4)
demo = {"W": W4.tolist(), "J": J4.tolist(), "lambda": lam4, "opt_cut": bf4["cut"],
        "opt_s": bf4["s"].tolist(), "runs": {}}
for name in ["A", "B", "C"]:
    cfg = replace(best[name], record_every=25)
    out = simulate(J4, cfg, batch=1, rng=np.random.default_rng(3))
    rc = out["record"]
    sub = slice(None, None, max(1, len(rc["t"]) // 400))
    demo["runs"][name] = {"t": rc["t"][sub].tolist(), "p": rc["p"][sub].tolist(),
                          "re": rc["a"][sub].real.tolist(), "im": rc["a"][sub].imag.tolist(),
                          "beta": rc["beta"][sub].tolist(), "mask": rc["mask"][sub].astype(int).tolist(),
                          "s_final": out["s_final"][0].tolist()}
    stats = run_photonic(W4, bf4["cut"], best[name], batch=B, seed=11)
    demo["runs"][name]["stats"] = {k: v for k, v in stats.items() if k != "cost"}
    log("demo", name, stats["success"])
demo["cpu"] = {k: v for k, v in run_cpu(W4, bf4["cut"])[0].items()}
R["demo4"] = demo

# ------------------------------------------------------------------ 3. scaling
sizes = [4, 8, 12, 16, 20, 24] if not QUICK else [4, 8, 12, 16]
n_graphs = 3 if QUICK else 8
methods = ["A", "A_budget", "B", "B_random", "C"]
R["scaling"] = {"sizes": sizes, "n_graphs": n_graphs, "instances": []}
def scale_job(Ng):
    N, g = Ng
    W = random_weighted_graph(N, seed=1000 * N + g)
    bf = brute_force(W)
    cpu, _ = run_cpu(W, bf["cut"], seed=g)
    rec = {"N": N, "graph": g, "opt": bf["cut"], "n_optimal": bf["n_optimal"],
           "n_states": bf["n_states"], "edges": int((W > 0).sum() // 2), "cpu": cpu, "photonic": {}}
    for m in methods:
        r = run_photonic(W, bf["cut"], best[m], batch=B, seed=g)
        r.pop("cost"); rec["photonic"][m] = r
    return rec

POOL_JOBS = [(N, g) for N in sizes for g in range(n_graphs)]
# ------------------------------------------------------------------ 4. noise sensitivity
NN = 16
ngr = [random_weighted_graph(NN, seed=5000 + g) for g in range(2 if QUICK else 4)]
nopt = [brute_force(W)["cut"] for W in ngr]
sweeps = {"noise": [0.001, 0.01, 0.03, 0.1, 0.3], "phase_err": [0.0, 0.1, 0.2, 0.4, 0.8],
          "detuning_spread": [0.0, 0.1, 0.3, 1.0, 3.0], "det_noise": [0.0, 0.03, 0.1, 0.3, 1.0],
          "amp_err": [0.0, 0.05, 0.1, 0.2, 0.4]}
R["noise"] = {"N": NN, "sweeps": {}}
def noise_job(args):
    m, over = args
    return float(np.mean([run_photonic(W, o, replace(best[m], **over), batch=B, seed=3)["success"]
                          for W, o in zip(ngr, nopt)]))
# ------------------------------------------------------------------ 5. reconfiguration overhead
fbv = [0.1, 0.5, 2.0, 10.0, 50.0]; swv = [0.0, 1.0, 5.0, 20.0]; bud = [0.25, 0.5, 0.75, 1.0]
def plat_job(args):
    plat, m = args
    W = random_weighted_graph(20, seed=20000); o = brute_force(W)["cut"]
    r = run_photonic(W, o, best[m], batch=B, seed=1, platform=plat)
    return {"platform": plat, "method": m, "success": r["success"],
            **{k: float(v) for k, v in r["cost"].items()}, "tts99": r["tts99"], "ets99": r["ets99"]}

def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)): return [clean(v) for v in x]
    if isinstance(x, (np.floating, float)): return None if not np.isfinite(x) else float(x)
    if isinstance(x, np.integer): return int(x)
    if isinstance(x, np.ndarray): return clean(x.tolist())
    return x


def stage2():
    R["scaling"]["instances"] = pmap(scale_job, POOL_JOBS)
    for N in sizes:
        log("scaling N", N, {m: round(float(np.mean([i["photonic"][m]["success"] for i in R["scaling"]["instances"] if i["N"] == N])), 3) for m in methods})
    jobs, keys = [], []
    for par, vals in sweeps.items():
        R["noise"]["sweeps"][par] = {"values": vals}
        for m in ["A", "B", "C"]:
            for v in vals:
                jobs.append((m, {par: v})); keys.append((par, m))
    for (par, m), val in zip(keys, pmap(noise_job, jobs)):
        R["noise"]["sweeps"][par].setdefault(m, []).append(val)
    log("noise done")
    R["overhead"] = {"N": NN,
        "fb_interval": {"values": fbv, "B": pmap(noise_job, [("B", {"fb_interval": v}) for v in fbv])},
        "switch_time": {"values": swv, "C": pmap(noise_job, [("C", {"switch_time": v}) for v in swv])},
        "budget": {"values": bud, "A_budget": pmap(noise_job, [("A_budget", {"budget": v}) for v in bud]),
                   "C": pmap(noise_job, [("C", {"budget": v}) for v in bud])}}
    log("overhead", R["overhead"])
    R["platforms"] = {"assumptions": dict(energy.HW), "platforms": energy.PLATFORMS,
                      "rows": pmap(plat_job, [(p, m) for p in energy.PLATFORMS for m in ["A", "B", "C"]])}
    W = random_weighted_graph(20, seed=20000); o = brute_force(W)["cut"]
    R["platforms"]["cpu"] = run_cpu(W, o)[0]
    json.dump(clean(R), open(OUT, "w"))
    log("wrote", OUT)

OUT = "results/results_quick.json" if QUICK else "results/results.json"
stage2()
