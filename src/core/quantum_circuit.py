"""
量子线路构建模块

提供量子门操作、线路组合、参数化线路构建等功能。
"""

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit import Parameter
from typing import List, Tuple, Callable, Optional
import collections


class QuantumCircuitBuilder:
    """量子线路构建器类"""
    
    def __init__(self, num_qubits: int, hardware_topology: List[Tuple[int, int]]):
        """
        初始化量子线路构建器
        
        Args:
            num_qubits: 量子比特数量
            hardware_topology: 硬件拓扑结构，表示量子比特之间的连接关系
        """
        self.num_qubits = num_qubits
        self.hardware_topology = hardware_topology
        self.adjacency_map = self._build_adjacency_map(hardware_topology)
        
    def _build_adjacency_map(self, topology: List[Tuple[int, int]]) -> dict:
        """构建邻接映射表"""
        adj_map = collections.defaultdict(list)
        for u, v in topology:
            adj_map[u].append(v)
            adj_map[v].append(u)
        return adj_map
    
    def _find_shortest_path(self, start: int, end: int) -> Optional[List[int]]:
        """
        在硬件拓扑中查找两个量子比特之间的最短路径
        
        Args:
            start: 起始量子比特索引
            end: 目标量子比特索引
            
        Returns:
            最短路径列表，如果不存在路径则返回None
        """
        if start == end:
            return [start]
            
        queue = collections.deque([(start, [start])])
        visited = {start}
        
        while queue:
            current, path = queue.popleft()
            for neighbor in self.adjacency_map[current]:
                if neighbor == end:
                    return path + [neighbor]
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))
        return None
    
    def apply_gate_with_swaps(self, qc: QuantumCircuit, 
                             gate_callable: Callable, 
                             qubits: Tuple[int, int]) -> None:
        """
        在考虑硬件限制的情况下应用量子门操作
        
        Args:
            qc: 目标量子线路
            gate_callable: 量子门应用函数
            qubits: 目标量子比特对
        """
        u, v = qubits
        path = self._find_shortest_path(u, v)
        if path is None:
            return
            
        # 应用SWAP门将量子比特移动到相邻位置
        for i in range(len(path) - 1, 0, -1):
            qc.swap(path[i], path[i-1])
            
        # 应用目标量子门
        gate_callable(path[0], path[1])
        
        # 恢复量子比特位置
        for i in range(len(path) - 1):
            qc.swap(path[i], path[i+1])
    
    def create_initial_state(self) -> QuantumCircuit:
        """创建初始量子态（均匀叠加态）"""
        qc = QuantumCircuit(self.num_qubits)
        qc.h(range(self.num_qubits))
        qc.barrier()
        return qc
    
    def build_problem_hamiltonian(self, graph_edges: List[Tuple[int, int]]) -> 'SparsePauliOp':
        """
        构建问题哈密顿量
        
        Args:
            graph_edges: 图边列表，定义问题结构
            
        Returns:
            稀疏泡利算符表示的哈密顿量
        """
        from qiskit.quantum_info import SparsePauliOp
        
        pauli_list = []
        for i, j in graph_edges:
            pauli_str = ['I'] * self.num_qubits
            pauli_str[i] = 'Z'
            pauli_str[j] = 'Z'
            pauli_list.append(("".join(pauli_str)[::-1], 1.0))
            
        return SparsePauliOp.from_list(pauli_list)
    
    def create_neuro_holographic_ansatz(self, betas: np.ndarray, 
                                      gammas: np.ndarray, 
                                      p_layers: int) -> QuantumCircuit:
        """
        创建神经全息Ansatz线路
        
        Args:
            betas: 单量子比特旋转参数
            gammas: 双量子比特纠缠参数  
            p_layers: 线路层数
            
        Returns:
            参数化量子线路
        """
        qc = QuantumCircuit(self.num_qubits)
        gamma_idx, beta_idx = 0, 0
        
        for p in range(p_layers):
            # 双量子比特纠缠层
            for i in range(self.num_qubits // 2):
                q1, q2 = 2*i, 2*i + 1
                self.apply_gate_with_swaps(qc, 
                                         lambda u, v: qc.rzz(gammas[gamma_idx], u, v), 
                                         (q1, q2))
                gamma_idx = (gamma_idx + 1) % len(gammas)
           
            # 单量子比特旋转层
            for i in range(self.num_qubits // 2):
                q1, q2 = 2*i, 2*i + 1
                self.apply_gate_with_swaps(qc, lambda u, v: qc.cx(u, v), (q1, q2))
                qc.ry(gammas[gamma_idx], q1)
                gamma_idx = (gamma_idx + 1) % len(gammas)
                qc.ry(gammas[gamma_idx], q2)
                gamma_idx = (gamma_idx + 1) % len(gammas)
            
            qc.barrier()
            
            # 全局旋转层
            for j in range(self.num_qubits):
                qc.rx(2 * betas[beta_idx], j)
            beta_idx += 1
            qc.barrier()
            
        return qc