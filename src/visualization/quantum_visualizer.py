"""
量子可视化模块

提供量子线路、神经脉冲和优化过程的可视化功能。
"""

import matplotlib.pyplot as plt
import numpy as np
from typing import Dict, List, Optional
from qiskit import QuantumCircuit
from qiskit.visualization import plot_histogram, circuit_drawer


class QuantumVisualizer:
    """量子可视化器类"""
    
    def __init__(self):
        """初始化量子可视化器"""
        plt.style.use('seaborn-v0_8')
        
    def plot_circuit(self, circuit: QuantumCircuit, 
                    filename: Optional[str] = None, 
                    style: str = 'text') -> None:
        """
        绘制量子线路图
        
        Args:
            circuit: 量子线路
            filename: 保存文件名（可选）
            style: 绘制风格 ('text', 'mpl', 'latex')
        """
        try:
            fig = circuit_drawer(circuit, style=style)
            if filename:
                fig.savefig(filename, dpi=300, bbox_inches='tight')
                print(f"量子线路图已保存到: {filename}")
            plt.show()
        except Exception as e:
            print(f"绘制量子线路图时出错: {e}")
    
    def plot_measurement_results(self, counts: Dict[str, int], 
                               filename: Optional[str] = None) -> None:
        """
        绘制测量结果直方图
        
        Args:
            counts: 测量结果统计
            filename: 保存文件名（可选）
        """
        try:
            fig = plot_histogram(counts)
            if filename:
                fig.savefig(filename, dpi=300, bbox_inches='tight')
                print(f"测量结果图已保存到: {filename}")
            plt.show()
        except Exception as e:
            print(f"绘制测量结果图时出错: {e}")
    
    def plot_optimization_history(self, history: Dict[str, List[float]], 
                                filename: Optional[str] = None) -> None:
        """
        绘制优化过程历史
        
        Args:
            history: 优化历史数据
            filename: 保存文件名（可选）
        """
        fig, axes = plt.subplots(2, 2, figsize=(12, 8))
        
        # 绘制自由能变化
        if 'free_energy' in history:
            axes[0, 0].plot(history['free_energy'], 'b-', linewidth=2)
            axes[0, 0].set_title('自由能变化')
            axes[0, 0].set_xlabel('迭代次数')
            axes[0, 0].set_ylabel('自由能')
            axes[0, 0].grid(True, alpha=0.3)
        
        # 绘制能量变化
        if 'energy' in history:
            axes[0, 1].plot(history['energy'], 'r-', linewidth=2)
            axes[0, 1].set_title('能量变化')
            axes[0, 1].set_xlabel('迭代次数')
            axes[0, 1].set_ylabel('能量')
            axes[0, 1].grid(True, alpha=0.3)
        
        # 绘制熵变化
        if 'entropy' in history:
            axes[1, 0].plot(history['entropy'], 'g-', linewidth=2)
            axes[1, 0].set_title('熵变化')
            axes[1, 0].set_xlabel('迭代次数')
            axes[1, 0].set_ylabel('熵')
            axes[1, 0].grid(True, alpha=0.3)
        
        # 绘制温度变化
        if 'temperature' in history:
            axes[1, 1].plot(history['temperature'], 'orange', linewidth=2)
            axes[1, 1].set_title('温度变化')
            axes[1, 1].set_xlabel('迭代次数')
            axes[1, 1].set_ylabel('温度')
            axes[1, 1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if filename:
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            print(f"优化过程图已保存到: {filename}")
        
        plt.show()
    
    def plot_spiking_behavior(self, spike_history: Dict[str, List], 
                            filename: Optional[str] = None) -> None:
        """
        绘制神经脉冲行为
        
        Args:
            spike_history: 脉冲历史数据
            filename: 保存文件名（可选）
        """
        fig, axes = plt.subplots(2, 1, figsize=(12, 8))
        
        # 绘制脉冲计数
        if 'spike_counts' in spike_history:
            axes[0].plot(spike_history['spike_counts'], 'purple', linewidth=2)
            axes[0].set_title('神经脉冲计数')
            axes[0].set_xlabel('时间步')
            axes[0].set_ylabel('脉冲数量')
            axes[0].grid(True, alpha=0.3)
        
        # 绘制阈值变化
        if 'thresholds' in spike_history and spike_history['thresholds']:
            thresholds = np.array(spike_history['thresholds'])
            for i in range(thresholds.shape[1]):
                axes[1].plot(thresholds[:, i], label=f'神经元 {i}', alpha=0.7)
            axes[1].set_title('动态阈值变化')
            axes[1].set_xlabel('时间步')
            axes[1].set_ylabel('阈值')
            axes[1].legend()
            axes[1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if filename:
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            print(f"脉冲行为图已保存到: {filename}")
        
        plt.show()
    
    def create_summary_plot(self, optimization_data: Dict, 
                          spiking_data: Dict, 
                          filename: Optional[str] = None) -> None:
        """
        创建综合摘要图
        
        Args:
            optimization_data: 优化数据
            spiking_data: 脉冲数据
            filename: 保存文件名（可选）
        """
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # 自由能变化
        if 'free_energy' in optimization_data:
            axes[0, 0].plot(optimization_data['free_energy'], 'b-', linewidth=2)
            axes[0, 0].set_title('自由能优化过程')
            axes[0, 0].set_xlabel('迭代次数')
            axes[0, 0].set_ylabel('自由能')
            axes[0, 0].grid(True, alpha=0.3)
        
        # 脉冲计数
        if 'spike_counts' in spiking_data:
            axes[0, 1].plot(spiking_data['spike_counts'], 'purple', linewidth=2)
            axes[0, 1].set_title('神经脉冲时序')
            axes[0, 1].set_xlabel('时间步')
            axes[0, 1].set_ylabel('脉冲数量')
            axes[0, 1].grid(True, alpha=0.3)
        
        # 能量和熵
        if 'energy' in optimization_data and 'entropy' in optimization_data:
            ax2 = axes[1, 0].twinx()
            line1 = axes[1, 0].plot(optimization_data['energy'], 'r-', linewidth=2, label='能量')
            line2 = ax2.plot(optimization_data['entropy'], 'g-', linewidth=2, label='熵')
            axes[1, 0].set_title('能量和熵变化')
            axes[1, 0].set_xlabel('迭代次数')
            axes[1, 0].set_ylabel('能量')
            ax2.set_ylabel('熵')
            
            # 合并图例
            lines = line1 + line2
            labels = [l.get_label() for l in lines]
            axes[1, 0].legend(lines, labels, loc='upper right')
            axes[1, 0].grid(True, alpha=0.3)
        
        # 温度变化
        if 'temperature' in optimization_data:
            axes[1, 1].plot(optimization_data['temperature'], 'orange', linewidth=2)
            axes[1, 1].set_title('退火温度变化')
            axes[1, 1].set_xlabel('迭代次数')
            axes[1, 1].set_ylabel('温度')
            axes[1, 1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if filename:
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            print(f"综合摘要图已保存到: {filename}")
        
        plt.show()