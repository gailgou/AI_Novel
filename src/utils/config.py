import os
import yaml
from typing import Dict, Any, Optional


class Config:
    """配置管理类"""
    
    _instance = None
    
    def __new__(cls, config_path: Optional[str] = None):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self, config_path: Optional[str] = None):
        if self._initialized:
            return
            
        if config_path is None:
            # 默认配置路径
            current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            self.config_path = os.path.join(current_dir, "config", "config.yaml")
        else:
            self.config_path = config_path
            
        self._config = self._load_config()
        self._initialized = True
    
    def _load_config(self) -> Dict[str, Any]:
        """加载配置文件"""
        if not os.path.exists(self.config_path):
            # 检查是否存在模板文件
            template_path = self.config_path.replace("config.yaml", "config.yaml.template")
            if os.path.exists(template_path):
                print(f"警告：配置文件 {self.config_path} 不存在，请复制 {template_path} 并修改配置。")
            else:
                print(f"错误：配置文件 {self.config_path} 不存在。")
            return {}
        
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except Exception as e:
            print(f"加载配置文件失败: {e}")
            return {}
    
    def get(self, key: str, default: Any = None) -> Any:
        """获取配置项"""
        keys = key.split('.')
        config = self._config
        
        for k in keys:
            if isinstance(config, dict) and k in config:
                config = config[k]
            else:
                return default
        
        return config
    
    def get_api_key(self, model_name: str) -> Optional[str]:
        """获取API密钥"""
        return self.get(f"api.{model_name}.key")
    
    def get_api_base_url(self, model_name: str) -> Optional[str]:
        """获取API基础URL"""
        return self.get(f"api.{model_name}.base_url")
    
    def get_default_model(self) -> str:
        """获取默认模型"""
        return self.get("defaults.model", "doubao")
    
    def get_data_directory(self) -> str:
        """获取数据存储目录"""
        data_dir = self.get("data.directory", "data")
        # 如果是相对路径，转换为相对于项目根目录的绝对路径
        if not os.path.isabs(data_dir):
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            data_dir = os.path.join(project_root, data_dir)
        # 确保数据目录存在
        os.makedirs(data_dir, exist_ok=True)
        return data_dir
    
    def is_configured(self, model_name: str) -> bool:
        """检查模型是否已配置"""
        return bool(self.get_api_key(model_name))
