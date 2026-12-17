# AION-P — Laboratory prototype design

**Status: design proposal. Nothing here has been built or measured.** Costs are rough
order-of-magnitude ranges for budgeting and **must be replaced by real vendor quotes**.

## 1. Staged approach

| Stage | Goal | Nonlinearity | Coupling | Risk retired |
|---|---|---|---|---|
| L1: fibre and electronic emulator (4 nodes) | Validate the control loop, calibration and readout timing on real hardware noise | electronic (measurement-feedback) | FPGA | latency, ADC noise, software |
| L2: 4 discrete coupled resonators on one chip (SiN or TFLN multi-project wafer) | Validate binary phase states and coupling phase control | χ³ degenerate FWM (SiN) or χ² (PPLN) | static on-chip MZIs (variant A) | node physics, coupling phase φ |
| L3: TFLN chip with EO couplers | Test B and C natively at ~ns feedback | χ² | EO MZIs and EO switches | the AION-P hypothesis itself |

## 2. Subsystems

**Optical sources.** Narrow-linewidth C-band laser(s) (≤100 kHz linewidth), EDFA up to ~1 W for
multi-node pumping, an optional second pump for dual-pump FWM. A local oscillator for homodyne is derived from the pump
(frequency-divided for χ², or via the degenerate signal phase reference). Pump phase noise maps directly onto spin
phase noise, so the system needs a phase-locked reference path.

**Waveguides and nodes.** Rings with free spectral range of ~100–200 GHz and loaded Q of ~10⁶. Dispersion engineered for
degenerate operation. Per-ring resonance trim with range ≥1 FSR/N.

**Coupling fabric.** Per link: a balanced MZI (amplitude), an extra phase shifter (φ_ij calibration),
and an on/off switch (cascaded MZI for >25 dB extinction). L2 uses thermo-optic; L3 uses EO.

**Phase control.** A DAC channel for every shifter (16-bit; L3 needs ≥ 100 MS/s update for EO).
Thermo-optic stages need TEC stabilisation of the chip to ±10 mK.

**Detection.** Balanced photodiodes (≥1 GHz bandwidth for L3), transimpedance amplifiers, and an ADC with ≥ 1 GS/s for L3.

**Electronics.** FPGA with low-latency ADC/DAC (target loop latency < 50 ns for L3; measure it).
It implements the frustration update, top-M selection and best-so-far log.

## 3. Calibration procedure

1. Map each ring's resonance (wavelength sweep) and lock it to the pump with a dither-free thermal or EO offset.
2. Measure each node's threshold p_th,i individually, with all links off, to get γ_i.
3. For each link, sweep the MZI to get transmission versus voltage, and the φ_ij that maximises the in-phase
   coupling. Target: two-node coupled threshold shift. Ferromagnetic (in-phase) coupling lowers it and antiferromagnetic coupling raises it.
4. Characterise crosstalk: thermal crosstalk matrix (shifter k → phase of link j) and invert it.
5. Re-check periodically. Thermal drift timescale is seconds to minutes.

## 4. Noise sources and mitigation

| Source | Effect (sim parameter) | Mitigation |
|---|---|---|
| Pump intensity/phase noise | effective σ, coupling phase errors | phase lock, low-noise laser |
| Fabrication detuning δ_i | tilts the binary phases (detuning_spread) | per-ring trim |
| Coupler phase error | φ_ij (phase_err) | calibration step 3 |
| Coupler amplitude error | J error (amp_err) | closed-loop calibration |
| Detector and ADC noise | det_noise | balanced detection, averaging (costs latency) |
| Thermal drift | slow δ, φ drift | TEC, periodic recalibration |

## 5. Bill of materials (indicative, USD)

| Item | Qty | Range |
|---|---|---|
| Narrow-linewidth tunable C-band laser | 1–2 | 5k–25k each |
| EDFA (≥1 W) | 1 | 5k–15k |
| PM fibre components (splitters, polarisation controllers, isolators, attenuators) | set | 3k–10k |
| Balanced photodetectors | 4 | 1k–3k each |
| Multichannel low-noise DAC/current drivers (≥ 32 ch) | 1 | 3k–15k |
| FPGA board with fast ADC/DAC | 1 | 5k–25k |
| Fibre array/lensed fibre coupling stage, 6-axis | 1–2 | 5k–20k each |
| TEC controller and mount | 1 | 1k–4k |
| Chip fabrication (SiN or TFLN multi-project wafer area + dicing) | 1–2 runs | 10k–80k per run |
| Wire bonding / probe card | — | 2k–10k |
| Optical table and enclosure (if not available) | — | 10k–40k |
| **Total, L1–L3** | | **~70k–300k**, excluding staff |

## 6. Laboratory safety

* **Lasers.** An EDFA at up to ~1 W at 1550 nm is Class 4 under IEC 60825-1. A fibre laser of tens of mW is Class 3B. Use
  appropriate eyewear (optical density specified for 1530–1570 nm), interlocked enclosures, beam blocks, a laser
  safety officer sign-off, and register under the local laser safety programme. Never inspect fibre ends while sources are live.
  Use a power meter, not your eye, to check outputs. Fibre-fuse risk applies at high power, so keep connectors clean.
* **Fibre handling.** Cleave fragments are sharp; use a designated disposal container.
* **Electrical.** EO biases (tens of V) and TEC currents need fuses. Use ESD precautions for chips and photodiodes.
* **Thermal.** Heater arrays can overheat the chip if a control loop fails; set hardware current limits.
* **Chemical.** No wet chemistry is needed beyond standard cleaning solvents (IPA/acetone: fume
  hood, flammables cabinet).
