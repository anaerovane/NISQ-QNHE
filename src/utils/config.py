"""
配置管理模块

提供项目配置管理和参数设置功能。
"""

from typing import Dict, Any, Optional
import yaml


class Config:
    """配置管理类"""
    
    def __init__(self, config_file: Optional[str] = None):
        """
        初始化配置管理器
        
        Args:
            config_file: 配置文件路径（可选）
        """
        self._config = self._get_default_config()
        
        if config_file:
            self.load_config(config_file)
    
    def _get_default_config(self) -> Dict[str, Any]:
        """获取默认配置"""
        return {
            'quantum': {
                'num_qubits': 4,
                'p_layers': 2,
                'hardware_topology': [(0, 1), (1, 2), (2, 3)],
                'graph_edges': [(0, 1), (0, 2), (1, 3), (2, 3)]
            },
            'neural': {
                'adaptive_learning_rate': 0.05,
                'base_spike_threshold': 0.5,
                'threshold_decay_rate': 0.8,
                'spike_refractory_increase': 0.4
            },
            'optimization': {
                'method': 'COBYLA',
                'max_iterations': 15,
                'tolerance': 1e-6,
                'num_time_steps': 10
            },
            'simulation': {
                'shots': 4096,
                'computational_temperature': 1.5,
                'annealing_rate': 0.9
            },
            'visualization': {
                'style': 'mpl',
                'dpi': 300
            }
        }
    
    def load_config(self, config_file: str) -> None:
        """
        从YAML文件加载配置
        
        Args:
            config_file: 配置文件路径
        """
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                loaded_config = yaml.safe_load(f)
                
            if loaded_config:
                self._update_config(self._config, loaded_config)
                print(f"配置已从文件加载: {config_file}")
        except Exception as e:
            print(f"加载配置文件时出错: {e}")
    
    def save_config(self, config_file: str) -> None:
        """
        保存配置到YAML文件
        
        Args:
            config_file: 配置文件路径
        """
        try:
            with open(config_file, 'w', encoding='utf-8') as f:
                yaml.dump(self._config, f, sort_keys=False, indent=2, 
                         default_flow_style=False)
            print(f"配置已保存到文件: {config_file}")
        except Exception as e:
            print(f"保存配置文件时出错: {e}")
    
    def _update_config(self, base: Dict[str, Any], update: Dict[str, Any]) -> None:
        """递归更新配置字典"""
        for key, value in update.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._update_config(base[key], value)
            else:
                base[key] = value
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置值
        
        Args:
            key: 配置键（支持点分隔符，如 'quantum.num_qubits'）
            default: 默认值
            
        Returns:
            配置值
        """
        keys = key.split('.')
        current = self._config
        
        for k in keys:
            if isinstance(current, dict) and k in current:
                current = current[k]
            else:
                return default
        
        return current
    
    def set(self, key: str, value: Any) -> None:
        """
        设置配置值
        
        Args:
            key: 配置键（支持点分隔符）
            value: 配置值
        """
        keys = key.split('.')
        current = self._config
        
        for k in keys[:-1]:
            if k not in current or not isinstance(current[k], dict):
                current[k] = {}
            current = current[k]
        
        current[keys[-1]] = value
    
    def get_quantum_config(self) -> Dict[str, Any]:
        """获取量子计算相关配置"""
        return self._config['quantum']
    
    def get_neural_config(self) -> Dict[str, Any]:
        """获取神经模拟相关配置"""
        return self._config['neural']
    
    def get_optimization_config(self) -> Dict[str, Any]:
        """获取优化相关配置"""
        return self._config['optimization']
    
    def get_simulation_config(self) -> Dict[str, Any]:
        """获取模拟相关配置"""
        return self._config['simulation']
    
    def get_visualization_config(self) -> Dict[str, Any]:
        """获取可视化相关配置"""
        return self._config['visualization']
    
    def validate_config(self) -> bool:
        """验证配置的有效性"""
        try:
            # 验证量子配置
            quantum = self._config['quantum']
            assert quantum['num_qubits'] > 0
            assert quantum['p_layers'] > 0
            
            # 验证神经配置
            neural = self._config['neural']
            assert 0 < neural['adaptive_learning_rate'] <= 1
            assert 0 < neural['base_spike_threshold'] <= 1
            assert 0 < neural['threshold_decay_rate'] <= 1
            
            # 验证优化配置
            optimization = self._config['optimization']
            assert optimization['max_iterations'] > 0
            assert optimization['tolerance'] > 0
            
            return True
        except (AssertionError, KeyError) as e:
            print(f"配置验证失败: {e}")
            return False
    
    def __str__(self) -> str:
        """返回配置的字符串表示"""
        return yaml.dump(self._config, sort_keys=False, indent=2, 
                        default_flow_style=False)