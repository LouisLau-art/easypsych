# EasyPsych 仓库重命名完全指南

## 📋 概述

这份指南会带你完成将仓库从长名称 "Using-LLMs-to-simulate-real-life-participants-answered-questionnaires" 重命名为简洁的 "easypsych" 的完整过程。

## 🚀 快速方式：一键脚本

我们提供了自动化脚本，可以自动完成所有重命名步骤：

```bash
# 运行自动化重命名脚本
./RENAME_SCRIPT.sh
```

脚本会自动完成以下操作：
- ✅ 重命名本地目录
- ✅ 更新远程仓库 URL
- ✅ 更新 README.md
- ✅ 更新所有项目配置文件
- ✅ 更新 Python 文件中的注释
- ✅ 创建重命名提交

## 🛠️ 手动步骤

如果你更喜欢手动控制每个步骤，可以按照以下流程操作：

### 1. 准备工作

```bash
# 克隆仓库（如果还没克隆）
git clone https://github.com/your-username/old-repo-name.git

# 进入仓库目录
cd old-repo-name

# 创建分支（可选，但建议）
git checkout -b rename-to-easypsych
```

### 2. 重命名本地仓库

```bash
# 退出当前目录
cd ..

# 重命名本地仓库文件夹
mv Using-LLMs-to-simulate-real-life-participants-answered-questionnaires easypsych
cd easypsych

# 更新远程仓库 URL
git remote set-url origin https://github.com/your-username/easypsych.git
```

### 3. 更新项目文件

#### 更新 README.md

```bash
# 替换所有旧名称
sed -i 's/Using-LLMs-to-simulate-real-life-participants-answered-questionnaires/easypsych/g' README.md

# 更新项目标题
sed -i '1c# EasyPsych' README.md
```

#### 更新配置文件

```bash
# 更新 spec 文件（如果存在）
sed -i 's/name="QuestionnaireSystem"/name="EasyPsych"/g' QuestionnaireSystem.spec

# 更新其他配置文件
grep -r "Using-LLMs-to-simulate-real-life-participants-answered-questionnaires" . --include="*.py" --include="*.md" --include="*.txt"
```

### 4. 检查和提交

```bash
# 检查所有更改
git status

# 添加所有更改
git add .

# 创建提交
git commit -m "chore: 仓库重命名为 easypsych"
```

### 5. 推送到远程仓库

```bash
# 推送到远程分支
git push origin rename-to-easypsych
```

## 🌐 GitHub 端配置

### 1. 修改仓库显示名称

1. 访问 GitHub 仓库
2. 点击 `Settings`（设置）标签
3. 在 `Repository name` 字段中输入 `easypsych`
4. 点击 `Rename` 按钮确认

### 2. 设置默认分支

```bash
# 将本地分支重命名为 main
git branch -m main

# 推送到远程仓库
git push origin main
```

然后在 GitHub Settings -> Branches 中设置 main 为默认分支。

## 📦 发布准备

### 1. 更新 PyPI 配置（如果需要）

如果计划发布到 PyPI，更新 `setup.py`：

```python
setup(
    name="easypsych",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="心理学问卷模拟系统",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/your-username/easypsych",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: GNU General Public License v3 (GPLv3)",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
)
```

### 2. 创建版本标签

```bash
# 创建版本标签
git tag -a v1.0.0 -m "Version 1.0.0"

# 推送到远程
git push origin v1.0.0
```

## 🔄 重命名后维护

### 1. 保持与上游同步

```bash
# 添加上游仓库（如果是 Fork 的）
git remote add upstream https://github.com/original-owner/easypsych.git

# 同步更新
git fetch upstream
git checkout main
git merge upstream/main
```

### 2. 修复可能的问题

```bash
# 查找并修复所有遗漏的旧名称引用
grep -r "Using-LLMs-to-simulate-real-life-participants-answered-questionnaires" . --include="*.py" --include="*.md" --include="*.txt"

# 检查 GitHub Actions 配置
ls -la .github/workflows/
```

## 🎯 最佳实践

### 1. 通信

- 在 README 中说明重命名历史
- 通知所有贡献者关于重命名的信息
- 在 Releases 中发布重命名公告

### 2. 向后兼容

```bash
# 创建重定向脚本
cat > redirect.py << 'EOF'
"""
仓库重定向通知
本仓库已重命名为 easypsych
请更新您的克隆地址：
git remote set-url origin https://github.com/your-username/easypsych.git
"""
print("⚠️ 仓库已重命名为 easypsych ⚠️")
print("请更新您的克隆地址：")
print("git remote set-url origin https://github.com/your-username/easypsych.git")
EOF
```

### 3. 文档更新

- 更新所有文档中的仓库链接
- 修改 API 文档中的引用
- 更新 issue 模板和贡献指南

## 🐛 常见问题

### Q: 如何处理已经克隆了旧仓库的用户？

A: 提供更新指南：
```bash
cd old-repo-name
git remote set-url origin https://github.com/your-username/easypsych.git
git fetch origin
git branch -u origin/main main
```

### Q: 重命名后链接会失效吗？

A: GitHub 会自动重定向旧的仓库链接，但建议更新所有外部引用。

### Q: 如何重命名后保持提交历史？

A: 本指南中的方法都会完整保留所有提交历史。

### Q: 对于大型仓库，重命名会影响性能吗？

A: 不会，重命名只是元数据更改，不影响仓库内容。

## 📞 支持

如果在重命名过程中遇到任何问题：

1. 查看 [GitHub Fork 指南](./.github/FORK_GUIDE.md)
2. 提交 Issue 到仓库
3. 联系仓库维护者

---

**Happy Coding! 🎉**