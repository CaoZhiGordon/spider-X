#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import subprocess
import platform

def main():
    print("=== 爬虫程序启动器 ===")
    
    # 获取脚本所在目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # 检查虚拟环境
    venv_path = os.path.join(script_dir, "venv")
    if not os.path.exists(venv_path):
        print("❌ 错误：虚拟环境不存在")
        print("请先创建虚拟环境：python3 -m venv venv")
        input("按回车键退出...")
        return
    
    # 检查主程序文件
    main_file = os.path.join(script_dir, "src", "main.py")
    if not os.path.exists(main_file):
        print("❌ 错误：主程序文件不存在")
        input("按回车键退出...")
        return
    
    # 构建Python解释器路径
    if platform.system() == "Windows":
        python_exe = os.path.join(venv_path, "Scripts", "python.exe")
    else:
        python_exe = os.path.join(venv_path, "bin", "python3")
    
    if not os.path.exists(python_exe):
        print("❌ 错误：虚拟环境中的Python解释器不存在")
        input("按回车键退出...")
        return
    
    print("✅ 虚拟环境检查通过")
    print("🚀 启动爬虫程序...")
    print("-" * 40)
    
    try:
        # 运行主程序
        result = subprocess.run([python_exe, main_file], 
                              cwd=script_dir,
                              check=False)
        
        print("-" * 40)
        if result.returncode == 0:
            print("✅ 程序执行完成")
        else:
            print(f"⚠️  程序退出，返回码：{result.returncode}")
            
    except Exception as e:
        print(f"❌ 运行出错：{e}")
    
    print("\n按回车键退出...")
    input()

if __name__ == "__main__":
    main() 