#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
EasyPsych - 火山引擎LLM接口
本文件包含与火山引擎方舟API交互的实现
"""

import requests
import json
import time
import logging
from typing import Dict, List, Any, Optional, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from config_volcengine import volc_config

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VolcEngineLLM:
    """火山引擎方舟API客户端"""

    def __init__(self, config=None):
        """初始化客户端"""
        self.config = config or volc_config
        self.session = requests.Session()
        self.session.headers.update(self.config.get_headers())

    def _get_chat_completion_url(self) -> str:
        """兼容 base URL 两种写法：
        1) https://.../api/v3
        2) https://.../api/v3/chat/completions
        """
        base = self.config.BASE_URL.rstrip('/')
        if base.endswith('/chat/completions'):
            return base
        return f"{base}/chat/completions"

    def _prepare_request(self, messages: List[Dict[str, Any]],
                       stream: bool = False,
                       response_format: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """准备请求参数"""
        params = self.config.get_request_params()

        # 添加消息
        params['messages'] = messages

        # 添加流式响应设置
        if stream:
            params['stream'] = True
            params['stream_options'] = {
                'include_usage': False,
                'chunk_include_usage': False
            }

        # 添加响应格式
        if response_format:
            params['response_format'] = response_format

        return params

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((requests.exceptions.RequestException, json.JSONDecodeError)),
        reraise=True
    )
    def chat_completion(self, messages: List[Dict[str, Any]],
                       stream: bool = False,
                       response_format: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """调用聊天完成API"""
        try:
            request_data = self._prepare_request(messages, stream, response_format)

            logger.info(f"调用火山引擎API: {self.config.MODEL_NAME}")
            logger.debug(f"请求参数: {json.dumps(request_data, indent=2)}")

            response = self.session.post(
                self._get_chat_completion_url(),
                json=request_data,
                timeout=60
            )

            response.raise_for_status()

            if stream:
                return self._handle_stream_response(response)
            else:
                return self._handle_non_stream_response(response)

        except requests.exceptions.RequestException as e:
            logger.error(f"API调用失败: {str(e)}")
            if hasattr(e, 'response') and e.response is not None:
                logger.error(f"响应内容: {e.response.text}")
            raise
        except Exception as e:
            logger.error(f"未知错误: {str(e)}")
            raise

    def _handle_non_stream_response(self, response: requests.Response) -> Dict[str, Any]:
        """处理非流式响应"""
        try:
            result = response.json()

            logger.debug(f"API响应: {json.dumps(result, indent=2)}")

            # 验证响应结构
            if 'choices' not in result or not result['choices']:
                raise ValueError(f"无效的API响应: {result}")

            # 提取第一个结果
            choice = result['choices'][0]

            return {
                'role': choice['message']['role'],
                'content': choice['message']['content'],
                'reasoning_content': choice['message'].get('reasoning_content'),
                'finish_reason': choice['finish_reason'],
                'model': result.get('model'),
                'usage': result.get('usage'),
                'id': result.get('id')
            }

        except json.JSONDecodeError as e:
            logger.error(f"JSON解析错误: {str(e)}")
            logger.error(f"响应内容: {response.text}")
            raise ValueError(f"API响应不是有效的JSON: {response.text}")

    def _handle_stream_response(self, response: requests.Response) -> Dict[str, Any]:
        """处理流式响应"""
        full_content = ""
        full_reasoning = ""

        try:
            for line in response.iter_lines():
                if line:
                    line = line.decode('utf-8')
                    if line.startswith('data: '):
                        data_line = line[6:].strip()
                        if data_line == '[DONE]':
                            break

                        try:
                            chunk = json.loads(data_line)
                            if 'choices' in chunk and chunk['choices']:
                                choice = chunk['choices'][0]
                                if 'delta' in choice:
                                    delta = choice['delta']
                                    if 'content' in delta:
                                        full_content += delta['content']
                                    if 'reasoning_content' in delta:
                                        full_reasoning += delta['reasoning_content']

                        except json.JSONDecodeError as e:
                            logger.warning(f"流式响应解析错误: {str(e)}")
                            logger.warning(f"错误行: {data_line}")

            return {
                'role': 'assistant',
                'content': full_content,
                'reasoning_content': full_reasoning,
                'finish_reason': 'stop',
                'model': None,
                'usage': None,
                'id': None
            }

        except Exception as e:
            logger.error(f"流式响应处理错误: {str(e)}")
            raise

    def generate_response(self, prompt: str,
                        system_prompt: Optional[str] = None,
                        stream: bool = False,
                        response_format: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """生成响应"""
        messages = []

        # 添加系统提示
        if system_prompt:
            messages.append({
                'role': 'system',
                'content': system_prompt
            })

        # 添加用户提示
        messages.append({
            'role': 'user',
            'content': prompt
        })

        return self.chat_completion(messages, stream, response_format)

    def batch_generate(self, prompts: List[str],
                     system_prompt: Optional[str] = None,
                     max_workers: Optional[int] = None) -> List[Tuple[Optional[Dict[str, Any]], Optional[Exception]]]:
        """批量生成响应"""
        results = []
        max_workers = max_workers or self.config.MAX_WORKERS

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # 提交所有任务
            futures = {
                executor.submit(self.generate_response, prompt, system_prompt): prompt
                for prompt in prompts
            }

            # 处理结果
            for future in as_completed(futures):
                prompt = futures[future]
                try:
                    result = future.result()
                    results.append((result, None))
                except Exception as e:
                    logger.error(f"批量生成失败: {str(e)}")
                    results.append((None, e))

        return results

    def validate_api_key(self) -> Tuple[bool, Optional[str]]:
        """验证API密钥有效性"""
        try:
            test_message = {
                'role': 'user',
                'content': '请说一句话验证API连接'
            }

            result = self.chat_completion([test_message])
            return True, result.get('content') if result else "验证成功"

        except Exception as e:
            logger.error(f"API密钥验证失败: {str(e)}")
            return False, str(e)

    def get_model_info(self, model_name: Optional[str] = None) -> Dict[str, Any]:
        """获取模型信息"""
        # 火山引擎API不直接提供模型信息查询
        # 这里可以返回配置中的模型信息
        return {
            'model_name': model_name or self.config.MODEL_NAME,
            'max_tokens': self.config.MAX_TOKENS,
            'temperature': self.config.TEMPERATURE,
            'top_p': self.config.TOP_P
        }

class QuestionnaireGenerator:
    """问卷回答生成器"""

    def __init__(self, llm_client=None):
        """初始化生成器"""
        self.llm = llm_client or VolcEngineLLM()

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

        # 生成回答
        return self.llm.generate_response(
            question_prompt,
            system_prompt=system_prompt,
            stream=stream
        )

    def batch_generate_answers(self, questions: List[Dict[str, Any]],
                             subject_list: List[Dict[str, Any]]) -> List[Tuple[Dict[str, Any], Optional[Exception]]]:
        """批量生成问卷回答"""
        # 为每个被试生成问题提示
        prompts = []
        for subject in subject_list:
            system_prompt = self._build_system_prompt(subject)
            question_prompt = self._build_question_prompt(questions)
            full_prompt = system_prompt + question_prompt
            prompts.append(full_prompt)

        # 使用批量生成
        results = self.llm.batch_generate(prompts)

        return results

# 全局实例
volc_llm = VolcEngineLLM()
questionnaire_generator = QuestionnaireGenerator()

if __name__ == "__main__":
    # 测试客户端
    print("=== 测试火山引擎LLM客户端 ===")

    # 初始化客户端
    llm = VolcEngineLLM()

    # 验证API密钥
    print("\n1. 验证API密钥...")
    success, message = llm.validate_api_key()
    if success:
        print(f"✅ API密钥验证成功: {message}")
    else:
        print(f"❌ API密钥验证失败: {message}")

    # 测试简单对话
    print("\n2. 测试简单对话...")
    messages = [
        {'role': 'user', 'content': '你好，我想了解一下你的能力'}
    ]

    try:
        result = llm.chat_completion(messages)
        print(f"✅ 模型响应: {result['content']}")
        print(f"📊 token用量: {result['usage']}")
    except Exception as e:
        print(f"❌ 对话测试失败: {str(e)}")

    # 测试问卷生成
    print("\n3. 测试问卷回答生成...")
    generator = QuestionnaireGenerator()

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
        },
        {
            'content': '你平均每周工作多少小时？',
            'options': {
                'A': '35小时以下',
                'B': '35-40小时',
                'C': '41-50小时',
                'D': '50小时以上'
            }
        }
    ]

    test_subject = {
        '性别': '男',
        '年龄': 35,
        '教育程度': '本科',
        '职业': '软件工程师',
        '工作年限': '8年'
    }

    try:
        answer = generator.generate_answers(test_questions, test_subject)
        print(f"✅ 生成的答案: {answer['content']}")
    except Exception as e:
        print(f"❌ 问卷生成失败: {str(e)}")
