import requests
import json
from datetime import datetime, timedelta

BASE_URL = 'http://localhost:8000/api'

def test_logs_api():
    print("\n=== 测试系统日志API ===")
    
    # 1. 登录获取token
    login_data = {
        "username": "test",
        "password": "123456"
    }
    response = requests.post(f'{BASE_URL}/auth/login/', json=login_data)
    print("\n登录响应:")
    print(f"状态码: {response.status_code}")
    print(f"响应内容: {response.text}")
    
    if response.status_code != 200:
        print("登录失败，无法继续测试")
        return
        
    token = response.json().get('token')
    headers = {'Authorization': f'Token {token}'}
    
    # 2. 创建测试日志
    test_log = {
        "level": "info",
        "type": "test",
        "message": "这是一条测试日志",
        "details": {
            "test_key": "test_value"
        }
    }
    
    response = requests.post(f'{BASE_URL}/logs/', json=test_log, headers=headers)
    print("\n创建日志响应:")
    print(f"状态码: {response.status_code}")
    print(f"响应内容: {response.text}")
    
    # 3. 获取日志列表
    response = requests.get(f'{BASE_URL}/logs/', headers=headers)
    print("\n获取日志列表响应:")
    print(f"状态码: {response.status_code}")
    print(f"响应内容: {response.text}")
    
    # 4. 测试过滤功能
    end_date = datetime.now()
    start_date = end_date - timedelta(days=7)
    
    params = {
        'startDate': start_date.strftime('%Y-%m-%d'),
        'endDate': end_date.strftime('%Y-%m-%d'),
        'level': 'info',
        'type': 'test'
    }
    
    response = requests.get(f'{BASE_URL}/logs/', params=params, headers=headers)
    print("\n过滤日志响应:")
    print(f"状态码: {response.status_code}")
    print(f"响应内容: {response.text}")

if __name__ == '__main__':
    test_logs_api() 