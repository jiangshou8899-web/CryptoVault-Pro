"""
简化的测试脚本 - 不依赖外部库
用于检查Python环境和基本功能
"""
import sys
import os

def test_basic():
    """测试基本Python功能"""
    print("=" * 60)
    print("🧪 基础环境测试")
    print("=" * 60)
    
    # 测试1: Python版本
    print(f"\n[1] Python版本: {sys.version}")
    version_info = sys.version_info
    if version_info.major >= 3 and version_info.minor >= 9:
        print("   ✅ Python版本符合要求 (3.9+)")
    else:
        print("   ❌ Python版本过低，需要3.9+")
    
    # 测试2: 当前目录
    print(f"\n[2] 当前工作目录: {os.getcwd()}")
    if os.path.exists("main.py"):
        print("   ✅ 找到main.py")
    else:
        print("   ❌ 未找到main.py，请确保在项目根目录运行")
    
    # 测试3: 关键文件
    print("\n[3] 检查关键文件:")
    key_files = [
        "main.py",
        "config.py",
        "requirements.txt",
        "modules/__init__.py",
        "utils/logger.py"
    ]
    all_exist = True
    for file in key_files:
        if os.path.exists(file):
            print(f"   ✅ {file}")
        else:
            print(f"   ❌ {file} - 缺失")
            all_exist = False
    
    # 测试4: 模块路径
    print("\n[4] Python模块路径:")
    for path in sys.path[:3]:  # 只显示前3个
        print(f"   - {path}")
    
    return all_exist

def test_imports_simple():
    """测试基础模块导入（不安装依赖）"""
    print("\n" + "=" * 60)
    print("📦 测试模块导入")
    print("=" * 60)
    
    modules = [
        ("json", "标准库 - JSON"),
        ("datetime", "标准库 - 日期时间"),
        ("typing", "标准库 - 类型注解"),
    ]
    
    success = True
    for module_name, description in modules:
        try:
            __import__(module_name)
            print(f"   ✅ {description}")
        except ImportError as e:
            print(f"   ❌ {description} - 导入失败: {e}")
            success = False
    
    return success

def main():
    """主函数"""
    print("\n🚀 CryptoVault Pro - 环境检查工具\n")
    
    # 基础测试
    basic_ok = test_basic()
    
    # 简单导入测试
    import_ok = test_imports_simple()
    
    print("\n" + "=" * 60)
    print("📋 测试结果")
    print("=" * 60)
    
    if basic_ok and import_ok:
        print("\n✅ 基础环境检查通过！")
        print("\n下一步:")
        print("1. 安装依赖: pip install -r requirements.txt")
        print("2. 测试导入: python test_imports.py")
        print("3. 运行项目: python run.py")
    else:
        print("\n❌ 发现问题，请根据上述提示修复")
        if not basic_ok:
            print("\n⚠️  关键文件缺失，请检查项目完整性")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ 测试过程出错: {e}")
        import traceback
        traceback.print_exc()
    
    input("\n按回车键退出...")





