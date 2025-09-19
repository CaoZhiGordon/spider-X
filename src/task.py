import typing as t
import traceback

import tqdm
import httpx

from data import data_manager
from schema import History, TaskInfo
from x_crawler import XCrawler


def send_notice(content: str) -> None:
    try:
        params = {
            "msg_type": "text",
            "content": {"text": f"通知：{content}"},
        }
        httpx.post(
            url="https://open.feishu.cn/open-apis/bot/v2/hook/05e9f7e5-cfb9-403d-b9c2-9e0d6fdd9829",
            json=params
        )
    except Exception:
        pass


def x_task(task_infos: t.List[TaskInfo]):
    crawler = XCrawler(data_manager)
    for task_info in task_infos:
        tweet_urls = []  # 修复未定义问题
        try:
            crawler.open_site("https://www.x.com", "x", ".x.com", True)
            crawler.query_from_google_from_site(task_info.keyword, "x.com")
            tweet_urls = crawler.get_tweet_urls(task_info.keyword, task_info.need_tweet_number)

            process = tqdm.tqdm(total=len(tweet_urls), desc=f"正在获取 {task_info.keyword} 相关的推文...")
            for url in tweet_urls:
                thread, comments = crawler.get_tweet_content(url, task_info.keyword)
                thread_id = data_manager.insert_thread(thread)
                for comment in comments:
                    comment.thread_id = thread_id
                    data_manager.insert_comment(comment)
                data_manager.insert_history(History(url=url, keyword=task_info.keyword))
                process.update(1)
            process.close()
        except Exception:
            send_notice(f"任务从 x.com 获取 {task_info.need_tweet_number} 个 {task_info.keyword} 相关数据失败：{traceback.format_exc()}")
        finally:
            send_notice(f"任务从 x.com 获取 {task_info.need_tweet_number} 个 {task_info.keyword} 相关数据完成，实际获取 {len(tweet_urls)} 个")
    crawler.close()
