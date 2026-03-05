#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EasyPsych - LLM模型池实现
支持多模型轮询、负载均衡、故障恢复
"""

import random
import time
import logging
import threading
from typing import Dict, List, Any, Optional, Tuple, Callable
from concurrent.futures import ThreadPoolExecutor

from llm_volcengine import VolcEngineLLM

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ModelInfo:
    """模型信息类"""

    def __init__(self, model_name: str,
                api_key: Optional[str] = None,
                base_url: Optional[str] = None,
                rpm: int = 30000,
                weight: float = 1.0,
                max_concurrent: int = 10):
        self.model_name = model_name
        self.api_key = api_key
        self.base_url = base_url
        self.rpm = rpm
        self.weight = weight
        self.max_concurrent = max_concurrent
        self.current_concurrent = 0
        self.error_count = 0
        self.last_error_time = 0
        self.healthy = True
        self.disabled_until = 0
        self.success_count = 0
        self.total_count = 0

    def mark_success(self):
        """标记成功请求"""
        self.success_count += 1
        self.total_count += 1
        self.error_count = 0
        self.healthy = True
        self.current_concurrent = max(0, self.current_concurrent - 1)

    def mark_error(self, error: Exception):
        """标记错误请求"""
        self.error_count += 1
        self.total_count += 1
        self.last_error_time = time.time()
        self.current_concurrent = max(0, self.current_concurrent - 1)

        # 检查是否是额度用完错误
        error_str = str(error)
        if "SetLimitExceeded" in error_str or "TooManyRequests" in error_str or "429" in error_str:
            self.healthy = False
            self.disabled_until = time.time() + 3600  # 额度用完，禁用1小时
            logger.warning(f"模型 {self.model_name} 额度已用完，将在1小时后自动恢复")
        else:
            # 其他错误：错误率超过30%则标记为不健康
            error_rate = self.error_count / max(self.total_count, 1)
            if error_rate > 0.3:
                self.healthy = False
                self.disabled_until = time.time() + 60  # 禁用60秒
                logger.warning(f"模型 {self.model_name} 错误率过高 ({error_rate:.1%})，将在60秒内自动恢复")

    def can_acquire(self) -> bool:
        """检查是否可以获取此模型"""
        if time.time() < self.disabled_until:
            return False

        if not self.healthy:
            # 每10次请求允许一次尝试恢复
            return random.randint(1, 10) == 1

        return self.current_concurrent < self.max_concurrent

    def acquire(self):
        """获取模型使用名额"""
        if self.can_acquire():
            self.current_concurrent += 1
            return True
        return False

    @property
    def success_rate(self) -> float:
        """获取成功率"""
        if self.total_count == 0:
            return 1.0
        return self.success_count / self.total_count

class ModelPool:
    """LLM模型池"""

    DEFAULT_MODELS = [
        # 30,000 RPM
        {"model_name": "doubao-seed-1-8-251228", "rpm": 30000, "weight": 30000, "max_concurrent": 30},
        {"model_name": "doubao-seed-1-6-251015", "rpm": 30000, "weight": 30000, "max_concurrent": 30},
        {"model_name": "doubao-seed-code-preview-251028", "rpm": 30000, "weight": 30000, "max_concurrent": 30},
        {"model_name": "deepseek-v3-1-terminus", "rpm": 30000, "weight": 30000, "max_concurrent": 30},
        {"model_name": "deepseek-r1-250528", "rpm": 30000, "weight": 30000, "max_concurrent": 30},
        # 15,000 RPM
        {"model_name": "glm-4-7-251222", "rpm": 15000, "weight": 15000, "max_concurrent": 15},
        {"model_name": "deepseek-v3-2-251201", "rpm": 15000, "weight": 15000, "max_concurrent": 15},
        # 5,000 RPM
        {"model_name": "kimi-k2-thinking-251104", "rpm": 5000, "weight": 5000, "max_concurrent": 5},
    ]

    def __init__(self,
                model_list: Optional[List[Dict[str, Any]]] = None,
                load_balancing: str = "weighted_round_robin",
                max_concurrent: int = 100,
                auto_recover: bool = True):
        """初始化模型池"""
        self.models: Dict[str, ModelInfo] = {}
        self.load_balancing = load_balancing
        self.max_concurrent = max_concurrent
        self.auto_recover = auto_recover
        self.round_robin_index = 0
        self.lock = threading.RLock()

        # 初始化模型
        self._init_models(model_list or self.DEFAULT_MODELS)

        # 启动健康检查线程
        if self.auto_recover:
            self._start_health_check()

    def _init_models(self, model_list: List[Any]):
        """初始化模型"""
        for item in model_list:
            if isinstance(item, str):
                # 模型名称字符串
                model_info = ModelInfo(item, rpm=30000, weight=30000, max_concurrent=30)
                self.models[item] = model_info
            elif isinstance(item, dict):
                # 详细模型配置
                model_name = item.get('model_name')
                if not model_name:
                    logger.warning(f"无效的模型配置: {item}")
                    continue

                model_info = ModelInfo(
                    model_name=model_name,
                    api_key=item.get('api_key'),
                    base_url=item.get('base_url'),
                    rpm=item.get('rpm', 30000),
                    weight=item.get('weight', 1.0),
                    max_concurrent=item.get('max_concurrent', 10)
                )
                self.models[model_name] = model_info

    def _start_health_check(self):
        """启动健康检查线程"""
        def health_check_loop():
            """健康检查循环"""
            while True:
                time.sleep(30)  # 每30秒检查一次
                self._perform_health_check()

        thread = threading.Thread(target=health_check_loop, daemon=True)
        thread.start()
        logger.info("模型健康检查线程已启动")

    def _perform_health_check(self):
        """执行健康检查"""
        with self.lock:
            current_time = time.time()
            for model_name, model_info in self.models.items():
                if not model_info.healthy and current_time > model_info.disabled_until:
                    logger.info(f"尝试恢复模型 {model_name}")
                    model_info.healthy = True
                    model_info.error_count = 0
                    model_info.disabled_until = 0

    def _select_model_weighted(self) -> Optional[ModelInfo]:
        """基于权重的模型选择"""
        with self.lock:
            # 过滤可用模型
            available_models = [
                model for model in self.models.values()
                if model.can_acquire()
            ]

            if not available_models:
                logger.error("没有可用的模型，将尝试强制使用一个模型")
                available_models = list(self.models.values())
                if not available_models:
                    return None

            # 计算总权重
            total_weight = sum(model.weight * model.success_rate for model in available_models)

            if total_weight == 0:
                return random.choice(available_models)

            # 按权重随机选择
            random_val = random.uniform(0, total_weight)
            current_sum = 0

            for model in available_models:
                current_sum += model.weight * model.success_rate
                if current_sum >= random_val:
                    return model

            return available_models[0]

    def _select_model_round_robin(self) -> Optional[ModelInfo]:
        """轮询模型选择"""
        with self.lock:
            model_list = list(self.models.values())
            if not model_list:
                return None

            # 查找下一个可用模型
            for i in range(len(model_list)):
                index = (self.round_robin_index + i) % len(model_list)
                model = model_list[index]
                if model.can_acquire():
                    self.round_robin_index = (index + 1) % len(model_list)
                    return model

            # 没有可用模型时返回第一个
            logger.error("没有可用的模型，将尝试强制使用第一个模型")
            return model_list[0]

    def _select_model_least_used(self) -> Optional[ModelInfo]:
        """最少使用模型选择"""
        with self.lock:
            available_models = [
                model for model in self.models.values()
                if model.can_acquire()
            ]

            if not available_models:
                logger.error("没有可用的模型，将尝试强制使用一个模型")
                available_models = list(self.models.values())
                if not available_models:
                    return None

            # 选择并发数最少的模型
            return min(available_models, key=lambda x: x.current_concurrent)

    def select_model(self) -> Tuple[Optional[str], Optional[ModelInfo]]:
        """选择一个模型"""
        with self.lock:
            try:
                if self.load_balancing == "weighted_round_robin":
                    model_info = self._select_model_weighted()
                elif self.load_balancing == "round_robin":
                    model_info = self._select_model_round_robin()
                elif self.load_balancing == "least_used":
                    model_info = self._select_model_least_used()
                else:
                    model_info = self._select_model_weighted()

                if model_info and model_info.acquire():
                    return model_info.model_name, model_info
                else:
                    logger.error("无法获取模型名额")
                    return None, None

            except Exception as e:
                logger.error(f"选择模型时出错: {e}")
                return None, None

    def mark_success(self, model_name: str):
        """标记模型请求成功"""
        with self.lock:
            if model_name in self.models:
                self.models[model_name].mark_success()

    def mark_error(self, model_name: str, error: Exception):
        """标记模型请求错误"""
        with self.lock:
            if model_name in self.models:
                self.models[model_name].mark_error(error)

    def get_model_stats(self) -> Dict[str, Any]:
        """获取模型统计信息"""
        with self.lock:
            stats = {}
            for model_name, model_info in self.models.items():
                stats[model_name] = {
                    "rpm": model_info.rpm,
                    "weight": model_info.weight,
                    "healthy": model_info.healthy,
                    "error_count": model_info.error_count,
                    "success_count": model_info.success_count,
                    "total_count": model_info.total_count,
                    "success_rate": model_info.success_rate,
                    "current_concurrent": model_info.current_concurrent,
                    "max_concurrent": model_info.max_concurrent
                }
            return stats

class PooledLLMClient:
    """带模型池的LLM客户端"""

    def __init__(self, model_pool: ModelPool):
        """初始化客户端"""
        self.model_pool = model_pool
        self.llm_clients: Dict[str, VolcEngineLLM] = {}
        self.client_lock = threading.RLock()

    def _get_llm_client(self, model_name: str, model_info: ModelInfo = None) -> VolcEngineLLM:
        """获取或创建LLM客户端"""
        with self.client_lock:
            if model_name not in self.llm_clients:
                # 创建新的客户端实例
                from config_volcengine import VolcEngineConfig

                config = VolcEngineConfig()
                if model_info:
                    config.MODEL_NAME = model_name
                    if model_info.api_key:
                        config.DASHSCOPE_API_KEY = model_info.api_key
                    if model_info.base_url:
                        config.BASE_URL = model_info.base_url
                else:
                    config.MODEL_NAME = model_name

                self.llm_clients[model_name] = VolcEngineLLM(config)

            return self.llm_clients[model_name]

    def chat_completion(self, messages: List[Dict[str, Any]],
                       stream: bool = False,
                       response_format: Optional[Dict[str, str]] = None,
                       max_retries: int = 3) -> Dict[str, Any]:
        """使用模型池调用聊天完成API"""
        last_error = None

        for attempt in range(max_retries):
            # 选择模型
            model_name, model_info = self.model_pool.select_model()

            if not model_name:
                raise ValueError("无法选择合适的模型")

            try:
                # 获取客户端
                llm_client = self._get_llm_client(model_name, model_info)

                # 调用API
                result = llm_client.chat_completion(messages, stream, response_format)

                # 标记成功
                self.model_pool.mark_success(model_name)

                # 添加模型信息到结果
                result['model_used'] = model_name
                result['attempt_number'] = attempt + 1

                return result

            except Exception as e:
                last_error = e
                logger.error(f"调用模型 {model_name} 失败 (尝试 {attempt+1}/{max_retries}): {e}")

                # 标记错误
                self.model_pool.mark_error(model_name, e)

                # 如果是最后一次尝试，抛出异常
                if attempt == max_retries - 1:
                    logger.error(f"所有模型尝试都失败了: {e}")
                    raise

                # 等待一下再重试
                time.sleep(0.5 * (2 ** attempt))

        raise last_error or Exception("未知错误")

class QuestionnairePoolGenerator:
    """带模型池的问卷生成器"""

    def __init__(self, model_pool: Optional[ModelPool] = None):
        """初始化生成器"""
        self.model_pool = model_pool or ModelPool()
        self.llm_client = PooledLLMClient(self.model_pool)

    def _build_system_prompt(self, subject_info: Dict[str, Any] = None) -> str:
        """构建系统提示词"""
        base_prompt = """
你是一位心理学研究被试，需要根据以下背景信息回答问卷：

请按照以下要求回答问卷：
1. 根据你的身份背景真实回答
2. 不要使用专业术语，使用口语化表达
3. 回答要符合你的年龄和职业特点
4. 直接回答选项或简短描述，不需要解释
5. 保持回答的一致性
"""

        # 添加被试信息
        if subject_info:
            subject_details = "\n被试背景信息："
            for key, value in subject_info.items():
                subject_details += f"\n- {key}：{value}"
            base_prompt += subject_details

        return base_prompt

    def _build_question_prompt(self, questions: List[Dict[str, Any]]) -> str:
        """构建问题提示词"""
        prompt = "\n问卷题目：\n"
        for i, question in enumerate(questions, 1):
            prompt += f"{i}. {question['content']}"
            if question.get('options'):
                options = "\n" + "\n".join([f"  {k}. {v}" for k, v in question['options'].items()])
                prompt += options
            prompt += "\n"

        return prompt

    def generate_answers(self, questions: List[Dict[str, Any]],
                       subject_info: Optional[Dict[str, Any]] = None,
                       stream: bool = False) -> Dict[str, Any]:
        """生成问卷回答"""
        # 构建系统提示
        system_prompt = self._build_system_prompt(subject_info)

        # 构建问题提示
        question_prompt = self._build_question_prompt(questions)

        # 准备消息
        messages = [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': question_prompt}
        ]

        # 使用模型池生成回答
        return self.llm_client.chat_completion(messages, stream)

# 全局模型池实例
model_pool = ModelPool()
pooled_generator = QuestionnairePoolGenerator(model_pool)

if __name__ == "__main__":
    # 测试模型池
    print("=== 测试模型池 ===")

    # 创建模型池
    pool = ModelPool()

    print("\n1. 模型列表:")
    for model_name in pool.models:
        print(f"  - {model_name}")

    print("\n2. 测试模型选择:")
    model_stats = pool.get_model_stats()
    for i in range(5):
        model_name, model_info = pool.select_model()
        if model_name:
            print(f"  {i+1}. 选择了模型 {model_name} (健康: {model_info.healthy})")

    print("\n3. 模型统计:")
    stats = pool.get_model_stats()
    for model_name, stat in stats.items():
        print(f"  {model_name}:")
        print(f"    健康状态: {'✅' if stat['healthy'] else '❌'}")
        print(f"    成功请求: {stat['success_count']}")
        print(f"    总请求数: {stat['total_count']}")

    # 测试PooledLLMClient
    print("\n=== 测试PooledLLMClient ===")
    try:
        client = PooledLLMClient(pool)

        messages = [
            {'role': 'user', 'content': '你好，我想了解一下你的能力'}
        ]

        result = client.chat_completion(messages)
        print(f"✅ 模型响应: {result['content']}")
        print(f"📊 使用模型: {result['model_used']}")
        print(f"🔄 尝试次数: {result['attempt_number']}")

    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")

    # 测试问卷生成
    print("\n=== 测试问卷生成 ===")
    try:
        generator = QuestionnairePoolGenerator(pool)

        test_questions = [
            {
                'content': '你对当前工作的满意度如何？',
                'options': {
                    'A': '非常满意',
                    'B': '满意',
                    'C': '一般',
                    'D': '不满意',
                    'E': '非常不满意'
                }
            }
        ]

        test_subject = {
            '性别': '男',
            '年龄': 35,
            '教育程度': '本科',
            '职业': '软件工程师'
        }

        result = generator.generate_answers(test_questions, test_subject)
        print(f"✅ 回答内容: {result['content']}")
        print(f"📊 使用模型: {result['model_used']}")

    except Exception as e:
        print(f"❌ 问卷生成测试失败: {str(e)}")
