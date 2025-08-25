import scrapy
import json
import csv
import pandas as pd
from datetime import datetime
from itemadapter import ItemAdapter


class DataProcessor:
    """
    数据处理类
    用于清洗、转换和分析爬取的数据
    """
    
    def __init__(self):
        self.processed_items = []
    
    def clean_text(self, text):
        """
        清理文本数据
        """
        if not text:
            return None
        
        # 转换为字符串
        text = str(text)
        
        # 移除多余的空格
        text = ' '.join(text.split())
        
        # 移除特殊字符（可选）
        text = text.strip()
        
        return text
    
    def clean_price(self, price):
        """
        清理价格数据
        """
        if not price:
            return None
        
        try:
            # 移除货币符号和空格
            price_str = str(price).replace('£', '').replace('$', '').replace('€', '').strip()
            return float(price_str)
        except (ValueError, TypeError):
            return None
    
    def clean_rating(self, rating):
        """
        清理评分数据
        """
        if not rating:
            return None
        
        try:
            return float(rating)
        except (ValueError, TypeError):
            return None
    
    def process_item(self, item):
        """
        处理单个数据项
        """
        processed_item = {}
        
        for key, value in item.items():
            if key in ['price', 'price_excl_tax', 'price_incl_tax', 'tax']:
                processed_item[key] = self.clean_price(value)
            elif key in ['rating', 'rating_count']:
                processed_item[key] = self.clean_rating(value)
            elif isinstance(value, str):
                processed_item[key] = self.clean_text(value)
            else:
                processed_item[key] = value
        
        # 添加处理时间戳
        processed_item['processed_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        return processed_item
    
    def validate_item(self, item):
        """
        验证数据项
        """
        required_fields = ['title', 'url']
        
        for field in required_fields:
            if field not in item or not item[field]:
                return False, f"Missing required field: {field}"
        
        return True, "Valid"
    
    def analyze_data(self, data):
        """
        分析数据
        """
        if not data:
            return {}
        
        # 转换为DataFrame便于分析
        df = pd.DataFrame(data)
        
        analysis = {
            'total_items': len(data),
            'analysis_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'price_analysis': {},
            'rating_analysis': {},
            'category_analysis': {}
        }
        
        # 价格分析
        if 'price' in df.columns:
            price_data = df['price'].dropna()
            if len(price_data) > 0:
                analysis['price_analysis'] = {
                    'min_price': float(price_data.min()),
                    'max_price': float(price_data.max()),
                    'avg_price': float(price_data.mean()),
                    'median_price': float(price_data.median()),
                    'price_std': float(price_data.std())
                }
        
        # 评分分析
        if 'rating' in df.columns:
            rating_data = df['rating'].dropna()
            if len(rating_data) > 0:
                analysis['rating_analysis'] = {
                    'avg_rating': float(rating_data.mean()),
                    'rating_distribution': rating_data.value_counts().to_dict()
                }
        
        # 分类分析
        if 'category' in df.columns:
            category_data = df['category'].value_counts()
            analysis['category_analysis'] = category_data.to_dict()
        
        return analysis


class JsonPipeline:
    """
    JSON格式导出管道
    """
    
    def __init__(self, output_file='../output/data.json'):
        self.output_file = output_file
        self.processor = DataProcessor()
        self.items = []
    
    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            output_file=crawler.settings.get('JSON_OUTPUT_FILE', '../output/data.json')
        )
    
    def open_spider(self, spider):
        self.items = []
        print(f"开始爬虫，将数据保存到: {self.output_file}")
    
    def close_spider(self, spider):
        if self.items:
            # 处理数据
            processed_items = []
            for item in self.items:
                processed_item = self.processor.process_item(item)
                is_valid, message = self.processor.validate_item(processed_item)
                if is_valid:
                    processed_items.append(processed_item)
                else:
                    spider.logger.warning(f"数据验证失败: {message}")
            
            # 保存到JSON文件
            with open(self.output_file, 'w', encoding='utf-8') as f:
                json.dump(processed_items, f, ensure_ascii=False, indent=2)
            
            # 生成分析报告
            analysis = self.processor.analyze_data(processed_items)
            analysis_file = self.output_file.replace('.json', '_analysis.json')
            with open(analysis_file, 'w', encoding='utf-8') as f:
                json.dump(analysis, f, ensure_ascii=False, indent=2)
            
            print(f"数据已保存到: {self.output_file}")
            print(f"分析报告已保存到: {analysis_file}")
            print(f"总共处理了 {len(processed_items)} 条有效数据")
    
    def process_item(self, item, spider):
        self.items.append(ItemAdapter(item).asdict())
        return item


class CsvPipeline:
    """
    CSV格式导出管道
    """
    
    def __init__(self, output_file='../output/data.csv'):
        self.output_file = output_file
        self.processor = DataProcessor()
        self.items = []
    
    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            output_file=crawler.settings.get('CSV_OUTPUT_FILE', '../output/data.csv')
        )
    
    def open_spider(self, spider):
        self.items = []
        print(f"开始爬虫，将数据保存到: {self.output_file}")
    
    def close_spider(self, spider):
        if self.items:
            # 处理数据
            processed_items = []
            for item in self.items:
                processed_item = self.processor.process_item(item)
                is_valid, message = self.processor.validate_item(processed_item)
                if is_valid:
                    processed_items.append(processed_item)
                else:
                    spider.logger.warning(f"数据验证失败: {message}")
            
            if processed_items:
                # 获取所有字段名
                all_fields = set()
                for item in processed_items:
                    all_fields.update(item.keys())
                
                # 按字母顺序排序字段
                fieldnames = sorted(all_fields)
                
                # 保存到CSV文件
                with open(self.output_file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                    
                    for item in processed_items:
                        # 确保所有字段都存在，缺失的用空字符串填充
                        row = {field: item.get(field, '') for field in fieldnames}
                        # 处理列表类型数据
                        for field, value in row.items():
                            if isinstance(value, list):
                                row[field] = ', '.join(map(str, value))
                        writer.writerow(row)
                
                print(f"数据已保存到: {self.output_file}")
                print(f"总共处理了 {len(processed_items)} 条有效数据")
    
    def process_item(self, item, spider):
        self.items.append(ItemAdapter(item).asdict())
        return item


class ExcelPipeline:
    """
    Excel格式导出管道
    """
    
    def __init__(self, output_file='../output/data.xlsx'):
        self.output_file = output_file
        self.processor = DataProcessor()
        self.items = []
    
    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            output_file=crawler.settings.get('EXCEL_OUTPUT_FILE', '../output/data.xlsx')
        )
    
    def open_spider(self, spider):
        self.items = []
        print(f"开始爬虫，将数据保存到: {self.output_file}")
    
    def close_spider(self, spider):
        if self.items:
            # 处理数据
            processed_items = []
            for item in self.items:
                processed_item = self.processor.process_item(item)
                is_valid, message = self.processor.validate_item(processed_item)
                if is_valid:
                    processed_items.append(processed_item)
                else:
                    spider.logger.warning(f"数据验证失败: {message}")
            
            if processed_items:
                # 创建DataFrame
                df = pd.DataFrame(processed_items)
                
                # 保存到Excel文件
                with pd.ExcelWriter(self.output_file, engine='openpyxl') as writer:
                    df.to_excel(writer, sheet_name='数据', index=False)
                    
                    # 添加分析报告
                    analysis = self.processor.analyze_data(processed_items)
                    
                    # 创建分析数据表
                    analysis_sheets = {}
                    for key, value in analysis.items():
                        if isinstance(value, dict):
                            analysis_sheets[key] = pd.DataFrame(list(value.items()), 
                                                             columns=['Metric', 'Value'])
                    
                    for sheet_name, analysis_df in analysis_sheets.items():
                        analysis_df.to_excel(writer, sheet_name=sheet_name, index=False)
                
                print(f"数据已保存到: {self.output_file}")
                print(f"总共处理了 {len(processed_items)} 条有效数据")
    
    def process_item(self, item, spider):
        self.items.append(ItemAdapter(item).asdict())
        return item


class DatabasePipeline:
    """
    数据库存储管道
    """
    
    def __init__(self, db_file='../output/data.db'):
        self.db_file = db_file
        self.processor = DataProcessor()
        self.items = []
    
    @classmethod
    def from_crawler(cls, crawler):
        return cls(
            db_file=crawler.settings.get('DATABASE_FILE', '../output/data.db')
        )
    
    def open_spider(self, spider):
        self.items = []
        try:
            import sqlite3
            self.conn = sqlite3.connect(self.db_file)
            print(f"连接数据库: {self.db_file}")
        except ImportError:
            spider.logger.warning("SQLite未安装，跳过数据库存储")
            self.conn = None
        except Exception as e:
            spider.logger.error(f"数据库连接失败: {e}")
            self.conn = None
    
    def close_spider(self, spider):
        if self.conn and self.items:
            # 处理数据
            processed_items = []
            for item in self.items:
                processed_item = self.processor.process_item(item)
                is_valid, message = self.processor.validate_item(processed_item)
                if is_valid:
                    processed_items.append(processed_item)
                else:
                    spider.logger.warning(f"数据验证失败: {message}")
            
            if processed_items:
                # 创建表格
                self.create_table(processed_items)
                
                # 插入数据
                self.insert_data(processed_items)
                
                print(f"数据已保存到数据库: {self.db_file}")
                print(f"总共处理了 {len(processed_items)} 条有效数据")
        
        if self.conn:
            self.conn.close()
    
    def create_table(self, items):
        """
        创建数据库表
        """
        if not items:
            return
        
        # 获取所有字段名和类型
        fields = {}
        for item in items:
            for key, value in item.items():
                if key not in fields:
                    if isinstance(value, (int, float)):
                        fields[key] = 'REAL'
                    elif isinstance(value, bool):
                        fields[key] = 'INTEGER'
                    else:
                        fields[key] = 'TEXT'
        
        # 创建SQL语句
        columns = []
        for field, field_type in fields.items():
            columns.append(f'"{field}" {field_type}')
        
        create_sql = f'''
        CREATE TABLE IF NOT EXISTS scraped_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            {', '.join(columns)},
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        '''
        
        try:
            cursor = self.conn.cursor()
            cursor.execute(create_sql)
            self.conn.commit()
        except Exception as e:
            print(f"创建表失败: {e}")
    
    def insert_data(self, items):
        """
        插入数据到数据库
        """
        if not items:
            return
        
        # 获取字段名
        fields = list(items[0].keys())
        
        # 创建插入SQL
        placeholders = ', '.join(['?' for _ in fields])
        insert_sql = f'''
        INSERT INTO scraped_data ({', '.join(f'"{field}"' for field in fields)})
        VALUES ({placeholders})
        '''
        
        try:
            cursor = self.conn.cursor()
            for item in items:
                values = []
                for field in fields:
                    value = item.get(field)
                    if isinstance(value, (list, dict)):
                        value = json.dumps(value, ensure_ascii=False)
                    values.append(value)
                
                cursor.execute(insert_sql, values)
            
            self.conn.commit()
        except Exception as e:
            print(f"插入数据失败: {e}")
    
    def process_item(self, item, spider):
        self.items.append(ItemAdapter(item).asdict())
        return item


# 示例：如何使用这些管道
def create_sample_spider():
    """
    创建一个示例爬虫，展示如何使用各种管道
    """
    import scrapy
    
    class SampleSpider(scrapy.Spider):
        name = 'sample_spider'
        start_urls = ['http://books.toscrape.com/']
        
        def parse(self, response):
            for product in response.css('article.product_pod'):
                yield {
                    'title': product.css('h3 a::attr(title)').get(),
                    'price': product.css('p.price_color::text').get(),
                    'rating': product.css('p.star-rating::attr(class)').get(),
                    'url': response.urljoin(product.css('h3 a::attr(href)').get()),
                    'crawl_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }
    
    return SampleSpider


# 运行示例
def run_sample_spider():
    """
    运行示例爬虫
    """
    from scrapy.crawler import CrawlerProcess
    
    process = CrawlerProcess(settings={
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'ITEM_PIPELINES': {
            '__main__.JsonPipeline': 300,
            '__main__.CsvPipeline': 400,
            '__main__.ExcelPipeline': 500,
            '__main__.DatabasePipeline': 600,
        },
        'JSON_OUTPUT_FILE': '../output/sample_data.json',
        'CSV_OUTPUT_FILE': '../output/sample_data.csv',
        'EXCEL_OUTPUT_FILE': '../output/sample_data.xlsx',
        'DATABASE_FILE': '../output/sample_data.db',
    })
    
    process.crawl(create_sample_spider())
    process.start()


if __name__ == "__main__":
    run_sample_spider()