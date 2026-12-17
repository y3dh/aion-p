"""AION-P: Adaptive Interaction-based Optical Network -- research simulator.

Everything in this package is a *numerical model*. Nothing here is a measured
optical result. Dimensionless units: time in photon lifetimes tau = 1/gamma0,
field amplitudes normalised so that the saturated single-node intensity is ~1.
"""
from .nodes import NodeArray, make_nodes
from .coupling import ising_from_bisection, coupling_matrix
from .topology import TopologyController
from .evolution import SimConfig, simulate
from .measurement import homodyne_spins, partition_quality
from .problems import random_weighted_graph, demo_graph_4
from . import baselines, energy, benchmark

__all__ = ["NodeArray", "make_nodes", "ising_from_bisection", "coupling_matrix",
           "TopologyController", "SimConfig", "simulate", "homodyne_spins",
           "partition_quality", "random_weighted_graph", "demo_graph_4",
           "baselines", "energy", "benchmark"]
