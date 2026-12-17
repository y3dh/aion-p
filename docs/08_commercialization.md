# AION-P — Commercialization assessment

**Bottom line: not commercially viable on current evidence.** This is a research-stage idea. Its simulated
advantages are conditional (§07) and do not survive a comparison with digital baselines at the sizes tested.

## Market context
* The target workloads are combinatorial optimisation (partitioning, scheduling, portfolio choice, routing). They are well served by
  mature software: METIS-class partitioners, commercial MILP solvers, GPU simulated-bifurcation and annealers.
  Hardware Ising machines (optical CIMs, digital annealer ASICs, quantum annealers) have existed for several years. They have
  not displaced software, mainly because of embedding and penalty overheads and limited problem size.
* Graph partitioning in practice involves 10⁵–10⁹ nodes with sparse structure. An all-to-all spatial photonic
  network with O(N²) couplers cannot address that scale.

## Technical barriers
1. **Coupler count:** O(N²) phase shifters and calibration, plus static power (§04).
2. **Loop latency:** adaptation must act within ~2 photon lifetimes (§07). Digital electronics is 10–100× too slow for Q ~ 10⁶ rings.
3. **Encoding overhead:** penalty terms make J dense and degrade solution quality.
4. **Baseline strength:** at the sizes tested, a 2-ms Kernighan–Lin pass or a sub-second exact enumeration solves the problem.

## Where value could exist (speculative, untested)
* **Physics and IP:** per-edge adaptive coupling on EO photonic meshes as a *research instrument* for
  adaptive-network physics. A scientific contribution, not a product.
* **Components:** low-latency EO coupling meshes with fast closed-loop calibration are useful beyond AION-P
  (programmable photonics, optical switching), and that market exists today.
* **Embedded real-time solvers:** only if a workload needs microsecond-latency answers to small (N ≲ 100),
  dense problems *already in the optical domain* (for example, optical network resource allocation). This is a niche hypothesis that needs
  a customer-discovery check.

## Intellectual property
A freedom-to-operate review is needed for: measurement-feedback CIM patents, amplitude-control patents and
programmable-mesh patents. The candidate novel claims (per-edge frustration feedback in hardware couplers;
frustration-prioritised time-multiplexing of a coupler budget) are narrow. In our simulation the second one
*hurts* performance, which argues against filing it.
