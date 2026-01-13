"""
JSONPlaceholder API测试用例
"""

import pytest
import allure
from typing import Dict, Any

from ..core.base_test import BaseTestCase, assert_api_response
from ..utils.test_utils import test_data_generator, data_loader
from ..clients.http_client import HTTPClient


class TestJSONPlaceholder(BaseTestCase):
    """JSONPlaceholder API测试类"""
    
    @pytest.fixture
    def api_client(self):
        """API客户端fixture"""
        client = self.get_api_client(base_url='https://jsonplaceholder.typicode.com')
        yield client
        client.close()
    
    @allure.title("测试获取用户列表")
    def test_get_users(self, api_client):
        """测试获取用户列表API"""
        with allure.step("发起GET请求获取用户列表"):
            response = api_client.get('/users')
            self.log_api_response(response)
        
        with allure.step("验证响应状态码和结构"):
            assert_api_response(response, success=True, contains_key=['id', 'name', 'email'])
            
        with allure.step("验证用户数据格式"):
            users = response['data']
            assert isinstance(users, list), "用户数据应该是列表格式"
            assert len(users) > 0, "应该返回至少一个用户"
            
            # 验证第一个用户的字段结构
            first_user = users[0]
            assert 'id' in first_user, "用户应该有id字段"
            assert 'name' in first_user, "用户应该有name字段"
            assert 'email' in first_user, "用户应该有email字段"
    
    @allure.title("测试获取单个用户")
    def test_get_user_by_id(self, api_client):
        """测试通过ID获取用户"""
        with allure.step("发起GET请求获取ID为1的用户"):
            response = api_client.get('/users/1')
            self.log_api_response(response)
        
        with allure.step("验证响应状态码和用户信息"):
            assert_api_response(response, status_code=200)
            
            user = response['data']
            assert user['id'] == 1, "返回的用户ID应该为1"
            assert 'name' in user, "用户应该有name字段"
            assert 'email' in user, "用户应该有email字段"
            assert isinstance(user['address'], dict), "地址应该是字典格式"
    
    @allure.title("测试获取用户的文章列表")
    def test_get_user_posts(self, api_client):
        """测试获取用户的文章"""
        with allure.step("发起GET请求获取ID为1的用户的文章"):
            response = api_client.get('/users/1/posts')
            self.log_api_response(response)
        
        with allure.step("验证响应状态码和文章结构"):
            assert_api_response(response, success=True)
            
            posts = response['data']
            assert isinstance(posts, list), "文章数据应该是列表格式"
            
            if posts:
                first_post = posts[0]
                assert 'userId' in first_post, "文章应该有userId字段"
                assert 'title' in first_post, "文章应该有title字段"
                assert 'body' in first_post, "文章应该有body字段"
    
    @allure.title("测试创建新文章")
    def test_create_post(self, api_client):
        """测试创建新文章"""
        with allure.step("准备新文章数据"):
            post_data = {
                'title': '测试文章标题',
                'body': '这是一篇测试文章的正文内容',
                'userId': 1
            }
        
        with allure.step("发起POST请求创建文章"):
            response = api_client.post('/posts', json_data=post_data)
            self.log_api_response(response)
        
        with allure.step("验证响应状态码和创建结果"):
            assert_api_response(response, status_code=201)
            
            created_post = response['data']
            assert 'id' in created_post, "创建的文章应该有id字段"
            assert created_post['title'] == post_data['title'], "标题应该匹配"
            assert created_post['body'] == post_data['body'], "正文应该匹配"
            assert created_post['userId'] == post_data['userId'], "用户ID应该匹配"
    
    @allure.title("测试更新文章")
    def test_update_post(self, api_client):
        """测试更新文章"""
        with allure.step("准备更新数据"):
            update_data = {
                'title': '更新后的文章标题',
                'body': '更新后的文章正文内容',
                'userId': 1
            }
        
        with allure.step("发起PUT请求更新文章"):
            response = api_client.put('/posts/1', json_data=update_data)
            self.log_api_response(response)
        
        with allure.step("验证响应状态码和更新结果"):
            assert_api_response(response, success=True)
            
            updated_post = response['data']
            assert updated_post['title'] == update_data['title'], "标题应该已更新"
            assert updated_post['body'] == update_data['body'], "正文应该已更新"
    
    @allure.title("测试删除文章")
    def test_delete_post(self, api_client):
        """测试删除文章"""
        with allure.step("发起DELETE请求删除文章"):
            response = api_client.delete('/posts/1')
            self.log_api_response(response)
        
        with allure.step("验证响应状态码"):
            assert_api_response(response, success=True)
            
            # JSONPlaceholder的DELETE请求返回空对象
            assert response['data'] == {}, "删除操作应该返回空对象"
    
    @allure.title("测试获取文章的评论")
    def test_get_post_comments(self, api_client):
        """测试获取文章的评论"""
        with allure.step("发起GET请求获取文章1的评论"):
            response = api_client.get('/posts/1/comments')
            self.log_api_response(response)
        
        with allure.step("验证响应状态码和评论结构"):
            assert_api_response(response, success=True)
            
            comments = response['data']
            assert isinstance(comments, list), "评论数据应该是列表格式"
            
            if comments:
                first_comment = comments[0]
                assert 'postId' in first_comment, "评论应该有postId字段"
                assert 'name' in first_comment, "评论应该有name字段"
                assert 'email' in first_comment, "评论应该有email字段"
                assert 'body' in first_comment, "评论应该有body字段"
    
    @allure.title("测试搜索文章")
    def test_search_posts(self, api_client):
        """测试搜索文章"""
        with allure.step("发起GET请求搜索包含关键字的文章"):
            # 使用搜索参数
            response = api_client.get('/posts', params={'userId': 1})
            self.log_api_response(response)
        
        with allure.step("验证响应状态码和搜索结果"):
            assert_api_response(response, success=True)
            
            posts = response['data']
            assert isinstance(posts, list), "搜索结果应该是列表格式"
            
            # 验证所有返回的文章都属于指定用户
            for post in posts:
                assert post['userId'] == 1, f"文章 {post['id']} 应该属于用户1"
    
    @allure.title("测试错误情况 - 不存在的用户")
    def test_get_nonexistent_user(self, api_client):
        """测试获取不存在的用户"""
        with allure.step("发起GET请求获取不存在的用户"):
            response = api_client.get('/users/999')
            self.log_api_response(response)
        
        with allure.step("验证响应状态码"):
            # JSONPlaceholder对于不存在的资源返回404
            assert response['status_code'] == 404, "应该返回404状态码"
            assert response['data'] == {}, "不存在的数据应该返回空对象"