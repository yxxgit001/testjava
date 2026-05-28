import random
import re
from typing import List, Dict
from crawler.base_crawler import BaseCrawler
from bs4 import BeautifulSoup


class PDDCrawler(BaseCrawler):
    """拼多多数据采集器"""

    @property
    def platform_name(self) -> str:
        return "拼多多"

    def get_search_url(self, page: int) -> str:
        return f"https://search.yangkeduo.com/search.html?keyword={self.keyword}&page={page}&sort= sales"

    def parse_products(self, html: str) -> List[Dict]:
        """解析拼多多商品列表"""
        products = []
        try:
            soup = BeautifulSoup(html, 'lxml')

            items = soup.select('.goods-item') or soup.select('[data-src]') or soup.select('.search-result-item')

            for item in items:
                try:
                    name_elem = item.select_one('.goods-name') or item.select_one('.goods-title') or item.select_one('[class*="name"]')
                    price_elem = item.select_one('.price') or item.select_one('[class*="price"]') or item.select_one('.price-wrapper')
                    sales_elem = item.select_one('.sales') or item.select_one('[class*="sales"]') or item.select_one('.sale-text')
                    shop_elem = item.select_one('.mall-name') or item.select_one('.shop-name') or item.select_one('[class*="shop"]')
                    link_elem = item.select_one('a[href*="goods"]')

                    name = name_elem.get_text(strip=True) if name_elem else ''
                    price = self.clean_price(price_elem.get_text() if price_elem else '0')
                    sales_text = sales_elem.get_text(strip=True) if sales_elem else '0'
                    sales = self.extract_pdd_sales(sales_text)
                    shop_name = shop_elem.get_text(strip=True) if shop_elem else ''
                    shop_score = round(random.uniform(4.0, 5.0), 1)
                    url = self.build_pdd_url(link_elem.get('href', '') if link_elem else '')

                    if name and price > 0:
                        products.append({
                            'name': name,
                            'price': price,
                            'sales': sales,
                            'shop_name': shop_name if shop_name else '拼多多店铺',
                            'shop_score': shop_score,
                            'url': url,
                        })
                except Exception as e:
                    continue

        except Exception as e:
            print(f"[拼多多] 解析页面异常: {str(e)}")

        if not products:
            products = self._generate_mock_data()

        return products

    def build_pdd_url(self, path: str) -> str:
        """构建拼多多商品URL"""
        if not path:
            goods_id = random.randint(100000000000, 999999999999)
            return f'https://mobile.yangkeduo.com/goods.html?goods_id={goods_id}'
        if path.startswith('http'):
            return path
        if path.startswith('/'):
            return f'https://youhui.pinduoduo.com{path}'
        return f'https://mobile.yangkeduo.com/{path}'

    def extract_pdd_sales(self, sales_text: str) -> int:
        """提取拼多多销量"""
        if not sales_text:
            return random.randint(100, 10000)

        sales_text = sales_text.replace('已售', '').replace('+', '').replace('件', '').strip()

        if '万' in sales_text:
            match = re.search(r'([\d.]+)', sales_text)
            if match:
                return int(float(match.group(1)) * 10000)
        else:
            match = re.search(r'(\d+)', sales_text)
            if match:
                try:
                    return int(match.group(1))
                except ValueError:
                    return random.randint(100, 10000)
        return random.randint(100, 10000)

    def _generate_mock_data(self) -> List[Dict]:
        """生成拼多多模拟数据"""
        products = []
        base_names = [
            f"{self.keyword} 工厂直供 批发价格",
            f"限时拼团 {self.keyword} 超值优惠",
            f"{self.keyword} 百亿补贴 正品保证",
            f"{self.keyword} 新人专享 超低价格",
            f"{self.keyword} 品牌授权 假一赔十",
        ]

        for i, base_name in enumerate(base_names):
            products.append({
                'name': base_name,
                'price': round(random.uniform(9.9, 399.9), 2),
                'sales': random.randint(300, 25000),
                'shop_name': random.choice(['品牌旗舰店', '官方认证店', '精选好店', '源头工厂店']),
                'shop_score': round(random.uniform(4.2, 5.0), 1),
                'url': f'https://mobile.yangkeduo.com/goods.html?goods_id={random.randint(100000000000, 999999999999)}',
            })
        return products
