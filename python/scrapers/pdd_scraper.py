import asyncio
import aiohttp
import json
from typing import List, Dict
from .base import BaseScraper


class PDDScraper(BaseScraper):
    def __init__(self):
        super().__init__('pdd')
        self.base_url = 'https://mobile.yangkeduo.com/search_result.html'

    async def search(self, keyword: str, limit: int = 20) -> List[Dict]:
        products = []
        try:
            async with aiohttp.ClientSession() as session:
                url = f'{self.base_url}?search_key={keyword}'
                html = await self.fetch(session, url)
                if html:
                    products = self._parse_html(html, limit)
        except Exception as e:
            print(f'Pdd scraper error: {e}')
        await asyncio.sleep(random.uniform(1, 2))
        return products

    def _parse_html(self, html: str, limit: int) -> List[Dict]:
        products = []
        import re
        from bs4 import BeautifulSoup
        try:
            soup = BeautifulSoup(html, 'lxml')
            items = soup.find_all('div', class_='goods-item')[:limit]
            for idx, item in enumerate(items):
                try:
                    name_elem = item.find('span', class_='goods-title')
                    name = name_elem.get_text(strip=True) if name_elem else ''
                    price_elem = item.find('span', class_='price')
                    price_text = price_elem.get_text(strip=True) if price_elem else '0'
                    price = float(re.search(r'[\d.]+', price_text).group()) if re.search(r'[\d.]+', price_text) else 0
                    shop_elem = item.find('span', class_='mall-name')
                    shop = shop_elem.get_text(strip=True) if shop_elem else ''
                    url_elem = item.find('a')
                    url = 'https://mobile.yangkeduo.com' + url_elem['href'] if url_elem and 'href' in url_elem.attrs else ''
                    img_elem = item.find('img')
                    img = img_elem['src'] if img_elem and 'src' in img_elem.attrs else ''
                    products.append({
                        'platform': 'pdd',
                        'name': name,
                        'price': price,
                        'sales': '0',
                        'rating': 4.6,
                        'shop': shop,
                        'url': url,
                        'image': img
                    })
                except:
                    continue
        except:
            pass
        return products


import random
