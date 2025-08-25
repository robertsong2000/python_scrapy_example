#!/usr/bin/env python3
"""
高级网页爬虫 - 专门处理复杂网页结构
包括iframe、动态内容、AJAX加载等复杂情况
"""

import argparse
import sys
import re
from urllib.parse import urljoin, urlparse
from datetime import datetime

try:
    import scrapy
    from scrapy.http import Request
    SCRAPY_AVAILABLE = True
except ImportError:
    SCRAPY_AVAILABLE = False
    print("警告: 未安装 Scrapy，请运行: pip install scrapy")


class AdvancedWebSpider(scrapy.Spider):
    """
    高级网页爬虫 - 处理复杂网页结构
    """
    
    name = 'advanced_web_spider'
    
    def __init__(self, url=None, max_pages=5, output_file=None, *args, **kwargs):
        super(AdvancedWebSpider, self).__init__(*args, **kwargs)
        
        if not url:
            raise ValueError("请提供要爬取的URL，例如: https://example.com")
        
        self.start_urls = [url]
        self.max_pages = max_pages
        self.output_file = output_file
        self.pages_crawled = 0
        
        # 从URL提取域名，限制爬取范围
        parsed_url = urlparse(url)
        self.allowed_domains = [parsed_url.netloc]
        
        print(f"🕷️  高级爬虫启动")
        print(f"📡 目标URL: {url}")
        print(f"📄 最大页面数: {max_pages}")
        print(f"💾 输出文件: {output_file or '自动生成'}")
        print("=" * 60)
    
    async def start(self):
        """发起初始请求 - 新的异步方法"""
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
        
        for url in self.start_urls:
            yield scrapy.Request(url, callback=self.parse, headers=headers)
    
    def start_requests(self):
        """保留旧方法以兼容旧版本"""
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
        
        for url in self.start_urls:
            yield scrapy.Request(url, callback=self.parse, headers=headers)
    
    def parse(self, response):
        """解析网页内容 - 高级版本"""
        if self.pages_crawled >= self.max_pages:
            print(f"✅ 已达到最大页面数: {self.max_pages}")
            return
        
        self.pages_crawled += 1
        print(f"🔍 正在分析页面 ({self.pages_crawled}/{self.max_pages}): {response.url}")
        
        # 分析页面结构
        page_analysis = self.analyze_page_structure(response)
        
        # 提取网页信息
        page_data = {
            'url': response.url,
            'title': self.extract_title_advanced(response),
            'description': self.extract_description_advanced(response),
            'main_content': self.extract_content_advanced(response),
            'navigation_links': self.extract_navigation_links(response),
            'external_links': self.extract_external_links(response),
            'images': self.extract_images_advanced(response),
            'page_structure': page_analysis,
            'meta_data': self.extract_meta_data(response),
            'crawl_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'source_url': response.url,
            'page_type': self.detect_page_type(response),
            'content_quality': self.assess_content_quality(response)
        }
        
        yield page_data
        
        # 继续爬取其他页面
        if self.pages_crawled < self.max_pages:
            next_urls = self.get_next_urls_smart(response)
            print(f"🔍 页面链接分析结果:")
            print(f"   - 总链接数: {len(response.css('a'))}")
            print(f"   - 导航链接数: {len(response.css('nav a, .nav a, .navigation a, .menu a, .navbar a'))}")
            print(f"   - 找到可爬取链接数: {len(next_urls)}")
            
            if not next_urls:
                print("⚠️  未找到可爬取的链接，可能原因:")
                print("   1. 网站使用JavaScript动态加载内容")
                print("   2. 网站有反爬虫机制")
                print("   3. 页面结构不包含标准导航链接")
                print("   4. 链接选择策略需要调整")
                
                # 显示实际找到的链接（用于调试）
                all_links = response.css('a')
                print(f"\n🔗 页面实际包含的前10个链接:")
                for i, link in enumerate(all_links[:10]):
                    href = link.css('::attr(href)').get()
                    text = link.css('::text').get()
                    print(f"   {i+1}. {text[:50] if text else 'No text'} -> {href}")
            
            for next_url in next_urls:
                print(f"🔗 发现高质量链接: {next_url}")
                yield scrapy.Request(next_url, callback=self.parse)
        else:
            print(f"✅ 已爬取 {self.pages_crawled} 页，达到最大页面数限制")
    
    def analyze_page_structure(self, response):
        """分析页面结构"""
        structure = {
            'has_navigation': bool(response.css('nav, .nav, .navigation, .menu')),
            'has_sidebar': bool(response.css('.sidebar, .side-nav, aside')),
            'has_main_content': bool(response.css('main, #main, .main, #content, .content')),
            'has_header': bool(response.css('header, .header')),
            'has_footer': bool(response.css('footer, .footer')),
            'iframe_count': len(response.css('iframe')),
            'script_count': len(response.css('script')),
            'total_links': len(response.css('a')),
            'total_images': len(response.css('img')),
            'text_content_length': len(response.text)
        }
        return structure
    
    def extract_title_advanced(self, response):
        """高级标题提取"""
        title_selectors = [
            'title::text',
            'h1::text',
            '[data-title]::attr(data-title)',
            'meta[property="og:title"]::attr(content)',
            'meta[name="title"]::attr(content)',
            '.page-title::text',
            '.post-title::text',
            '.article-title::text'
        ]
        
        for selector in title_selectors:
            titles = response.css(selector).getall()
            for title in titles:
                if title and title.strip() and len(title.strip()) > 3:
                    clean_title = self.clean_text(title.strip())
                    if clean_title and clean_title != "无标题":
                        return clean_title
        
        return "无标题"
    
    def extract_description_advanced(self, response):
        """高级描述提取"""
        desc_selectors = [
            'meta[name="description"]::attr(content)',
            'meta[property="og:description"]::attr(content)',
            'meta[name="Description"]::attr(content)',
            '.description::text',
            '.summary::text',
            '.excerpt::text',
            '.intro::text'
        ]
        
        for selector in desc_selectors:
            descriptions = response.css(selector).getall()
            for desc in descriptions:
                if desc and desc.strip() and len(desc.strip()) > 10:
                    clean_desc = self.clean_text(desc.strip())
                    if len(clean_desc) > 200:
                        return clean_desc[:200] + "..."
                    return clean_desc
        
        # 尝试从第一段获取描述
        paragraphs = response.css('p::text').getall()
        for p in paragraphs:
            if p and len(p.strip()) > 30:
                clean_p = self.clean_text(p.strip())
                if len(clean_p) > 200:
                    return clean_p[:200] + "..."
                return clean_p
        
        return "无描述"
    
    def extract_content_advanced(self, response):
        """高级内容提取"""
        # 优先级内容选择器
        priority_selectors = [
            'main',
            '#main',
            '.main',
            '#content',
            '.content',
            '.post-content',
            '.entry-content',
            'article',
            '.article'
        ]
        
        # 尝试优先级选择器
        for selector in priority_selectors:
            content_elements = response.css(f'{selector} *::text').getall()
            if content_elements:
                content = ' '.join([self.clean_text(text) for text in content_elements if self.clean_text(text)])
                if len(content) > 100:  # 确保有足够内容
                    return content[:1000] + "..." if len(content) > 1000 else content
        
        # fallback: 提取所有文本内容
        all_texts = response.css('p::text, div::text, span::text').getall()
        meaningful_texts = []
        
        for text in all_texts:
            clean_text = self.clean_text(text)
            if len(clean_text) > 15:  # 过滤短文本
                meaningful_texts.append(clean_text)
        
        if meaningful_texts:
            content = ' '.join(meaningful_texts)
            return content[:1000] + "..." if len(content) > 1000 else content
        
        return "无主要内容"
    
    def extract_navigation_links(self, response):
        """提取导航链接"""
        nav_links = []
        nav_selectors = [
            'nav a',
            '.nav a',
            '.navigation a',
            '.menu a',
            '.navbar a'
        ]
        
        seen_urls = set()
        for selector in nav_selectors:
            for link in response.css(selector):
                href = link.css('::attr(href)').get()
                text = link.css('::text').get()
                
                if href and text and text.strip():
                    absolute_url = urljoin(response.url, href)
                    if absolute_url not in seen_urls:
                        seen_urls.add(absolute_url)
                        nav_links.append({
                            'text': self.clean_text(text.strip()),
                            'url': absolute_url
                        })
        
        return nav_links[:10]
    
    def extract_external_links(self, response):
        """提取外部链接"""
        external_links = []
        seen_urls = set()
        
        for link in response.css('a'):
            href = link.css('::attr(href)').get()
            text = link.css('::text').get()
            
            if href and text and text.strip():
                absolute_url = urljoin(response.url, href)
                parsed = urlparse(absolute_url)
                
                # 只收集外部链接
                if parsed.netloc and parsed.netloc not in self.allowed_domains:
                    if absolute_url not in seen_urls:
                        seen_urls.add(absolute_url)
                        external_links.append({
                            'text': self.clean_text(text.strip()[:50]),
                            'url': absolute_url,
                            'domain': parsed.netloc
                        })
        
        return external_links[:10]
    
    def extract_images_advanced(self, response):
        """高级图片提取"""
        images = []
        seen_urls = set()
        
        for img in response.css('img'):
            src = img.css('::attr(src)').get()
            alt = img.css('::attr(alt)').get()
            title = img.css('::attr(title)').get()
            
            if src:
                absolute_src = urljoin(response.url, src)
                if absolute_src not in seen_urls:
                    seen_urls.add(absolute_src)
                    images.append({
                        'src': absolute_src,
                        'alt': self.clean_text(alt) if alt else "无描述",
                        'title': self.clean_text(title) if title else "",
                        'is_local': urlparse(absolute_src).netloc in self.allowed_domains
                    })
        
        return images[:8]
    
    def extract_meta_data(self, response):
        """提取元数据"""
        meta_data = {}
        
        # 提取各种meta标签
        meta_tags = response.css('meta')
        for meta in meta_tags:
            name = meta.css('::attr(name)').get()
            property_attr = meta.css('::attr(property)').get()
            content = meta.css('::attr(content)').get()
            
            if content:
                if name:
                    meta_data[f"meta_{name}"] = content
                elif property_attr:
                    meta_data[f"meta_{property_attr}"] = content
        
        return meta_data
    
    def detect_page_type(self, response):
        """检测页面类型"""
        if response.css('article, .article, .post'):
            return "文章页面"
        elif response.css('.product, #product, .item'):
            return "产品页面"
        elif response.css('nav, .nav, .menu') and len(response.css('a')) > 20:
            return "导航页面"
        elif response.css('form'):
            return "表单页面"
        else:
            return "普通页面"
    
    def assess_content_quality(self, response):
        """评估内容质量"""
        text_length = len(response.text)
        paragraph_count = len(response.css('p'))
        link_count = len(response.css('a'))
        image_count = len(response.css('img'))
        
        # 简单的质量评分
        score = 0
        if text_length > 1000:
            score += 2
        elif text_length > 500:
            score += 1
        
        if paragraph_count > 5:
            score += 1
        if image_count > 0:
            score += 1
        if link_count > 10:
            score += 1
        
        quality_levels = ["很低", "低", "中等", "高", "很高"]
        return quality_levels[min(score, 4)]
    
    def get_next_urls_smart(self, response):
        """智能获取下一个URL"""
        next_urls = []
        seen_urls = set()
        
        # 优先级选择器（按重要性排序）
        priority_selectors = [
            ('nav a', 3),           # 导航链接 - 最高优先级
            ('.menu a', 3),         # 菜单链接
            ('.navbar a', 3),       # 导航栏链接
            ('.toc a', 2),          # 目录链接
            ('.related a', 2),      # 相关链接
            ('.more a', 2),         # 更多链接
            ('article a', 1),       # 文章内链接
            ('.content a', 1),      # 内容区链接
            ('.list a', 1),         # 列表链接
            ('ul a', 1),            # 列表项链接
            ('li a', 1),            # 列表项链接
            ('a', 0)                # 普通链接 - 最低优先级
        ]
        
        url_scores = {}
        debug_info = {}
        
        for selector, priority in priority_selectors:
            links_found = 0
            for link in response.css(selector):
                href = link.css('::attr(href)').get()
                text = link.css('::text').get()
                
                if (href and text and 
                    not href.startswith(('javascript:', 'mailto:', 'tel:', '#')) and
                    len(text.strip()) > 2):  # 降低文本长度要求
                    
                    absolute_url = urljoin(response.url, href)
                    parsed_url = urlparse(absolute_url)
                    
                    if (parsed_url.netloc in self.allowed_domains and
                        absolute_url not in seen_urls and
                        absolute_url != response.url):  # 避免自循环
                        
                        seen_urls.add(absolute_url)
                        links_found += 1
                        
                        # 计算链接分数
                        score = priority
                        text_lower = text.lower()
                        
                        # InfoQ特定关键词加分
                        if any(keyword in text_lower for keyword in ['article', '文章', 'news', '新闻', 'tech', '技术']):
                            score += 3
                        # 通用关键词加分
                        elif any(keyword in text_lower for keyword in ['help', 'guide', 'tutorial', 'doc', 'more', '更多']):
                            score += 2
                        # 文本长度加分
                        if len(text.strip()) > 10:
                            score += 1
                        # URL路径加分
                        if any(path in href for path in ['/article', '/news', '/topic', '/category']):
                            score += 2
                        
                        url_scores[absolute_url] = score
            
            debug_info[selector] = links_found
        
        # 调试信息
        print(f"🔍 链接选择器统计:")
        for selector, count in debug_info.items():
            if count > 0:
                print(f"   {selector}: {count} 个链接")
        
        # 按分数排序并选择最好的链接
        sorted_urls = sorted(url_scores.items(), key=lambda x: x[1], reverse=True)
        next_urls = [url for url, score in sorted_urls[:3]]
        
        # 如果没有找到高质量链接，尝试更宽松的策略
        if not next_urls:
            print("⚠️  无高质量链接，尝试宽松策略...")
            backup_urls = []
            for link in response.css('a')[:20]:  # 只检查前20个链接
                href = link.css('::attr(href)').get()
                if (href and 
                    not href.startswith(('javascript:', 'mailto:', 'tel:', '#', 'void(')) and
                    href not in ['/', response.url]):
                    
                    absolute_url = urljoin(response.url, href)
                    parsed_url = urlparse(absolute_url)
                    
                    if (parsed_url.netloc in self.allowed_domains and
                        absolute_url not in seen_urls):
                        backup_urls.append(absolute_url)
                        if len(backup_urls) >= 2:  # 最多2个备用链接
                            break
            
            next_urls = backup_urls
            print(f"🔄 宽松策略找到 {len(next_urls)} 个链接")
        
        return next_urls
    
    def clean_text(self, text):
        """清理文本"""
        if not text:
            return ""
        
        # 移除多余空白
        text = re.sub(r'\s+', ' ', text)
        # 移除特殊字符
        text = re.sub(r'[^\w\s\u4e00-\u9fff\.,!?;:()\-]', '', text)
        return text.strip()


def run_advanced_spider(url, max_pages=5, output_file=None):
    """运行高级爬虫"""
    if not SCRAPY_AVAILABLE:
        print("错误: 请先安装Scrapy: pip install scrapy")
        return
    
    from scrapy.crawler import CrawlerProcess
    
    # 创建输出目录
    import os
    os.makedirs('output', exist_ok=True)
    
    # 设置输出文件
    if not output_file:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = f'output/advanced_web_{timestamp}.json'
    
    # 高级爬虫配置
    process = CrawlerProcess(settings={
        'USER_AGENT': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
        'FEEDS': {
            output_file: {
                'format': 'json',
                'encoding': 'utf8',
                'indent': 2
            }
        },
        'DOWNLOAD_DELAY': 2,            # 较长的延迟以避免被封
        'RANDOMIZE_DOWNLOAD_DELAY': 0.5,
        'CONCURRENT_REQUESTS': 2,       # 降低并发数
        'CONCURRENT_REQUESTS_PER_DOMAIN': 1,
        'AUTOTHROTTLE_ENABLED': True,
        'AUTOTHROTTLE_START_DELAY': 1,
        'AUTOTHROTTLE_MAX_DELAY': 10,
        'AUTOTHROTTLE_TARGET_CONCURRENCY': 2.0,
        'HTTPCACHE_ENABLED': True,
        'ROBOTSTXT_OBEY': False,        # 根据需要调整
        'COOKIES_ENABLED': True,
        'TELNETCONSOLE_ENABLED': False,
        'LOG_LEVEL': 'INFO'
    })
    
    process.crawl(AdvancedWebSpider, url=url, max_pages=max_pages, output_file=output_file)
    process.start()


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='高级网页爬虫 - 处理复杂网页结构',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python3 advanced_web_spider.py https://help.vector.com/CANoeDEFamily/19/en/Help/CANoeDEFamily.htm
  python3 advanced_web_spider.py https://example.com --max-pages 8
  python3 advanced_web_spider.py https://example.com -o output/my_advanced_data.json
        """
    )
    
    parser.add_argument('url', help='要爬取的网页URL')
    parser.add_argument('--max-pages', type=int, default=5, help='最大爬取页面数 (默认: 5)')
    parser.add_argument('--output', '-o', help='输出文件路径 (默认: output/advanced_web_时间戳.json)')
    
    args = parser.parse_args()
    
    # 显示开始信息
    print("=" * 70)
    print("🕷️  高级网页爬虫 - Advanced Web Spider")
    print("=" * 70)
    print(f"🎯 目标URL: {args.url}")
    print(f"📄 最大页面数: {args.max_pages}")
    print(f"💾 输出文件: {args.output or '自动生成'}")
    print("🔧 特性: 处理iframe、动态内容、智能链接选择")
    print("=" * 70)
    
    try:
        run_advanced_spider(args.url, args.max_pages, args.output)
        print("\n✅ 爬取完成!")
    except KeyboardInterrupt:
        print("\n⚠️  爬虫被用户中断")
    except Exception as e:
        print(f"\n❌ 爬虫运行出错: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()