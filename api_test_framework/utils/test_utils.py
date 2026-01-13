"""
测试工具类
"""

import json
import random
import string
import os
import yaml
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Union
from pathlib import Path
from faker import Faker

from ..config.settings import config


class TestDataGenerator:
    """测试数据生成器"""
    
    def __init__(self):
        self.fake = Faker('zh_CN')
    
    def generate_name(self, length: int = 10) -> str:
        """生成随机姓名"""
        return self.fake.name()
    
    def generate_email(self) -> str:
        """生成随机邮箱"""
        return self.fake.email()
    
    def generate_phone(self) -> str:
        """生成随机手机号（中国格式）"""
        # 中国手机号格式：1[3-9]xxxxxxxxx
        prefix = random.choice(['130', '131', '132', '133', '134', '135', '136', '137', '138', '139',
                               '150', '151', '152', '153', '155', '156', '157', '158', '159',
                               '180', '181', '182', '183', '184', '185', '186', '187', '188', '189'])
        suffix = ''.join([str(random.randint(0, 9)) for _ in range(8)])
        return prefix + suffix
    
    def generate_id_card(self) -> str:
        """生成随机身份证号"""
        # 简化的身份证号生成（仅用于测试）
        area_code = random.choice(['110101', '310101', '440101', '440103', '500101'])
        birth_year = random.randint(1970, 2000)
        birth_month = random.randint(1, 12)
        birth_day = random.randint(1, 28)
        sequence = random.randint(1, 999)
        check_code = random.choice(['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'X'])
        
        return f"{area_code}{birth_year:04d}{birth_month:02d}{birth_day:02d}{sequence:03d}{check_code}"
    
    def generate_random_string(self, length: int = 10) -> str:
        """生成随机字符串"""
        return ''.join(random.choices(string.ascii_letters + string.digits, k=length))
    
    def generate_random_number(self, min_val: int = 1, max_val: int = 100) -> int:
        """生成随机数字"""
        return random.randint(min_val, max_val)
    
    def generate_date(self, start_date: str = None, end_date: str = None) -> str:
        """生成随机日期"""
        if start_date:
            start = datetime.strptime(start_date, '%Y-%m-%d')
        else:
            start = datetime.now() - timedelta(days=365)
        
        if end_date:
            end = datetime.strptime(end_date, '%Y-%m-%d')
        else:
            end = datetime.now()
        
        random_date = start + timedelta(
            seconds=random.randint(0, int((end - start).total_seconds()))
        )
        return random_date.strftime('%Y-%m-%d')
    
    def generate_address(self) -> Dict[str, str]:
        """生成随机地址"""
        return {
            'province': self.fake.province(),
            'city': self.fake.city(),
            'district': self.fake.district(),
            'street': self.fake.street_address(),
            'postal_code': self.fake.postcode()
        }
    
    def generate_company(self) -> Dict[str, str]:
        """生成随机公司信息"""
        return {
            'name': self.fake.company(),
            'department': self.fake.job(),
            'position': self.fake.job()
        }


class DataLoader:
    """测试数据加载器"""
    
    @staticmethod
    def load_json(file_path: str) -> Dict[str, Any]:
        """加载JSON文件"""
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    @staticmethod
    def load_yaml(file_path: str) -> Dict[str, Any]:
        """加载YAML文件"""
        with open(file_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    @staticmethod
    def load_test_data(file_name: str, data_type: str = 'json') -> Dict[str, Any]:
        """加载测试数据文件"""
        file_path = os.path.join(config.TEST_DATA_DIR, f"{file_name}.{data_type}")
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"测试数据文件不存在: {file_path}")
        
        if data_type.lower() == 'json':
            return DataLoader.load_json(file_path)
        elif data_type.lower() == 'yaml' or data_type.lower() == 'yml':
            return DataLoader.load_yaml(file_path)
        else:
            raise ValueError(f"不支持的数据类型: {data_type}")


class JsonValidator:
    """JSON验证器"""
    
    @staticmethod
    def validate_schema(data: Dict[str, Any], schema: Dict[str, Any]) -> bool:
        """简单的JSON Schema验证"""
        try:
            # 基本的类型验证
            for key, expected_type in schema.items():
                if key not in data:
                    return False
                
                actual_value = data[key]
                if expected_type == "string" and not isinstance(actual_value, str):
                    return False
                elif expected_type == "integer" and not isinstance(actual_value, int):
                    return False
                elif expected_type == "number" and not isinstance(actual_value, (int, float)):
                    return False
                elif expected_type == "boolean" and not isinstance(actual_value, bool):
                    return False
                elif expected_type == "array" and not isinstance(actual_value, list):
                    return False
                elif expected_type == "object" and not isinstance(actual_value, dict):
                    return False
            
            return True
        except Exception:
            return False
    
    @staticmethod
    def validate_required_fields(data: Dict[str, Any], required_fields: List[str]) -> bool:
        """验证必需字段"""
        return all(field in data for field in required_fields)
    
    @staticmethod
    def validate_value_range(data: Dict[str, Any], field: str, min_val: float = None, max_val: float = None) -> bool:
        """验证数值范围"""
        if field not in data:
            return False
        
        value = data[field]
        if not isinstance(value, (int, float)):
            return False
        
        if min_val is not None and value < min_val:
            return False
        if max_val is not None and value > max_val:
            return False
        
        return True


class ResponseFormatter:
    """响应格式化器"""
    
    @staticmethod
    def format_response(response: Dict[str, Any], format_type: str = 'pretty') -> str:
        """格式化响应"""
        if format_type == 'pretty':
            return json.dumps(response, indent=2, ensure_ascii=False)
        elif format_type == 'compact':
            return json.dumps(response, separators=(',', ':'), ensure_ascii=False)
        elif format_type == 'summary':
            # 返回响应摘要
            return f"""
状态码: {response.get('status_code')}
响应时间: {response.get('elapsed', 0):.3f}s
URL: {response.get('url')}
数据大小: {len(str(response.get('data', '')))} 字符
            """.strip()
        else:
            return str(response)


class FileManager:
    """文件管理工具"""
    
    @staticmethod
    def create_test_data_file(file_name: str, data: Dict[str, Any], file_type: str = 'json'):
        """创建测试数据文件"""
        os.makedirs(config.TEST_DATA_DIR, exist_ok=True)
        file_path = os.path.join(config.TEST_DATA_DIR, f"{file_name}.{file_type}")
        
        with open(file_path, 'w', encoding='utf-8') as f:
            if file_type.lower() == 'json':
                json.dump(data, f, indent=2, ensure_ascii=False)
            elif file_type.lower() == 'yaml':
                yaml.dump(data, f, default_flow_style=False, allow_unicode=True)
    
    @staticmethod
    def save_response(response: Dict[str, Any], file_name: str = None):
        """保存响应到文件"""
        if not file_name:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            file_name = f"response_{timestamp}.json"
        
        os.makedirs(config.REPORT_DIR, exist_ok=True)
        file_path = os.path.join(config.REPORT_DIR, file_name)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(response, f, indent=2, ensure_ascii=False)


# 创建全局实例
test_data_generator = TestDataGenerator()
data_loader = DataLoader()
json_validator = JsonValidator()
response_formatter = ResponseFormatter()
file_manager = FileManager()