#!/usr/bin/env python3
"""
Scrapy 爬虫管理器
集成爬虫运行、环境检查、使用指导等功能
"""

import os
import sys
import subprocess
import json
from datetime import datetime

class SpiderManager:
    """爬虫管理器类"""
    
    def __init__(self):
        self.spiders = {
            'simple_spider': {
                'file': 'examples/simple_spider.py',
                'description': '简单网页爬虫 - 提取书籍基本信息',
                'default_output': 'output/simple_data.json'
            },
            'blog_spider': {
                'file': 'examples/blog_spider.py', 
                'description': '博客文章爬虫 - 提取引用和作者信息',
                'default_output': 'output/blog_data.json'
            },
            'ecommerce_spider': {
                'file': 'examples/ecommerce_spider.py',
                'description': '电商产品爬虫 - 提取详细产品信息',
                'default_output': 'output/ecommerce_data.json'
            }
        }
    
    def check_environment(self):
        """检查运行环境"""
        print("🔍 检查运行环境...")
        print("-" * 50)
        
        # 检查Python版本
        python_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        print(f"Python版本: {python_version}")
        
        # 检查Scrapy安装
        try:
            import scrapy
            print(f"✓ Scrapy版本: {scrapy.__version__}")
        except ImportError:
            print("❌ Scrapy未安装，请运行: pip install scrapy")
            return False
        
        # 检查项目目录
        if not os.path.exists('examples'):
            print("❌ 错误: 请在项目根目录运行此脚本")
            return False
        
        print("✓ 环境检查通过")
        return True
    
    def show_project_structure(self):
        """显示项目结构"""
        print("\n📁 项目结构:")
        print("-" * 50)
        
        for root, dirs, files in os.walk('.'):
            # 跳过隐藏目录和虚拟环境
            dirs[:] = [d for d in dirs if not d.startswith('.') and d != '__pycache__']
            
            level = root.replace('.', '').count(os.sep)
            indent = '  ' * level
            print(f"{indent}{os.path.basename(root)}/")
            
            subindent = '  ' * (level + 1)
            for file in files:
                if not file.startswith('.') and (file.endswith('.py') or file.endswith('.json') or file.endswith('.cfg')):
                    status = "✓" if os.path.exists(os.path.join(root, file)) else "❌"
                    print(f"{subindent}{status} {file}")
    
    def validate_spider_syntax(self):
        """验证爬虫语法"""
        print("\n🔧 验证爬虫语法:")
        print("-" * 50)
        
        all_valid = True
        for spider_name, spider_info in self.spiders.items():
            spider_file = spider_info['file']
            
            if not os.path.exists(spider_file):
                print(f"❌ {spider_name}: 文件不存在 ({spider_file})")
                all_valid = False
                continue
            
            try:
                with open(spider_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                compile(content, spider_file, 'exec')
                print(f"✓ {spider_name}: 语法正确")
                
            except SyntaxError as e:
                print(f"❌ {spider_name}: 语法错误 - {e}")
                all_valid = False
            except Exception as e:
                print(f"❌ {spider_name}: 检查失败 - {e}")
                all_valid = False
        
        return all_valid
    
    def list_spiders(self):
        """列出所有可用爬虫"""
        print("\n🕷️  可用爬虫:")
        print("-" * 50)
        
        for spider_name, spider_info in self.spiders.items():
            status = "✓" if os.path.exists(spider_info['file']) else "❌"
            print(f"{status} {spider_name:<15} - {spider_info['description']}")
    
    def run_spider(self, spider_name, output_file=None, method='auto'):
        """运行指定爬虫"""
        if spider_name not in self.spiders:
            print(f"❌ 错误: 爬虫 '{spider_name}' 不存在")
            return False
        
        spider_info = self.spiders[spider_name]
        spider_file = spider_info['file']
        
        if not os.path.exists(spider_file):
            print(f"❌ 错误: 爬虫文件不存在: {spider_file}")
            return False
        
        # 设置输出文件
        if not output_file:
            output_file = spider_info['default_output']
        
        # 确保输出目录存在
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        
        print(f"\n🚀 启动爬虫: {spider_name}")
        print(f"📄 文件: {spider_file}")
        print(f"📤 输出: {output_file}")
        print("-" * 50)
        
        success = False
        
        if method in ['auto', 'python']:
            success = self._run_with_python(spider_file)
            if success or method == 'python':
                return success
        
        if method in ['auto', 'scrapy']:
            success = self._run_with_scrapy(spider_file, output_file)
        
        return success
    
    def _run_with_python(self, spider_file):
        """使用Python直接运行"""
        print("📍 方法1: 直接运行Python文件...")
        
        try:
            cmd = f"python3 {spider_file}"
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0:
                print("✅ 运行成功")
                if result.stdout.strip():
                    print("📋 输出:")
                    print(result.stdout)
                return True
            else:
                print("❌ 运行失败")
                if result.stderr.strip():
                    print("⚠️  错误信息:")
                    print(result.stderr)
                return False
                
        except subprocess.TimeoutExpired:
            print("⏰ 运行超时")
            return False
        except Exception as e:
            print(f"❌ 运行异常: {e}")
            return False
    
    def _run_with_scrapy(self, spider_file, output_file):
        """使用scrapy runspider运行"""
        print("📍 方法2: 使用 scrapy runspider...")
        
        # 临时处理scrapy.cfg
        scrapy_cfg_backup = False
        if os.path.exists('scrapy.cfg'):
            os.rename('scrapy.cfg', 'scrapy.cfg.bak')
            scrapy_cfg_backup = True
        
        try:
            cmd = f"scrapy runspider {spider_file} -o {output_file}"
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0:
                print("✅ 运行成功")
                
                # 检查输出文件
                if os.path.exists(output_file):
                    size = os.path.getsize(output_file)
                    print(f"📁 数据已保存: {output_file} ({size} bytes)")
                    
                    # 尝试显示数据预览
                    if output_file.endswith('.json'):
                        self._preview_json_data(output_file)
                else:
                    print(f"⚠️  输出文件未生成: {output_file}")
                
                return True
            else:
                print("❌ 运行失败")
                if result.stderr.strip():
                    print("⚠️  错误信息:")
                    print(result.stderr)
                return False
                
        except subprocess.TimeoutExpired:
            print("⏰ 运行超时")
            return False
        except Exception as e:
            print(f"❌ 运行异常: {e}")
            return False
        finally:
            # 恢复scrapy.cfg
            if scrapy_cfg_backup and os.path.exists('scrapy.cfg.bak'):
                os.rename('scrapy.cfg.bak', 'scrapy.cfg')
    
    def _preview_json_data(self, json_file, max_items=3):
        """预览JSON数据"""
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if isinstance(data, list) and data:
                print(f"\n📊 数据预览 (共 {len(data)} 条记录):")
                print("-" * 30)
                
                for i, item in enumerate(data[:max_items]):
                    print(f"记录 {i+1}:")
                    for key, value in item.items():
                        if isinstance(value, str) and len(value) > 50:
                            value = value[:47] + "..."
                        print(f"  {key}: {value}")
                    print()
                
                if len(data) > max_items:
                    print(f"... 还有 {len(data) - max_items} 条记录")
            
        except Exception as e:
            print(f"⚠️  无法预览数据: {e}")
    
    def show_usage(self):
        """显示使用说明"""
        print("\n📖 使用说明:")
        print("-" * 50)
        print("命令格式:")
        print("  python3 spider_manager.py <command> [options]")
        print()
        print("可用命令:")
        print("  check      - 检查环境和项目状态") 
        print("  list       - 列出所有可用爬虫")
        print("  run <name> - 运行指定爬虫")
        print("  help       - 显示此帮助信息")
        print()
        print("运行爬虫选项:")
        print("  -o <file>  - 指定输出文件")
        print("  -m <method> - 指定运行方法 (python/scrapy/auto)")
        print()
        print("示例:")
        print("  python3 spider_manager.py check")
        print("  python3 spider_manager.py list") 
        print("  python3 spider_manager.py run blog_spider")
        print("  python3 spider_manager.py run simple_spider -o my_data.json")

def main():
    """主函数"""
    manager = SpiderManager()
    
    print("🕷️  Scrapy 爬虫管理器")
    print("=" * 60)
    
    if len(sys.argv) < 2:
        # 默认执行完整检查
        if not manager.check_environment():
            return
        
        manager.show_project_structure()
        manager.validate_spider_syntax()
        manager.list_spiders()
        manager.show_usage()
        return
    
    command = sys.argv[1].lower()
    
    if command == 'check':
        manager.check_environment()
        manager.show_project_structure()
        manager.validate_spider_syntax()
        
    elif command == 'list':
        if manager.check_environment():
            manager.list_spiders()
            
    elif command == 'run':
        if len(sys.argv) < 3:
            print("❌ 错误: 请指定要运行的爬虫名称")
            manager.list_spiders()
            return
        
        if not manager.check_environment():
            return
        
        spider_name = sys.argv[2]
        
        # 解析选项
        output_file = None
        method = 'auto'
        
        i = 3
        while i < len(sys.argv):
            if sys.argv[i] == '-o' and i + 1 < len(sys.argv):
                output_file = sys.argv[i + 1]
                i += 2
            elif sys.argv[i] == '-m' and i + 1 < len(sys.argv):
                method = sys.argv[i + 1]
                i += 2
            else:
                i += 1
        
        manager.run_spider(spider_name, output_file, method)
        
    elif command in ['help', '--help', '-h']:
        manager.show_usage()
        
    else:
        print(f"❌ 未知命令: {command}")
        manager.show_usage()

if __name__ == "__main__":
    main()