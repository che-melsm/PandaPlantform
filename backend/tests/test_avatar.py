import urllib.request
import urllib.error
import json
import os
import sys
import mimetypes
import uuid

# 添加项目根目录到Python路径
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

BASE_URL = 'http://127.0.0.1:8000/api'

def test_upload_avatar_api():
    """测试上传头像API（模拟）"""
    print("上传头像API测试:")
    print("注意: 此API需要上传文件和认证令牌，无法在此简单脚本中完整测试")
    print("要测试此API，您需要通过表单提交一个图片文件，并提供认证令牌")
    print("API路径: /api/upload/avatar/")
    print("HTTP方法: POST")
    print("所需参数: avatar (文件), Authorization (令牌)")
    
    # 尝试登录获取令牌
    auth_data = {
        'username': 'admin',
        'password': 'admin'
    }
    
    try:
        # 将字典转换为JSON字符串
        auth_data_json = json.dumps(auth_data).encode('utf-8')
        
        # 创建请求
        auth_request = urllib.request.Request(
            f'{BASE_URL}/auth/login/',
            data=auth_data_json,
            headers={'Content-Type': 'application/json'},
            method='POST'
        )
        
        # 发送请求
        auth_response = urllib.request.urlopen(auth_request)
        auth_response_data = auth_response.read().decode('utf-8')
        auth_response_json = json.loads(auth_response_data)
        
        print("\n登录API响应:")
        print(f"状态码: {auth_response.getcode()}")
        print(f"响应内容: {json.dumps(auth_response_json, ensure_ascii=False, indent=2)}")
        
        # 如果我们有令牌，提供上传头像的示例代码
        if auth_response.getcode() == 200:
            token = auth_response_json.get('token')
            print("\n获取到认证令牌，以下是上传头像的示例代码:")
            print("""
# 使用requests库上传文件
import requests

url = 'http://127.0.0.1:8000/api/upload/avatar/'
headers = {'Authorization': f'Token {token}'}
files = {'avatar': open('path/to/your/image.jpg', 'rb')}

response = requests.post(url, headers=headers, files=files)
print(response.status_code)
print(response.json())
            """)
    except urllib.error.HTTPError as e:
        print(f"HTTP错误: {e.code}")
        print(f"响应内容: {e.read().decode('utf-8')}")
    except Exception as e:
        print(f"请求出错: {e}")

if __name__ == "__main__":
    print("开始测试上传头像API...\n")
    test_upload_avatar_api()
    print("\n测试完成") 