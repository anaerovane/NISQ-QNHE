"""
基础示例：量子神经全息引擎的基本使用
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.core.quantum_circuit import QuantumCircuitBuilder
from src.core.neural_pulse import NeuralPulseSimulator
from src.simulator.quantum_simulator import QuantumSimulator
from src.optimizer.free_energy_optimizer import FreeEnergyOptimizer
from src.io.yaml_exporter import YAMLExporter
from src.io.qasm_exporter import QASMExporter
from src.visualization.quantum_visualizer import QuantumVisualizer
from src.utils.config import Config


def basic_example():
    """基础示例函数"""
    print("=== 量子神经全息引擎基础示例 ===\n")
    
    # 1. 加载配置
    config = Config()
    quantum_config = config.get_quantum_config()
    neural_config = config.get_neural_config()
    optimization_config = config.get_optimization_config()
    
    print("1. 配置加载完成")
    print(f"   量子比特数: {quantum_config['num_qubits']}")
    print(f"   线路层数: {quantum_config['p_layers']}")
    print(f"   图边: {quantum_config['graph_edges']}")
    
    # 2. 初始化各模块
    circuit_builder = QuantumCircuitBuilder(
        num_qubits=quantum_config['num_qubits'],
        hardware_topology=quantum_config['hardware_topology']
    )
    
    neural_simulator = NeuralPulseSimulator(
        num_qubits=quantum_config['num_qubits'],
        graph_edges=quantum_config['graph_edges']
    )
    
    quantum_simulator = QuantumSimulator()
    
    num_gamma_params = 3 * (quantum_config['num_qubits'] // 2) * quantum_config['p_layers']
    optimizer = FreeEnergyOptimizer(
        p_layers=quantum_config['p_layers'],
        num_gamma_params=num_gamma_params
    )
    
    print("\n2. 模块初始化完成")
    
    # 3. 构建初始量子态
    initial_circuit = circuit_builder.create_initial_state()
    hamiltonian = circuit_builder.build_problem_hamiltonian(quantum_config['graph_edges'])
    
    print("\n3. 初始量子态构建完成")
    print(f"   哈密顿量维度: {hamiltonian.num_qubits}")
    
    # 4. 单步优化演示
    print("\n4. 单步优化演示")
    
    # 初始化参数
    initial_params = optimizer.initialize_parameters()
    betas = initial_params[:quantum_config['p_layers']]
    gammas = initial_params[quantum_config['p_layers']:]
    
    # 创建目标函数
    objective_func = optimizer.create_objective_function(
        initial_circuit=initial_circuit,
        hamiltonian=hamiltonian,
        temperature=1.5,
        circuit_builder=circuit_builder
    )
    
    # 执行优化
    optimized_params, min_free_energy = optimizer.optimize_parameters(
        objective_func, initial_params
    )
    
    print(f"   优化完成，最低自由能: {min_free_energy:.4f}")
    
    # 5. 神经脉冲模拟
    print("\n5. 神经脉冲模拟演示")
    
    betas_opt = optimized_params[:quantum_config['p_layers']]
    gammas_opt = optimized_params[quantum_config['p_layers']:]
    
    # 模拟脉冲行为
    betas_updated, gammas_updated = neural_simulator.simulate_spiking_behavior(
        state_circuit=initial_circuit,
        betas=betas_opt,
        gammas=gammas_opt,
        time_step=0
    )
    
    spike_stats = neural_simulator.get_spike_statistics()
    print(f"   脉冲统计: {spike_stats}")
    
    # 6. 构建最终量子线路
    print("\n6. 构建最终量子线路")
    
    final_ansatz = circuit_builder.create_neuro_holographic_ansatz(
        betas=betas_updated,
        gammas=gammas_updated,
        p_layers=quantum_config['p_layers']
    )
    
    final_circuit = initial_circuit.compose(final_ansatz)
    
    print(f"   最终线路深度: {final_circuit.depth()}")
    print(f"   最终线路大小: {final_circuit.size()}")
    
    # 7. 测量结果
    print("\n7. 量子测量")
    
    counts = quantum_simulator.measure_circuit(final_circuit, shots=1024)
    analysis = quantum_simulator.analyze_measurement_results(counts)
    
    print(f"   测量状态数: {analysis['num_states']}")
    print(f"   最可能状态: {analysis['most_probable_state']}")
    print(f"   概率: {analysis['probability']:.4f}")
    
    # 8. 导出结果
    print("\n8. 结果导出")
    
    yaml_exporter = YAMLExporter(quantum_config['num_qubits'])
    qasm_exporter = QASMExporter()
    
    # 导出YAML
    yaml_content = yaml_exporter.convert_circuit_to_yaml(final_circuit)
    print("   YAML导出完成")
    
    # 导出QASM
    qasm_content = qasm_exporter.convert_circuit_to_qasm(final_circuit)
    print("   QASM导出完成")
    
    # 9. 可视化
    print("\n9. 可视化演示")
    
    visualizer = QuantumVisualizer()
    
    # 绘制测量结果
    visualizer.plot_measurement_results(counts)
    
    # 绘制优化历史
    visualizer.plot_optimization_history(optimizer.history)
    
    print("\n=== 示例执行完成 ===")
    
    return {
        'config': config,
        'circuit': final_circuit,
        'counts': counts,
        'analysis': analysis,
        'yaml_content': yaml_content,
        'qasm_content': qasm_content
    }


if __name__ == "__main__":
    basic_example()