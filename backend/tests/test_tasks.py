import urllib.request
import urllib.parse
import json
import os
import sys
import requests
from datetime import datetime, timedelta

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 设置基础URL
BASE_URL = "http://127.0.0.1:8000/api"

def get_auth_token():
    """获取认证token"""
    try:
        # 登录获取token
        login_url = f"{BASE_URL}/auth/login/"
        login_data = {
            "username": "test",  # 使用username字段
            "password": "123456"
        }
        headers = {
            "Content-Type": "application/json"
        }
        response = requests.post(login_url, json=login_data, headers=headers)
        
        # 打印登录响应内容，用于调试
        print("登录响应:", response.text)
        
        if response.status_code == 400:
            print(f"登录失败，响应内容: {response.text}")
            return None
            
        response.raise_for_status()
        return response.json().get("token")
    except Exception as e:
        print(f"获取token失败: {str(e)}")
        if hasattr(e, 'response'):
            print(f"错误响应: {e.response.text}")
        return None

def test_get_task_list():
    """测试获取任务列表API"""
    print("\n=== 测试获取任务列表API ===")
    try:
        # 获取认证token
        token = get_auth_token()
        if not token:
            print("获取token失败，测试终止")
            return

        # 构建请求参数
        params = {
            "page": 1,
            "pageSize": 10
        }

        # 发送请求
        url = f"{BASE_URL}/tasks/?{urllib.parse.urlencode(params)}"
        headers = {
            "Authorization": f"Token {token}",
            "Content-Type": "application/json"
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()

        # 打印响应结果
        print(f"状态码: {response.status_code}")
        print("响应内容:")
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))

    except requests.exceptions.HTTPError as e:
        print(f"HTTP错误: {str(e)}")
        print(f"错误响应: {e.response.text if hasattr(e, 'response') else '无响应内容'}")
    except Exception as e:
        print(f"发生错误: {str(e)}")

def test_get_task_detail(task_id):
    """测试获取任务详情API"""
    print(f"\n=== 测试获取任务详情API (任务ID: {task_id}) ===")
    try:
        # 获取认证token
        token = get_auth_token()
        if not token:
            print("获取token失败，测试终止")
            return

        # 发送请求
        url = f"{BASE_URL}/tasks/{task_id}/"
        headers = {
            "Authorization": f"Token {token}",
            "Content-Type": "application/json"
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()

        # 打印响应结果
        print(f"状态码: {response.status_code}")
        print("响应内容:")
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))

    except requests.exceptions.HTTPError as e:
        print(f"HTTP错误: {str(e)}")
        print(f"错误响应: {e.response.text if hasattr(e, 'response') else '无响应内容'}")
    except Exception as e:
        print(f"发生错误: {str(e)}")

def test_cancel_task(task_id):
    """测试取消任务API"""
    print(f"\n=== 测试取消任务API (任务ID: {task_id}) ===")
    try:
        # 获取认证token
        token = get_auth_token()
        if not token:
            print("获取token失败，测试终止")
            return

        # 发送请求
        url = f"{BASE_URL}/tasks/{task_id}/cancel/"
        headers = {
            "Authorization": f"Token {token}",
            "Content-Type": "application/json"
        }
        response = requests.post(url, headers=headers)
        response.raise_for_status()

        # 打印响应结果
        print(f"状态码: {response.status_code}")
        print("响应内容:")
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))

    except requests.exceptions.HTTPError as e:
        print(f"HTTP错误: {str(e)}")
        print(f"错误响应: {e.response.text if hasattr(e, 'response') else '无响应内容'}")
    except Exception as e:
        print(f"发生错误: {str(e)}")

def test_get_task_result(task_id):
    """测试获取任务结果API"""
    print(f"\n=== 测试获取任务结果API (任务ID: {task_id}) ===")
    try:
        # 获取认证token
        token = get_auth_token()
        if not token:
            print("获取token失败，测试终止")
            return

        # 发送请求
        url = f"{BASE_URL}/tasks/{task_id}/result/"
        headers = {
            "Authorization": f"Token {token}",
            "Content-Type": "application/json"
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()

        # 打印响应结果
        print(f"状态码: {response.status_code}")
        print("响应内容:")
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))

    except requests.exceptions.HTTPError as e:
        print(f"HTTP错误: {str(e)}")
        print(f"错误响应: {e.response.text if hasattr(e, 'response') else '无响应内容'}")
    except Exception as e:
        print(f"发生错误: {str(e)}")

if __name__ == "__main__":
    # 测试获取任务列表
    test_get_task_list()
    
    # 等待用户输入任务ID
    task_id = input("\n请输入要测试的任务ID（直接回车跳过其他测试）: ")
    if task_id:
        # 测试获取任务详情
        test_get_task_detail(task_id)
        
        # 测试取消任务
        test_cancel_task(task_id)
        
        # 测试获取任务结果
        test_get_task_result(task_id)