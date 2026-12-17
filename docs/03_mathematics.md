# AION-P — Mathematical foundations

Each statement carries a label: **[E]** established physics or mathematics, **[M]** a modelling choice or approximation, **[H]** an AION-P hypothesis.

## 1. Single resonator: coupled-mode theory [E]

For one resonator mode of energy amplitude `a` (|a|² = stored energy, J) driven by a waveguide field `s_in` (|s_in|² = power, W):

    da/dt = (i ω0 − 1/τ) a + κ s_in,      1/τ = 1/τ0 + 1/τe,   κ = sqrt(2/τe)

Unit check: [a] = J^½, so [da/dt] = J^½ s⁻¹. [κ s_in] = s^-½ · W^½ = s^-½ · J^½ s^-½ = J^½ s⁻¹. ✓
Amplitude decay rate γ = 1/τ = ω0 / (2 Q_L). For λ = 1550 nm (ω0 = 1.216×10¹⁵ rad/s):

| Q_L | γ (s⁻¹) | amplitude lifetime 1/γ |
|---|---|---|
| 10⁵ (typical tunable Si ring) | 6.1×10⁹ | 0.16 ns |
| 10⁶ (SiN or TFLN, loaded) | 6.1×10⁸ | 1.6 ns |

## 2. Network of N coupled modes [E]

In a frame rotating at the reference frequency ω_r:

    da/dt = [ i H(t) − Γ ] a + s(t)

Here `a ∈ ℂᴺ`, `Γ = diag(γ_i)`, `H_ii = δ_i = ω_i − ω_r` (detuning) and `H_ij` (i≠j) are coupling rates, all in rad/s.
If H = H†, the coupling conserves energy:

    d/dt (a†a) = −2 a†Γa + 2 Re(a† s)

**Key fact: a linear system cannot compute a combinatorial answer by itself.** Its solution is
`a(t) = 𝒯 exp(∫(iH − Γ)dt) a(0) + …`, which is a linear map. A fixed H gives a matrix–vector
product (the basis of optical neural network inference). A binary decision needs a nonlinearity
or a nonlinear feedback. In AION-P that comes from (i) parametric gain with saturation and (ii) the
state-dependent update H(a).

## 3. Phase-sensitive gain: making binary phase states [E]+[M]

Degenerate parametric amplification adds a term `p a*`. Here `p` is proportional to χ⁽²⁾E_pump, or to χ⁽³⁾E_p1E_p2 for dual-pump four-wave mixing. The reference frame is set at half the pump frequency (χ⁽²⁾) or at the pump mean (χ⁽³⁾). **[E]** (standard optical parametric oscillator physics). Gain saturation comes from pump depletion. It is modelled here as `−g|a|²a`. **[M]** This is phenomenological: the exact form depends on the pump-depletion model.

Write a = x + i y and assume δ = 0:

    dx/dt = (p − γ) x − g (x²+y²) x
    dy/dt = (−p − γ) y − g (x²+y²) y

The in-phase quadrature x is amplified and y is de-amplified. At p = γ the system goes through a
pitchfork bifurcation to x = ±sqrt((p−γ)/g), y = 0. Those two phase states, 0 and π, are the spin. This is the
degenerate-OPO spin of coherent Ising machines (CIMs).

Detuning δ ≠ 0 couples x and y, tilting the stable phase away from 0/π by roughly
δ/(p+γ) (from linearising). Large disorder `|δ| ≳ γ` destroys the binary encoding. The simulator tests this.

## 4. Ising encoding with dissipative coupling [E]+[M]

A Hermitian (energy-conserving) coupling iH_c couples x into y, the de-amplified quadrature.
Ising behaviour needs **real (dissipative)** coupling. So the coupling must enter as:

    i H_c,ij = ξ J_ij e^{iφ_ij}   with φ_ij → 0,   i.e.  H_c,ij = −i ξ J_ij e^{iφ_ij}

H_c is then anti-Hermitian: the coupling network is open. It uses taps and injection, and
its loss is part of the computation. With φ = 0, y → 0, and the x-dynamics form a **gradient flow**:

    dx_i/dt = −∂V/∂x_i,   V(x) = Σ_i [ (γ−p) x_i²/2 + g x_i⁴/4 ] − (ξ/2) xᵀ J x

Stable equilibria are local minima of V. If every amplitude is equal, |x_i| = A, then
V ≈ const − (ξA²/2) sᵀJs, the Ising energy. **[E]** The amplitudes are not equal in general
(amplitude heterogeneity). The mapping is then only approximate, and the network can settle in states that
are not Ising ground states. This is a known failure mode (Leleu et al., PRL 2019).

A phase error φ_ij ≠ 0 adds a term ξJ sin φ_ij to the coupling between quadratures. That breaks the gradient
structure and lowers the effective coupling by about cos φ.

## 5. Graph bisection → Ising [E]

Balanced min-bisection (NP-hard; Garey, Johnson & Stockmeyer 1976): minimise
cut(s) = Σ_{i<j} W_ij (1 − s_i s_j)/2 subject to Σ s_i = 0. Penalty form:

    E(s) = −Σ_{i<j} W_ij s_i s_j + λ (Σ s_i)² = −Σ_{i<j} J_ij s_i s_j + const,   J_ij = W_ij − 2λ

λ > d_max/2 suffices. (Moving from balance to imbalance 2 lowers 2·cut by at most 2·d_max and raises the
penalty by 4λ.) The simulator uses λ = d_max/2 + 1/4. The penalty adds a dense, uniform,
antiferromagnetic part. **This is a known weakness of penalty encodings: J becomes dense and the
spectrum is dominated by the constraint, not by the graph.**

## 6. AION-P adaptive interaction law [H]

The brief proposes H(t) = H0 + ΔH(t) with dH/dt = F(a, H, P). The AION-P instance is:

    H(t)_ij = −i ξ J_ij (1 + β_ij(t)) m_ij(t) e^{iφ_ij}     (i ≠ j)

    x̂_i  = Re a_i + n_i                       (homodyne measurement with noise n_i)
    u_i  = tanh(x̂_i / x_ref)                  (soft spin)
    f_ij = ½ (1 − sgn(J_ij) u_i u_j) ∈ [0,1]   (frustration of relation i–j)
    dβ_ij/dt = η f_ij − κ β_ij,  β_ij ∈ [0, β_max]

Here P = (η, κ, β_max, x_ref, fb_interval) and m_ij(t) ∈ {0,1} is the topology mask (section 7).
β is dimensionless. η and κ are rates in units of γ. β_max is set by the coupler's
dynamic range (an MZI coupler's transmission is bounded, so in hardware the *base* ξJ must be
set below the maximum so that headroom (1+β_max) exists).

Properties:

1. **Not a gradient flow.** Once β depends on a, no fixed V exists. The system can climb out of
   minima of V, which is the purpose. It also loses the guarantee of convergence. [E]
2. **Quasi-static picture.** If η ≪ γ, a settles to a local minimum s* of the reweighted
   problem J∘(1+β). β then relaxes to β*_ij = min(β_max, η f_ij(s*)/κ). Frustrated edges of s* gain weight
   until s* stops being a local minimum, or until β saturates. This is the *breakout / clause-weighting* principle
   (Morris 1993; Shang & Wah 1998). In continuous time it is close to the auxiliary-variable
   dynamics of Ercsey-Ravasz & Toroczkai (Nat. Phys. 2011) and to chaotic amplitude control
   (Leleu et al. 2019, 2021). [E for those works; their application here is H]
3. **A ground state is not guaranteed to be a fixed point.** Ground states with frustrated edges
   also get re-weighted, so the dynamics can wander. Electronic best-so-far tracking is therefore needed.
   This is real electronic computation, and it is counted in the cost model.
4. **Where the nonlinearity lives.** F is evaluated electronically: O(N²) multiply-adds per feedback
   period, plus N analogue-to-digital conversions and up to N(N−1)/2 coupler updates. AION-P is therefore an
   optoelectronic hybrid. The optics performs the linear mixing and the bistable relaxation. The electronics
   performs the adaptation.

## 7. Rewritable topology [H]

With a budget of M < N(N−1)/2 physical couplers, m(t) is piecewise constant. Every T_r the
controller picks the M pairs with the largest priority π_ij = |J_ij|(1+β_ij)(f_ij + ε). A link that
is switched in has zero transmission for a settling time t_sw. The approach time-multiplexes a dense problem
onto sparse hardware. Over a long horizon only the time-averaged coupling acts, so in the
fast-switching limit the effective problem is J∘⟨m⟩, a reweighted subproblem.

## 8. Dimensionless form used by the simulator [M]

Let t̃ = γ0 t, ã = a·sqrt(g_phys/γ0), p̃ = p/γ0, ξ̃ = ξ/γ0. The simulator integrates:

    dã/dt̃ = (iδ̃ − γ̃) ã + p̃ ã* − |ã|² ã + ξ̃ (J∘(1+β)∘m∘e^{iφ}) ã + σ ζ(t̃)

ζ is complex white noise. The scheme is Euler–Maruyama with dt ≤ 0.25 / (largest rate).

The **noise scale** relates σ to the photon number at saturation, roughly σ ~ n_sat^{-½}. For about 10 mW
intracavity-equivalent power and a 1.6 ns lifetime, the stored energy is about 1.6×10⁻¹¹ J, or about 10⁸ photons, so
σ_quantum ~ 10⁻⁴. The default σ = 10⁻² is therefore deliberately pessimistic and stands in for technical noise
(pump intensity and phase noise). [M]

**Physical coupling rates.** ξ̃ = 8 at Q = 10⁶ means coupling at 8γ ≈ 4.9×10⁹ s⁻¹ (≈ 0.8 GHz).
That is achievable for evanescent ring–ring coupling. For a *dissipative, phase-controlled* coupling
path it means large tap fractions and correspondingly high loss. This is a real engineering tension.

## 9. Performance metrics

* P_s: probability that the best readout (or the final readout) equals the exact optimum, with a Wilson 95% interval.
* TTS₉₉ = t_run · ln(0.01)/ln(1 − P_s), the time to 99% confidence over independent restarts. ETS₉₉ is the same for energy.
* t_run = max(T/γ, n_fb · max(t_actuator, t_loop)): **the optics cannot outrun the feedback loop.**
