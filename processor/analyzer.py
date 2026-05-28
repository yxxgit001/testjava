import math
from typing import List, Dict, Tuple
from datetime import datetime


class ProductAnalyzer:
    """商品数据分析和性价比推荐"""

    def __init__(self):
        self.recommendation_labels = {
            'best_value': {'icon': '🏆', 'name': '超值推荐', 'threshold': 80},
            'top_sales': {'icon': '⭐', 'name': '销量冠军', 'threshold': 0.1},
            'lowest_price': {'icon': '💰', 'name': '最低价', 'threshold': 0.8},
            'high_score': {'icon': '🛡️', 'name': '高分店铺', 'threshold': 5.0},
        }

    def analyze(self, products: List[Dict]) -> List[Dict]:
        """分析商品数据并添加推荐标签"""
        if not products:
            return products

        products = self.calculate_value_score(products)
        products = self.add_recommendation_labels(products)

        return products

    def calculate_value_score(self, products: List[Dict]) -> List[Dict]:
        """计算性价比得分"""
        if not products:
            return products

        prices = [p.get('price', 0) for p in products]
        sales = [p.get('sales', 0) for p in products]
        scores = [p.get('shop_score', 0) for p in products]

        min_price, max_price = min(prices), max(prices)
        max_sales = max(sales) if sales else 1

        price_range = max_price - min_price if max_price != min_price else 1

        for product in products:
            price = product.get('price', 0)
            sales_val = product.get('sales', 0)
            score_val = product.get('shop_score', 0)

            sales_score = (math.log(sales_val + 1) / math.log(max_sales + 1)) * 100 if sales_val > 0 else 0
            score_score = (score_val / 5.0) * 100 if score_val > 0 else 0
            price_score = ((max_price - price) / price_range) * 100 if price_range > 0 else 50

            value_score = (sales_score * 0.4 + score_score * 0.3 + price_score * 0.3)

            product['value_score'] = round(value_score, 1)

        return products

    def add_recommendation_labels(self, products: List[Dict]) -> List[Dict]:
        """添加推荐标签"""
        if not products:
            return products

        sorted_by_sales = sorted(products, key=lambda x: x.get('sales', 0), reverse=True)
        sales_threshold_idx = max(0, int(len(sorted_by_sales) * self.recommendation_labels['top_sales']['threshold']))

        avg_price = sum(p.get('price', 0) for p in products) / len(products)
        low_price_threshold = avg_price * 0.8

        for product in products:
            labels = []

            if product.get('value_score', 0) >= self.recommendation_labels['best_value']['threshold']:
                labels.append({
                    'icon': self.recommendation_labels['best_value']['icon'],
                    'name': self.recommendation_labels['best_value']['name'],
                    'type': 'best_value'
                })

            product_idx = sorted_by_sales.index(product) if product in sorted_by_sales else -1
            if 0 <= product_idx < sales_threshold_idx:
                labels.append({
                    'icon': self.recommendation_labels['top_sales']['icon'],
                    'name': self.recommendation_labels['top_sales']['name'],
                    'type': 'top_sales'
                })

            if product.get('price', 0) <= low_price_threshold:
                labels.append({
                    'icon': self.recommendation_labels['lowest_price']['icon'],
                    'name': self.recommendation_labels['lowest_price']['name'],
                    'type': 'lowest_price'
                })

            if product.get('shop_score', 0) >= self.recommendation_labels['high_score']['threshold']:
                labels.append({
                    'icon': self.recommendation_labels['high_score']['icon'],
                    'name': self.recommendation_labels['high_score']['name'],
                    'type': 'high_score'
                })

            product['labels'] = labels

        return products

    def generate_price_distribution(self, products: List[Dict], buckets: int = 5) -> List[Dict]:
        """生成价格分布数据"""
        if not products:
            return []

        prices = [p.get('price', 0) for p in products]
        min_price = min(prices)
        max_price = max(prices)

        if min_price == max_price:
            return [{'range': f'¥{min_price:.2f}', 'count': len(products)}]

        bucket_size = (max_price - min_price) / buckets
        distribution = []

        for i in range(buckets):
            bucket_min = min_price + i * bucket_size
            bucket_max = min_price + (i + 1) * bucket_size
            count = sum(1 for p in prices if bucket_min <= p < bucket_max or (i == buckets - 1 and p == bucket_max))

            label = f"¥{bucket_min:.0f}-{bucket_max:.0f}"
            if i == 0:
                label = f"¥{bucket_min:.0f}以下"
            elif i == buckets - 1:
                label = f"¥{bucket_max:.0f}以上"

            distribution.append({'range': label, 'count': count, 'min': bucket_min, 'max': bucket_max})

        return distribution

    def generate_platform_comparison(self, products: List[Dict]) -> List[Dict]:
        """生成平台对比数据"""
        platform_stats = {}

        for product in products:
            platform = product.get('platform', '未知')
            if ',' in platform:
                platform = platform.split(',')[0]

            if platform not in platform_stats:
                platform_stats[platform] = {
                    'platform': platform,
                    'count': 0,
                    'total_price': 0,
                    'total_sales': 0,
                    'total_score': 0,
                    'prices': [],
                    'sales': [],
                    'scores': [],
                }

            stats = platform_stats[platform]
            price = product.get('price', 0)
            sales = product.get('sales', 0)
            score = product.get('shop_score', 0)

            stats['count'] += 1
            stats['total_price'] += price
            stats['total_sales'] += sales
            stats['total_score'] += score
            stats['prices'].append(price)
            stats['sales'].append(sales)
            stats['scores'].append(score)

        result = []
        for platform, stats in platform_stats.items():
            if stats['count'] > 0:
                result.append({
                    'platform': platform,
                    'count': stats['count'],
                    'avg_price': round(stats['total_price'] / stats['count'], 2),
                    'avg_sales': int(stats['total_sales'] / stats['count']),
                    'avg_score': round(stats['total_score'] / stats['count'], 1),
                    'min_price': min(stats['prices']),
                    'max_price': max(stats['prices']),
                })

        return sorted(result, key=lambda x: x['count'], reverse=True)

    def generate_top_products(self, products: List[Dict], limit: int = 10) -> List[Dict]:
        """生成TOP榜单"""
        sorted_by_sales = sorted(products, key=lambda x: x.get('sales', 0), reverse=True)[:limit]

        result = []
        for idx, product in enumerate(sorted_by_sales, 1):
            p = product.copy()
            p['rank'] = idx
            result.append(p)

        return result

    def generate_chart_data(self, products: List[Dict]) -> Dict:
        """生成图表所需数据"""
        return {
            'price_distribution': self.generate_price_distribution(products),
            'platform_comparison': self.generate_platform_comparison(products),
            'top_products': self.generate_top_products(products, 10),
        }
