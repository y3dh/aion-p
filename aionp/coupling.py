"""Programmable couplings and the Ising encoding of balanced graph bisection.

Balanced min-bisection on weighted graph W (N even): find s in {-1,+1}^N, sum(s)=0,
minimising cut(s) = sum_{i<j} W_ij (1 - s_i s_j)/2.

Penalty form (Lucas, Front. Phys. 2, 5 (2014) gives this standard construction):
   E(s) = -sum_{i<j} W_ij s_i s_j + lam*(sum_i s_i)^2
        = -sum_{i<j} J_ij s_i s_j + const,   J_ij = W_ij - 2*lam.
If lam > d_max/2 (d_max = max weighted degree) any imbalanced state has higher E than
the best balanced state reachable by a single flip, so ground states are balanced.

Optical implementation: the CMT coupling term is i*H_c a with H_c Hermitian for a
lossless directional coupler. To realise the *dissipative* (real) coupling that an
Ising machine needs, the injected field must arrive with a pi/2 phase offset:
   i*H_c,ij = xi * J_ij * exp(i*phi_ij),  phi_ij = 0 ideally  ->  H_c,ij = -i xi J_ij e^{i phi_ij}
so H_c is anti-Hermitian (gain/loss-type). Physically this means the coupling network
is NOT a closed unitary mesh: it needs taps/injection with loss, i.e. it is open.
phi_ij != 0 (phase error) leaks signal into the de-amplified quadrature.
"""
import numpy as np


def ising_from_bisection(W, lam=None):
    W = np.asarray(W, float)
    deg = W.sum(1)
    if lam is None:
        lam = 0.5 * deg.max() + 0.25
    J = W - 2.0 * lam
    np.fill_diagonal(J, 0.0)
    return J, lam


def normalise(J):
    """Scale J so its spectral radius is 1 (coupler transmissions are bounded)."""
    r = np.max(np.abs(np.linalg.eigvalsh(J)))
    return J / r if r > 0 else J


def coupling_matrix(J, xi, phase_err=0.0, amp_err=0.0, batch=1, rng=None):
    """Batch of physical coupling matrices C (B,N,N), complex.

    phase_err : std (rad) of static, reciprocal phase error per link
    amp_err   : relative std of coupler amplitude programming error
    """
    rng = np.random.default_rng() if rng is None else rng
    N = J.shape[0]
    C = np.broadcast_to(xi * J, (batch, N, N)).astype(complex)
    if phase_err > 0 or amp_err > 0:
        ph = phase_err * rng.standard_normal((batch, N, N))
        am = 1.0 + amp_err * rng.standard_normal((batch, N, N))
        ph = np.triu(ph, 1); ph = ph + np.transpose(ph, (0, 2, 1))   # reciprocal link
        am = np.triu(am, 1); am = am + np.transpose(am, (0, 2, 1))
        C = C * am * np.exp(1j * ph)
    return C
