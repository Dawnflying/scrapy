"""
Web server implementation using Klein (Twisted-based web framework)
"""

import json
import logging
import os
from datetime import datetime
from typing import Any, Dict, List, Optional

from klein import Klein
from twisted.web.static import File
from werkzeug.security import check_password_hash, generate_password_hash

from scrapy.crawler import Crawler
from scrapy.utils.project import get_project_settings

from .spider_manager import SpiderManager
from .strategy_manager import StrategyManager
from .ai_assistant import AIAssistant
from .monitor import SpiderMonitor

logger = logging.getLogger(__name__)


class WebUIServer:
    """
    Web server for Scrapy management UI
    """

    app = Klein()

    def __init__(self, crawler: Crawler, username: Optional[str] = None,
                 password: Optional[str] = None):
        self.crawler = crawler
        self.settings = crawler.settings

        # Authentication
        self.username = username
        self.password_hash = generate_password_hash(password) if password else None

        # Managers
        self.spider_manager = SpiderManager(crawler)
        self.strategy_manager = StrategyManager(crawler)
        self.ai_assistant = AIAssistant(
            api_key=self.settings.get('WEBUI_AI_API_KEY'),
            model=self.settings.get('WEBUI_AI_MODEL', 'gpt-4')
        )
        self.monitor = SpiderMonitor()

        # Static file directory
        self.static_dir = os.path.join(os.path.dirname(__file__), 'static')
        os.makedirs(self.static_dir, exist_ok=True)

    def _check_auth(self, request) -> bool:
        """Check HTTP basic authentication"""
        if not self.username or not self.password_hash:
            return True

        auth_header = request.getHeader(b'Authorization')
        if not auth_header:
            return False

        try:
            auth_type, auth_data = auth_header.split(b' ', 1)
            if auth_type.lower() != b'basic':
                return False

            import base64
            username, password = base64.b64decode(auth_data).decode('utf-8').split(':', 1)

            return (username == self.username and
                    check_password_hash(self.password_hash, password))
        except Exception:
            return False

    def _require_auth(self, request):
        """Require authentication, return 401 if not authenticated"""
        if not self._check_auth(request):
            request.setResponseCode(401)
            request.setHeader(b'WWW-Authenticate', b'Basic realm="Scrapy Web UI"')
            return json.dumps({'error': 'Authentication required'})
        return None

    def _json_response(self, data: Any, status: int = 200):
        """Helper to create JSON response"""
        return json.dumps(data, indent=2, default=str).encode('utf-8')

    # ==================== Web Pages ====================

    @app.route('/')
    def index(self, request):
        """Main dashboard page"""
        auth_result = self._require_auth(request)
        if auth_result:
            return auth_result

        request.setHeader(b'Content-Type', b'text/html; charset=utf-8')
        html_path = os.path.join(self.static_dir, 'index.html')

        if os.path.exists(html_path):
            with open(html_path, 'rb') as f:
                return f.read()

        # Return default HTML if file doesn't exist
        return self._get_default_html()

    @app.route('/static/<path:path>')
    def static(self, request, path):
        """Serve static files"""
        return File(self.static_dir)

    # ==================== Spider Management API ====================

    @app.route('/api/spiders', methods=['GET'])
    def list_spiders(self, request):
        """List all available spiders"""
        auth_result = self._require_auth(request)
        if auth_result:
            return auth_result

        request.setHeader(b'Content-Type', b'application/json')
        spiders = self.spider_manager.list_spiders()
        return self._json_response({'spiders': spiders})

    @app.route('/api/spiders/<string:spider_name>', methods=['GET'])
    def get_spider(self, request, spider_name):
        """Get spider details"""
        auth_result = self._require_auth(request)
        if auth_result:
            return auth_result

        request.setHeader(b'Content-Type', b'application/json')
        spider_info = self.spider_manager.get_spider_info(spider_name)

        if spider_info:
            return self._json_response(spider_info)
        else:
            request.setResponseCode(404)
            return self._json_response({'error': 'Spider not found'})

    @app.route('/api/spiders/<string:spider_name>/start', methods=['POST'])
    def start_spider(self, request, spider_name):
        """Start a spider"""
        auth_result = self._require_auth(request)
        if auth_result:
            return auth_result

        request.setHeader(b'Content-Type', b'application/json')

        # Parse request body for spider arguments
        try:
            body = json.loads(request.content.read().decode('utf-8'))
            spider_args = body.get('args', {})
            settings = body.get('settings', {})
        except Exception:
            spider_args = {}
            settings = {}

        result = self.spider_manager.start_spider(spider_name, spider_args, settings)
        return self._json_response(result)

    @app.route('/api/spiders/<string:spider_name>/stop', methods=['POST'])
    def stop_spider(self, request, spider_name):
        """Stop a running spider"""
        auth_result = self._require_auth(request)
        if auth_result:
            return auth_result

        request.setHeader(b'Content-Type', b'application/json')
        result = self.spider_manager.stop_spider(spider_name)
        return self._json_response(result)

    @app.route('/api/spiders/create', methods=['POST'])
    def create_spider(self, request):
        """Create a new spider from template or AI-generated code"""
        auth_result = self._require_auth(request)
        if auth_result:
            return auth_result

        request.setHeader(b'Content-Type', b'application/json')

        try:
            body = json.loads(request.content.read().decode('utf-8'))
            spider_name = body.get('name')
            spider_code = body.get('code')
            template = body.get('template')

            if not spider_name:
                request.setResponseCode(400)
                return self._json_response({'error': 'Spider name is required'})

            result = self.spider_manager.create_spider(
                spider_name, spider_code, template
            )
            return self._json_response(result)
        except Exception as e:
            request.setResponseCode(400)
            return self._json_response({'error': str(e)})

    # ==================== Strategy Management API ====================

    @app.route('/api/strategies', methods=['GET'])
    def list_strategies(self, request):
        """List all available spider strategies"""
        auth_result = self._require_auth(request)
        if auth_result:
            return auth_result

        request.setHeader(b'Content-Type', b'application/json')
        strategies = self.strategy_manager.list_strategies()
        return self._json_response({'strategies': strategies})

    @app.route('/api/strategies/<string:strategy_id>', methods=['GET'])
    def get_strategy(self, request, strategy_id):
        """Get strategy details"""
        auth_result = self._require_auth(request)
        if auth_result:
            return auth_result

        request.setHeader(b'Content-Type', b'application/json')
        strategy = self.strategy_manager.get_strategy(strategy_id)

        if strategy:
            return self._json_response(strategy)
        else:
            request.setResponseCode(404)
            return self._json_response({'error': 'Strategy not found'})

    @app.route('/api/strategies', methods=['POST'])
    def create_strategy(self, request):
        """Create a new spider strategy"""
        auth_result = self._require_auth(request)
        if auth_result:
            return auth_result

        request.setHeader(b'Content-Type', b'application/json')

        try:
            body = json.loads(request.content.read().decode('utf-8'))
            result = self.strategy_manager.create_strategy(body)
            return self._json_response(result)
        except Exception as e:
            request.setResponseCode(400)
            return self._json_response({'error': str(e)})

    @app.route('/api/strategies/<string:strategy_id>', methods=['PUT'])
    def update_strategy(self, request, strategy_id):
        """Update an existing strategy"""
        auth_result = self._require_auth(request)
        if auth_result:
            return auth_result

        request.setHeader(b'Content-Type', b'application/json')

        try:
            body = json.loads(request.content.read().decode('utf-8'))
            result = self.strategy_manager.update_strategy(strategy_id, body)

            if result:
                return self._json_response(result)
            else:
                request.setResponseCode(404)
                return self._json_response({'error': 'Strategy not found'})
        except Exception as e:
            request.setResponseCode(400)
            return self._json_response({'error': str(e)})

    # ==================== AI Assistant API ====================

    @app.route('/api/ai/generate-spider', methods=['POST'])
    def ai_generate_spider(self, request):
        """Use AI to generate spider code"""
        auth_result = self._require_auth(request)
        if auth_result:
            return auth_result

        request.setHeader(b'Content-Type', b'application/json')

        try:
            body = json.loads(request.content.read().decode('utf-8'))
            description = body.get('description')
            url = body.get('url')

            if not description:
                request.setResponseCode(400)
                return self._json_response({'error': 'Description is required'})

            result = self.ai_assistant.generate_spider(description, url)
            return self._json_response(result)
        except Exception as e:
            request.setResponseCode(400)
            return self._json_response({'error': str(e)})

    @app.route('/api/ai/analyze-page', methods=['POST'])
    def ai_analyze_page(self, request):
        """Use AI to analyze a web page structure"""
        auth_result = self._require_auth(request)
        if auth_result:
            return auth_result

        request.setHeader(b'Content-Type', b'application/json')

        try:
            body = json.loads(request.content.read().decode('utf-8'))
            url = body.get('url')
            html = body.get('html')

            if not url and not html:
                request.setResponseCode(400)
                return self._json_response({'error': 'URL or HTML is required'})

            result = self.ai_assistant.analyze_page(url, html)
            return self._json_response(result)
        except Exception as e:
            request.setResponseCode(400)
            return self._json_response({'error': str(e)})

    @app.route('/api/ai/optimize-spider', methods=['POST'])
    def ai_optimize_spider(self, request):
        """Use AI to suggest spider optimizations"""
        auth_result = self._require_auth(request)
        if auth_result:
            return auth_result

        request.setHeader(b'Content-Type', b'application/json')

        try:
            body = json.loads(request.content.read().decode('utf-8'))
            spider_code = body.get('code')

            if not spider_code:
                request.setResponseCode(400)
                return self._json_response({'error': 'Spider code is required'})

            result = self.ai_assistant.optimize_spider(spider_code)
            return self._json_response(result)
        except Exception as e:
            request.setResponseCode(400)
            return self._json_response({'error': str(e)})

    # ==================== Monitoring API ====================

    @app.route('/api/monitor/stats', methods=['GET'])
    def get_stats(self, request):
        """Get current crawl statistics"""
        auth_result = self._require_auth(request)
        if auth_result:
            return auth_result

        request.setHeader(b'Content-Type', b'application/json')
        stats = self.monitor.get_stats()
        return self._json_response(stats)

    @app.route('/api/monitor/logs', methods=['GET'])
    def get_logs(self, request):
        """Get recent log entries"""
        auth_result = self._require_auth(request)
        if auth_result:
            return auth_result

        request.setHeader(b'Content-Type', b'application/json')

        # Get query parameters
        limit = int(request.args.get(b'limit', [b'100'])[0])
        level = request.args.get(b'level', [b'INFO'])[0].decode('utf-8')

        logs = self.monitor.get_logs(limit=limit, level=level)
        return self._json_response({'logs': logs})

    # ==================== Signal Handlers ====================

    def on_spider_opened(self, spider):
        """Called when a spider is opened"""
        self.monitor.on_spider_opened(spider)

    def on_spider_closed(self, spider, reason):
        """Called when a spider is closed"""
        self.monitor.on_spider_closed(spider, reason)

    def on_spider_error(self, spider, failure, response):
        """Called when a spider has an error"""
        self.monitor.on_spider_error(spider, failure, response)

    def on_item_scraped(self, spider, item):
        """Called when an item is scraped"""
        self.monitor.on_item_scraped(spider, item)

    def on_request_scheduled(self, spider, request):
        """Called when a request is scheduled"""
        self.monitor.on_request_scheduled(spider, request)

    def on_response_received(self, spider, response, request):
        """Called when a response is received"""
        self.monitor.on_response_received(spider, response, request)

    # ==================== Helper Methods ====================

    def _get_default_html(self):
        """Get default HTML page if static file doesn't exist"""
        return b"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Scrapy Web UI</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }
        .container {
            max-width: 800px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            padding: 40px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            margin-top: 0;
        }
        .info {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 5px;
            margin: 20px 0;
        }
        .api-list {
            list-style: none;
            padding: 0;
        }
        .api-list li {
            padding: 10px;
            border-bottom: 1px solid #eee;
        }
        .api-list code {
            background: #e9ecef;
            padding: 2px 6px;
            border-radius: 3px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🕷️ Scrapy Web UI</h1>
        <div class="info">
            <p><strong>状态:</strong> 运行中</p>
            <p>Web UI 正在运行。完整的前端界面将在下一步创建。</p>
        </div>

        <h2>可用的 API 端点</h2>
        <ul class="api-list">
            <li><code>GET /api/spiders</code> - 列出所有爬虫</li>
            <li><code>GET /api/spiders/{name}</code> - 获取爬虫详情</li>
            <li><code>POST /api/spiders/{name}/start</code> - 启动爬虫</li>
            <li><code>POST /api/spiders/{name}/stop</code> - 停止爬虫</li>
            <li><code>POST /api/spiders/create</code> - 创建新爬虫</li>
            <li><code>GET /api/strategies</code> - 列出所有策略</li>
            <li><code>POST /api/ai/generate-spider</code> - AI 生成爬虫</li>
            <li><code>POST /api/ai/analyze-page</code> - AI 分析页面</li>
            <li><code>POST /api/ai/optimize-spider</code> - AI 优化爬虫</li>
            <li><code>GET /api/monitor/stats</code> - 获取统计信息</li>
            <li><code>GET /api/monitor/logs</code> - 获取日志</li>
        </ul>
    </div>
</body>
</html>
"""
