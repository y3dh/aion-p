"""Time evolution of the AION-P network (stochastic coupled-mode equations).

Model (dimensionless, t in units of 1/gamma0):

  da_i/dt = (i*delta_i - gamma_i) a_i                       # resonator (established CMT)
          + p(t) * conj(a_i)                                 # phase-sensitive gain (modelling choice)
          - g |a_i|^2 a_i                                    # gain saturation (phenomenological)
          + sum_j  m_ij(t) * xi * J_ij * (1+beta_ij(t)) * e^{i phi_ij} * a_j   # programmable coupling = i*H(t) a
          + sigma * xi_i(t)                                  # complex white noise (spontaneous/vacuum proxy)

In the notation of the brief:  da/dt = [iH(t) - Gamma] a + s(t) + N(a),
  Gamma = diag(gamma),  H(t) = H0 + dH(t),  H0 = diag(delta) - i*xi*J*e^{i phi},
  dH(t) = -i*xi*J o (beta(t) o m(t) - 1)   (o = elementwise),
  s(t) = noise, N(a) = p conj(a) - g|a|^2 a.

AION-P HYPOTHESIS -- adaptive interaction law dH/dt = F(a, H, P), realised as an
electronic measurement-feedback loop with period fb_interval:
   x_i   = Re(a_i) + detection noise            (homodyne measurement)
   u_i   = tanh(x_i / x_ref)                    (soft spin)
   f_ij  = (1 - sign(J_ij) u_i u_j) / 2         (edge frustration in [0,1])
   dbeta_ij/dt = eta * f_ij - kappa * beta_ij,  0 <= beta_ij <= beta_max
Frustrated relations are reinforced, so persistently violated constraints gain weight
and destabilise local minima. NOTE (prior art): this is structurally the clause/edge
weighting idea of discrete Lagrangian / breakout local search, and close in spirit to
amplitude-heterogeneity correction (Leleu et al., PRL 122, 040607, 2019), which adapts
per-node rather than per-edge weights.
"""
from dataclasses import dataclass, field
import numpy as np
from .coupling import coupling_matrix, normalise
from .nodes import make_nodes
from .topology import TopologyController
from .measurement import homodyne_spins, ising_energy


@dataclass
class SimConfig:
    T: float = 100.0
    dt: float = 0.02
    p_end: float = 1.5          # final pump (isolated-node threshold = gamma = 1)
    ramp_frac: float = 0.7
    g: float = 1.0
    xi: float = 0.5             # coupling scale after normalising spectral radius of J to 1
    noise: float = 0.01
    det_noise: float = 0.0      # homodyne noise used by feedback (and final readout)
    phase_err: float = 0.0
    amp_err: float = 0.0
    detuning_spread: float = 0.0
    gamma_spread: float = 0.0
    adaptive: bool = False
    eta: float = 0.1
    kappa: float = 0.02
    beta_max: float = 3.0
    fb_interval: float = 0.5    # feedback latency/period, in photon lifetimes
    budget: float = None        # fraction of pairs physically linkable; None = all
    rewrite: bool = False
    rewrite_interval: float = 10.0
    switch_time: float = 1.0
    adaptive_mode: str = "frustration"  # 'frustration' (AION-P law) | 'random' (control: state-independent)
    track_best: bool = True     # electronic best-so-far tracking at feedback samples
    record_every: int = 0       # >0 -> record trajectories (for trial 0..)


def simulate(J, cfg: SimConfig, batch=64, rng=None):
    rng = np.random.default_rng() if rng is None else rng
    Jn = normalise(J)
    N = J.shape[0]
    nodes = make_nodes(N, cfg.gamma_spread, cfg.detuning_spread, cfg.g, rng)
    C0 = coupling_matrix(Jn, cfg.xi, cfg.phase_err, cfg.amp_err, batch, rng)
    sgnJ = np.sign(Jn)
    lin = (1j * nodes.delta - nodes.gamma)[None, :]
    a = cfg.noise * (rng.standard_normal((batch, N)) + 1j * rng.standard_normal((batch, N))) / np.sqrt(2)
    beta = np.zeros((batch, N, N))
    topo = None
    if cfg.budget is not None:
        topo = TopologyController(Jn, cfg.budget, batch, cfg.switch_time)
    # explicit Euler-Maruyama: keep dt * (largest rate) <= 0.25 for stability/accuracy
    rate = cfg.xi * (1 + (cfg.beta_max if cfg.adaptive else 0)) + cfg.p_end + 1.0
    dt = min(cfg.dt, 0.25 / rate)
    nsteps = int(round(cfg.T / dt))
    fb_every = max(1, int(round(cfg.fb_interval / dt)))
    rw_every = max(1, int(round(cfg.rewrite_interval / dt)))
    rec_every = max(1, int(round(cfg.record_every * 0.02 / dt))) if cfg.record_every else 0
    x_ref = 0.1 * np.sqrt(max(cfg.p_end - 1.0, 0.05))
    sq = cfg.noise * np.sqrt(dt / 2)
    best_E = np.full(batch, np.inf); best_s = np.ones((batch, N))
    n_fb = 0
    n_read = 0
    rec = {"t": [], "a": [], "beta": [], "mask": [], "p": []} if cfg.record_every else None
    mask = topo.mask(0.0) if topo else None
    Ceff = C0 if mask is None else C0 * mask

    for k in range(nsteps):
        t = k * dt
        p = cfg.p_end * min(1.0, t / (cfg.ramp_frac * cfg.T))
        need_update = False
        if topo is not None and (k % 10 == 0):
            mask = topo.mask(t); need_update = True
        if cfg.adaptive and k > 0 and k % fb_every == 0:
            x = a.real + cfg.det_noise * rng.standard_normal(a.shape)
            u = np.tanh(x / x_ref)
            if cfg.adaptive_mode == "random":
                f = rng.random((batch, N, N)); f = np.triu(f, 1); f = f + np.transpose(f, (0, 2, 1))
            else:
                f = 0.5 * (1.0 - sgnJ[None] * u[:, :, None] * u[:, None, :])
            beta += cfg.fb_interval * (cfg.eta * f - cfg.kappa * beta)
            np.clip(beta, 0.0, cfg.beta_max, out=beta)
            n_fb += 1
            need_update = True
        if cfg.track_best and k % fb_every == 0 and t > cfg.ramp_frac * cfg.T * 0.5:
            s = homodyne_spins(a, cfg.det_noise, rng)
            n_read += 1
            E = ising_energy(J, s)
            better = E < best_E
            best_E[better] = E[better]; best_s[better] = s[better]
        if topo is not None and cfg.rewrite and k > 0 and k % rw_every == 0:
            x = a.real
            u = np.tanh(x / x_ref)
            f = 0.5 * (1.0 - sgnJ[None] * u[:, :, None] * u[:, None, :])
            prio = np.abs(Jn)[None] * (1.0 + beta) * (f + 0.05)
            topo.rewrite(prio, t)
            mask = topo.mask(t); need_update = True
        if need_update:
            Ceff = C0 * (1.0 + beta) if cfg.adaptive else C0
            if mask is not None:
                Ceff = Ceff * mask
        coup = np.einsum("bij,bj->bi", Ceff, a)
        da = lin * a + p * np.conj(a) - nodes.g * (np.abs(a) ** 2) * a + coup
        a = a + dt * da + sq * (rng.standard_normal(a.shape) + 1j * rng.standard_normal(a.shape))
        if rec is not None and k % rec_every == 0:
            rec["t"].append(t); rec["a"].append(a[0].copy()); rec["p"].append(p)
            rec["beta"].append(beta[0].copy())
            rec["mask"].append(mask[0].copy() if mask is not None else np.ones((N, N)) - np.eye(N))

    s_final = homodyne_spins(a, cfg.det_noise, rng)
    E_final = ising_energy(J, s_final)
    if cfg.track_best:
        better = E_final < best_E
        best_s[better] = s_final[better]
    else:
        best_s = s_final
    out = dict(s_final=s_final, s_best=best_s, a_final=a, n_feedback=n_fb, n_readouts=n_read + 1, dt=dt,
               n_switch=(topo.n_switch_events / batch if topo else 0.0),
               budget_links=(topo.M if topo else N * (N - 1) // 2), nsteps=nsteps)
    if rec is not None:
        out["record"] = {k2: np.array(v) for k2, v in rec.items()}
    return out
