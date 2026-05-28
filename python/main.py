#!/usr/bin/env python3
import asyncio
import argparse
import json
import sys
import os
from typing import List, Dict
from scrapers.jd_scraper import JDScraper
from scrapers.tmall_scraper import TmallScraper
from scrapers.pdd_scraper import PDDScraper
from utils.cleaner import ProductCleaner
from utils.deduplicator import ProductDeduplicator


class PriceCrawler:
    def __init__(self):
        self.cleaner = ProductCleaner()
        self.deduplicator = ProductDeduplicator()
        self.scrapers = {
            'jd': JDScraper(),
            'tmall': TmallScraper(),
            'pdd': PDDScraper()
        }

    async def scrape_platform(self, platform: str, keyword: str, limit: int) -> List[Dict]:
        scraper = self.scrapers.get(platform)
        if not scraper:
            return []
        try:
            raw_products = await scraper.search(keyword, limit)
            return self.cleaner.clean_products(raw_products)
        except Exception as e:
            print(f'Error scraping {platform}: {e}', file=sys.stderr)
            return []

    async def scrape_all(self, keyword: str, platforms: List[str], limit: int) -> List[Dict]:
        tasks = [self.scrape_platform(p, keyword, limit) for p in platforms]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        all_products = []
        for result in results:
            if isinstance(result, list):
                all_products.extend(result)
        all_products = self.deduplicator.deduplicate(all_products)
        all_products.sort(key=lambda x: x['price'])
        return all_products

    def calculate_scores(self, products: List[Dict]) -> List[Dict]:
        if not products:
            return products
        avg_price = sum(p['price'] for p in products) / len(products)
        for product in products:
            product['score'] = self.scrapers[product['platform']].calculate_score(product, avg_price)
        return products

    def generate_statistics(self, products: List[Dict]) -> Dict:
        if not products:
            return {}
        prices = [p['price'] for p in products]
        sales = [p['sales'] for p in products]
        platform_count = {}
        for p in products:
            platform_count[p['platform']] = platform_count.get(p['platform'], 0) + 1
        return {
            'total': len(products),
            'minPrice': min(prices),
            'maxPrice': max(prices),
            'avgPrice': round(sum(prices) / len(prices), 2),
            'totalSales': sum(sales),
            'platformCount': platform_count
        }


async def main():
    parser = argparse.ArgumentParser(description='电商价格采集工具')
    parser.add_argument('keyword', help='搜索关键词')
    parser.add_argument('--platforms', nargs='+', default=['jd', 'tmall', 'pdd'],
                        choices=['jd', 'tmall', 'pdd'], help='要采集的平台')
    parser.add_argument('--limit', type=int, default=20, help='每个平台采集数量')
    parser.add_argument('--output', help='输出文件路径')
    parser.add_argument('--format', choices=['json', 'csv'], default='json', help='输出格式')
    args = parser.parse_args()
    crawler = PriceCrawler()
    print(f'正在采集关键词 "{args.keyword}" ...', file=sys.stderr)
    products = await crawler.scrape_all(args.keyword, args.platforms, args.limit)
    products = crawler.calculate_scores(products)
    statistics = crawler.generate_statistics(products)
    for idx, p in enumerate(products):
        p['id'] = f'{p["platform"]}_{idx + 1}'
    result = {
        'success': True,
        'data': {
            'keyword': args.keyword,
            'total': len(products),
            'products': products,
            'statistics': statistics
        }
    }
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            if args.format == 'csv':
                import csv
                if products:
                    headers = ['id', 'platform', 'name', 'price', 'sales', 'rating', 'shop', 'url']
                    writer = csv.DictWriter(f, fieldnames=headers)
                    writer.writeheader()
                    for p in products:
                        row = {k: p[k] for k in headers}
                        writer.writerow(row)
            else:
                json.dump(result, f, ensure_ascii=False, indent=2)
        print(f'结果已保存到 {args.output}', file=sys.stderr)
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    asyncio.run(main())
