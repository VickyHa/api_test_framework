"""
通用HTTP客户端
"""

import requests
import json
import time
from typing import Dict, Any, Optional, Union, List
from urllib.parse import urljoin
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry
from requests.exceptions import RequestException, Timeout, ConnectionError

from ..config.settings import config


class APIError(Exception):
    """API异常类"""
    pass


class HTTPClient:
    """HTTP客户端"""
    
    def __init__(self, base_url: str = None, api_key: str = None, 
                 headers: Dict[str, str] = None, timeout: int = None):
        """
        初始化HTTP客户端
        
        Args:
            base_url: 基础URL
            api_key: API密钥
            headers: 请求头
            timeout: 超时时间
        """
        self.base_url = base_url or config.get_api_config()['base_url']
        self.api_key = api_key or config.get_api_config()['api_key']
        self.headers = headers or config.get_api_config()['headers']
        self.timeout = timeout or config.DEFAULT_TIMEOUT
        
        self.session = requests.Session()
        self._setup_session()
    
    def _setup_session(self):
        """设置会话"""
        # 设置默认头部
        self.session.headers.update(self.headers)
        
        # 设置重试策略
        retry_strategy = Retry(
            total=config.MAX_RETRIES,
            backoff_factor=config.RETRY_DELAY,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        
        # 添加API密钥到头部（如果存在）
        if self.api_key:
            self.session.headers['Authorization'] = f'Bearer {self.api_key}'
    
    def _build_url(self, endpoint: str) -> str:
        """构建完整URL"""
        if endpoint.startswith(('http://', 'https://')):
            return endpoint
        return urljoin(self.base_url, endpoint)
    
    def _handle_response(self, response):
        """处理响应"""
        try:
            response.raise_for_status()
            return response
        except requests.exceptions.HTTPError as e:
            raise APIError(f"HTTP错误: {response.status_code} - {response.text}") from e
        except requests.exceptions.ConnectionError as e:
            raise APIError(f"连接错误: {str(e)}") from e
        except requests.exceptions.Timeout as e:
            raise APIError(f"请求超时: {str(e)}") from e
        except RequestException as e:
            raise APIError(f"请求异常: {str(e)}") from e
    
    def request(self, method: str, endpoint: str, 
                params: Dict = None, data: Any = None, 
                json_data: Dict = None, headers: Dict = None, 
                files: Dict = None, timeout: int = None) -> Dict[str, Any]:
        """
        发起HTTP请求
        
        Args:
            method: HTTP方法
            endpoint: 端点
            params: URL参数
            data: 请求数据
            json_data: JSON数据
            headers: 请求头
            files: 文件数据
            timeout: 超时时间
            
        Returns:
            响应数据字典
        """
        url = self._build_url(endpoint)
        
        # 合并头部
        request_headers = self.headers.copy()
        if headers:
            request_headers.update(headers)
        
        # 设置超时
        request_timeout = timeout or self.timeout
        
        try:
            response = self.session.request(
                method=method,
                url=url,
                params=params,
                data=data,
                json=json_data,
                headers=request_headers,
                files=files,
                timeout=request_timeout,
                verify=config.VERIFY_SSL
            )
            
            # 处理响应
            response = self._handle_response(response)
            
            # 解析响应内容
            content_type = response.headers.get('content-type', '')
            
            if 'application/json' in content_type:
                try:
                    return {
                        'status_code': response.status_code,
                        'headers': dict(response.headers),
                        'data': response.json(),
                        'text': response.text,
                        'url': response.url,
                        'elapsed': response.elapsed.total_seconds()
                    }
                except json.JSONDecodeError:
                    # 如果JSON解析失败，返回文本内容
                    return {
                        'status_code': response.status_code,
                        'headers': dict(response.headers),
                        'data': response.text,
                        'text': response.text,
                        'url': response.url,
                        'elapsed': response.elapsed.total_seconds()
                    }
            else:
                # 非JSON响应
                return {
                    'status_code': response.status_code,
                    'headers': dict(response.headers),
                    'data': response.content,
                    'text': response.text,
                    'url': response.url,
                    'elapsed': response.elapsed.total_seconds()
                }
                
        except APIError:
            raise
        except Exception as e:
            raise APIError(f"未知错误: {str(e)}") from e
    
    # 便利方法
    def get(self, endpoint: str, params: Dict = None, headers: Dict = None, 
            timeout: int = None) -> Dict[str, Any]:
        """GET请求"""
        return self.request('GET', endpoint, params=params, headers=headers, timeout=timeout)
    
    def post(self, endpoint: str, data: Any = None, json_data: Dict = None, 
             headers: Dict = None, files: Dict = None, timeout: int = None) -> Dict[str, Any]:
        """POST请求"""
        return self.request('POST', endpoint, data=data, json_data=json_data, 
                          headers=headers, files=files, timeout=timeout)
    
    def put(self, endpoint: str, data: Any = None, json_data: Dict = None, 
            headers: Dict = None, timeout: int = None) -> Dict[str, Any]:
        """PUT请求"""
        return self.request('PUT', endpoint, data=data, json_data=json_data, 
                          headers=headers, timeout=timeout)
    
    def patch(self, endpoint: str, data: Any = None, json_data: Dict = None, 
              headers: Dict = None, timeout: int = None) -> Dict[str, Any]:
        """PATCH请求"""
        return self.request('PATCH', endpoint, data=data, json_data=json_data, 
                          headers=headers, timeout=timeout)
    
    def delete(self, endpoint: str, headers: Dict = None, timeout: int = None) -> Dict[str, Any]:
        """DELETE请求"""
        return self.request('DELETE', endpoint, headers=headers, timeout=timeout)
    
    def close(self):
        """关闭会话"""
        self.session.close()
    
    def __enter__(self):
        """上下文管理器入口"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.close()