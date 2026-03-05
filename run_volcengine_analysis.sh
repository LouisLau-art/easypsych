#!/bin/bash

# EasyPsych - 火山引擎分析运行脚本（无交互版本）

set -euo pipefail

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== EasyPsych 火山引擎分析 ===${NC}"
echo ""

# 检查Python环境
if ! command -v python &> /dev/null; then
    echo -e "${RED}错误：Python 未安装${NC}"
    exit 1
fi

# 配置API密钥：环境变量优先，其次配置文件
if [ -z "${VOLC_API_KEY:-}" ]; then
    config_key=$(python - <<'PY'
from config_volcengine import volc_config
print(volc_config.DASHSCOPE_API_KEY.strip())
PY
)
    if [ -n "$config_key" ]; then
        export VOLC_API_KEY="$config_key"
        echo -e "${GREEN}已从 config_volcengine.py 读取 API 密钥${NC}"
    else
        echo -e "${RED}错误：未检测到 VOLC_API_KEY，且 config_volcengine.py 中也未配置密钥${NC}"
        exit 1
    fi
fi

echo -e "${GREEN}1. 创建模拟被试数据...${NC}"
python - <<'PY'
import numpy as np
import pandas as pd
from pathlib import Path

rng = np.random.default_rng()
num_subjects = 1000
current_year = 2026

birth_years = rng.integers(1990, 2011, size=num_subjects)  # 1990-2010（含）
ages = current_year - birth_years
genders = rng.choice(["男", "女"], size=num_subjects, p=[0.48, 0.52])

def choose_education(age: int) -> str:
    # 只允许与年龄匹配的学历层级（避免不可能组合）
    eligible = []
    if age >= 16:
        eligible.append(("高中及以下", 0.25))
    if age >= 18:
        eligible.append(("专科", 0.25))
    if age >= 22:
        eligible.append(("本科", 0.35))
    if age >= 24:
        eligible.append(("硕士及以上", 0.15))

    labels = [x[0] for x in eligible]
    weights = np.array([x[1] for x in eligible], dtype=float)
    weights = weights / weights.sum()
    return str(rng.choice(labels, p=weights))

def choose_occupation(age: int) -> str:
    if age <= 21:
        return str(rng.choice(["学生", "企业职员", "自由职业者"], p=[0.75, 0.15, 0.10]))
    if age <= 26:
        return str(rng.choice(["学生", "企业职员", "自由职业者", "其他"], p=[0.35, 0.40, 0.20, 0.05]))
    return str(rng.choice(["企业职员", "自由职业者", "其他", "学生"], p=[0.55, 0.25, 0.15, 0.05]))

educations = [choose_education(int(a)) for a in ages]
occupations = [choose_occupation(int(a)) for a in ages]
cities = rng.choice(["一线/新一线城市", "二三线城市", "乡镇及农村"], size=num_subjects, p=[0.30, 0.45, 0.25])
is_only_child = rng.choice(["是", "否"], size=num_subjects, p=[0.38, 0.62])
economic_independence = []
for age in ages:
    if age <= 21:
        economic_independence.append(rng.choice(["完全依赖家庭", "部分独立（如兼职、奖学金）", "完全独立"], p=[0.70, 0.25, 0.05]))
    elif age <= 26:
        economic_independence.append(rng.choice(["完全依赖家庭", "部分独立（如兼职、奖学金）", "完全独立"], p=[0.30, 0.45, 0.25]))
    else:
        economic_independence.append(rng.choice(["完全依赖家庭", "部分独立（如兼职、奖学金）", "完全独立"], p=[0.10, 0.35, 0.55]))

data = {
    "被试ID": range(1, num_subjects + 1),
    "出生年份": birth_years,
    "年龄": ages,
    "性别": genders,
    "教育程度": educations,
    "职业": occupations,
    "户籍所在地": cities,
    "是否独生子女": is_only_child,
    "经济独立程度": economic_independence,
}

df = pd.DataFrame(data)
output_path = Path("data/subjects/volc_subjects.xlsx")
output_path.parent.mkdir(parents=True, exist_ok=True)
df.to_excel(output_path, index=False)
print(f"已创建 {num_subjects} 个模拟被试数据: {output_path}")
print(f"出生年份范围: {df['出生年份'].min()}-{df['出生年份'].max()}")
print(f"年龄范围: {df['年龄'].min()}-{df['年龄'].max()}")
print("学历分布:", df["教育程度"].value_counts().to_dict())
PY

echo -e "\n${GREEN}2. 测试模型连接...${NC}"
python - <<'PY'
import os
from config_volcengine import volc_config
from llm_volcengine import VolcEngineLLM

volc_config.DASHSCOPE_API_KEY = os.environ.get("VOLC_API_KEY", volc_config.DASHSCOPE_API_KEY)
llm = VolcEngineLLM()
success, message = llm.validate_api_key()

if success:
    print(f"API密钥验证成功: {message}")
else:
    raise SystemExit(f"API密钥验证失败: {message}")
PY

echo -e "\n${GREEN}3. 测试模型池功能...${NC}"
python - <<'PY'
from llm_model_pool import ModelPool, PooledLLMClient

preferred_models = [
    "doubao-seed-1-8-251228",
    "glm-4-7-251222",
]
pool = ModelPool(model_list=preferred_models)
stats = pool.get_model_stats()
print(f"模型池已初始化，包含 {len(stats)} 个模型")

client = PooledLLMClient(pool)
messages = [{"role": "user", "content": "请用一句话回复：模型池联通正常。"}]
result = client.chat_completion(messages)
print(f"模型池响应成功，使用模型: {result['model_used']}")
print(f"响应片段: {result['content'][:80]}")
PY

echo -e "\n${GREEN}4. 读取问卷并生成示例回答...${NC}"
python - <<'PY'
import pandas as pd
from pathlib import Path
from llm_model_pool import ModelPool, QuestionnairePoolGenerator

preferred_models = [
    "doubao-seed-1-8-251228",
    "glm-4-7-251222",
]
pool = ModelPool(model_list=preferred_models)
generator = QuestionnairePoolGenerator(pool)

questionnaire_path = Path("data/questionnaires/processed_core_questionnaire.xlsx")
if not questionnaire_path.exists():
    raise SystemExit(f"问卷文件不存在: {questionnaire_path}")

subject_path = Path("data/subjects/volc_subjects.xlsx")
if not subject_path.exists():
    raise SystemExit(f"被试文件不存在: {subject_path}")

qdf = pd.read_excel(questionnaire_path)
required_cols = {"题目内容"}
if not required_cols.issubset(set(qdf.columns)):
    raise SystemExit(f"问卷缺少必要列: {required_cols}")

questions = [{"content": row["题目内容"]} for _, row in qdf.iterrows()]
print(f"成功读取问卷，共 {len(questions)} 题")

subjects_df = pd.read_excel(subject_path).head(3)
subjects = subjects_df.to_dict("records")

for i, subject in enumerate(subjects, 1):
    try:
        # 演示时只取前8题，控制响应长度与成本
        result = generator.generate_answers(questions[:8], subject)
        print(f"\n被试 {i} ({subject['性别']}, {subject['年龄']}岁) 使用模型 {result['model_used']}:")
        print(result["content"][:180].replace("\n", " "))
    except Exception as e:
        print(f"被试 {i} 生成失败: {e}")
PY

echo -e "\n${GREEN}=== 分析脚本执行完成 ===${NC}"
echo -e "${YELLOW}说明：完整批量分析建议使用 CLI：python run_cli_batch_analysis.py --subject-limit 1000${NC}"
