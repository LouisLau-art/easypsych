# 项目架构优化计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 重构项目架构，从无结构的单体应用转变为清晰的分层架构，提高代码可维护性、可测试性和可扩展性。

**Architecture:** 采用经典的分层架构（Layered Architecture），包含：
- 表示层（Presentation Layer）- GUI和CLI界面
- 业务逻辑层（Business Logic Layer）- 核心处理逻辑
- 数据访问层（Data Access Layer）- 数据处理和存储
- 外部服务层（External Services Layer）- API集成和配置

**Tech Stack:** Python, Tkinter, 火山引擎API, Pandas, OpenPyXL

---

## 任务列表

### 阶段1：架构设计与准备（Task 1-3）

#### Task 1: 创建项目架构目录结构

**Files:**
- Create: `src/ui/` - 界面层
- Create: `src/core/` - 核心业务逻辑层
- Create: `src/data/` - 数据访问层
- Create: `src/external/` - 外部服务层
- Create: `tests/` - 测试目录
- Create: `docs/` - 文档目录

**Step 1: 创建目录结构**

```bash
mkdir -p src/ui/gui src/ui/cli src/ui/views
mkdir -p src/core/parser src/core/generator src/core/engine src/core/exporter
mkdir -p src/data/models src/data/repositories src/data/storage
mkdir -p src/external/api src/external/llm src/external/config
mkdir -p tests/unit tests/integration tests/e2e
mkdir -p docs/architecture docs/api docs/examples
```

**Step 2: 创建包配置文件**

```python
# src/__init__.py
"""EasyPsych - 心理学问卷模拟系统"""

__version__ = "1.0.0"
```

**Step 3: 提交**

```bash
git add src/ tests/ docs/
git commit -m "refactor: 创建架构目录结构"
```

---

#### Task 2: 重构 EasyPsych_source_code.py 为模块

**Files:**
- Modify: `EasyPsych_source_code.py` - 拆分为多个模块
- Create: `src/ui/gui/main_window.py` - 主窗口组件
- Create: `src/ui/gui/population_frame.py` - 人群描述输入组件
- Create: `src/core/questionnaire_processor.py` - 问卷处理核心逻辑
- Create: `src/external/volcengine_api.py` - 火山引擎API接口

**Step 1: 提取GUI组件**

```python
# src/ui/gui/population_frame.py
import tkinter as tk
from tkinter import ttk, scrolledtext
from src.core.population_parser import PopulationParser
from src.core.subject_generator import SubjectGenerator

class PopulationInputFrame(ttk.LabelFrame):
    """人群描述输入框架"""

    def __init__(self, parent, on_generate_callback=None):
        super().__init__(parent, text="人群描述设置")
        self.parent = parent
        self.on_generate_callback = on_generate_callback
        self.parser = PopulationParser()
        self.generator = SubjectGenerator()

        self._create_widgets()

    def _create_widgets(self):
        # 描述输入框
        label = ttk.Label(self, text="请用自然语言描述您需要的人群：")
        label.pack(anchor=tk.W, padx=5, pady=5)

        self.description_text = scrolledtext.ScrolledText(
            self, height=8, wrap=tk.WORD
        )
        self.description_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 示例提示
        example_label = ttk.Label(
            self,
            text="示例：我需要100个公务员，年龄30-45岁，男女各半",
            foreground="gray"
        )
        example_label.pack(anchor=tk.W, padx=5, pady=2)

        # 模板按钮
        button_frame = ttk.Frame(self)
        button_frame.pack(fill=tk.X, padx=5, pady=5)

        self.civil_servant_btn = ttk.Button(
            button_frame, text="公务员模板",
            command=self._apply_civil_servant_template
        )
        self.civil_servant_btn.pack(side=tk.LEFT, padx=2)

        self.teacher_btn = ttk.Button(
            button_frame, text="教师模板",
            command=self._apply_teacher_template
        )
        self.teacher_btn.pack(side=tk.LEFT, padx=2)

        self.employee_btn = ttk.Button(
            button_frame, text="企业员工模板",
            command=self._apply_employee_template
        )
        self.employee_btn.pack(side=tk.LEFT, padx=2)

        self.student_btn = ttk.Button(
            button_frame, text="大学生模板",
            command=self._apply_student_template
        )
        self.student_btn.pack(side=tk.LEFT, padx=2)

        # 预览按钮
        preview_btn = ttk.Button(
            self, text="预览被试特征", command=self._preview_subjects
        )
        preview_btn.pack(anchor=tk.W, padx=5, pady=5)

    def _apply_civil_servant_template(self):
        template = """我需要100个公务员，具体要求：
- 年龄范围：30-45岁
- 性别比例：男女各半
- 教育程度：本科及以上
- 工作年限：3-15年
- 职务级别：科级及以下"""
        self.description_text.delete(1.0, tk.END)
        self.description_text.insert(tk.END, template)

    def _get_description(self):
        return self.description_text.get(1.0, tk.END).strip()

    def validate(self):
        description = self._get_description()
        if not description:
            return False, "请输入人群描述"
        if len(description) < 10:
            return False, "描述过于简短，请提供更多细节"
        return True, None

    def parse_description(self):
        description = self._get_description()
        is_valid, error = self.validate()
        if not is_valid:
            return None, error
        return self.parser.parse(description), None
```

**Step 2: 提取核心处理逻辑**

```python
# src/core/questionnaire_processor.py
import logging
from typing import List, Dict, Any
from src.core.population_parser import PopulationParser
from src.core.subject_generator import SubjectGenerator
from src.core.batch_filling_engine import BatchFillingEngine
from src.external.volcengine_api import VolcEngineAPI

logger = logging.getLogger(__name__)

class QuestionnaireProcessor:
    """问卷处理核心逻辑"""

    def __init__(self):
        self.parser = PopulationParser()
        self.generator = SubjectGenerator()
        self.api = VolcEngineAPI()
        self.filling_engine = BatchFillingEngine(self.api)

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
```

**Step 3: 提交**

```bash
git add src/
git commit -m "refactor: 创建核心模块结构"
```

---

#### Task 3: 重构 llm_model_pool.py 和 llm_volcengine.py

**Files:**
- Modify: `llm_model_pool.py` - 重构为模块化架构
- Modify: `llm_volcengine.py` - 重构为API接口层
- Create: `src/external/api/volcengine.py` - 火山引擎API
- Create: `src/external/models/base_model.py` - 基础模型类
- Create: `src/external/models/doubao_model.py` - 豆包模型
- Create: `src/external/models/glm_model.py` - GLM模型
- Create: `src/external/factories/model_factory.py` - 模型工厂

**Step 1: 重构API接口**

```python
# src/external/api/volcengine.py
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
                self.config.BASE_URL,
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
```

**Step 2: 重构模型管理**

```python
# src/external/factories/model_factory.py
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
```

**Step 3: 提交**

```bash
git add src/external/
git commit -m "refactor: 重构API接口和模型管理"
```

---

### 阶段2：完成核心功能重构（Task 4-6）

#### Task 4: 创建测试结构

**Files:**
- Create: `tests/unit/test_population_parser.py`
- Create: `tests/unit/test_subject_generator.py`
- Create: `tests/integration/test_full_workflow.py`
- Create: `pytest.ini`
- Create: `conftest.py`

**Step 1: 编写解析器测试**

```python
# tests/unit/test_population_parser.py
import pytest
from src.core.population_parser import PopulationParser

class TestPopulationParser:
    """人群描述解析器测试"""

    @pytest.fixture
    def parser(self):
        return PopulationParser()

    def test_parse_simple_description(self, parser):
        """测试简单描述解析"""
        description = "我需要100个公务员，年龄30-45岁，男女各半"
        result = parser.parse(description)
        assert result['count'] == 100
        assert '公务员' in result['occupations']
        assert result['age_range'] == (30, 45)

    def test_parse_complex_description(self, parser):
        """测试复杂描述解析"""
        description = "需要200个被试，包括100个教师和100个企业员工，年龄25-55岁"
        result = parser.parse(description)
        assert result['count'] == 200
        assert result['occupations'] == ['教师', '企业员工']
        assert result['age_range'] == (25, 55)

    def test_parse_with_education(self, parser):
        """测试包含教育程度的描述"""
        description = "需要50个本科毕业的公务员"
        result = parser.parse(description)
        assert result['count'] == 50
        assert result['education'] == '本科'
```

**Step 2: 编写生成器测试**

```python
# tests/unit/test_subject_generator.py
import pytest
from src.core.subject_generator import SubjectGenerator

class TestSubjectGenerator:
    """被试数据生成器测试"""

    @pytest.fixture
    def generator(self):
        return SubjectGenerator()

    def test_generate_simple_subjects(self, generator):
        """测试简单被试生成"""
        params = {
            'count': 10,
            'occupations': ['公务员'],
            'age_range': (30, 45),
            'gender_ratio': 0.5
        }
        subjects = generator.generate(params)
        assert len(subjects) == 10
        assert all(s['职业'] == '公务员' for s in subjects)
        assert all(30 <= s['年龄'] <= 45 for s in subjects)
```

**Step 3: 提交**

```bash
git add tests/
git commit -m "test: 添加单元测试"
```

---

#### Task 5: 优化主程序入口

**Files:**
- Modify: `EasyPsych_source_code.py` - 重构为主程序入口
- Create: `src/__main__.py` - 统一入口点
- Create: `cli.py` - 命令行接口

**Step 1: 创建统一入口**

```python
# src/__main__.py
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
```

**Step 2: 创建CLI接口**

```python
# src/ui/cli/cli_interface.py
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
```

**Step 3: 修改主程序**

```python
# EasyPsych_source_code.py
import sys
from src.__main__ import main

if __name__ == "__main__":
    main()
```

**Step 4: 提交**

```bash
git add src/__main__.py src/ui/cli/cli_interface.py EasyPsych_source_code.py
git commit -m "refactor: 优化主程序入口"
```

---

#### Task 6: 完成架构验证

**Files:**
- Create: `ARCHITECTURE.md` - 架构文档
- Create: `CONTRIBUTING.md` - 贡献指南
- Modify: `README.md` - 更新文档

**Step 1: 编写架构文档**

```markdown
# 架构文档

## 总体架构

EasyPsych采用分层架构（Layered Architecture），包含四个主要层次：

### 1. 表示层（Presentation Layer）
- 负责用户交互
- GUI界面（Tkinter）
- CLI界面

### 2. 业务逻辑层（Business Logic Layer）
- 核心处理逻辑
- 人群描述解析
- 被试数据生成
- 批量问卷填写
- 结果导出

### 3. 数据访问层（Data Access Layer）
- 数据处理
- 文件解析
- 结果存储

### 4. 外部服务层（External Services Layer）
- 火山引擎API集成
- 模型管理
- 配置管理
```

**Step 2: 提交**

```bash
git add ARCHITECTURE.md CONTRIBUTING.md README.md
git commit -m "docs: 添加架构文档"
```

---

### 阶段3：测试与优化（Task 7-8）

#### Task 7: 运行测试和优化

**Files:**
- Modify: `src/core/population_parser.py` - 优化解析器
- Modify: `src/core/subject_generator.py` - 优化生成器
- Modify: `src/core/batch_filling_engine.py` - 优化并发处理

**Step 1: 优化解析器**

```python
# src/core/population_parser.py
def parse(self, description: str) -> Dict[str, Any]:
    """解析人群描述"""
    result = {
        'count': 100,
        'occupations': [],
        'age_range': (18, 75),
        'gender_ratio': None,
        'education': None,
        'city': None,
        'custom_features': {}
    }

    result['count'] = self._extract_count(description)
    result['occupations'] = self._extract_occupations(description)
    result['age_range'] = self._extract_age_range(description)
    result['gender_ratio'] = self._extract_gender_ratio(description)
    result['education'] = self._extract_education(description)
    result['city'] = self._extract_city(description)

    return result

def _extract_count(self, text: str) -> int:
    patterns = [r'(\d+)\s*个', r'(\d+)\s*人', r'需要\s*(\d+)', r'(\d+)\s*名']
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return int(match.group(1))
    return 100
```

**Step 2: 运行测试**

```bash
pytest tests/unit/test_population_parser.py -v
pytest tests/unit/test_subject_generator.py -v
```

**Step 3: 提交**

```bash
git add src/core/
git commit -m "refactor: 优化解析器"
```

---

#### Task 8: 完整架构验证

**Step 1: 运行集成测试**

```bash
pytest tests/integration/test_full_workflow.py -v
```

**Step 2: 性能测试**

```bash
python examples/performance_test.py
```

**Step 3: 代码质量检查**

```bash
flake8 src/ tests/ --max-complexity 10
pylint src/
```

**Step 4: 提交**

```bash
git add .
git commit -m "refactor: 最终优化"
```

---

## 执行说明

**Plan complete and saved to `docs/plans/2026-03-04-architecture-optimization.md`. Two execution options:**

**1. Subagent-Driven (this session)** - I dispatch fresh subagent per task, review between tasks, fast iteration

**2. Parallel Session (separate)** - Open new session with executing-plans, batch execution with checkpoints

**Which approach?**