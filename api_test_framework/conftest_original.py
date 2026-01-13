"""
pytest配置文件和fixtures
"""

import pytest
import os
import sys
import logging
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from api_test_framework.clients.http_client import HTTPClient
from api_test_framework.config.settings import config
from api_test_framework.utils.test_utils import test_data_generator


@pytest.fixture(scope="session")
def test_config():
    """测试配置fixture"""
    return config


@pytest.fixture(scope="session")
def logger():
    """日志fixture"""
    logging.basicConfig(
        level=getattr(logging, config.LOG_LEVEL),
        format=config.LOG_FORMAT,
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(os.path.join(config.REPORT_DIR, 'test.log'))
        ]
    )
    return logging.getLogger(__name__)


@pytest.fixture
def http_client():
    """HTTP客户端fixture"""
    client = HTTPClient()
    yield client
    client.close()


@pytest.fixture
def jsonplaceholder_client():
    """JSONPlaceholder API客户端fixture"""
    client = HTTPClient(base_url='https://jsonplaceholder.typicode.com')
    yield client
    client.close()


@pytest.fixture
def github_client():
    """GitHub API客户端fixture"""
    client = HTTPClient(base_url='https://api.github.com')
    yield client
    client.close()


@pytest.fixture
def test_data():
    """测试数据fixture"""
    return test_data_generator


@pytest.fixture(scope="function")
def clean_test_data():
    """清理测试数据fixture（用于测试后清理）"""
    yield
    # 在这里可以添加清理逻辑，比如删除临时文件、清理数据库等
    print("执行测试后清理...")


@pytest.fixture(autouse=True)
def setup_test_environment(request, logger):
    """自动执行的测试环境设置"""
    logger.info(f"开始执行测试: {request.node.name}")
    yield
    logger.info(f"测试完成: {request.node.name}")


def pytest_configure(config):
    """pytest配置钩子"""
    # 注册自定义标记
    config.addinivalue_line("markers", "smoke: 标记为冒烟测试")
    config.addinivalue_line("markers", "integration: 标记为集成测试")
    config.addinivalue_line("markers", "unit: 标记为单元测试")
    config.addinivalue_line("markers", "api: 标记为API测试")
    config.addinivalue_line("markers", "ui: 标记为UI测试")
    
    # 设置测试环境
    os.environ['TEST_ENVIRONMENT'] = config.getoption('--env', default='dev')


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


@pytest.fixture(scope="session", autouse=True)
def ensure_directories():
    """确保必要的目录存在"""
    config.ensure_dirs()
    yield
    print("测试环境设置完成")


# 测试收集钩子
def pytest_collection_modifyitems(config, items):
    """修改测试收集"""
    # 根据标记自动添加标记
    for item in items:
        # 如果测试文件名包含"api"，自动添加api标记
        if "api" in item.nodeid.lower():
            item.add_marker(pytest.mark.api)
        
        # 如果测试文件名包含"test_jsonplaceholder"，添加smoke标记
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
    return f"API测试报告 - {config.getoption('--env', default='dev')}环境"


# 异常处理钩子
def pytest_exception_interact(node, call, report):
    """处理测试异常"""
    if report.failed:
        print(f"\n测试异常: {call.excinfo}")
        print(f"测试节点: {node}")


def pytest_runtest_makereport(item, call):
    """创建测试报告"""
    report = pytest.TestReport(
        nodeid=item.nodeid,
        location=item.location,
        keywords={},
        outcome=call.excinfo,
        longrepr=None,
        when=call.when,
        sections=[],
        duration=call.duration,
        user_properties=[]
    )
    return report