# Scrapy Examples Package
"""
Scrapy 爬虫示例包

包含以下模块：
- simple_spider: 简单网页爬虫示例
- blog_spider: 博客文章爬虫示例  
- ecommerce_spider: 电商产品爬虫示例
- items: 数据模型定义
- data_processing: 数据处理和管道类
"""

# 导出主要的爬虫类和数据模型
__all__ = [
    'SimpleSpider',
    'BlogSpider', 
    'EcommerceSpider',
    'BookItem',
    'BlogItem',
    'EcommerceItem',
    'DataProcessor'
]