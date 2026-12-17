"""Optical nodes: microring (or DOPO-like) resonators described by coupled-mode theory.

Each node i carries a slowly varying complex amplitude a_i (rotating frame at the
signal frequency omega_p/2 of a degenerate parametric process). Per-node physical
parameters, in units of the nominal loss rate gamma0:

  gamma_i   : total amplitude decay rate (intrinsic + extrinsic), nominal 1
  delta_i   : detuning of the resonance from omega_p/2 (fabrication disorder)
  g         : gain-saturation coefficient (pump depletion / two-photon absorption proxy)

ESTABLISHED: CMT single-mode resonator equation da/dt = (i*delta - gamma) a + ...
             (Haus, 'Waves and Fields in Optoelectronics', 1984).
MODELLING CHOICE: phase-sensitive (degenerate) parametric gain p*conj(a) with cubic
             saturation -- the standard reduced model used for coherent Ising machines.
"""
from dataclasses import dataclass
import numpy as np


@dataclass
class NodeArray:
    gamma: np.ndarray     # (N,) decay rates
    delta: np.ndarray     # (N,) detunings
    g: float = 1.0        # saturation coefficient

    @property
    def N(self):
        return self.gamma.shape[0]


def make_nodes(N, gamma_spread=0.0, detuning_spread=0.0, g=1.0, rng=None):
    """Create N nodes with optional Gaussian fabrication disorder (relative units)."""
    rng = np.random.default_rng() if rng is None else rng
    gamma = 1.0 + gamma_spread * rng.standard_normal(N)
    gamma = np.clip(gamma, 0.2, None)
    delta = detuning_spread * rng.standard_normal(N)
    return NodeArray(gamma=gamma, delta=delta, g=g)
