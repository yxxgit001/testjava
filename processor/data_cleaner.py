import re
import math
from typing import List, Dict, Set
from datetime import datetime


class DataCleaner:
    """数据清洗和去重处理"""

    def __init__(self):
        self.processed_data = []

    def clean_all(self, products: List[Dict]) -> List[Dict]:
        """清洗所有商品数据"""
        cleaned = []
        seen_names: Set[str] = set()

        for product in products:
            cleaned_product = self.clean_product(product)

            if not cleaned_product:
                continue

            normalized_name = self.normalize_name(cleaned_product['name'])

            if normalized_name not in seen_names:
                seen_names.add(normalized_name)
                cleaned.append(cleaned_product)
            else:
                existing = self.find_existing(cleaned, normalized_name)
                if existing:
                    if cleaned_product['price'] < existing['price'] and cleaned_product['price'] > 0:
                        existing.update(cleaned_product)
                    existing['platform'] = f"{existing.get('platform', '')},{cleaned_product['platform']}"

        return cleaned

    def clean_product(self, product: Dict) -> Dict:
        """清洗单个商品数据"""
        cleaned = product.copy()

        cleaned['name'] = self.clean_name(product.get('name', ''))

        cleaned['price'] = self.clean_price(product.get('price', 0))

        cleaned['sales'] = self.clean_sales(product.get('sales', 0))

        cleaned['shop_score'] = self.clean_score(product.get('shop_score', 0))

        cleaned['shop_name'] = self.clean_shop_name(product.get('shop_name', ''))

        cleaned['url'] = self.clean_url(product.get('url', ''))

        if not cleaned['name'] or cleaned['price'] <= 0:
            return None

        return cleaned

    def clean_name(self, name: str) -> str:
        """清洗商品名称"""
        if not name:
            return ''

        name = re.sub(r'<[^>]+>', '', name)
        name = re.sub(r'【[^】]+】', '', name)
        name = re.sub(r'\[[^\]]+\]', '', name)
        name = re.sub(r'[^\w\s\u4e00-\u9fa5]', ' ', name)
        name = re.sub(r'\s+', ' ', name)
        name = name.strip()

        return name

    def clean_price(self, price) -> float:
        """清洗价格数据"""
        try:
            if isinstance(price, str):
                price = re.sub(r'[^\d.]', '', price)
            price = float(price)
            return round(price, 2) if 0 < price < 100000 else 0.0
        except (ValueError, TypeError):
            return 0.0

    def clean_sales(self, sales) -> int:
        """清洗销量数据"""
        try:
            if isinstance(sales, str):
                sales = sales.strip()
                if '万' in sales:
                    match = re.search(r'([\d.]+)', sales)
                    if match:
                        return int(float(match.group(1)) * 10000)
                elif '千' in sales:
                    match = re.search(r'([\d.]+)', sales)
                    if match:
                        return int(float(match.group(1)) * 1000)
                else:
                    match = re.search(r'(\d+)', sales)
                    if match:
                        return int(match.group(1))
            return max(0, int(sales))
        except (ValueError, TypeError):
            return 0

    def clean_score(self, score) -> float:
        """清洗评分数据"""
        try:
            if isinstance(score, str):
                score = re.sub(r'[^\d.]', '', score)
            score = float(score)
            return round(min(max(score, 0), 5), 1)
        except (ValueError, TypeError):
            return 0.0

    def clean_shop_name(self, shop_name: str) -> str:
        """清洗店铺名称"""
        if not shop_name:
            return ''
        shop_name = re.sub(r'<[^>]+>', '', shop_name)
        shop_name = re.sub(r'\s+', '', shop_name)
        return shop_name.strip()

    def clean_url(self, url: str) -> str:
        """清洗URL"""
        if not url:
            return ''
        url = url.strip()
        if url and not url.startswith('http'):
            url = 'https://' + url
        return url

    def normalize_name(self, name: str) -> str:
        """标准化商品名称用于去重比较"""
        name = name.lower()
        name = re.sub(r'[\d]+', 'N', name)
        name = re.sub(r'[^\w]', '', name)
        name = re.sub(r'N+', 'N', name)
        return name

    def find_existing(self, products: List[Dict], normalized_name: str) -> Dict:
        """在已清洗数据中查找重复项"""
        for product in products:
            if self.normalize_name(product.get('name', '')) == normalized_name:
                return product
        return None

    def sort_products(self, products: List[Dict], sort_by: str = 'price_asc') -> List[Dict]:
        """排序商品列表"""
        sort_functions = {
            'price_asc': lambda x: (x.get('price', 0), -x.get('sales', 0), -x.get('shop_score', 0)),
            'price_desc': lambda x: (-x.get('price', 0), -x.get('sales', 0)),
            'sales_desc': lambda x: (x.get('sales', 0), x.get('price', 0)),
            'score_desc': lambda x: (x.get('shop_score', 0), -x.get('price', 0)),
        }

        sort_func = sort_functions.get(sort_by, sort_functions['price_asc'])
        return sorted(products, key=sort_func)

    def get_statistics(self, products: List[Dict]) -> Dict:
        """获取数据统计信息"""
        if not products:
            return {
                'total': 0,
                'platforms': {},
                'price_range': {'min': 0, 'max': 0, 'avg': 0},
                'sales_range': {'min': 0, 'max': 0, 'avg': 0},
            }

        prices = [p.get('price', 0) for p in products]
        sales = [p.get('sales', 0) for p in products]

        platforms = {}
        for p in products:
            platform = p.get('platform', '未知')
            if ',' in platform:
                for pp in platform.split(','):
                    platforms[pp] = platforms.get(pp, 0) + 1
            else:
                platforms[platform] = platforms.get(platform, 0) + 1

        return {
            'total': len(products),
            'platforms': platforms,
            'price_range': {
                'min': min(prices) if prices else 0,
                'max': max(prices) if prices else 0,
                'avg': round(sum(prices) / len(prices), 2) if prices else 0,
            },
            'sales_range': {
                'min': min(sales) if sales else 0,
                'max': max(sales) if sales else 0,
                'avg': round(sum(sales) / len(sales), 0) if sales else 0,
            },
        }
