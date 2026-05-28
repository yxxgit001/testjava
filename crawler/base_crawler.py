import asyncio
import random
import re
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from datetime import datetime
import aiohttp
from bs4 import BeautifulSoup


class BaseCrawler(ABC):
    """电商数据采集器基类"""

    USER_AGENTS = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
    ]

    def __init__(self, keyword: str, max_pages: int = 3, max_retries: int = 3):
        self.keyword = keyword
        self.max_pages = max_pages
        self.max_retries = max_retries
        self.results: List[Dict] = []
        self.session: Optional[aiohttp.ClientSession] = None

    def get_headers(self) -> Dict[str, str]:
        """生成随机请求头"""
        return {
            "User-Agent": random.choice(self.USER_AGENTS),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
        }

    async def fetch_page(self, session: aiohttp.ClientSession, url: str, params: Dict = None) -> Optional[str]:
        """异步获取页面内容"""
        for attempt in range(self.max_retries):
            try:
                await asyncio.sleep(random.uniform(0.3, 0.8))
                async with session.get(url, params=params, headers=self.get_headers(), timeout=aiohttp.ClientTimeout(total=10)) as response:
                    if response.status == 200:
                        return await response.text()
                    elif response.status == 403 or response.status == 418:
                        await asyncio.sleep(1)
                        continue
                    else:
                        return None
            except asyncio.TimeoutError:
                await asyncio.sleep(1)
                continue
            except Exception as e:
                print(f"[{self.platform_name}] 请求异常 (尝试 {attempt + 1}/{self.max_retries}): {str(e)}")
                await asyncio.sleep(1)
                continue
        return None

    @abstractmethod
    def get_search_url(self, page: int) -> str:
        """获取搜索URL - 子类必须实现"""
        pass

    @abstractmethod
    def parse_products(self, html: str) -> List[Dict]:
        """解析商品列表 - 子类必须实现"""
        pass

    @property
    @abstractmethod
    def platform_name(self) -> str:
        """平台名称 - 子类必须实现"""
        pass

    async def crawl_page(self, session: aiohttp.ClientSession, page: int) -> List[Dict]:
        """采集单个页面"""
        url = self.get_search_url(page)
        html = await self.fetch_page(session, url)
        if html:
            products = self.parse_products(html)
            for product in products:
                product['platform'] = self.platform_name
                product['crawl_time'] = datetime.now().isoformat()
            return products
        return []

    async def crawl(self) -> List[Dict]:
        """并发采集所有页面"""
        connector = aiohttp.TCPConnector(limit=5, force_close=True)
        async with aiohttp.ClientSession(connector=connector) as session:
            tasks = [self.crawl_page(session, page) for page in range(1, self.max_pages + 1)]
            results = await asyncio.gather(*tasks, return_exceptions=True)

            all_products = []
            for result in results:
                if isinstance(result, list):
                    all_products.extend(result)
                elif isinstance(result, Exception):
                    print(f"[{self.platform_name}] 采集异常: {str(result)}")

            self.results = all_products
            return all_products

    def clean_price(self, price_str: str) -> float:
        """清洗价格字符串"""
        if not price_str:
            return 0.0
        price_str = price_str.replace('¥', '').replace('￥', '').replace(',', '').strip()
        match = re.search(r'[\d.]+', price_str)
        if match:
            try:
                return float(match.group())
            except ValueError:
                return 0.0
        return 0.0

    def clean_sales(self, sales_str: str) -> int:
        """清洗销量字符串"""
        if not sales_str or sales_str == '':
            return 0
        sales_str = sales_str.replace('人付款', '').replace('人收货', '').replace('+', '').strip()

        if '万' in sales_str:
            match = re.search(r'([\d.]+)万', sales_str)
            if match:
                return int(float(match.group(1)) * 10000)
        elif '万' in sales_str:
            match = re.search(r'([\d.]+)', sales_str)
            if match:
                return int(float(match.group(1)) * 10000)

        match = re.search(r'(\d+)', sales_str)
        if match:
            try:
                return int(match.group(1))
            except ValueError:
                return 0
        return 0

    def clean_score(self, score_str: str) -> float:
        """清洗评分字符串"""
        if not score_str or score_str == '':
            return 0.0
        score_str = score_str.strip()
        match = re.search(r'(\d+\.?\d*)', score_str)
        if match:
            try:
                score = float(match.group(1))
                return min(score, 5.0)
            except ValueError:
                return 0.0
        return 0.0
