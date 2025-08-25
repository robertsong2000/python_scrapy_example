# Scrapy 爬虫示例集合

这个项目包含了多个Scrapy爬虫示例，帮助你学习如何使用Scrapy爬取网页并生成结构化文档。

## 项目结构

```
python_scrapy_example/
├── README.md                    # 项目说明
├── requirements.txt            # 依赖包
├── scrapy.cfg                 # Scrapy配置文件
├── .gitignore                 # Git忽略文件
├── examples/                  # 示例代码目录
│   ├── simple_spider.py       # 简单网页爬虫
│   ├── blog_spider.py         # 博客文章爬虫
│   ├── ecommerce_spider.py    # 电商产品爬虫
│   ├── data_processing.py     # 数据处理和导出
│   ├── items.py              # 数据模型和管道
│   └── README.md             # 详细使用说明
└── output/                   # 输出目录
    ├── simple_data.json
    ├── blog_data.json
    ├── ecommerce_data.json
    └── sample_data.*
```

## 安装依赖

```bash
pip install -r requirements.txt
```

## 运行示例

### 方式1：使用Scrapy命令运行

#### 1. 简单网页爬虫
```bash
cd examples
scrapy runspider simple_spider.py -o ../output/simple_data.json
```

#### 2. 博客文章爬虫
```bash
cd examples
scrapy runspider blog_spider.py -o ../output/blog_data.json
```

#### 3. 电商产品爬虫
```bash
cd examples
scrapy runspider ecommerce_spider.py -o ../output/ecommerce_data.json
```

### 方式2：直接运行Python文件

每个爬虫文件都包含独立的运行函数，可以直接执行：

```bash
# 简单爬虫
python examples/simple_spider.py

# 博客爬虫
python examples/blog_spider.py

# 电商爬虫
python examples/ecommerce_spider.py

# 数据处理示例
python examples/data_processing.py
```

## 示例说明

1. **simple_spider.py**: 基础爬虫，演示如何提取网页标题和链接
2. **blog_spider.py**: 爬取博客文章，包括标题、作者、日期和内容
3. **ecommerce_spider.py**: 爬取电商产品信息，包括价格、评分等
4. **data_processing.py**: 数据处理和导出管道，支持多种格式
5. **items.py**: 数据模型定义和处理管道

每个示例都包含详细的中文注释，帮助你理解Scrapy的工作原理。

## 注意事项

- 运行爬虫前请确保已安装所有依赖：`pip install -r requirements.txt`
- 爬虫会自动创建 `output/` 目录来保存数据
- 如果遇到网络问题，可以增加下载延迟：`scrapy runspider simple_spider.py -s DOWNLOAD_DELAY=2`
- 目标网站可能有访问限制，请合理使用爬虫