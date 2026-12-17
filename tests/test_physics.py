"""Sanity tests of the model against analytically known behaviour."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from aionp import SimConfig, simulate, ising_from_bisection, demo_graph_4, partition_quality
from aionp.baselines import brute_force, spectral, simulated_annealing


def test_below_threshold_decays():
    # single uncoupled node below threshold: amplitude stays at noise level
    J = np.zeros((2, 2))
    out = simulate(J + 1e-12, SimConfig(T=50, p_end=0.5, xi=0.0, noise=1e-3, track_best=False), batch=16,
                   rng=np.random.default_rng(0))
    assert np.abs(out["a_final"]).max() < 0.05


def test_above_threshold_bistable_amplitude():
    # isolated node above threshold: |x| -> sqrt(p-gamma), y -> 0  (analytic pitchfork)
    J = np.zeros((2, 2))
    out = simulate(J + 1e-12, SimConfig(T=200, p_end=1.5, xi=0.0, noise=1e-3, track_best=False), batch=32,
                   rng=np.random.default_rng(1))
    a = out["a_final"]
    assert np.allclose(np.abs(a.real), np.sqrt(0.5), atol=0.05)
    assert np.abs(a.imag).max() < 0.05
    # both signs occur (symmetry breaking by noise)
    assert (a.real > 0).any() and (a.real < 0).any()


def test_penalty_ground_state_is_balanced_optimum():
    W = demo_graph_4()
    J, lam = ising_from_bisection(W)
    from itertools import product
    S = np.array(list(product([-1, 1], repeat=4)), float)
    E = -0.5 * np.einsum("bi,ij,bj->b", S, J, S)
    s = S[np.argmin(E)]
    cut, imb = partition_quality(W, s)
    assert imb[0] == 0 and cut[0] == brute_force(W)["cut"] == 2.0


def test_baselines_agree_on_small_graph():
    W = demo_graph_4()
    assert spectral(W)["cut"] == 2.0
    assert simulated_annealing(W, rng=np.random.default_rng(0))["cut"] == 2.0


def test_fixed_network_solves_demo():
    W = demo_graph_4(); J, _ = ising_from_bisection(W)
    out = simulate(J, SimConfig(T=100, xi=2.0, p_end=1.0), batch=32, rng=np.random.default_rng(2))
    cut, imb = partition_quality(W, out["s_best"])
    assert ((imb == 0) & (cut == 2.0)).mean() > 0.9
