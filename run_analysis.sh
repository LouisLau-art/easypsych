#!/bin/bash

# EasyPsych 问卷分析运行脚本

set -euo pipefail

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== EasyPsych 问卷分析 ===${NC}"
echo ""

# 检查 Python 环境
if ! command -v python &> /dev/null; then
    echo -e "${RED}错误：Python 未安装${NC}"
    exit 1
fi

# 检查问卷文件
if [ ! -f "data/questionnaires/main_questionnaire.docx" ]; then
    echo -e "${RED}错误：主问卷文件不存在${NC}"
    exit 1
fi

# 创建模拟被试数据
echo -e "${GREEN}1. 创建模拟被试数据...${NC}"
python - <<'PY'
import pandas as pd
import numpy as np
from pathlib import Path

rng = np.random.default_rng()
num_subjects = 1000
current_year = 2026

birth_years = rng.integers(1990, 2011, size=num_subjects)
ages = current_year - birth_years

def choose_education(age):
    eligible = []
    if age >= 16:
        eligible.append(('高中及以下', 0.25))
    if age >= 18:
        eligible.append(('专科', 0.25))
    if age >= 22:
        eligible.append(('本科', 0.35))
    if age >= 24:
        eligible.append(('硕士及以上', 0.15))
    labels = [x[0] for x in eligible]
    weights = np.array([x[1] for x in eligible], dtype=float)
    weights = weights / weights.sum()
    return str(rng.choice(labels, p=weights))

def choose_occupation(age):
    if age <= 21:
        return str(rng.choice(['学生', '企业职员', '自由职业者'], p=[0.75, 0.15, 0.10]))
    if age <= 26:
        return str(rng.choice(['学生', '企业职员', '自由职业者', '其他'], p=[0.35, 0.40, 0.20, 0.05]))
    return str(rng.choice(['企业职员', '自由职业者', '其他', '学生'], p=[0.55, 0.25, 0.15, 0.05]))

educations = [choose_education(int(a)) for a in ages]
occupations = [choose_occupation(int(a)) for a in ages]

data = {
    '被试ID': range(1, num_subjects + 1),
    '出生年份': birth_years,
    '年龄': ages,
    '性别': rng.choice(['男', '女'], size=num_subjects, p=[0.48, 0.52]),
    '教育程度': educations,
    '职业': occupations,
    '户籍所在地': rng.choice(['一线/新一线城市', '二三线城市', '乡镇及农村'], size=num_subjects, p=[0.30, 0.45, 0.25])
}

df = pd.DataFrame(data)

# 保存到数据目录
output_path = Path('data/subjects/sample_subjects.xlsx')
output_path.parent.mkdir(parents=True, exist_ok=True)
df.to_excel(output_path, index=False)

print(f"✓ 已创建 {num_subjects} 个模拟被试数据")
print(f"✓ 出生年份范围: {df['出生年份'].min()}-{df['出生年份'].max()}")
print(f"✓ 年龄范围: {df['年龄'].min()}-{df['年龄'].max()}")
PY

# 运行主程序
echo -e "\n${GREEN}2. 开始问卷分析...${NC}"
echo -e "${YELLOW}当前分析的问卷：春节‘数字守岁’与‘现实围炉’行为调研问卷${NC}"
echo ""

# 启动EasyPsych主程序
python EasyPsych_source_code.py 2>&1 | tee -a analysis.log

echo -e "\n${GREEN}=== 分析完成 ===${NC}"
echo ""
echo -e "${GREEN}结果文件已保存到 data/results/ 目录${NC}"
echo -e "${GREEN}日志文件: analysis.log${NC}"
echo ""

echo -e "${YELLOW}下一步建议：${NC}"
echo -e "1. 查看 results 目录下的分析结果"
echo -e "2. 根据实际需求修改模拟参数"
echo -e "3. 导入真实的被试数据进行分析"
echo -e "4. 调整LLM提示词以优化回答质量"
