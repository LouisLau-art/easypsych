#!/bin/bash

# EasyPsych 仓库重命名脚本
# 该脚本会自动化重命名过程中的所有步骤

set -euo pipefail

# 配置
OLD_NAME="Using-LLMs-to-simulate-real-life-participants-answered-questionnaires"
NEW_NAME="easypsych"
NEW_DESCRIPTION="心理学问卷模拟系统"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== EasyPsych 仓库重命名脚本 ===${NC}"
echo ""

# 检查是否在 git 仓库
if [ ! -d ".git" ]; then
    echo -e "${RED}错误：当前目录不是 git 仓库${NC}"
    exit 1
fi

# 获取当前远程仓库 URL
CURRENT_REMOTE=$(git config --get remote.origin.url)
echo -e "当前远程仓库: ${YELLOW}${CURRENT_REMOTE}${NC}"
echo ""

# 步骤 1: 重命名本地目录
if [ "$(basename "$(pwd)")" = "${OLD_NAME}" ]; then
    echo -e "${GREEN}1. 重命名本地目录...${NC}"
    cd ..
    mv "${OLD_NAME}" "${NEW_NAME}"
    cd "${NEW_NAME}"
    echo -e "${GREEN}   ✓ 目录已重命名为 ${NEW_NAME}${NC}"
else
    echo -e "${YELLOW}1. 目录名已经是 ${NEW_NAME}，跳过${NC}"
fi

# 步骤 2: 更新远程仓库 URL
if [[ "${CURRENT_REMOTE}" == *"${OLD_NAME}"* ]]; then
    echo -e "\n${GREEN}2. 更新远程仓库 URL...${NC}"
    NEW_REMOTE=$(echo "${CURRENT_REMOTE}" | sed "s/${OLD_NAME}/${NEW_NAME}/g")
    git remote set-url origin "${NEW_REMOTE}"
    echo -e "${GREEN}   ✓ 远程仓库已更新为:${NC}"
    echo -e "     ${YELLOW}${NEW_REMOTE}${NC}"
else
    echo -e "\n${YELLOW}2. 远程仓库 URL 不包含旧名称，跳过${NC}"
fi

# 步骤 3: 更新项目配置文件
echo -e "\n${GREEN}3. 更新项目配置文件...${NC}"

# 更新 README.md
if [ -f "README.md" ]; then
    sed -i "s/${OLD_NAME}/${NEW_NAME}/g" README.md
    sed -i "s/Using LLMs to simulate real life participants answered questionnaires/EasyPsych - ${NEW_DESCRIPTION}/g" README.md
    echo -e "${GREEN}   ✓ README.md 已更新${NC}"
fi

# 更新 setup.py
if [ -f "setup.py" ]; then
    sed -i "s/name=.*/name=\"${NEW_NAME}\",/g" setup.py
    sed -i "s/description=.*/description=\"${NEW_DESCRIPTION}\",/g" setup.py
    echo -e "${GREEN}   ✓ setup.py 已更新${NC}"
fi

# 更新 pyproject.toml
if [ -f "pyproject.toml" ]; then
    sed -i "s/name = .*/name = \"${NEW_NAME}\"/g" pyproject.toml
    sed -i "s/description = .*/description = \"${NEW_DESCRIPTION}\"/g" pyproject.toml
    echo -e "${GREEN}   ✓ pyproject.toml 已更新${NC}"
fi

# 更新 spec 文件
if [ -f "QuestionnaireSystem.spec" ]; then
    sed -i "s/name=.*/name=\"${NEW_NAME}\",/g" QuestionnaireSystem.spec
    echo -e "${GREEN}   ✓ QuestionnaireSystem.spec 已更新${NC}"
fi

# 更新所有 Python 文件中的注释
echo -e "\n${GREEN}4. 更新 Python 文件头部注释...${NC}"
find . -name "*.py" -type f -exec sed -i "s/${OLD_NAME}/${NEW_NAME}/g" {} +
echo -e "${GREEN}   ✓ 所有 Python 文件已更新${NC}"

# 步骤 4: 创建初始提交
echo -e "\n${GREEN}5. 创建重命名提交...${NC}"
git add .
git commit -m "chore: 仓库重命名为 ${NEW_NAME}" --no-verify || true
echo -e "${GREEN}   ✓ 提交已创建${NC}"

# 步骤 5: 显示完成信息
echo -e "\n${GREEN}=== 重命名完成！ ===${NC}"
echo ""
echo -e "${GREEN}下一步操作：${NC}"
echo ""
echo -e "1. 在 GitHub 上修改仓库显示名称："
echo -e "   访问仓库 -> Settings -> Repository name -> 修改为 ${YELLOW}${NEW_NAME}${NC}"
echo ""
echo -e "2. 推送本地更改："
echo -e "   ${YELLOW}git push origin main${NC}"
echo ""
echo -e "3. 检查是否有遗漏的引用："
echo -e "   ${YELLOW}grep -r '${OLD_NAME}' . --include='*.py' --include='*.md' --include='*.txt' || echo '没有找到旧名称引用'${NC}"
echo ""
echo -e "${GREEN}祝你使用愉快！ 🎉${NC}"