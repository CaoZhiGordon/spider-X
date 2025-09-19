#!/bin/bash

# 激活虚拟环境
source .venv/bin/activate

# 显示Python版本和已安装的包
echo "=== 虚拟环境信息 ==="
echo "Python版本: $(python --version)"
echo "虚拟环境路径: $(which python)"
echo ""

# 显示已安装的主要依赖
echo "=== 主要依赖包 ==="
uv pip list | grep -E "(selenium|httpx|loguru|openpyxl|pydantic|tqdm|webdriver-manager)"
echo ""

# 检查项目文件
echo "=== 项目文件检查 ==="
if [ -f "src/main.py" ]; then
    echo "✅ src/main.py 存在"
else
    echo "❌ src/main.py 不存在"
fi

if [ -f "data.db" ]; then
    echo "✅ data.db 存在"
else
    echo "❌ data.db 不存在"
fi

echo ""
echo "=== 虚拟环境已激活 ==="
echo "现在可以运行项目了！"
echo "使用命令: python src/main.py"
echo ""
echo "要退出虚拟环境，请运行: deactivate" 