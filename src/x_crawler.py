import os
import time
import random
import typing as t

import tqdm
from loguru import logger
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options

from data import DataManager
from const import ROOT_PATH
from schema import Thread, Comment


class XCrawler:
    def __init__(self, data_manager: DataManager):
        # 明确指定 .env 文件路径
        from pathlib import Path
        env_path = Path(__file__).parent.parent / '.env'
        load_dotenv(env_path)
        self.data_manager = data_manager
        self.tabs = {}
        self.driver = None
        self._setup_driver()

    def _setup_driver(self):
        """设置 Chrome 浏览器驱动"""
        chrome_options = Options()
        chrome_options.add_argument("--disable-notifications")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument('--disable-blink-features=AutomationControlled') 
        # chrome_options.add_argument(f"--load-extension={(ROOT_PATH / 'Adblock').absolute()}")

        service = Service()
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.set_window_size(1200, 1000)

    def close(self):
        if self.driver:
            self.driver.quit()

    def random_wait(self, min_seconds=2, max_seconds=4):
        """随机等待一段时间"""
        time.sleep(random.uniform(min_seconds, max_seconds))

    def scroll_to_bottom(self, max_seconds=20):
        """ 将当前页面滚动到底部 """
        start_time = time.time()
        last_height = self.driver.execute_script("return document.documentElement.scrollHeight")

        while True:
            self.driver.execute_script("""
                window.scrollTo({
                    top: document.documentElement.scrollHeight,
                    behavior: 'smooth'
                });
            """)
            self.random_wait()

            new_height = self.driver.execute_script("return document.documentElement.scrollHeight")
            if new_height == last_height:
                break
            last_height = self.driver.execute_script("return document.documentElement.scrollHeight")

            if time.time() - start_time > max_seconds:
                break

    def open_site(self, site_url: str, site_slug: str, site_domain: str, need_cookie: bool = False):
        """ 打开指定站点，如果需要使用 cookie 进行登录 """
        logger.debug(f"{'使用 cookie ' if need_cookie else ''}打开 {site_url}")
        if self.tabs.get(site_slug, None) is not None:
            self.driver.switch_to.window(self.tabs[site_slug])
            return
        self.driver.switch_to.window(self.driver.window_handles[-1])
        self.driver.execute_script(f"window.open('{site_url}', '_blank');")
        self.driver.switch_to.window(self.driver.window_handles[-1])
        self.tabs[site_slug] = self.driver.current_window_handle
        self.random_wait()

        if need_cookie:
            cookie = os.getenv(f"{site_slug.upper()}_COOKIE_STRING", "")
            if not cookie:
                raise ValueError(f"{site_slug.upper()}_COOKIE_STRING 未设置")

            cookie_pairs = cookie.split('; ')
            for pair in cookie_pairs:
                if '=' in pair:
                    name, value = pair.split('=', 1)
                    cookie = {
                        'name': name,
                        'value': value,
                        'domain': site_domain
                    }
                    self.driver.add_cookie(cookie)
        self.driver.refresh()
        self.random_wait()
        
        # 给用户时间登录（仅在首次打开时）
        if site_slug not in getattr(self, '_login_prompted', set()):
            self._login_prompted = getattr(self, '_login_prompted', set())
            self._login_prompted.add(site_slug)
            
            site_name = "X.com" if site_slug == "x" else "Google"
            print(f"\n🔐 请在新打开的 {site_name} 标签页中登录您的账号")
            print("登录完成后，程序将自动继续...")
            
            # 检查是否跳过登录等待
            skip_login = os.getenv('SKIP_LOGIN_WAIT', '').lower() in ('true', '1', 'yes')
            if not skip_login:
                input("按回车键继续...")
            else:
                print("⚠️  跳过登录等待，继续执行...")
                time.sleep(3)  # 给一点时间让页面加载

    def query_from_google_from_site(self, keyword: str, site_url: str):
        """使用 google 搜索在指定站点搜索指定关键词"""
        # search_url = f"https://www.google.com/search?as_sitesearch={site_url}&as_q={keyword}"
        search_url = f"https://www.google.com/search?q=inurl:status intext:{keyword} site:{site_url}"
        self.open_site("https://www.google.com", "google", ".google.com", True)

        # 重新加载搜索页面
        logger.debug(f"使用 google 去 {site_url} 搜索 {keyword}")
        self.driver.switch_to.window(self.tabs["google"])
        self.driver.get(search_url)
        self.random_wait()

    def get_tweet_urls(self, keyword: str, need_tweet_number: int = 10) -> t.List[str]:
        """ 获取指定数量的推文地址 """
        logger.debug(f"目标：获取 {need_tweet_number} 个推特文章地址")
        tweet_urls = []
        history_urls = self.data_manager.get_history_urls(keyword)
        process = tqdm.tqdm(total=need_tweet_number, desc="获取推文地址")
        
        while len(tweet_urls) < need_tweet_number:
            self.driver.switch_to.window(self.tabs["google"])
            # 滚动到页面底部
            self.scroll_to_bottom()

            # 获取所有可能的推文链接
            links = self.driver.find_elements(By.CSS_SELECTOR, "#search a")
            for link in links:
                try:
                    url = link.get_attribute("href")
                    ping = link.get_attribute("ping") or ""
                    # 检查是否为推文链接
                    if url and ("twitter.com" in url or "x.com" in url) and "/status/" in url and "translate.google.com" not in ping:
                        if url not in tweet_urls and url not in history_urls:
                            tweet_urls.append(url)
                            history_urls.append(url)
                            process.update(1)
                            if len(tweet_urls) >= need_tweet_number:
                                break
                except Exception:
                    continue

            # 如果页面已经到底部且获取到的推文数量小于需要的数量，尝试点击"下一页"按钮
            if len(tweet_urls) < need_tweet_number:
                try:
                    next_btn = self.driver.find_element(By.CSS_SELECTOR, "#pnnext")
                    if not next_btn:
                        break
                    self.driver.execute_script("document.querySelector('#pnnext').click();")
                    self.random_wait()
                except Exception:
                    break

        process.close()
        logger.debug(f"实际获取 {len(tweet_urls)} 个推特文章地址")
        return tweet_urls

    def get_user_info(self, element) -> t.Tuple[str, str]:
        """获取用户信息"""
        try:
            user_link = element.find_element(By.CSS_SELECTOR, "a[role='link']")
            user_name = user_link.text
            user_url = user_link.get_attribute("href")
            return user_name, user_url
        except Exception:
            return "", ""

    def check_media(self, element) -> t.Tuple[bool, bool]:
        """检查推文是否包含媒体内容"""
        has_image, has_video = False, False
        
        try:
            # 检查图片
            images = element.find_elements(By.CSS_SELECTOR, "img[alt='Image']")
            has_image = len(images) > 0
            
            # 检查视频
            videos = element.find_elements(By.CSS_SELECTOR, "video")
            has_video = len(videos) > 0
        except Exception:
            pass
        
        return has_image, has_video

    def get_tweet_content(self, url: str, keyword: str) -> t.Tuple[Thread, t.List[Comment]]:
        """获取推文内容和评论"""
        self.driver.switch_to.window(self.tabs["google"])
        self.driver.execute_script(f"window.open('{url}', '_blank');")
        self.driver.switch_to.window(self.driver.window_handles[-1])
        self.random_wait()
        logger.debug(f"保存推文：{url}")

        thread_data = {
            "url": url,
            "keyword": keyword,
            "content": "",
            "user_name": "",
            "user_home": "",
            "has_image": False,
            "has_video": False,
        }
        comment_datas = []

        try:
            # 获取推文内容
            tweet_content = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "article[data-testid='tweet']"))
            )
            if not tweet_content:
                time.sleep(10)
                return self.get_tweet_content(url, keyword)
            
            # 获取用户信息
            thread_data["user_name"], thread_data["user_home"] = self.get_user_info(tweet_content)
            
            # 获取媒体信息
            thread_data["has_image"], thread_data["has_video"] = self.check_media(tweet_content)
            
            # 获取推文内容
            spans = tweet_content.find_elements(By.CSS_SELECTOR, "div[dir='auto'] > span")
            thread_data["content"] = " ".join([span.text for span in spans])

            # 加载所有评论
            self.scroll_to_bottom()

            # 获取评论
            comment_elements = self.driver.find_elements(By.CSS_SELECTOR, "article[data-testid='tweet']")
            for comment in comment_elements[1:]:  # 跳过第一条（原推文）
                try:
                    comment_spans = comment.find_elements(By.CSS_SELECTOR, "div[dir='auto'] > span")
                    comment_text = " ".join([span.text for span in comment_spans])
                    if comment_text:
                        comment_data = {
                            "content": comment_text,
                            "keyword": keyword,
                            "user_name": "",
                            "user_home": "",
                            "has_image": False,
                            "has_video": False,
                            "parent_comment_id": None,
                            "comment_level": 1
                        }
                        comment_data["user_name"], comment_data["user_home"] = self.get_user_info(comment)
                        comment_data["has_image"], comment_data["has_video"] = self.check_media(comment)
                        comment_datas.append(comment_data)
                        
                        # 递归获取子评论
                        nested_comments = self.get_nested_comments(comment, keyword, 2)
                        comment_datas.extend(nested_comments)
                except Exception:
                    continue
        except Exception:
            pass

        self.driver.close()
        return Thread(**thread_data), [Comment(**comment) for comment in comment_datas]

    def get_nested_comments(self, parent_element, keyword: str, level: int) -> t.List[dict]:
        """递归获取嵌套评论"""
        nested_comments = []
        
        try:
            # 查找回复按钮，点击展开回复
            reply_buttons = parent_element.find_elements(By.CSS_SELECTOR, "div[data-testid='reply']")
            if reply_buttons:
                # 尝试点击回复按钮展开子评论
                try:
                    reply_buttons[0].click()
                    time.sleep(2)  # 等待回复加载
                except Exception:
                    pass
            
            # 查找子评论元素
            # 注意：X.com的子评论结构可能需要根据实际页面调整选择器
            child_comments = parent_element.find_elements(
                By.CSS_SELECTOR, 
                "div[data-testid='cellInnerDiv'] article[data-testid='tweet']"
            )
            
            for child_comment in child_comments:
                try:
                    # 跳过父评论本身
                    if child_comment == parent_element:
                        continue
                        
                    comment_spans = child_comment.find_elements(By.CSS_SELECTOR, "div[dir='auto'] > span")
                    comment_text = " ".join([span.text for span in comment_spans])
                    
                    if comment_text and comment_text.strip():
                        child_data = {
                            "content": comment_text,
                            "keyword": keyword,
                            "user_name": "",
                            "user_home": "",
                            "has_image": False,
                            "has_video": False,
                            "parent_comment_id": None,  # 这个会在插入数据库时设置
                            "comment_level": level
                        }
                        child_data["user_name"], child_data["user_home"] = self.get_user_info(child_comment)
                        child_data["has_image"], child_data["has_video"] = self.check_media(child_comment)
                        nested_comments.append(child_data)
                        
                        # 递归获取更深层的回复（限制深度避免无限递归）
                        if level < 5:  # 最多5层深度
                            deeper_comments = self.get_nested_comments(child_comment, keyword, level + 1)
                            nested_comments.extend(deeper_comments)
                except Exception:
                    continue
                    
        except Exception:
            pass
            
        return nested_comments
