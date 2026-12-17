"""Topology control: a limited budget of physical programmable links.

HARDWARE MOTIVATION (assumption, not a measured constraint): an integrated chip may
expose M < N(N-1)/2 independently routable couplers. A problem with more nonzero J_ij
than M must be either (i) statically sparsified, or (ii) time-multiplexed by rewriting
which pairs are physically connected during the run -- "rewritable topology".

The controller holds a boolean mask (B,N,N) of active links. On every rewrite it picks
the M pairs with highest priority and schedules switching. A newly switched-in link is
dead (zero transmission) for `switch_time` (switch settling); switched-out links go to
zero immediately.
"""
import numpy as np


class TopologyController:
    def __init__(self, J, budget_frac, batch, switch_time=1.0):
        N = J.shape[0]
        self.N, self.B = N, batch
        iu = np.triu_indices(N, 1)
        self.iu = iu
        self.npairs = len(iu[0])
        self.M = int(max(1, round(budget_frac * self.npairs)))
        self.switch_time = switch_time
        prio = np.abs(J[iu])
        idx = np.argsort(-prio)[: self.M]
        sel = np.zeros(self.npairs, bool); sel[idx] = True
        self.sel = np.broadcast_to(sel, (batch, self.npairs)).copy()
        self.ready_at = np.zeros((batch, self.npairs))  # time at which link becomes live
        self.n_switch_events = 0

    def mask(self, t):
        live = self.sel & (t >= self.ready_at)
        m = np.zeros((self.B, self.N, self.N))
        m[:, self.iu[0], self.iu[1]] = live
        return m + np.transpose(m, (0, 2, 1))

    def rewrite(self, priority_full, t):
        """priority_full: (B,N,N) score; choose top-M pairs per trial."""
        pr = priority_full[:, self.iu[0], self.iu[1]]
        idx = np.argsort(-pr, axis=1)[:, : self.M]
        new = np.zeros_like(self.sel)
        np.put_along_axis(new, idx, True, axis=1)
        switched_in = new & ~self.sel
        self.ready_at = np.where(switched_in, t + self.switch_time, self.ready_at)
        self.n_switch_events += int(switched_in.sum() + (self.sel & ~new).sum())
        self.sel = new
