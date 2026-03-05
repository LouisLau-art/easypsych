import argparse
import logging
from src.core.questionnaire_processor import QuestionnaireProcessor

logger = logging.getLogger(__name__)

class CLIInterface:
    """命令行接口"""

    @staticmethod
    def run():
        """运行命令行接口"""
        parser = argparse.ArgumentParser(
            description="EasyPsych - 心理学问卷模拟系统"
        )

        parser.add_argument("-q", "--questionnaire",
                         help="问卷文件路径", required=True)
        parser.add_argument("-d", "--description",
                         help="人群描述", required=True)
        parser.add_argument("-o", "--output",
                         help="输出路径", default="results.xlsx")

        args = parser.parse_args()

        logger.info("开始处理")
        processor = QuestionnaireProcessor()

        def progress_callback(progress, message):
            logger.info(f"进度: {progress}% - {message}")

        result = processor.process_questionnaire(
            args.questionnaire,
            args.description,
            args.output,
            progress_callback
        )

        if result['success']:
            logger.info("处理完成")
            logger.info(f"结果文件: {result['results_path']}")
            logger.info(f"统计信息: {result['statistics']}")
        else:
            logger.error(f"处理失败: {result['error']}")