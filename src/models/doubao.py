import os
from typing import Optional
from .base_model import BaseModel
from openai import OpenAI


class DoubaoModel(BaseModel):
    """豆包AI模型的实现（使用OpenAI SDK）"""
    
    def __init__(self, api_key: str, base_url: str = "https://api.doubao.com/v1"):
        super().__init__(api_key, base_url)
        self.client = OpenAI(
            base_url=base_url,
            api_key=api_key
        )
        self.model = "doubao-seed-1-6-250615"
    
    def generate(self, prompt: str, **kwargs) -> Optional[str]:
        """
        使用豆包模型生成文本
        
        Args:
            prompt: 提示词
            **kwargs: 其他参数（如max_tokens, temperature等）
            
        Returns:
            AI生成的文本，失败时返回None
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=kwargs.get("max_tokens", 4000),
                temperature=kwargs.get("temperature", 0.7),
                top_p=kwargs.get("top_p", 0.9),
                stream=False
            )
            
            if response and hasattr(response, 'choices') and response.choices:
                return response.choices[0].message.content.strip()
            
            print("豆包API响应中没有有效的选择")
            return None
            
        except Exception as e:
            print(f"豆包API请求异常: {type(e).__name__}: {e}")
            return None
    
    def get_name(self) -> str:
        """获取模型名称"""
        return "豆包"
