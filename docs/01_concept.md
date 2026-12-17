# AION-P — Scientific concept

**AION-P (Adaptive Interaction-based Optical Network)** is a *speculative* photonic architecture. It asks whether
couplings between optical oscillators that are programmable, depend on the network's state, and can be reconfigured during a computation
form a distinct and useful way of computing.

## Concept in one paragraph
N microring resonators, pumped for degenerate parametric gain, each settle into one of two phase states (0 or π), which serve as spins.
They are coupled through a mesh of Mach–Zehnder couplers and phase shifters. In the fixed variant the mesh encodes
an Ising problem and the network relaxes towards low-energy states. AION-P adds two things:
(1) an **adaptive interaction law**: each coupling's strength grows while the relation it encodes is violated
(frustrated), which destabilises local minima; and (2) **rewritable topology**: when there are fewer physical couplers than
problem edges, the controller keeps re-routing the available couplers to the most frustrated relations.
Homodyne photodetectors read out the phases.

## Hypotheses
* **H1:** at equal coupling range, state-dependent coupling adaptation raises the probability of reaching the ground state.
* **H2:** rewritable topology allows a dense problem to be solved on a sparse budget of physical couplers.
* **H3:** these mechanisms form a *distinct* computing principle, beyond existing photonic and analog solvers.

## Status after this study (simulation only)
* **H1: supported** in a reduced model, under stringent conditions: feedback within ≲ 2 photon lifetimes and coupler errors ≲ 1–2%.
  The benefit comes from electronic best-state tracking.
* **H2: not supported.**
* **H3: not supported.** The mechanism coincides with breakout and discrete-Lagrangian constraint weighting and with chaotic
  amplitude control in coherent Ising machines (`02_literature_prior_art.md`).

**Answer to the central question.** In this study, programmable, state-dependent relationships between optical states work as
a *useful heuristic*. They are not a *distinct principle of computation*. Their usefulness is conditional, and it was not
competitive with digital baselines at the sizes simulated.
