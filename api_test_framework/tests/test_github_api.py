"""
GitHub API测试用例
"""

import pytest
import allure
from unittest.mock import patch

from ..core.base_test import BaseTestCase, assert_api_response
from ..utils.test_utils import test_data_generator
from ..clients.http_client import HTTPClient


class TestGitHubAPI(BaseTestCase):
    """GitHub API测试类"""
    
    @pytest.fixture
    def github_client(self):
        """GitHub API客户端fixture"""
        client = self.get_api_client(base_url='https://api.github.com')
        yield client
        client.close()
    
    @allure.title("测试获取仓库信息")
    def test_get_repository(self, github_client):
        """测试获取公开仓库信息"""
        with allure.step("发起GET请求获取仓库信息"):
            response = github_client.get('/repos/microsoft/vscode')
            self.log_api_response(response)
        
        with allure.step("验证响应状态码和仓库信息"):
            assert_api_response(response, success=True)
            
            repo = response['data']
            assert 'id' in repo, "仓库应该有id字段"
            assert 'name' in repo, "仓库应该有name字段"
            assert 'full_name' in repo, "仓库应该有full_name字段"
            assert repo['name'] == 'vscode', "仓库名称应该为vscode"
            assert 'owner' in repo, "仓库应该有owner信息"
    
    @allure.title("测试获取用户信息")
    def test_get_user(self, github_client):
        """测试获取用户信息"""
        with allure.step("发起GET请求获取用户信息"):
            response = github_client.get('/users/octocat')
            self.log_api_response(response)
        
        with allure.step("验证响应状态码和用户信息"):
            assert_api_response(response, success=True)
            
            user = response['data']
            assert 'login' in user, "用户应该有login字段"
            assert 'id' in user, "用户应该有id字段"
            assert user['login'] == 'octocat', "用户名应该为octocat"
    
    @allure.title("测试获取仓库的Issues")
    def test_get_repository_issues(self, github_client):
        """测试获取仓库的Issues"""
        with allure.step("发起GET请求获取仓库Issues"):
            response = github_client.get('/repos/microsoft/vscode/issues', 
                                       params={'state': 'open', 'per_page': 10})
            self.log_api_response(response)
        
        with allure.step("验证响应状态码和Issues结构"):
            assert_api_response(response, success=True)
            
            issues = response['data']
            assert isinstance(issues, list), "Issues数据应该是列表格式"
            
            if issues:
                first_issue = issues[0]
                assert 'id' in first_issue, "Issue应该有id字段"
                assert 'number' in first_issue, "Issue应该有number字段"
                assert 'title' in first_issue, "Issue应该有title字段"
                assert 'state' in first_issue, "Issue应该有state字段"
    
    @allure.title("测试搜索仓库")
    def test_search_repositories(self, github_client):
        """测试搜索仓库"""
        with allure.step("发起GET请求搜索仓库"):
            response = github_client.get('/search/repositories', 
                                       params={'q': 'python', 'sort': 'stars', 'order': 'desc'})
            self.log_api_response(response)
        
        with allure.step("验证响应状态码和搜索结果"):
            assert_api_response(response, success=True)
            
            search_result = response['data']
            assert 'total_count' in search_result, "搜索结果应该有total_count字段"
            assert 'items' in search_result, "搜索结果应该有items字段"
            assert isinstance(search_result['items'], list), "搜索结果应该是列表格式"
            
            if search_result['items']:
                first_repo = search_result['items'][0]
                assert 'full_name' in first_repo, "仓库应该有full_name字段"
                assert 'stargazers_count' in first_repo, "仓库应该有stargazers_count字段"
    
    @allure.title("测试获取仓库的Branches")
    def test_get_repository_branches(self, github_client):
        """测试获取仓库的分支"""
        with allure.step("发起GET请求获取仓库分支"):
            response = github_client.get('/repos/microsoft/vscode/branches')
            self.log_api_response(response)
        
        with allure.step("验证响应状态码和分支结构"):
            assert_api_response(response, success=True)
            
            branches = response['data']
            assert isinstance(branches, list), "分支数据应该是列表格式"
            
            # 验证至少包含main分支
            branch_names = [branch['name'] for branch in branches]
            assert 'main' in branch_names or 'master' in branch_names, "应该包含main或master分支"
    
    @allure.title("测试获取单个Issue详情")
    def test_get_single_issue(self, github_client):
        """测试获取单个Issue详情"""
        with allure.step("发起GET请求获取Issue详情"):
            response = github_client.get('/repos/microsoft/vscode/issues/1')
            self.log_api_response(response)
        
        with allure.step("验证响应状态码和Issue详情"):
            assert_api_response(response, success=True)
            
            issue = response['data']
            assert issue['number'] == 1, "Issue编号应该为1"
            assert 'title' in issue, "Issue应该有title字段"
            assert 'body' in issue, "Issue应该有body字段"
            assert 'user' in issue, "Issue应该有user信息"
    
    @allure.title("测试获取仓库的Releases")
    def test_get_repository_releases(self, github_client):
        """测试获取仓库的发布版本"""
        with allure.step("发起GET请求获取Releases"):
            response = github_client.get('/repos/microsoft/vscode/releases')
            self.log_api_response(response)
        
        with allure.step("验证响应状态码和Releases结构"):
            assert_api_response(response, success=True)
            
            releases = response['data']
            assert isinstance(releases, list), "Releases数据应该是列表格式"
            
            if releases:
                first_release = releases[0]
                assert 'tag_name' in first_release, "Release应该有tag_name字段"
                assert 'name' in first_release, "Release应该有name字段"
                assert 'published_at' in first_release, "Release应该有published_at字段"
    
    @allure.title("测试错误情况 - 不存在的仓库")
    def test_get_nonexistent_repository(self, github_client):
        """测试获取不存在的仓库"""
        with allure.step("发起GET请求获取不存在的仓库"):
            response = github_client.get('/repos/nonexistent/repo')
            self.log_api_response(response)
        
        with allure.step("验证响应状态码"):
            assert response['status_code'] == 404, "应该返回404状态码"
            assert 'message' in response['data'], "错误响应应该包含message字段"
    
    @allure.title("测试API速率限制")
    def test_api_rate_limit(self, github_client):
        """测试API速率限制"""
        with allure.step("发起GET请求检查速率限制"):
            response = github_client.get('/rate_limit')
            self.log_api_response(response)
        
        with allure.step("验证响应状态码和速率限制信息"):
            assert_api_response(response, success=True)
            
            rate_limit = response['data']
            assert 'resources' in rate_limit, "速率限制响应应该有resources字段"
            assert 'core' in rate_limit['resources'], "应该有core限制信息"
            assert 'search' in rate_limit['resources'], "应该有search限制信息"
            
            core_limit = rate_limit['resources']['core']
            assert 'limit' in core_limit, "限制信息应该有limit字段"
            assert 'remaining' in core_limit, "限制信息应该有remaining字段"
            assert 'reset' in core_limit, "限制信息应该有reset字段"