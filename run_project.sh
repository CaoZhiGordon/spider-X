#!/bin/bash

# 项目启动脚本
echo "🚀 启动 X.com 爬虫项目"
echo "========================"

# 激活虚拟环境
echo "📦 激活虚拟环境..."
source .venv/bin/activate

# 检查Python版本
echo "🐍 Python版本: $(python --version)"

# 检查主要依赖
echo "📋 检查依赖包..."
python -c "
import sys
packages = ['selenium', 'httpx', 'loguru', 'openpyxl', 'pydantic', 'tqdm', 'webdriver_manager']
missing = []
for pkg in packages:
    try:
        __import__(pkg)
        print(f'✅ {pkg}')
    except ImportError:
        print(f'❌ {pkg}')
        missing.append(pkg)
if missing:
    print(f'\\n❌ 缺少依赖包: {missing}')
    sys.exit(1)
else:
    print('\\n✅ 所有依赖包已安装')
"

# 检查项目文件
echo ""
echo "📁 检查项目文件..."
if [ -f "src/main.py" ]; then
    echo "✅ src/main.py 存在"
else
    echo "❌ src/main.py 不存在"
    exit 1
fi

if [ -f "data.db" ]; then
    echo "✅ data.db 存在"
else
    echo "⚠️  data.db 不存在（首次运行会创建）"
fi

echo ""
echo "🎯 开始运行爬虫程序..."
echo "========================"

# 运行主程序
python src/main.py

echo ""
echo "✅ 程序执行完成！"
echo "📊 数据已保存到 data.db"
echo ""
echo "要查看数据，可以运行:"
echo "  sqlite3 data.db '.tables'"
echo "  sqlite3 data.db 'SELECT COUNT(*) FROM thread;'"
echo "  sqlite3 data.db 'SELECT COUNT(*) FROM comment;'" 