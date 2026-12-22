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
        login_url = f"{BASE_URL}/auth/login/"
        login_data = {
            "username": "test",
            "password": "123456"
        }
        headers = {
            "Content-Type": "application/json"
        }
        response = requests.post(login_url, json=login_data, headers=headers)
        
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

def test_get_statistics():
    """测试获取统计数据API"""
    print("\n=== 测试获取统计数据API ===")
    try:
        # 获取认证token
        token = get_auth_token()
        if not token:
            print("获取token失败，测试终止")
            return

        # 测试不同类型的统计
        for stat_type in ["species", "time", "region"]:
            print(f"\n测试{stat_type}类型的统计:")
            
            # 构建请求参数
            params = {
                "type": stat_type,
                "startDate": (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d"),
                "endDate": datetime.now().strftime("%Y-%m-%d")
            }

            # 发送请求
            url = f"{BASE_URL}/statistics/?{urllib.parse.urlencode(params)}"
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
    # 测试获取统计数据
    test_get_statistics() 