"""
百度搜索测试用例文件
"""
import pytest
from playwright.sync_api import Page
import sys
from pathlib import Path
import os
from datetime import datetime


# 添加项目根目录到Python路径
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import config
from pages.baidu_home_page import BaiduHomePage


@pytest.fixture(scope="function")
def page() -> Page:
    """创建页面fixture"""
    from playwright.sync_api import sync_playwright
    
    playwright = sync_playwright().start()
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context(
        viewport={'width': 1920, 'height': 1080}
    )
    page = context.new_page()
    
    yield page
    
    page.close()
    context.close()
    browser.close()
    playwright.stop()


@pytest.fixture(scope="function")
def baidu_page(page: Page) -> BaiduHomePage:
    """百度首页fixture"""
    return BaiduHomePage(page)


class TestBaiduSearch:
    """百度搜索测试类"""
    
    def test_baidu_search_functionality(self, baidu_page: BaiduHomePage):
        """
        测试用例：百度搜索功能测试
        场景：打开百度首页，搜索"功能测试"，截图并保存为PDF
        """
        # 1. 导航到百度首页
        baidu_page.navigate()
        baidu_page.wait_for_page_load()
        
        # 2. 输入搜索关键词
        search_keyword = config.DEFAULT_SEARCH_KEYWORD
        baidu_page.enter_search_text(search_keyword)
        
        # 3. 执行搜索
        baidu_page.press_enter_key()
        baidu_page.wait_for_search_results()
        
        # 4. 生成带时间戳的文件名
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        output_dir = config.OUTPUT_DIR
        os.makedirs(output_dir, exist_ok=True)
        
        screenshot_path = os.path.join(output_dir, f"baidu_search_results_{timestamp}.png")
        pdf_path = os.path.join(output_dir, f"baidu_search_results_{timestamp}.pdf")
        
        # 5. 截图保存
        baidu_page.take_screenshot(screenshot_path)
        
        # 6. 生成PDF
        baidu_page.save_as_pdf(pdf_path)
        
        # 7. 验证结果
        assert os.path.exists(screenshot_path), f"截图文件不存在: {screenshot_path}"
        assert os.path.exists(pdf_path), f"PDF文件不存在: {pdf_path}"
        
        print(f"\n✅ 任务完成！")
        print(f"   搜索关键词: {search_keyword}")
        print(f"   截图已保存: {screenshot_path}")
        print(f"   PDF已保存: {pdf_path}")
