"""
简单的API测试用例
"""

import pytest
import requests
import allure


class TestSimpleAPI:
    """简单的API测试类"""
    
    def test_get_users(self):
        """测试获取用户列表"""
        with allure.step("发起GET请求获取用户列表"):
            response = requests.get('https://jsonplaceholder.typicode.com/users')
        
        with allure.step("验证响应状态码为200"):
            assert response.status_code == 200
        
        with allure.step("验证响应数据格式和内容"):
            data = response.json()
            assert isinstance(data, list), "响应数据应该是列表格式"
            assert len(data) > 0, "应该返回至少一个用户"
            
            # 验证第一个用户的字段
            first_user = data[0]
            required_fields = ["id", "name", "username", "email", "address", "phone", "website", "company"]
            for field in required_fields:
                assert field in first_user, f"响应中缺少必要字段: {field}"