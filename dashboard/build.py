"""Build dashboard/index.html from template.html + results/results.json (real simulation data)."""
import json, os, html
here = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(here, "..", "results", "results.json")))
# trim the payload: drop per-instance CI tuples and cost dicts not used by the page
for inst in R["scaling"]["instances"]:
    for m in inst["photonic"].values():
        m.pop("success_ci", None)
    for m in inst["cpu"].values():
        m.pop("success_ci", None)
def rnd(x):
    if isinstance(x, float): return float(f"{x:.4g}")
    if isinstance(x, list): return [rnd(v) for v in x]
    if isinstance(x, dict): return {k: rnd(v) for k, v in x.items()}
    return x
R = rnd(R)
T = open(os.path.join(here, "template.html")).read()
txt = {
 "__HEADLINE__": "Adaptive optical couplings help in simulation, but the gain lives in the electronics",
 "__LEDE__": "AION-P, a four- to 24-node photonic network simulated with coupled-mode equations and benchmarked on balanced graph bisection. State-dependent coupling feedback (B) beats a fixed network at equal coupling strength. Rewriting the topology onto fewer couplers (C) fails. Simulated annealing on a CPU remains as accurate. No hardware was built.",
 "__BENCH_H__": "Adaptation beats a fixed network at equal coupling range; rewritable topology does not",
 "__BENCH_P__": "8 random weighted graphs per size, 64 restarts each, exact optimum from full enumeration. Photonic success counts the best state that the electronic readout saw during the run. B's final optical state alone is optimal in under 2% of runs at N ≥ 20.",
 "__NOISE_H__": "Coupler calibration error is the decisive weakness: 5% amplitude error breaks both A and B",
 "__OVER_H__": "Adaptation only works if feedback arrives within about two photon lifetimes",
 "__ENERGY_H__": "Only electro-optic lithium niobate keeps an adaptive run in microseconds; thermo-optic tuning makes it milliseconds",
 "__DATE__": html.escape(R["meta"]["date"]),
 "__VERDICT__": "".join(f'<div class="{c}"><h3>{html.escape(h)}</h3><p class="note">{html.escape(p)}</p></div>' for c, h, p in [
   ("mix", "A distinct principle? No.", "Per-edge, state-dependent coupling weights are the breakout and discrete-Lagrangian idea and are close to chaotic amplitude control in coherent Ising machines. We found no evidence of a new computational mechanism."),
   ("pos", "Useful in simulation? Partly.", "At equal peak coupling, adaptive B beats fixed A at every N ≥ 8, and the random-feedback control fails. So the benefit comes from responding to the state, not from extra coupling."),
   ("neg", "Rewritable topology: negative.", "Time-multiplexing the problem onto half the couplers drops success to a few percent at N ≥ 20. It recovers only with all couplers present."),
   ("neg", "Competitive? Not shown.", "Python simulated annealing stays at 88–100% accuracy. B's answers come from electronic best-so-far tracking, the feedback must act within about 2 photon lifetimes, and 5% coupler error breaks it."),
 ]),
}
for k, v in txt.items():
    T = T.replace(k, v)
T = T.replace("__DATA__", json.dumps(R, separators=(",", ":")).replace("</", "<\\/"))
open(os.path.join(here, "index.html"), "w").write(T)
print("dashboard/index.html", round(len(T) / 1024), "KB")
