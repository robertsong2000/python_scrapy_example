#!/usr/bin/env python3
"""
robots.txt 分析和调试工具
帮助理解 Scrapy 中的 robotstxt/forbidden 问题
"""

import requests
import sys
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser


class RobotsAnalyzer:
    """robots.txt 分析器"""
    
    def __init__(self, base_url):
        self.base_url = base_url
        self.robots_url = urljoin(base_url, '/robots.txt')
        self.rp = RobotFileParser()
        self.rp.set_url(self.robots_url)
        
    def fetch_robots_txt(self):
        """获取robots.txt内容"""
        try:
            response = requests.get(self.robots_url, timeout=10)
            
            if response.status_code == 200:
                print(f"✅ robots.txt 存在: {self.robots_url}")
                print(f"内容长度: {len(response.text)} 字符")
                print("=" * 60)
                print(response.text)
                print("=" * 60)
                return response.text
            else:
                print(f"❌ robots.txt 不存在: {self.robots_url}")
                print(f"状态码: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"❌ 获取 robots.txt 失败: {e}")
            return None
    
    def analyze_robots_rules(self, user_agents=None):
        """分析robots.txt规则"""
        if user_agents is None:
            user_agents = [
                '*',
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Scrapy',
                'python-requests',
                'bot',
                'spider'
            ]
        
        print(f"\n🔍 分析 robots.txt 规则:")
        print("-" * 50)
        
        try:
            # 读取robots.txt
            self.rp.read()
            
            for user_agent in user_agents:
                print(f"\nUser-Agent: {user_agent}")
                print(f"  爬取延迟: {self.rp.crawl_delay(user_agent)}秒")
                print(f"  请求频率: {self.rp.request_rate(user_agent)}")
                
                # 测试常见路径
                test_paths = [
                    '/',
                    '/robots.txt',
                    '/sitemap.xml',
                    '/admin/',
                    '/api/',
                    '/private/',
                    '/catalogue/',
                    '/page-1/',
                    '/page-2/'
                ]
                
                print("  路径访问权限:")
                for path in test_paths:
                    test_url = urljoin(self.base_url, path)
                    can_fetch = self.rp.can_fetch(user_agent, test_url)
                    status = "✅ 允许" if can_fetch else "❌ 禁止"
                    print(f"    {path:<15} {status}")
                    
        except Exception as e:
            print(f"❌ 分析失败: {e}")
    
    def test_specific_url(self, url, user_agent='*'):
        """测试特定URL是否被允许"""
        print(f"\n🎯 测试URL访问权限:")
        print(f"URL: {url}")
        print(f"User-Agent: {user_agent}")
        print("-" * 50)
        
        try:
            self.rp.read()
            can_fetch = self.rp.can_fetch(user_agent, url)
            
            if can_fetch:
                print("✅ 允许访问")
            else:
                print("❌ 禁止访问")
                
                # 尝试找出是哪个规则导致的禁止
                print("\n可能的禁止规则:")
                self._find_blocking_rules(url, user_agent)
                
        except Exception as e:
            print(f"❌ 测试失败: {e}")
    
    def _find_blocking_rules(self, url, user_agent):
        """找出阻止访问的规则"""
        try:
            # 这里需要手动解析robots.txt来找出具体规则
            robots_content = requests.get(self.robots_url).text
            
            current_ua = None
            in_relevant_section = False
            
            for line in robots_content.split('\n'):
                line = line.strip()
                
                if line.startswith('User-agent:'):
                    ua = line.split(':', 1)[1].strip()
                    in_relevant_section = (ua == user_agent or ua == '*')
                    current_ua = ua
                
                elif in_relevant_section and line.startswith('Disallow:'):
                    disallow_path = line.split(':', 1)[1].strip()
                    if url.endswith(disallow_path) or disallow_path in url:
                        print(f"  User-agent: {current_ua}")
                        print(f"  Disallow: {disallow_path}")
                        
        except Exception as e:
            print(f"  无法解析具体规则: {e}")
    
    def suggest_solutions(self):
        """建议解决方案"""
        print(f"\n💡 解决 robotstxt/forbidden 的建议:")
        print("-" * 50)
        print("1. 🔧 忽略 robots.txt (谨慎使用):")
        print("   在Scrapy设置中添加: 'ROBOTSTXT_OBEY': False")
        print()
        print("2. 🎭 更换 User-Agent:")
        print("   使用更通用的浏览器User-Agent")
        print()
        print("3. ⏰ 增加爬取延迟:")
        print("   设置: 'DOWNLOAD_DELAY': 2")
        print()
        print("4. 📧 联系网站管理员:")
        print("   请求爬取权限或了解具体限制")
        print()
        print("5. 🔍 使用API:")
        print("   如果网站提供API，优先使用API获取数据")


def analyze_scrapy_robotstxt_error(base_url):
    """分析Scrapy中的robotstxt/forbidden错误"""
    print("🤖 Scrapy robots.txt 错误分析工具")
    print("=" * 60)
    
    analyzer = RobotsAnalyzer(base_url)
    
    # 1. 获取robots.txt内容
    robots_content = analyzer.fetch_robots_txt()
    
    # 2. 分析规则
    if robots_content:
        analyzer.analyze_robots_rules()
    else:
        print("\n⚠️  网站没有robots.txt文件")
        print("这意味着Scrapy的robotstxt/forbidden错误可能由其他原因导致:")
        print("- 网络连接问题")
        print("- 服务器返回错误状态码") 
        print("- Scrapy内部处理问题")
    
    # 3. 测试具体URL
    test_urls = [
        base_url,
        urljoin(base_url, '/'),
        urljoin(base_url, '/catalogue/'),
        urljoin(base_url, '/catalogue/page-2.html')
    ]
    
    for url in test_urls:
        analyzer.test_specific_url(url, 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
    
    # 4. 建议解决方案
    analyzer.suggest_solutions()


def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("使用方法:")
        print("  python3 robots_analyzer.py <网站URL>")
        print()
        print("示例:")
        print("  python3 robots_analyzer.py https://books.toscrape.com")
        print("  python3 robots_analyzer.py https://quotes.toscrape.com")
        return
    
    base_url = sys.argv[1]
    
    # 确保URL格式正确
    if not base_url.startswith(('http://', 'https://')):
        base_url = 'https://' + base_url
    
    try:
        analyze_scrapy_robotstxt_error(base_url)
    except KeyboardInterrupt:
        print("\n分析被用户中断")
    except Exception as e:
        print(f"分析过程中出错: {e}")


if __name__ == "__main__":
    main()