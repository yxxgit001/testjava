import re
import json
from datetime import datetime
from typing import Dict, List, Optional


class ProductCleaner:
    @staticmethod
    def clean_name(name: str) -> str:
        name = re.sub(r'<[^>]+>', '', name)
        name = re.sub(r'[^\w\s\-\u4e00-\u9fa5()]（）]', '', name)
        name = re.sub(r'\s+', ' ', name)
        return name.strip()

    @staticmethod
    def parse_price(price_str) -> Optional[float]:
        if price_str is None:
            return None
        price_str = str(price_str).replace(',', '').replace('¥', '').replace('元', '')
        match = re.search(r'(\d+\.?\d*)', price_str)
        if match:
            return float(match.group(1))
        return None

    @staticmethod
    def normalize_sales(sales_str) -> int:
        if sales_str is None:
            return 0
        sales_str = str(sales_str)
        match = re.search(r'([\d.]+)', sales_str)
        if not match:
            return 0
        num = float(match.group(1))
        if '万' in sales_str or 'w' in sales_str.lower():
            num *= 10000
        elif '千' in sales_str or 'k' in sales_str.lower():
            num *= 1000
        return int(num)

    @staticmethod
    def normalize_rating(rating_str) -> float:
        if rating_str is None:
            return 0.0
        rating_str = str(rating_str)
        match = re.search(r'([\d.]+)', rating_str)
        if match:
            return float(match.group(1))
        return 0.0

    @staticmethod
    def clean_product(raw_product: Dict) -> Optional[Dict]:
        name = raw_product.get('name', '')
        if not name:
            return None
        name = ProductCleaner.clean_name(name)
        if len(name) < 5:
            return None
        price = ProductCleaner.parse_price(raw_product.get('price'))
        if price is None or price <= 0:
            return None
        sales = ProductCleaner.normalize_sales(raw_product.get('sales'))
        rating = ProductCleaner.normalize_rating(raw_product.get('rating'))
        return {
            'name': name,
            'price': price,
            'originalPrice': ProductCleaner.parse_price(raw_product.get('originalPrice')),
            'sales': sales,
            'rating': rating,
            'shop': raw_product.get('shop', ''),
            'url': raw_product.get('url', ''),
            'image': raw_product.get('image', ''),
            'platform': raw_product.get('platform', ''),
            'crawlTime': datetime.now().isoformat()
        }

    @staticmethod
    def clean_products(raw_products: List[Dict]) -> List[Dict]:
        cleaned = []
        for raw in raw_products:
            product = ProductCleaner.clean_product(raw)
            if product:
                cleaned.append(product)
        return cleaned
