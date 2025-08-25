#!/usr/bin/env python3
"""
数据处理管道使用示例
演示如何在爬虫中使用 data_processing.py 中的各种管道
"""

import scrapy
from urllib.parse import urljoin
from scrapy.crawler import CrawlerProcess

# 添加examples目录到Python路径
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'examples'))

from examples.data_processing import JsonPipeline, CsvPipeline, ExcelPipeline, DatabasePipeline, DataProcessor


class EnhancedSpider(scrapy.Spider):
    """
    使用数据处理管道的增强爬虫示例
    """
    name = 'enhanced_spider'
    allowed_domains = ['books.toscrape.com']
    start_urls = ['http://books.toscrape.com/']
    
    def parse(self, response):
        """
        解析网页内容，提取书籍信息
        """
        print(f"正在爬取: {response.url}")
        
        # 提取所有书籍信息
        books = response.css('article.product_pod')
        
        for book in books:
            # 提取书籍标题
            title = book.css('h3 a::attr(title)').get()
            
            # 提取书籍链接
            book_url = book.css('h3 a::attr(href)').get()
            if book_url:
                book_url = urljoin(response.url, book_url)
            
            # 提取价格
            price = book.css('p.price_color::text').get()
            
            # 提取评分
            rating = book.css('p.star-rating::attr(class)').get()
            if rating:
                rating = rating.split()[-1]  # 提取评分等级
            
            # 提取库存状态
            availability = book.css('p.instock.availability::text').get()
            in_stock = 'In stock' in str(availability) if availability else False
            
            yield {
                'title': title,
                'price': price,
                'rating': rating,
                'url': book_url,
                'in_stock': in_stock,
                'availability': availability,
                'source_url': response.url
            }
        
        # 只爬取前几页作为示例
        next_page = response.css('li.next a::attr(href)').get()
        if next_page and 'page-2' in response.url or 'page-2' not in response.url:
            next_page = urljoin(response.url, next_page)
            if 'page-3' not in next_page:  # 限制只爬取前2页
                print(f"找到下一页: {next_page}")
                yield scrapy.Request(next_page, callback=self.parse)


def run_with_json_pipeline():
    """
    使用 JSON 管道运行爬虫
    """
    print("🚀 运行爬虫 - 使用 JSON 管道")
    print("-" * 50)
    
    process = CrawlerProcess(settings={
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'DOWNLOAD_DELAY': 1,
        'CONCURRENT_REQUESTS': 8,
        'AUTOTHROTTLE_ENABLED': True,
        'HTTPCACHE_ENABLED': True,
        'LOG_LEVEL': 'INFO',
        
        # 配置管道
        'ITEM_PIPELINES': {
            'examples.data_processing.JsonPipeline': 300,
        },
        
        # 配置输出文件
        'JSON_OUTPUT_FILE': 'output/enhanced_data.json',
    })
    
    process.crawl(EnhancedSpider)
    process.start()


def run_with_csv_pipeline():
    """
    使用 CSV 管道运行爬虫
    """
    print("🚀 运行爬虫 - 使用 CSV 管道")
    print("-" * 50)
    
    process = CrawlerProcess(settings={
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'DOWNLOAD_DELAY': 1,
        'CONCURRENT_REQUESTS': 8,
        'AUTOTHROTTLE_ENABLED': True,
        'HTTPCACHE_ENABLED': True,
        'LOG_LEVEL': 'INFO',
        
        # 配置管道
        'ITEM_PIPELINES': {
            'examples.data_processing.CsvPipeline': 300,
        },
        
        # 配置输出文件
        'CSV_OUTPUT_FILE': 'output/enhanced_data.csv',
    })
    
    process.crawl(EnhancedSpider)
    process.start()


def run_with_excel_pipeline():
    """
    使用 Excel 管道运行爬虫
    """
    print("🚀 运行爬虫 - 使用 Excel 管道")
    print("-" * 50)
    
    process = CrawlerProcess(settings={
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'DOWNLOAD_DELAY': 1,
        'CONCURRENT_REQUESTS': 8,
        'AUTOTHROTTLE_ENABLED': True,
        'HTTPCACHE_ENABLED': True,
        'LOG_LEVEL': 'INFO',
        
        # 配置管道
        'ITEM_PIPELINES': {
            'examples.data_processing.ExcelPipeline': 300,
        },
        
        # 配置输出文件
        'EXCEL_OUTPUT_FILE': 'output/enhanced_data.xlsx',
    })
    
    process.crawl(EnhancedSpider)
    process.start()


def run_with_database_pipeline():
    """
    使用数据库管道运行爬虫
    """
    print("🚀 运行爬虫 - 使用数据库管道")
    print("-" * 50)
    
    process = CrawlerProcess(settings={
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'DOWNLOAD_DELAY': 1,
        'CONCURRENT_REQUESTS': 8,
        'AUTOTHROTTLE_ENABLED': True,
        'HTTPCACHE_ENABLED': True,
        'LOG_LEVEL': 'INFO',
        
        # 配置管道
        'ITEM_PIPELINES': {
            'examples.data_processing.DatabasePipeline': 300,
        },
        
        # 配置数据库文件
        'DATABASE_FILE': 'output/enhanced_data.db',
    })
    
    process.crawl(EnhancedSpider)
    process.start()


def run_with_multiple_pipelines():
    """
    使用多个管道同时运行爬虫
    """
    print("🚀 运行爬虫 - 使用多个管道")
    print("-" * 50)
    
    process = CrawlerProcess(settings={
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'DOWNLOAD_DELAY': 1,
        'CONCURRENT_REQUESTS': 8,
        'AUTOTHROTTLE_ENABLED': True,
        'HTTPCACHE_ENABLED': True,
        'LOG_LEVEL': 'INFO',
        
        # 配置多个管道 (数字越小优先级越高)
        'ITEM_PIPELINES': {
            'examples.data_processing.JsonPipeline': 300,
            'examples.data_processing.CsvPipeline': 400,
            'examples.data_processing.ExcelPipeline': 500,
            'examples.data_processing.DatabasePipeline': 600,
        },
        
        # 配置各种输出文件
        'JSON_OUTPUT_FILE': 'output/multi_enhanced_data.json',
        'CSV_OUTPUT_FILE': 'output/multi_enhanced_data.csv',
        'EXCEL_OUTPUT_FILE': 'output/multi_enhanced_data.xlsx',
        'DATABASE_FILE': 'output/multi_enhanced_data.db',
    })
    
    process.crawl(EnhancedSpider)
    process.start()


def demonstrate_data_processor():
    """
    演示直接使用 DataProcessor 类
    """
    print("🔧 演示 DataProcessor 数据处理功能")
    print("-" * 50)
    
    # 创建数据处理器
    processor = DataProcessor()
    
    # 模拟一些原始数据
    raw_items = [
        {
            'title': '  A Light in the Attic   ',
            'price': '£51.77',
            'rating': 'Three',
            'url': 'http://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html',
            'in_stock': True
        },
        {
            'title': 'Tipping the Velvet',
            'price': '£53.74',
            'rating': 'One',
            'url': 'http://books.toscrape.com/catalogue/tipping-the-velvet_999/index.html',
            'in_stock': False
        },
        {
            'title': '',  # 无效数据
            'price': 'invalid_price',
            'rating': 'Five',
            'url': '',  # 无效数据
            'in_stock': True
        }
    ]
    
    print("原始数据:")
    for i, item in enumerate(raw_items):
        print(f"  {i+1}. {item}")
    
    print("\n处理后的数据:")
    processed_items = []
    for i, item in enumerate(raw_items):
        # 处理数据
        processed_item = processor.process_item(item)
        
        # 验证数据
        is_valid, message = processor.validate_item(processed_item)
        
        if is_valid:
            processed_items.append(processed_item)
            print(f"  ✓ {i+1}. {processed_item}")
        else:
            print(f"  ❌ {i+1}. 验证失败: {message}")
    
    # 数据分析
    if processed_items:
        print("\n数据分析报告:")
        analysis = processor.analyze_data(processed_items)
        
        print(f"  总数据量: {analysis['total_items']}")
        print(f"  分析时间: {analysis['analysis_date']}")
        
        if analysis['price_analysis']:
            price_info = analysis['price_analysis']
            print(f"  价格分析:")
            print(f"    - 最低价: £{price_info['min_price']:.2f}")
            print(f"    - 最高价: £{price_info['max_price']:.2f}")
            print(f"    - 平均价: £{price_info['avg_price']:.2f}")


def main():
    """
    主函数 - 演示各种使用方式
    """
    import os
    import sys
    
    # 确保在正确目录
    if not os.path.exists('examples'):
        print("❌ 请在项目根目录运行此脚本")
        return
    
    # 确保输出目录存在
    os.makedirs('output', exist_ok=True)
    
    print("📚 Scrapy 数据处理管道使用示例")
    print("=" * 60)
    
    if len(sys.argv) < 2:
        print("使用方法:")
        print("  python3 pipeline_example.py <pipeline_type>")
        print()
        print("可用的管道类型:")
        print("  json     - 使用 JSON 管道")
        print("  csv      - 使用 CSV 管道")
        print("  excel    - 使用 Excel 管道")
        print("  database - 使用数据库管道")
        print("  multi    - 使用多个管道")
        print("  processor - 演示 DataProcessor")
        print()
        print("示例:")
        print("  python3 pipeline_example.py json")
        print("  python3 pipeline_example.py multi")
        return
    
    pipeline_type = sys.argv[1].lower()
    
    try:
        if pipeline_type == 'json':
            run_with_json_pipeline()
        elif pipeline_type == 'csv':
            run_with_csv_pipeline()
        elif pipeline_type == 'excel':
            run_with_excel_pipeline()
        elif pipeline_type == 'database':
            run_with_database_pipeline()
        elif pipeline_type == 'multi':
            run_with_multiple_pipelines()
        elif pipeline_type == 'processor':
            demonstrate_data_processor()
        else:
            print(f"❌ 未知的管道类型: {pipeline_type}")
            
    except Exception as e:
        print(f"❌ 运行出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()