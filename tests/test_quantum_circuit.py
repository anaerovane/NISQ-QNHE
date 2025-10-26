"""
量子线路构建模块测试
"""

import pytest
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import SparsePauliOp

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from core.quantum_circuit import QuantumCircuitBuilder


class TestQuantumCircuitBuilder:
    """量子线路构建器测试类"""
    
    def setup_method(self):
        """测试初始化"""
        self.num_qubits = 4
        self.hardware_topology = [(0, 1), (1, 2), (2, 3)]
        self.builder = QuantumCircuitBuilder(self.num_qubits, self.hardware_topology)
    
    def test_initialization(self):
        """测试初始化"""
        assert self.builder.num_qubits == self.num_qubits
        assert self.builder.hardware_topology == self.hardware_topology
        assert len(self.builder.adjacency_map) > 0
    
    def test_build_adjacency_map(self):
        """测试邻接映射构建"""
        adj_map = self.builder._build_adjacency_map(self.hardware_topology)
        
        assert 0 in adj_map
        assert 1 in adj_map
        assert 2 in adj_map
        assert 3 in adj_map
        
        assert adj_map[0] == [1]
        assert adj_map[1] == [0, 2]
        assert adj_map[2] == [1, 3]
        assert adj_map[3] == [2]
    
    def test_find_shortest_path(self):
        """测试最短路径查找"""
        # 相邻节点
        path = self.builder._find_shortest_path(0, 1)
        assert path == [0, 1]
        
        # 非相邻节点
        path = self.builder._find_shortest_path(0, 3)
        assert path == [0, 1, 2, 3]
        
        # 相同节点
        path = self.builder._find_shortest_path(2, 2)
        assert path == [2]
    
    def test_create_initial_state(self):
        """测试初始量子态创建"""
        circuit = self.builder.create_initial_state()
        
        assert isinstance(circuit, QuantumCircuit)
        assert circuit.num_qubits == self.num_qubits
        
        # 检查是否包含Hadamard门
        gate_names = [instruction.operation.name for instruction in circuit.data]
        assert 'h' in gate_names
    
    def test_build_problem_hamiltonian(self):
        """测试哈密顿量构建"""
        graph_edges = [(0, 1), (0, 2), (1, 3)]
        hamiltonian = self.builder.build_problem_hamiltonian(graph_edges)
        
        assert isinstance(hamiltonian, SparsePauliOp)
        assert hamiltonian.num_qubits == self.num_qubits
        
        # 检查泡利字符串数量
        assert len(hamiltonian.paulis) == len(graph_edges)
    
    def test_create_neuro_holographic_ansatz(self):
        """测试Ansatz线路创建"""
        betas = np.array([0.1, 0.2])
        gammas = np.array([0.3, 0.4, 0.5, 0.6, 0.7, 0.8])
        p_layers = 2
        
        circuit = self.builder.create_neuro_holographic_ansatz(betas, gammas, p_layers)
        
        assert isinstance(circuit, QuantumCircuit)
        assert circuit.num_qubits == self.num_qubits
        
        # 检查线路深度
        assert circuit.depth() > 0
    
    def test_apply_gate_with_swaps(self):
        """测试带SWAP的门应用"""
        qc = QuantumCircuit(self.num_qubits)
        
        # 定义门应用函数
        def cx_gate(u, v):
            qc.cx(u, v)
        
        # 应用门
        self.builder.apply_gate_with_swaps(qc, cx_gate, (0, 3))
        
        # 检查线路是否包含SWAP和CX门
        gate_names = [instruction.operation.name for instruction in qc.data]
        assert 'swap' in gate_names
        assert 'cx' in gate_names


if __name__ == "__main__":
    pytest.main([__file__, "-v"])