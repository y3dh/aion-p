# AION-P — Hardware architecture

## 1. Block diagram (four-node instance)

```
           ┌────────────── pump distribution (MZI splitter tree, per-node phase trim) ─────────────┐
 CW laser ─┤ (1550 nm; dual pump for χ³ degenerate FWM, or 775 nm SHG pump for χ² in TFLN)            │
 + EDFA    └──┬────────────────┬────────────────┬────────────────┬──────────────────────────────────┘
              ▼                ▼                ▼                ▼
          ┌──────┐         ┌──────┐         ┌──────┐         ┌──────┐     node = microring DOPO
          │ R1   │         │ R2   │         │ R3   │         │ R4   │     (resonance trim heater/EO)
          └─┬──▲─┘         └─┬──▲─┘         └─┬──▲─┘         └─┬──▲─┘
            │  │  drop/add    │  │             │  │             │  │
       tap ─┼──┼──────────────┼──┼─────────────┼──┼─────────────┼──┼──► 4 balanced homodyne PDs
            ▼  │              ▼  │             ▼  │             ▼  │      (LO = pump-derived)
   ┌──────────────────────────────────────────────────────────────────┐
   │ PROGRAMMABLE COUPLING FABRIC: N(N−1)/2 = 6 links, each =           │
   │  MZI amplitude coupler (2 phase shifters) + phase shifter φ_ij     │
   │  + optical switch (topology mask m_ij) → injection into ring j     │
   └──────────────────────────────────────────────────────────────────┘
            ▲ DAC (couplings ξJ(1+β), φ, m)
   ┌────────┴─────────────────────────────────────────────────────────┐
   │ ELECTRONIC CONTROLLER (FPGA): ADC → soft spins → frustration f_ij  │
   │ → β update → priority top-M → coupler/switch DAC; best-so-far log  │
   └──────────────────────────────────────────────────────────────────┘
```

Mapping to the brief: coherent lasers (pump), waveguides, microring resonators (nodes),
MZIs (amplitude couplers, splitter tree), programmable couplers and phase controllers
(coupling fabric), optical switches (topology mask), photodetectors (homodyne readout),
electronic feedback (FPGA).

## 2. Three variants under test

| Variant | Coupling fabric | Controller does |
|---|---|---|
| A fixed | ξJ set once, all pairs | readout and best-so-far tracking only |
| B adaptive | ξJ(1+β(t)), all pairs | O(N²) frustration update every feedback period |
| C adaptive + rewritable | only M of N(N−1)/2 links physically present; switched | B + top-M selection + switch scheduling |
| D baseline | — | exact enumeration, simulated annealing, Kernighan–Lin, spectral (CPU) |

## 3. Platform comparison

| Property | Silicon (SOI) | Silicon nitride | Thin-film lithium niobate (TFLN) |
|---|---|---|---|
| Waveguide loss (typical) | ~1–3 dB/cm | ~0.01–0.5 dB/cm (thick, annealed) | ~0.03–0.3 dB/cm |
| Ring loaded Q (tunable, practical) | 10⁴–10⁵ | 10⁵–10⁶+ | 10⁵–10⁶+ |
| Nonlinearity for DOPO nodes | χ³, strong two-photon and free-carrier absorption at 1550 nm (bad) | χ³ (demonstrated coupled DOPOs, Okawachi 2020) | χ² (periodic poling) and Pockels |
| Phase/coupler tuning | thermo-optic: ~µs–10 µs, ~1–25 mW per π | thermo-optic: slower, more power (lower dn/dT) | **electro-optic: ~ns–sub-ns, ~0 static power** |
| Thermal crosstalk | significant | significant | low (EO); DC drift and photorefraction need bias control |
| Foundry maturity | highest (CMOS) | high | emerging; fewer multi-project-wafer options |
| Fit for adaptive-coupling loop | poor (actuator ≫ photon lifetime) | poor (same) | **only platform where the actuator can match the photon lifetime** |

The values are typical literature ranges, not specifications. Each foundry's PDK governs.

**Consequence (from simulation, §07):** adaptation only helps when the feedback period is
≲ 2 photon lifetimes. With thermo-optic tuning (10–100 µs), adaptation would need
photon lifetimes of ~10 µs (Q ~ 10¹⁰). That is unrealistic for tunable integrated rings. Thermo-optic platforms can therefore only implement
variant A on chip, or B/C as a slow outer loop that re-runs the optics (equivalent to a
measurement-feedback CIM). **TFLN is the only one of the three platforms where the adaptive-coupling hypothesis can be tested natively.**
Even in TFLN, the ADC → FPGA → DAC latency (~10–100s of ns) still exceeds a 1.6 ns photon lifetime by 10–100×.
Higher-Q rings, delay-line loops, or analogue (non-digital) feedback electronics would be needed.

## 4. Scaling of physical resources (all-to-all)

| N | links N(N−1)/2 | phase shifters (2/link + 1/node) | homodyne channels | DSP MAC per feedback |
|---|---|---|---|---|
| 4 | 6 | 16 | 4 | 16 |
| 16 | 120 | 256 | 16 | 256 |
| 64 | 2016 | 4096 | 64 | 4096 |
| 256 | 32640 | 65536 | 256 | 65536 |

Spatial all-to-all coupling grows as O(N²) in area, phase shifters and calibration effort, plus O(N²)
waveguide crossings. Static heater power alone at 20 mW per shifter reaches about 1.3 kW at N = 256 (Si). This is why
large CIMs use time-multiplexing and digital couplings. Rewritable topology (C) was intended to cut the link count. In the
simulations, C is clearly worse than full connectivity (see §07).
