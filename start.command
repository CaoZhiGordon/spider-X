#!/bin/bash

# 获取脚本所在目录
cd "$(dirname "$0")"

# 激活虚拟环境
source venv/bin/activate

# 运行主程序
python3 src/main.py

# 保持终端窗口打开
echo "程序执行完成，按任意键关闭..."
read -n 1 