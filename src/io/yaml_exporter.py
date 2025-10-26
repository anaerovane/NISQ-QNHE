"""
YAML导出模块

提供量子线路的YAML格式导出功能。
"""

import yaml
import uuid
from qiskit import QuantumCircuit
from typing import Dict, List, Any


class YAMLExporter:
    """YAML导出器类"""
    
    def __init__(self, num_qubits: int):
        """
        初始化YAML导出器
        
        Args:
            num_qubits: 量子比特数量
        """
        self.num_qubits = num_qubits
    
    def convert_circuit_to_yaml(self, circuit: QuantumCircuit, 
                              project_name: str = "Neuro-Holographic Engine Task") -> str:
        """
        将量子线路转换为YAML格式
        
        Args:
            circuit: 量子线路
            project_name: 项目名称
            
        Returns:
            YAML格式字符串
        """
        steps_data = []
        
        for i, instruction in enumerate(circuit.data):
            op, qargs, cargs = instruction.operation, instruction.qubits, instruction.clbits
            
            gate_data = {
                'name': op.name,
                'targets': [circuit.qubits.index(q) for q in qargs]
            }
            
            # 添加参数信息
            if op.params:
                gate_data['theta'] = float(op.params[0])
                
            # 添加测量信息
            if op.name == 'measure':
                gate_data['bit'] = circuit.clbits.index(cargs[0])
                
            steps_data.append({
                'index': i, 
                'gates': [gate_data]
            })
        
        # 构建完整的YAML数据结构
        yaml_data = {
            'version': '1.1',
            'circuitType': 'simple',
            'computerType': 10,
            'instanceId': str(uuid.uuid4()),
            'measurePosition': list(range(self.num_qubits)),
            'projectName': project_name,
            'quantumNum': self.num_qubits,
            'steps': steps_data
        }
        
        return yaml.dump(yaml_data, sort_keys=False, indent=2, default_flow_style=False)
    
    def export_to_file(self, circuit: QuantumCircuit, 
                     filename: str, 
                     project_name: str = "Neuro-Holographic Engine Task") -> None:
        """
        将量子线路导出到YAML文件
        
        Args:
            circuit: 量子线路
            filename: 输出文件名
            project_name: 项目名称
        """
        yaml_content = self.convert_circuit_to_yaml(circuit, project_name)
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(yaml_content)
        
        print(f"量子线路已导出到: {filename}")
    
    def get_yaml_metadata(self, circuit: QuantumCircuit) -> Dict[str, Any]:
        """
        获取YAML导出的元数据信息
        
        Args:
            circuit: 量子线路
            
        Returns:
            元数据字典
        """
        return {
            'num_qubits': self.num_qubits,
            'num_gates': len(circuit.data),
            'gate_types': list(set(instruction.operation.name 
                                 for instruction in circuit.data)),
            'depth': circuit.depth(),
            'size': circuit.size()
        }