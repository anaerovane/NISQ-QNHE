# 架构图文档

## 系统整体架构图

### 模块关系图

```mermaid
graph TB
    subgraph "用户接口层"
        A[用户应用程序]
        B[配置管理]
    end
    
    subgraph "核心引擎层"
        C[量子线路构建器]
        D[神经脉冲模拟器]
    end
    
    subgraph "计算服务层"
        E[量子模拟器]
        F[自由能优化器]
    end
    
    subgraph "数据服务层"
        G[YAML导出器]
        H[QASM导出器]
        I[可视化器]
    end
    
    A --> B
    B --> C
    B --> D
    C --> E
    D --> E
    E --> F
    F --> G
    F --> H
    F --> I
    G --> A
    H --> A
    I --> A
```

### 数据流图

```mermaid
sequenceDiagram
    participant User as 用户
    participant Config as 配置管理
    participant QCB as 量子线路构建
    participant NPS as 神经脉冲模拟
    participant QS as 量子模拟器
    participant FEO as 自由能优化
    participant IO as 输入输出
    participant Viz as 可视化
    
    User->>Config: 1. 加载配置
    Config->>QCB: 2. 初始化参数
    QCB->>NPS: 3. 构建初始线路
    
    loop 优化循环
        NPS->>QS: 4. 量子态演化
        QS->>FEO: 5. 计算自由能
        FEO->>NPS: 6. 参数优化
        NPS->>NPS: 7. 脉冲模拟
    end
    
    QCB->>IO: 8. 导出结果
    IO->>Viz: 9. 数据可视化
    Viz->>User: 10. 展示结果
```

## 核心模块详细架构

### 量子线路构建模块

```mermaid
graph LR
    subgraph "QuantumCircuitBuilder"
        A1[硬件拓扑处理] --> A2[最短路径查找]
        A2 --> A3[SWAP门优化]
        A3 --> A4[量子门应用]
        
        B1[哈密顿量构建] --> B2[泡利算符构造]
        
        C1[参数化线路] --> C2[Ansatz生成]
        C2 --> C3[线路组合]
    end
    
    A4 --> D[量子线路输出]
    B2 --> D
    C3 --> D
```

### 神经脉冲模拟模块

```mermaid
graph TD
    subgraph "NeuralPulseSimulator"
        A[量子测量] --> B[脉冲检测]
        B --> C[动态阈值调整]
        C --> D[参数更新]
        D --> E[时序分析]
        E --> F[学习率调整]
    end
    
    F --> G[更新后的参数]
```

### 自由能优化流程

```mermaid
graph TD
    A[初始化参数] --> B[构建目标函数]
    B --> C[计算自由能 F=E-TS]
    C --> D{收敛检查}
    D -->|是| E[返回最优参数]
    D -->|否| F[参数更新]
    F --> B
```

## 类关系图

### 核心类关系

```mermaid
classDiagram
    class QuantumCircuitBuilder {
        +num_qubits: int
        +hardware_topology: List
        +create_initial_state() QuantumCircuit
        +build_problem_hamiltonian() SparsePauliOp
        +create_neuro_holographic_ansatz() QuantumCircuit
    }
    
    class NeuralPulseSimulator {
        +num_qubits: int
        +graph_edges: List
        +simulate_spiking_behavior() Tuple
        +get_spike_statistics() Dict
    }
    
    class QuantumSimulator {
        +compute_energy() float
        +compute_entropy() float
        +compute_free_energy() float
        +measure_circuit() Dict
    }
    
    class FreeEnergyOptimizer {
        +p_layers: int
        +create_objective_function() Callable
        +optimize_parameters() Tuple
    }
    
    QuantumCircuitBuilder --> QuantumSimulator : 使用
    NeuralPulseSimulator --> QuantumSimulator : 使用
    FreeEnergyOptimizer --> QuantumCircuitBuilder : 依赖
```

## 配置管理架构

### 配置层次结构

```mermaid
graph TD
    A[配置文件 config.yaml] --> B[Config管理器]
    B --> C1[量子配置]
    B --> C2[神经配置]
    B --> C3[优化配置]
    B --> C4[模拟配置]
    B --> C5[可视化配置]
    
    C1 --> D1[num_qubits]
    C1 --> D2[p_layers]
    C1 --> D3[hardware_topology]
    
    C2 --> D4[adaptive_learning_rate]
    C2 --> D5[base_spike_threshold]
    
    C3 --> D6[method]
    C3 --> D7[max_iterations]
```

## 数据流架构

### 主要数据类型流

```mermaid
graph LR
    A[配置参数] --> B[量子线路]
    B --> C[量子态向量]
    C --> D[测量结果]
    D --> E[优化参数]
    E --> F[脉冲统计数据]
    F --> G[可视化数据]
    G --> H[导出文件]
```

### 优化过程数据流

```mermaid
graph TD
    A[初始参数] --> B[量子线路构建]
    B --> C[量子态演化]
    C --> D[能量计算]
    C --> E[熵计算]
    D --> F[自由能计算]
    E --> F
    F --> G[参数优化]
    G --> H[收敛检查]
    H -->|否| A
    H -->|是| I[最优参数]
```

## 性能监控架构

### 监控指标流

```mermaid
graph LR
    A[量子线路深度] --> M[性能监控]
    B[优化迭代次数] --> M
    C[自由能变化] --> M
    D[脉冲计数] --> M
    E[计算时间] --> M
    M --> N[性能报告]
    N --> O[优化建议]
```

## 扩展架构设计

### 插件扩展架构

```mermaid
graph TD
    A[核心框架] --> B[插件接口]
    B --> C1[新量子门插件]
    B --> C2[优化算法插件]
    B --> C3[可视化插件]
    B --> C4[导出格式插件]
    
    C1 --> D1[自定义门操作]
    C2 --> D2[新优化方法]
    C3 --> D3[新图表类型]
    C4 --> D4[新文件格式]
```

## 部署架构

### 运行环境架构

```mermaid
graph TD
    A[Python环境] --> B[Qiskit依赖]
    B --> C[科学计算库]
    C --> D[可视化库]
    
    E[配置文件] --> F[运行实例]
    F --> G[结果输出]
    G --> H[日志文件]
    G --> I[导出文件]
    G --> J[可视化图表]
```

这些架构图完整展示了量子神经全息引擎的系统设计，从整体架构到具体模块实现，为项目的理解和维护提供了清晰的视觉参考。