"""
测试所有模块导入
用于验证代码是否可以正常运行
"""
import sys

def test_imports():
    """测试所有关键模块的导入"""
    errors = []
    
    print("=" * 60)
    print("开始测试模块导入...")
    print("=" * 60)
    
    modules_to_test = [
        ("config", "配置模块"),
        ("utils.logger", "日志模块"),
        ("main", "主应用"),
        ("modules.cold_wallet.router", "冷钱包路由"),
        ("modules.dex_aggregator.router", "DEX聚合器路由"),
        ("modules.ai_recommendation.router", "AI推荐路由"),
        ("modules.token_sniper.router", "狙击路由"),
        ("modules.data_transparency.router", "数据透明度路由"),
    ]
    
    for module_name, description in modules_to_test:
        try:
            __import__(module_name)
            print(f"OK  {description:30} - 导入成功")
        except ImportError as e:
            error_msg = f"ERR {description:30} - 导入失败: {e}"
            print(error_msg)
            errors.append(error_msg)
        except Exception as e:
            error_msg = f"WARN {description:30} - 导入异常: {e}"
            print(error_msg)
            errors.append(error_msg)
    
    print("=" * 60)
    if errors:
        print(f"发现 {len(errors)} 个错误:")
        for error in errors:
            print(f"  - {error}")
        return False
    else:
        print("所有模块导入成功！")
        print("=" * 60)
        print("可以运行: python run.py")
        return True

if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)





