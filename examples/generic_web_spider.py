import scrapy
import argparse
import sys
from urllib.parse import urljoin, urlparse
import re
from datetime import datetime
import json


class GenericWebSpider(scrapy.Spider):
    """
    通用网页爬虫
    用户可以指定需要爬取的网页，自动提取网页中的有用信息
    """
    
    name = 'generic_web_spider'
    
    def __init__(self, url=None, max_pages=10, output_file=None, *args, **kwargs):
        super(GenericWebSpider, self).__init__(*args, **kwargs)
        
        if not url:
            raise ValueError("请提供要爬取的URL")
        
        self.start_urls = [url]
        self.max_pages = max_pages
        self.output_file = output_file or f"output/web_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        self.visited_urls = set()
        self.pages_crawled = 0
        
        # 从URL中提取域名
        parsed_url = urlparse(url)
        self.allowed_domains = [parsed_url.netloc]
        
        print(f"开始爬取: {url}")
        print(f"最大页面数: {max_pages}")
        print(f"输出文件: {output_file}")
    
    def parse(self, response):
        """
        解析网页内容，提取通用信息
        """
        if self.pages_crawled >= self.max_pages:
            print(f"已达到最大页面数限制: {self.max_pages}")
            return
        
        url = response.url
        if url in self.visited_urls:
            return
        
        self.visited_urls.add(url)
        self.pages_crawled += 1
        
        print(f"正在爬取 ({self.pages_crawled}/{self.max_pages}): {url}")
        
        # 提取基本信息
        page_data = {
            'url': url,
            'title': self.extract_title(response),
            'description': self.extract_description(response),
            'keywords': self.extract_keywords(response),
            'content': self.extract_content(response),
            'links': self.extract_links(response),
            'images': self.extract_images(response),
            'headings': self.extract_headings(response),
            'metadata': self.extract_metadata(response),
            'crawl_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'word_count': len(response.text.split()),
            'load_time': response.headers.get('load-time', b'').decode('utf-8', errors='ignore')
        }
        
        yield page_data
        
        # 提取并跟踪链接
        if self.pages_crawled < self.max_pages:
            for link in self.get_crawlable_links(response):
                if link not in self.visited_urls:
                    yield scrapy.Request(link, callback=self.parse)
    
    def extract_title(self, response):
        """提取网页标题"""
        title = response.css('title::text').get()
        return title.strip() if title else None
    
    def extract_description(self, response):
        """提取网页描述"""
        # 从meta标签提取
        description = response.css('meta[name="description"]::attr(content)').get()
        if description:
            return description.strip()
        
        # 从og:description提取
        og_description = response.css('meta[property="og:description"]::attr(content)').get()
        if og_description:
            return og_description.strip()
        
        return None
    
    def extract_keywords(self, response):
        """提取关键词"""
        # 从meta标签提取
        keywords = response.css('meta[name="keywords"]::attr(content)').get()
        if keywords:
            return [k.strip() for k in keywords.split(',')]
        
        # 从内容中提取常见关键词
        text = response.text.lower()
        common_keywords = []
        
        # 简单的关键词提取逻辑
        if 'python' in text:
            common_keywords.append('python')
        if 'scrapy' in text:
            common_keywords.append('scrapy')
        if 'web' in text:
            common_keywords.append('web')
        if 'data' in text:
            common_keywords.append('data')
        
        return common_keywords
    
    def extract_content(self, response):
        """提取主要内容"""
        # 尝试提取文章内容
        content_selectors = [
            'article::text',
            'main::text',
            '.content::text',
            '.post::text',
            '.article::text',
            'p::text'
        ]
        
        content_parts = []
        for selector in content_selectors:
            elements = response.css(selector)
            for elem in elements:
                text = elem.get().strip()
                if len(text) > 50:  # 过滤太短的文本
                    content_parts.append(text)
        
        # 限制内容长度
        full_content = ' '.join(content_parts)
        if len(full_content) > 2000:
            full_content = full_content[:2000] + '...'
        
        return full_content
    
    def extract_links(self, response):
        """提取所有链接"""
        links = []
        for link in response.css('a'):
            href = link.css('::attr(href)').get()
            text = link.css('::text').get()
            
            if href and text:
                # 转换为绝对URL
                absolute_url = urljoin(response.url, href)
                links.append({
                    'text': text.strip(),
                    'url': absolute_url
                })
        
        return links[:20]  # 限制链接数量
    
    def extract_images(self, response):
        """提取图片信息"""
        images = []
        for img in response.css('img'):
            src = img.css('::attr(src)').get()
            alt = img.css('::attr(alt)').get()
            
            if src:
                absolute_src = urljoin(response.url, src)
                images.append({
                    'src': absolute_src,
                    'alt': alt.strip() if alt else None
                })
        
        return images[:10]  # 限制图片数量
    
    def extract_headings(self, response):
        """提取标题结构"""
        headings = {}
        
        for level in range(1, 7):
            heading_tags = response.css(f'h{level}::text').getall()
            headings[f'h{level}'] = [h.strip() for h in heading_tags if h.strip()]
        
        return headings
    
    def extract_metadata(self, response):
        """提取元数据"""
        metadata = {}
        
        # 提取常见的meta标签
        meta_tags = [
            'author', 'generator', 'viewport', 'robots', 'googlebot',
            'og:title', 'og:type', 'og:url', 'og:image', 'og:site_name',
            'twitter:card', 'twitter:title', 'twitter:description', 'twitter:image'
        ]
        
        for tag in meta_tags:
            if ':' in tag:  # Open Graph 和 Twitter Card 标签
                prop = tag.split(':')[0]
                name = tag
                selector = f'meta[property="{name}"]::attr(content)'
            else:
                selector = f'meta[name="{tag}"]::attr(content)'
            
            value = response.css(selector).get()
            if value:
                metadata[tag] = value.strip()
        
        return metadata
    
    def get_crawlable_links(self, response):
        """获取可爬取的链接"""
        crawlable_links = []
        
        for link in response.css('a'):
            href = link.css('::attr(href)').get()
            
            if href and not href.startswith(('javascript:', 'mailto:', 'tel:', '#')):
                absolute_url = urljoin(response.url, href)
                
                # 只爬取同域名的链接
                parsed_url = urlparse(absolute_url)
                if parsed_url.netloc in self.allowed_domains:
                    crawlable_links.append(absolute_url)
        
        return crawlable_links[:5]  # 限制每个页面的链接数量
    
    async def start(self):
        """发起初始请求 - 新的异步方法"""
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        }
        
        for url in self.start_urls:
            yield scrapy.Request(url, callback=self.parse, headers=headers)
    
    def start_requests(self):
        """发起初始请求 - 保留旧方法以兼容旧版本"""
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
        """爬虫关闭时的处理"""
        print(f"\n爬虫完成: {reason}")
        print(f"总共爬取了 {self.pages_crawled} 个页面")
        print(f"数据已保存到: {self.output_file}")


def run_generic_spider(url, max_pages=10, output_file=None, obey_robots=True):
    """
    运行通用网页爬虫
    
    参数:
        url: 目标URL
        max_pages: 最大爬取页面数
        output_file: 输出文件路径
        obey_robots: 是否遵守robots.txt (默认: True)
    """
    from scrapy.crawler import CrawlerProcess
    
    # 创建输出目录
    import os
    os.makedirs('output', exist_ok=True)
    
    process = CrawlerProcess(settings={
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'FEEDS': {
            output_file or f'output/web_data_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json': {
                'format': 'json',
                'encoding': 'utf8',
                'ensure_ascii': False,  # 确保中文正确显示
                'indent': 2  # 格式化输出
            }
        },
        'DOWNLOAD_DELAY': 1,
        'CONCURRENT_REQUESTS': 8,
        'AUTOTHROTTLE_ENABLED': True,
        'HTTPCACHE_ENABLED': True,
        'ROBOTSTXT_OBEY': obey_robots,  # 可配置的robots.txt遵守
        'DEPTH_LIMIT': 3,
        'LOG_LEVEL': 'INFO',  # 添加日志级别
    })
    
    process.crawl(GenericWebSpider, url=url, max_pages=max_pages, output_file=output_file)
    process.start()


def main():
    """
    主函数 - 命令行入口
    """
    parser = argparse.ArgumentParser(description='通用网页爬虫')
    parser.add_argument('url', nargs='?', help='要爬取的网页URL')
    parser.add_argument('--max-pages', type=int, default=10, help='最大爬取页面数 (默认: 10)')
    parser.add_argument('--output', '-o', help='输出文件路径 (默认: output/web_data_时间戳.json)')
    parser.add_argument('--demo', action='store_true', help='运行演示模式')
    parser.add_argument('--ignore-robots', action='store_true', help='忽略robots.txt规则 (谨慎使用)')
    
    args = parser.parse_args()
    
    # 设置robots.txt遵守状态
    obey_robots = not args.ignore_robots
    
    if args.demo:
        # 演示模式
        demo_urls = [
            'https://httpbin.org/html',
            'https://quotes.toscrape.com/',
            'https://books.toscrape.com/'
        ]
        print("演示模式 - 选择一个URL进行爬取:")
        for i, url in enumerate(demo_urls, 1):
            print(f"{i}. {url}")
        
        print(f"\n当前设置: {'\u9075\u5b88' if obey_robots else '\u5ffd\u7565'} robots.txt")
        
        try:
            choice = int(input("请选择 (1-3): ")) - 1
            if 0 <= choice < len(demo_urls):
                url = demo_urls[choice]
                print(f"爬取: {url}")
                run_generic_spider(url, max_pages=5, obey_robots=obey_robots)
            else:
                print("无效选择")
        except (ValueError, KeyboardInterrupt):
            print("退出演示模式")
    else:
        # 正常模式
        if not args.url:
            print("错误: 请提供要爬取的URL")
            parser.print_help()
            sys.exit(1)
            
        print(f"设置: {'\u9075\u5b88' if obey_robots else '\u5ffd\u7565'} robots.txt")
        
        try:
            run_generic_spider(args.url, args.max_pages, args.output, obey_robots)
        except KeyboardInterrupt:
            print("\n爬虫被用户中断")
        except Exception as e:
            print(f"爬虫运行出错: {e}")
            sys.exit(1)


if __name__ == "__main__":
    main()