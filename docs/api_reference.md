# API参考文档

## 概述

本文档详细说明量子神经全息引擎各模块的API接口和使用方法。

## 核心引擎模块 (core/)

### QuantumCircuitBuilder 类

量子线路构建器，负责量子门操作和线路组合。

#### 构造函数
```python
QuantumCircuitBuilder(num_qubits: int, hardware_topology: List[Tuple[int, int]])
```

**参数**:
- `num_qubits`: 量子比特数量
- `hardware_topology`: 硬件拓扑结构，表示量子比特连接关系

#### 方法

##### apply_gate_with_swaps
```python
apply_gate_with_swaps(qc: QuantumCircuit, gate_callable: Callable, qubits: Tuple[int, int]) -> None
```

在考虑硬件限制的情况下应用量子门操作。

**参数**:
- `qc`: 目标量子线路
- `gate_callable`: 量子门应用函数
- `qubits`: 目标量子比特对

##### create_initial_state
```python
create_initial_state() -> QuantumCircuit
```

创建初始量子态（均匀叠加态）。

**返回**: 包含Hadamard门的量子线路

##### build_problem_hamiltonian
```python
build_problem_hamiltonian(graph_edges: List[Tuple[int, int]]) -> SparsePauliOp
```

构建问题哈密顿量。

**参数**:
- `graph_edges`: 图边列表，定义问题结构

**返回**: 稀疏泡利算符表示的哈密顿量

##### create_neuro_holographic_ansatz
```python
create_neuro_holographic_ansatz(betas: np.ndarray, gammas: np.ndarray, p_layers: int) -> QuantumCircuit
```

创建神经全息Ansatz线路。

**参数**:
- `betas`: 单量子比特旋转参数
- `gammas`: 双量子比特纠缠参数
- `p_layers`: 线路层数

**返回**: 参数化量子线路

### NeuralPulseSimulator 类

神经脉冲模拟器，实现量子神经形态计算的脉冲时序模拟。

#### 构造函数
```python
NeuralPulseSimulator(num_qubits: int, graph_edges: List[Tuple[int, int]])
```

**参数**:
- `num_qubits`: 量子比特数量
- `graph_edges`: 图边列表，定义神经元连接关系

#### 方法

##### simulate_spiking_behavior
```python
simulate_spiking_behavior(state_circuit: QuantumCircuit, betas: np.ndarray, 
                        gammas: np.ndarray, time_step: int) -> Tuple[np.ndarray, np.ndarray]
```

模拟神经脉冲行为并更新参数。

**参数**:
- `state_circuit`: 当前量子态线路
- `betas`: 单量子比特旋转参数
- `gammas`: 双量子比特纠缠参数
- `time_step`: 当前时间步

**返回**: 更新后的betas和gammas参数

##### get_spike_statistics
```python
get_spike_statistics() -> Dict
```

获取脉冲统计信息。

**返回**: 包含脉冲统计数据的字典

##### reset
```python
reset() -> None
```

重置模拟器状态。

## 模拟器模块 (simulator/)

### QuantumSimulator 类

量子模拟器，提供量子态演化和测量功能。

#### 构造函数
```python
QuantumSimulator(method: str = 'statevector')
```

**参数**:
- `method`: 模拟方法 ('statevector', 'density_matrix', 'matrix_product_state')

#### 方法

##### compute_energy
```python
compute_energy(circuit: QuantumCircuit, hamiltonian: SparsePauliOp) -> float
```

计算量子线路在给定哈密顿量下的期望能量。

**参数**:
- `circuit`: 量子线路
- `hamiltonian`: 哈密顿量

**返回**: 期望能量值

##### compute_entropy
```python
compute_entropy(circuit: QuantumCircuit, subsystem_size: int) -> float
```

计算量子态的子系统熵。

**参数**:
- `circuit`: 量子线路
- `subsystem_size`: 子系统大小

**返回**: 子系统熵值

##### compute_free_energy
```python
compute_free_energy(circuit: QuantumCircuit, hamiltonian: SparsePauliOp, 
                  temperature: float) -> float
```

计算自由能 F = E - T*S。

**参数**:
- `circuit`: 量子线路
- `hamiltonian`: 哈密顿量
- `temperature`: 温度参数

**返回**: 自由能值

##### measure_circuit
```python
measure_circuit(circuit: QuantumCircuit, shots: int = 4096) -> Dict[str, int]
```

对量子线路进行测量。

**参数**:
- `circuit`: 量子线路
- `shots`: 测量次数

**返回**: 测量结果统计

##### analyze_measurement_results
```python
analyze_measurement_results(counts: Dict[str, int]) -> Dict
```

分析测量结果。

**参数**:
- `counts`: 测量结果统计

**返回**: 分析结果字典

## 优化器模块 (optimizer/)

### FreeEnergyOptimizer 类

自由能优化器，实现基于自由能原理的量子参数优化。

#### 构造函数
```python
FreeEnergyOptimizer(p_layers: int, num_gamma_params: int)
```

**参数**:
- `p_layers`: 量子线路层数
- `num_gamma_params`: gamma参数数量

#### 方法

##### create_objective_function
```python
create_objective_function(initial_circuit: QuantumCircuit, hamiltonian: SparsePauliOp,
                        temperature: float, circuit_builder: QuantumCircuitBuilder) -> Callable
```

创建自由能目标函数。

**参数**:
- `initial_circuit`: 初始量子线路
- `hamiltonian`: 问题哈密顿量
- `temperature`: 温度参数
- `circuit_builder`: 量子线路构建器

**返回**: 目标函数

##### optimize_parameters
```python
optimize_parameters(objective_func: Callable, initial_params: np.ndarray) -> Tuple[np.ndarray, float]
```

优化量子参数。

**参数**:
- `objective_func`: 目标函数
- `initial_params`: 初始参数

**返回**: 优化后的参数和最小自由能值

##### initialize_parameters
```python
initialize_parameters() -> np.ndarray
```

初始化优化参数。

**返回**: 随机初始化的参数数组

##### get_optimization_summary
```python
get_optimization_summary() -> Dict
```

获取优化过程摘要。

**返回**: 优化摘要字典

## 输入输出模块 (io/)

### YAMLExporter 类

YAML格式导出器。

#### 构造函数
```python
YAMLExporter(num_qubits: int)
```

**参数**:
- `num_qubits`: 量子比特数量

#### 方法

##### convert_circuit_to_yaml
```python
convert_circuit_to_yaml(circuit: QuantumCircuit, project_name: str = "Neuro-Holographic Engine Task") -> str
```

将量子线路转换为YAML格式。

**参数**:
- `circuit`: 量子线路
- `project_name`: 项目名称

**返回**: YAML格式字符串

##### export_to_file
```python
export_to_file(circuit: QuantumCircuit, filename: str, 
              project_name: str = "Neuro-Holographic Engine Task") -> None
```

将量子线路导出到YAML文件。

**参数**:
- `circuit`: 量子线路
- `filename`: 输出文件名
- `project_name`: 项目名称

### QASMExporter 类

QASM格式导出器。

#### 方法

##### convert_circuit_to_qasm
```python
convert_circuit_to_qasm(circuit: QuantumCircuit) -> str
```

将量子线路转换为QASM格式。

**参数**:
- `circuit`: 量子线路

**返回**: QASM格式字符串

##### export_to_file
```python
export_to_file(circuit: QuantumCircuit, filename: str) -> None
```

将量子线路导出到QASM文件。

**参数**:
- `circuit`: 量子线路
- `filename`: 输出文件名

## 可视化模块 (visualization/)

### QuantumVisualizer 类

量子可视化器。

#### 方法

##### plot_circuit
```python
plot_circuit(circuit: QuantumCircuit, filename: Optional[str] = None, style: str = 'text') -> None
```

绘制量子线路图。

**参数**:
- `circuit`: 量子线路
- `filename`: 保存文件名（可选）
- `style`: 绘制风格 ('text', 'mpl', 'latex')

##### plot_measurement_results
```python
plot_measurement_results(counts: Dict[str, int], filename: Optional[str] = None) -> None
```

绘制测量结果直方图。

**参数**:
- `counts`: 测量结果统计
- `filename`: 保存文件名（可选）

##### plot_optimization_history
```python
plot_optimization_history(history: Dict[str, List[float]], filename: Optional[str] = None) -> None
```

绘制优化过程历史。

**参数**:
- `history`: 优化历史数据
- `filename`: 保存文件名（可选）

## 工具模块 (utils/)

### Config 类

配置管理器。

#### 构造函数
```python
Config(config_file: Optional[str] = None)
```

**参数**:
- `config_file`: 配置文件路径（可选）

#### 方法

##### get
```python
get(key: str, default: Any = None) -> Any
```

获取配置值。

**参数**:
- `key`: 配置键（支持点分隔符）
- `default`: 默认值

**返回**: 配置值

##### set
```python
set(key: str, value: Any) -> None
```

设置配置值。

**参数**:
- `key`: 配置键
- `value`: 配置值

##### load_config
```python
load_config(config_file: str) -> None
```

从YAML文件加载配置。

**参数**:
- `config_file`: 配置文件路径

##### save_config
```python
save_config(config_file: str) -> None
```

保存配置到YAML文件。

**参数**:
- `config_file`: 配置文件路径

## 使用示例

### 基础使用
```python
from src.core.quantum_circuit import QuantumCircuitBuilder
from src.core.neural_pulse import NeuralPulseSimulator
from src.optimizer.free_energy_optimizer import FreeEnergyOptimizer

# 初始化模块
circuit_builder = QuantumCircuitBuilder(4, [(0,1), (1,2), (2,3)])
neural_simulator = NeuralPulseSimulator(4, [(0,1), (0,2)])
optimizer = FreeEnergyOptimizer(2, 6)

# 构建初始量子态
initial_circuit = circuit_builder.create_initial_state()

# 优化参数
initial_params = optimizer.initialize_parameters()
objective_func = optimizer.create_objective_function(
    initial_circuit, hamiltonian, 1.5, circuit_builder
)
optimized_params, min_energy = optimizer.optimize_parameters(objective_func, initial_params)
```

### 完整流程
```python
import sys
sys.path.append('src')

from src import (
    QuantumCircuitBuilder, NeuralPulseSimulator, QuantumSimulator,
    FreeEnergyOptimizer, YAMLExporter, QuantumVisualizer, Config
)

# 加载配置
config = Config()

# 初始化所有模块
circuit_builder = QuantumCircuitBuilder(
    config.get('quantum.num_qubits'),
    config.get('quantum.hardware_topology')
)

# ... 完整的使用流程
```

## 错误处理

所有模块都包含适当的错误处理机制，主要错误类型包括：

- `ValueError`: 参数验证错误
- `RuntimeError`: 运行时错误
- `FileNotFoundError`: 文件操作错误

建议在使用时使用try-except块进行错误处理。

## 性能提示

1. 对于大规模量子系统，建议使用状态向量模拟方法
2. 优化过程中可以适当减少测量次数以提高性能
3. 可视化功能可以保存到文件以减少内存占用