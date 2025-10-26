"""
Quantum Neural Holographic Engine (量子神经全息引擎)

一个结合量子计算与神经形态计算的创新框架。
"""

__version__ = "1.0.0"
__author__ = "Quantum Neuro Holography Team"

from .core.quantum_circuit import QuantumCircuitBuilder
from .core.neural_pulse import NeuralPulseSimulator
from .simulator.quantum_simulator import QuantumSimulator
from .optimizer.free_energy_optimizer import FreeEnergyOptimizer
from .io.yaml_exporter import YAMLExporter
from .io.qasm_exporter import QASMExporter
from .visualization.quantum_visualizer import QuantumVisualizer

__all__ = [
    'QuantumCircuitBuilder',
    'NeuralPulseSimulator', 
    'QuantumSimulator',
    'FreeEnergyOptimizer',
    'YAMLExporter',
    'QASMExporter',
    'QuantumVisualizer'
]