# 通用人群模拟平台实现计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 构建一个通用人群模拟平台，让用户通过自然语言描述需要的人群特征，系统自动生成符合特征的被试数据并模拟填写问卷。

**Architecture:** 基于现有EasyPsych代码，新增人群描述解析器、被试生成器和批量填写引擎，保持GUI界面和火山引擎API集成。

**Tech Stack:** Python, Tkinter, 火山引擎API, Pandas, OpenPyXL, python-docx

---

## Task 1: 创建人群描述解析器

**Files:**
- Create: `src/parser/population_parser.py`
- Test: `tests/test_population_parser.py`

**Step 1: 编写测试用例**

```python
import pytest
from src.parser.population_parser import PopulationParser

def test_parse_simple_description():
    """测试简单描述解析"""
    parser = PopulationParser()
    description = "我需要100个公务员，年龄30-45岁，男女各半"

    result = parser.parse(description)

    assert result['count'] == 100
    assert '公务员' in result['occupations']
    assert result['age_range'] == (30, 45)
    assert result['gender_ratio'] == 0.5

def test_parse_complex_description():
    """测试复杂描述解析"""
    parser = PopulationParser()
    description = "需要200个被试，包括100个教师和100个企业员工，年龄25-55岁"

    result = parser.parse(description)

    assert result['count'] == 200
    assert result['occupations'] == ['教师', '企业员工']
    assert result['age_range'] == (25, 55)

def test_parse_with_education():
    """测试包含教育程度的描述"""
    parser = PopulationParser()
    description = "需要50个本科毕业的公务员"

    result = parser.parse(description)

    assert result['count'] == 50
    assert result['education'] == '本科'
    assert '公务员' in result['occupations']
```

**Step 2: 运行测试验证失败**

Run: `pytest tests/test_population_parser.py -v`
Expected: FAIL with "PopulationParser not defined"

**Step 3: 实现人群描述解析器**

```python
import re
from typing import Dict, List, Any, Optional, Tuple

class PopulationParser:
    """人群描述解析器 - 理解自然语言描述的人群特征"""

    def __init__(self):
        self.occupation_keywords = [
            '公务员', '教师', '医生', '护士', '企业员工', '学生',
            '军人', '警察', '律师', '工程师', '会计', '销售',
            '公务员', '家长', '自由职业', '退休人员'
        ]

        self.education_keywords = [
            '初中', '高中', '中专', '大专', '本科', '硕士', '博士'
        ]

    def parse(self, description: str) -> Dict[str, Any]:
        """解析人群描述"""
        result = {
            'count': 100,  # 默认100人
            'occupations': [],
            'age_range': (18, 75),
            'gender_ratio': None,
            'education': None,
            'city': None,
            'custom_features': {}
        }

        # 提取数量
        result['count'] = self._extract_count(description)

        # 提取职业
        result['occupations'] = self._extract_occupations(description)

        # 提取年龄范围
        result['age_range'] = self._extract_age_range(description)

        # 提取性别比例
        result['gender_ratio'] = self._extract_gender_ratio(description)

        # 提取教育程度
        result['education'] = self._extract_education(description)

        # 提取城市
        result['city'] = self._extract_city(description)

        return result

    def _extract_count(self, text: str) -> int:
        """提取被试数量"""
        # 匹配数字+人/个/名
        patterns = [
            r'(\d+)\s*个',
            r'(\d+)\s*人',
            r'需要\s*(\d+)',
            r'(\d+)\s*名'
        ]

        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return int(match.group(1))

        return 100  # 默认值

    def _extract_occupations(self, text: str) -> List[str]:
        """提取职业信息"""
        occupations = []

        for keyword in self.occupation_keywords:
            if keyword in text:
                occupations.append(keyword)

        return occupations if occupations else ['学生']  # 默认为学生

    def _extract_age_range(self, text: str) -> Tuple[int, int]:
        """提取年龄范围"""
        # 匹配年龄范围格式
        patterns = [
            r'年龄\s*(\d+)-(\d+)',
            r'(\d+)\s*[-~到至]\s*(\d+)\s*岁',
            r'(\d+)\s*岁\s*[-~到至]\s*(\d+)'
        ]

        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                min_age = int(match.group(1))
                max_age = int(match.group(2))
                return (min_age, max_age)

        return (18, 75)  # 默认范围

    def _extract_gender_ratio(self, text: str) -> Optional[float]:
        """提取性别比例"""
        # 匹配"男女各半"、"男多女少"等描述
        if '男女各半' in text or '男女比例1:1' in text:
            return 0.5
        elif '男性为主' in text or '男多' in text:
            return 0.7
        elif '女性为主' in text or '女多' in text:
            return 0.3
        elif '全男' in text or '全部男性' in text:
            return 1.0
        elif '全女' in text or '全部女性' in text:
            return 0.0

        return None

    def _extract_education(self, text: str) -> Optional[str]:
        """提取教育程度"""
        for keyword in self.education_keywords:
            if keyword in text:
                return keyword

        return None

    def _extract_city(self, text: str) -> Optional[str]:
        """提取城市信息"""
        city_patterns = [
            r'([一二三四线]线城市)',
            r'(北京|上海|广州|深圳|武汉|成都|西安)'
        ]

        for pattern in city_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)

        return None

    def validate(self, description: str) -> Tuple[bool, Optional[str]]:
        """验证描述是否有效"""
        if not description or not description.strip():
            return False, "描述不能为空"

        result = self.parse(description)

        if result['count'] <= 0:
            return False, "被试数量必须大于0"

        if result['count'] > 10000:
            return False, "被试数量不能超过10000"

        if result['age_range'][0] < 0 or result['age_range'][1] > 120:
            return False, "年龄范围不合理"

        return True, None
```

**Step 4: 运行测试验证通过**

Run: `pytest tests/test_population_parser.py -v`
Expected: PASS

**Step 5: 提交**

```bash
git add src/parser/population_parser.py tests/test_population_parser.py
git commit -m "feat: 添加人群描述解析器"
```

---

## Task 2: 创建被试数据生成器

**Files:**
- Create: `src/generator/subject_generator.py`
- Test: `tests/test_subject_generator.py`

**Step 1: 编写测试用例**

```python
import pytest
import pandas as pd
from src.generator.subject_generator import SubjectGenerator

def test_generate_simple_subjects():
    """测试简单被试生成"""
    generator = SubjectGenerator()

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

def test_generate_mixed_occupations():
    """测试混合职业生成"""
    generator = SubjectGenerator()

    params = {
        'count': 20,
        'occupations': ['教师', '企业员工'],
        'age_range': (25, 55)
    }

    subjects = generator.generate(params)

    assert len(subjects) == 20
    occupations = [s['职业'] for s in subjects]
    assert '教师' in occupations
    assert '企业员工' in occupations
```

**Step 2: 运行测试验证失败**

Run: `pytest tests/test_subject_generator.py -v`
Expected: FAIL with "SubjectGenerator not defined"

**Step 3: 实现被试生成器**

```python
import random
import numpy as np
from typing import Dict, List, Any, Tuple

class SubjectGenerator:
    """被试数据生成器 - 根据人群特征生成模拟被试"""

    def __init__(self):
        self.cities = ['一线城市', '二线城市', '三线城市', '县城', '乡镇']
        self.educations = ['初中', '高中', '中专', '大专', '本科', '硕士', '博士']

        # 职业特征映射
        self.occupation_features = {
            '公务员': {
                'age_bias': (28, 55),
                'education_bias': ['大专', '本科', '硕士'],
                'gender_bias': 0.6,  # 男性略多
                'cities': ['二线城市', '三线城市', '县城']
            },
            '教师': {
                'age_bias': (25, 60),
                'education_bias': ['本科', '硕士', '博士'],
                'gender_bias': 0.7,  # 女性较多
                'cities': ['二线城市', '三线城市']
            },
            '企业员工': {
                'age_bias': (22, 50),
                'education_bias': ['高中', '中专', '大专', '本科'],
                'gender_bias': 0.5,
                'cities': ['一线城市', '二线城市', '三线城市']
            },
            '学生': {
                'age_bias': (18, 25),
                'education_bias': ['高中', '中专', '大专', '本科'],
                'gender_bias': 0.5,
                'cities': ['一线城市', '二线城市']
            },
            '医生': {
                'age_bias': (26, 60),
                'education_bias': ['本科', '硕士', '博士'],
                'gender_bias': 0.6,
                'cities': ['一线城市', '二线城市']
            },
            '护士': {
                'age_bias': (22, 55),
                'education_bias': ['中专', '大专', '本科'],
                'gender_bias': 0.9,  # 女性占绝大多数
                'cities': ['一线城市', '二线城市', '三线城市']
            }
        }

    def generate(self, params: Dict[str, Any]) -> List[Dict[str, Any]]:
        """生成被试数据"""
        count = params.get('count', 100)
        occupations = params.get('occupations', ['学生'])
        age_range = params.get('age_range', (18, 75))
        gender_ratio = params.get('gender_ratio', 0.5)
        education = params.get('education', None)
        city = params.get('city', None)

        subjects = []

        # 按职业分配数量
        occupation_counts = self._distribute_by_occupation(count, occupations)

        for occupation, occ_count in occupation_counts.items():
            # 生成该职业的被试
            occ_subjects = self._generate_occupation_subjects(
                occupation, occ_count, age_range, gender_ratio, education, city
            )
            subjects.extend(occ_subjects)

        # 打乱顺序
        random.shuffle(subjects)

        # 添加被试ID
        for i, subject in enumerate(subjects, 1):
            subject['被试ID'] = i

        return subjects

    def _distribute_by_occupation(self, total: int,
                                occupations: List[str]) -> Dict[str, int]:
        """按职业分配数量"""
        if len(occupations) == 1:
            return {occupations[0]: total}

        # 平均分配
        base_count = total // len(occupations)
        remainder = total % len(occupations)

        distribution = {}
        for i, occupation in enumerate(occupations):
            count = base_count + (1 if i < remainder else 0)
            distribution[occupation] = count

        return distribution

    def _generate_occupation_subjects(self, occupation: str, count: int,
                                     age_range: Tuple[int, int],
                                     gender_ratio: Optional[float],
                                     education: Optional[str],
                                     city: Optional[str]) -> List[Dict[str, Any]]:
        """生成特定职业的被试"""
        subjects = []

[...继续生成被试...]
```

**Step 4: 运行测试验证通过**

Run: `pytest tests/test_subject_generator.py -v`
Expected: PASS

**Step 5: 提交**

```bash
git add src/generator/subject_generator.py tests/test_subject_generator.py
git commit -m "feat: 添加被试数据生成器"
```

---

## Task 3: 集成到GUI界面

**Files:**
- Modify: `EasyPsych_source_code.py:1200-1500` (GUI设置部分)
- Create: `src/ui/population_input_frame.py`

**Step 1: 创建人群输入界面组件**

```python
import tkinter as tk
from tkinter import ttk, scrolledtext
from typing import Callable, Optional

class PopulationInputFrame(ttk.LabelFrame):
    """人群描述输入框架"""

    def __init__(self, parent, on_generate_callback: Callable):
        super().__init__(parent, text="人群描述设置")
        self.on_generate_callback = on_generate_callback

        # 描述输入框
        self._create_description_input()

        # 快捷模板按钮
        self._create_template_buttons()

        # 预览区域
        self._create_preview_area()

    def _create_description_input(self):
        """创建描述输入框"""
        label = ttk.Label(self, text="请用自然语言描述您需要的人群：")
        label.pack(anchor=tk.W, padx=5, pady=5)

        self.description_text = scrolledtext.ScrolledText(
            self,
            height=8,
            wrap=tk.WORD
        )
        self.description_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 示例提示
        example = ttk.Label(
            self,
            text="示例：我需要100个公务员，年龄30-45岁，男女各半",
            foreground='gray'
        )
        example.pack(anchor=tk.W, padx=5, pady=2)

    def _create_template_buttons(self):
        """创建快捷模板按钮"""
        button_frame = ttk.Frame(self)
        button_frame.pack(fill=tk.X, padx=5, pady=5)

        templates = [
            ("公务员模板", self._apply_civil_servant_template),
            ("教师模板", self._apply_teacher_template),
            ("企业员工模板", self._apply_employee_template),
            ("大学生模板", self._apply_student_template)
        ]

        for i, (text, callback) in enumerate(templates):
            btn = ttk.Button(button_frame, text=text, command=callback)
            btn.pack(side=tk.LEFT, padx=2)

    def _apply_civil_servant_template(self):
        """应用公务员模板"""
        template = """我需要100个公务员，具体要求：
- 年龄范围：30-45岁
- 性别比例：男女各半
- 教育程度：本科及以上
- 工作年限：3-15年
- 职务级别：科级及以下"""
        self.description_text.delete(1.0, tk.END)
        self.description_text.insert(tk.END, template)

    def _get_description(self) -> str:
        """获取描述内容"""
        return self.description_text.get(1.0, tk.END).strip()

    def validate(self) -> Tuple[bool, Optional[str]]:
        """验证输入"""
        description = self._get_description()

        if not description:
            return False, "请输入人群描述"

        if len(description) < 10:
            return False, "描述过于简短，请提供更多细节"

        return True, None
```

**Step 2: 修改主GUI集成新组件**

```python
# 在EasyPsych_source_code.py中添加
from src.ui.population_input_frame import PopulationInputFrame

# 在GUI设置部分添加人群描述输入
def create_population_input_section(parent):
    """创建人群描述输入区域"""
    population_frame = PopulationInputFrame(
        parent,
        on_generate_callback=on_population_generate
    )
    population_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

    return population_frame
```

**Step 3: 提交**

```bash
git add src/ui/population_input_frame.py EasyPsych_source_code.py
git commit -m "feat: 集成人群描述输入到GUI"
```

---

## Task 4: 实现批量问卷填写引擎

**Files:**
- Create: `src/engine/batch_filling_engine.py`
- Modify: `llm_model_pool.py` (添加批量处理方法)

**Step 1: 实现批量填写引擎**

```python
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
        """批量填写问卷"""
        total = len(subjects)
        completed = 0

        # 并发处理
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
        """填写单个问卷"""
        # 构建系统提示
        system_prompt = self._build_system_prompt(subject)

        # 构建问题提示
        question_prompt = self._build_question_prompt(questions)

        # 调用LLM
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
        """构建系统提示词"""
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
        """构建问题提示"""
        prompt = "\n问卷题目：\n"

        for i, question in enumerate(questions, 1):
            prompt += f"\n{i}. {question['content']}"

            if question.get('options'):
                prompt += "\n选项："
                for opt_key, opt_value in question['options'].items():
                    prompt += f"\n  {opt_key}. {opt_value}"

        return prompt

    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        return {
            'total_subjects': len(self.results),
            'success_count': len(self.results),
            'error_count': len(self.errors),
            'average_tokens': sum(
                r['answers'].get('tokens_used', 0)
                for r in self.results
            ) / max(len(self.results), 1)
        }
```

**Step 2: 提交**

```bash
git add src/engine/batch_filling_engine.py
git commit -m "feat: 实现批量问卷填写引擎"
```

---

## Task 5: 完善结果处理和导出

**Files:**
- Create: `src/export/result_exporter.py`
- Test: `tests/test_result_exporter.py`

**Step 1: 实现结果导出器**

```python
import pandas as pd
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime

class ResultExporter:
    """结果导出器"""

    def __init__(self):
        self.supported_formats = ['xlsx', 'csv']

    def export(self, results: List[Dict[str, Any]],
               questions: List[Dict[str, Any]],
               output_path: str,
               format: str = 'xlsx') -> str:
        """导出结果"""
        if format not in self.supported_formats:
            raise ValueError(f"不支持的格式: {format}")

        # 构建数据框
        df = self._build_dataframe(results, questions)

        # 保存文件
        if format == 'xlsx':
            return self._export_excel(df, output_path)
        elif format == 'csv':
            return self._export_csv(df, output_path)

    def _build_dataframe(self, results: List[Dict[str, Any]],
                        questions: List[Dict[str, Any]]) -> pd.DataFrame:
        """构建数据框"""
        data = []

        for result in results:
            subject = result['subject']
            answers = result['answers']

            row = {
                '被试ID': subject.get('被试ID'),
                '性别': subject.get('性别'),
                '年龄': subject.get('年龄'),
                '职业': subject.get('职业'),
                '教育程度': subject.get('教育程度'),
                '城市': subject.get('城市')
            }

            # 添加问题答案
            answer_content = answers.get('content', '')
            parsed_answers = self._parse_answers(answer_content, len(questions))

            for i, answer in enumerate(parsed_answers, 1):
                row[f'问题{i}'] = answer

            # 添加元数据
            row['使用模型'] = answers.get('model_used')
            row['Token用量'] = answers.get('tokens_used')

            data.append(row)

        return pd.DataFrame(data)

    def _parse_answers(self, content: str, question_count: int) -> List[str]:
        """解析答案内容"""
        # 简单实现：按行分割
        lines = [line.strip() for line in content.split('\n') if line.strip()]

        # 提取答案
        answers = []
        for line in lines:
            # 匹配答案模式
            if line and len(line) < 200:  # 过滤过长的解释
                answers.append(line)

        # 补齐或截断
        while len(answers) < question_count:
            answers.append('')
        return answers[:question_count]

    def _export_excel(self, df: pd.DataFrame, output_path: str) -> str:
        """导出为Excel"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"EasyPsych_Results_{timestamp}.xlsx"

        if not output_path.endswith('.xlsx'):
            output_path = Path(output_path) / filename

        df.to_excel(output_path, index=False)
        return str(output_path)

    def _export_csv(self, df: pd.DataFrame, output_path: str) -> str:
        """导出为CSV"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"EasyPsych_Results_{timestamp}.csv"

        if not output_path.endswith('.csv'):
            output_path = Path(output_path) / filename

        df.to_csv(output_path, index=False, encoding='utf-8-sig')
        return str(output_path)
```

**Step 2: 提交**

```bash
git add src/export/result_exporter.py tests/test_result_exporter.py
git commit -m "feat: 实现结果导出功能"
```

---

## Task 6: 添加使用示例和文档

**Files:**
- Create: `examples/population_simulation_example.py`
- Modify: `README.md`

**Step 1: 创建使用示例**

```python
#!/usr/bin/env python3
"""
通用人群模拟平台使用示例
演示如何通过自然语言描述生成人群并模拟填写问卷
"""

from src.parser.population_parser import PopulationParser
from src.generator.subject_generator import SubjectGenerator
from src.engine.batch_filling_engine import BatchFillingEngine
from src.export.result_exporter import ResultExporter
from llm_model_pool import pooled_generator

def main():
    """主函数"""
    print("=== 通用人群模拟平台示例 ===\n")

    # 1. 解析人群描述
    print("1. 解析人群描述...")
    parser = PopulationParser()
    description = "我需要10个公务员，年龄30-45岁，男女各半"

    is_valid, error = parser.validate(description)
    if not is_valid:
        print(f"描述无效: {error}")
        return

    params = parser.parse(description)
    print(f"   人数: {params['count']}")
    print(f"   职业: {params['occupations']}")
    print(f"   年龄范围: {params['age_range']}")

    # 2. 生成被试数据
    print("\n2. 生成被试数据...")
    generator = SubjectGenerator()
    subjects = generator.generate(params)
    print(f"   已生成 {len(subjects)} 个被试")

    # 3. 解析问卷
    print("\n3. 解析问卷...")
    # 这里需要实际的问卷文件
    questions = [
        {
            'id': 1,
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
            'id': 2,
            'content': '你平均每周工作多少小时？',
            'options': {
                'A': '35小时以下',
                'B': '35-40小时',
                'C': '41-50小时',
                'D': '50小时以上'
            }
        }
    ]
    print(f"   共 {len(questions)} 个问题")

    # 4. 批量填写问卷
    print("\n4. 批量填写问卷...")
    engine = BatchFillingEngine(pooled_generator.llm_client)

    def progress_callback(completed, total, subject):
        print(f"   进度: {completed}/{total} - {subject['职业']} {subject['性别']} {subject['年龄']}岁")

    results = engine.fill_questionnaire(subjects, questions, progress_callback)

    # 5. 导出结果
    print("\n5. 导出结果...")
    exporter = ResultExporter()
    output_path = exporter.export(results, questions, 'data/results', 'xlsx')
    print(f"   结果已保存到: {output_path}")

    # 6. 显示统计
    print("\n=== 统计信息 ===")
    stats = engine.get_statistics()
    print(f"总被试数: {stats['total_subjects']}")
    print(f"成功数: {stats['success_count']}")
    print(f"失败数: {stats['error_count']}")
    print(f"平均Token用量: {stats['average_tokens']:.1f}")

if __name__ == "__main__":
    main()
```

**Step 2: 更新README**

```markdown
# EasyPsych - 通用人群模拟平台

## 🎯 核心功能

### 人群描述解析
- 支持自然语言描述
- 自动提取人数、职业、年龄、性别等特征
- 智能理解复杂描述

### 被试数据生成
- 基于人群特征生成模拟被试
- 符合真实人群的统计学特征
- 支持多种职业类型

### 批量问卷填写
- 使用火山引擎多模型池
- 并发处理提高效率
- 自动重试和错误恢复

## 🚀 快速开始

### 使用自然语言描述人群

```python
from src.parser.population_parser import PopulationParser
from src.generator.subject_generator import SubjectGenerator

parser = PopulationParser()
description = "我需要100个公务员，年龄30-45岁，男女各半"

params = parser.parse(description)
generator = SubjectGenerator()
subjects = generator.generate(params)
```

### 使用GUI界面

```bash
python EasyPsych_source_code.py
```

在GUI中选择"人群描述模式"，输入自然语言描述即可。
```

**Step 3: 提交**

```bash
git add examples/population_simulation_example.py README.md
git commit -m "docs: 添加使用示例和更新文档"
```

---

## Task 7: 完整集成测试

**Files:**
- Create: `tests/integration/test_full_workflow.py`

**Step 1: 创建完整工作流测试**

```python
import pytest
from src.parser.population_parser import PopulationParser
from src.generator.subject_generator import SubjectGenerator
from src.engine.batch_filling_engine import BatchFillingEngine
from src.export.result_exporter import ResultExporter

def test_full_workflow():
    """测试完整工作流"""
    # 1. 解析描述
    parser = PopulationParser()
    description = "我需要5个公务员，年龄30-40岁"
    params = parser.parse(description)

    # 2. 生成被试
    generator = SubjectGenerator()
    subjects = generator.generate(params)
    assert len(subjects) == 5

    # 3. 模拟填写
    questions = [
        {
            'id': 1,
            'content': '测试问题',
            'options': {'A': '选项A', 'B': '选项B'}
        }
    ]

    # 这里需要mock LLM调用
    # ...

    # 4. 导出结果
    exporter = ResultExporter()
    # ...
```

**Step 2: 提交**

```bash
git add tests/integration/test_full_workflow.py
git commit -m "test: 添加完整工作流集成测试"
```

---

## 执行说明

**Plan complete and saved to `docs/plans/2026-03-04-universal-population-simulator.md`. Two execution options:**

**1. Subagent-Driven (this session)** - I dispatch fresh subagent per task, review between tasks, fast iteration

**2. Parallel Session (separate)** - Open new session with executing-plans, batch execution with checkpoints

**Which approach?**