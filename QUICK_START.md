# 🚀 EasyPsych 快速开始指南

## 📋 前期准备

### 1. 获取API密钥

您需要阿里云通义千问API密钥：

1. 访问 [阿里云通义千问控制台](https://dashscope.aliyun.com/)
2. 注册/登录账号
3. 创建API密钥
4. 记录API密钥（将在配置中使用）

### 2. 安装依赖

```bash
# 安装基础依赖
pip install pandas openpyxl python-docx openai tenacity tkinter

# 可选依赖（拼音转换功能）
pip install pypinyin
```

### 3. 配置API

```bash
# 编辑配置文件
nano config.py
```

填入您的API密钥：
```python
DASHSCOPE_API_KEY = "your-api-key-here"  # 替换为您的API密钥
BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
MODEL_NAME = "qwen-plus"
```

## 🎯 开始分析

### 方式一：图形界面（推荐）

```bash
# 启动GUI
python EasyPsych_source_code.py
```

**操作流程：**

1. **选择语言**
   - 选择 "中文" 并点击确认

2. **阅读许可协议**
   - 查看系统功能介绍
   - 了解文件格式要求
   - 勾选 "我已阅读并同意" 并点击继续

3. **配置API设置**
   - 输入API密钥（或从config.py加载）
   - 选择模型名称（推荐 qwen-plus）
   - 设置单次回答最大token数（推荐 512-1024）

4. **问卷设置**
   - 选择问卷文件：`data/questionnaires/main_questionnaire.docx`
   - 可选项：启用题目随机顺序
   - 设置被试年龄范围（默认 18-75岁）

5. **文件选择**
   - 选择被试背景文件（可选，系统可自动生成）
   - 设置输出目录

6. **开始处理**
   - 点击 "开始运行" 按钮
   - 等待分析完成（时间取决于被试数量和API速度）

### 方式二：命令行自动运行

```bash
# 运行自动化分析脚本
./run_analysis.sh
```

脚本会自动：
1. 创建100个模拟被试数据
2. 运行问卷分析
3. 保存结果到 `data/results/` 目录
4. 记录日志到 `analysis.log`

## 📊 结果解读

### 查看结果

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
    print('=== 分析结果 ===')
    print(f'总被试数: {len(df)}')
    print(f'分析维度: {[col for col in df.columns if col.startswith("维度_")]}')
    print('\n=== 统计信息 ===')
    print(df.describe())
else:
    print('未找到结果文件')
"
```

### 结果文件说明

- `EasyPsych_Results_YYYYMMDD_HHMMSS.xlsx` - 主结果文件
- `missing_values_report.txt` - 缺失值报告（如果有）
- `analysis.log` - 分析运行日志

### 数据字段

| 字段 | 说明 |
|------|------|
| `被试ID` | 被试唯一标识 |
| `性别` | 被试性别 |
| `年龄` | 被试年龄 |
| `题目_*` | 每个题目的原始回答 |
| `得分_*` | 每个题目的标准化得分 |
| `维度_*` | 每个维度的总分 |
| `总分` | 问卷总分 |

## ⚙️ 参数调优

### 提高回答质量

```python
# 在EasyPsych_source_code.py中调整参数
MAX_TOKENS = 1024  # 增加回答长度
TEMPERATURE = 0.8   # 提高回答多样性
```

### 提高分析速度

```python
# 增加并发线程数
MAX_WORKERS = 10    # 默认5，可根据API限额调整

# 减少重试延迟
API_RETRY_DELAY = 1  # 初始重试延迟（秒）
```

### 调整问卷设置

```python
# 题目随机顺序
RANDOMIZE_QUESTIONS = True
MAX_CONSECUTIVE_SAME_DIM = 2  # 最大连续同维度题目数
```

## 🐛 常见问题

### 1. API调用失败

**解决方案：**
- 检查API密钥是否正确
- 确认API额度是否充足
- 检查网络连接和代理设置
- 尝试更换模型（qwen-turbo/qwen-plus）

### 2. 问卷解析错误

**解决方案：**
- 检查Word文档格式是否规范
- 确保维度标题以冒号结尾（如"社交互动:"）
- 确保题目格式正确（如"1. "春节期间你最常使用的社交平台是？""）
- 检查问卷中是否有特殊字符或损坏的格式

### 3. 被试数据处理错误

**解决方案：**
- 确保Excel文件包含必填列：被试ID、年龄、性别
- 检查年龄数据是否为有效数字
- 处理缺失值（系统会自动填充"不适用"）

### 4. 结果保存失败

**解决方案：**
- 检查输出目录是否有写入权限
- 确保磁盘空间充足
- 尝试更换输出路径

## 📈 性能优化建议

### 针对大量被试

```bash
# 分批次处理
python -c "
import pandas as pd
from pathlib import Path

# 读取被试数据
df = pd.read_excel('data/subjects/large_subjects.xlsx')

# 分为10个批次
batches = np.array_split(df, 10)

for i, batch in enumerate(batches):
    batch_path = Path(f'data/subjects/batch_{i+1}.xlsx')
    batch.to_excel(batch_path, index=False)
    print(f'批次 {i+1} 已保存')
```

### 提高API效率

```python
# 使用更大的模型减少重试
MODEL_NAME = "qwen-plus"  # 相比qwen-turbo更稳定

# 调整温度参数减少无用回答
TEMPERATURE = 0.6  # 稍微降低随机性提高稳定性
```

## 📚 高级功能

### 自定义提示词模板

```bash
# 创建自定义提示词模板
nano src/prompt_templates/custom.tpl
```

编辑提示词模板：
```
你是一位心理学研究被试，需要根据以下背景信息回答问卷：

{background_info}

请按照以下要求回答问卷：
1. 根据你的身份背景真实回答
2. 不要使用专业术语，使用口语化表达
3. 回答要符合你的年龄和职业特点
4. 直接回答选项或简短描述，不需要解释

问卷题目：
{questions}
```

### 批量处理多个问卷

```bash
# 创建批量处理脚本
nano batch_process.py
```

编写批量处理代码：
```python
import os
import subprocess

questionnaires = [
    'data/questionnaires/questionnaire1.docx',
    'data/questionnaires/questionnaire2.docx',
    # 添加更多问卷
]

for q in questionnaires:
    print(f'处理问卷：{q}')
    subprocess.run([
        'python', 'EasyPsych_source_code.py',
        '--questionnaire', q,
        '--output', f'data/results/{os.path.basename(q)}_results'
    ])
```

## 📞 技术支持

遇到问题时：

1. 查看日志文件：`analysis.log`
2. 检查错误信息和提示
3. 查看 `ANALYSIS_PLAN.md` 详细指南
4. 提交Issue到GitHub仓库
5. 联系技术支持人员

## 🎉 恭喜！

你已经完成了EasyPsych的初始配置和第一次问卷分析。根据需求，你可以：
- 调整参数优化分析结果
- 导入真实被试数据进行更深入的分析
- 扩展系统功能以满足特定需求
- 将分析结果应用到你的研究中

祝你使用愉快！ 🚀