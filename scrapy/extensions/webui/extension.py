"""
Main Web UI Extension for Scrapy
"""

import logging
from typing import Optional

from scrapy import signals
from scrapy.crawler import Crawler
from scrapy.exceptions import NotConfigured
from twisted.web import server

from .webserver import WebUIServer

logger = logging.getLogger(__name__)


class SpiderWebUI:
    """
    Scrapy extension that provides a web-based management interface

    Settings:
    - WEBUI_ENABLED: Enable/disable the web UI (default: True)
    - WEBUI_HOST: Host to bind to (default: '127.0.0.1')
    - WEBUI_PORT: Port to listen on (default: 6800)
    - WEBUI_USERNAME: Optional HTTP basic auth username
    - WEBUI_PASSWORD: Optional HTTP basic auth password
    - WEBUI_AI_API_KEY: API key for AI assistant features
    - WEBUI_AI_MODEL: AI model to use (default: 'gpt-4')
    """

    def __init__(self, crawler: Crawler):
        self.crawler = crawler
        self.settings = crawler.settings

        # Check if enabled
        if not self.settings.getbool('WEBUI_ENABLED', True):
            raise NotConfigured('WebUI is disabled')

        # Configuration
        self.host = self.settings.get('WEBUI_HOST', '127.0.0.1')
        self.port = self.settings.getint('WEBUI_PORT', 6800)
        self.username = self.settings.get('WEBUI_USERNAME')
        self.password = self.settings.get('WEBUI_PASSWORD')

        # Web server components
        self.webserver: Optional[WebUIServer] = None
        self.port_instance = None

        logger.info(
            f"Web UI configured at http://{self.host}:{self.port}"
        )

    @classmethod
    def from_crawler(cls, crawler: Crawler):
        """Factory method to create extension from crawler"""
        ext = cls(crawler)

        # Connect to signals
        crawler.signals.connect(ext.engine_started, signal=signals.engine_started)
        crawler.signals.connect(ext.engine_stopped, signal=signals.engine_stopped)
        crawler.signals.connect(ext.spider_opened, signal=signals.spider_opened)
        crawler.signals.connect(ext.spider_closed, signal=signals.spider_closed)
        crawler.signals.connect(ext.spider_error, signal=signals.spider_error)
        crawler.signals.connect(ext.item_scraped, signal=signals.item_scraped)
        crawler.signals.connect(ext.request_scheduled, signal=signals.request_scheduled)
        crawler.signals.connect(ext.response_received, signal=signals.response_received)

        return ext

    def engine_started(self):
        """Start the web server when engine starts"""
        logger.info(f"Starting Web UI server on {self.host}:{self.port}")

        # Create web server
        self.webserver = WebUIServer(
            self.crawler,
            username=self.username,
            password=self.password
        )

        # Start listening
        from twisted.internet import reactor
        self.port_instance = reactor.listenTCP(
            self.port,
            server.Site(self.webserver.app.resource()),
            interface=self.host
        )

        logger.info(
            f"Web UI server started at http://{self.host}:{self.port}"
        )

    def engine_stopped(self):
        """Stop the web server when engine stops"""
        if self.port_instance:
            logger.info("Stopping Web UI server")
            return self.port_instance.stopListening()

    def spider_opened(self, spider):
        """Handle spider opened signal"""
        if self.webserver:
            self.webserver.on_spider_opened(spider)

    def spider_closed(self, spider, reason):
        """Handle spider closed signal"""
        if self.webserver:
            self.webserver.on_spider_closed(spider, reason)

    def spider_error(self, failure, response, spider):
        """Handle spider error signal"""
        if self.webserver:
            self.webserver.on_spider_error(spider, failure, response)

    def item_scraped(self, item, response, spider):
        """Handle item scraped signal"""
        if self.webserver:
            self.webserver.on_item_scraped(spider, item)

    def request_scheduled(self, request, spider):
        """Handle request scheduled signal"""
        if self.webserver:
            self.webserver.on_request_scheduled(spider, request)

    def response_received(self, response, request, spider):
        """Handle response received signal"""
        if self.webserver:
            self.webserver.on_response_received(spider, response, request)
