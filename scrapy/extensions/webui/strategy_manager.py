"""
Spider Strategy Management

Manages different crawling strategies and configurations
"""

import json
import logging
import os
from typing import Any, Dict, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class StrategyManager:
    """
    Manages spider crawling strategies

    Strategies define:
    - Crawling patterns (depth-first, breadth-first, etc.)
    - Rate limiting and politeness
    - Retry logic
    - Data extraction rules
    - Pipeline configurations
    """

    def __init__(self, crawler):
        self.crawler = crawler
        self.settings = crawler.settings

        # Strategy storage directory
        self.strategy_dir = self.settings.get(
            'WEBUI_STRATEGY_DIR',
            os.path.expanduser('~/.scrapy/strategies')
        )
        os.makedirs(self.strategy_dir, exist_ok=True)

        # Built-in strategies
        self._builtin_strategies = self._get_builtin_strategies()

    def _get_builtin_strategies(self) -> Dict[str, Dict[str, Any]]:
        """Get built-in strategy templates"""
        return {
            'polite': {
                'id': 'polite',
                'name': 'Polite Crawler',
                'description': 'Respectful crawling with delays and user-agent rotation',
                'type': 'builtin',
                'settings': {
                    'CONCURRENT_REQUESTS': 8,
                    'DOWNLOAD_DELAY': 2,
                    'RANDOMIZE_DOWNLOAD_DELAY': True,
                    'CONCURRENT_REQUESTS_PER_DOMAIN': 2,
                    'AUTOTHROTTLE_ENABLED': True,
                    'AUTOTHROTTLE_START_DELAY': 1,
                    'AUTOTHROTTLE_MAX_DELAY': 10,
                    'AUTOTHROTTLE_TARGET_CONCURRENCY': 2.0,
                    'ROBOTSTXT_OBEY': True,
                },
                'middlewares': {
                    'scrapy.downloadermiddlewares.useragent.UserAgentMiddleware': None,
                    'scrapy.downloadermiddlewares.retry.RetryMiddleware': 550,
                },
                'created_at': datetime.now().isoformat()
            },
            'aggressive': {
                'id': 'aggressive',
                'name': 'Aggressive Crawler',
                'description': 'Fast crawling with high concurrency',
                'type': 'builtin',
                'settings': {
                    'CONCURRENT_REQUESTS': 32,
                    'DOWNLOAD_DELAY': 0,
                    'CONCURRENT_REQUESTS_PER_DOMAIN': 16,
                    'AUTOTHROTTLE_ENABLED': False,
                    'ROBOTSTXT_OBEY': False,
                    'RETRY_ENABLED': True,
                    'RETRY_TIMES': 3,
                },
                'middlewares': {},
                'created_at': datetime.now().isoformat()
            },
            'deep_crawl': {
                'id': 'deep_crawl',
                'name': 'Deep Crawl',
                'description': 'For crawling deeply nested sites',
                'type': 'builtin',
                'settings': {
                    'DEPTH_LIMIT': 0,  # No limit
                    'DEPTH_PRIORITY': 1,
                    'SCHEDULER_DISK_QUEUE': 'scrapy.squeues.PickleFifoDiskQueue',
                    'SCHEDULER_MEMORY_QUEUE': 'scrapy.squeues.FifoMemoryQueue',
                    'CONCURRENT_REQUESTS': 16,
                    'DOWNLOAD_DELAY': 1,
                },
                'middlewares': {},
                'created_at': datetime.now().isoformat()
            },
            'breadth_first': {
                'id': 'breadth_first',
                'name': 'Breadth-First Crawl',
                'description': 'Crawl level by level (breadth-first)',
                'type': 'builtin',
                'settings': {
                    'DEPTH_PRIORITY': 1,
                    'SCHEDULER_DISK_QUEUE': 'scrapy.squeues.PickleFifoDiskQueue',
                    'SCHEDULER_MEMORY_QUEUE': 'scrapy.squeues.FifoMemoryQueue',
                    'CONCURRENT_REQUESTS': 16,
                },
                'middlewares': {},
                'created_at': datetime.now().isoformat()
            },
            'api_scraper': {
                'id': 'api_scraper',
                'name': 'API Scraper',
                'description': 'Optimized for API endpoints and JSON responses',
                'type': 'builtin',
                'settings': {
                    'CONCURRENT_REQUESTS': 32,
                    'DOWNLOAD_DELAY': 0.5,
                    'DEFAULT_REQUEST_HEADERS': {
                        'Accept': 'application/json',
                        'Content-Type': 'application/json',
                    },
                },
                'middlewares': {},
                'pipelines': {
                    'scrapy.pipelines.files.FilesPipeline': None,
                },
                'created_at': datetime.now().isoformat()
            },
            'javascript_heavy': {
                'id': 'javascript_heavy',
                'name': 'JavaScript-Heavy Sites',
                'description': 'For sites requiring JavaScript execution (requires splash/selenium)',
                'type': 'builtin',
                'settings': {
                    'DOWNLOAD_DELAY': 2,
                    'CONCURRENT_REQUESTS': 4,
                },
                'middlewares': {
                    # These would need to be installed separately
                    # 'scrapy_splash.SplashCookiesMiddleware': 723,
                    # 'scrapy_splash.SplashMiddleware': 725,
                },
                'note': 'Requires scrapy-splash or scrapy-selenium to be installed',
                'created_at': datetime.now().isoformat()
            }
        }

    def list_strategies(self) -> List[Dict[str, Any]]:
        """
        List all available strategies (builtin + custom)

        Returns:
            List of strategy dictionaries
        """
        strategies = []

        # Add builtin strategies
        for strategy_id, strategy in self._builtin_strategies.items():
            strategies.append(strategy)

        # Add custom strategies
        try:
            for filename in os.listdir(self.strategy_dir):
                if filename.endswith('.json'):
                    filepath = os.path.join(self.strategy_dir, filename)
                    with open(filepath, 'r') as f:
                        strategy = json.load(f)
                        strategy['type'] = 'custom'
                        strategies.append(strategy)
        except Exception as e:
            logger.error(f"Error loading custom strategies: {e}")

        return strategies

    def get_strategy(self, strategy_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a specific strategy by ID

        Args:
            strategy_id: Strategy identifier

        Returns:
            Strategy dictionary or None if not found
        """
        # Check builtin strategies
        if strategy_id in self._builtin_strategies:
            return self._builtin_strategies[strategy_id]

        # Check custom strategies
        filepath = os.path.join(self.strategy_dir, f"{strategy_id}.json")
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r') as f:
                    strategy = json.load(f)
                    strategy['type'] = 'custom'
                    return strategy
            except Exception as e:
                logger.error(f"Error loading strategy {strategy_id}: {e}")

        return None

    def create_strategy(self, strategy_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a new custom strategy

        Args:
            strategy_data: Strategy configuration dictionary

        Returns:
            Result dictionary with status and created strategy
        """
        try:
            # Validate required fields
            required_fields = ['id', 'name', 'description']
            for field in required_fields:
                if field not in strategy_data:
                    return {
                        'success': False,
                        'message': f'Missing required field: {field}'
                    }

            strategy_id = strategy_data['id']

            # Check if already exists
            if strategy_id in self._builtin_strategies:
                return {
                    'success': False,
                    'message': f'Strategy ID conflicts with builtin strategy'
                }

            filepath = os.path.join(self.strategy_dir, f"{strategy_id}.json")
            if os.path.exists(filepath):
                return {
                    'success': False,
                    'message': f'Strategy {strategy_id} already exists'
                }

            # Add metadata
            strategy_data['created_at'] = datetime.now().isoformat()
            strategy_data['updated_at'] = datetime.now().isoformat()

            # Save to file
            with open(filepath, 'w') as f:
                json.dump(strategy_data, f, indent=2)

            logger.info(f"Created strategy: {strategy_id}")

            return {
                'success': True,
                'message': f'Strategy {strategy_id} created successfully',
                'strategy': strategy_data
            }

        except Exception as e:
            logger.error(f"Error creating strategy: {e}")
            return {
                'success': False,
                'message': f'Failed to create strategy: {str(e)}'
            }

    def update_strategy(self, strategy_id: str,
                       strategy_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Update an existing custom strategy

        Args:
            strategy_id: Strategy identifier
            strategy_data: Updated strategy configuration

        Returns:
            Result dictionary or None if not found
        """
        # Cannot update builtin strategies
        if strategy_id in self._builtin_strategies:
            return {
                'success': False,
                'message': 'Cannot update builtin strategy'
            }

        filepath = os.path.join(self.strategy_dir, f"{strategy_id}.json")
        if not os.path.exists(filepath):
            return None

        try:
            # Load existing strategy
            with open(filepath, 'r') as f:
                existing_strategy = json.load(f)

            # Update fields
            existing_strategy.update(strategy_data)
            existing_strategy['updated_at'] = datetime.now().isoformat()

            # Save
            with open(filepath, 'w') as f:
                json.dump(existing_strategy, f, indent=2)

            logger.info(f"Updated strategy: {strategy_id}")

            return {
                'success': True,
                'message': f'Strategy {strategy_id} updated successfully',
                'strategy': existing_strategy
            }

        except Exception as e:
            logger.error(f"Error updating strategy {strategy_id}: {e}")
            return {
                'success': False,
                'message': f'Failed to update strategy: {str(e)}'
            }

    def delete_strategy(self, strategy_id: str) -> Dict[str, Any]:
        """
        Delete a custom strategy

        Args:
            strategy_id: Strategy identifier

        Returns:
            Result dictionary
        """
        # Cannot delete builtin strategies
        if strategy_id in self._builtin_strategies:
            return {
                'success': False,
                'message': 'Cannot delete builtin strategy'
            }

        filepath = os.path.join(self.strategy_dir, f"{strategy_id}.json")
        if not os.path.exists(filepath):
            return {
                'success': False,
                'message': f'Strategy {strategy_id} not found'
            }

        try:
            os.remove(filepath)
            logger.info(f"Deleted strategy: {strategy_id}")

            return {
                'success': True,
                'message': f'Strategy {strategy_id} deleted successfully'
            }
        except Exception as e:
            logger.error(f"Error deleting strategy {strategy_id}: {e}")
            return {
                'success': False,
                'message': f'Failed to delete strategy: {str(e)}'
            }

    def apply_strategy(self, strategy_id: str, spider_settings: Dict) -> Dict:
        """
        Apply a strategy to spider settings

        Args:
            strategy_id: Strategy to apply
            spider_settings: Current spider settings

        Returns:
            Updated settings dictionary
        """
        strategy = self.get_strategy(strategy_id)
        if not strategy:
            logger.warning(f"Strategy {strategy_id} not found")
            return spider_settings

        # Merge strategy settings
        if 'settings' in strategy:
            spider_settings.update(strategy['settings'])

        if 'middlewares' in strategy:
            if 'DOWNLOADER_MIDDLEWARES' not in spider_settings:
                spider_settings['DOWNLOADER_MIDDLEWARES'] = {}
            spider_settings['DOWNLOADER_MIDDLEWARES'].update(strategy['middlewares'])

        if 'pipelines' in strategy:
            if 'ITEM_PIPELINES' not in spider_settings:
                spider_settings['ITEM_PIPELINES'] = {}
            spider_settings['ITEM_PIPELINES'].update(strategy['pipelines'])

        logger.info(f"Applied strategy {strategy_id} to spider settings")
        return spider_settings
