from typing import Dict, Any
from src.external.models.base_model import BaseModel
from src.external.models.doubao_model import DoubaoModel
from src.external.models.glm_model import GLMModel

class ModelFactory:
    """模型工厂 - 负责模型创建"""

    @staticmethod
    def create_model(model_name: str, config: Dict[str, Any] = None) -> BaseModel:
        """创建模型实例"""
        model_map = {
            'doubao-seed-1.8': DoubaoModel,
            'doubao-seed-1-6-251015': DoubaoModel,
            'glm-4-7-251222': GLMModel,
            'kimi-k2-thinking-251104': BaseModel,
            'deepseek-v3-2-251201': BaseModel
        }

        model_class = model_map.get(model_name, BaseModel)
        return model_class(model_name, config)