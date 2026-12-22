import urllib.request
import urllib.error
import json
import os
import sys
import tempfile
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

BASE_URL = 'http://127.0.0.1:8000/api'

def create_test_image():
    """创建一个测试图片文件"""
    try:
        # 创建一个简单的测试图片
        from PIL import Image
        import numpy as np
        
        # 创建一个简单的测试图片
        img = Image.fromarray(np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8))
        img_path = Path(tempfile.gettempdir()) / 'test_image.jpg'
        img.save(img_path)
        return img_path
    except ImportError:
        print("警告: 无法创建测试图片，缺少PIL或numpy库")
        return None

def test_login():
    """测试登录功能"""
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
        print(f"登录响应头: {login_response.headers}")
        print(f"登录响应内容: {login_response_data}")
        
        if login_response.getcode() != 200:
            return None
        
        try:
            return login_response_json.get('token')
        except:
            print("解析JSON响应失败")
            return None
    except Exception as e:
        print(f"登录过程中发生错误: {str(e)}")
        return None

def test_upload_media_file():
    """测试上传媒体文件"""
    # 获取认证令牌
    token = test_login()
    if not token:
        print("未获取到令牌，无法继续测试上传功能")
        return
    
    print(f"成功获取令牌: {token}")
    
    # 创建测试图片
    img_path = create_test_image()
    if not img_path:
        print("无法创建测试图片，跳过上传测试")
        return
    
    try:
        # 上传文件
        print("尝试上传文件...")
        upload_url = f"{BASE_URL}/media/media-files/"
        
        headers = {
            "Authorization": f"Token {token}"
        }
        
        # 读取文件内容
        with open(img_path, 'rb') as f:
            file_content = f.read()
            file_size = len(file_content)
        
        # 准备表单数据
        boundary = '----WebKitFormBoundary' + ''.join([str(i) for i in range(10)])
        headers['Content-Type'] = f'multipart/form-data; boundary={boundary}'
        
        # 构建表单数据
        data = []
        data.append(f'--{boundary}'.encode('utf-8'))
        data.append(b'Content-Disposition: form-data; name="title"')
        data.append(b'')
        data.append('测试图片'.encode('utf-8'))
        
        data.append(f'--{boundary}'.encode('utf-8'))
        data.append(b'Content-Disposition: form-data; name="file_type"')
        data.append(b'')
        data.append(b'image')
        
        data.append(f'--{boundary}'.encode('utf-8'))
        data.append(b'Content-Disposition: form-data; name="size"')
        data.append(b'')
        data.append(str(file_size).encode('utf-8'))
        
        data.append(f'--{boundary}'.encode('utf-8'))
        data.append(b'Content-Disposition: form-data; name="description"')
        data.append(b'')
        data.append('这是一个测试上传的图片'.encode('utf-8'))
        
        data.append(f'--{boundary}'.encode('utf-8'))
        data.append(f'Content-Disposition: form-data; name="file"; filename="test_image.jpg"'.encode('utf-8'))
        data.append(b'Content-Type: image/jpeg')
        data.append(b'')
        data.append(file_content)
        
        data.append(f'--{boundary}--'.encode('utf-8'))
        
        # 合并数据
        body = b'\r\n'.join(data)
        
        # 创建请求
        upload_request = urllib.request.Request(
            upload_url,
            data=body,
            headers=headers,
            method='POST'
        )
        
        # 发送请求
        upload_response = urllib.request.urlopen(upload_request)
        upload_response_data = upload_response.read().decode('utf-8')
        
        print(f"上传响应状态码: {upload_response.getcode()}")
        print(f"上传响应头: {upload_response.headers}")
        print(f"上传响应内容: {upload_response_data}")
        
    except urllib.error.HTTPError as e:
        print(f"HTTP错误: {e.code}")
        print(f"响应内容: {e.read().decode('utf-8')}")
    except Exception as e:
        print(f"上传过程中发生错误: {str(e)}")
    finally:
        # 清理测试文件
        if img_path and os.path.exists(img_path):
            os.remove(img_path)

if __name__ == "__main__":
    print("开始测试媒体文件上传功能...\n")
    test_upload_media_file()
    print("\n测试完成") 