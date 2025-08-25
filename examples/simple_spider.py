import scrapy
from urllib.parse import urljoin


class SimpleSpider(scrapy.Spider):
    """
    简单网页爬虫示例
    演示如何提取网页的基本信息：标题、链接和描述
    """
    name = 'simple_spider'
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
            
            yield {
                'title': title,
                'price': price,
                'rating': rating,
                'url': book_url,
                'source_url': response.url
            }
        
        # 提取下一页链接
        next_page = response.css('li.next a::attr(href)').get()
        if next_page:
            next_page = urljoin(response.url, next_page)
            print(f"找到下一页: {next_page}")
            yield scrapy.Request(next_page, callback=self.parse)
    
    def start_requests(self):
        """
        发起初始请求
        """
        for url in self.start_urls:
            yield scrapy.Request(url, callback=self.parse, 
                               headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'})


# 独立运行函数
def run_spider():
    """
    直接运行爬虫的函数
    """
    from scrapy.crawler import CrawlerProcess
    
    process = CrawlerProcess(settings={
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'FEED_FORMAT': 'json',
        'FEED_URI': '../output/simple_data.json',
        'DOWNLOAD_DELAY': 1,  # 下载延迟1秒
        'CONCURRENT_REQUESTS': 16,  # 并发请求数
        'AUTOTHROTTLE_ENABLED': True,  # 自动限流
        'HTTPCACHE_ENABLED': True,  # 启用HTTP缓存
    })
    
    process.crawl(SimpleSpider)
    process.start()


if __name__ == "__main__":
    run_spider()