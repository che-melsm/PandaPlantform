import urllib.request
import urllib.error
import json
import os
import sys

# 添加项目根目录到Python路径
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

BASE_URL = 'http://127.0.0.1:8000/api'

def test_preview_media_file():
    """测试媒体文件预览功能"""
    # 获取认证令牌
    print("尝试登录获取令牌...")
    login_url = f"{BASE_URL}/auth/login/"
    login_data = {
        "username": "testuser",
        "password": "testpassword"
    }
    
    try:
        # 将字典转换为JSON字符串
        login_data_json = json.dumps(login_data).encode('utf-8')
        
        # 创建请求
        login_request = urllib.request.Request(
            login_url,
            data=login_data_json,
            headers={'Content-Type': 'application/json'},
            method='POST'
        )
        
        # 发送请求
        login_response = urllib.request.urlopen(login_request)
        login_response_data = login_response.read().decode('utf-8')
        login_response_json = json.loads(login_response_data)
        
        print(f"登录响应状态码: {login_response.getcode()}")
        
        if login_response.getcode() != 200:
            print(f"登录响应内容: {login_response_data}")
            return
        
        token = login_response_json.get('token')
        if not token:
            print("未获取到令牌")
            return
        
        print(f"成功获取令牌: {token}")
        
        # 获取媒体文件列表
        print("获取媒体文件列表...")
        list_url = f"{BASE_URL}/media/media-files/"
        headers = {"Authorization": f"Token {token}"}
        
        list_request = urllib.request.Request(
            list_url,
            headers=headers,
            method='GET'
        )
        
        list_response = urllib.request.urlopen(list_request)
        list_response_data = list_response.read().decode('utf-8')
        list_response_json = json.loads(list_response_data)
        
        print(f"列表响应状态码: {list_response.getcode()}")
        
        if list_response.getcode() != 200:
            print(f"列表响应内容: {list_response_data}")
            return
        
        # 解析响应获取第一个媒体文件ID
        media_files = list_response_json.get('results', [])
        if not media_files:
            print("没有找到任何媒体文件")
            return
        
        media_file_id = media_files[0]['id']
        print(f"找到媒体文件ID: {media_file_id}")
        
        # 预览媒体文件
        print("尝试预览媒体文件...")
        preview_url = f"{BASE_URL}/media/media-files/{media_file_id}/preview/"
        
        preview_request = urllib.request.Request(
            preview_url,
            headers=headers,
            method='GET'
        )
        
        preview_response = urllib.request.urlopen(preview_request)
        preview_response_data = preview_response.read().decode('utf-8')
        
        print(f"预览响应状态码: {preview_response.getcode()}")
        print(f"预览响应内容: {preview_response_data}")
        
    except urllib.error.HTTPError as e:
        print(f"HTTP错误: {e.code}")
        print(f"响应内容: {e.read().decode('utf-8')}")
    except Exception as e:
        print(f"测试过程中发生错误: {str(e)}")

if __name__ == "__main__":
    print("开始测试媒体文件预览功能...\n")
    test_preview_media_file()
    print("\n测试完成") 