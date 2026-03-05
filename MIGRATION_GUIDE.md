# 迁移指南：从阿里云到火山引擎

## 📋 迁移概述

本指南帮助您将 EasyPsych 从阿里云通义千问 API 迁移到火山引擎方舟 API。

## 🚀 快速迁移

### 1. 安装依赖

确保已安装所有必要的依赖：

```bash
pip install requests tenacity python-dotenv
```

### 2. 配置环境变量

创建 `.env` 文件：

```env
# 火山引擎API配置
VOLC_API_KEY=your-volcengine-api-key
VOLC_API_URL=https://ark.cn-beijing.volces.com/api/v3/chat/completions
VOLC_MODEL_NAME=doubao-seed-1.8
```

### 3. 使用新的API调用方式

替换原有的 API 调用代码：

```python
# 原代码
import dashscope
from dashscope import Generation

# 新代码
from llm_volcengine import VolcEngineLLM

llm = VolcEngineLLM()
messages = [
    {'role': 'user', 'content': '你好'}
]
result = llm.chat_completion(messages)
```

## ⚙️ 配置详解

### 配置文件对比

| 阿里云配置 | 火山引擎配置 | 说明 |
|---------|---------|-----|
| `dashscope.api_key` | `DASHSCOPE_API_KEY` | API密钥 |
| `Generation.call()` | `chat_completion()` | 核心调用函数 |
| `model` 参数 | `model` 参数 | 模型名称 |
| `max_length` | `max_tokens` | 生成长度限制 |
| `temperature` | `temperature` | 生成温度 |
| `top_p` | `top_p` | 核采样参数 |

### 支持的模型列表

| 模型名称 | 说明 |
|---------|-----|
| `doubao-seed-1-8-251228` | 豆包种子模型 |
| `doubao-seed-1-6-251015` | 豆包种子模型旧版本 |
| `glm-4-7-251222` | GLM-4 模型 |
| `kimi-k2-thinking-251104` | Kimi 思考模型 |
| `doubao-seed-code-preview-251028` | 豆包代码预览模型 |
| `deepseek-v3-2-251201` | DeepSeek 模型 |
| `deepseek-v3-1-terminus` | DeepSeek 终结版模型 |
| `deepseek-r1-250528` | DeepSeek R1 模型 |

## 🔄 代码迁移示例

### 示例1：简单对话

```python
# 原阿里云代码
import dashscope
from dashscope import Generation
from dashscope.api_entities.dashscope_response import Role

dashscope.api_key = 'your-api-key'
response = Generation.call(
    model='qwen-plus',
    messages=[{'role': Role.USER, 'content': '你好'}]
)
print(response.output.choices[0].message.content)

# 新火山引擎代码
from llm_volcengine import VolcEngineLLM

llm = VolcEngineLLM()
result = llm.chat_completion([
    {'role': 'user', 'content': '你好'}
])
print(result['content'])
```

### 示例2：多轮对话

```python
# 原阿里云代码
response = Generation.call(
    model='qwen-plus',
    messages=[
        {'role': Role.USER, 'content': '你好，我叫张三'},
        {'role': Role.ASSISTANT, 'content': '你好张三，有什么可以帮你的？'},
        {'role': Role.USER, 'content': '我想了解一下心理学知识'}
    ]
)

# 新火山引擎代码
result = llm.chat_completion([
    {'role': 'user', 'content': '你好，我叫张三'},
    {'role': 'assistant', 'content': '你好张三，有什么可以帮你的？'},
    {'role': 'user', 'content': '我想了解一下心理学知识'}
])
```

## 📊 模型池使用

火山引擎版本支持多模型轮询和负载均衡：

```python
from llm_model_pool import ModelPool, PooledLLMClient

# 创建模型池
pool = ModelPool()

# 创建带模型池的客户端
client = PooledLLMClient(pool)

# 发起请求，系统会自动选择合适的模型
result = client.chat_completion([
    {'role': 'user', 'content': '你好'}
])

print(f"响应内容: {result['content']}")
print(f"使用模型: {result['model_used']}")
print(f"尝试次数: {result['attempt_number']}")
```

## 🔍 调试和错误处理

### 错误处理对比

```python
# 原代码
from dashscope.api_entities.dashscope_response import GenerationResponse

try:
    response = Generation.call(model='qwen-plus', messages=messages)
    if response.status_code == 200:
        print(response.output.choices[0].message.content)
    else:
        print(f'Error: {response.code}, {response.message}')
except Exception as e:
    print(f'Exception: {e}')

# 新代码
try:
    result = llm.chat_completion(messages)
    print(result['content'])
except requests.exceptions.RequestException as e:
    print(f'网络错误: {e}')
except ValueError as e:
    print(f'数据错误: {e}')
except Exception as e:
    print(f'其他错误: {e}')
```

### 日志和监控

```python
import logging
logging.basicConfig(level=logging.INFO)

# 记录详细日志
logger = logging.getLogger(__name__)

# 获取模型统计信息
stats = pool.get_model_stats()
for model_name, stat in stats.items():
    logger.info(f"模型 {model_name} 状态: {stat['healthy']}, 成功率: {stat['success_rate']:.1%}")
```

## 📈 性能优化建议

### 批量处理

```python
from llm_volcengine import VolcEngineLLM

llm = VolcEngineLLM()

# 批量处理多个请求
prompts = [
    '请解释心理学ABC理论',
    '请说明情绪管理的技巧',
    '请描述认知行为疗法的应用'
]

results = llm.batch_generate(prompts)
for result, error in results:
    if result:
        print(f"成功: {result['content']}")
    else:
        print(f"失败: {error}")
```

### 并发处理

```python
from concurrent.futures import ThreadPoolExecutor

# 使用并发处理提高效率
with ThreadPoolExecutor(max_workers=5) as executor:
    futures = [
        executor.submit(llm.generate_response, prompt)
        for prompt in prompts
    ]

for future in futures:
    result = future.result()
    print(result['content'])
```

## 🔄 迁移后的验证

### 验证步骤

1. **API密钥验证**：确保API密钥有效
2. **简单对话验证**：测试基本对话功能
3. **复杂请求验证**：测试带参数的复杂请求
4. **批量处理验证**：测试批量生成功能
5. **并发性能验证**：测试多线程并发处理

### 验证脚本

```python
from llm_volcengine import VolcEngineLLM
from llm_model_pool import ModelPool, PooledLLMClient

def validate_api_key():
    """验证API密钥"""
    llm = VolcEngineLLM()
    success, message = llm.validate_api_key()
    return success, message

def validate_simple_conversation():
    """验证简单对话"""
    llm = VolcEngineLLM()
    messages = [
        {'role': 'user', 'content': '你好，请说一句话'}
    ]
    try:
        result = llm.chat_completion(messages)
        return True, result.get('content')
    except Exception as e:
        return False, str(e)

def validate_model_pool():
    """验证模型池"""
    pool = ModelPool()
    client = PooledLLMClient(pool)
    try:
        messages = [
            {'role': 'user', 'content': '模型池测试'}
        ]
        result = client.chat_completion(messages)
        return True, result.get('model_used'), result.get('content')
    except Exception as e:
        return False, None, str(e)

# 运行验证
print("=== 开始迁移验证 ===\n")

print("1. API密钥验证:")
success, message = validate_api_key()
print(f"   结果: {'✅' if success else '❌'}")
print(f"   消息: {message}")

print("\n2. 简单对话验证:")
success, content = validate_simple_conversation()
print(f"   结果: {'✅' if success else '❌'}")
print(f"   响应: {content}")

print("\n3. 模型池验证:")
success, model_used, content = validate_model_pool()
print(f"   结果: {'✅' if success else '❌'}")
print(f"   使用模型: {model_used}")
print(f"   响应: {content}")
```

## ❗ 常见问题

### 问题1: API密钥错误

**错误信息**："invalid api key"

**解决方案**：
1. 检查API密钥是否正确
2. 确保API密钥在火山引擎控制台已启用
3. 确认密钥没有过期

### 问题2: 模型不可用

**错误信息**："model not found"

**解决方案**：
1. 检查模型名称是否正确
2. 确认已在火山引擎控制台开通该模型
3. 查看模型文档确认支持的地域

### 问题3: 请求超时

**错误信息**："timeout"

**解决方案**：
1. 增加超时时间设置
2. 检查网络连接
3. 考虑使用模型池提高稳定性

### 问题4: 响应格式不同

**错误信息**："key error"或属性不存在

**解决方案**：
1. 参考文档了解新的响应格式
2. 使用try-catch处理可能的格式变化
3. 逐步迁移，避免大规模一次性替换

## 📞 技术支持

迁移过程中遇到问题，可以：

1. 查看官方文档：[火山引擎方舟API文档](https://www.volcengine.com/docs/82379/1330310)
2. 联系技术支持：通过火山引擎控制台提交工单
3. 查看示例代码：参考本项目的示例实现

## 🎉 迁移完成

恭喜您完成从阿里云到火山引擎的API迁移！新的API提供了：

✅ 更丰富的模型选择
✅ 更强大的负载均衡能力
✅ 更完善的错误处理机制
✅ 更灵活的部署方式

祝您使用愉快！ 🚀