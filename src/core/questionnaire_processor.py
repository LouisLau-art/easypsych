import logging
from typing import List, Dict, Any
from src.parser.population_parser import PopulationParser
from src.generator.subject_generator import SubjectGenerator
from src.engine.batch_filling_engine import BatchFillingEngine
from llm_model_pool import pooled_generator

logger = logging.getLogger(__name__)

class QuestionnaireProcessor:
    """问卷处理核心逻辑"""

    def __init__(self):
        self.parser = PopulationParser()
        self.generator = SubjectGenerator()
        self.filling_engine = BatchFillingEngine(pooled_generator.llm_client)

    def process_questionnaire(self, questionnaire_path: str,
                           population_description: str,
                           output_path: str,
                           progress_callback=None) -> Dict[str, Any]:
        """处理问卷流程"""
        try:
            # 解析人群描述
            if progress_callback:
                progress_callback(10, "解析人群描述")
            population_params = self.parser.parse(population_description)

            # 加载问卷
            if progress_callback:
                progress_callback(20, "加载问卷")
            questions = self._load_questionnaire(questionnaire_path)

            # 生成被试
            if progress_callback:
                progress_callback(30, "生成被试数据")
            subjects = self.generator.generate(population_params)

            # 批量填写问卷
            if progress_callback:
                progress_callback(40, "批量填写问卷")
            results = self.filling_engine.fill_questionnaire(subjects, questions)

            # 导出结果
            if progress_callback:
                progress_callback(90, "导出结果")
            export_path = self._export_results(results, output_path)

            # 完成
            if progress_callback:
                progress_callback(100, "处理完成")

            return {
                "success": True,
                "results_path": export_path,
                "statistics": self.filling_engine.get_statistics(),
                "subject_count": len(subjects),
                "question_count": len(questions)
            }

        except Exception as e:
            logger.error(f"处理失败: {e}")
            if progress_callback:
                progress_callback(0, f"处理失败: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    def _load_questionnaire(self, path: str) -> List[Dict[str, Any]]:
        """加载问卷（待实现）"""
        return [
            {
                "id": 1,
                "content": "你对当前工作的满意度如何？",
                "options": ["非常满意", "满意", "一般", "不满意", "非常不满意"]
            },
            {
                "id": 2,
                "content": "你平均每周工作多少小时？",
                "options": ["35小时以下", "35-40小时", "41-50小时", "50小时以上"]
            }
        ]

    def _export_results(self, results: List[Dict[str, Any]],
                       output_path: str) -> str:
        """导出结果（待实现）"""
        logger.info(f"导出结果到: {output_path}")
        return output_path