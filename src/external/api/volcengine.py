import requests
import json
import logging
from typing import Dict, List, Any, Optional
from src.external.config.volcengine_config import VolcEngineConfig

logger = logging.getLogger(__name__)

class VolcEngineAPI:
    """火山引擎API接口"""

    def __init__(self, config: Optional[VolcEngineConfig] = None):
        self.config = config or VolcEngineConfig()

    def _get_chat_completion_url(self) -> str:
        base = self.config.BASE_URL.rstrip('/')
        if base.endswith('/chat/completions'):
            return base
        return f"{base}/chat/completions"

    def chat_completion(self, messages: List[Dict[str, Any]],
                       stream: bool = False,
                       response_format: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """聊天完成API"""
        try:
            headers = self.config.get_headers()
            params = self.config.get_request_params()
            params['messages'] = messages
            params['stream'] = stream
            params['response_format'] = response_format

            response = requests.post(
                self._get_chat_completion_url(),
                headers=headers,
                json=params,
                timeout=60
            )
            response.raise_for_status()

            result = response.json()
            return {
                'content': result['choices'][0]['message']['content'],
                'model_used': result.get('model'),
                'usage': result.get('usage')
            }

        except Exception as e:
            logger.error(f"API调用失败: {str(e)}")
            raise
