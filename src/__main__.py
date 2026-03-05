import sys
import logging
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.ui.gui.main_window import MainWindow
from src.core.questionnaire_processor import QuestionnaireProcessor

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def main():
    """主程序入口"""
    logger.info("启动 EasyPsych")

    try:
        if len(sys.argv) > 1 and sys.argv[1] == 'cli':
            # CLI模式
            logger.info("CLI模式启动")
            from src.ui.cli.cli_interface import CLIInterface
            CLIInterface.run()
        else:
            # GUI模式
            logger.info("GUI模式启动")
            MainWindow.run()

    except Exception as e:
        logger.error(f"启动失败: {str(e)}")
        print(f"启动失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()