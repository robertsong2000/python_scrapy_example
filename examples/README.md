# Scrapy爬虫示例集合

这个项目包含了多个Scrapy爬虫示例，帮助你学习如何使用Scrapy爬取网页并生成结构化文档。

## 快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 运行简单爬虫
```bash
cd examples
python simple_spider.py
```

### 3. 运行博客爬虫
```bash
cd examples
python blog_spider.py
```

### 4. 运行电商爬虫
```bash
cd examples
python ecommerce_spider.py
```

### 5. 运行数据处理示例
```bash
cd examples
python data_processing.py
```

## 示例说明

### 1. simple_spider.py
- **功能**: 基础网页爬虫，演示如何提取书籍信息
- **目标网站**: http://books.toscrape.com/
- **提取字段**: 标题、价格、评分、URL等
- **特点**: 包含翻页功能、URL处理、基础数据清洗

### 2. blog_spider.py
- **功能**: 博客文章爬虫，演示如何爬取文章信息
- **目标网站**: http://quotes.toscrape.com/
- **提取字段**: 标题、内容、作者、标签、情感分析等
- **特点**: 包含作者详情页爬取、情感分析、高级爬虫示例

### 3. ecommerce_spider.py
- **功能**: 电商产品爬虫，演示如何爬取产品详情
- **目标网站**: http://books.toscrape.com/
- **提取字段**: 产品名称、价格、评分、库存、描述等
- **特点**: 包含产品详情页爬取、价格分析、统计功能

### 4. data_processing.py
- **功能**: 数据处理和导出管道
- **导出格式**: JSON、CSV、Excel、SQLite
- **特点**: 数据清洗、验证、去重、分析

### 5. items.py
- **功能**: 数据模型定义和处理管道
- **包含**: BookItem、BlogItem、ProductItem
- **特点**: 数据验证、去重、增强、SEO分析

## 运行方式

### 方式1: 直接运行Python文件
```bash
python examples/simple_spider.py
```

### 方式2: 使用Scrapy命令
```bash
cd examples
scrapy runspider simple_spider.py -o ../output/simple_data.json
```

### 方式3: 使用项目配置
```bash
scrapy crawl simple_spider
```

## 输出文件

所有爬取的数据都会保存在 `output/` 目录中：

- `simple_data.json` - 简单爬虫数据
- `blog_data.json` - 博客爬虫数据
- `ecommerce_data.json` - 电商爬虫数据
- `sample_data.json/csv/xlsx/db` - 数据处理示例输出

## 关键概念

### 1. Spider类
- 定义爬虫的行为
- 包含start_urls、parse方法
- 处理响应和提取数据

### 2. Item类
- 定义数据结构
- 类似于数据模型
- 便于数据处理和验证

### 3. Pipeline类
- 处理爬取的数据
- 数据清洗、验证、存储
- 支持多种输出格式

### 4. 选择器
- CSS选择器: `response.css('div.product')`
- XPath选择器: `response.xpath('//div[@class="product"]')`
- 提取文本: `::text`
- 提取属性: `::attr(href)`

## 常用技巧

### 1. 翻页处理
```python
next_page = response.css('li.next a::attr(href)').get()
if next_page:
    yield scrapy.Request(next_page, callback=self.parse)
```

### 2. 数据清洗
```python
def clean_price(self, price_text):
    if not price_text:
        return None
    price_clean = re.sub(r'[^\d.]', '', str(price_text))
    return float(price_clean)
```

### 3. 去重处理
```python
def __init__(self):
    self.seen_urls = set()

def process_item(self, item, spider):
    url = item.get('url')
    if url in self.seen_urls:
        return None
    self.seen_urls.add(url)
    return item
```

### 4. 错误处理
```python
try:
    price = float(price_text)
except (ValueError, TypeError):
    price = None
```

## 注意事项

1. **遵守robots.txt**: 检查目标网站的爬取规则
2. **设置延迟**: 使用 `DOWNLOAD_DELAY` 避免过于频繁的请求
3. **User-Agent**: 设置合适的User-Agent
4. **数据验证**: 验证提取的数据是否完整
5. **异常处理**: 处理网络错误和数据解析错误

## 扩展功能

### 1. 代理设置
```python
process = CrawlerProcess(settings={
    'DOWNLOADER_MIDDLEWARES': {
        'scrapy.downloadermiddlewares.httpproxy.HttpProxyMiddleware': 1,
    },
    'HTTP_PROXY': 'http://proxy.example.com:8080'
})
```

### 2. Cookie处理
```python
def start_requests(self):
    cookies = {'session_id': 'your_session_id'}
    for url in self.start_urls:
        yield scrapy.Request(url, cookies=cookies, callback=self.parse)
```

### 3. 自定义中间件
```python
class CustomMiddleware:
    def process_request(self, request, spider):
        request.headers['Custom-Header'] = 'value'
        return None
```

## 学习资源

- [Scrapy官方文档](https://docs.scrapy.org/)
- [CSS选择器参考](https://www.w3schools.com/cssref/css_selectors.asp)
- [XPath教程](https://www.w3schools.com/xml/xpath_intro.asp)

这些示例提供了从基础到高级的Scrapy使用方法，你可以根据自己的需求进行修改和扩展。