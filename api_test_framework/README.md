# API测试框架

一个基于Python + Pytest + Allure的现代化API测试框架，支持多种API测试场景。

## 特性

- 🚀 **现代化技术栈**: Python + Pytest + Allure + Requests
- 📊 **丰富的报告**: 支持Allure、HTML、覆盖率等多种报告格式
- 🔧 **灵活配置**: 支持多环境配置、自定义标记、参数化测试
- 📝 **BDD支持**: 支持Allure标签和步骤记录
- 🛠️ **工具丰富**: 包含数据生成、验证、格式化等实用工具
- 🎯 **易于扩展**: 模块化设计，便于添加新的API客户端和测试用例

## 目录结构

```
api_test_framework/
├── clients/                 # API客户端
│   ├── http_client.py      # 通用HTTP客户端
│   └── __init__.py
├── config/                  # 配置模块
│   ├── settings.py         # 主配置文件
│   └── __init__.py
├── core/                    # 核心模块
│   ├── base_test.py        # 测试基类
│   └── __init__.py
├── utils/                   # 工具模块
│   ├── test_utils.py       # 测试工具
│   └── __init__.py
├── tests/                   # 测试用例
│   ├── test_jsonplaceholder.py  # JSONPlaceholder API测试
│   ├── test_github_api.py       # GitHub API测试
│   ├── data/               # 测试数据
│   │   └── test_data.json
│   └── __init__.py
├── conftest.py             # pytest配置
├── pytest.ini             # pytest设置
├── allure.properties       # Allure配置
├── requirements.txt        # 依赖包
├── run_tests.sh           # Linux/Mac运行脚本
├── run_tests.bat          # Windows运行脚本
├── .env.example           # 环境变量示例
└── README.md              # 说明文档
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境

复制环境变量示例文件并根据需要修改：

```bash
cp .env.example .env
```

编辑 `.env` 文件，设置相应的环境变量：

```env
# 环境配置
TEST_ENVIRONMENT=dev

# API配置
DEV_API_KEY=your_dev_api_key_here
TEST_API_KEY=your_test_api_key_here

# 测试环境URL
TEST_BASE_URL=https://jsonplaceholder.typicode.com
```

### 3. 运行测试

#### 使用运行脚本

**Windows:**
```bash
# 运行所有测试
run_tests.bat

# 运行特定测试
run_tests.bat smoke          # 冒烟测试
run_tests.bat integration    # 集成测试
run_tests.bat jsonplaceholder # JSONPlaceholder API测试
run_tests.bat github        # GitHub API测试
run_tests.bat coverage     # 生成覆盖率报告
```

**Linux/Mac:**
```bash
# 运行所有测试
./run_tests.sh

# 运行特定测试
./run_tests.sh smoke          # 冒烟测试
./run_tests.sh integration    # 集成测试
./run_tests.sh jsonplaceholder # JSONPlaceholder API测试
./run_tests.sh github        # GitHub API测试
./run_tests.sh coverage     # 生成覆盖率报告
```

#### 直接使用pytest

```bash
# 运行所有测试
python -m pytest tests/ -v --alluredir=reports/allure-results --clean-alluredir

# 运行特定测试文件
python -m pytest tests/test_jsonplaceholder.py -v

# 运行带标记的测试
python -m pytest tests/ -m smoke -v
python -m pytest tests/ -m integration -v

# 生成覆盖率报告
python -m pytest tests/ --cov=api_test_framework --cov-report=html:reports/coverage
```

### 4. 查看报告

#### Allure报告

如果安装了Allure，可以生成交互式报告：

```bash
# 生成报告
allure serve reports/allure-results

# 或生成静态报告
allure generate reports/allure-results -o reports/allure-report
```

#### HTML报告

pytest会自动生成HTML报告，查看：

- 测试结果: `reports/html/index.html`
- 覆盖率报告: `reports/coverage/index.html`

## 使用示例

### 基本API测试

```python
import pytest
from api_test_framework.core.base_test import BaseTestCase, assert_api_response

class TestMyAPI(BaseTestCase):
    
    def test_get_user_info(self):
        """测试获取用户信息"""
        with self.get_api_client() as client:
            response = client.get('/users/1')
            
            # 使用断言工具
            assert_api_response(response, success=True)
            
            # 验证特定字段
            user = response['data']
            assert user['id'] == 1
            assert 'name' in user
            assert 'email' in user
```

### 数据驱动测试

```python
import pytest
from api_test_framework.utils.test_utils import test_data_generator

class TestUserAPI(BaseTestCase):
    
    @pytest.mark.parametrize("user_id", [1, 2, 3, 4, 5])
    def test_get_multiple_users(self, user_id):
        """测试获取多个用户信息"""
        with self.get_api_client() as client:
            response = client.get(f'/users/{user_id}')
            assert_api_response(response, status_code=200)
            
            user = response['data']
            assert user['id'] == user_id
```

### 批量数据生成测试

```python
from api_test_framework.utils.test_utils import test_data_generator

def test_create_user_with_generated_data():
    """测试使用生成的数据创建用户"""
    user_data = {
        'name': test_data_generator.generate_name(),
        'email': test_data_generator.generate_email(),
        'phone': test_data_generator.generate_phone(),
        'address': test_data_generator.generate_address()
    }
    
    with self.get_api_client() as client:
        response = client.post('/users', json_data=user_data)
        assert_api_response(response, status_code=201)
```

## 配置说明

### 环境配置

支持多环境配置（dev/test/staging），通过环境变量切换：

```python
from api_test_framework.config.settings import config

# 获取当前环境配置
api_config = config.get_api_config('dev')
# 或 config.get_api_config('test')
# 或 config.get_api_config('staging')
```

### 自定义标记

框架提供了多种测试标记：

- `@pytest.mark.smoke`: 冒烟测试
- `@pytest.mark.integration`: 集成测试  
- `@pytest.mark.unit`: 单元测试
- `@pytest.mark.api`: API测试
- `@pytest.mark.slow`: 慢速测试
- `@pytest.mark.fast`: 快速测试

使用示例：

```python
@pytest.mark.smoke
@pytest.mark.api
def test_critical_api():
    """关键API冒烟测试"""
    pass
```

### 自定义配置

在 `pytest.ini` 中可以自定义各种配置：

```ini
[pytest]
addopts = -v --tb=short --strict-markers --alluredir=reports/allure-results
markers = 
    smoke: 冒烟测试
    integration: 集成测试
```

## 工具说明

### TestDataGenerator

测试数据生成器，提供各种随机数据生成方法：

```python
from api_test_framework.utils.test_utils import test_data_generator

# 生成随机数据
name = test_data_generator.generate_name()
email = test_data_generator.generate_email()
phone = test_data_generator.generate_phone()
address = test_data_generator.generate_address()
```

### DataLoader

测试数据加载器：

```python
from api_test_framework.utils.test_utils import data_loader

# 加载JSON测试数据
test_data = data_loader.load_test_data('test_data', 'json')
```

### JsonValidator

JSON验证器：

```python
from api_test_framework.utils.test_utils import json_validator

# 验证数据结构
schema = {'id': 'integer', 'name': 'string', 'email': 'string'}
is_valid = json_validator.validate_schema(user_data, schema)
```

## 最佳实践

### 1. 测试用例命名

使用描述性的测试方法名：

```python
# ✅ 好的命名
def test_get_user_by_valid_id_should_return_user_info():
    pass

def test_create_user_with_valid_data_should_return_created_user():
    pass

# ❌ 避免的命名
def test_user1():
    pass

def test_create():
    pass
```

### 2. 使用Allure标签

添加详细的测试描述和步骤：

```python
import allure

@allure.title("测试用户登录功能")
@allure.description("验证用户可以使用有效的凭据登录系统")
def test_user_login():
    with allure.step("输入有效的用户名和密码"):
        # 执行步骤
        pass
    
    with allure.step("点击登录按钮"):
        # 执行步骤
        pass
    
    with allure.step("验证登录成功"):
        # 验证结果
        pass
```

### 3. 异常处理

正确处理API异常：

```python
from api_test_framework.clients.http_client import APIError

def test_api_error_handling():
    with pytest.raises(APIError) as exc_info:
        client.get('/nonexistent-endpoint')
    
    assert "404" in str(exc_info.value)
```

### 4. 测试数据隔离

确保测试之间不会相互影响：

```python
@pytest.fixture
def unique_test_data():
    """生成唯一的测试数据"""
    return {
        'email': f'test_{uuid.uuid4()}@example.com',
        'username': f'testuser_{uuid.uuid4().hex[:8]}'
    }
```

## 故障排除

### 常见问题

1. **导入错误**: 确保已正确配置PYTHONPATH
2. **依赖缺失**: 运行 `pip install -r requirements.txt`
3. **网络问题**: 检查网络连接和代理设置
4. **权限问题**: 确保有写入reports目录的权限

### 调试技巧

```python
# 启用详细日志
import logging
logging.basicConfig(level=logging.DEBUG)

# 使用pytest的--pdb标志在失败时进入调试器
python -m pytest tests/ --pdb

# 使用--capture=no查看print输出
python -m pytest tests/ --capture=no
```

## 扩展框架

### 添加新的API客户端

```python
from api_test_framework.clients.http_client import HTTPClient

class MyAPIClient(HTTPClient):
    def __init__(self):
        super().__init__(base_url='https://my-api.com')
    
    def get_users(self):
        return self.get('/users')
    
    def create_user(self, user_data):
        return self.post('/users', json_data=user_data)
```

### 添加新的测试工具

在 `utils/test_utils.py` 中添加自定义工具类：

```python
class MyCustomValidator:
    @staticmethod
    def validate_my_business_logic(data):
        # 自定义验证逻辑
        pass
```

## 贡献指南

1. Fork 项目
2. 创建特性分支
3. 提交更改
4. 推送到分支
5. 创建 Pull Request

## 许可证

MIT License