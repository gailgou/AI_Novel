from abc import ABC, abstractmethod
from typing import Optional


class BaseModel(ABC):
    """AI模型的基础抽象类"""
    
    def __init__(self, api_key: str, base_url: str):
        self.api_key = api_key
        self.base_url = base_url
    
    @abstractmethod
    def generate(self, prompt: str, **kwargs) -> Optional[str]:
        """
        生成AI响应
        
        Args:
            prompt: 提示词
            **kwargs: 其他参数
            
        Returns:
            AI生成的文本，失败时返回None
        """
        pass
    
    @abstractmethod
    def get_name(self) -> str:
        """获取模型名称"""
        pass
