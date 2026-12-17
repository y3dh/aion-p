"""Supplementary fairness controls, appended to results/results.json:
 (1) A_peak: fixed network with coupling equal to B's PEAK coupling xi_B*(1+beta_max),
     i.e. equal hardware coupling range -- isolates 'adaptation' from 'more coupling'.
 (2) B_strong: adaptive law given the same high-coupling range A was allowed (fair tuning).
Each is tuned on the same N=20 tuning graphs, then evaluated on the same scaling instances."""
import os, json, itertools
os.environ.setdefault("OMP_NUM_THREADS", "1")
from dataclasses import replace, asdict
import multiprocessing as mp
import numpy as np
from aionp import SimConfig, random_weighted_graph
from aionp.baselines import brute_force
from aionp.benchmark import run_photonic

R = json.load(open("results/results.json"))
cfgB = SimConfig(**R["configs"]["B"])
peak = cfgB.xi * (1 + cfgB.beta_max)
tune = [random_weighted_graph(20, seed=s) for s in (100, 101, 102)]
topt = [brute_force(W)["cut"] for W in tune]

def tscore(cfg):
    return float(np.mean([run_photonic(W, o, cfg, batch=32, seed=7)["success"] for W, o in zip(tune, topt)]))

def pmap(f, xs):
    with mp.get_context("fork").Pool(os.cpu_count()) as P:
        return P.map(f, xs, chunksize=1)

gridA = [SimConfig(T=cfgB.T, xi=peak, p_end=p) for p in (0.5, 1.0, 1.2)]
gridB = [replace(cfgB, xi=xi, p_end=p, eta=e) for xi, p, e in itertools.product([16, 32], [0.5, 1.2], [0.3, 1.0])]
sA, sB = pmap(tscore, gridA), pmap(tscore, gridB)
best = {"A_peak": gridA[int(np.argmax(sA))], "B_strong": gridB[int(np.argmax(sB))]}
print("A_peak", max(sA), best["A_peak"].p_end, "| B_strong", max(sB), best["B_strong"].xi, best["B_strong"].p_end, best["B_strong"].eta, flush=True)
R["configs"].update({k: asdict(v) for k, v in best.items()})
R["tuning"]["grid"]["A_peak"] = [{"xi": c.xi, "p_end": c.p_end, "score": s} for c, s in zip(gridA, sA)]
R["tuning"]["grid"]["B_strong"] = [{"xi": c.xi, "p_end": c.p_end, "eta": c.eta, "score": s} for c, s in zip(gridB, sB)]

def job(i):
    inst = R["scaling"]["instances"][i]
    W = random_weighted_graph(inst["N"], seed=1000 * inst["N"] + inst["graph"])
    out = {}
    for m, c in best.items():
        r = run_photonic(W, inst["opt"], c, batch=R["meta"]["batch"], seed=inst["graph"]); r.pop("cost")
        out[m] = r
    return out

res = pmap(job, list(range(len(R["scaling"]["instances"]))))
for inst, r in zip(R["scaling"]["instances"], res):
    inst["photonic"].update(r)
R["supplementary"] = {"peak_coupling_B": peak, "note": "A_peak = fixed coupling at B's peak coupling; B_strong = adaptive with A-like coupling range"}
json.dump(R, open("results/results.json", "w"))
for N in R["scaling"]["sizes"]:
    rows = [i for i in R["scaling"]["instances"] if i["N"] == N]
    print(N, {m: round(float(np.mean([i["photonic"][m]["success"] for i in rows])), 3) for m in rows[0]["photonic"]}, flush=True)
