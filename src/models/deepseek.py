import requests
import json
from typing import Optional
from .base_model import BaseModel


class DeepSeekModel(BaseModel):
    """DeepSeek AI模型的实现"""
    
    def __init__(self, api_key: str, base_url: str = "https://api.deepseek.com/v1/chat/completions"):
        super().__init__(api_key, base_url)
        self.model = "deepseek-chat"
    
    def generate(self, prompt: str, **kwargs) -> Optional[str]:
        """
        使用DeepSeek模型生成文本
        
        Args:
            prompt: 提示词
            **kwargs: 其他参数（如max_tokens, temperature等）
            
        Returns:
            AI生成的文本，失败时返回None
        """
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        messages = [
            {"role": "user", "content": prompt}
        ]
        
        data = {
            "model": self.model,
            "messages": messages,
            "max_tokens": kwargs.get("max_tokens", 4000),
            "temperature": kwargs.get("temperature", 0.7),
            "top_p": kwargs.get("top_p", 0.9),
            "frequency_penalty": kwargs.get("frequency_penalty", 0.0),
            "presence_penalty": kwargs.get("presence_penalty", 0.0),
            "stream": False
        }
        
        try:
            response = requests.post(
                self.base_url,
                headers=headers,
                data=json.dumps(data),
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                if ("choices" in result and result["choices"] and 
                    "message" in result["choices"][0] and 
                    "content" in result["choices"][0]["message"]):
                    return result["choices"][0]["message"]["content"].strip()
            
            print(f"DeepSeek API请求失败: {response.status_code}")
            if response.text:
                print(f"错误信息: {response.text}")
            
        except requests.exceptions.RequestException as e:
            print(f"DeepSeek API请求异常: {e}")
        except json.JSONDecodeError as e:
            print(f"DeepSeek API响应解析失败: {e}")
        
        return None
    
    def get_name(self) -> str:
        """获取模型名称"""
        return "DeepSeek"
