"""D: conventional numerical baselines for balanced min-bisection (run on the CPU)."""
import time
from itertools import combinations
import numpy as np
import networkx as nx


def brute_force(W):
    """Exact optimum by enumerating balanced partitions (node 0 fixed to side +1)."""
    N = W.shape[0]
    t0 = time.perf_counter()
    from itertools import islice
    gen = combinations(range(1, N), N // 2 - 1)
    best, best_s, n_opt, n_states = np.inf, None, 0, 0
    while True:
        chunk = list(islice(gen, 200_000))
        if not chunk:
            break
        combos = np.array(chunk, dtype=int).reshape(len(chunk), -1)
        S = -np.ones((len(combos), N)); S[:, 0] = 1
        if combos.shape[1]:
            np.put_along_axis(S, combos, 1, axis=1)
        cut = 0.25 * (W.sum() - np.einsum("bi,ij,bj->b", S, W, S))
        k = int(np.argmin(cut)); n_states += len(S)
        if cut[k] < best - 1e-9:
            best, best_s, n_opt = cut[k], S[k].copy(), int(np.sum(np.isclose(cut, cut[k])))
        elif np.isclose(cut[k], best):
            n_opt += int(np.sum(np.isclose(cut, best)))
    return dict(cut=float(best), s=best_s, time=time.perf_counter() - t0, n_optimal=n_opt,
                n_states=n_states)


def simulated_annealing(W, sweeps=200, T0=None, T1=0.05, rng=None):
    """Balance-preserving swap SA. Returns cut, spins, wall time."""
    rng = np.random.default_rng() if rng is None else rng
    N = W.shape[0]
    t0 = time.perf_counter()
    s = np.ones(N); s[rng.permutation(N)[: N // 2]] = -1
    h = W @ s
    cut = 0.25 * (W.sum() - s @ h)
    T0 = W.sum(1).max() if T0 is None else T0
    nmoves = sweeps * N
    temps = T0 * (T1 / T0) ** (np.arange(nmoves) / max(1, nmoves - 1))
    best = cut; best_s = s.copy()
    for T in temps:
        plus = np.flatnonzero(s > 0); minus = np.flatnonzero(s < 0)
        i = plus[rng.integers(len(plus))]; j = minus[rng.integers(len(minus))]
        d = s[i] * h[i] + s[j] * h[j] + 2 * W[i, j]
        if d <= 0 or rng.random() < np.exp(-d / T):
            h -= 2 * s[i] * W[:, i] + 2 * s[j] * W[:, j]
            s[i] = -s[i]; s[j] = -s[j]
            cut += d
            if cut < best - 1e-12:
                best = cut; best_s = s.copy()
    return dict(cut=float(best), s=best_s, time=time.perf_counter() - t0)


def kernighan_lin(W, seed=0):
    G = nx.from_numpy_array(W)
    t0 = time.perf_counter()
    A, B = nx.algorithms.community.kernighan_lin_bisection(G, weight="weight", seed=seed)
    dt = time.perf_counter() - t0
    s = np.array([1.0 if i in A else -1.0 for i in range(W.shape[0])])
    cut = 0.25 * (W.sum() - s @ W @ s)
    return dict(cut=float(cut), s=s, time=dt)


def spectral(W):
    """Fiedler-vector bisection split at the median (deterministic)."""
    t0 = time.perf_counter()
    L = np.diag(W.sum(1)) - W
    vals, vecs = np.linalg.eigh(L)
    v = vecs[:, 1]
    order = np.argsort(v)
    s = np.ones(W.shape[0]); s[order[: W.shape[0] // 2]] = -1
    cut = 0.25 * (W.sum() - s @ W @ s)
    return dict(cut=float(cut), s=s, time=time.perf_counter() - t0)
