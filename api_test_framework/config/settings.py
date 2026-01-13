"""
配置文件
"""

import os
from typing import Dict, Any
from dotenv import load_dotenv

load_dotenv()


class Config:
    """主配置类"""
    
    # 基本配置
    BASE_DIR = os.path.dirname(os.path.dirname(__file__))
    
    # API配置
    DEFAULT_TIMEOUT = 30
    MAX_RETRIES = 3
    RETRY_DELAY = 1
    
    # 测试配置
    TEST_ENVIRONMENT = os.getenv('TEST_ENVIRONMENT', 'dev')
    VERIFY_SSL = os.getenv('VERIFY_SSL', 'True').lower() == 'true'
    
    # 日志配置
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # 报告配置
    REPORT_DIR = os.path.join(BASE_DIR, 'reports')
    ALLURE_DIR = os.path.join(REPORT_DIR, 'allure')
    
    # 测试数据配置
    TEST_DATA_DIR = os.path.join(BASE_DIR, 'tests', 'data')
    
    @classmethod
    def get_api_config(cls, env: str = None) -> Dict[str, Any]:
        """获取API配置"""
        if env is None:
            env = cls.TEST_ENVIRONMENT
            
        configs = {
            'dev': {
                'base_url': 'https://httpbin.org',
                'api_key': os.getenv('DEV_API_KEY', ''),
                'headers': {
                    'Content-Type': 'application/json',
                    'User-Agent': 'API-Test-Framework/1.0.0'
                }
            },
            'test': {
                'base_url': os.getenv('TEST_BASE_URL', 'https://jsonplaceholder.typicode.com'),
                'api_key': os.getenv('TEST_API_KEY', ''),
                'headers': {
                    'Content-Type': 'application/json',
                    'User-Agent': 'API-Test-Framework/1.0.0'
                }
            },
            'staging': {
                'base_url': os.getenv('STAGING_BASE_URL', 'https://api.github.com'),
                'api_key': os.getenv('STAGING_API_KEY', ''),
                'headers': {
                    'Content-Type': 'application/json',
                    'User-Agent': 'API-Test-Framework/1.0.0'
                }
            }
        }
        
        return configs.get(env, configs['dev'])
    
    @classmethod
    def ensure_dirs(cls):
        """确保必要的目录存在"""
        dirs = [cls.REPORT_DIR, cls.ALLURE_DIR, cls.TEST_DATA_DIR]
        for dir_path in dirs:
            os.makedirs(dir_path, exist_ok=True)


# 创建配置实例
config = Config()
config.ensure_dirs()