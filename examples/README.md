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

### 3. 运行自定义爬虫
```bash
cd examples
python custom_web_spider.py https://example.com
```

### 4. 运行通用爬虫
```bash
cd examples
python generic_web_spider.py https://example.com --max-pages 10
```

### 5. 运行高级爬虫
```bash
cd examples
python advanced_web_spider.py https://example.com --max-pages 5
```

### 6. 运行Vector帮助文档爬虫
```bash
cd examples
python vector_help_spider.py "https://help.vector.com/CANoeDEFamily/19/en/Help/CANoeDEFamily.htm#Topics/CAPLFunctions/Test/CAPLfunctionsTFSOverview.htm"
```

### 7. 运行博客爬虫
```bash
cd examples
python blog_spider.py
```

### 8. 运行电商爬虫
```bash
cd examples
python ecommerce_spider.py
```

### 9. 运行数据处理示例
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
- **适用**: Scrapy入门学习

### 2. simple_custom_spider.py
- **功能**: 简单的自定义网页爬虫，基于simple_spider.py优化
- **目标网站**: 可配置任意URL
- **提取字段**: 标题、描述、标题结构、段落、链接、图片等
- **特点**: 参数化设计、多重备选提取策略、更新的Scrapy配置
- **适用**: 快速爬取指定网站的基本信息

### 3. custom_web_spider.py
- **功能**: 基础版自定义网页爬虫
- **目标网站**: 可配置任意URL
- **提取字段**: 标题、描述、标题结构、段落、链接、图片等
- **特点**: 简单直接的实现
- **适用**: 简单网页数据提取
- **⚠️ 注意**: 使用已废弃的FEED配置，建议使用generic_web_spider.py

### 4. generic_web_spider.py ⭐ 推荐
- **功能**: 通用网页爬虫，全面的数据提取器
- **目标网站**: 可配置任意URL
- **提取字段**: 标题、描述、关键词、内容、链接、图片、标题结构、元数据、词数统计等
- **特点**: 
  - 现代化Scrapy配置（FEEDS格式）
  - 中文编码支持（ensure_ascii=False）
  - 演示模式（--demo）
  - robots.txt可配置（--ignore-robots）
  - 完整的元数据支持（OpenGraph、Twitter Card等）
  - 智能关键词提取
- **适用**: 生产环境的通用网页数据提取

### 5. advanced_web_spider.py ⭐ 专业级
- **功能**: 高级网页爬虫，专门处理复杂网页结构
- **目标网站**: 可配置任意URL，特别适合复杂网站
- **提取字段**: 全面的页面分析数据
- **特点**:
  - 页面结构深度分析（导航、侧边栏、iframe统计等）
  - 智能链接选择算法（优先级评分系统）
  - 内容质量评估
  - 页面类型自动识别（文章、产品、导航等）
  - 外部链接分析
  - 高级内容提取策略
  - 保守的性能配置（避免被封）
- **适用**: 复杂网站分析、学术研究、专业数据收集

### 6. vector_help_spider.py
- **功能**: Vector帮助文档专用爬虫
- **目标网站**: Vector CANoe/CAPL帮助文档
- **提取字段**: CAPL函数、代码示例、文档结构、相关主题等
- **特点**: 
  - 专门处理Vector帮助文档的复杂结构
  - iframe和JavaScript内容处理
  - CAPL函数自动识别
  - 代码示例提取
  - 文档层次结构分析
- **适用**: Vector工具链文档爬取和整理

### 7. iframe_enhanced_spider.py
- **功能**: 增强型iframe处理爬虫
- **目标网站**: 包含iframe的复杂网页
- **特点**: URL重构、iframe内容提取
- **适用**: 处理嵌入式内容的网页

### 8. vector_playwright_spider.py
- **功能**: 使用Playwright的终极解决方案
- **目标网站**: 需要JavaScript渲染的动态网页
- **特点**: 真实浏览器环境、JavaScript执行支持
- **适用**: 动态内容和SPA应用爬取
- **依赖**: 需要安装playwright

### 9. blog_spider.py
- **功能**: 博客文章爬虫，演示如何爬取文章信息
- **目标网站**: http://quotes.toscrape.com/
- **提取字段**: 标题、内容、作者、标签、情感分析等
- **特点**: 包含作者详情页爬取、情感分析、高级爬虫示例

### 10. ecommerce_spider.py
- **功能**: 电商产品爬虫，演示如何爬取产品详情
- **目标网站**: http://books.toscrape.com/
- **提取字段**: 产品名称、价格、评分、库存、描述等
- **特点**: 包含产品详情页爬取、价格分析、统计功能

### 11. data_processing.py
- **功能**: 数据处理和导出管道
- **导出格式**: JSON、CSV、Excel、SQLite
- **特点**: 数据清洗、验证、去重、分析

### 12. items.py
- **功能**: 数据模型定义和处理管道
- **包含**: BookItem、BlogItem、ProductItem
- **特点**: 数据验证、去重、增强、SEO分析

## 运行方式

### 方式1: 直接运行Python文件
```bash
# 基础爬虫
python examples/simple_spider.py

# 通用爬虫（推荐）
python examples/generic_web_spider.py https://example.com

# 高级爬虫
python examples/advanced_web_spider.py https://example.com --max-pages 5

# Vector文档爬虫
python examples/vector_help_spider.py "https://help.vector.com/..."
```

### 方式2: 使用Scrapy命令
```bash
cd examples
scrapy runspider simple_spider.py -o ../output/simple_data.json
scrapy runspider generic_web_spider.py -a url=https://example.com -o ../output/generic_data.json
```

### 方式3: 使用项目配置
```bash
scrapy crawl simple_spider
```

### 方式4: 使用演示模式
```bash
# generic_web_spider 演示模式
cd examples
python generic_web_spider.py --demo
```

## 输出文件

所有爬取的数据都会保存在 `output/` 目录中：

- `simple_data.json` - 简单爬虫数据
- `simple_custom_YYYYMMDD_HHMMSS.json` - 自定义简单爬虫数据
- `custom_spider_YYYYMMDD_HHMMSS.json` - 基础自定义爬虫数据
- `web_data_YYYYMMDD_HHMMSS.json` - 通用爬虫数据
- `advanced_web_YYYYMMDD_HHMMSS.json` - 高级爬虫数据
- `vector_help_YYYYMMDD_HHMMSS.json` - Vector文档爬虫数据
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

### 4. 现代化Scrapy配置
```python
# 新的FEEDS配置（替代废弃的FEED_URI/FEED_FORMAT）
settings = {
    'FEEDS': {
        output_file: {
            'format': 'json',
            'encoding': 'utf8',
            'ensure_ascii': False,  # 支持中文
            'indent': 2
        }
    }
}
```

### 5. 异步方法支持
```python
# 新的异步方法
async def start(self):
    for url in self.start_urls:
        yield scrapy.Request(url, callback=self.parse, headers=headers)

# 保持兼容性
def start_requests(self):
    for url in self.start_urls:
        yield scrapy.Request(url, callback=self.parse, headers=headers)
```

### 6. 智能内容提取
```python
def extract_content_advanced(self, response):
    # 优先级选择器策略
    priority_selectors = [
        'main', '#main', '.main',
        '#content', '.content',
        'article', '.article'
    ]
    
    for selector in priority_selectors:
        content = response.css(f'{selector} *::text').getall()
        if content and len(' '.join(content)) > 100:
            return self.clean_text(' '.join(content))
    return "无主要内容"
```

### 7. 错误处理
```python
try:
    price = float(price_text)
except (ValueError, TypeError):
    price = None
```

## 爬虫选择指南

| 需求场景 | 推荐爬虫 | 理由 |
|---------|---------|------|
| **学习Scrapy基础** | simple_spider.py | 简单易懂，适合入门 |
| **通用网页爬取** | generic_web_spider.py ⭐ | 功能全面，现代化配置，中文支持 |
| **复杂网站分析** | advanced_web_spider.py | 深度分析，智能提取，专业级功能 |
| **技术文档爬取** | vector_help_spider.py | 专门处理复杂文档结构 |
| **动态网页** | vector_playwright_spider.py | 支持JavaScript渲染 |
| **快速原型** | custom_web_spider.py | 简单直接 |

## 注意事项

1. **遵守robots.txt**: 检查目标网站的爬取规则
   ```bash
   # generic_web_spider支持配置
   python generic_web_spider.py https://example.com --ignore-robots
   ```

2. **设置延迟**: 使用 `DOWNLOAD_DELAY` 避免过于频繁的请求
   - generic_web_spider: 1秒延迟，8并发（平衡效率）
   - advanced_web_spider: 2秒延迟，2并发（保守安全）

3. **User-Agent**: 所有新爬虫都设置了现代浏览器User-Agent

4. **中文编码**: 新版爬虫都支持中文正确显示
   ```python
   'ensure_ascii': False  # 确保中文正确显示
   ```

5. **数据验证**: 验证提取的数据是否完整

6. **异常处理**: 处理网络错误和数据解析错误

7. **配置更新**: 建议使用新版爬虫（generic/advanced），避免使用废弃配置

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