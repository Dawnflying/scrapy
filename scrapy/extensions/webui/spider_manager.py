"""
Spider Management Module

Handles spider lifecycle: listing, creation, starting, stopping
"""

import importlib
import inspect
import logging
import os
from typing import Any, Dict, List, Optional

from scrapy import Spider
from scrapy.crawler import Crawler
from scrapy.utils.project import get_project_settings

logger = logging.getLogger(__name__)


class SpiderManager:
    """
    Manages spider operations
    """

    def __init__(self, crawler: Crawler):
        self.crawler = crawler
        self.settings = crawler.settings
        self.spider_loader = crawler.spider_loader
        self.running_spiders: Dict[str, Any] = {}

    def list_spiders(self) -> List[Dict[str, Any]]:
        """
        List all available spiders

        Returns:
            List of spider information dictionaries
        """
        spiders = []

        for spider_name in self.spider_loader.list():
            spider_cls = self.spider_loader.load(spider_name)
            spiders.append({
                'name': spider_name,
                'class': spider_cls.__name__,
                'module': spider_cls.__module__,
                'start_urls': getattr(spider_cls, 'start_urls', []),
                'allowed_domains': getattr(spider_cls, 'allowed_domains', []),
                'custom_settings': getattr(spider_cls, 'custom_settings', {}),
                'is_running': spider_name in self.running_spiders,
                'description': spider_cls.__doc__ or ''
            })

        return spiders

    def get_spider_info(self, spider_name: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed information about a specific spider

        Args:
            spider_name: Name of the spider

        Returns:
            Spider information dictionary or None if not found
        """
        try:
            spider_cls = self.spider_loader.load(spider_name)

            # Get spider source code
            source_code = ''
            try:
                source_code = inspect.getsource(spider_cls)
            except Exception:
                pass

            # Get spider methods
            methods = []
            for name, method in inspect.getmembers(spider_cls, predicate=inspect.isfunction):
                if not name.startswith('_'):
                    methods.append({
                        'name': name,
                        'signature': str(inspect.signature(method)),
                        'doc': method.__doc__ or ''
                    })

            return {
                'name': spider_name,
                'class': spider_cls.__name__,
                'module': spider_cls.__module__,
                'file': inspect.getfile(spider_cls),
                'start_urls': getattr(spider_cls, 'start_urls', []),
                'allowed_domains': getattr(spider_cls, 'allowed_domains', []),
                'custom_settings': getattr(spider_cls, 'custom_settings', {}),
                'is_running': spider_name in self.running_spiders,
                'description': spider_cls.__doc__ or '',
                'source_code': source_code,
                'methods': methods
            }
        except KeyError:
            return None

    def start_spider(self, spider_name: str, spider_args: Optional[Dict] = None,
                     settings: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Start a spider

        Args:
            spider_name: Name of the spider to start
            spider_args: Arguments to pass to the spider
            settings: Custom settings for this run

        Returns:
            Result dictionary with status and message
        """
        if spider_name in self.running_spiders:
            return {
                'success': False,
                'message': f'Spider {spider_name} is already running'
            }

        try:
            # Note: In a real implementation, you would need to use
            # CrawlerRunner or CrawlerProcess to start spiders
            # This is a simplified version
            logger.info(f"Starting spider: {spider_name}")

            self.running_spiders[spider_name] = {
                'start_time': __import__('datetime').datetime.now(),
                'args': spider_args or {},
                'settings': settings or {}
            }

            return {
                'success': True,
                'message': f'Spider {spider_name} started successfully',
                'spider_name': spider_name
            }
        except Exception as e:
            logger.error(f"Failed to start spider {spider_name}: {e}")
            return {
                'success': False,
                'message': f'Failed to start spider: {str(e)}'
            }

    def stop_spider(self, spider_name: str) -> Dict[str, Any]:
        """
        Stop a running spider

        Args:
            spider_name: Name of the spider to stop

        Returns:
            Result dictionary with status and message
        """
        if spider_name not in self.running_spiders:
            return {
                'success': False,
                'message': f'Spider {spider_name} is not running'
            }

        try:
            logger.info(f"Stopping spider: {spider_name}")
            del self.running_spiders[spider_name]

            return {
                'success': True,
                'message': f'Spider {spider_name} stopped successfully'
            }
        except Exception as e:
            logger.error(f"Failed to stop spider {spider_name}: {e}")
            return {
                'success': False,
                'message': f'Failed to stop spider: {str(e)}'
            }

    def create_spider(self, spider_name: str, spider_code: Optional[str] = None,
                      template: Optional[str] = None) -> Dict[str, Any]:
        """
        Create a new spider from code or template

        Args:
            spider_name: Name for the new spider
            spider_code: Python code for the spider
            template: Template type (basic, crawl, csv, xml, sitemap)

        Returns:
            Result dictionary with status and message
        """
        try:
            # Determine spider directory
            spider_modules = self.settings.getlist('SPIDER_MODULES')
            if not spider_modules:
                return {
                    'success': False,
                    'message': 'No SPIDER_MODULES configured'
                }

            # Use the first spider module
            module_path = spider_modules[0]
            module_dir = module_path.replace('.', os.sep)

            # If spider_code is provided, use it directly
            if spider_code:
                spider_file = os.path.join(module_dir, f"{spider_name}.py")

                # Validate the code
                try:
                    compile(spider_code, spider_file, 'exec')
                except SyntaxError as e:
                    return {
                        'success': False,
                        'message': f'Invalid Python syntax: {str(e)}'
                    }

                # Write the spider file
                os.makedirs(module_dir, exist_ok=True)
                with open(spider_file, 'w') as f:
                    f.write(spider_code)

                return {
                    'success': True,
                    'message': f'Spider {spider_name} created successfully',
                    'file': spider_file
                }

            # Otherwise, use template
            template_code = self._get_template_code(spider_name, template or 'basic')
            spider_file = os.path.join(module_dir, f"{spider_name}.py")

            os.makedirs(module_dir, exist_ok=True)
            with open(spider_file, 'w') as f:
                f.write(template_code)

            return {
                'success': True,
                'message': f'Spider {spider_name} created from template',
                'file': spider_file,
                'code': template_code
            }

        except Exception as e:
            logger.error(f"Failed to create spider {spider_name}: {e}")
            return {
                'success': False,
                'message': f'Failed to create spider: {str(e)}'
            }

    def _get_template_code(self, spider_name: str, template: str) -> str:
        """
        Get spider code from template

        Args:
            spider_name: Name of the spider
            template: Template type

        Returns:
            Spider code as string
        """
        templates = {
            'basic': f'''import scrapy


class {spider_name.capitalize()}Spider(scrapy.Spider):
    """
    Basic spider template
    """
    name = "{spider_name}"
    allowed_domains = []
    start_urls = ["http://example.com"]

    async def parse(self, response):
        """
        Parse the response

        Args:
            response: Response object
        """
        # Extract data
        self.logger.info(f"Parsing {{response.url}}")

        # Example: Extract all links
        for link in response.css('a::attr(href)').getall():
            yield {{'url': link}}
''',
            'crawl': f'''import scrapy
from scrapy.linkextractors import LinkExtractor
from scrapy.spiders import CrawlSpider, Rule


class {spider_name.capitalize()}Spider(CrawlSpider):
    """
    CrawlSpider template with rules
    """
    name = "{spider_name}"
    allowed_domains = []
    start_urls = ["http://example.com"]

    rules = (
        Rule(LinkExtractor(allow=r"Items/"), callback="parse_item", follow=True),
    )

    async def parse_item(self, response):
        """
        Parse item page

        Args:
            response: Response object
        """
        item = {{}}
        item["url"] = response.url
        item["title"] = response.css("title::text").get()
        return item
''',
            'sitemap': f'''import scrapy
from scrapy.spiders import SitemapSpider


class {spider_name.capitalize()}Spider(SitemapSpider):
    """
    SitemapSpider template
    """
    name = "{spider_name}"
    sitemap_urls = ["http://example.com/sitemap.xml"]

    async def parse(self, response):
        """
        Parse the response

        Args:
            response: Response object
        """
        item = {{}}
        item["url"] = response.url
        item["title"] = response.css("title::text").get()
        return item
'''
        }

        return templates.get(template, templates['basic'])
