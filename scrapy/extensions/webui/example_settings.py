"""
Example Scrapy settings for using the Web UI extension

Copy relevant settings to your project's settings.py
"""

# ============================================================================
# Web UI Extension Configuration
# ============================================================================

# Enable the Web UI extension
EXTENSIONS = {
    'scrapy.extensions.webui.SpiderWebUI': 100,
}

# Web UI Basic Settings
WEBUI_ENABLED = True  # Enable/disable the web interface
WEBUI_HOST = '127.0.0.1'  # Host to bind to (use '0.0.0.0' for external access)
WEBUI_PORT = 6800  # Port to listen on

# ============================================================================
# Security Settings (Recommended for production)
# ============================================================================

# HTTP Basic Authentication
# Uncomment to enable authentication
# WEBUI_USERNAME = 'admin'
# WEBUI_PASSWORD = 'change_this_password'

# ============================================================================
# AI Assistant Settings (Optional)
# ============================================================================

# AI API Configuration
# Uncomment and configure to enable AI features

# For OpenAI (GPT-4, GPT-3.5)
# WEBUI_AI_API_KEY = 'sk-...'
# WEBUI_AI_MODEL = 'gpt-4'

# For Anthropic (Claude)
# WEBUI_AI_API_KEY = 'sk-ant-...'
# WEBUI_AI_MODEL = 'claude-3-opus-20240229'

# For local models (Ollama, etc.)
# WEBUI_AI_MODEL = 'llama2'

# ============================================================================
# Strategy Storage Settings
# ============================================================================

# Directory for custom strategy configurations
# WEBUI_STRATEGY_DIR = '~/.scrapy/strategies'

# ============================================================================
# Example: Complete Scrapy Project Settings with Web UI
# ============================================================================

# Scrapy settings for myproject project
BOT_NAME = 'myproject'

SPIDER_MODULES = ['myproject.spiders']
NEWSPIDER_MODULE = 'myproject.spiders'

# Crawl responsibly by identifying yourself (and your website) on the user-agent
USER_AGENT = 'myproject (+http://www.yourdomain.com)'

# Obey robots.txt rules
ROBOTSTXT_OBEY = True

# Configure maximum concurrent requests performed by Scrapy (default: 16)
CONCURRENT_REQUESTS = 16

# Configure a delay for requests for the same website (default: 0)
# See https://docs.scrapy.org/en/latest/topics/settings.html#download-delay
DOWNLOAD_DELAY = 1

# Enable or disable downloader middlewares
# See https://docs.scrapy.org/en/latest/topics/downloader-middleware.html
DOWNLOADER_MIDDLEWARES = {
    # 'myproject.middlewares.MyCustomDownloaderMiddleware': 543,
}

# Enable or disable spider middlewares
# See https://docs.scrapy.org/en/latest/topics/spider-middleware.html
SPIDER_MIDDLEWARES = {
    # 'myproject.middlewares.MyCustomSpiderMiddleware': 543,
}

# Enable or disable extensions
# See https://docs.scrapy.org/en/latest/topics/extensions.html
EXTENSIONS = {
    'scrapy.extensions.telnet.TelnetConsole': None,  # Disable telnet console
    'scrapy.extensions.webui.SpiderWebUI': 100,  # Enable Web UI
}

# Configure item pipelines
# See https://docs.scrapy.org/en/latest/topics/item-pipeline.html
ITEM_PIPELINES = {
    # 'myproject.pipelines.MyPipeline': 300,
}

# Enable and configure the AutoThrottle extension (disabled by default)
# See https://docs.scrapy.org/en/latest/topics/autothrottle.html
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 1
AUTOTHROTTLE_MAX_DELAY = 10
AUTOTHROTTLE_TARGET_CONCURRENCY = 2.0

# Enable and configure HTTP caching (disabled by default)
# See https://docs.scrapy.org/en/latest/topics/downloader-middleware.html#httpcache-middleware-settings
# HTTPCACHE_ENABLED = True
# HTTPCACHE_EXPIRATION_SECS = 0
# HTTPCACHE_DIR = 'httpcache'
# HTTPCACHE_IGNORE_HTTP_CODES = []
# HTTPCACHE_STORAGE = 'scrapy.extensions.httpcache.FilesystemCacheStorage'

# Set settings whose default value is deprecated to a future-proof value
REQUEST_FINGERPRINTER_IMPLEMENTATION = '2.7'
TWISTED_REACTOR = 'twisted.internet.asyncioreactor.AsyncioSelectorReactor'
FEED_EXPORT_ENCODING = 'utf-8'
