# AION-P — Literature and prior-art review

> **Citation integrity note.** These references come from the published record as known to the
> authors of this document. They were **not** re-fetched or DOI-checked during this work session. Check
> every citation against the publisher before external use. No result is attributed to a paper
> beyond what is commonly reported about it. Where we are unsure of a detail, we leave it out rather than guess.

## 1. Photonic and physical Ising machines (closest prior art)

| Work | What it established | Relevance to AION-P |
|---|---|---|
| Inagaki et al., *Science* 354, 603 (2016): 2000-node coherent Ising machine | Time-multiplexed degenerate OPO pulses in a fibre ring. Coupling by **measurement-feedback**: homodyne readout → FPGA matrix-vector product → injection | Couplings are applied electronically every round trip, so a CIM can already rewrite J and topology between round trips. **Direct prior art for adaptive coupling and rewritable topology (A→C).** |
| McMahon et al., *Science* 354, 614 (2016): 100-spin all-to-all programmable CIM | Same measurement-feedback architecture; programmable all-to-all J | Same as above |
| Hamerly et al., *Sci. Adv.* 5, eaau0823 (2019) | CIM vs. quantum annealer performance comparison | Benchmarking methodology |
| Okawachi et al., *Nat. Commun.* 11, 4119 (2020) | Chip-based **coupled degenerate OPOs** in silicon nitride (χ⁽³⁾) | The integrated, spatially coupled node of AION-P has been demonstrated at small scale |
| Pierangeli, Marcucci & Conti, *PRL* 122, 213902 (2019) | Large-scale spatial-light-modulator Ising machine | Free-space alternative; fixed coupling form |
| Roques-Carmes et al., *Nat. Commun.* 11, 249 (2020); Prabhu et al., *Optica* 7, 551 (2020) | Recurrent photonic Ising machines on programmable MZI meshes plus electronic nonlinearity and noise | **Same hardware family as AION-P**: MZI meshes, photodetection, electronic feedback |
| Kalinin & Berloff, *Sci. Rep.* 8, 17791 (2018) | Gain-dissipative minimisation of spin Hamiltonians; feedback on gain | Adaptive gain control |
| Leleu et al., *PRL* 122, 040607 (2019); Leleu et al., *Commun. Phys.* 4, 266 (2021) | **Amplitude-heterogeneity correction / chaotic amplitude control (CAC)**: auxiliary error variables modulate the effective coupling per node and destabilise local minima | Closest *algorithmic* prior art. AION-P's per-edge β is a variation of it |
| Wang & Roychowdhury (2019), oscillator-based Ising machines | Sub-harmonic injection locking binarises phase in electronic or other oscillators | Phase-binarisation by locking is not specific to optics |
| Goto, Tatsumura & Dixon, *Sci. Adv.* 5, eaav2372 (2019): simulated bifurcation | **Digital** simulation of bifurcation dynamics, fast on GPUs and FPGAs | Strong baseline: digital emulation of the same physics |
| Mohseni, McMahon & Byrnes, *Nat. Rev. Phys.* 4, 363 (2022) | Review of Ising-machine hardware | Survey context |

## 2. Analog dynamics with adaptive constraint weights

| Work | Mechanism | Relation to AION-P |
|---|---|---|
| Hopfield & Tank, *Biol. Cybern.* 52, 141 (1985) | Analog neural network energy descent for optimisation | Gradient-flow ancestor of §4 of the mathematics document |
| Morris, AAAI (1993): breakout method | Raise the weight of violated constraints at local minima | **Same principle as dβ/dt = η f** |
| Shang & Wah, *J. Global Optim.* 12, 61 (1998): discrete Lagrangian method | Lagrange multipliers grow on unsatisfied clauses | Same principle |
| Ercsey-Ravasz & Toroczkai, *Nat. Phys.* 7, 966 (2011) | Continuous-time SAT solver; auxiliary weights grow exponentially on unsatisfied clauses | Continuous-time, physical-dynamics version of the same idea |
| Molnár et al., *Nat. Commun.* 9, 4864 (2018) | Continuous-time MaxSAT solver | Same |

## 3. Adaptive (co-evolutionary) networks

| Work | Content |
|---|---|
| Gross & Blasius, *J. R. Soc. Interface* 5, 259 (2008) | Review: networks whose topology co-evolves with node states |
| Aoki & Aoyagi, *PRL* 102, 034101 (2009) | Phase oscillators whose couplings co-evolve with their phases |
| Berner et al., *Physics Reports* 1031, 1 (2023) | Review of adaptive dynamical networks |

The dynamical systems theory of "relationships that change with the states they connect" is mature.
AION-P does not introduce a new class of dynamical system.

## 4. Optical neural networks and programmable photonics

| Work | Content |
|---|---|
| Reck et al., *PRL* 73, 58 (1994); Clements et al., *Optica* 3, 1460 (2016) | Universal unitary meshes of beamsplitters and MZIs |
| Carolan et al., *Science* 349, 711 (2015) | Universal reprogrammable linear optics |
| Shen et al., *Nat. Photonics* 11, 441 (2017) | Coherent nanophotonic circuit for neural network inference |
| Hughes et al., *Optica* 5, 864 (2018) | In-situ backpropagation training of photonic neural networks |
| Pérez et al., *Nat. Commun.* 8, 636 (2017); Bogaerts et al., *Nature* 586, 207 (2020) | General-purpose programmable photonic circuits (meshes reconfigured as a "photonic FPGA") |
| Lin et al., *Science* 361, 1004 (2018) | Diffractive deep neural networks |
| Feldmann et al., *Nature* 589, 52 (2021) | Integrated photonic tensor core (phase-change memory, frequency combs) |
| Ashtiani, Geers & Aflatouni, *Nature* 606, 501 (2022) | On-chip end-to-end photonic deep neural network |
| Wetzstein et al., *Nature* 588, 39 (2020) | Review of deep optics and photonics for inference |

Reconfigurable couplings and topology are the defining feature of programmable photonics.
There, reconfiguration happens *between* tasks. In AION-P it is meant to happen *during* computation and
to depend on the state.

## 5. Photonic reservoir computing

| Work | Content |
|---|---|
| Appeltant et al., *Nat. Commun.* 2, 468 (2011) | Reservoir computing with a single delayed nonlinear node |
| Larger et al., *Opt. Express* 20, 3241 (2012) | Optoelectronic reservoir computing |
| Brunner et al., *Nat. Commun.* 4, 1364 (2013) | Photonic reservoir at high data rates using transients |
| Vandoorne et al., *Nat. Commun.* 5, 3541 (2014) | Passive silicon-photonics reservoir |
| Tanaka et al., *Neural Networks* 115, 100 (2019) | Review of physical reservoir computing |

A reservoir uses *fixed* random internal couplings and trains only the readout. AION-P is the opposite design choice.

## 6. Adaptive weights inside photonic hardware

| Work | Content |
|---|---|
| Feldmann et al., *Nature* 569, 208 (2019) | All-optical spiking neurosynaptic network with phase-change synapses and self-learning |
| Ríos et al., *Sci. Adv.* 5, eaau5759 (2019) | In-memory computing on a photonic platform (phase-change memory) |

Optically written, non-volatile weights are a possible route to a local, non-electronic version of
F(a, H). It is slow, and endurance is limited.

## 7. Platform references

| Work | Content |
|---|---|
| Haus, *Waves and Fields in Optoelectronics* (1984) | Coupled-mode theory |
| Harris et al., *Opt. Express* 22, 10487 (2014) | Efficient thermo-optic phase shifters in silicon |
| Wang et al., *Nature* 562, 101 (2018) | CMOS-voltage thin-film lithium niobate electro-optic modulators |
| Zhang et al., *Optica* 4, 1536 (2017) | Ultra-high-Q thin-film lithium niobate microrings |

## 8. Classical partitioning

Kernighan & Lin, *Bell Syst. Tech. J.* 49, 291 (1970); Fiedler (1973) spectral bisection;
Karypis & Kumar, *SIAM J. Sci. Comput.* 20, 359 (1998) (METIS, the multilevel standard). Production partitioners
handle graphs with millions of nodes in seconds. **That is the bar any physical partitioner must meet.**

---

## 9. Novelty comparison

| Feature | Reservoir | ONN (mesh) | Programmable photonics | CIM (measurement-feedback) | CAC / analog SAT | **AION-P** |
|---|---|---|---|---|---|---|
| Optical states encode variables | ✓ | ✓ | ✓ | ✓ | – (electronic or digital) | ✓ |
| Programmable couplings | ✗ (fixed) | ✓ (static per task) | ✓ | ✓ (electronic) | ✓ (digital) | ✓ |
| Couplings change *during* a computation | ✗ | ✗ | ✗ | ✓ possible, every round trip | ✓ | ✓ |
| Change depends on the current state | ✗ | ✗ (training only) | ✗ | ✓ in CAC-CIM variants | ✓ | ✓ |
| Per-*edge* (relational) adaptive weights | ✗ | ✗ | ✗ | rarely; usually per node | ✓ (clause weights) | ✓ |
| Topology rewriting under a coupler budget | ✗ | ✗ | ✓ (between tasks) | implicit (FPGA can route anything) | n/a | ✓ (frustration-prioritised) |
| Bistable nonlinear optical node | ✓ various | ✗ usually | ✗ | ✓ | n/a | ✓ |

## 10. Verdict on novelty

1. **No new computational principle.** "Programmable relationships that adapt to the states they connect" is already
   (a) a well-studied class of adaptive dynamical networks, (b) the core of breakout,
   discrete Lagrangian methods and continuous-time SAT solvers, and (c) implemented on photonic hardware through
   measurement-feedback CIMs with amplitude control. We find no evidence that AION-P is a distinct mechanism
   at the level of principle.
2. **Possibly distinct engineering choices**, which are candidates for incremental contributions:
   * per-edge (not per-node) frustration feedback applied to *spatially integrated* optical couplers, rather than
     to an FPGA's matrix product;
   * time-multiplexing a dense problem onto a *budget* of physical couplers with state-dependent
     priority; we found no direct precedent for this, but a targeted patent search is needed;
   * thin-film lithium niobate electro-optic couplers that make the adaptation loop as fast as the photon lifetime
     (ns), which thermo-optic Si and SiN cannot do.
3. Whether these choices give any computational advantage is an empirical question. See
   `07_validation_report.md`.
