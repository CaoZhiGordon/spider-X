import openpyxl
import time
import os

from task import x_task
from const import ROOT_PATH
from schema import TaskInfo


def wait_for_login():
    """等待用户登录 Google 和 X.com"""
    print("=" * 60)
    print("🔐 登录准备阶段")
    print("=" * 60)
    print("程序即将启动浏览器，请按照以下步骤操作：")
    print()
    print("1. 程序会先打开 X.com，请手动登录您的 X 账号")
    print("2. 然后程序会打开 Google，请手动登录您的 Google 账号")
    print("3. 登录完成后，程序将自动开始爬取任务")
    print()
    
    # 检查是否跳过登录等待
    skip_login = os.getenv('SKIP_LOGIN_WAIT', '').lower() in ('true', '1', 'yes')
    if skip_login:
        print("⚠️  检测到 SKIP_LOGIN_WAIT 环境变量，跳过登录等待")
        return
    
    print("⏰ 程序将在 5 秒后启动浏览器...")
    for i in range(5, 0, -1):
        print(f"   {i}...")
        time.sleep(1)
    
    print()
    print("🚀 浏览器启动中，请准备登录...")
    print("=" * 60)

def main():
    # 等待用户登录
    wait_for_login()
    
    task_file = ROOT_PATH / "task.xlsx"
    workbook = openpyxl.load_workbook(task_file, read_only=True)
    worksheet = workbook.active
    task_infos = []
    for row in worksheet.iter_rows(min_row=2):
        keyword = str(row[0].value)
        need_tweet_number = int(row[1].value)
        task_info = TaskInfo(keyword=keyword, need_tweet_number=need_tweet_number)
        task_infos.append(task_info)
    x_task(task_infos)


if __name__ == "__main__":
    main()
