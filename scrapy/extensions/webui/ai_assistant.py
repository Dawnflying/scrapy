"""
AI Assistant for Spider Development

Provides AI-powered features:
- Spider code generation from descriptions
- Web page structure analysis
- Spider optimization suggestions
- XPath/CSS selector generation
"""

import json
import logging
import re
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


class AIAssistant:
    """
    AI assistant for spider development

    Supports integration with various LLM providers:
    - OpenAI (GPT-4, GPT-3.5)
    - Anthropic (Claude)
    - Local models (Ollama, etc.)
    """

    def __init__(self, api_key: Optional[str] = None, model: str = 'gpt-4'):
        self.api_key = api_key
        self.model = model
        self.enabled = bool(api_key)

        if not self.enabled:
            logger.warning(
                "AI Assistant disabled: No API key provided. "
                "Set WEBUI_AI_API_KEY to enable AI features."
            )

    def generate_spider(self, description: str, url: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate spider code from natural language description

        Args:
            description: Natural language description of what to scrape
            url: Optional target URL for analysis

        Returns:
            Dictionary with generated code and metadata
        """
        if not self.enabled:
            return self._get_mock_spider_generation(description, url)

        try:
            # Construct prompt for LLM
            prompt = self._build_spider_generation_prompt(description, url)

            # Call LLM API
            response = self._call_llm(prompt)

            # Parse response
            spider_code = self._extract_code_from_response(response)

            return {
                'success': True,
                'code': spider_code,
                'description': description,
                'url': url,
                'suggestions': self._extract_suggestions(response)
            }

        except Exception as e:
            logger.error(f"Error generating spider: {e}")
            return {
                'success': False,
                'error': str(e),
                'fallback': self._get_mock_spider_generation(description, url)
            }

    def analyze_page(self, url: Optional[str] = None,
                    html: Optional[str] = None) -> Dict[str, Any]:
        """
        Analyze web page structure and suggest extraction strategies

        Args:
            url: URL to analyze
            html: HTML content to analyze

        Returns:
            Dictionary with analysis results and suggestions
        """
        if not self.enabled:
            return self._get_mock_page_analysis(url)

        try:
            prompt = self._build_page_analysis_prompt(url, html)
            response = self._call_llm(prompt)

            return {
                'success': True,
                'analysis': response,
                'selectors': self._extract_selectors(response),
                'structure': self._extract_structure(response),
                'suggestions': self._extract_suggestions(response)
            }

        except Exception as e:
            logger.error(f"Error analyzing page: {e}")
            return {
                'success': False,
                'error': str(e),
                'fallback': self._get_mock_page_analysis(url)
            }

    def optimize_spider(self, spider_code: str) -> Dict[str, Any]:
        """
        Suggest optimizations for existing spider code

        Args:
            spider_code: Current spider code

        Returns:
            Dictionary with optimization suggestions
        """
        if not self.enabled:
            return self._get_mock_optimization(spider_code)

        try:
            prompt = self._build_optimization_prompt(spider_code)
            response = self._call_llm(prompt)

            return {
                'success': True,
                'optimizations': self._extract_optimizations(response),
                'improved_code': self._extract_code_from_response(response),
                'explanation': response
            }

        except Exception as e:
            logger.error(f"Error optimizing spider: {e}")
            return {
                'success': False,
                'error': str(e),
                'fallback': self._get_mock_optimization(spider_code)
            }

    def generate_selectors(self, html: str, description: str) -> Dict[str, Any]:
        """
        Generate CSS/XPath selectors for specific data

        Args:
            html: HTML content
            description: Description of what to extract

        Returns:
            Dictionary with suggested selectors
        """
        if not self.enabled:
            return self._get_mock_selectors(description)

        try:
            prompt = f"""
Given this HTML content and extraction goal, suggest the best CSS and XPath selectors:

Goal: {description}

HTML (truncated):
{html[:2000]}

Provide:
1. CSS selector
2. XPath selector
3. Explanation of why these selectors are reliable
4. Alternative selectors if the primary ones fail
"""

            response = self._call_llm(prompt)

            return {
                'success': True,
                'css_selector': self._extract_css_selector(response),
                'xpath_selector': self._extract_xpath_selector(response),
                'explanation': response
            }

        except Exception as e:
            logger.error(f"Error generating selectors: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    # ==================== LLM Integration ====================

    def _call_llm(self, prompt: str) -> str:
        """
        Call the configured LLM API

        Args:
            prompt: Prompt to send to LLM

        Returns:
            LLM response text
        """
        # This is a placeholder for actual LLM integration
        # In production, you would integrate with OpenAI, Anthropic, etc.

        if 'gpt' in self.model.lower():
            return self._call_openai(prompt)
        elif 'claude' in self.model.lower():
            return self._call_anthropic(prompt)
        else:
            return self._call_local_model(prompt)

    def _call_openai(self, prompt: str) -> str:
        """Call OpenAI API"""
        try:
            import openai
            openai.api_key = self.api_key

            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert Scrapy developer."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=2000
            )

            return response.choices[0].message.content

        except ImportError:
            logger.error("OpenAI library not installed. Install with: pip install openai")
            raise
        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            raise

    def _call_anthropic(self, prompt: str) -> str:
        """Call Anthropic Claude API"""
        try:
            import anthropic

            client = anthropic.Anthropic(api_key=self.api_key)
            message = client.messages.create(
                model=self.model,
                max_tokens=2000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            return message.content[0].text

        except ImportError:
            logger.error("Anthropic library not installed. Install with: pip install anthropic")
            raise
        except Exception as e:
            logger.error(f"Anthropic API error: {e}")
            raise

    def _call_local_model(self, prompt: str) -> str:
        """Call local model (e.g., Ollama)"""
        try:
            import requests

            response = requests.post(
                'http://localhost:11434/api/generate',
                json={
                    'model': self.model,
                    'prompt': prompt,
                    'stream': False
                }
            )

            return response.json()['response']

        except Exception as e:
            logger.error(f"Local model API error: {e}")
            raise

    # ==================== Prompt Building ====================

    def _build_spider_generation_prompt(self, description: str,
                                       url: Optional[str] = None) -> str:
        """Build prompt for spider generation"""
        prompt = f"""
Generate a Scrapy spider based on this description:

{description}
"""

        if url:
            prompt += f"\nTarget URL: {url}"

        prompt += """

Requirements:
1. Use async def parse() method
2. Include proper error handling
3. Add logging statements
4. Follow Scrapy best practices
5. Include docstrings
6. Extract relevant data into dictionaries

Return only the Python code for the spider class.
"""

        return prompt

    def _build_page_analysis_prompt(self, url: Optional[str] = None,
                                   html: Optional[str] = None) -> str:
        """Build prompt for page analysis"""
        prompt = "Analyze this web page and suggest data extraction strategies:\n\n"

        if url:
            prompt += f"URL: {url}\n\n"

        if html:
            prompt += f"HTML (truncated):\n{html[:3000]}\n\n"

        prompt += """
Provide:
1. Page structure overview
2. Recommended CSS selectors for common data
3. Recommended XPath selectors
4. Potential challenges (JavaScript rendering, pagination, etc.)
5. Suggested crawling strategy
"""

        return prompt

    def _build_optimization_prompt(self, spider_code: str) -> str:
        """Build prompt for spider optimization"""
        return f"""
Review this Scrapy spider code and suggest optimizations:

```python
{spider_code}
```

Focus on:
1. Performance improvements
2. Error handling
3. Code organization
4. Scrapy best practices
5. Selector efficiency
6. Memory usage

Provide improved code and explain each optimization.
"""

    # ==================== Response Parsing ====================

    def _extract_code_from_response(self, response: str) -> str:
        """Extract Python code from LLM response"""
        # Try to find code in markdown code blocks
        code_match = re.search(r'```python\n(.*?)\n```', response, re.DOTALL)
        if code_match:
            return code_match.group(1)

        # Try to find code in generic code blocks
        code_match = re.search(r'```\n(.*?)\n```', response, re.DOTALL)
        if code_match:
            return code_match.group(1)

        # Return the whole response if no code blocks found
        return response

    def _extract_suggestions(self, response: str) -> list:
        """Extract suggestions from LLM response"""
        suggestions = []
        # Look for numbered lists or bullet points
        for match in re.finditer(r'(?:^|\n)(?:\d+\.|-)\s*(.+)', response):
            suggestions.append(match.group(1))
        return suggestions

    def _extract_selectors(self, response: str) -> Dict[str, list]:
        """Extract CSS and XPath selectors from response"""
        css_selectors = re.findall(r'["\']([^"\']+::(?:text|attr)[^"\']*)["\']', response)
        xpath_selectors = re.findall(r'["\']//[^"\']+["\']', response)

        return {
            'css': css_selectors,
            'xpath': xpath_selectors
        }

    def _extract_structure(self, response: str) -> str:
        """Extract page structure information"""
        # Simple extraction - in production, this would be more sophisticated
        return response

    def _extract_optimizations(self, response: str) -> list:
        """Extract optimization suggestions"""
        return self._extract_suggestions(response)

    def _extract_css_selector(self, response: str) -> Optional[str]:
        """Extract CSS selector from response"""
        match = re.search(r'CSS[:\s]+["\']([^"\']+)["\']', response, re.IGNORECASE)
        return match.group(1) if match else None

    def _extract_xpath_selector(self, response: str) -> Optional[str]:
        """Extract XPath selector from response"""
        match = re.search(r'XPath[:\s]+["\']([^"\']+)["\']', response, re.IGNORECASE)
        return match.group(1) if match else None

    # ==================== Mock Responses (for when AI is disabled) ====================

    def _get_mock_spider_generation(self, description: str,
                                   url: Optional[str] = None) -> Dict[str, Any]:
        """Get mock spider generation response"""
        spider_name = re.sub(r'[^a-z0-9]+', '_', description.lower())[:30]

        code = f'''import scrapy


class {spider_name.capitalize()}Spider(scrapy.Spider):
    """
    {description}
    """
    name = "{spider_name}"
    start_urls = ["{url or 'http://example.com'}"]

    async def parse(self, response):
        """Parse the response"""
        self.logger.info(f"Parsing {{response.url}}")

        # TODO: Implement extraction logic based on:
        # {description}

        yield {{
            'url': response.url,
            'title': response.css('title::text').get(),
            # Add more fields as needed
        }}
'''

        return {
            'success': True,
            'code': code,
            'description': description,
            'url': url,
            'note': 'AI disabled - this is a basic template. Set WEBUI_AI_API_KEY to enable AI generation.'
        }

    def _get_mock_page_analysis(self, url: Optional[str] = None) -> Dict[str, Any]:
        """Get mock page analysis response"""
        return {
            'success': True,
            'analysis': f'Page analysis for {url or "unknown URL"}',
            'selectors': {
                'css': ['title::text', 'h1::text', 'p::text'],
                'xpath': ['//title/text()', '//h1/text()', '//p/text()']
            },
            'structure': 'Standard HTML page structure',
            'suggestions': [
                'Identify main content container',
                'Extract text from headings and paragraphs',
                'Check for pagination',
                'Handle JavaScript-rendered content if needed'
            ],
            'note': 'AI disabled - showing generic analysis. Set WEBUI_AI_API_KEY to enable AI analysis.'
        }

    def _get_mock_optimization(self, spider_code: str) -> Dict[str, Any]:
        """Get mock optimization response"""
        return {
            'success': True,
            'optimizations': [
                'Add error handling with try-except blocks',
                'Use Item classes instead of dictionaries',
                'Implement proper logging',
                'Add request/response callbacks',
                'Consider using ItemLoaders for data extraction',
                'Add user-agent rotation',
                'Implement rate limiting with AutoThrottle'
            ],
            'improved_code': spider_code,
            'note': 'AI disabled - showing generic suggestions. Set WEBUI_AI_API_KEY to enable AI optimization.'
        }

    def _get_mock_selectors(self, description: str) -> Dict[str, Any]:
        """Get mock selector generation response"""
        return {
            'success': True,
            'css_selector': 'div.content::text',
            'xpath_selector': '//div[@class="content"]/text()',
            'explanation': f'Generic selectors for: {description}',
            'note': 'AI disabled - showing generic selectors. Set WEBUI_AI_API_KEY to enable AI selector generation.'
        }
