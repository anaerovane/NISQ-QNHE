"""
自由能优化器模块

实现基于自由能原理的量子参数优化算法。
"""

import numpy as np
from scipy.optimize import minimize
from qiskit import QuantumCircuit
from qiskit.quantum_info import SparsePauliOp
from typing import Callable, Dict, List, Tuple


class FreeEnergyOptimizer:
    """自由能优化器类"""
    
    def __init__(self, p_layers: int, num_gamma_params: int):
        """
        初始化自由能优化器
        
        Args:
            p_layers: 量子线路层数
            num_gamma_params: gamma参数数量
        """
        self.p_layers = p_layers
        self.num_gamma_params = num_gamma_params
        
        # 优化历史记录
        self.history = {
            "free_energy": [],
            "energy": [],
            "entropy": [],
            "temperature": [],
            "parameters": []
        }
        
        # 优化器配置
        self.optimizer_method = "COBYLA"
        self.max_iterations = 15
        self.tolerance = 1e-6
    
    def create_objective_function(self, initial_circuit: QuantumCircuit,
                                hamiltonian: SparsePauliOp,
                                temperature: float,
                                circuit_builder: 'QuantumCircuitBuilder') -> Callable:
        """
        创建自由能目标函数
        
        Args:
            initial_circuit: 初始量子线路
            hamiltonian: 问题哈密顿量
            temperature: 温度参数
            circuit_builder: 量子线路构建器
            
        Returns:
            目标函数
        """
        from ..simulator.quantum_simulator import QuantumSimulator
        
        simulator = QuantumSimulator()
        
        def objective_function(params: np.ndarray) -> float:
            """自由能目标函数 F = E - T*S"""
            # 分割参数
            betas = params[:self.p_layers]
            gammas = params[self.p_layers:]
            
            # 构建参数化量子线路
            ansatz = circuit_builder.create_neuro_holographic_ansatz(betas, gammas, self.p_layers)
            vqc = initial_circuit.compose(ansatz)
            
            # 计算自由能
            energy = simulator.compute_energy(vqc, hamiltonian)
            entropy_val = simulator.compute_entropy(vqc, vqc.num_qubits // 2)
            free_energy = energy - temperature * entropy_val
            
            # 记录历史数据
            self.history["free_energy"].append(free_energy)
            self.history["energy"].append(energy)
            self.history["entropy"].append(entropy_val)
            self.history["temperature"].append(temperature)
            self.history["parameters"].append(params.copy())
            
            return free_energy
            
        return objective_function
    
    def optimize_parameters(self, objective_func: Callable, 
                          initial_params: np.ndarray) -> Tuple[np.ndarray, float]:
        """
        优化量子参数
        
        Args:
            objective_func: 目标函数
            initial_params: 初始参数
            
        Returns:
            优化后的参数和最小自由能值
        """
        # 设置优化选项
        options = {
            'maxiter': self.max_iterations,
            'disp': False,
            'tol': self.tolerance
        }
        
        # 执行优化
        result = minimize(objective_func, initial_params, 
                         method=self.optimizer_method, 
                         options=options)
        
        if result.success:
            print(f"  > 优化成功。最低自由能: {result.fun:.4f}")
        else:
            print(f"  > 优化未收敛。最终自由能: {result.fun:.4f}")
        
        return result.x, result.fun
    
    def initialize_parameters(self) -> np.ndarray:
        """
        初始化优化参数
        
        Returns:
            随机初始化的参数数组
        """
        betas = np.random.rand(self.p_layers) * np.pi
        gammas = np.random.rand(self.num_gamma_params) * (2 * np.pi)
        
        return np.concatenate((betas, gammas))
    
    def get_optimization_summary(self) -> Dict:
        """获取优化过程摘要"""
        if not self.history["free_energy"]:
            return {"status": "未执行优化"}
        
        min_free_energy = min(self.history["free_energy"])
        min_energy = min(self.history["energy"])
        max_entropy = max(self.history["entropy"])
        
        return {
            "status": "优化完成",
            "iterations": len(self.history["free_energy"]),
            "min_free_energy": min_free_energy,
            "min_energy": min_energy,
            "max_entropy": max_entropy,
            "final_temperature": self.history["temperature"][-1] if self.history["temperature"] else 0
        }
    
    def set_optimizer_config(self, method: str = None, 
                           max_iter: int = None, 
                           tol: float = None) -> None:
        """
        设置优化器配置
        
        Args:
            method: 优化方法
            max_iter: 最大迭代次数
            tol: 容忍度
        """
        if method:
            self.optimizer_method = method
        if max_iter:
            self.max_iterations = max_iter
        if tol:
            self.tolerance = tol
    
    def reset_history(self) -> None:
        """重置优化历史记录"""
        self.history = {
            "free_energy": [],
            "energy": [],
            "entropy": [],
            "temperature": [],
            "parameters": []
        }