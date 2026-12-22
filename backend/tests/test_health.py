import urllib.request
import json
import os
import sys

# 添加项目根目录到Python路径
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

def test_health_api():
    """测试健康检查API"""
    try:
        response = urllib.request.urlopen('http://127.0.0.1:8000/api/health/')
        data = response.read()
        encoding = response.info().get_content_charset('utf-8')
        json_data = json.loads(data.decode(encoding))
        
        print("健康检查API响应:")
        print(f"状态码: {response.getcode()}")
        print(f"响应内容: {json.dumps(json_data, ensure_ascii=False, indent=2)}")
    except Exception as e:
        print(f"请求出错: {e}")

if __name__ == "__main__":
    print("开始测试健康检查API...\n")
    test_health_api()
    print("\n测试完成") 