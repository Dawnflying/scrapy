"""
Spider Monitoring and Statistics

Tracks spider execution and collects statistics
"""

import logging
from collections import defaultdict, deque
from datetime import datetime
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class SpiderMonitor:
    """
    Monitor spider execution and collect statistics
    """

    def __init__(self, max_logs: int = 1000):
        self.max_logs = max_logs

        # Statistics
        self.stats: Dict[str, Dict[str, Any]] = defaultdict(lambda: {
            'requests_scheduled': 0,
            'responses_received': 0,
            'items_scraped': 0,
            'errors': 0,
            'start_time': None,
            'end_time': None,
            'status': 'idle'
        })

        # Logs buffer
        self.logs: deque = deque(maxlen=max_logs)

        # Active spiders
        self.active_spiders: Dict[str, Any] = {}

    def on_spider_opened(self, spider):
        """Called when spider is opened"""
        spider_name = spider.name

        self.stats[spider_name]['start_time'] = datetime.now()
        self.stats[spider_name]['status'] = 'running'
        self.stats[spider_name]['spider_name'] = spider_name

        self.active_spiders[spider_name] = {
            'spider': spider,
            'start_time': datetime.now()
        }

        self._add_log('INFO', f"Spider {spider_name} opened")
        logger.info(f"Monitor: Spider {spider_name} opened")

    def on_spider_closed(self, spider, reason):
        """Called when spider is closed"""
        spider_name = spider.name

        self.stats[spider_name]['end_time'] = datetime.now()
        self.stats[spider_name]['status'] = 'finished'
        self.stats[spider_name]['close_reason'] = reason

        if spider_name in self.active_spiders:
            del self.active_spiders[spider_name]

        self._add_log('INFO', f"Spider {spider_name} closed: {reason}")
        logger.info(f"Monitor: Spider {spider_name} closed with reason: {reason}")

    def on_spider_error(self, spider, failure, response):
        """Called when spider has an error"""
        spider_name = spider.name
        self.stats[spider_name]['errors'] += 1

        error_msg = str(failure.value) if hasattr(failure, 'value') else str(failure)
        self._add_log(
            'ERROR',
            f"Spider {spider_name} error: {error_msg}",
            spider=spider_name
        )

        logger.error(f"Monitor: Spider {spider_name} error: {error_msg}")

    def on_item_scraped(self, spider, item):
        """Called when an item is scraped"""
        spider_name = spider.name
        self.stats[spider_name]['items_scraped'] += 1

        # Optionally log items (can be verbose)
        # self._add_log('DEBUG', f"Item scraped: {item}", spider=spider_name)

    def on_request_scheduled(self, spider, request):
        """Called when a request is scheduled"""
        spider_name = spider.name
        self.stats[spider_name]['requests_scheduled'] += 1

    def on_response_received(self, spider, response, request):
        """Called when a response is received"""
        spider_name = spider.name
        self.stats[spider_name]['responses_received'] += 1

        self._add_log(
            'DEBUG',
            f"Response received: {response.url} (status: {response.status})",
            spider=spider_name
        )

    def get_stats(self, spider_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Get statistics for all spiders or a specific spider

        Args:
            spider_name: Optional spider name to filter by

        Returns:
            Dictionary of statistics
        """
        if spider_name:
            return dict(self.stats.get(spider_name, {}))

        # Return all stats
        all_stats = {}
        for name, stats in self.stats.items():
            all_stats[name] = dict(stats)

        # Add summary
        all_stats['_summary'] = {
            'total_spiders': len(self.stats),
            'active_spiders': len(self.active_spiders),
            'total_requests': sum(s['requests_scheduled'] for s in self.stats.values()),
            'total_responses': sum(s['responses_received'] for s in self.stats.values()),
            'total_items': sum(s['items_scraped'] for s in self.stats.values()),
            'total_errors': sum(s['errors'] for s in self.stats.values())
        }

        return all_stats

    def get_logs(self, limit: int = 100, level: str = 'INFO',
                spider_name: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get recent logs

        Args:
            limit: Maximum number of logs to return
            level: Minimum log level (DEBUG, INFO, WARNING, ERROR)
            spider_name: Optional spider name to filter by

        Returns:
            List of log entries
        """
        # Define log level priorities
        level_priority = {
            'DEBUG': 0,
            'INFO': 1,
            'WARNING': 2,
            'ERROR': 3
        }

        min_priority = level_priority.get(level.upper(), 1)

        # Filter logs
        filtered_logs = []
        for log in self.logs:
            log_priority = level_priority.get(log['level'], 0)

            # Check level filter
            if log_priority < min_priority:
                continue

            # Check spider filter
            if spider_name and log.get('spider') != spider_name:
                continue

            filtered_logs.append(log)

        # Return most recent logs
        return list(filtered_logs)[-limit:]

    def get_active_spiders(self) -> Dict[str, Any]:
        """
        Get information about currently active spiders

        Returns:
            Dictionary of active spider information
        """
        result = {}

        for spider_name, spider_info in self.active_spiders.items():
            stats = self.stats[spider_name]
            runtime = datetime.now() - spider_info['start_time']

            result[spider_name] = {
                'name': spider_name,
                'start_time': spider_info['start_time'].isoformat(),
                'runtime_seconds': runtime.total_seconds(),
                'requests': stats['requests_scheduled'],
                'responses': stats['responses_received'],
                'items': stats['items_scraped'],
                'errors': stats['errors'],
                'status': stats['status']
            }

        return result

    def reset_stats(self, spider_name: Optional[str] = None):
        """
        Reset statistics

        Args:
            spider_name: Optional spider name to reset (resets all if not provided)
        """
        if spider_name:
            if spider_name in self.stats:
                del self.stats[spider_name]
                self._add_log('INFO', f"Reset stats for spider {spider_name}")
        else:
            self.stats.clear()
            self._add_log('INFO', "Reset all statistics")

    def clear_logs(self):
        """Clear all logs"""
        self.logs.clear()
        logger.info("Monitor: Logs cleared")

    def _add_log(self, level: str, message: str, spider: Optional[str] = None):
        """
        Add a log entry

        Args:
            level: Log level (DEBUG, INFO, WARNING, ERROR)
            message: Log message
            spider: Optional spider name
        """
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'level': level,
            'message': message,
            'spider': spider
        }

        self.logs.append(log_entry)

    def get_spider_performance(self, spider_name: str) -> Optional[Dict[str, Any]]:
        """
        Get performance metrics for a spider

        Args:
            spider_name: Name of the spider

        Returns:
            Performance metrics dictionary or None
        """
        if spider_name not in self.stats:
            return None

        stats = self.stats[spider_name]

        # Calculate runtime
        start_time = stats.get('start_time')
        end_time = stats.get('end_time') or datetime.now()

        if start_time:
            runtime = (end_time - start_time).total_seconds()
        else:
            runtime = 0

        # Calculate rates
        requests_per_sec = stats['requests_scheduled'] / runtime if runtime > 0 else 0
        responses_per_sec = stats['responses_received'] / runtime if runtime > 0 else 0
        items_per_sec = stats['items_scraped'] / runtime if runtime > 0 else 0

        # Calculate success rate
        total_responses = stats['responses_received']
        success_rate = ((total_responses - stats['errors']) / total_responses * 100
                       if total_responses > 0 else 0)

        return {
            'spider_name': spider_name,
            'runtime_seconds': runtime,
            'requests_per_second': round(requests_per_sec, 2),
            'responses_per_second': round(responses_per_sec, 2),
            'items_per_second': round(items_per_sec, 2),
            'success_rate': round(success_rate, 2),
            'total_requests': stats['requests_scheduled'],
            'total_responses': stats['responses_received'],
            'total_items': stats['items_scraped'],
            'total_errors': stats['errors'],
            'status': stats['status']
        }
