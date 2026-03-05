import os
from typing import Dict, Any

class VolcEngineConfig:
    """火山引擎配置"""

    # API配置
    DASHSCOPE_API_KEY = "40ea6fdc-9dba-4d67-bb60-3637556b0449"
    BASE_URL = "https://ark.cn-beijing.volces.com/api/v3"

    # 模型配置
    MODEL_NAME = "doubao-seed-1-8-251228"

    # 请求参数
    MAX_TOKENS = 1024
    TEMPERATURE = 0.8
    TOP_P = 0.7

    # 并发配置
    MAX_WORKERS = 5
    API_RETRY_TIMES = 3
    API_RETRY_DELAY = 2

    # 深度思考模式
    THINKING_TYPE = "enabled"
    REASONING_EFFORT = "medium"

    def __init__(self):
        self._load_from_env()

    def _load_from_env(self):
        self.DASHSCOPE_API_KEY = os.environ.get('VOLC_API_KEY', self.DASHSCOPE_API_KEY)
        self.BASE_URL = os.environ.get('VOLC_API_URL', self.BASE_URL)
        self.MODEL_NAME = os.environ.get('VOLC_MODEL_NAME', self.MODEL_NAME)

    def save_to_env(self):
        os.environ['VOLC_API_KEY'] = self.DASHSCOPE_API_KEY
        os.environ['VOLC_API_URL'] = self.BASE_URL
        os.environ['VOLC_MODEL_NAME'] = self.MODEL_NAME

    def get_headers(self) -> Dict[str, str]:
        return {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.DASHSCOPE_API_KEY}"
        }

    def get_request_params(self) -> Dict[str, Any]:
        return {
            "model": self.MODEL_NAME,
            "max_tokens": self.MAX_TOKENS,
            "temperature": self.TEMPERATURE,
            "top_p": self.TOP_P,
            "thinking": {
                "type": self.THINKING_TYPE
            },
            "reasoning_effort": self.REASONING_EFFORT
        }

    def validate_config(self) -> bool:
        if not self.DASHSCOPE_API_KEY:
            print("错误：API密钥未设置")
            return False
        if not self.BASE_URL:
            print("错误：API地址未设置")
            return False
        if not self.MODEL_NAME:
            print("错误：模型名称未设置")
            return False
        return True
