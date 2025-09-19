# X.com 爬虫

这是一个使用 Selenium 爬取 X.com (原 Twitter) 的 Python 项目。

## 功能特点

- 使用 cookies 自动登录 X.com
- 搜索指定关键词
- 获取搜索结果中的推文 URL
- 抓取推文内容和评论
- 将数据保存为 JSON 格式

## 环境要求

- Python 3.8+
- Chrome 浏览器
- uv 包管理器

## 安装步骤

1. 创建虚拟环境：
```bash
uv venv
```

2. 激活虚拟环境：
```bash
source .venv/bin/activate
```

3. 安装依赖：
```bash
uv pip install -r requirements.txt
```

## 使用方法

1. 在 `.env` 文件中设置您的 X.com cookie 字符串：
```bash
X_COOKIE_STRING='dnt=1; kdt=xxx; personalization_id=xxx; ...'
```

获取 cookie 字符串的步骤：
1. 使用 Chrome 浏览器登录 X.com
2. 打开开发者工具（按 F12 或右键选择"检查"）
3. 切换到 "Application" 或 "应用程序" 标签
4. 在左侧找到 "Cookies" 并选择 "https://x.com"
5. 复制所有 cookie 值（可以直接从浏览器地址栏复制）

2. 运行程序：
```bash
python x_crawler.py
```

3. 输入要搜索的关键词

4. 程序会自动：
   - 登录 X.com
   - 搜索关键词
   - 获取推文 URL
   - 抓取推文内容和评论
   - 将数据保存到 `output` 目录

## 输出格式

程序会在 `output` 目录下生成 JSON 文件，格式如下：

```json
[
  {
    "url": "推文URL",
    "content": "推文内容",
    "comments": ["评论1", "评论2", ...],
    "timestamp": "抓取时间"
  }
]
```

## 注意事项

- 请确保您的 cookie 字符串是有效的
- 建议适当调整代码中的等待时间，以适应网络状况
- 请遵守 X.com 的使用条款和爬虫政策
- 不要分享或泄露您的 cookie 字符串，因为它们包含您的登录凭证 