"""
量子模拟器模块

提供量子态演化、测量和结果分析功能。
"""

import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit.quantum_info import SparsePauliOp, Statevector, partial_trace, entropy
from qiskit.primitives import Estimator
from typing import Dict, List, Tuple


class QuantumSimulator:
    """量子模拟器类"""
    
    def __init__(self, method: str = 'statevector'):
        """
        初始化量子模拟器
        
        Args:
            method: 模拟方法 ('statevector', 'density_matrix', 'matrix_product_state')
        """
        self.simulator = AerSimulator(method=method)
        self.estimator = Estimator()
        
    def compute_energy(self, circuit: QuantumCircuit, hamiltonian: SparsePauliOp) -> float:
        """
        计算量子线路在给定哈密顿量下的期望能量
        
        Args:
            circuit: 量子线路
            hamiltonian: 哈密顿量
            
        Returns:
            期望能量值
        """
        job = self.estimator.run([circuit], [hamiltonian])
        energy = np.real(job.result().values[0])
        return energy
    
    def compute_entropy(self, circuit: QuantumCircuit, subsystem_size: int) -> float:
        """
        计算量子态的子系统熵
        
        Args:
            circuit: 量子线路
            subsystem_size: 子系统大小
            
        Returns:
            子系统熵值
        """
        state = Statevector(circuit)
        entropy_val = entropy(partial_trace(state, list(range(subsystem_size))))
        return entropy_val
    
    def compute_free_energy(self, circuit: QuantumCircuit, 
                          hamiltonian: SparsePauliOp, 
                          temperature: float) -> float:
        """
        计算自由能 F = E - T*S
        
        Args:
            circuit: 量子线路
            hamiltonian: 哈密顿量
            temperature: 温度参数
            
        Returns:
            自由能值
        """
        energy = self.compute_energy(circuit, hamiltonian)
        entropy_val = self.compute_entropy(circuit, circuit.num_qubits // 2)
        free_energy = energy - temperature * entropy_val
        return free_energy
    
    def measure_circuit(self, circuit: QuantumCircuit, shots: int = 4096) -> Dict[str, int]:
        """
        对量子线路进行测量
        
        Args:
            circuit: 量子线路
            shots: 测量次数
            
        Returns:
            测量结果统计
        """
        circuit_to_measure = circuit.copy()
        circuit_to_measure.measure_all()
        
        transpiled_circuit = circuit_to_measure.transpile(self.simulator)
        job = self.simulator.run(transpiled_circuit, shots=shots)
        
        return job.result().get_counts()
    
    def get_statevector(self, circuit: QuantumCircuit) -> np.ndarray:
        """
        获取量子线路的状态向量
        
        Args:
            circuit: 量子线路
            
        Returns:
            状态向量
        """
        state = Statevector(circuit)
        return state.data
    
    def analyze_measurement_results(self, counts: Dict[str, int]) -> Dict:
        """
        分析测量结果
        
        Args:
            counts: 测量结果统计
            
        Returns:
            分析结果
        """
        total_shots = sum(counts.values())
        
        # 计算各基态概率
        probabilities = {state: count / total_shots for state, count in counts.items()}
        
        # 找到最可能的状态
        most_probable_state = max(probabilities.items(), key=lambda x: x[1])
        
        # 计算熵
        entropy_val = -sum(p * np.log2(p) for p in probabilities.values() if p > 0)
        
        return {
            'total_shots': total_shots,
            'num_states': len(counts),
            'most_probable_state': most_probable_state[0],
            'probability': most_probable_state[1],
            'entropy': entropy_val,
            'probabilities': probabilities
        }
    
    def get_quantum_fidelity(self, circuit1: QuantumCircuit, 
                           circuit2: QuantumCircuit) -> float:
        """
        计算两个量子线路之间的保真度
        
        Args:
            circuit1: 第一个量子线路
            circuit2: 第二个量子线路
            
        Returns:
            保真度值 (0到1之间)
        """
        state1 = Statevector(circuit1)
        state2 = Statevector(circuit2)
        
        fidelity = abs(state1.inner(state2))**2
        return fidelity