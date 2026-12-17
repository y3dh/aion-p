"""Benchmark problem instances (seeded and reproducible)."""
import numpy as np
import networkx as nx


def demo_graph_4():
    """Four-node weighted graph with a unique optimal bisection {0,1}|{2,3} (cut = 2)."""
    W = np.array([[0, 3, 1, 0],
                  [3, 0, 0, 1],
                  [1, 0, 0, 3],
                  [0, 1, 3, 0]], float)
    return W


def random_weighted_graph(N, p=0.5, wmax=3, seed=0):
    rng = np.random.default_rng(seed)
    while True:
        G = nx.gnp_random_graph(N, p, seed=int(rng.integers(1 << 30)))
        if nx.is_connected(G):
            break
    W = np.zeros((N, N))
    for i, j in G.edges():
        W[i, j] = W[j, i] = rng.integers(1, wmax + 1)
    return W
