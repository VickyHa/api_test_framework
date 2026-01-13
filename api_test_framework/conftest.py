"""
pytest配置文件和fixtures - 修复版本
"""

import pytest
import os
import sys
import logging
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


def pytest_configure(config):
    """pytest配置钩子"""
    # 注册自定义标记
    config.addinivalue_line("markers", "smoke: 标记为冒烟测试")
    config.addinivalue_line("markers", "integration: 标记为集成测试")
    config.addinivalue_line("markers", "unit: 标记为单元测试")
    config.addinivalue_line("markers", "api: 标记为API测试")
    config.addinivalue_line("markers", "ui: 标记为UI测试")


def pytest_addoption(parser):
    """添加自定义命令行选项"""
    parser.addoption(
        '--env',
        action='store',
        default='dev',
        help='测试环境 (dev/test/staging)'
    )
    parser.addoption(
        '--base-url',
        action='store',
        help='API基础URL'
    )
    parser.addoption(
        '--api-key',
        action='store',
        help='API密钥'
    )
    parser.addoption(
        '--request-timeout',
        action='store',
        type=int,
        default=30,
        help='HTTP请求超时时间（秒）'
    )


# 测试收集钩子
def pytest_collection_modifyitems(config, items):
    """修改测试收集"""
    # 根据标记自动添加标记
    for item in items:
        # 如果测试文件名包含"api"，自动添加api标记
        if "api" in item.nodeid.lower():
            item.add_marker(pytest.mark.api)
        
        # 如果测试文件名包含"jsonplaceholder"，添加smoke标记
        if "jsonplaceholder" in item.nodeid.lower():
            item.add_marker(pytest.mark.smoke)
        
        # 如果测试文件名包含"test_github"，添加integration标记
        if "github" in item.nodeid.lower():
            item.add_marker(pytest.mark.integration)


# 测试运行钩子
def pytest_runtest_setup(item):
    """测试运行前设置"""
    print(f"\n{'='*60}")
    print(f"开始执行测试: {item.name}")
    print(f"{'='*60}")


def pytest_runtest_teardown(item, nextitem):
    """测试运行后清理"""
    print(f"\n{'='*60}")
    print(f"测试完成: {item.name}")
    print(f"{'='*60}\n")


def pytest_report_header(config):
    """自定义报告头部"""
    env = config.getoption('--env', default='dev')
    base_url = config.getoption('--base-url', default='Not specified')
    return [
        f"测试环境: {env}",
        f"API基础URL: {base_url}",
        f"测试目录: {config.rootdir}",
        f"Python版本: {sys.version.split()[0]}"
    ]


def pytest_html_report_title(report):
    """自定义HTML报告标题"""
    return "API测试报告"