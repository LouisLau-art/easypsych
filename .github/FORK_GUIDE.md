# EasyPsych Fork 指南

## 快速上手：Fork 并重新命名仓库

### 1. 创建 Fork

首先在 GitHub 上创建本仓库的 Fork，然后克隆到本地：

```bash
# 克隆 Fork 的仓库
git clone https://github.com/your-username/Using-LLMs-to-simulate-real-life-participants-answered-questionnaires.git
cd Using-LLMs-to-simulate-real-life-participants-answered-questionnaires

# 设置上游仓库（可选，但建议）
git remote add upstream https://github.com/original-owner/Using-LLMs-to-simulate-real-life-participants-answered-questionnaires.git
```

### 2. 本地仓库重命名

```bash
# 退出当前目录
cd ..

# 重命名本地仓库文件夹
mv Using-LLMs-to-simulate-real-life-participants-answered-questionnaires easypsych
cd easypsych

# 更新远程仓库 URL（使用新的仓库名称）
git remote set-url origin https://github.com/your-username/easypsych.git
```

### 3. 更新项目配置中的名称

#### 修改 `setup.py`（如果存在）：
```python
setup(
    name="easypsych",
    version="1.0.0",
    description="心理学问卷模拟系统",
    # ...其他配置
)
```

#### 修改 `pyproject.toml`（如果存在）：
```toml
[project]
name = "easypsych"
description = "心理学问卷模拟系统"
# ...其他配置
```

#### 修改 README.md：
将所有标题和引用中的旧名称替换为 "EasyPsych"

### 4. 推送到远程仓库

```bash
# 推送所有更改
git add .
git commit -m "chore: 重命名仓库为 easypsych"
git push origin main
```

## 后续维护指南

### 1. 保持与上游仓库同步

```bash
# 获取上游仓库更新
git fetch upstream

# 合并到本地分支
git checkout main
git merge upstream/main

# 解决可能的冲突
# 然后推送
git push origin main
```

### 2. 版本管理

使用语义化版本号（Semantic Versioning）：

```bash
# 打标签
git tag -a v1.0.0 -m "版本 1.0.0 发布"
git push origin v1.0.0
```

### 3. 功能开发流程

```bash
# 创建新功能分支
git checkout -b feature/new-feature

# 开发完成后
git add .
git commit -m "feat: 添加新功能"
git push origin feature/new-feature
```

## CI/CD 配置建议

### GitHub Actions 配置示例

创建 `.github/workflows/python-package.yml`：

```yaml
name: Python package

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  build:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.8", "3.9", "3.10"]

    steps:
    - uses: actions/checkout@v4
    - name: Set up Python ${{ matrix.python-version }}
      uses: actions/setup-python@v5
      with:
        python-version: ${{ matrix.python-version }}
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install flake8 pytest
        if [ -f requirements.txt ]; then pip install -r requirements.txt; fi
    - name: Lint with flake8
      run: |
        flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
        flake8 . --count --exit-zero --max-complexity=10 --max-line-length=127 --statistics
    - name: Test with pytest
      run: |
        pytest tests/ -v
```

## 自定义配置

### 添加个人信息

在仓库根目录创建 `OWNERS` 文件：

```text
John Doe
Email: john.doe@example.com
GitHub: @your-username
```

### 修改代码头部注释

更新所有 Python 文件顶部的版权信息：

```python
"""
EasyPsych - 心理学问卷模拟系统

Copyright (c) 2024 John Doe
Licensed under the GNU General Public License v3.0
"""
```

## 发布到 PyPI

如果想将包发布到 PyPI：

```bash
# 构建包
python setup.py sdist bdist_wheel

# 上传
python -m twine upload dist/*
```

## 常见问题

### Q: 如何处理重命名后的依赖问题？

A: 搜索整个项目中所有引用旧名称的地方：
```bash
grep -r "Using-LLMs-to-simulate-real-life-participants-answered-questionnaires" . --include="*.py" --include="*.md" --include="*.txt"
```

### Q: 如何保持 Fork 与上游同步？

A: 添加上游仓库后可以定期合并上游更新，也可以使用 GitHub UI 的 "Sync fork" 按钮。

### Q: 是否需要保留所有历史提交？

A: 是的，建议保留完整的提交历史。如果需要彻底重命名，可以使用 `git filter-repo` 工具重写历史。

## 联系与支持

如果在 Fork 和重命名过程中遇到问题，欢迎提交 Issue 或联系维护者。

---

**祝你使用愉快！ 🎉**