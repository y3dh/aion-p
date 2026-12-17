"""Photodetection / readout.

Balanced homodyne detection against a local oscillator phase-locked to the pump
half-frequency measures the in-phase quadrature Re(a_i); spin = sign. Detection noise
is additive Gaussian on the quadrature (shot + electronic noise proxy).
"""
import numpy as np


def homodyne_spins(a, det_noise=0.0, rng=None):
    x = a.real
    if det_noise > 0:
        rng = np.random.default_rng() if rng is None else rng
        x = x + det_noise * rng.standard_normal(x.shape)
    s = np.sign(x); s[s == 0] = 1
    return s


def ising_energy(J, s):
    """E = -sum_{i<j} J_ij s_i s_j for batch s (B,N)."""
    return -0.5 * np.einsum("bi,ij,bj->b", s, J, s)


def partition_quality(W, s):
    """Return cut weight (B,) and imbalance |sum s| (B,)."""
    W = np.asarray(W, float)
    s = np.atleast_2d(s)
    cut = 0.25 * (W.sum() - np.einsum("bi,ij,bj->b", s, W, s))
    return cut, np.abs(s.sum(1))
