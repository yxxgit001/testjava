import asyncio
import aiohttp
import json
from typing import List, Dict
from .base import BaseScraper


class TmallScraper(BaseScraper):
    def __init__(self):
        super().__init__('tmall')
        self.base_url = 'https://suggest.taobao.com/sug'

    async def search(self, keyword: str, limit: int = 20) -> List[Dict]:
        products = []
        try:
            async with aiohttp.ClientSession() as session:
                url = f'https://s.taobao.com/search?q={keyword}'
                html = await self.fetch(session, url)
                if html:
                    products = self._parse_html(html, limit)
        except Exception as e:
            print(f'Tmall scraper error: {e}')
        await asyncio.sleep(random.uniform(1, 2))
        return products

    def _parse_html(self, html: str, limit: int) -> List[Dict]:
        products = []
        import re
        from bs4 import BeautifulSoup
        try:
            soup = BeautifulSoup(html, 'lxml')
            items = soup.find_all('div', class_='item')[:limit]
            for idx, item in enumerate(items):
                try:
                    title_elem = item.find('a', class_='title')
                    name = title_elem.get_text(strip=True) if title_elem else ''
                    price_elem = item.find('span', class_='price')
                    price_text = price_elem.get_text(strip=True) if price_elem else '0'
                    price = float(re.search(r'[\d.]+', price_text).group()) if re.search(r'[\d.]+', price_text) else 0
                    shop_elem = item.find('a', class_='shop')
                    shop = shop_elem.get_text(strip=True) if shop_elem else ''
                    url_elem = item.find('a', class_='title')
                    url = 'https:' + url_elem['href'] if url_elem and 'href' in url_elem.attrs else ''
                    img_elem = item.find('img', class_='img')
                    img = 'https:' + img_elem['src'] if img_elem and 'src' in img_elem.attrs else ''
                    sales_elem = item.find('div', class_='deal-cnt')
                    sales_text = sales_elem.get_text(strip=True) if sales_elem else '0'
                    products.append({
                        'platform': 'tmall',
                        'name': name,
                        'price': price,
                        'sales': sales_text,
                        'rating': 4.7,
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
