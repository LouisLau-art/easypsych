# EasyPsych 问卷分析执行计划

## 🎯 任务目标

针对 **春节“数字守岁”与“现实围炉”行为调研问卷** 进行完整的模拟分析流程，从问卷解析到生成真实的模拟回答。

## 📋 执行步骤

### 第一步：环境准备

```bash
# 1. 检查Python环境
python --version

# 2. 安装依赖（如果需要）
pip install -r requirements.txt  # 如果存在requirements.txt

# 3. 验证依赖是否已安装
pip list | grep -E '(pandas|openpyxl|python-docx|openai|tenacity|tkinter)'
```

### 第二步：数据准备

```bash
# 1. 检查问卷文件是否存在
ls -la data/questionnaires/

# 2. 查看问卷内容（可选）
python -c "
from docx import Document
doc = Document('data/questionnaires/main_questionnaire.docx')
for i, para in enumerate(doc.paragraphs[:20]):
    print(f'{i+1}: {para.text}')
print('...')
"
```

### 第三步：配置设置

1. **配置API密钥**：
   ```bash
   # 编辑config.py文件
   nano config.py
   ```
   填入您的阿里云通义千问API密钥：
   ```python
   DASHSCOPE_API_KEY = "your-api-key-here"
   BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
   MODEL_NAME = "qwen-plus"
   ```

2. **调整运行参数**（可选）：
   - `MAX_TOKENS = 512`：单次回答最大token数
   - `TEMPERATURE = 0.7`：回答随机性（0-1）
   - `API_RETRY_TIMES = 3`：API重试次数

### 第四步：运行分析

#### 方式一：使用图形界面（推荐）
```bash
python EasyPsych_source_code.py
```

**GUI操作流程：**
1. 选择语言（中文）
2. 阅读并同意许可协议
3. 配置API设置
4. 选择问卷文件：`data/questionnaires/main_questionnaire.docx`
5. 选择被试背景文件（可选，或使用系统生成）
6. 设置输出目录
7. 点击“开始运行”

#### 方式二：使用命令行脚本
```bash
# 创建并使用模拟被试数据
./run_analysis.sh
```

### 第五步：监控分析过程

1. **查看进度**：
   - GUI界面会显示实时进度条
   - 控制台会输出详细日志

2. **处理可能的问题**：
   - 如果API调用失败，检查API密钥和网络连接
   - 如果问卷解析失败，检查问卷格式是否符合要求
   - 如果被试数据有问题，调整数据处理逻辑

### 第六步：结果分析

```bash
# 查看结果文件
ls -la data/results/

# 分析结果示例
python -c "
import pandas as pd
import glob

result_files = glob.glob('data/results/*.xlsx')
if result_files:
    df = pd.read_excel(result_files[0])
    print('=== 结果统计 ===')
    print(f'总记录数: {len(df)}')
    print(f'列名: {list(df.columns)[:10]}...')
    print('\n=== 前5条记录 ===')
    print(df.head())
else:
    print('无结果文件找到')
"
```

## 📊 优化建议

### 提高回答质量

1. **调整提示词模板**：
   ```bash
   # 编辑提示词模板
   nano src/prompt_templates/default.tpl
   ```
   优化提示词以提高回答的真实性。

2. **调整模型参数**：
   ```python
   TEMPERATURE = 0.8  # 提高回答多样性
   MAX_TOKENS = 1024  # 增加回答长度
   ```

### 提高分析效率

1. **并行处理**：
   ```python
   # 增加并发线程数
   MAX_WORKERS = 10
   ```

2. **批量处理**：
   ```bash
   # 将大文件分块处理
   python -c "
   import pandas as pd
   chunk_size = 100
   for chunk in pd.read_excel('large_file.xlsx', chunksize=chunk_size):
       process_chunk(chunk)
   "
   ```

## 📝 后续任务

### 1. 结果验证
- 检查模拟回答的质量
- 验证回答是否符合问卷要求
- 统计回答分布情况

### 2. 参数调优
- 调整模型参数以优化回答质量
- 优化提示词模板
- 调整数据处理逻辑

### 3. 扩展功能
- 添加更多LLM模型支持
- 增加数据可视化功能
- 实现结果统计分析

### 4. 文档完善
- 更新使用文档
- 添加示例和教程
- 编写API文档

## 🐛 故障排除

### 常见问题

1. **API调用失败**：
   ```bash
   # 检查API密钥
   python -c "
   from config import DASHSCOPE_API_KEY
   print(f'API密钥已配置: {"是" if DASHSCOPE_API_KEY else "否"}')
   print(f'密钥长度: {len(DASHSCOPE_API_KEY)}')
   "
   ```

2. **问卷解析错误**：
   ```bash
   # 检查问卷格式
   python -c "
   from docx import Document
   doc = Document('data/questionnaires/main_questionnaire.docx')
   paras = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
   print('检查前20行内容：')
   for i, p in enumerate(paras[:20]):
       print(f'{i+1}: {repr(p)}')
   "
   ```

3. **性能问题**：
   ```bash
   # 监控系统资源
   top -p $(pgrep -f python)
   ```

## 📞 支持

如果在分析过程中遇到问题：

1. 查看日志文件：`analysis.log`
2. 检查输出目录中的错误信息
3. 提交Issue到GitHub仓库
4. 联系技术支持

---

**祝你分析顺利！ 🎉**