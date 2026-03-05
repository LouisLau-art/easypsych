from typing import Dict, Any
from src.external.models.base_model import BaseModel

class DoubaoModel(BaseModel):
    """豆包模型"""

    def __init__(self, model_name: str, config: Dict[str, Any] = None):
        super().__init__(model_name, config)
        self.supported_features = ['chat', 'reasoning']

    def chat_completion(self, messages: list, **kwargs) -> Dict[str, Any]:
        """聊天完成API"""
        from llm_volcengine import VolcEngineLLM
        llm = VolcEngineLLM()
        return llm.chat_completion(messages)

    def validate_api_key(self) -> bool:
        """验证API密钥"""
        from llm_volcengine import VolcEngineLLM
        llm = VolcEngineLLM()
        try:
            llm.validate_api_key()
            return True
        except Exception as e:
            print(f"API密钥验证失败: {e}")
            return False