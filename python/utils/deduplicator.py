from difflib import SequenceMatcher
from typing import List, Dict


class ProductDeduplicator:
    def __init__(self, similarity_threshold: float = 0.8, price_diff_threshold: float = 0.1):
        self.similarity_threshold = similarity_threshold
        self.price_diff_threshold = price_diff_threshold

    def calculate_similarity(self, name1: str, name2: str) -> float:
        return SequenceMatcher(None, name1, name2).ratio()

    def calculate_price_diff(self, price1: float, price2: float) -> float:
        if max(price1, price2) == 0:
            return 0
        return abs(price1 - price2) / max(price1, price2)

    def is_duplicate(self, product1: Dict, product2: Dict) -> bool:
        name_sim = self.calculate_similarity(product1['name'], product2['name'])
        price_diff = self.calculate_price_diff(product1['price'], product2['price'])
        return name_sim > self.similarity_threshold and price_diff < self.price_diff_threshold

    def deduplicate(self, products: List[Dict]) -> List[Dict]:
        if not products:
            return []
        unique_products = [products[0]]
        for product in products[1:]:
            is_dup = False
            for unique in unique_products:
                if self.is_duplicate(product, unique):
                    if product['sales'] > unique['sales']:
                        unique_products.remove(unique)
                        unique_products.append(product)
                    is_dup = True
                    break
            if not is_dup:
                unique_products.append(product)
        return unique_products

    def deduplicate_by_platform(self, products: List[Dict]) -> List[Dict]:
        platform_products = {}
        for product in products:
            platform = product.get('platform', 'unknown')
            if platform not in platform_products:
                platform_products[platform] = []
            platform_products[platform].append(product)
        result = []
        for platform, prods in platform_products.items():
            result.extend(self.deduplicate(prods))
        return result
