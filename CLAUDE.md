# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

EasyPsych 是一个基于大语言模型（LLM）的心理学问卷模拟系统。它支持多种问卷文件格式，自动解析问卷结构，并根据被试的背景数据生成逼真的问卷回答。

## 运行和开发命令

### 运行应用
```bash
python EasyPsych_source_code.py
```

### 安装依赖
```bash
pip install pandas openpyxl python-docx openai tenacity tkinter
```

### 打包应用
```bash
python new_build_app.py
```

或使用 PyInstaller spec 文件：
```bash
pyinstaller QuestionnaireSystematic.spec
```

## 代码架构

### 核心文件结构

- **EasyPsych_source_code.py** - 主应用程序代码
  - GUI 界面（tkinter）
  - 问卷解析逻辑（Excel/CSV/Word）
  - LLM API 调用（阿里云通义千问）
  - 被试背景数据处理
  - 结果生成和保存

- **config.py** - API 配置
  - `DASHSCOPE_API_KEY` - 阿里云 API 密钥
  - `BASE_URL` - API 基础 URL
  - `MODEL_NAME` - 模型名称（默认 qwen-plus）

- **language_config.py** - 多语言配置
  - 支持中文（zh）和英文（en）
  - `get_text(key)` - 获取本地化文本
  - `set_language(lang)` - 设置当前语言

- **settings_manager.py** - 用户设置管理
  - 自动保存/加载用户设置到 `user_settings.json`
  - `load_settings()` - 加载设置
  - `save_settings(settings)` - 保存设置
  - `update_setting(key, value)` - 更新单个设置项

- **new_build_app.py** - 应用打包脚本
  - 自动检查和安装 PyInstaller
  - 清理旧的构建文件
  - 生成独立可执行文件

### 数据流

1. **问卷文件解析** → 标准化问题列表
2. **被试背景文件加载** → 被试信息列表
3. **LLM API 调用** → 模拟问卷回答
4. **结果处理** → 计分和保存

### 关键功能模块

#### 问卷解析
- 支持格式：Excel (.xlsx, .xls)、CSV (.csv)、Word (.docx)
- Excel/CSV 必需列：题目ID、题目所属维度、题目内容、计分标准
- Word 格式：维度标题以冒号结尾，计分规则以 "Coding:" 开头

#### LLM 集成
- 使用 OpenAI 兼容接口调用阿里云通义千问 API
- 支持并发 API 调用（多线程）
- 自动重试机制（指数退避）
- 连续失败检测和终止

#### 评分系统
- 自动识别计分范围（1-5、1-6、1-7 等）
- 反向计分标记识别：(R) 或 (反向)
- 反向计分计算：(最小值 + 最大值) - 原始分数

## 配置说明

### API 配置
在 `config.py` 中配置：
```python
DASHSCOPE_API_KEY = "your-api-key-here"
BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
MODEL_NAME = "qwen-plus"
```

### 运行时参数
- `MAX_TOKENS` - 单次 API 响应最大 token 数（默认 512）
- `TEMPERATURE` - 响应多样性（0-1，默认 0.7）
- `API_RETRY_TIMES` - API 失败重试次数（默认 3）
- `API_RETRY_DELAY` - 初始重试延迟秒数（默认 2）

### 用户设置持久化
所有用户设置自动保存到 `user_settings.json`：
- 语言偏好
- API 配置
- 问卷设置（随机顺序、连续维度限制等）
- 文件路径记忆
- 输出设置

## 开发注意事项

### PyInstaller 兼容性
代码使用 `resource_path()` 函数处理打包后的资源路径：
```python
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)
```

### 多语言支持
使用 `language_config.py` 中的 `get_text(key)` 函数获取本地化文本：
```python
from language_config import get_text
message = get_text("welcome_message")
```

### 错误处理
- API 连续失败超过 5 次会触发致命错误
- 高缺失值（>20%）会弹窗警告用户
- 年龄超出范围会提示用户是否继续

### 并发处理
使用 `concurrent.futures.ThreadPoolExecutor` 进行并发 API 调用，提高处理效率。
