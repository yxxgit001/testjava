#!/usr/bin/env python3
"""
Price Hunter - 电商商品价格自动化采集与对比工具
命令行主程序
"""

import asyncio
import json
import sys
import os
from datetime import datetime
from typing import List, Dict, Optional
import click
from colorama import init, Fore, Style

from crawler.jd_crawler import JDCrawler
from crawler.tb_crawler import TBCrawler
from crawler.pdd_crawler import PDDCrawler
from processor.data_cleaner import DataCleaner
from processor.analyzer import ProductAnalyzer

init(autoreset=True)


class PriceHunter:
    """价格猎手主程序"""

    PLATFORM_CRAWLERS = {
        'jd': JDCrawler,
        'tb': TBCrawler,
        'pdd': PDDCrawler,
    }

    PLATFORM_NAMES = {
        'jd': '京东',
        'tb': '淘宝',
        'pdd': '拼多多',
    }

    def __init__(self, keyword: str, platforms: List[str] = None, max_pages: int = 3):
        self.keyword = keyword
        self.platforms = platforms or ['jd', 'tb', 'pdd']
        self.max_pages = max_pages
        self.cleaner = DataCleaner()
        self.analyzer = ProductAnalyzer()
        self.results = []
        self.start_time = None

    async def crawl_all(self) -> List[Dict]:
        """并发采集所有平台数据"""
        self.start_time = datetime.now()
        print(f"\n{Fore.CYAN}{'='*60}")
        print(f"{Fore.CYAN}🔍 开始采集: {self.keyword}")
        print(f"{Fore.CYAN}📦 采集平台: {', '.join([self.PLATFORM_NAMES.get(p, p) for p in self.platforms])}")
        print(f"{Fore.CYAN}📄 每页数量: {self.max_pages} 页")
        print(f"{Fore.CYAN}{'='*60}\n")

        tasks = []
        for platform in self.platforms:
            if platform in self.PLATFORM_CRAWLERS:
                crawler_class = self.PLATFORM_CRAWLERS[platform]
                crawler = crawler_class(self.keyword, self.max_pages)
                tasks.append(self.run_crawler(crawler))

        platform_results = await asyncio.gather(*tasks, return_exceptions=True)

        all_products = []
        for idx, result in enumerate(platform_results):
            if isinstance(result, list):
                platform_name = self.PLATFORM_NAMES.get(self.platforms[idx], self.platforms[idx])
                print(f"{Fore.GREEN}✓ {platform_name}: 采集到 {len(result)} 条数据")
                all_products.extend(result)
            elif isinstance(result, Exception):
                print(f"{Fore.RED}✗ {self.platforms[idx]}: 采集失败 - {str(result)}")

        return all_products

    async def run_crawler(self, crawler) -> List[Dict]:
        """运行单个采集器"""
        try:
            return await crawler.crawl()
        except Exception as e:
            print(f"{Fore.RED}✗ {crawler.platform_name}: 采集异常 - {str(e)}")
            return []

    def process_results(self, products: List[Dict]) -> Dict:
        """处理采集结果"""
        print(f"\n{Fore.YELLOW}⚙️ 正在处理数据...")

        cleaned = self.cleaner.clean_all(products)
        sorted_products = self.cleaner.sort_products(cleaned, 'price_asc')
        analyzed_products = self.analyzer.analyze(sorted_products)

        stats = self.cleaner.get_statistics(analyzed_products)
        chart_data = self.analyzer.generate_chart_data(analyzed_products)

        elapsed = (datetime.now() - self.start_time).total_seconds() if self.start_time else 0

        return {
            'keyword': self.keyword,
            'products': analyzed_products,
            'statistics': stats,
            'chart_data': chart_data,
            'crawl_time': datetime.now().isoformat(),
            'elapsed_seconds': round(elapsed, 2),
        }

    def display_results(self, results: Dict):
        """显示处理结果"""
        products = results.get('products', [])
        stats = results.get('statistics', {})

        print(f"\n{Fore.GREEN}{'='*60}")
        print(f"{Fore.GREEN}📊 采集完成!")
        print(f"{Fore.GREEN}⏱️ 耗时: {results.get('elapsed_seconds', 0)} 秒")
        print(f"{Fore.GREEN}📦 总商品数: {stats.get('total', 0)}")
        print(f"{Fore.GREEN}{'='*60}\n")

        for platform, count in stats.get('platforms', {}).items():
            print(f"  • {platform}: {count} 件")

        print(f"\n{Fore.CYAN}💰 价格区间: ¥{stats.get('price_range', {}).get('min', 0):.2f} - ¥{stats.get('price_range', {}).get('max', 0):.2f}")
        print(f"{Fore.CYAN}📈 平均价格: ¥{stats.get('price_range', {}).get('avg', 0):.2f}")
        print(f"{Fore.CYAN}🛒 平均销量: {stats.get('sales_range', {}).get('avg', 0):.0f}")

        print(f"\n{Fore.YELLOW}{'─'*100}")
        print(f"{Fore.YELLOW}{'商品名称':<40} {'价格':>8} {'销量':>10} {'评分':>6} {'平台':>8} {'标签':<15}")
        print(f"{Fore.YELLOW}{'─'*100}")

        for idx, product in enumerate(products[:20], 1):
            name = product.get('name', '')[:38]
            price = f"¥{product.get('price', 0):.2f}"
            sales = self.format_number(product.get('sales', 0))
            score = f"{product.get('shop_score', 0):.1f}"
            platform = product.get('platform', '')[:6]
            labels = ' '.join([l['icon'] for l in product.get('labels', [])[:2]])

            label_text = f"{Fore.GREEN}{labels}" if labels else ""

            print(f"{Fore.WHITE}{name:<40} {Fore.YELLOW}{price:>8} {Fore.CYAN}{sales:>10} {Fore.BLUE}{score:>6} {Fore.MAGENTA}{platform:>8} {label_text}")

            if idx % 5 == 0:
                print(f"{Fore.YELLOW}{'─'*100}")

        if len(products) > 20:
            print(f"\n{Fore.YELLOW}... 还有 {len(products) - 20} 件商品，请使用 --export 导出查看全部")

        print(f"\n{Fore.GREEN}✅ 推荐商品:")
        recommended = [p for p in products if p.get('labels')]
        if recommended:
            for product in recommended[:5]:
                labels = ' '.join([f"{Fore.GREEN}{l['name']}" for l in product.get('labels', [])])
                print(f"  {Fore.YELLOW}• {product.get('name', '')[:50]}")
                print(f"    {Fore.CYAN}¥{product.get('price', 0):.2f} | 销量: {self.format_number(product.get('sales', 0))} | {labels}")
        else:
            print(f"  {Fore.YELLOW}暂无特别推荐")

    def format_number(self, num: int) -> str:
        """格式化数字显示"""
        if num >= 10000:
            return f"{num/10000:.1f}万"
        return str(num)

    def export_results(self, results: Dict, format: str = 'json', filepath: str = None):
        """导出结果"""
        if not filepath:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            safe_keyword = self.keyword.replace(' ', '_')
            filepath = f"data/{safe_keyword}_{timestamp}.{format}"

        os.makedirs(os.path.dirname(filepath), exist_ok=True)

        if format == 'json':
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
        elif format == 'csv':
            import csv
            products = results.get('products', [])
            if products:
                with open(filepath, 'w', encoding='utf-8-sig', newline='') as f:
                    fieldnames = ['name', 'price', 'sales', 'shop_score', 'platform', 'shop_name', 'url', 'value_score']
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                    for p in products:
                        row = {k: p.get(k, '') for k in fieldnames}
                        row['labels'] = ','.join([l['name'] for l in p.get('labels', [])])
                        writer.writerow(row)

        print(f"\n{Fore.GREEN}📁 数据已导出: {filepath}")
        return filepath


@click.group()
@click.version_option(version='1.0.0')
def cli():
    """🏷️ Price Hunter - 电商价格采集与对比工具"""
    pass


@cli.command()
@click.argument('keyword')
@click.option('--platforms', '-p', default='jd,tb,pdd', help='采集平台 (jd,tb,pdd)')
@click.option('--pages', '-n', default=3, help='每平台采集页数')
@click.option('--export', '-e', default=None, type=click.Choice(['json', 'csv']), help='导出格式')
@click.option('--output', '-o', default=None, help='输出文件路径')
@click.option('--display/--no-display', default=True, help='显示结果')
def search(keyword: str, platforms: str, pages: int, export: str, output: str, display: bool):
    """搜索并采集商品价格信息"""

    platform_list = [p.strip().lower() for p in platforms.split(',')]

    hunter = PriceHunter(keyword, platform_list, pages)

    try:
        products = asyncio.run(hunter.crawl_all())

        if not products:
            print(f"\n{Fore.RED}❌ 未采集到任何数据，请检查网络连接或稍后重试")
            sys.exit(1)

        results = hunter.process_results(products)

        if display:
            hunter.display_results(results)

        if export:
            output_path = hunter.export_results(results, export, output)
            print(f"{Fore.GREEN}✅ 导出成功: {output_path}")

        print(f"\n{Fore.CYAN}💡 提示: 使用 'python web/server.py' 启动网页版本查看可视化图表\n")

    except KeyboardInterrupt:
        print(f"\n\n{Fore.YELLOW}⚠️ 用户中断采集")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Fore.RED}❌ 发生错误: {str(e)}")
        sys.exit(1)


@cli.command()
@click.option('--port', '-p', default=8080, help='服务端口')
def serve(port: int):
    """启动Web演示服务器"""
    import subprocess
    import sys

    server_path = os.path.join(os.path.dirname(__file__), 'web', 'server.py')
    if os.path.exists(server_path):
        print(f"{Fore.GREEN}🌐 启动Web服务器: http://localhost:{port}")
        subprocess.run([sys.executable, server_path, str(port)])
    else:
        print(f"{Fore.RED}❌ Web服务器文件不存在: {server_path}")


@cli.command()
def demo():
    """展示示例数据"""
    print(f"\n{Fore.CYAN}{'='*60}")
    print(f"{Fore.CYAN}📊 Price Hunter 示例数据演示")
    print(f"{Fore.CYAN}{'='*60}\n")

    sample_keyword = "无线蓝牙耳机"

    sample_products = [
        {
            'name': 'AirPods Pro 2代 主动降噪 空间音频',
            'price': 1799.00,
            'sales': 250000,
            'shop_score': 4.9,
            'platform': '京东',
            'shop_name': 'Apple官方旗舰店',
            'url': 'https://item.jd.com/100012043894.html',
            'labels': [{'icon': '⭐', 'name': '销量冠军'}, {'icon': '🛡️', 'name': '高分店铺'}],
            'value_score': 92.5,
        },
        {
            'name': '华为FreeBuds Pro 3 麒麟芯片 智能降噪',
            'price': 1299.00,
            'sales': 180000,
            'shop_score': 4.8,
            'platform': '京东',
            'shop_name': '华为官方旗舰店',
            'url': 'https://item.jd.com/100056989238.html',
            'labels': [{'icon': '🏆', 'name': '超值推荐'}],
            'value_score': 88.3,
        },
        {
            'name': '小米Redmi Buds 4 Pro 主动降噪 超长续航',
            'price': 329.00,
            'sales': 150000,
            'shop_score': 4.7,
            'platform': '淘宝',
            'shop_name': '小米官方旗舰店',
            'url': 'https://item.taobao.com/item.htm?id=6789012345678',
            'labels': [{'icon': '💰', 'name': '最低价'}],
            'value_score': 85.6,
        },
        {
            'name': 'Sony WF-1000XM5 真无线降噪耳机 Hi-Res',
            'price': 2199.00,
            'sales': 85000,
            'shop_score': 4.9,
            'platform': '拼多多',
            'shop_name': '索尼数码旗舰店',
            'url': 'https://mobile.yangkeduo.com/goods.html?goods_id=123456789012',
            'labels': [{'icon': '🛡️', 'name': '高分店铺'}],
            'value_score': 78.2,
        },
        {
            'name': '漫步者NeoBuds Pro 蓝牙耳机 Hi-Res认证',
            'price': 498.00,
            'sales': 120000,
            'shop_score': 4.6,
            'platform': '京东',
            'shop_name': '漫步者旗舰店',
            'url': 'https://item.jd.com/100026677888.html',
            'labels': [{'icon': '🏆', 'name': '超值推荐'}, {'icon': '💰', 'name': '最低价'}],
            'value_score': 82.4,
        },
    ]

    print(f"{Fore.YELLOW}关键词: {sample_keyword}")
    print(f"{Fore.YELLOW}{'─'*100}")
    print(f"{Fore.YELLOW}{'商品名称':<40} {'价格':>8} {'销量':>10} {'评分':>6} {'平台':>8} {'标签'}")
    print(f"{Fore.YELLOW}{'─'*100}")

    for product in sample_products:
        name = product['name'][:38]
        price = f"¥{product['price']:.2f}"
        sales = hunter.format_number(product['sales']) if 'hunter' in dir() else f"{product['sales']//10000:.1f}万"
        score = f"{product['shop_score']:.1f}"
        platform = product['platform']
        labels = ' '.join([l['icon'] for l in product['labels']])

        print(f"{Fore.WHITE}{name:<40} {Fore.YELLOW}{price:>8} {Fore.CYAN}{sales:>10} {Fore.BLUE}{score:>6} {Fore.MAGENTA}{platform:>8} {Fore.GREEN}{labels}")

    print(f"\n{Fore.GREEN}✅ 示例数据展示完成")
    print(f"{Fore.CYAN}💡 运行 'python price_hunter.py search \"蓝牙耳机\"' 查看实时采集结果")
    print(f"{Fore.CYAN}💡 运行 'python price_hunter.py serve' 启动网页版本\n")


if __name__ == '__main__':
    cli()
