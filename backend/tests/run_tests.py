import os
import sys
import importlib.util
import time

# 添加项目根目录到Python路径
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

def run_test_module(module_name):
    """运行指定的测试模块"""
    print(f"\n{'='*50}")
    print(f"运行测试: {module_name}")
    print(f"{'='*50}\n")
    
    # 获取模块的完整路径
    module_path = os.path.join(os.path.dirname(__file__), f"{module_name}.py")
    
    # 检查文件是否存在
    if not os.path.exists(module_path):
        print(f"错误: 测试模块 {module_name} 不存在")
        return False
    
    # 导入并运行模块
    try:
        spec = importlib.util.spec_from_file_location(module_name, module_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return True
    except Exception as e:
        print(f"运行测试 {module_name} 时出错: {e}")
        return False

def main():
    """运行所有测试"""
    print("开始运行所有API测试...\n")
    
    # 测试模块列表
    test_modules = [
        'test_health',
        'test_settings',
        'test_avatar',
        'test_analyze',
        'test_preview',
        'test_upload'
    ]
    
    # 运行每个测试模块
    results = []
    for module in test_modules:
        start_time = time.time()
        success = run_test_module(module)
        end_time = time.time()
        duration = end_time - start_time
        
        results.append({
            'module': module,
            'success': success,
            'duration': duration
        })
    
    # 打印测试结果摘要
    print("\n" + "="*50)
    print("测试结果摘要:")
    print("="*50)
    
    for result in results:
        status = "成功" if result['success'] else "失败"
        print(f"{result['module']}: {status} (耗时: {result['duration']:.2f}秒)")
    
    # 计算总体结果
    total_success = sum(1 for r in results if r['success'])
    total_tests = len(results)
    
    print("\n" + "="*50)
    print(f"总计: {total_success}/{total_tests} 个测试通过")
    print("="*50)

if __name__ == "__main__":
    main() 