import asyncio
import aiohttp
import random
import time
from typing import List, Dict, Optional
from abc import ABC, abstractmethod


class BaseScraper(ABC):
    def __init__(self, platform: str, timeout: int = 30):
        self.platform = platform
        self.timeout = timeout
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15'
        ]

    def get_headers(self) -> Dict:
        return {
            'User-Agent': random.choice(self.user_agents),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
        }

    async def fetch(self, session: aiohttp.ClientSession, url: str, retries: int = 3) -> Optional[str]:
        for _ in range(retries):
            try:
                async with session.get(url, headers=self.get_headers(), timeout=self.timeout) as response:
                    if response.status == 200:
                        return await response.text()
                    await asyncio.sleep(random.uniform(1, 3))
            except Exception as e:
                await asyncio.sleep(random.uniform(1, 3))
        return None

    @abstractmethod
    async def search(self, keyword: str, limit: int = 20) -> List[Dict]:
        pass

    def calculate_score(self, product: Dict, avg_price: float) -> float:
        sales_normalized = min(product['sales'] / 100000, 1.0) if product['sales'] > 0 else 0
        rating_normalized = product['rating'] / 5.0 if product['rating'] > 0 else 0
        price_competitiveness = max(0, 1 - (product['price'] / avg_price)) if avg_price > 0 else 0
        score = (sales_normalized * 0.4 + rating_normalized * 0.3 + price_competitiveness * 0.3) * 100
        return round(score, 2)
