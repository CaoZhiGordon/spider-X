# X.com 爬虫使用说明

## 问题解决

如果你看到"爬取任务完成"但没有实际爬取数据，通常是因为缺少必要的配置。

### 1. 配置 Cookie

程序需要 X.com 的登录 cookie 才能访问内容：

1. **登录 X.com** (https://www.x.com)
2. **打开浏览器开发者工具** (按 F12)
3. **切换到 Network 标签页**
4. **刷新页面**，找到任意请求
5. **复制 Cookie 值**：
   - 右键点击请求 → Copy → Copy as cURL
   - 从 cURL 命令中提取 cookie 部分
   - 或者直接在请求头中找到 `Cookie:` 字段

### 2. 创建 .env 文件

在项目根目录创建 `.env` 文件：

```bash
# 复制示例文件
cp env.example .env
```

编辑 `.env` 文件，设置你的 cookie：

```env
X_COOKIE_STRING="auth_token=your_auth_token; ct0=your_ct0; guest_id=your_guest_id; ..."
```

### 3. 运行程序

```bash
# 使用启动脚本
./run_project.sh

# 或直接运行
python src/main.py
```

## 常见问题

### Q: 为什么程序直接显示"任务完成"？
A: 通常是因为缺少 X.com 的 cookie 配置，程序无法访问内容。

### Q: 如何获取 X.com 的 cookie？
A: 登录 X.com 后，通过浏览器开发者工具复制 cookie 字符串。

### Q: 程序运行很慢？
A: 这是正常的，程序需要模拟真实用户行为，包含随机等待时间。

## 数据查看

程序运行完成后，数据保存在 `data.db` 文件中：

```bash
# 查看数据表
sqlite3 data.db '.tables'

# 查看推文数量
sqlite3 data.db 'SELECT COUNT(*) FROM thread;'

# 查看评论数量
sqlite3 data.db 'SELECT COUNT(*) FROM comment;'

# 导出到 Excel
python src/export_db_to_excel_pandas.py
``` 