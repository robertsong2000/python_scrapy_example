import scrapy
from urllib.parse import urljoin
import re
from datetime import datetime


class BlogSpider(scrapy.Spider):
    """
    博客文章爬虫示例
    演示如何爬取博客文章的详细信息
    """
    name = 'blog_spider'
    allowed_domains = ['quotes.toscrape.com']
    start_urls = ['http://quotes.toscrape.com/']
    
    def parse(self, response):
        """
        解析博客列表页面
        """
        print(f"正在爬取: {response.url}")
        
        # 提取所有引用（模拟博客文章）
        quotes = response.css('div.quote')
        
        for quote in quotes:
            # 提取引用文本（模拟文章内容）
            text = quote.css('span.text::text').get().strip('"')
            
            # 提取作者（模拟文章作者）
            author = quote.css('small.author::text').get()
            
            # 提取标签（模拟文章标签）
            tags = quote.css('div.tags a.tag::text').getall()
            
            # 提取作者详情页链接
            author_url = quote.css('span a::attr(href)').get()
            if author_url:
                author_url = urljoin(response.url, author_url)
            
            yield {
                'title': text[:50] + '...' if len(text) > 50 else text,  # 使用引用文本作为标题
                'content': text,
                'author': author,
                'author_url': author_url,
                'tags': tags,
                'url': response.url,
                'crawl_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'word_count': len(text.split())
            }
        
        # 提取下一页链接
        next_page = response.css('li.next a::attr(href)').get()
        if next_page:
            next_page = urljoin(response.url, next_page)
            print(f"找到下一页: {next_page}")
            yield scrapy.Request(next_page, callback=self.parse)
    
    def parse_author(self, response):
        """
        解析作者详情页面
        """
        author_name = response.css('h3.author-title::text').get().strip()
        born_date = response.css('span.author-born-date::text').get()
        born_location = response.css('span.author-born-location::text').get()
        description = response.css('div.author-description::text').get().strip()
        
        yield {
            'author_name': author_name,
            'born_date': born_date,
            'born_location': born_location,
            'description': description,
            'source_url': response.url
        }
    
    def start_requests(self):
        """
        发起初始请求
        """
        for url in self.start_urls:
            yield scrapy.Request(url, callback=self.parse,
                               headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'})
    
    def close(self, spider, reason):
        """
        爬虫关闭时的处理
        """
        print(f"爬虫关闭: {reason}")
        print(f"总共爬取了 {len(self.items)} 条数据")


class AdvancedBlogSpider(scrapy.Spider):
    """
    高级博客爬虫示例
    演示更复杂的爬取逻辑
    """
    name = 'advanced_blog_spider'
    allowed_domains = ['quotes.toscrape.com']
    start_urls = ['http://quotes.toscrape.com/']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.items = []
        self.author_cache = {}  # 作者信息缓存
    
    def parse(self, response):
        """
        主解析函数
        """
        quotes = response.css('div.quote')
        
        for quote in quotes:
            text = quote.css('span.text::text').get().strip('"')
            author = quote.css('small.author::text').get()
            tags = quote.css('div.tags a.tag::text').getall()
            author_url = quote.css('span a::attr(href)').get()
            
            # 创建数据项
            item = {
                'title': self.generate_title(text),
                'content': text,
                'author': author,
                'tags': tags,
                'url': response.url,
                'crawl_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'word_count': len(text.split()),
                'sentiment': self.analyze_sentiment(text)
            }
            
            self.items.append(item)
            
            # 如果有作者详情页链接，爬取作者信息
            if author_url:
                author_url = urljoin(response.url, author_url)
                yield scrapy.Request(author_url, callback=self.parse_author,
                                   meta={'item': item})
            else:
                yield item
        
        # 翻页处理
        next_page = response.css('li.next a::attr(href)').get()
        if next_page:
            next_page = urljoin(response.url, next_page)
            yield scrapy.Request(next_page, callback=self.parse)
    
    def parse_author(self, response):
        """
        解析作者详情页
        """
        item = response.meta['item']
        author_name = response.css('h3.author-title::text').get().strip()
        
        # 使用缓存避免重复爬取
        if author_name not in self.author_cache:
            self.author_cache[author_name] = {
                'born_date': response.css('span.author-born-date::text').get(),
                'born_location': response.css('span.author-born-location::text').get(),
                'description': response.css('div.author-description::text').get().strip()
            }
        
        # 添加作者信息到数据项
        item['author_details'] = self.author_cache[author_name]
        yield item
    
    def generate_title(self, text):
        """
        生成标题
        """
        # 移除引号，取前50个字符
        title = text.strip('"')
        if len(title) > 50:
            title = title[:47] + '...'
        return title
    
    def analyze_sentiment(self, text):
        """
        简单的情感分析
        """
        positive_words = ['love', 'life', 'hope', 'dream', 'happy', 'good', 'great', 'wonderful']
        negative_words = ['death', 'hate', 'sad', 'bad', 'terrible', 'awful', 'worst']
        
        text_lower = text.lower()
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        if positive_count > negative_count:
            return 'positive'
        elif negative_count > positive_count:
            return 'negative'
        else:
            return 'neutral'


# 独立运行函数
def run_blog_spider():
    """
    运行博客爬虫
    """
    from scrapy.crawler import CrawlerProcess
    
    process = CrawlerProcess(settings={
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'FEED_FORMAT': 'json',
        'FEED_URI': '../output/blog_data.json',
        'DOWNLOAD_DELAY': 1,
        'CONCURRENT_REQUESTS': 8,
        'AUTOTHROTTLE_ENABLED': True,
        'HTTPCACHE_ENABLED': True,
        'ITEM_PIPELINES': {
            '__main__.BlogPipeline': 300,
        }
    })
    
    process.crawl(BlogSpider)
    process.start()


if __name__ == "__main__":
    run_blog_spider()