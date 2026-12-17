"""Static figures (PNG) from results/results.json -- real simulation output only."""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx

R = json.load(open("results/results.json"))
COL = {"A": "#338ced", "B": "#e76624", "C": "#00a888", "B_random": "#d28e05", "A_budget": "#e24d8b",
       "A_peak": "#0aac23", "B_strong": "#9887ef", "SA": "#bbbbbb", "KL": "#888888", "spectral": "#5c5c5c"}
LAB = {"A": "A fixed", "B": "B adaptive", "C": "C adaptive + rewritable", "B_random": "B with random feedback (control)",
       "A_budget": "A on half the couplers", "A_peak": "A at B's peak coupling", "B_strong": "B with strong coupling",
       "SA": "D: simulated annealing", "KL": "D: Kernighan-Lin", "spectral": "D: spectral"}
plt.rcParams.update({"figure.facecolor": "#11161a", "axes.facecolor": "#11161a", "axes.edgecolor": "#4a5560",
                     "text.color": "#e8edf0", "axes.labelcolor": "#e8edf0", "xtick.color": "#a8b3bb",
                     "ytick.color": "#a8b3bb", "grid.color": "#26303a", "font.size": 10})

# 1. four-node demo
d = R["demo4"]
fig, ax = plt.subplots(3, 3, figsize=(13, 9))
for c, m in enumerate(["A", "B", "C"]):
    r = d["runs"][m]; t = np.array(r["t"]); re = np.array(r["re"]); im = np.array(r["im"])
    for i in range(4):
        ax[0, c].plot(t, re[:, i], lw=1.6, label=f"node {i}")
        ax[1, c].plot(t, np.angle(re[:, i] + 1j * im[:, i]), lw=1.2)
    beta = np.array(r["beta"]); mask = np.array(r["mask"])
    for (i, j) in [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]:
        ax[2, c].plot(t, (1 + beta[:, i, j]) * mask[:, i, j], lw=1.4, label=f"{i}-{j}")
    ax[0, c].set_title(LAB[m]); ax[0, c].set_ylabel("Re a (in-phase quadrature)")
    ax[1, c].set_ylabel("phase arg a (rad)"); ax[2, c].set_ylabel("coupling multiplier (1+β)·m")
    ax[2, c].set_xlabel("time (photon lifetimes)")
    for a_ in ax[:, c]: a_.grid(True, lw=0.5)
ax[0, 0].legend(fontsize=8); ax[2, 0].legend(fontsize=8, ncol=3)
fig.suptitle("Four-node network: signal evolution (simulation)"); fig.tight_layout()
fig.savefig("figures/fig1_four_node_dynamics.png", dpi=150); plt.close(fig)

# 2. scaling
S = R["scaling"]; sizes = S["sizes"]
methods = [m for m in ["A", "A_peak", "B", "B_strong", "B_random", "A_budget", "C"] if m in S["instances"][0]["photonic"]]
fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
for m in methods:
    y = [np.mean([i["photonic"][m]["success"] for i in S["instances"] if i["N"] == N]) for N in sizes]
    ax[0].plot(sizes, y, "-o", color=COL[m], lw=2, ms=6, label=LAB[m])
for m in ["SA", "KL", "spectral"]:
    y = [np.mean([i["cpu"][m]["success"] for i in S["instances"] if i["N"] == N]) for N in sizes]
    ax[0].plot(sizes, y, "--s", color=COL[m], lw=1.5, ms=5, label=LAB[m])
ax[0].set_xlabel("nodes N"); ax[0].set_ylabel("P(optimal bisection)"); ax[0].grid(True, lw=.5); ax[0].legend(fontsize=7)
for m in ["A", "B", "C"]:
    y = [np.nanmedian([i["photonic"][m]["tts99"] or np.nan for i in S["instances"] if i["N"] == N]) for N in sizes]
    ax[1].semilogy(sizes, y, "-o", color=COL[m], lw=2, label=LAB[m] + " (modelled TFLN hardware)")
for m in ["exact", "SA", "KL"]:
    y = [np.nanmedian([i["cpu"][m]["tts99"] or np.nan for i in S["instances"] if i["N"] == N]) for N in sizes]
    ax[1].semilogy(sizes, y, "--s", color=COL.get(m, "#e8edf0"), lw=1.5, label=f"D: {m} (measured, Python CPU)")
ax[1].set_xlabel("nodes N"); ax[1].set_ylabel("median time-to-solution 99% (s)"); ax[1].grid(True, lw=.5); ax[1].legend(fontsize=7)
fig.tight_layout(); fig.savefig("figures/fig2_scaling.png", dpi=150); plt.close(fig)

# 3. noise sensitivity
NS = R["noise"]["sweeps"]
fig, ax = plt.subplots(1, len(NS), figsize=(16, 3.6))
for k, (par, v) in enumerate(NS.items()):
    for m in ["A", "B", "C"]:
        ax[k].plot(range(len(v["values"])), v[m], "-o", color=COL[m], lw=2, label=LAB[m])
    ax[k].set_xticks(range(len(v["values"]))); ax[k].set_xticklabels(v["values"]); ax[k].set_title(par)
    ax[k].set_ylim(-0.03, 1.03); ax[k].grid(True, lw=.5)
ax[0].set_ylabel(f"P(optimal), N={R['noise']['N']}"); ax[0].legend(fontsize=7)
fig.tight_layout(); fig.savefig("figures/fig3_noise.png", dpi=150); plt.close(fig)

# 4. overhead
O = R["overhead"]
fig, ax = plt.subplots(1, 3, figsize=(13, 3.6))
ax[0].semilogx(O["fb_interval"]["values"], O["fb_interval"]["B"], "-o", color=COL["B"], lw=2)
ax[0].set_xlabel("feedback period (photon lifetimes)"); ax[0].set_ylabel("P(optimal)"); ax[0].set_title("B: feedback latency")
ax[1].plot(O["switch_time"]["values"], O["switch_time"]["C"], "-o", color=COL["C"], lw=2)
ax[1].set_xlabel("switch settling time (lifetimes)"); ax[1].set_title("C: switching overhead")
ax[2].plot(O["budget"]["values"], O["budget"]["C"], "-o", color=COL["C"], lw=2, label=LAB["C"])
ax[2].plot(O["budget"]["values"], O["budget"]["A_budget"], "-o", color=COL["A_budget"], lw=2, label=LAB["A_budget"].replace("half the", "a fraction of"))
ax[2].set_xlabel("fraction of pairs with a physical coupler"); ax[2].set_title("coupler budget"); ax[2].legend(fontsize=7)
for a_ in ax: a_.grid(True, lw=.5); a_.set_ylim(-0.03, 1.03)
fig.tight_layout(); fig.savefig("figures/fig4_overhead.png", dpi=150); plt.close(fig)

# 5. graph + partition
W = np.array(d["W"]); G = nx.from_numpy_array(W); pos = nx.circular_layout(G)
fig, ax = plt.subplots(figsize=(4.5, 4.5))
s = d["opt_s"]
nx.draw_networkx(G, pos, ax=ax, node_color=["#338ced" if x > 0 else "#eb6263" for x in s], edge_color="#a8b3bb",
                 width=[W[u, v] for u, v in G.edges()], font_color="white", node_size=700)
nx.draw_networkx_edge_labels(G, pos, {(u, v): int(W[u, v]) for u, v in G.edges()}, ax=ax, font_color="#11161a")
ax.set_title(f"Four-node instance, optimal bisection (cut = {d['opt_cut']:.0f})"); ax.axis("off")
fig.tight_layout(); fig.savefig("figures/fig5_demo_graph.png", dpi=150); plt.close(fig)
print("figures written")
