"""Order-of-magnitude energy and time model. EVERY number here is an ASSUMPTION
with a stated range; none is a measurement. Edit HW to explore other scenarios.

Physical photon lifetime: tau = 2Q/omega (energy) ; amplitude decay gamma = omega/(2Q).
Simulation time unit is 1/gamma.
"""
import numpy as np

C_LIGHT = 2.99792458e8

PLATFORMS = {
    # Q_loaded: typical loaded Q for a tunable, coupled ring (not record intrinsic Q).
    # p_heater: static power per thermo-optic phase shifter; eo: electro-optic tuning.
    "Si (SOI)":  dict(Q=1e5, p_phase=20e-3, t_switch=10e-6, e_switch=0.2e-6, note="thermo-optic, ~mW-20 mW/pi, ~10 us"),
    "SiN":       dict(Q=1e6, p_phase=30e-3, t_switch=100e-6, e_switch=3e-6, note="thermo-optic, weaker dn/dT -> more power, slower"),
    "TFLN":      dict(Q=1e6, p_phase=1e-6, t_switch=1e-9, e_switch=1e-12, note="Pockels EO, ~ns, ~pJ/switch (capacitive)"),
}

HW = dict(
    wavelength=1550e-9,
    p_pump_per_node=20e-3,     # optical pump per node at ~1.5x threshold (assume 5-50 mW)
    wall_plug=0.2,             # laser wall-plug efficiency (assume 0.1-0.3)
    e_adc=5e-12,               # J per ADC sample incl. TIA (assume 1-20 pJ)
    e_mac=1e-12,               # J per digital MAC in feedback DSP/FPGA (assume 0.1-10 pJ)
    t_loop=100e-9,             # measure->DSP->DAC loop latency, s (assume 10 ns - 1 us; FPGA-class)
    p_cpu=15.0,                # CPU package power for baselines, W (assume 10-65 W)
    phase_shifters_per_link=2, # MZI coupler: 2 phase shifters
    phase_shifters_per_node=1, # ring resonance trim
)


def photonic_run_cost(N, n_links, T_units, n_feedback, n_switch, platform, adaptive, n_readouts=1, hw=HW):
    P = PLATFORMS[platform]
    omega = 2 * np.pi * C_LIGHT / hw["wavelength"]
    gamma = omega / (2 * P["Q"])
    t_opt = T_units / gamma                       # optical evolution time
    t_fb = 0.0
    if adaptive or n_switch:
        # each feedback period must be >= actuator settling time on that platform
        t_fb = n_feedback * max(P["t_switch"], hw["t_loop"])
    t_run = max(t_opt, t_fb)   # optics cannot outrun the actuator loop
    n_ps = n_links * hw["phase_shifters_per_link"] + N * hw["phase_shifters_per_node"]
    e_laser = N * hw["p_pump_per_node"] / hw["wall_plug"] * t_run
    e_hold = n_ps * P["p_phase"] * t_run
    e_meas = max(n_feedback, n_readouts) * N * hw["e_adc"]
    e_dsp = n_feedback * (N * N) * hw["e_mac"] if adaptive else 0.0
    e_sw = n_switch * P["e_switch"] + (n_feedback * n_links * P["e_switch"] if adaptive else 0.0)
    return dict(t_optical=t_opt, t_run=t_run, gamma=gamma, e_laser=e_laser, e_hold=e_hold,
                e_meas=e_meas, e_dsp=e_dsp, e_switch=e_sw,
                e_total=e_laser + e_hold + e_meas + e_dsp + e_sw)


def cpu_cost(wall_time, hw=HW):
    return dict(t_run=wall_time, e_total=wall_time * hw["p_cpu"])


def tts(t_run, p_success, target=0.99):
    """Time-to-solution at target confidence; inf if p = 0."""
    if p_success <= 0:
        return np.inf
    if p_success >= target:
        return t_run
    return t_run * np.log(1 - target) / np.log(1 - p_success)
