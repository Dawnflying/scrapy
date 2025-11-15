# Scrapy Web UI 使用指南

## 快速开始

### 1. 安装依赖

```bash
pip install klein werkzeug
```

如果需要AI功能：

```bash
# 选择一个安装
pip install openai      # OpenAI (GPT-4)
pip install anthropic   # Anthropic (Claude)
```

### 2. 配置项目

在你的Scrapy项目的 `settings.py` 中添加：

```python
# 启用Web UI
EXTENSIONS = {
    'scrapy.extensions.webui.SpiderWebUI': 100,
}

# 基础配置
WEBUI_ENABLED = True
WEBUI_HOST = '127.0.0.1'
WEBUI_PORT = 6800
```

### 3. 启动

运行任何scrapy命令：

```bash
scrapy crawl my_spider
```

Web UI会自动启动在 `http://127.0.0.1:6800`

## 功能使用详解

### 一、爬虫管理

#### 1.1 查看爬虫列表

访问Web UI后，点击"爬虫管理"标签页，你会看到：
- 所有可用的爬虫
- 每个爬虫的状态（运行中/空闲）
- 爬虫的基本信息（模块、起始URL等）

#### 1.2 启动爬虫

**方式一：通过Web界面**
1. 在爬虫列表中找到目标爬虫
2. 点击"启动"按钮
3. 可选：配置自定义参数

**方式二：通过API**
```bash
curl -X POST http://localhost:6800/api/spiders/my_spider/start \
  -H "Content-Type: application/json" \
  -d '{
    "args": {"category": "news"},
    "settings": {"DOWNLOAD_DELAY": 2}
  }'
```

#### 1.3 停止爬虫

**Web界面**: 点击运行中爬虫的"停止"按钮

**API**:
```bash
curl -X POST http://localhost:6800/api/spiders/my_spider/stop
```

#### 1.4 创建新爬虫

**方式一：使用模板**
1. 点击"创建爬虫"按钮
2. 输入爬虫名称
3. 选择"使用模板"
4. 选择模板类型（基础/规则/站点地图）
5. 点击创建

**方式二：自定义代码**
1. 点击"创建爬虫"按钮
2. 输入爬虫名称
3. 选择"自定义代码"
4. 粘贴或编写Python代码
5. 点击创建

**API示例**:
```python
import requests

# 使用模板创建
response = requests.post('http://localhost:6800/api/spiders/create', json={
    'name': 'news_spider',
    'template': 'basic'
})

# 使用自定义代码创建
spider_code = '''
import scrapy

class NewsSpider(scrapy.Spider):
    name = "news_spider"
    start_urls = ["https://news.example.com"]

    async def parse(self, response):
        for article in response.css('article'):
            yield {
                'title': article.css('h2::text').get(),
                'date': article.css('.date::text').get(),
            }
'''

response = requests.post('http://localhost:6800/api/spiders/create', json={
    'name': 'news_spider',
    'code': spider_code
})
```

### 二、策略系统

#### 2.1 内置策略说明

**polite（礼貌爬取）**
- 适用场景：需要尊重目标网站的普通爬取
- 特点：
  - 并发请求: 8
  - 下载延迟: 2秒
  - 自动节流: 启用
  - 遵守robots.txt: 是

**aggressive（激进爬取）**
- 适用场景：需要快速爬取大量数据
- 特点：
  - 并发请求: 32
  - 下载延迟: 0秒
  - 单域名并发: 16
  - 遵守robots.txt: 否

**deep_crawl（深度爬取）**
- 适用场景：需要爬取深层嵌套的网站
- 特点：
  - 无深度限制
  - 深度优先
  - 使用磁盘队列

**breadth_first（广度优先）**
- 适用场景：需要按层级爬取
- 特点：
  - 广度优先队列
  - 按深度优先级
  - 适合站点地图

**api_scraper（API爬取）**
- 适用场景：爬取JSON API
- 特点：
  - 高并发
  - JSON请求头
  - 优化的重试逻辑

**javascript_heavy（JS重度站点）**
- 适用场景：需要执行JavaScript的站点
- 特点：
  - 较低并发
  - 较长延迟
  - 需要配合Splash或Selenium

#### 2.2 应用策略

在启动爬虫时，可以选择应用特定策略：

```python
import requests

# 使用polite策略启动爬虫
response = requests.post('http://localhost:6800/api/spiders/my_spider/start', json={
    'settings': {
        # 策略会自动应用这些设置
        'CONCURRENT_REQUESTS': 8,
        'DOWNLOAD_DELAY': 2,
        'RANDOMIZE_DOWNLOAD_DELAY': True,
        'AUTOTHROTTLE_ENABLED': True,
    }
})
```

#### 2.3 创建自定义策略

```python
import requests

custom_strategy = {
    'id': 'my_ecommerce_strategy',
    'name': '电商网站策略',
    'description': '专门用于电商网站的爬取策略',
    'settings': {
        'CONCURRENT_REQUESTS': 12,
        'DOWNLOAD_DELAY': 1.5,
        'RANDOMIZE_DOWNLOAD_DELAY': True,
        'CONCURRENT_REQUESTS_PER_DOMAIN': 4,
        'AUTOTHROTTLE_ENABLED': True,
        'AUTOTHROTTLE_START_DELAY': 1,
        'AUTOTHROTTLE_MAX_DELAY': 5,
        'ROBOTSTXT_OBEY': True,
    },
    'middlewares': {
        'scrapy.downloadermiddlewares.retry.RetryMiddleware': 550,
    }
}

response = requests.post('http://localhost:6800/api/strategies', json=custom_strategy)
```

### 三、AI 助手功能

#### 3.1 配置AI

在 `settings.py` 中配置：

```python
# 使用OpenAI
WEBUI_AI_API_KEY = 'sk-...'
WEBUI_AI_MODEL = 'gpt-4'

# 或使用Anthropic
WEBUI_AI_API_KEY = 'sk-ant-...'
WEBUI_AI_MODEL = 'claude-3-opus-20240229'

# 或使用本地模型
WEBUI_AI_MODEL = 'llama2'
```

#### 3.2 生成爬虫代码

**场景示例：爬取新闻网站**

1. 打开AI助手标签页
2. 选择"生成爬虫代码"
3. 输入描述：
   ```
   我需要爬取一个新闻网站，提取以下信息：
   - 文章标题
   - 作者
   - 发布时间
   - 正文内容
   - 文章分类
   - 标签
   ```
4. 输入目标URL：`https://news.example.com`
5. 点击"生成爬虫代码"

AI会生成类似这样的代码：

```python
import scrapy
from datetime import datetime

class NewsSpider(scrapy.Spider):
    """
    新闻网站爬虫
    提取文章标题、作者、发布时间、正文、分类和标签
    """
    name = "news"
    allowed_domains = ["news.example.com"]
    start_urls = ["https://news.example.com"]

    async def parse(self, response):
        """解析列表页，提取文章链接"""
        article_links = response.css('article a::attr(href)').getall()

        for link in article_links:
            yield response.follow(link, self.parse_article)

        # 处理分页
        next_page = response.css('a.next::attr(href)').get()
        if next_page:
            yield response.follow(next_page, self.parse)

    async def parse_article(self, response):
        """解析文章详情页"""
        try:
            yield {
                'title': response.css('h1.article-title::text').get(),
                'author': response.css('.author::text').get(),
                'published_date': self._parse_date(
                    response.css('.publish-date::text').get()
                ),
                'content': ' '.join(
                    response.css('.article-content p::text').getall()
                ),
                'category': response.css('.category::text').get(),
                'tags': response.css('.tag::text').getall(),
                'url': response.url,
                'scraped_at': datetime.now().isoformat()
            }
        except Exception as e:
            self.logger.error(f"Error parsing article {response.url}: {e}")

    def _parse_date(self, date_str):
        """解析日期字符串"""
        # 根据实际格式调整
        try:
            return datetime.strptime(date_str, '%Y-%m-%d').isoformat()
        except:
            return date_str
```

#### 3.3 分析页面结构

**使用场景：不确定如何提取数据**

1. 选择"分析页面结构"
2. 输入URL：`https://shop.example.com/products`
3. 点击"分析页面"

AI会提供：

```
页面结构分析
===========

主要内容区域：
- 容器: div.product-list
- 商品卡片: div.product-card

推荐的CSS选择器：
- 商品名称: .product-card h3::text
- 价格: .product-card .price::text
- 图片: .product-card img::attr(src)
- 链接: .product-card a::attr(href)

推荐的XPath选择器：
- 商品名称: //div[@class="product-card"]//h3/text()
- 价格: //div[@class="product-card"]//span[@class="price"]/text()

潜在挑战：
1. 商品列表使用JavaScript动态加载（需要Splash或Selenium）
2. 存在分页，使用AJAX加载
3. 价格可能有折扣和原价两个字段

建议的爬取策略：
- 使用breadth_first策略
- 配置DOWNLOAD_DELAY为1-2秒
- 实现分页处理逻辑
- 考虑使用scrapy-splash处理JS
```

#### 3.4 优化现有代码

**使用场景：代码可以运行但想优化**

1. 选择"优化现有代码"
2. 粘贴你的爬虫代码
3. 点击"优化代码"

AI会提供优化建议：

```
优化建议
=======

1. 性能优化
-----------
当前: 同步遍历每个元素
建议: 使用并发请求

# 优化前
for link in links:
    yield response.follow(link, self.parse_detail)

# 优化后
for link in links:
    yield scrapy.Request(link, callback=self.parse_detail,
                        dont_filter=False, priority=1)

2. 错误处理
-----------
添加try-except块和详细日志

3. 数据清洗
-----------
建议使用ItemLoader进行数据清洗和验证

4. 选择器优化
-------------
当前: response.xpath('//div[@class="item"]')
建议: response.css('div.item')  # 更简洁

5. 使用Item类
-------------
建议定义Item类而不是使用字典
```

### 四、监控和日志

#### 4.1 实时监控

访问"仪表盘"标签页查看：
- 总爬虫数
- 运行中的爬虫
- 总条目数
- 总请求数

#### 4.2 查看日志

访问"监控日志"标签页：
- 选择日志级别（DEBUG/INFO/WARNING/ERROR）
- 查看实时日志
- 点击"刷新"更新日志

#### 4.3 通过API获取统计

```python
import requests

# 获取总体统计
stats = requests.get('http://localhost:6800/api/monitor/stats').json()
print(f"活跃爬虫: {stats['_summary']['active_spiders']}")
print(f"总请求数: {stats['_summary']['total_requests']}")

# 获取日志
logs = requests.get('http://localhost:6800/api/monitor/logs?level=ERROR&limit=50').json()
for log in logs['logs']:
    print(f"[{log['timestamp']}] {log['message']}")
```

## 高级用法

### 使用场景示例

#### 场景1：定时爬取新闻

```python
# 在settings.py中配置
EXTENSIONS = {
    'scrapy.extensions.webui.SpiderWebUI': 100,
}

# 使用crontab定时触发
# crontab -e
# 0 */6 * * * curl -X POST http://localhost:6800/api/spiders/news/start
```

#### 场景2：多策略A/B测试

```python
import requests

# 测试不同策略的效果
strategies = ['polite', 'aggressive', 'deep_crawl']

for strategy in strategies:
    # 应用策略设置
    strategy_config = requests.get(
        f'http://localhost:6800/api/strategies/{strategy}'
    ).json()

    # 启动爬虫
    requests.post('http://localhost:6800/api/spiders/test/start', json={
        'settings': strategy_config['settings']
    })

    # 等待完成，比较结果
```

#### 场景3：AI辅助开发流程

```python
import requests

# 1. 用AI分析目标页面
analysis = requests.post('http://localhost:6800/api/ai/analyze-page', json={
    'url': 'https://target.com'
}).json()

# 2. 用AI生成初始代码
spider_code = requests.post('http://localhost:6800/api/ai/generate-spider', json={
    'description': '根据分析结果生成爬虫',
    'url': 'https://target.com'
}).json()

# 3. 创建爬虫
requests.post('http://localhost:6800/api/spiders/create', json={
    'name': 'ai_generated',
    'code': spider_code['code']
})

# 4. 测试运行
requests.post('http://localhost:6800/api/spiders/ai_generated/start')

# 5. 根据结果优化
# ... 收集运行数据 ...
# 用AI优化代码
optimized = requests.post('http://localhost:6800/api/ai/optimize-spider', json={
    'code': spider_code['code']
}).json()
```

## 最佳实践

### 1. 安全性

```python
# 生产环境务必启用认证
WEBUI_USERNAME = 'admin'
WEBUI_PASSWORD = 'strong_random_password_here'

# 限制访问
WEBUI_HOST = '127.0.0.1'  # 仅本地

# 或使用nginx反向代理
# location /scrapy/ {
#     proxy_pass http://127.0.0.1:6800/;
#     auth_basic "Scrapy Web UI";
#     auth_basic_user_file /etc/nginx/.htpasswd;
# }
```

### 2. 性能优化

```python
# 根据服务器性能调整
CONCURRENT_REQUESTS = 32  # 根据CPU核心数调整
REACTOR_THREADPOOL_MAXSIZE = 20

# 使用缓存
HTTPCACHE_ENABLED = True
HTTPCACHE_EXPIRATION_SECS = 3600
```

### 3. 策略选择指南

| 网站类型 | 推荐策略 | 理由 |
|---------|---------|------|
| 新闻站点 | polite | 尊重服务器，避免封禁 |
| 电商网站 | breadth_first | 按分类层级爬取 |
| API接口 | api_scraper | 优化JSON处理 |
| 深层内容 | deep_crawl | 需要深度遍历 |
| 小型站点 | aggressive | 快速完成 |

## 故障排除

### 问题1: Web UI无法启动

```bash
# 检查端口是否被占用
lsof -i :6800

# 检查扩展是否正确配置
scrapy settings --get EXTENSIONS
```

### 问题2: AI功能返回错误

```python
# 检查API密钥
scrapy settings --get WEBUI_AI_API_KEY

# 测试API连接
import openai
openai.api_key = "your-key"
openai.Model.list()
```

### 问题3: 爬虫无法启动

查看监控日志中的详细错误信息，常见原因：
- 爬虫代码语法错误
- 缺少依赖
- 配置错误

## 总结

Scrapy Web UI提供了一个强大的可视化管理界面，结合AI助手和策略系统，可以大大提高爬虫开发和管理效率。

核心优势：
- 🎯 可视化管理，降低使用门槛
- 🤖 AI辅助，提高开发效率
- 📊 实时监控，及时发现问题
- 🔧 策略系统，应对不同场景
- 🔌 API支持，方便集成自动化

Happy Scraping! 🕷️
