# Scrapy 爬虫示例集合

这个项目包含了多个Scrapy爬虫示例，帮助你学习如何使用Scrapy爬取网页并生成结构化文档。

## 项目结构

```
scrapy_examples/
├── scrapy.cfg                 # Scrapy配置文件
├── requirements.txt          # 依赖包
├── examples/                 # 示例代码目录
│   ├── simple_spider.py      # 简单网页爬虫
│   ├── blog_spider.py        # 博客文章爬虫
│   ├── ecommerce_spider.py   # 电商产品爬虫
│   ├── items.py             # 数据模型定义
│   └── pipelines.py         # 数据处理管道
└── output/                  # 输出目录
    ├── simple_data.json
    ├── blog_data.json
    └── ecommerce_data.json
```

## 安装依赖

```bash
pip install scrapy
pip install pandas
```

## 运行示例

### 1. 简单网页爬虫
```bash
cd examples
scrapy runspider simple_spider.py -o ../output/simple_data.json
```

### 2. 博客文章爬虫
```bash
cd examples
scrapy runspider blog_spider.py -o ../output/blog_data.json
```

### 3. 电商产品爬虫
```bash
cd examples
scrapy runspider ecommerce_spider.py -o ../output/ecommerce_data.json
```

## 示例说明

1. **simple_spider.py**: 基础爬虫，演示如何提取网页标题和链接
2. **blog_spider.py**: 爬取博客文章，包括标题、作者、日期和内容
3. **ecommerce_spider.py**: 爬取电商产品信息，包括价格、评分等

每个示例都包含详细的中文注释，帮助你理解Scrapy的工作原理。