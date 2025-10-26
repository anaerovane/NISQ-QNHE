"""
QASM导出模块

提供量子线路的QASM格式导出功能。
"""

from qiskit.qasm2 import dumps as qasm2_dumps
from qiskit import QuantumCircuit


class QASMExporter:
    """QASM导出器类"""
    
    def __init__(self):
        """初始化QASM导出器"""
        pass
    
    def convert_circuit_to_qasm(self, circuit: QuantumCircuit) -> str:
        """
        将量子线路转换为QASM格式
        
        Args:
            circuit: 量子线路
            
        Returns:
            QASM格式字符串
        """
        # 创建包含测量的线路副本
        qasm_circuit = circuit.copy()
        qasm_circuit.measure_all()
        
        return qasm2_dumps(qasm_circuit)
    
    def export_to_file(self, circuit: QuantumCircuit, filename: str) -> None:
        """
        将量子线路导出到QASM文件
        
        Args:
            circuit: 量子线路
            filename: 输出文件名
        """
        qasm_content = self.convert_circuit_to_qasm(circuit)
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(qasm_content)
        
        print(f"量子线路已导出到: {filename}")
    
    def get_qasm_metadata(self, circuit: QuantumCircuit) -> dict:
        """
        获取QASM导出的元数据信息
        
        Args:
            circuit: 量子线路
            
        Returns:
            元数据字典
        """
        qasm_content = self.convert_circuit_to_qasm(circuit)
        
        return {
            'qasm_version': '2.0',
            'num_qubits': circuit.num_qubits,
            'num_clbits': circuit.num_clbits,
            'num_gates': len(circuit.data),
            'file_size': len(qasm_content),
            'lines': len(qasm_content.split('\n'))
        }