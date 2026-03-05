import time
import logging
from typing import List, Dict, Any, Optional, Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
from llm_model_pool import PooledLLMClient

logger = logging.getLogger(__name__)

class BatchFillingEngine:
    """批量问卷填写引擎"""

    def __init__(self, llm_client: PooledLLMClient):
        self.llm_client = llm_client
        self.results = []
        self.errors = []

    def fill_questionnaire(self, subjects: List[Dict[str, Any]],
                        questions: List[Dict[str, Any]],
                        progress_callback: Optional[Callable] = None) -> List[Dict[str, Any]]:
        total = len(subjects)
        completed = 0

        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = {
                executor.submit(
                    self._fill_single_questionnaire,
                    subject, questions
                ): subject
                for subject in subjects
            }

            for future in as_completed(futures):
                subject = futures[future]
                try:
                    result = future.result()
                    self.results.append({
                        'subject': subject,
                        'answers': result
                    })
                    completed += 1

                    if progress_callback:
                        progress_callback(completed, total, subject)

                except Exception as e:
                    logger.error(f"填写失败: {e}")
                    self.errors.append({
                        'subject': subject,
                        'error': str(e)
                    })

        return self.results

    def _fill_single_questionnaire(self, subject: Dict[str, Any],
                                   questions: List[Dict[str, Any]]) -> Dict[str, Any]:
        system_prompt = self._build_system_prompt(subject)
        question_prompt = self._build_question_prompt(questions)

        messages = [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': question_prompt}
        ]

        result = self.llm_client.chat_completion(messages)

        return {
            'content': result['content'],
            'model_used': result.get('model_used'),
            'tokens_used': result.get('usage', {}).get('total_tokens', 0)
        }

    def _build_system_prompt(self, subject: Dict[str, Any]) -> str:
        prompt = """你是一位心理学研究被试，需要根据以下背景信息回答问卷。

请按照以下要求回答问卷：
1. 根据你的身份背景真实回答
2. 不要使用专业术语，使用口语化表达
3. 回答要符合你的年龄和职业特点
4. 直接回答选项或简短描述，不需要解释
5. 保持回答的一致性
6. 对于选择题，直接选择选项字母（A/B/C/D/E）
7. 对于开放式问题，用1-2句话回答

你的背景信息：
"""

        for key, value in subject.items():
            prompt += f"\n- {key}：{value}"

        return prompt

    def _build_question_prompt(self, questions: List[Dict[str, Any]]) -> str:
        prompt = "\n问卷题目：\n"

        for i, question in enumerate(questions, 1):
            prompt += f"\n{i}. {question['content']}"

            if question.get('options'):
                prompt += "\n选项："
                for opt_key, opt_value in question['options'].items():
                    prompt += f"\n  {opt_key}. {opt_value}"

        return prompt

    def get_statistics(self) -> Dict[str, Any]:
        return {
            'total_subjects': len(self.results),
            'success_count': len(self.results),
            'error_count': len(self.errors),
            'average_tokens': sum(
                r['answers'].get('tokens_used', 0)
                for r in self.results
            ) / max(len(self.results), 1)
        }