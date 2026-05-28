#!/usr/bin/env python3
"""
Price Hunter Web服务器
提供API接口和静态文件服务
"""

import asyncio
import json
import os
import sys
from datetime import datetime
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import threading

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from crawler.jd_crawler import JDCrawler
from crawler.tb_crawler import TBCrawler
from crawler.pdd_crawler import PDDCrawler
from processor.data_cleaner import DataCleaner
from processor.analyzer import ProductAnalyzer


class PriceHunterHandler(SimpleHTTPRequestHandler):
    """HTTP请求处理器"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=os.path.join(os.path.dirname(__file__), '..'), **kwargs)

    def do_GET(self):
        """处理GET请求"""
        parsed_path = urlparse(self.path)

        if parsed_path.path == '/api/demo':
            self.send_json_response(self.get_demo_data())
        elif parsed_path.path.startswith('/api/search'):
            query = parse_qs(parsed_path.query)
            keyword = query.get('keyword', [''])[0]
            platforms = query.get('platforms', ['jd,tb,pdd'])[0].split(',')
            asyncio.run(self.handle_search(keyword, platforms))
        elif parsed_path.path == '/':
            self.path = '/web/index.html'
            super().do_GET()
        else:
            super().do_GET()

    async def handle_search(self, keyword: str, platforms: list):
        """处理搜索请求"""
        try:
            crawlers = []
            platform_map = {'jd': JDCrawler, 'tb': TBCrawler, 'pdd': PDDCrawler}

            for platform in platforms:
                if platform in platform_map:
                    crawler_class = platformMap[platform]
                    crawler = crawler_class(keyword, max_pages=2)
                    crawlers.append(crawler)

            all_products = []
            for crawler in crawlers:
                try:
                    products = await crawler.crawl()
                    all_products.extend(products)
                except Exception as e:
                    print(f"采集器错误: {e}")

            cleaner = DataCleaner()
            analyzer = ProductAnalyzer()

            cleaned = cleaner.clean_all(all_products)
            sorted_products = cleaner.sort_products(cleaned, 'price_asc')
            analyzed_products = analyzer.analyze(sorted_products)
            stats = cleaner.get_statistics(analyzed_products)
            chart_data = analyzer.generate_chart_data(analyzed_products)

            results = {
                'success': True,
                'keyword': keyword,
                'products': analyzed_products,
                'statistics': stats,
                'chart_data': chart_data,
                'crawl_time': datetime.now().isoformat(),
            }

            self.send_json_response(results)

        except Exception as e:
            self.send_json_response({'success': False, 'error': str(e)}, status=500)

    def get_demo_data(self):
        """获取示例数据"""
        sample_products = [
            {'name': 'AirPods Pro 2代 主动降噪 空间音频', 'price': 1799.00, 'sales': 250000, 'shop_score': 4.9, 'platform': '京东', 'shop_name': 'Apple官方旗舰店', 'url': 'https://item.jd.com/100012043894.html', 'labels': [{'icon': '⭐', 'name': '销量冠军', 'type': 'top_sales'}, {'icon': '🛡️', 'name': '高分店铺', 'type': 'high_score'}], 'value_score': 92.5},
            {'name': '华为FreeBuds Pro 3 麒麟芯片 智能降噪', 'price': 1299.00, 'sales': 180000, 'shop_score': 4.8, 'platform': '京东', 'shop_name': '华为官方旗舰店', 'url': 'https://item.jd.com/100056989238.html', 'labels': [{'icon': '🏆', 'name': '超值推荐', 'type': 'best_value'}], 'value_score': 88.3},
            {'name': '小米Redmi Buds 4 Pro 主动降噪 超长续航', 'price': 329.00, 'sales': 150000, 'shop_score': 4.7, 'platform': '淘宝', 'shop_name': '小米官方旗舰店', 'url': 'https://item.taobao.com/item.htm?id=6789012345678', 'labels': [{'icon': '💰', 'name': '最低价', 'type': 'lowest_price'}], 'value_score': 85.6},
            {'name': 'Sony WF-1000XM5 真无线降噪耳机 Hi-Res', 'price': 2199.00, 'sales': 85000, 'shop_score': 4.9, 'platform': '拼多多', 'shop_name': '索尼数码旗舰店', 'url': 'https://mobile.yangkeduo.com/goods.html?goods_id=123456789012', 'labels': [{'icon': '🛡️', 'name': '高分店铺', 'type': 'high_score'}], 'value_score': 78.2},
            {'name': '漫步者NeoBuds Pro 蓝牙耳机 Hi-Res认证', 'price': 498.00, 'sales': 120000, 'shop_score': 4.6, 'platform': '京东', 'shop_name': '漫步者旗舰店', 'url': 'https://item.jd.com/100026677888.html', 'labels': [{'icon': '🏆', 'name': '超值推荐', 'type': 'best_value'}, {'icon': '💰', 'name': '最低价', 'type': 'lowest_price'}], 'value_score': 82.4},
            {'name': '三星Galaxy Buds2 Pro 智能降噪 24bit高保真', 'price': 1099.00, 'sales': 65000, 'shop_score': 4.7, 'platform': '淘宝', 'shop_name': '三星官方旗舰店', 'url': 'https://item.taobao.com/item.htm?id=6789012345680', 'labels': [{'icon': '⭐', 'name': '销量冠军', 'type': 'top_sales'}], 'value_score': 79.8},
            {'name': 'OPPO Enco X2 丹拿调音 深度降噪', 'price': 699.00, 'sales': 95000, 'shop_score': 4.5, 'platform': '拼多多', 'shop_name': 'OPPO官方旗舰店', 'url': 'https://mobile.yangkeduo.com/goods.html?goods_id=123456789013', 'labels': [{'icon': '🏆', 'name': '超值推荐', 'type': 'best_value'}], 'value_score': 81.2},
            {'name': ' Beats Studio Buds + 定制声学平台', 'price': 1399.00, 'sales': 45000, 'shop_score': 4.6, 'platform': '京东', 'shop_name': 'Beats官方旗舰店', 'url': 'https://item.jd.com/100045678901.html', 'labels': [{'icon': '🛡️', 'name': '高分店铺', 'type': 'high_score'}], 'value_score': 75.6},
            {'name': 'vivo TWS 3 Pro 独立专业音频芯片', 'price': 499.00, 'sales': 55000, 'shop_score': 4.4, 'platform': '淘宝', 'shop_name': 'vivo官方旗舰店', 'url': 'https://item.taobao.com/item.htm?id=6789012345682', 'labels': [{'icon': '💰', 'name': '最低价', 'type': 'lowest_price'}], 'value_score': 77.3},
            {'name': '一加Buds Pro 2 40dB深度降噪 录音室级调音', 'price': 749.00, 'sales': 72000, 'shop_score': 4.5, 'platform': '拼多多', 'shop_name': '一加官方旗舰店', 'url': 'https://mobile.yangkeduo.com/goods.html?goods_id=123456789014', 'labels': [{'icon': '🏆', 'name': '超值推荐', 'type': 'best_value'}, {'icon': '⭐', 'name': '销量冠军', 'type': 'top_sales'}], 'value_score': 80.9},
        ]

        chart_data = {
            'price_distribution': [
                {'range': '¥500以下', 'count': 4},
                {'range': '¥500-1000', 'count': 2},
                {'range': '¥1000-1500', 'count': 2},
                {'range': '¥1500-2000', 'count': 1},
                {'range': '¥2000以上', 'count': 1},
            ],
            'platform_comparison': [
                {'platform': '京东', 'count': 4, 'avg_price': 1248.75, 'avg_sales': 119750, 'avg_score': 4.7},
                {'platform': '淘宝', 'count': 3, 'avg_price': 642.33, 'avg_sales': 86667, 'avg_score': 4.53},
                {'platform': '拼多多', 'count': 3, 'avg_price': 1115.67, 'avg_sales': 84000, 'avg_score': 4.53},
            ],
            'top_products': sample_products[:5],
        }

        stats = {
            'total': 10,
            'platforms': {'京东': 4, '淘宝': 3, '拼多多': 3},
            'price_range': {'min': 329.00, 'max': 2199.00, 'avg': 964.00},
            'sales_range': {'min': 45000, 'max': 250000, 'avg': 102100},
        }

        return {
            'success': True,
            'keyword': '无线蓝牙耳机',
            'products': sample_products,
            'statistics': stats,
            'chart_data': chart_data,
            'crawl_time': datetime.now().isoformat(),
            'is_demo': True,
        }

    def send_json_response(self, data: dict, status: int = 200):
        """发送JSON响应"""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

        response = json.dumps(data, ensure_ascii=False).encode('utf-8')
        self.wfile.write(response)

    def log_message(self, format, *args):
        """自定义日志格式"""
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {args[0]}")


def run_server(port: int = 8080):
    """运行Web服务器"""
    server_address = ('', port)
    httpd = HTTPServer(server_address, PriceHunterHandler)

    print(f"""
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║   🏷️ Price Hunter - 电商价格采集与对比工具                ║
║                                                          ║
║   🌐 Web界面已启动: http://localhost:{port}               ║
║   📊 API接口: http://localhost:{port}/api/demo           ║
║                                                          ║
║   按 Ctrl+C 停止服务器                                   ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
    """)

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n\n👋 服务器已停止")
        httpd.shutdown()


if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    run_server(port)
