"""
测试基类
"""

import pytest
import json
import logging
from typing import Dict, Any, Optional, List
from unittest.mock import Mock, patch

from ..clients.http_client import HTTPClient, APIError
from ..config.settings import config


class BaseTestCase:
    """测试基类"""
    
    @pytest.fixture(autouse=True)
    def setup_test_environment(self):
        """测试环境设置"""
        self.config = config
        self.logger = self._setup_logger()
        self.api_client = None
        yield
        self._cleanup()
    
    def _setup_logger(self) -> logging.Logger:
        """设置日志"""
        logger = logging.getLogger(self.__class__.__name__)
        logger.setLevel(getattr(logging, self.config.LOG_LEVEL))
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(self.config.LOG_FORMAT)
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        return logger
    
    def _cleanup(self):
        """清理资源"""
        if self.api_client:
            self.api_client.close()
    
    def get_api_client(self, base_url: str = None, **kwargs) -> HTTPClient:
        """获取API客户端"""
        if self.api_client:
            self.api_client.close()
        
        self.api_client = HTTPClient(base_url=base_url, **kwargs)
        return self.api_client
    
    def log_test_info(self, message: str):
        """记录测试信息"""
        self.logger.info(f"[TEST] {message}")
    
    def log_api_request(self, method: str, url: str, **kwargs):
        """记录API请求"""
        self.logger.info(f"[API REQUEST] {method} {url}")
        if 'json' in kwargs:
            self.logger.info(f"[REQUEST BODY] {json.dumps(kwargs['json'], indent=2, ensure_ascii=False)}")
        if 'data' in kwargs:
            self.logger.info(f"[REQUEST DATA] {kwargs['data']}")
    
    def log_api_response(self, response: Dict[str, Any]):
        """记录API响应"""
        self.logger.info(f"[API RESPONSE] Status: {response.get('status_code')}")
        self.logger.info(f"[RESPONSE TIME] {response.get('elapsed', 0):.3f}s")
        
        # 记录响应数据（限制长度）
        data = response.get('data')
        if isinstance(data, (dict, list)):
            data_str = json.dumps(data, ensure_ascii=False)
            if len(data_str) > 500:
                data_str = data_str[:500] + "..."
            self.logger.info(f"[RESPONSE DATA] {data_str}")
        else:
            self.logger.info(f"[RESPONSE DATA] {data}")


class APIAssertions:
    """API断言工具类"""
    
    def __init__(self, response: Dict[str, Any]):
        self.response = response
        self.data = response.get('data')
        self.status_code = response.get('status_code')
    
    def assert_status_code(self, expected_code: int):
        """断言状态码"""
        assert self.status_code == expected_code, \
            f"期望状态码 {expected_code}, 实际状态码 {self.status_code}"
    
    def assert_success(self):
        """断言请求成功（2xx状态码）"""
        assert 200 <= self.status_code < 300, \
            f"请求失败，状态码: {self.status_code}"
    
    def assert_contains_key(self, key: str):
        """断言响应包含指定键"""
        if isinstance(self.data, dict):
            assert key in self.data, f"响应数据不包含键: {key}"
        else:
            raise AssertionError("响应数据不是字典格式")
    
    def assert_equals(self, expected: Any, actual: Any = None):
        """断言相等"""
        if actual is None:
            actual = self.data
        assert actual == expected, f"期望 {expected}, 实际 {actual}"
    
    def assert_contains(self, expected_item: Any, actual_list: List = None):
        """断言列表包含指定元素"""
        if actual_list is None:
            actual_list = self.data
        assert expected_item in actual_list, f"列表不包含 {expected_item}"
    
    def assert_length(self, expected_length: int, actual_list: List = None):
        """断言列表长度"""
        if actual_list is None:
            actual_list = self.data
        assert len(actual_list) == expected_length, \
            f"期望长度 {expected_length}, 实际长度 {len(actual_list)}"
    
    def assert_schema(self, schema: Dict[str, Any]):
        """断言JSON Schema（简单验证）"""
        if not isinstance(self.data, dict):
            raise AssertionError("响应数据不是字典格式，无法进行Schema验证")
        
        # 简单的Schema验证逻辑
        for key, expected_type in schema.items():
            assert key in self.data, f"Schema验证失败: 缺少键 {key}"
            
            actual_value = self.data[key]
            if expected_type == "list" and not isinstance(actual_value, list):
                raise AssertionError(f"Schema验证失败: {key} 期望为列表，实际为 {type(actual_value)}")
            elif expected_type == "dict" and not isinstance(actual_value, dict):
                raise AssertionError(f"Schema验证失败: {key} 期望为字典，实际为 {type(actual_value)}")
            elif expected_type == "str" and not isinstance(actual_value, str):
                raise AssertionError(f"Schema验证失败: {key} 期望为字符串，实际为 {type(actual_value)}")
            elif expected_type == "int" and not isinstance(actual_value, int):
                raise AssertionError(f"Schema验证失败: {key} 期望为整数，实际为 {type(actual_value)}")
            elif expected_type == "bool" and not isinstance(actual_value, bool):
                raise AssertionError(f"Schema验证失败: {key} 期望为布尔值，实际为 {type(actual_value)}")


def assert_api_response(response: Dict[str, Any], **assertions) -> APIAssertions:
    """创建API断言对象"""
    api_assertion = APIAssertions(response)
    
    # 执行断言
    if 'status_code' in assertions:
        api_assertion.assert_status_code(assertions['status_code'])
    if 'success' in assertions and assertions['success']:
        api_assertion.assert_success()
    if 'contains_key' in assertions:
        for key in assertions['contains_key']:
            api_assertion.assert_contains_key(key)
    if 'schema' in assertions:
        api_assertion.assert_schema(assertions['schema'])
    
    return api_assertion