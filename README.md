# Quantum Neural Holographic Engine (量子神经全息引擎)

一个结合量子计算与神经形态计算的创新框架，实现基于自由能原理的量子优化算法。

## 项目概述

本项目提供了一个模块化的量子神经全息计算框架，将量子计算的并行处理能力与神经形态计算的脉冲时序特性相结合，通过自由能优化算法解决复杂优化问题。

## 核心特性

- **量子神经形态计算**：模拟生物神经元的脉冲行为与量子态演化
- **自由能优化**：基于热力学自由能原理的量子参数优化
- **模块化架构**：清晰的模块分离，便于扩展和维护
- **多格式导出**：支持YAML和QASM格式的量子线路导出
- **可视化支持**：量子线路和神经脉冲的可视化展示

## 快速开始

### 安装依赖
```bash
pip install -r requirements.txt
```

### 运行示例
```bash
cd examples
python basic_example.py
```

## 项目结构

```
quantum_neural_holography/
├── docs/                    # 文档目录
├── src/                     # 源代码目录
│   ├── core/               # 核心引擎模块
│   ├── simulator/          # 模拟器模块
│   ├── optimizer/          # 优化器模块
│   ├── io/                 # 输入输出模块
│   ├── visualization/      # 可视化模块
│   └── utils/              # 工具模块
├── tests/                  # 测试目录
├── examples/               # 示例代码
└── requirements.txt        # 依赖列表
```

## 核心模块

- **core/quantum_circuit.py**：量子线路构建和操作
- **core/neural_pulse.py**：神经脉冲模拟和时序控制
- **simulator/quantum_simulator.py**：量子态演化和测量
- **optimizer/free_energy_optimizer.py**：自由能优化算法
- **io/yaml_exporter.py**：YAML格式导出
- **io/qasm_exporter.py**：QASM格式导出

## 详细文档

请参阅 [docs/architecture.md](docs/architecture.md) 了解完整的架构设计和实现细节。