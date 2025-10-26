"""
神经脉冲模拟模块

实现量子神经形态计算的脉冲时序模拟和动态阈值调整。
"""

import numpy as np
from typing import List, Tuple, Dict
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
import collections


class NeuralPulseSimulator:
    """神经脉冲模拟器类"""
    
    def __init__(self, num_qubits: int, graph_edges: List[Tuple[int, int]]):
        """
        初始化神经脉冲模拟器
        
        Args:
            num_qubits: 量子比特数量
            graph_edges: 图边列表，定义神经元连接关系
        """
        self.num_qubits = num_qubits
        self.graph_edges = graph_edges
        
        # 脉冲参数配置
        self.adaptive_learning_rate = 0.05
        self.base_spike_threshold = 0.5
        self.dynamic_thresholds = np.full(num_qubits, self.base_spike_threshold)
        self.threshold_decay_rate = 0.8
        self.spike_refractory_increase = 0.4
        self.spike_times = -np.ones(num_qubits)
        
        # 模拟器配置
        self.simulator = AerSimulator(method='statevector')
        
        # 历史记录
        self.history = {
            "spike_counts": [],
            "thresholds": [],
            "spike_times": []
        }
    
    def simulate_spiking_behavior(self, state_circuit: QuantumCircuit, 
                                betas: np.ndarray, 
                                gammas: np.ndarray, 
                                time_step: int) -> Tuple[np.ndarray, np.ndarray]:
        """
        模拟神经脉冲行为并更新参数
        
        Args:
            state_circuit: 当前量子态线路
            betas: 单量子比特旋转参数
            gammas: 双量子比特纠缠参数
            time_step: 当前时间步
            
        Returns:
            更新后的betas和gammas参数
        """
        from ..core.quantum_circuit import QuantumCircuitBuilder
        
        # 构建完整的量子线路
        circuit_builder = QuantumCircuitBuilder(self.num_qubits, [])
        ansatz = circuit_builder.create_neuro_holographic_ansatz(betas, gammas, 1)
        vqc = state_circuit.compose(ansatz)
        vqc.measure_all()
        
        # 运行量子模拟
        transpiled_circuit = vqc.transpile(self.simulator)
        job = self.simulator.run(transpiled_circuit, shots=2048)
        counts = job.result().get_counts()
        
        # 检测脉冲事件
        num_spikes_this_step = 0
        spiked_neurons_this_step = []
        
        for i in range(self.num_qubits):
            prob_1 = sum(v for k, v in counts.items() 
                        if k[self.num_qubits - 1 - i] == '1') / 2048
            
            if prob_1 > self.dynamic_thresholds[i]:
                print(f"  > 量子神经元 {i} 发生脉冲! (概率: {prob_1:.2f} > 阈值: {self.dynamic_thresholds[i]:.2f})")
                self.spike_times[i] = time_step
                spiked_neurons_this_step.append(i)
                num_spikes_this_step += 1
                self.dynamic_thresholds[i] += self.spike_refractory_increase
        
        # 记录历史数据
        self.history["spike_counts"].append(num_spikes_this_step)
        self.history["thresholds"].append(self.dynamic_thresholds.copy())
        self.history["spike_times"].append(self.spike_times.copy())
        
        # 基于脉冲时序更新参数
        new_gammas = self._update_parameters_based_on_spikes(gammas, spiked_neurons_this_step, time_step)
        
        # 更新动态阈值
        self._update_dynamic_thresholds()
        
        return betas, np.clip(new_gammas, 0, 2*np.pi)
    
    def _update_parameters_based_on_spikes(self, gammas: np.ndarray, 
                                         spiked_neurons: List[int], 
                                         time_step: int) -> np.ndarray:
        """
        基于脉冲时序更新量子门参数
        
        Args:
            gammas: 当前参数
            spiked_neurons: 发生脉冲的神经元列表
            time_step: 当前时间步
            
        Returns:
            更新后的参数
        """
        new_gammas = np.copy(gammas)
        
        # 创建边到参数的映射
        gamma_map_indices = {tuple(sorted(edge)): i 
                           for i, edge in enumerate(self.graph_edges)}
        
        # 对每个连接边检查脉冲时序
        for u, v in self.graph_edges:
            if u in spiked_neurons and v in spiked_neurons:
                time_diff = self.spike_times[u] - self.spike_times[v]
                
                if time_diff != 0:
                    # 基于时序差异调整参数
                    delta_gamma = np.exp(-abs(time_diff)) * (1 if time_diff < 0 else -1.1)
                    param_idx = gamma_map_indices.get((u, v))
                    
                    if param_idx is not None and param_idx < len(new_gammas):
                        new_gammas[param_idx] += self.adaptive_learning_rate * delta_gamma
        
        return new_gammas
    
    def _update_dynamic_thresholds(self) -> None:
        """更新动态阈值（指数衰减）"""
        self.dynamic_thresholds = self.base_spike_threshold + \
            (self.dynamic_thresholds - self.base_spike_threshold) * self.threshold_decay_rate
    
    def get_spike_statistics(self) -> Dict:
        """获取脉冲统计信息"""
        return {
            "total_spikes": sum(self.history["spike_counts"]),
            "average_spikes_per_step": np.mean(self.history["spike_counts"]),
            "max_spikes_in_step": max(self.history["spike_counts"]) if self.history["spike_counts"] else 0,
            "spike_times": self.spike_times
        }
    
    def reset(self) -> None:
        """重置模拟器状态"""
        self.dynamic_thresholds = np.full(self.num_qubits, self.base_spike_threshold)
        self.spike_times = -np.ones(self.num_qubits)
        self.history = {
            "spike_counts": [],
            "thresholds": [],
            "spike_times": []
        }