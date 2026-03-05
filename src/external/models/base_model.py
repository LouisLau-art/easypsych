from typing import Dict, Any

class BaseModel:
    """基础模型类"""

    def __init__(self, model_name: str, config: Dict[str, Any] = None):
        self.model_name = model_name
        self.config = config or {}
        self.supported_features = []

    def chat_completion(self, messages: list, **kwargs) -> Dict[str, Any]:
        """聊天完成API"""
        raise NotImplementedError("Subclasses must implement this method")

    def validate_api_key(self) -> bool:
        """验证API密钥"""
        raise NotImplementedError("Subclasses must implement this method")

    def get_model_info(self) -> Dict[str, Any]:
        """获取模型信息"""
        return {
            'name': self.model_name,
            'features': self.supported_features
        }