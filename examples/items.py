import scrapy
from itemadapter import ItemAdapter
from data_processing import DataProcessor


class BookItem(scrapy.Item):
    """
    书籍数据模型
    """
    title = scrapy.Field()  # 书名
    author = scrapy.Field()  # 作者
    price = scrapy.Field()  # 价格
    price_currency = scrapy.Field()  # 货币
    rating = scrapy.Field()  # 评分
    rating_count = scrapy.Field()  # 评分人数
    isbn = scrapy.Field()  # ISBN号
    category = scrapy.Field()  # 分类
    description = scrapy.Field()  # 描述
    image_url = scrapy.Field()  # 图片URL
    url = scrapy.Field()  # 产品URL
    in_stock = scrapy.Field()  # 是否有库存
    publisher = scrapy.Field()  # 出版社
    publication_date = scrapy.Field()  # 出版日期
    pages = scrapy.Field()  # 页数
    language = scrapy.Field()  # 语言
    dimensions = scrapy.Field()  # 尺寸
    weight = scrapy.Field()  # 重量
    tags = scrapy.Field()  # 标签
    crawl_time = scrapy.Field()  # 爬取时间
    source_url = scrapy.Field()  # 来源URL


class BlogItem(scrapy.Item):
    """
    博客文章数据模型
    """
    title = scrapy.Field()  # 标题
    content = scrapy.Field()  # 内容
    author = scrapy.Field()  # 作者
    author_url = scrapy.Field()  # 作者URL
    publish_date = scrapy.Field()  # 发布日期
    update_date = scrapy.Field()  # 更新日期
    tags = scrapy.Field()  # 标签
    category = scrapy.Field()  # 分类
    url = scrapy.Field()  # 文章URL
    image_url = scrapy.Field()  # 图片URL
    views = scrapy.Field()  # 浏览量
    likes = scrapy.Field()  # 点赞数
    comments = scrapy.Field()  # 评论数
    reading_time = scrapy.Field()  # 阅读时间
    word_count = scrapy.Field()  # 字数
    language = scrapy.Field()  # 语言
    crawl_time = scrapy.Field()  # 爬取时间
    source_url = scrapy.Field()  # 来源URL


class ProductItem(scrapy.Item):
    """
    通用产品数据模型
    """
    name = scrapy.Field()  # 产品名称
    brand = scrapy.Field()  # 品牌
    model = scrapy.Field()  # 型号
    price = scrapy.Field()  # 价格
    price_currency = scrapy.Field()  # 货币
    original_price = scrapy.Field()  # 原价
    discount = scrapy.Field()  # 折扣
    rating = scrapy.Field()  # 评分
    rating_count = scrapy.Field()  # 评分人数
    reviews = scrapy.Field()  # 评论数
    category = scrapy.Field()  # 分类
    subcategory = scrapy.Field()  # 子分类
    description = scrapy.Field()  # 描述
    features = scrapy.Field()  # 特性
    specifications = scrapy.Field()  # 规格
    images = scrapy.Field()  # 图片列表
    url = scrapy.Field()  # 产品URL
    in_stock = scrapy.Field()  # 是否有库存
    stock_count = scrapy.Field()  # 库存数量
    shipping_info = scrapy.Field()  # 配送信息
    seller = scrapy.Field()  # 卖家
    seller_rating = scrapy.Field()  # 卖家评分
    availability = scrapy.Field()  # 可用性
    crawl_time = scrapy.Field()  # 爬取时间
    source_url = scrapy.Field()  # 来源URL


class ValidationPipeline:
    """
    数据验证管道
    """
    
    def __init__(self):
        self.processor = DataProcessor()
    
    def process_item(self, item, spider):
        """
        验证数据项
        """
        adapter = ItemAdapter(item)
        
        # 基本验证
        if not adapter.get('title'):
            spider.logger.warning("缺少标题字段")
            return None
        
        if not adapter.get('url'):
            spider.logger.warning("缺少URL字段")
            return None
        
        # 清理数据
        cleaned_item = self.processor.process_item(adapter.asdict())
        
        # 验证通过，返回清理后的数据
        return cleaned_item


class DeduplicationPipeline:
    """
    去重管道
    """
    
    def __init__(self):
        self.seen_urls = set()
        self.seen_titles = set()
    
    def process_item(self, item, spider):
        """
        去重处理
        """
        adapter = ItemAdapter(item)
        
        # 基于URL去重
        url = adapter.get('url')
        if url and url in self.seen_urls:
            spider.logger.debug(f"重复URL已跳过: {url}")
            return None
        
        # 基于标题去重（可选）
        title = adapter.get('title')
        if title and title in self.seen_titles:
            spider.logger.debug(f"重复标题已跳过: {title}")
            return None
        
        # 添加到已见集合
        if url:
            self.seen_urls.add(url)
        if title:
            self.seen_titles.add(title)
        
        return item


class DataEnrichmentPipeline:
    """
    数据增强管道
    """
    
    def process_item(self, item, spider):
        """
        数据增强处理
        """
        adapter = ItemAdapter(item)
        
        # 添加价格分析
        if adapter.get('price') and adapter.get('original_price'):
            try:
                price = float(adapter['price'])
                original_price = float(adapter['original_price'])
                discount_percent = ((original_price - price) / original_price) * 100
                adapter['discount_percent'] = round(discount_percent, 2)
                adapter['is_on_sale'] = discount_percent > 0
            except (ValueError, TypeError):
                adapter['discount_percent'] = 0
                adapter['is_on_sale'] = False
        
        # 添加评分分类
        if adapter.get('rating'):
            try:
                rating = float(adapter['rating'])
                if rating >= 4.5:
                    adapter['rating_category'] = 'excellent'
                elif rating >= 4.0:
                    adapter['rating_category'] = 'very_good'
                elif rating >= 3.5:
                    adapter['rating_category'] = 'good'
                elif rating >= 3.0:
                    adapter['rating_category'] = 'average'
                else:
                    adapter['rating_category'] = 'poor'
            except (ValueError, TypeError):
                adapter['rating_category'] = 'unknown'
        
        # 添加库存状态分类
        if adapter.get('in_stock'):
            adapter['stock_status'] = 'in_stock'
        elif adapter.get('stock_count'):
            try:
                stock_count = int(adapter['stock_count'])
                if stock_count > 10:
                    adapter['stock_status'] = 'in_stock'
                elif stock_count > 0:
                    adapter['stock_status'] = 'low_stock'
                else:
                    adapter['stock_status'] = 'out_of_stock'
            except (ValueError, TypeError):
                adapter['stock_status'] = 'unknown'
        else:
            adapter['stock_status'] = 'unknown'
        
        return item


class ImageProcessingPipeline:
    """
    图片处理管道
    """
    
    def __init__(self):
        self.image_count = 0
    
    def process_item(self, item, spider):
        """
        处理图片URL
        """
        adapter = ItemAdapter(item)
        
        # 处理单个图片URL
        if adapter.get('image_url'):
            image_url = adapter['image_url']
            if isinstance(image_url, str):
                adapter['image_url'] = self.process_image_url(image_url, spider)
        
        # 处理多个图片URL
        if adapter.get('images'):
            images = adapter['images']
            if isinstance(images, list):
                adapter['images'] = [self.process_image_url(img, spider) for img in images]
        
        # 统计图片数量
        image_count = 0
        if adapter.get('image_url'):
            image_count += 1
        if adapter.get('images'):
            image_count += len(adapter['images'])
        
        adapter['image_count'] = image_count
        self.image_count += image_count
        
        return item
    
    def process_image_url(self, image_url, spider):
        """
        处理单个图片URL
        """
        if not image_url:
            return None
        
        # 确保是完整的URL
        if image_url.startswith('//'):
            image_url = 'https:' + image_url
        elif image_url.startswith('/'):
            image_url = spider.start_urls[0] + image_url
        
        return image_url
    
    def close_spider(self, spider):
        """
        关闭爬虫时的处理
        """
        spider.logger.info(f"总共处理了 {self.image_count} 张图片")


class TextProcessingPipeline:
    """
    文本处理管道
    """
    
    def process_item(self, item, spider):
        """
        处理文本字段
        """
        adapter = ItemAdapter(item)
        
        # 处理标题
        if adapter.get('title'):
            adapter['title'] = self.clean_text(adapter['title'])
            adapter['title_length'] = len(adapter['title'])
        
        # 处理描述
        if adapter.get('description'):
            adapter['description'] = self.clean_text(adapter['description'])
            adapter['description_length'] = len(adapter['description'])
            adapter['word_count'] = len(adapter['description'].split())
        
        # 处理内容
        if adapter.get('content'):
            adapter['content'] = self.clean_text(adapter['content'])
            adapter['content_length'] = len(adapter['content'])
            adapter['content_word_count'] = len(adapter['content'].split())
        
        # 处理标签
        if adapter.get('tags'):
            if isinstance(adapter['tags'], list):
                adapter['tags'] = [tag.strip() for tag in adapter['tags'] if tag.strip()]
                adapter['tag_count'] = len(adapter['tags'])
        
        return item
    
    def clean_text(self, text):
        """
        清理文本
        """
        if not text:
            return None
        
        if isinstance(text, str):
            # 移除多余的空格和换行
            text = ' '.join(text.split())
            return text.strip()
        
        return text


class SEOAnalysisPipeline:
    """
    SEO分析管道
    """
    
    def process_item(self, item, spider):
        """
        SEO分析
        """
        adapter = ItemAdapter(item)
        
        # 标题分析
        if adapter.get('title'):
            title = adapter['title']
            adapter['title_length'] = len(title)
            adapter['title_word_count'] = len(title.split())
            adapter['title_seo_score'] = self.calculate_title_seo_score(title)
        
        # 描述分析
        if adapter.get('description'):
            description = adapter['description']
            adapter['description_length'] = len(description)
            adapter['description_word_count'] = len(description.split())
            adapter['description_seo_score'] = self.calculate_description_seo_score(description)
        
        # 内容分析
        if adapter.get('content'):
            content = adapter['content']
            adapter['content_length'] = len(content)
            adapter['content_word_count'] = len(content.split())
            adapter['content_seo_score'] = self.calculate_content_seo_score(content)
        
        # URL分析
        if adapter.get('url'):
            url = adapter['url']
            adapter['url_length'] = len(url)
            adapter['url_seo_score'] = self.calculate_url_seo_score(url)
        
        return item
    
    def calculate_title_seo_score(self, title):
        """
        计算标题SEO得分
        """
        score = 0
        length = len(title)
        
        # 长度得分 (50-60字符最佳)
        if 50 <= length <= 60:
            score += 30
        elif 40 <= length <= 70:
            score += 20
        elif 30 <= length <= 80:
            score += 10
        
        # 关键词数量得分 (3-5个词最佳)
        word_count = len(title.split())
        if 3 <= word_count <= 5:
            score += 20
        elif 2 <= word_count <= 7:
            score += 10
        
        # 首字母大写得分
        if title.istitle():
            score += 10
        
        return min(score, 100)
    
    def calculate_description_seo_score(self, description):
        """
        计算描述SEO得分
        """
        score = 0
        length = len(description)
        
        # 长度得分 (150-160字符最佳)
        if 150 <= length <= 160:
            score += 40
        elif 140 <= length <= 170:
            score += 30
        elif 120 <= length <= 180:
            score += 20
        
        # 关键词密度得分
        word_count = len(description.split())
        if 20 <= word_count <= 30:
            score += 20
        
        return min(score, 100)
    
    def calculate_content_seo_score(self, content):
        """
        计算内容SEO得分
        """
        score = 0
        length = len(content)
        word_count = len(content.split())
        
        # 内容长度得分 (至少300词)
        if word_count >= 300:
            score += 30
        elif word_count >= 200:
            score += 20
        elif word_count >= 100:
            score += 10
        
        # 段落结构得分
        paragraphs = content.split('\n\n')
        if len(paragraphs) >= 3:
            score += 20
        
        return min(score, 100)
    
    def calculate_url_seo_score(self, url):
        """
        计算URL SEO得分
        """
        score = 0
        
        # 长度得分 (短URL更好)
        if len(url) <= 100:
            score += 20
        elif len(url) <= 150:
            score += 10
        
        # 包含关键词得分
        if any(keyword in url.lower() for keyword in ['book', 'product', 'item']):
            score += 20
        
        # URL结构得分
        if not any(char in url for char in ['?', '&', '=']):
            score += 20
        
        return min(score, 100)


# 使用示例
def create_spider_with_pipelines():
    """
    创建一个使用所有管道的爬虫示例
    """
    import scrapy
    from urllib.parse import urljoin
    
    class FullPipelineSpider(scrapy.Spider):
        name = 'full_pipeline_spider'
        start_urls = ['http://books.toscrape.com/']
        
        def parse(self, response):
            for product in response.css('article.product_pod'):
                # 使用BookItem
                item = BookItem()
                
                item['title'] = product.css('h3 a::attr(title)').get()
                item['price'] = product.css('p.price_color::text').get()
                item['rating'] = product.css('p.star-rating::attr(class)').get()
                item['url'] = urljoin(response.url, product.css('h3 a::attr(href)').get())
                item['category'] = self.extract_category(response)
                item['in_stock'] = 'In stock' in product.css('p.instock.availability::text').get()
                item['source_url'] = response.url
                item['crawl_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                
                yield item
        
        def extract_category(self, response):
            category = response.css('ul.breadcrumb li:nth-child(3) a::text').get()
            return category.strip() if category else 'Unknown'
    
    return FullPipelineSpider


# 运行示例
def run_full_pipeline_spider():
    """
    运行完整管道的爬虫
    """
    from scrapy.crawler import CrawlerProcess
    
    process = CrawlerProcess(settings={
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'ITEM_PIPELINES': {
            '__main__.ValidationPipeline': 100,
            '__main__.DeduplicationPipeline': 200,
            '__main__.TextProcessingPipeline': 300,
            '__main__.ImageProcessingPipeline': 400,
            '__main__.DataEnrichmentPipeline': 500,
            '__main__.SEOAnalysisPipeline': 600,
            '__main__.JsonPipeline': 700,
        },
        'JSON_OUTPUT_FILE': '../output/full_pipeline_data.json',
    })
    
    process.crawl(create_spider_with_pipelines())
    process.start()


if __name__ == "__main__":
    run_full_pipeline_spider()