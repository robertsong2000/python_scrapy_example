import scrapy
from urllib.parse import urljoin
import re
from datetime import datetime


class EcommerceSpider(scrapy.Spider):
    """
    电商产品爬虫示例
    演示如何爬取电商网站的产品信息
    """
    name = 'ecommerce_spider'
    allowed_domains = ['books.toscrape.com']
    start_urls = ['http://books.toscrape.com/']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.product_count = 0
        self.total_products = 0
    
    def parse(self, response):
        """
        解析产品列表页面
        """
        print(f"正在爬取: {response.url}")
        
        # 提取所有产品
        products = response.css('article.product_pod')
        
        for product in products:
            product_data = self.extract_product_info(product, response)
            
            # 获取产品详情页链接
            detail_url = product.css('h3 a::attr(href)').get()
            if detail_url:
                detail_url = urljoin(response.url, detail_url)
                yield scrapy.Request(detail_url, callback=self.parse_product_detail,
                                   meta={'product_data': product_data})
            else:
                yield product_data
        
        # 翻页处理
        next_page = response.css('li.next a::attr(href)').get()
        if next_page:
            next_page = urljoin(response.url, next_page)
            print(f"找到下一页: {next_page}")
            yield scrapy.Request(next_page, callback=self.parse)
    
    def extract_product_info(self, product, response):
        """
        从产品列表中提取基本信息
        """
        # 提取产品标题
        title = product.css('h3 a::attr(title)').get()
        
        # 提取价格
        price_text = product.css('p.price_color::text').get()
        price = self.clean_price(price_text) if price_text else None
        
        # 提取评分
        rating_class = product.css('p.star-rating::attr(class)').get()
        rating = self.extract_rating(rating_class) if rating_class else None
        
        # 提取产品图片URL
        image_url = product.css('div.image_container img::attr(src)').get()
        if image_url:
            image_url = urljoin(response.url, image_url)
        
        # 提取库存状态
        in_stock = 'In stock' in product.css('p.instock.availability::text').get()
        
        return {
            'title': title,
            'price': price,
            'price_currency': 'GBP',  # 该网站使用英镑
            'rating': rating,
            'rating_count': None,  # 列表页面没有评分人数
            'image_url': image_url,
            'in_stock': in_stock,
            'category': self.extract_category(response),
            'url': None,  # 将在详情页填充
            'description': None,  # 将在详情页填充
            'product_code': None,  # 将在详情页填充
            'crawl_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'source_url': response.url
        }
    
    def parse_product_detail(self, response):
        """
        解析产品详情页面
        """
        product_data = response.meta['product_data']
        self.product_count += 1
        
        print(f"正在爬取产品详情: {product_data['title']} ({self.product_count})")
        
        # 更新产品URL
        product_data['url'] = response.url
        
        # 提取产品描述
        description = response.css('div#product_description + p::text').get()
        if description:
            product_data['description'] = description.strip()
        
        # 提取产品代码
        product_code = response.css('table.table-striped tr:nth-child(1) td::text').get()
        if product_code:
            product_data['product_code'] = product_code.strip()
        
        # 提取更多详细信息
        product_data.update({
            'category': self.extract_category_from_detail(response),
            'product_type': response.css('table.table-striped tr:nth-child(2) td::text').get(),
            'price_excl_tax': self.clean_price(response.css('table.table-striped tr:nth-child(3) td::text').get()),
            'price_incl_tax': self.clean_price(response.css('table.table-striped tr:nth-child(4) td::text').get()),
            'tax': self.clean_price(response.css('table.table-striped tr:nth-child(5) td::text').get()),
            'availability': response.css('table.table-striped tr:nth-child(6) td::text').get(),
            'number_of_reviews': response.css('table.table-striped tr:nth-child(7) td::text').get()
        })
        
        # 提取产品图片
        main_image = response.css('div.item.active img::attr(src)').get()
        if main_image:
            product_data['image_url'] = urljoin(response.url, main_image)
        
        # 计算折扣信息
        if product_data['price_excl_tax'] and product_data['price_incl_tax']:
            product_data['tax_amount'] = product_data['price_incl_tax'] - product_data['price_excl_tax']
            product_data['tax_rate'] = (product_data['tax_amount'] / product_data['price_excl_tax']) * 100 if product_data['price_excl_tax'] > 0 else 0
        
        yield product_data
    
    def clean_price(self, price_text):
        """
        清理价格文本，转换为数字
        """
        if not price_text:
            return None
        
        # 移除货币符号和空格
        price_clean = re.sub(r'[^\d.]', '', str(price_text))
        
        try:
            return float(price_clean)
        except (ValueError, TypeError):
            return None
    
    def extract_rating(self, rating_class):
        """
        从CSS类中提取评分
        """
        if not rating_class:
            return None
        
        # 评分通常在类名中，如 "star-rating Three"
        rating_words = ['One', 'Two', 'Three', 'Four', 'Five']
        rating_map = {'One': 1, 'Two': 2, 'Three': 3, 'Four': 4, 'Five': 5}
        
        for word in rating_words:
            if word in rating_class:
                return rating_map.get(word)
        
        return None
    
    def extract_category(self, response):
        """
        从URL中提取分类信息
        """
        # 从面包屑导航中提取分类
        breadcrumb = response.css('ul.breadcrumb li:nth-child(3) a::text').get()
        if breadcrumb:
            return breadcrumb.strip()
        
        return 'Unknown'
    
    def extract_category_from_detail(self, response):
        """
        从详情页提取分类信息
        """
        category = response.css('ul.breadcrumb li:nth-child(3) a::text').get()
        return category.strip() if category else 'Unknown'
    
    def start_requests(self):
        """
        发起初始请求
        """
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        }
        
        for url in self.start_urls:
            yield scrapy.Request(url, callback=self.parse, headers=headers)
    
    def close(self, spider, reason):
        """
        爬虫关闭时的处理
        """
        print(f"爬虫关闭: {reason}")
        print(f"总共爬取了 {self.product_count} 个产品详情")


class AdvancedEcommerceSpider(scrapy.Spider):
    """
    高级电商爬虫示例
    包含更复杂的数据处理和分析功能
    """
    name = 'advanced_ecommerce_spider'
    allowed_domains = ['books.toscrape.com']
    start_urls = ['http://books.toscrape.com/']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.stats = {
            'total_products': 0,
            'total_value': 0,
            'category_counts': {},
            'rating_distribution': {1: 0, 2: 0, 3: 0, 4: 0, 5: 0},
            'price_ranges': {'0-10': 0, '10-20': 0, '20-30': 0, '30+': 0}
        }
    
    def parse(self, response):
        """
        主解析函数
        """
        products = response.css('article.product_pod')
        
        for product in products:
            # 提取基本信息
            title = product.css('h3 a::attr(title)').get()
            price_text = product.css('p.price_color::text').get()
            price = self.clean_price(price_text)
            rating_class = product.css('p.star-rating::attr(class)').get()
            rating = self.extract_rating(rating_class)
            
            # 更新统计信息
            if price:
                self.stats['total_value'] += price
                self.update_price_range_stats(price)
            
            if rating:
                self.stats['rating_distribution'][rating] += 1
            
            # 获取详情页
            detail_url = product.css('h3 a::attr(href)').get()
            if detail_url:
                detail_url = urljoin(response.url, detail_url)
                yield scrapy.Request(detail_url, callback=self.parse_product_detail,
                                   meta={'basic_info': {
                                       'title': title,
                                       'price': price,
                                       'rating': rating
                                   }})
        
        # 翻页
        next_page = response.css('li.next a::attr(href)').get()
        if next_page:
            next_page = urljoin(response.url, next_page)
            yield scrapy.Request(next_page, callback=self.parse)
    
    def parse_product_detail(self, response):
        """
        解析产品详情页
        """
        basic_info = response.meta['basic_info']
        self.stats['total_products'] += 1
        
        # 提取详细信息
        product_data = {
            'title': basic_info['title'],
            'price': basic_info['price'],
            'rating': basic_info['rating'],
            'url': response.url,
            'description': response.css('div#product_description + p::text').get(),
            'category': self.extract_category(response),
            'product_code': response.css('table.table-striped tr:nth-child(1) td::text').get(),
            'availability': response.css('table.table-striped tr:nth-child(6) td::text').get(),
            'crawl_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        # 更新分类统计
        category = product_data['category']
        if category:
            self.stats['category_counts'][category] = self.stats['category_counts'].get(category, 0) + 1
        
        # 添加分析数据
        product_data['analysis'] = self.analyze_product(product_data)
        
        yield product_data
    
    def update_price_range_stats(self, price):
        """
        更新价格范围统计
        """
        if price <= 10:
            self.stats['price_ranges']['0-10'] += 1
        elif price <= 20:
            self.stats['price_ranges']['10-20'] += 1
        elif price <= 30:
            self.stats['price_ranges']['20-30'] += 1
        else:
            self.stats['price_ranges']['30+'] += 1
    
    def analyze_product(self, product):
        """
        分析产品数据
        """
        analysis = {}
        
        # 价格分析
        if product['price']:
            analysis['price_category'] = self.get_price_category(product['price'])
            analysis['is_affordable'] = product['price'] <= 20
        
        # 评分分析
        if product['rating']:
            analysis['rating_category'] = self.get_rating_category(product['rating'])
            analysis['is_well_rated'] = product['rating'] >= 4
        
        # 库存分析
        if product['availability']:
            analysis['in_stock'] = 'In stock' in product['availability']
            analysis['stock_count'] = self.extract_stock_count(product['availability'])
        
        return analysis
    
    def get_price_category(self, price):
        """
        获取价格分类
        """
        if price <= 10:
            return 'Budget'
        elif price <= 20:
            return 'Mid-range'
        elif price <= 30:
            return 'Premium'
        else:
            return 'Luxury'
    
    def get_rating_category(self, rating):
        """
        获取评分分类
        """
        if rating >= 4:
            return 'Excellent'
        elif rating >= 3:
            return 'Good'
        elif rating >= 2:
            return 'Average'
        else:
            return 'Poor'
    
    def extract_stock_count(self, availability_text):
        """
        提取库存数量
        """
        import re
        match = re.search(r'(\d+)', availability_text)
        return int(match.group(1)) if match else None
    
    def clean_price(self, price_text):
        """
        清理价格文本
        """
        if not price_text:
            return None
        
        price_clean = re.sub(r'[^\d.]', '', str(price_text))
        try:
            return float(price_clean)
        except (ValueError, TypeError):
            return None
    
    def extract_rating(self, rating_class):
        """
        提取评分
        """
        if not rating_class:
            return None
        
        rating_map = {'One': 1, 'Two': 2, 'Three': 3, 'Four': 4, 'Five': 5}
        
        for word, value in rating_map.items():
            if word in rating_class:
                return value
        
        return None
    
    def extract_category(self, response):
        """
        提取分类
        """
        category = response.css('ul.breadcrumb li:nth-child(3) a::text').get()
        return category.strip() if category else 'Unknown'
    
    def close(self, spider, reason):
        """
        爬虫关闭时输出统计信息
        """
        print(f"\n=== 爬虫统计信息 ===")
        print(f"总产品数: {self.stats['total_products']}")
        print(f"总价值: £{self.stats['total_value']:.2f}")
        print(f"平均价格: £{self.stats['total_value']/self.stats['total_products']:.2f}" if self.stats['total_products'] > 0 else "平均价格: £0.00")
        
        print(f"\n分类分布:")
        for category, count in self.stats['category_counts'].items():
            print(f"  {category}: {count}")
        
        print(f"\n评分分布:")
        for rating, count in self.stats['rating_distribution'].items():
            print(f"  {rating}星: {count}")
        
        print(f"\n价格分布:")
        for range_name, count in self.stats['price_ranges'].items():
            print(f"  £{range_name}: {count}")


# 独立运行函数
def run_ecommerce_spider():
    """
    运行电商爬虫
    """
    from scrapy.crawler import CrawlerProcess
    
    process = CrawlerProcess(settings={
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'FEED_FORMAT': 'json',
        'FEED_URI': '../output/ecommerce_data.json',
        'DOWNLOAD_DELAY': 1,
        'CONCURRENT_REQUESTS': 8,
        'AUTOTHROTTLE_ENABLED': True,
        'HTTPCACHE_ENABLED': True,
        'ITEM_PIPELINES': {
            '__main__.EcommercePipeline': 300,
        }
    })
    
    process.crawl(EcommerceSpider)
    process.start()


if __name__ == "__main__":
    run_ecommerce_spider()