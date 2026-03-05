#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EasyPsych - 火山引擎配置文件
本文件包含火山引擎方舟API的配置信息
"""

import os
from typing import Dict, Optional, List, Any

class VolcEngineConfig:
    """火山引擎API配置"""

    # API基础配置
    DASHSCOPE_API_KEY = "40ea6fdc-9dba-4d67-bb60-3637556b0449"  # 可被 VOLC_API_KEY 环境变量覆盖
    BASE_URL = "https://ark.cn-beijing.volces.com/api/v3"

    # 模型配置
    MODEL_NAME = "doubao-seed-1-8-251228"  # 默认使用豆包种子模型

    # 请求参数配置
    MAX_TOKENS = 1024
    TEMPERATURE = 0.8
    TOP_P = 0.7

    # 并发配置
    MAX_WORKERS = 5
    API_RETRY_TIMES = 3
    API_RETRY_DELAY = 2

    # 深度思考模式
    THINKING_TYPE = "enabled"  # enabled/disabled/auto
    REASONING_EFFORT = "medium"  # minimal/low/medium/high

    def __init__(self):
        """初始化配置"""
        self._load_from_env()

    def _load_from_env(self):
        """从环境变量加载配置"""
        self.DASHSCOPE_API_KEY = os.environ.get('VOLC_API_KEY', self.DASHSCOPE_API_KEY)
        self.BASE_URL = os.environ.get('VOLC_API_URL', self.BASE_URL)
        self.MODEL_NAME = os.environ.get('VOLC_MODEL_NAME', self.MODEL_NAME)

    def save_to_env(self):
        """保存配置到环境变量"""
        os.environ['VOLC_API_KEY'] = self.DASHSCOPE_API_KEY
        os.environ['VOLC_API_URL'] = self.BASE_URL
        os.environ['VOLC_MODEL_NAME'] = self.MODEL_NAME

    def get_headers(self) -> Dict[str, str]:
        """获取请求头"""
        return {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.DASHSCOPE_API_KEY}"
        }

    def get_request_params(self) -> Dict[str, Any]:
        """获取请求参数模板"""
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
        """验证配置有效性"""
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

    def get_config_dict(self) -> Dict[str, Any]:
        """获取配置字典"""
        return {
            "DASHSCOPE_API_KEY": self.DASHSCOPE_API_KEY,
            "BASE_URL": self.BASE_URL,
            "MODEL_NAME": self.MODEL_NAME,
            "MAX_TOKENS": self.MAX_TOKENS,
            "TEMPERATURE": self.TEMPERATURE,
            "TOP_P": self.TOP_P,
            "MAX_WORKERS": self.MAX_WORKERS,
            "API_RETRY_TIMES": self.API_RETRY_TIMES,
            "API_RETRY_DELAY": self.API_RETRY_DELAY,
            "THINKING_TYPE": self.THINKING_TYPE,
            "REASONING_EFFORT": self.REASONING_EFFORT
        }

    def set_config(self, config_dict: Dict[str, Any]):
        """通过字典设置配置"""
        for key, value in config_dict.items():
            if hasattr(self, key):
                setattr(self, key, value)

# 全局配置实例
volc_config = VolcEngineConfig()

if __name__ == "__main__":
    # 测试配置
    print("=== 火山引擎配置测试 ===")
    print(f"API密钥: {'已设置' if volc_config.DASHSCOPE_API_KEY else '未设置'}")
    print(f"API地址: {volc_config.BASE_URL}")
    print(f"模型名称: {volc_config.MODEL_NAME}")
    print(f"配置有效: {volc_config.validate_config()}")

    # 测试获取请求头
    print("\n=== 请求头示例 ===")
    headers = volc_config.get_headers()
    print(f"Content-Type: {headers['Content-Type']}")
    print(f"Authorization: {headers['Authorization'][:20]}...")

    # 测试获取请求参数
    print("\n=== 请求参数示例 ===")
    params = volc_config.get_request_params()
    for key, value in params.items():
        print(f"{key}: {value}")
