#!/usr/bin/env python3
"""
Vector帮助文档Playwright爬虫
使用Playwright处理JavaScript和iframe的最佳解决方案
"""

import argparse
import json
import sys
import time
from datetime import datetime
from urllib.parse import urljoin, urlparse

try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("❌ 未安装 Playwright")
    print("📦 安装命令: pip install playwright")
    print("🔧 初始化命令: playwright install chromium")


def scrape_vector_docs_with_playwright(url, max_pages=3, output_file=None):
    """使用Playwright爬取Vector帮助文档"""
    
    if not PLAYWRIGHT_AVAILABLE:
        print("❌ Playwright未安装，无法继续")
        return
    
    print("🚀 启动Playwright爬虫")
    print(f"🎯 目标URL: {url}")
    print(f"📄 最大页面数: {max_pages}")
    print("=" * 60)
    
    results = []
    visited_urls = set()
    
    with sync_playwright() as p:
        # 启动浏览器
        browser = p.chromium.launch(
            headless=True,  # 无头模式
            args=[
                '--no-sandbox',
                '--disable-dev-shm-usage',
                '--disable-blink-features=AutomationControlled'
            ]
        )
        
        # 创建上下文和页面
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            viewport={'width': 1920, 'height': 1080}
        )
        
        page = context.new_page()
        
        # 设置超时
        page.set_default_timeout(30000)  # 30秒
        
        try:
            urls_to_visit = [url]
            pages_scraped = 0
            
            while urls_to_visit and pages_scraped < max_pages:
                current_url = urls_to_visit.pop(0)
                
                if current_url in visited_urls:
                    continue
                
                visited_urls.add(current_url)
                pages_scraped += 1
                
                print(f"\n📖 正在爬取页面 ({pages_scraped}/{max_pages}): {current_url}")
                
                try:
                    # 访问页面
                    page.goto(current_url, wait_until='networkidle', timeout=30000)
                    
                    # 等待页面加载
                    time.sleep(2)
                    
                    # 分析页面结构
                    page_data = analyze_page_with_playwright(page, current_url)
                    
                    # 尝试处理iframe
                    iframe_data = extract_iframe_content(page)
                    if iframe_data:
                        page_data.update(iframe_data)
                    
                    # 查找相关链接
                    if pages_scraped < max_pages:
                        related_urls = find_related_urls(page, current_url)
                        for related_url in related_urls:
                            if related_url not in visited_urls and len(urls_to_visit) < 5:
                                urls_to_visit.append(related_url)
                                print(f"🔗 发现相关链接: {related_url}")
                    
                    results.append(page_data)
                    
                    print(f"✅ 页面爬取完成，提取内容长度: {len(page_data.get('content', ''))}")
                    
                except Exception as e:
                    print(f"❌ 页面爬取失败: {e}")
                    error_data = {
                        'url': current_url,
                        'error': str(e),
                        'crawl_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        'status': 'failed'
                    }
                    results.append(error_data)
        
        finally:
            browser.close()
    
    # 保存结果
    if not output_file:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = f'output/playwright_vector_{timestamp}.json'
    
    # 确保输出目录存在
    import os
    os.makedirs('output', exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ 爬取完成！结果已保存到: {output_file}")
    print(f"📊 总共爬取了 {len(results)} 个页面")
    
    return results


def analyze_page_with_playwright(page, url):
    """使用Playwright分析页面内容"""
    
    try:
        # 基础信息
        title = page.title()
        
        # 尝试多种方式提取内容
        content = extract_page_content(page)
        
        # 提取导航信息
        navigation = extract_navigation_info(page)
        
        # 提取元数据
        meta_data = extract_meta_data(page)
        
        # 分析页面结构
        structure_info = analyze_page_structure(page)
        
        page_data = {
            'url': url,
            'title': title,
            'content': content,
            'navigation': navigation,
            'meta_data': meta_data,
            'structure_info': structure_info,
            'crawl_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'crawl_method': 'playwright',
            'content_length': len(content),
            'content_quality': assess_content_quality(content, structure_info)
        }
        
        return page_data
        
    except Exception as e:
        print(f"⚠️ 页面分析出错: {e}")
        return {
            'url': url,
            'error': str(e),
            'crawl_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'status': 'analysis_failed'
        }


def extract_page_content(page):
    """提取页面内容"""
    content_strategies = [
        # 主要内容区域
        '#contentBody',
        '#main',
        '.main-content',
        '.content',
        'main',
        'article',
        
        # 文档特定
        '.topic-content',
        '.help-content',
        '.documentation',
        
        # 通用
        'body'
    ]
    
    for selector in content_strategies:
        try:
            elements = page.locator(selector)
            if elements.count() > 0:
                content = elements.first.text_content()
                if content and len(content.strip()) > 100:
                    # 清理内容
                    content = clean_content_text(content)
                    if len(content) > 100:  # 确保有足够内容
                        return content
        except:
            continue
    
    # 如果都失败了，提取body内容
    try:
        body_content = page.locator('body').text_content()
        return clean_content_text(body_content) if body_content else "无内容"
    except:
        return "内容提取失败"


def extract_iframe_content(page):
    """提取iframe内容"""
    iframe_data = {}
    
    try:
        # 查找iframe
        iframes = page.locator('iframe')
        iframe_count = iframes.count()
        
        print(f"🖼️ 检测到 {iframe_count} 个iframe")
        
        if iframe_count > 0:
            iframe_contents = []
            
            for i in range(min(iframe_count, 3)):  # 最多处理3个iframe
                try:
                    iframe = iframes.nth(i)
                    
                    # 获取iframe属性
                    src = iframe.get_attribute('src')
                    name = iframe.get_attribute('name')
                    
                    print(f"📄 处理iframe {i+1}: name={name}, src={src}")
                    
                    # 尝试切换到iframe并提取内容
                    if name:
                        try:
                            # 等待iframe加载
                            page.wait_for_function(
                                f"document.querySelector('iframe[name=\"{name}\"]')",
                                timeout=5000
                            )
                            
                            # 获取iframe的frame对象
                            frame = page.frame(name=name)
                            if frame:
                                # 等待frame内容加载
                                frame.wait_for_load_state('networkidle', timeout=10000)
                                
                                # 提取iframe内容
                                iframe_title = ""
                                iframe_content = ""
                                
                                try:
                                    iframe_title = frame.locator('h1, h2, h3').first.text_content() or ""
                                except:
                                    pass
                                
                                try:
                                    iframe_content = frame.locator('body').text_content() or ""
                                    iframe_content = clean_content_text(iframe_content)
                                except:
                                    pass
                                
                                if iframe_content and len(iframe_content) > 50:
                                    iframe_contents.append({
                                        'name': name,
                                        'src': src,
                                        'title': iframe_title,
                                        'content': iframe_content[:2000],  # 限制长度
                                        'content_length': len(iframe_content)
                                    })
                                    
                                    print(f"✅ 成功提取iframe内容，长度: {len(iframe_content)}")
                        except Exception as e:
                            print(f"⚠️ iframe处理失败: {e}")
                
                except Exception as e:
                    print(f"⚠️ iframe {i+1} 处理出错: {e}")
            
            iframe_data['iframe_contents'] = iframe_contents
            iframe_data['iframe_count'] = iframe_count
            
            # 如果有有效的iframe内容，使用最长的那个作为主要内容
            if iframe_contents:
                longest_content = max(iframe_contents, key=lambda x: x['content_length'])
                iframe_data['main_iframe_content'] = longest_content['content']
                iframe_data['main_iframe_title'] = longest_content['title']
    
    except Exception as e:
        print(f"❌ iframe分析失败: {e}")
        iframe_data['iframe_error'] = str(e)
    
    return iframe_data


def extract_navigation_info(page):
    """提取导航信息"""
    navigation = {
        'breadcrumbs': [],
        'menu_items': [],
        'toc_items': []
    }
    
    try:
        # 面包屑
        breadcrumb_selectors = ['.breadcrumb a', '.breadcrumbs a', '[data-mc-breadcrumbs] a']
        for selector in breadcrumb_selectors:
            try:
                links = page.locator(selector)
                for i in range(min(links.count(), 10)):
                    link = links.nth(i)
                    text = link.text_content()
                    href = link.get_attribute('href')
                    if text and text.strip():
                        navigation['breadcrumbs'].append({
                            'text': text.strip(),
                            'href': href
                        })
                if navigation['breadcrumbs']:
                    break
            except:
                continue
        
        # 目录
        toc_selectors = ['.toc a', '.tree a', '#toc a']
        for selector in toc_selectors:
            try:
                links = page.locator(selector)
                for i in range(min(links.count(), 15)):
                    link = links.nth(i)
                    text = link.text_content()
                    href = link.get_attribute('href')
                    if text and text.strip() and len(text.strip()) > 2:
                        navigation['toc_items'].append({
                            'text': text.strip(),
                            'href': href
                        })
                if navigation['toc_items']:
                    break
            except:
                continue
    
    except Exception as e:
        print(f"⚠️ 导航提取失败: {e}")
    
    return navigation


def extract_meta_data(page):
    """提取元数据"""
    meta_data = {}
    
    try:
        # 基础meta标签
        meta_selectors = {
            'description': 'meta[name="description"]',
            'keywords': 'meta[name="keywords"]',
            'author': 'meta[name="author"]',
            'og_title': 'meta[property="og:title"]',
            'og_description': 'meta[property="og:description"]'
        }
        
        for key, selector in meta_selectors.items():
            try:
                element = page.locator(selector)
                if element.count() > 0:
                    content = element.get_attribute('content')
                    if content:
                        meta_data[key] = content
            except:
                continue
    
    except Exception as e:
        print(f"⚠️ 元数据提取失败: {e}")
    
    return meta_data


def analyze_page_structure(page):
    """分析页面结构"""
    structure = {}
    
    try:
        # 统计各种元素
        structure['element_counts'] = {
            'headings': page.locator('h1, h2, h3, h4, h5, h6').count(),
            'paragraphs': page.locator('p').count(),
            'links': page.locator('a').count(),
            'images': page.locator('img').count(),
            'iframes': page.locator('iframe').count(),
            'scripts': page.locator('script').count(),
            'forms': page.locator('form').count()
        }
        
        # 检查特定容器
        structure['containers'] = {
            'has_main': page.locator('main').count() > 0,
            'has_article': page.locator('article').count() > 0,
            'has_nav': page.locator('nav').count() > 0,
            'has_sidebar': page.locator('.sidebar, aside').count() > 0
        }
    
    except Exception as e:
        print(f"⚠️ 结构分析失败: {e}")
        structure['error'] = str(e)
    
    return structure


def find_related_urls(page, current_url):
    """查找相关URL"""
    related_urls = []
    
    try:
        base_domain = urlparse(current_url).netloc
        
        # 优先级选择器
        priority_selectors = [
            '.toc a',
            '.tree a',
            'nav a',
            '.related a',
            'a[href*="Topics"]',
            'a[href*="CAPL"]'
        ]
        
        seen_urls = set()
        
        for selector in priority_selectors:
            try:
                links = page.locator(selector)
                for i in range(min(links.count(), 5)):  # 每个选择器最多5个链接
                    link = links.nth(i)
                    href = link.get_attribute('href')
                    text = link.text_content()
                    
                    if href and text and text.strip():
                        # 构建绝对URL
                        if href.startswith('http'):
                            absolute_url = href
                        else:
                            absolute_url = urljoin(current_url, href)
                        
                        # 检查是否是同域名且未访问过
                        if (urlparse(absolute_url).netloc == base_domain and
                            absolute_url != current_url and
                            absolute_url not in seen_urls and
                            not href.startswith(('javascript:', 'mailto:', '#'))):
                            
                            related_urls.append(absolute_url)
                            seen_urls.add(absolute_url)
                            
                            if len(related_urls) >= 3:  # 总共最多3个相关链接
                                return related_urls
            except:
                continue
    
    except Exception as e:
        print(f"⚠️ 相关链接提取失败: {e}")
    
    return related_urls


def clean_content_text(text):
    """清理文本内容"""
    if not text:
        return ""
    
    import re
    
    # 移除多余空白
    text = re.sub(r'\s+', ' ', text)
    
    # 移除常见的导航文本
    skip_patterns = [
        r'Skip To Main Content',
        r'Account\s+Settings',
        r'Previous\s+Next',
        r'Your search for.*?returned.*?result',
        r'Logout'
    ]
    
    for pattern in skip_patterns:
        text = re.sub(pattern, '', text, flags=re.IGNORECASE)
    
    return text.strip()


def assess_content_quality(content, structure_info):
    """评估内容质量"""
    if not content:
        return "极低"
    
    score = 0
    content_length = len(content)
    
    # 长度评分
    if content_length > 2000:
        score += 3
    elif content_length > 1000:
        score += 2
    elif content_length > 500:
        score += 1
    
    # 结构评分
    if structure_info.get('element_counts', {}).get('headings', 0) > 0:
        score += 1
    if structure_info.get('element_counts', {}).get('paragraphs', 0) > 3:
        score += 1
    
    # 技术内容评分
    technical_keywords = ['function', 'parameter', 'syntax', 'example', 'return', 'capl']
    content_lower = content.lower()
    tech_score = sum(1 for keyword in technical_keywords if keyword in content_lower)
    score += min(tech_score, 2)
    
    quality_levels = ["极低", "低", "中等", "高", "很高"]
    return quality_levels[min(score // 2, 4)]


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='Vector帮助文档Playwright爬虫 - 处理JavaScript和iframe',
        epilog="""
使用示例:
  python3 vector_playwright_spider.py "https://help.vector.com/CANoeDEFamily/19/en/Help/CANoeDEFamily.htm#Topics/CAPLFunctions/Test/CAPLfunctionsTFSOverview.htm"
  python3 vector_playwright_spider.py "URL" --max-pages 5 -o output/my_docs.json
        """
    )
    
    parser.add_argument('url', help='Vector帮助文档URL')
    parser.add_argument('--max-pages', type=int, default=3, help='最大爬取页面数 (默认: 3)')
    parser.add_argument('--output', '-o', help='输出文件路径')
    
    args = parser.parse_args()
    
    # 显示启动信息
    print("=" * 70)
    print("🎭 Vector帮助文档Playwright爬虫")
    print("🔧 终极解决方案 - 处理JavaScript + iframe")
    print("=" * 70)
    print(f"🎯 目标URL: {args.url}")
    print(f"📄 最大页面数: {args.max_pages}")
    print(f"💾 输出文件: {args.output or '自动生成'}")
    print("🚀 特性: 真实浏览器、iframe支持、JavaScript渲染")
    print("=" * 70)
    
    try:
        results = scrape_vector_docs_with_playwright(args.url, args.max_pages, args.output)
        
        # 显示结果摘要
        print(f"\n📊 爬取结果摘要:")
        print(f"   📄 总页面数: {len(results)}")
        
        successful_pages = [r for r in results if 'error' not in r]
        print(f"   ✅ 成功页面: {len(successful_pages)}")
        
        if successful_pages:
            total_content = sum(len(r.get('content', '')) for r in successful_pages)
            avg_content = total_content / len(successful_pages)
            print(f"   📝 平均内容长度: {avg_content:.0f} 字符")
            
            high_quality = [r for r in successful_pages if r.get('content_quality') in ['高', '很高']]
            print(f"   🏆 高质量页面: {len(high_quality)}")
        
        print(f"\n🎉 Playwright爬虫执行完成！")
        
    except KeyboardInterrupt:
        print("\n⚠️ 爬虫被用户中断")
    except Exception as e:
        print(f"\n❌ 爬虫执行失败: {e}")
        print("💡 请确保已安装并初始化Playwright:")
        print("   pip install playwright")
        print("   playwright install chromium")
        sys.exit(1)


if __name__ == "__main__":
    main()