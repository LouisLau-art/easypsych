# EasyPsych 系统优化计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 优化 EasyPsych 系统的性能、可维护性和用户体验，提升整体质量和可靠性

**Architecture:** 采用模块化优化方法，分阶段进行性能优化、代码重构、用户体验改进和测试增强

**Tech Stack:** Python, Tkinter, Pandas, 阿里云通义千问 API, PyInstaller

---

## 第一阶段：性能优化

### 任务 1: 基准性能测试

**Files:**
- Create: `tests/performance/benchmark.py`
- Create: `tests/performance/test_parsing.py`

**Step 1: 编写性能基准测试**

```python
# tests/performance/benchmark.py
import time
import pandas as pd
from pathlib import Path
import sys

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

def benchmark_function(func, *args, **kwargs):
    """基准测试装饰器"""
    start_time = time.perf_counter()
    result = func(*args, **kwargs)
    elapsed = time.perf_counter() - start_time
    print(f"{func.__name__} 执行时间: {elapsed:.4f} 秒")
    return result, elapsed

def test_large_data_processing():
    """测试大数据处理性能"""
    # 创建模拟的大型问卷数据
    print("=== 测试大数据处理 ===")

    # 生成10000条模拟问卷数据
    data = {
        "题目ID": list(range(1, 10001)),
        "题目所属维度": [f"维度_{i % 10}" for i in range(1, 10001)],
        "题目内容": [f"题目内容 {i}" for i in range(1, 10001)],
        "计分标准": ["1-5分计分" for _ in range(1, 10001)]
    }

    df = pd.DataFrame(data)

    # 测试保存性能
    save_func = lambda: df.to_excel("/tmp/large_test.xlsx", index=False)
    benchmark_function(save_func)

    # 测试读取性能
    read_func = lambda: pd.read_excel("/tmp/large_test.xlsx")
    benchmark_function(read_func)

if __name__ == "__main__":
    test_large_data_processing()
```

**Step 2: 运行基准测试**

Run: `python tests/performance/benchmark.py`
Expected: 输出数据处理时间和内存使用情况

**Step 3: 编写问卷解析性能测试**

```python
# tests/performance/test_parsing.py
import time
import sys
from pathlib import Path
import tempfile
import pandas as pd

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from EasyPsych_source_code import load_subject_background

def test_subject_parsing_performance():
    """测试被试背景文件解析性能"""
    print("=== 测试被试背景解析 ===")

    # 创建大型测试数据
    with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as tmp:
        tmp_path = tmp.name

    # 生成10000条被试数据
    data = {
        "被试ID": list(range(1, 10001)),
        "年龄": [20 + i % 50 for i in range(1, 10001)],
        "性别": ["男" if i % 2 == 0 else "女" for i in range(1, 10001)],
        "教育程度": ["本科" if i % 3 == 0 else "硕士" if i % 3 == 1 else "博士" for i in range(1, 10001)]
    }

    df = pd.DataFrame(data)
    df.to_excel(tmp_path, index=False)

    # 测试解析性能
    start_time = time.perf_counter()

    # 模拟GUI调用
    subjects = load_subject_background(tmp_path, "/tmp", 18, 75)

    elapsed = time.perf_counter() - start_time
    print(f"解析10000条被试数据耗时: {elapsed:.4f}秒")
    print(f"成功解析: {len(subjects)}条")

if __name__ == "__main__":
    test_subject_parsing_performance()
```

**Step 4: 运行解析性能测试**

Run: `python tests/performance/test_parsing.py`
Expected: 输出解析时间和处理效率

**Step 5: 提交**

```bash
git add tests/performance/
git commit -m "test: 添加性能基准测试"
```

### 任务 2: 数据处理优化

**Files:**
- Modify: `EasyPsych_source_code.py:427-593` (load_subject_background函数)
- Modify: `settings_manager.py:1-109`

**Step 1: 优化被试背景数据处理**

```python
# 在load_subject_background函数中添加分块处理
def load_subject_background(file_path, output_dir, min_age=18, max_age=75, chunk_size=1000):
    """优化：使用分块处理大型文件"""
    print(f"Reading subject background file: {file_path}")
    print(f"Age range filter: {min_age} - {max_age} years")
    print(f"Processing in chunks of {chunk_size}")

    try:
        file_ext = os.path.splitext(file_path)[1].lower()

        # 使用分块读取
        if file_ext == '.csv':
            # CSV文件分块处理
            chunk_iter = pd.read_csv(file_path, encoding='utf-8-sig', chunksize=chunk_size)
        else:
            # Excel文件分块处理
            from pandas.io.excel import ExcelFile
            with ExcelFile(file_path) as xls:
                sheet_name = xls.sheet_names[0]
                chunk_iter = pd.read_excel(xls, sheet_name=sheet_name, chunksize=chunk_size)

        subjects = []
        total_processed = 0

        for chunk_idx, df in enumerate(chunk_iter):
            print(f"Processing chunk {chunk_idx + 1}...")

            # 强制要求的列
            mandatory_cols = ['被试ID', '年龄', '性别']
            missing_mandatory = [col for col in mandatory_cols if col not in df.columns]
            if missing_mandatory:
                return "RETURN_TO_SETTINGS"

            # 统一处理缺失值
            df = df.replace("缺失值", pd.NA)

            # 年龄列清洗
            df['年龄'] = pd.to_numeric(df['年龄'], errors='coerce').astype('Int64')

            # 过滤年龄在范围内的被试
            df = df[(df['年龄'] >= min_age) & (df['年龄'] <= max_age)]

            # 文本列安全处理
            for col in df.columns:
                if df[col].dtype == 'object' or pd.api.types.is_string_dtype(df[col]):
                    df[col] = df[col].astype(str).fillna("不适用").str.strip()

            # 转换为subject列表
            for idx, row in df.iterrows():
                subject = {
                    "subject_id": int(row['被试ID']) if pd.notna(row['被试ID']) else total_processed + 1,
                    "性别": row['性别'],
                    "年龄": row['年龄']
                }

                # 添加其他列的信息
                for col in df.columns:
                    if col not in mandatory_cols:
                        subject[col] = row[col]

                subjects.append(subject)
                total_processed += 1

        print(f"年龄过滤后的数据形状: {len(subjects)}条")
        return subjects
```

**Step 2: 优化设置加载性能**

```python
# 在settings_manager.py中添加缓存机制
from functools import lru_cache
import json
import os
from pathlib import Path

# 设置文件路径
SETTINGS_FILE = Path(__file__).parent / "user_settings.json"
SETTINGS_CACHE = None
CACHE_TIMEOUT = 60  # 缓存超时时间（秒）
LAST_LOAD_TIME = 0

@lru_cache(maxsize=1)
def load_settings():
    """优化：添加缓存机制"""
    global SETTINGS_CACHE, LAST_LOAD_TIME

    current_time = time.time()

    # 检查缓存是否有效
    if SETTINGS_CACHE is not None and (current_time - LAST_LOAD_TIME) < CACHE_TIMEOUT:
        return SETTINGS_CACHE.copy()

    try:
        if SETTINGS_FILE.exists():
            with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
                SETTINGS_CACHE = json.load(f)
                LAST_LOAD_TIME = current_time
                return SETTINGS_CACHE.copy()
        else:
            # 返回默认设置
            default_settings = {
                "language": "zh",
                "welcome_shown": False,
                "api_settings": {
                    "api_key": "",
                    "base_url": "",
                    "model_name": ""
                },
                "questionnaire_settings": {
                    "random_order": False,
                    "max_consecutive_same_dim": 3,
                    "token_limit": 4000,
                    "max_tokens_per_response": 512,
                    "min_age": 18,
                    "max_age": 75
                },
                "file_selection": {
                    "questionnaire_file": "",
                    "background_file": ""
                },
                "output_settings": {
                    "output_format": "excel",
                    "output_filename": "EasyPsych_Results",
                    "output_directory": ""
                }
            }
            SETTINGS_CACHE = default_settings
            LAST_LOAD_TIME = current_time
            return default_settings.copy()
    except Exception as e:
        print(f"加载设置文件时出错: {e}")
        # 返回默认设置
        default_settings = {
            "language": "zh",
            "welcome_shown": False,
            "api_settings": {},
            "questionnaire_settings": {},
            "file_selection": {},
            "output_settings": {}
        }
        SETTINGS_CACHE = default_settings
        LAST_LOAD_TIME = current_time
        return default_settings.copy()
```

**Step 3: 提交**

```bash
git add EasyPsych_source_code.py settings_manager.py
git commit -m "perf: 优化数据处理性能和设置加载缓存"
```

## 第二阶段：代码重构

### 任务 3: 代码模块化重构

**Files:**
- Create: `src/parser/excel_parser.py`
- Create: `src/parser/word_parser.py`
- Create: `src/parser/csv_parser.py`
- Modify: `EasyPsych_source_code.py`

**Step 1: 创建Excel解析模块**

```python
# src/parser/excel_parser.py
import pandas as pd
import os
from typing import List, Dict, Any

class ExcelParser:
    """Excel文件解析器"""

    @staticmethod
    def parse(file_path: str, config: Dict[str, Any] = None) -> Dict[str, Any]:
        """解析Excel问卷文件"""
        try:
            df = pd.read_excel(file_path)
            return ExcelParser._process_dataframe(df, config)
        except Exception as e:
            raise ValueError(f"Excel解析错误: {str(e)}")

    @staticmethod
    def _process_dataframe(df: pd.DataFrame, config: Dict[str, Any] = None) -> Dict[str, Any]:
        """处理DataFrame数据"""
        # 标准化列名
        column_mapping = {
            '题目ID': 'question_id',
            '题目所属维度': 'dimension',
            '题目内容': 'question_content',
            '计分标准': 'scoring_standard'
        }

        df = df.rename(columns={v: k for k, v in column_mapping.items()})

        # 提取问题和维度
        questions = []
        dimensions = set()

        for _, row in df.iterrows():
            question = {
                'id': row.get('question_id', ''),
                'dimension': row.get('dimension', ''),
                'content': row.get('question_content', ''),
                'scoring': row.get('scoring_standard', ''),
                'reverse': '(R)' in str(row.get('question_content', '')) or '(反向)' in str(row.get('question_content', ''))
            }
            questions.append(question)
            dimensions.add(question['dimension'])

        return {
            'questions': questions,
            'dimensions': list(dimensions),
            'metadata': {
                'total_questions': len(questions),
                'total_dimensions': len(dimensions),
                'file_type': 'excel'
            }
        }
```

**Step 2: 创建Word解析模块**

```python
# src/parser/word_parser.py
from docx import Document
import re
from typing import List, Dict, Any

class WordParser:
    """Word文件解析器"""

    @staticmethod
    def parse(file_path: str, config: Dict[str, Any] = None) -> Dict[str, Any]:
        """解析Word问卷文件"""
        try:
            doc = Document(file_path)
            return WordParser._process_document(doc, config)
        except Exception as e:
            raise ValueError(f"Word解析错误: {str(e)}")

    @staticmethod
    def _process_document(doc: Document, config: Dict[str, Any] = None) -> Dict[str, Any]:
        """处理Word文档"""
        questions = []
        dimensions = []
        current_dimension = ""

        # 匹配维度标题（以冒号结尾）
        dimension_pattern = re.compile(r'^(.+):$')
        # 匹配问题格式
        question_pattern = re.compile(r'^\s*(?:\d+\.|•|\*)\s*"([^"]+)"\s*(?:\((R|反向)\))?.*$')

        for para in doc.paragraphs:
            text = para.text.strip()
            if not text:
                continue

            # 检查是否是维度标题
            dimension_match = dimension_pattern.match(text)
            if dimension_match:
                current_dimension = dimension_match.group(1).strip()
                if current_dimension not in dimensions:
                    dimensions.append(current_dimension)
                continue

            # 检查是否是问题
            question_match = question_pattern.match(text)
            if question_match:
                question_content = question_match.group(1)
                reverse = question_match.group(2) is not None

                question = {
                    'id': len(questions) + 1,
                    'dimension': current_dimension,
                    'content': question_content,
                    'scoring': '',
                    'reverse': reverse
                }
                questions.append(question)

        return {
            'questions': questions,
            'dimensions': dimensions,
            'metadata': {
                'total_questions': len(questions),
                'total_dimensions': len(dimensions),
                'file_type': 'word'
            }
        }
```

**Step 3: 创建CSV解析模块**

```python
# src/parser/csv_parser.py
import pandas as pd
import os
from typing import List, Dict, Any

class CSVParser:
    """CSV文件解析器"""

    @staticmethod
    def parse(file_path: str, config: Dict[str, Any] = None) -> Dict[str, Any]:
        """解析CSV问卷文件"""
        try:
            df = pd.read_csv(file_path, encoding='utf-8-sig')
            return CSVParser._process_dataframe(df, config)
        except Exception as e:
            raise ValueError(f"CSV解析错误: {str(e)}")

    @staticmethod
    def _process_dataframe(df: pd.DataFrame, config: Dict[str, Any] = None) -> Dict[str, Any]:
        """处理DataFrame数据"""
        # 标准化列名
        column_mapping = {
            '题目ID': 'question_id',
            '题目所属维度': 'dimension',
            '题目内容': 'question_content',
            '计分标准': 'scoring_standard'
        }

        df = df.rename(columns={v: k for k, v in column_mapping.items()})

        # 提取问题和维度
        questions = []
        dimensions = set()

        for _, row in df.iterrows():
            question = {
                'id': row.get('question_id', ''),
                'dimension': row.get('dimension', ''),
                'content': row.get('question_content', ''),
                'scoring': row.get('scoring_standard', ''),
                'reverse': '(R)' in str(row.get('question_content', '')) or '(反向)' in str(row.get('question_content', ''))
            }
            questions.append(question)
            dimensions.add(question['dimension'])

        return {
            'questions': questions,
            'dimensions': list(dimensions),
            'metadata': {
                'total_questions': len(questions),
                'total_dimensions': len(dimensions),
                'file_type': 'csv'
            }
        }
```

**Step 4: 重构主程序**

```python
# EasyPsych_source_code.py 中导入新模块
from src.parser.excel_parser import ExcelParser
from src.parser.word_parser import WordParser
from src.parser.csv_parser import CSVParser

# 修改问卷解析函数
def parse_questionnaire(file_path: str, config: Dict = None) -> Dict:
    """统一的问卷解析入口"""
    file_ext = os.path.splitext(file_path)[1].lower()

    try:
        if file_ext in ['.xlsx', '.xls']:
            return ExcelParser.parse(file_path, config)
        elif file_ext == '.docx':
            return WordParser.parse(file_path, config)
        elif file_ext == '.csv':
            return CSVParser.parse(file_path, config)
        else:
            raise ValueError(f"不支持的文件格式: {file_ext}")
    except Exception as e:
        print(f"解析问卷文件时出错: {e}")
        raise
```

**Step 5: 提交**

```bash
git add src/parser/ EasyPsych_source_code.py
git commit -m "refactor: 实现代码模块化重构"
```

## 第三阶段：用户体验改进

### 任务 4: 界面响应性优化

**Files:**
- Modify: `EasyPsych_source_code.py` (GUI部分)
- Create: `src/ui/progress_frame.py`

**Step 1: 创建进度框架组件**

```python
# src/ui/progress_frame.py
import tkinter as tk
from tkinter import ttk
import threading
import queue
from typing import Callable

class ProgressFrame(ttk.Frame):
    """增强的进度显示框架"""

    def __init__(self, parent, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.parent = parent

        # 创建组件
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(self, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill=tk.X, padx=5, pady=5)

        self.status_label = ttk.Label(self, text="准备就绪")
        self.status_label.pack(anchor=tk.W, padx=5, pady=2)

        self.details_label = ttk.Label(self, text="")
        self.details_label.pack(anchor=tk.W, padx=5, pady=2)

        # 创建工作线程队列
        self.queue = queue.Queue()
        self._is_running = False

        # 启动队列处理
        self._process_queue()

    def update_progress(self, percentage: float, status: str = None, details: str = None):
        """更新进度"""
        if percentage < 0:
            percentage = 0
        elif percentage > 100:
            percentage = 100

        self.queue.put(('progress', percentage, status, details))

    def start_task(self, task_func: Callable, *args, **kwargs):
        """启动后台任务"""
        if self._is_running:
            return

        self._is_running = True
        self.update_progress(0, "任务开始...")

        # 创建工作线程
        thread = threading.Thread(
            target=self._task_wrapper,
            args=(task_func, args, kwargs)
        )
        thread.daemon = True
        thread.start()

    def _task_wrapper(self, task_func: Callable, args: tuple, kwargs: dict):
        """任务包装器，处理任务执行和异常"""
        try:
            # 传递进度回调函数
            kwargs['progress_callback'] = self.update_progress
            result = task_func(*args, **kwargs)
            self.queue.put(('complete', result))
        except Exception as e:
            self.queue.put(('error', str(e)))
        finally:
            self._is_running = False

    def _process_queue(self):
        """处理队列中的更新"""
        try:
            while True:
                msg = self.queue.get_nowait()
                if msg[0] == 'progress':
                    _, percentage, status, details = msg
                    self.progress_var.set(percentage)
                    if status:
                        self.status_label.config(text=status)
                    if details:
                        self.details_label.config(text=details)
                elif msg[0] == 'complete':
                    _, result = msg
                    self.update_progress(100, "任务完成！")
                    # 触发完成事件
                    self.event_generate("<<TaskComplete>>", when="tail", data=result)
                elif msg[0] == 'error':
                    _, error_msg = msg
                    self.status_label.config(text=f"错误: {error_msg}")
                    self.event_generate("<<TaskError>>", when="tail", data=error_msg)
        except queue.Empty:
            pass
        finally:
            # 继续处理队列
            self.after(100, self._process_queue)

    def reset(self):
        """重置进度条"""
        self.progress_var.set(0)
        self.status_label.config(text="准备就绪")
        self.details_label.config(text="")
        self._is_running = False
```

**Step 2: 优化主界面**

```python
# EasyPsych_source_code.py 中使用新的进度组件
from src.ui.progress_frame import ProgressFrame

# 修改处理函数
def start_processing():
    """启动处理流程"""
    try:
        # 获取配置
        questionnaire_file = file_vars['questionnaire'].get()
        subject_file = file_vars['subject'].get()
        output_dir = file_vars['output'].get()

        # 验证文件选择
        if not questionnaire_file or not subject_file or not output_dir:
            messagebox.showerror("错误", "请选择所有必要的文件和输出路径")
            return

        # 创建进度窗口
        progress_window = tk.Toplevel(root)
        progress_window.title("处理进度")
        progress_window.geometry("500x200")
        progress_window.resizable(False, False)

        # 创建进度框架
        progress_frame = ProgressFrame(progress_window)
        progress_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 定义后台处理函数
        def background_process(progress_callback=None):
            """后台处理任务"""
            try:
                # 1. 解析问卷
                if progress_callback:
                    progress_callback(25, "正在解析问卷...")

                questionnaire_data = parse_questionnaire(questionnaire_file)

                # 2. 加载被试数据
                if progress_callback:
                    progress_callback(50, "正在加载被试数据...")

                subjects = load_subject_background(subject_file, output_dir)

                # 3. 生成回答
                if progress_callback:
                    progress_callback(75, "正在生成模拟回答...")

                results = generate_responses(questionnaire_data, subjects)

                # 4. 保存结果
                if progress_callback:
                    progress_callback(90, "正在保存结果...")

                save_results(results, output_dir)

                if progress_callback:
                    progress_callback(100, "处理完成！")

                return results
            except Exception as e:
                if progress_callback:
                    progress_callback(0, f"处理失败: {str(e)}")
                raise

        # 启动后台处理
        progress_frame.start_task(background_process)

        # 绑定完成事件
        def on_task_complete(event):
            messagebox.showinfo("完成", "所有处理已完成！")
            progress_window.destroy()

        progress_window.bind("<<TaskComplete>>", on_task_complete)

        def on_task_error(event):
            error_msg = event.data
            messagebox.showerror("错误", f"处理过程中发生错误: {error_msg}")

        progress_window.bind("<<TaskError>>", on_task_error)

    except Exception as e:
        messagebox.showerror("错误", f"启动处理时出错: {str(e)}")
```

**Step 3: 提交**

```bash
git add src/ui/ EasyPsych_source_code.py
git commit -m "ux: 优化界面响应性和进度显示"
```

## 第四阶段：测试增强

### 任务 5: 测试覆盖增强

**Files:**
- Create: `tests/test_parsers.py`
- Create: `tests/test_ui_components.py`

**Step 1: 创建解析器测试**

```python
# tests/test_parsers.py
import pytest
import tempfile
import os
import pandas as pd
from docx import Document

# Add project root to path
import sys
sys.path.insert(0, str(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.parser.excel_parser import ExcelParser
from src.parser.csv_parser import CSVParser
from src.parser.word_parser import WordParser

def test_excel_parser():
    """测试Excel解析器"""
    # 创建临时Excel文件
    with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as tmp:
        tmp_path = tmp.name

    # 写入测试数据
    data = {
        '题目ID': [1, 2, 3],
        '题目所属维度': ['维度1', '维度2', '维度1'],
        '题目内容': ['"题目1内容"', '"题目2内容" (R)', '"题目3内容"'],
        '计分标准': ['1-5分计分', '1-7分计分', '1-5分计分']
    }
    df = pd.DataFrame(data)
    df.to_excel(tmp_path, index=False)

    # 测试解析
    parser = ExcelParser()
    result = parser.parse(tmp_path)

    assert len(result['questions']) == 3
    assert len(result['dimensions']) == 2
    assert result['questions'][1]['reverse'] is True
    assert result['metadata']['file_type'] == 'excel'

    # 清理
    os.unlink(tmp_path)

def test_csv_parser():
    """测试CSV解析器"""
    # 创建临时CSV文件
    with tempfile.NamedTemporaryFile(suffix='.csv', delete=False) as tmp:
        tmp.write(b'题目ID,题目所属维度,题目内容,计分标准\n')
        tmp.write(b'1,维度1,"题目1内容",1-5分计分\n')
        tmp.write(b'2,维度2,"题目2内容" (R),1-7分计分\n')
        tmp_path = tmp.name

    # 测试解析
    parser = CSVParser()
    result = parser.parse(tmp_path)

    assert len(result['questions']) == 2
    assert len(result['dimensions']) == 2
    assert result['questions'][1]['reverse'] is True

    # 清理
    os.unlink(tmp_path)

def test_word_parser():
    """测试Word解析器"""
    # 创建临时Word文件
    with tempfile.NamedTemporaryFile(suffix='.docx', delete=False) as tmp:
        tmp_path = tmp.name

    # 创建测试文档
    doc = Document()
    doc.add_paragraph('维度1:')
    doc.add_paragraph('1. "题目1内容"')
    doc.add_paragraph('2. "题目2内容" (R)')
    doc.add_paragraph('\n')
    doc.add_paragraph('维度2:')
    doc.add_paragraph('• "题目3内容"')
    doc.save(tmp_path)

    # 测试解析
    parser = WordParser()
    result = parser.parse(tmp_path)

    assert len(result['questions']) == 3
    assert len(result['dimensions']) == 2
    assert result['questions'][1]['reverse'] is True

    # 清理
    os.unlink(tmp_path)

if __name__ == "__main__":
    pytest.main([__file__, '-v'])
```

**Step 2: 运行解析器测试**

Run: `python -m pytest tests/test_parsers.py -v`
Expected: 所有测试通过

**Step 3: 提交**

```bash
git add tests/test_parsers.py
git commit -m "test: 添加解析器单元测试"
```

---

## 执行说明

**Plan complete and saved to `docs/plans/2026-03-04-system-optimization.md`. Two execution options:**

**1. Subagent-Driven (this session)** - I dispatch fresh subagent per task, review between tasks, fast iteration

**2. Parallel Session (separate)** - Open new session with executing-plans, batch execution with checkpoints

**Which approach?**