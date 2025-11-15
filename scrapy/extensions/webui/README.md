# Scrapy Web UI Extension

一个功能强大的Scrapy Web管理界面扩展，提供可视化的爬虫管理、策略配置和AI辅助开发功能。

## 功能特性

### 🕷️ 爬虫管理
- **可视化管理**: 通过Web界面查看、启动、停止爬虫
- **实时监控**: 监控爬虫运行状态和统计信息
- **代码查看**: 查看爬虫源代码和配置
- **快速创建**: 支持从模板创建新爬虫

### 🎯 策略系统
提供多种内置爬虫策略：

- **polite**: 礼貌爬取，带延迟和自动节流
- **aggressive**: 激进爬取，高并发快速抓取
- **deep_crawl**: 深度爬取，无深度限制
- **breadth_first**: 广度优先爬取
- **api_scraper**: API爬取优化
- **javascript_heavy**: JavaScript重度站点支持

支持创建自定义策略配置。

### 🤖 AI 助手
利用大语言模型提供智能辅助：

- **智能生成**: 根据自然语言描述生成爬虫代码
- **页面分析**: 自动分析网页结构，推荐提取策略
- **代码优化**: 分析现有代码并提供优化建议
- **选择器生成**: 智能生成CSS和XPath选择器

支持的AI模型：
- OpenAI (GPT-4, GPT-3.5)
- Anthropic (Claude)
- 本地模型 (Ollama等)

### 📊 监控系统
- **实时统计**: 请求数、响应数、条目数、错误数
- **日志查看**: 实时查看爬虫运行日志
- **性能分析**: 爬取速率、成功率等指标
- **可视化仪表盘**: 直观展示系统状态

## 安装

### 依赖项

```bash
pip install klein  # Web框架
pip install werkzeug  # 安全工具
```

可选依赖（用于AI功能）：

```bash
pip install openai  # OpenAI支持
pip install anthropic  # Anthropic支持
```

### 启用扩展

在Scrapy项目的 `settings.py` 中添加：

```python
# 启用Web UI扩展
EXTENSIONS = {
    'scrapy.extensions.webui.SpiderWebUI': 100,
}

# Web UI配置
WEBUI_ENABLED = True
WEBUI_HOST = '127.0.0.1'  # 监听地址
WEBUI_PORT = 6800  # 监听端口

# 可选：HTTP认证
# WEBUI_USERNAME = 'admin'
# WEBUI_PASSWORD = 'password'

# 可选：AI功能配置
# WEBUI_AI_API_KEY = 'your-api-key'
# WEBUI_AI_MODEL = 'gpt-4'  # 或 'claude-3-opus-20240229'
```

## 使用方法

### 启动Web UI

当你运行任何Scrapy命令时，Web UI会自动启动：

```bash
scrapy crawl your_spider
```

然后在浏览器中访问：

```
http://127.0.0.1:6800
```

### 通过Web界面管理爬虫

1. **查看爬虫列表**
   - 访问 "爬虫管理" 标签页
   - 查看所有可用爬虫及其状态

2. **启动爬虫**
   - 点击爬虫卡片的 "启动" 按钮
   - 可选：配置自定义参数和设置

3. **停止爬虫**
   - 点击运行中爬虫的 "停止" 按钮

4. **创建新爬虫**
   - 点击 "创建爬虫" 按钮
   - 选择使用模板或自定义代码
   - 输入爬虫名称并提交

### 使用策略系统

1. **查看可用策略**
   - 访问 "策略配置" 标签页
   - 浏览内置策略和自定义策略

2. **应用策略**
   - 启动爬虫时选择策略
   - 策略配置会自动应用到爬虫设置

3. **创建自定义策略**
   ```python
   # 通过API创建
   POST /api/strategies
   {
       "id": "my_strategy",
       "name": "我的策略",
       "description": "自定义爬取策略",
       "settings": {
           "CONCURRENT_REQUESTS": 16,
           "DOWNLOAD_DELAY": 1
       }
   }
   ```

### 使用AI助手

#### 1. 生成爬虫代码

```
描述: 爬取新闻网站的标题、作者、发布时间和正文内容
目标URL: https://news.example.com
```

AI会生成完整的爬虫代码，包括：
- 完整的Spider类定义
- 数据提取逻辑
- 错误处理
- 最佳实践

#### 2. 分析页面结构

输入目标URL，AI会：
- 分析页面结构
- 推荐CSS选择器
- 推荐XPath选择器
- 识别潜在挑战（分页、JS渲染等）
- 建议爬取策略

#### 3. 优化现有代码

粘贴你的爬虫代码，AI会：
- 提供性能优化建议
- 改进错误处理
- 优化代码组织
- 应用Scrapy最佳实践

## API 文档

### 爬虫管理

#### 列出所有爬虫
```http
GET /api/spiders
```

响应:
```json
{
  "spiders": [
    {
      "name": "example",
      "class": "ExampleSpider",
      "module": "myproject.spiders.example",
      "is_running": false,
      "start_urls": ["http://example.com"],
      "description": "示例爬虫"
    }
  ]
}
```

#### 获取爬虫详情
```http
GET /api/spiders/{spider_name}
```

#### 启动爬虫
```http
POST /api/spiders/{spider_name}/start

{
  "args": {
    "category": "news"
  },
  "settings": {
    "DOWNLOAD_DELAY": 2
  }
}
```

#### 停止爬虫
```http
POST /api/spiders/{spider_name}/stop
```

#### 创建爬虫
```http
POST /api/spiders/create

{
  "name": "new_spider",
  "template": "basic"  // 或提供 "code" 字段
}
```

### 策略管理

#### 列出所有策略
```http
GET /api/strategies
```

#### 获取策略详情
```http
GET /api/strategies/{strategy_id}
```

#### 创建策略
```http
POST /api/strategies

{
  "id": "my_strategy",
  "name": "我的策略",
  "description": "自定义策略",
  "settings": {...},
  "middlewares": {...}
}
```

### AI 助手

#### 生成爬虫代码
```http
POST /api/ai/generate-spider

{
  "description": "爬取商品信息",
  "url": "https://shop.example.com"
}
```

#### 分析页面
```http
POST /api/ai/analyze-page

{
  "url": "https://example.com"
}
```

#### 优化爬虫
```http
POST /api/ai/optimize-spider

{
  "code": "import scrapy\n..."
}
```

### 监控

#### 获取统计信息
```http
GET /api/monitor/stats
```

响应:
```json
{
  "_summary": {
    "total_spiders": 5,
    "active_spiders": 2,
    "total_requests": 1000,
    "total_items": 500
  },
  "example_spider": {
    "requests_scheduled": 100,
    "responses_received": 98,
    "items_scraped": 50,
    "errors": 2
  }
}
```

#### 获取日志
```http
GET /api/monitor/logs?level=INFO&limit=100
```

## 配置选项

### Web UI 设置

| 设置项 | 默认值 | 说明 |
|--------|--------|------|
| `WEBUI_ENABLED` | `True` | 是否启用Web UI |
| `WEBUI_HOST` | `'127.0.0.1'` | 监听地址 |
| `WEBUI_PORT` | `6800` | 监听端口 |
| `WEBUI_USERNAME` | `None` | HTTP Basic认证用户名 |
| `WEBUI_PASSWORD` | `None` | HTTP Basic认证密码 |

### AI 助手设置

| 设置项 | 默认值 | 说明 |
|--------|--------|------|
| `WEBUI_AI_API_KEY` | `None` | AI服务API密钥 |
| `WEBUI_AI_MODEL` | `'gpt-4'` | 使用的AI模型 |

### 策略存储设置

| 设置项 | 默认值 | 说明 |
|--------|--------|------|
| `WEBUI_STRATEGY_DIR` | `~/.scrapy/strategies` | 自定义策略存储目录 |

## 安全建议

1. **生产环境认证**
   ```python
   WEBUI_USERNAME = 'admin'
   WEBUI_PASSWORD = 'strong_password'
   ```

2. **限制访问**
   ```python
   WEBUI_HOST = '127.0.0.1'  # 仅本地访问
   ```

3. **使用反向代理**
   - 使用nginx或Apache作为反向代理
   - 配置HTTPS
   - 添加IP白名单

## 故障排除

### Web UI无法访问

检查：
1. 扩展是否在 `EXTENSIONS` 中启用
2. 端口是否被占用
3. 防火墙设置

### AI功能不工作

检查：
1. `WEBUI_AI_API_KEY` 是否设置
2. AI库是否安装 (`pip install openai` 或 `pip install anthropic`)
3. API密钥是否有效

### 爬虫无法启动

检查：
1. 爬虫名称是否正确
2. 爬虫类是否有语法错误
3. 查看监控日志中的错误信息

## 示例项目

### 基础示例

```python
# settings.py
BOT_NAME = 'myproject'
SPIDER_MODULES = ['myproject.spiders']
NEWSPIDER_MODULE = 'myproject.spiders'

# 启用Web UI
EXTENSIONS = {
    'scrapy.extensions.webui.SpiderWebUI': 100,
}

WEBUI_ENABLED = True
WEBUI_PORT = 6800
```

```python
# spiders/example.py
import scrapy

class ExampleSpider(scrapy.Spider):
    name = 'example'
    start_urls = ['http://example.com']

    async def parse(self, response):
        yield {
            'title': response.css('title::text').get(),
            'url': response.url
        }
```

启动：
```bash
scrapy crawl example
# 访问 http://localhost:6800
```

## 开发

### 扩展Web UI

可以通过继承和扩展现有类来自定义功能：

```python
from scrapy.extensions.webui import SpiderWebUI

class CustomWebUI(SpiderWebUI):
    def __init__(self, crawler):
        super().__init__(crawler)
        # 自定义初始化

    # 添加自定义方法
```

### 添加自定义API端点

```python
from scrapy.extensions.webui.webserver import WebUIServer

@WebUIServer.app.route('/api/custom', methods=['GET'])
def custom_endpoint(self, request):
    return self._json_response({'message': 'Custom endpoint'})
```

## 许可证

本扩展是Scrapy项目的一部分，遵循BSD许可证。

## 贡献

欢迎贡献代码、报告问题或提出建议！

## 更新日志

### v1.0.0 (2024)
- 初始版本
- 爬虫管理功能
- 策略系统
- AI助手集成
- 监控和日志功能
