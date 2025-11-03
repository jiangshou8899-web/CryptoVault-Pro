#!/usr/bin/env python3
"""
CryptoVault Pro 模块化安装脚本
允许用户选择需要安装的功能模块
"""

import json
import os
import sys
import subprocess
from typing import List, Dict

def load_modules_config() -> Dict:
    """加载模块配置文件"""
    config_path = os.path.join(os.path.dirname(__file__), 'modules_config.json')
    with open(config_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def display_modules(modules: List[Dict]) -> None:
    """显示所有可用模块"""
    print("\n可用的功能模块:")
    print("-" * 50)
    for i, module in enumerate(modules, 1):
        status = "[必选]" if module['required'] else "[可选]"
        default = " (默认启用)" if module.get('default_enabled', False) else ""
        print(f"{i}. {module['display_name']} {status}{default}")
        print(f"   描述: {module['description']}")
        print()

def get_user_selection(modules: List[Dict]) -> List[str]:
    """获取用户选择的模块"""
    print("请选择要安装的模块 (输入数字，用逗号分隔，例如: 1,2,3):")
    print("输入 'all' 安装所有模块，输入 'default' 安装默认模块，输入 'q' 退出")
    
    while True:
        user_input = input("> ").strip()
        
        if user_input.lower() == 'q':
            print("退出安装程序")
            sys.exit(0)
        
        if user_input.lower() == 'all':
            # 返回所有模块名称
            return [module['name'] for module in modules]
        
        if user_input.lower() == 'default':
            # 返回默认启用的模块名称
            return [module['name'] for module in modules if module.get('default_enabled', False)]
        
        try:
            # 解析用户输入的数字
            selected_indices = [int(x.strip()) for x in user_input.split(',')]
            selected_modules = []
            
            for index in selected_indices:
                if 1 <= index <= len(modules):
                    module = modules[index - 1]
                    if module['required'] and module['name'] not in selected_modules:
                        selected_modules.append(module['name'])
                    elif not module['required'] and module['name'] not in selected_modules:
                        selected_modules.append(module['name'])
                else:
                    print(f"无效的选项: {index}，请重新输入")
                    raise ValueError("无效选项")
            
            # 确保必选模块被包含
            for module in modules:
                if module['required'] and module['name'] not in selected_modules:
                    selected_modules.append(module['name'])
            
            return selected_modules
            
        except ValueError:
            print("输入格式错误，请重新输入")

def generate_requirements(selected_modules: List[str], modules: List[Dict]) -> List[str]:
    """根据选择的模块生成依赖列表"""
    dependencies = set()
    
    # 添加基础依赖
    dependencies.update(['fastapi', 'uvicorn', 'websockets'])
    
    # 根据选择的模块添加依赖
    module_map = {module['name']: module for module in modules}
    
    for module_name in selected_modules:
        if module_name in module_map:
            module_deps = module_map[module_name].get('dependencies', [])
            dependencies.update(module_deps)
    
    # 转换为requirements格式
    requirements = []
    with open('requirements.txt', 'r', encoding='utf-8') as f:
        all_reqs = f.readlines()
    
    # 查找并添加依赖项
    for dep in dependencies:
        for req_line in all_reqs:
            if req_line.strip() and not req_line.startswith('#'):
                req_name = req_line.split('==')[0].split('>=')[0].split('<=')[0].split('>')[0].split('<')[0].strip()
                if req_name == dep:
                    requirements.append(req_line.strip())
                    break
    
    return requirements

def write_requirements_file(requirements: List[str]) -> None:
    """写入requirements文件"""
    with open('requirements_custom.txt', 'w', encoding='utf-8') as f:
        f.write("# CryptoVault Pro 自定义安装依赖文件\n")
        f.write("# 根据用户选择的模块自动生成\n\n")
        for req in sorted(requirements):  # 排序以保持一致性
            f.write(req + '\n')
    
    print(f"\n已生成自定义依赖文件: requirements_custom.txt")
    print("包含以下依赖:")
    for req in sorted(requirements):  # 排序以保持一致性
        print(f"  - {req}")

def create_dockerfile(selected_modules: List[str]) -> None:
    """创建自定义Dockerfile"""
    dockerfile_content = '''# 使用Python 3.11作为基础镜像
FROM python:3.11-slim

# 设置环境变量
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update \\
    && apt-get install -y --no-install-recommends \\
        gcc \\
        g++ \\
        libpq-dev \\
    && rm -rf /var/lib/apt/lists/*

# 复制自定义依赖文件
COPY requirements_custom.txt .

# 安装Python依赖
RUN pip install --no-cache-dir --upgrade pip \\
    && pip install --no-cache-dir -r requirements_custom.txt

# 创建非root用户
RUN adduser --disabled-password --gecos '' appuser

# 复制项目代码
COPY . .

# 更改文件所有者
RUN chown -R appuser:appuser /app

# 切换到非root用户
USER appuser

# 暴露端口
EXPOSE 8000

# 启动应用
CMD ["python", "main_custom.py"]
'''
    
    # 使用UTF-8编码写入文件
    with open('Dockerfile.custom', 'wb') as f:
        f.write(dockerfile_content.encode('utf-8'))
    
    print(f"\n已生成自定义Dockerfile: Dockerfile.custom")

def create_startup_script(selected_modules: List[str]) -> None:
    """创建启动脚本，只注册选定的模块"""
    script_content = '''#!/usr/bin/env python3
"""
CryptoVault Pro 自定义启动脚本
只注册用户选择的模块
"""

import uvicorn
from fastapi import FastAPI
from config import get_settings
from utils.logger import logger

# 获取配置
settings = get_settings()

# 创建FastAPI应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG
)

# 根据选择的模块注册路由
'''
    
    # 添加模块注册代码
    module_imports = []
    module_registrations = []
    
    module_name_map = {
        'cold_wallet': ('modules.cold_wallet', 'cold_wallet_router', '/api/wallet', '多链冷钱包'),
        'dex_aggregator': ('modules.dex_aggregator', 'dex_router', '/api/dex', 'DEX交易聚合'),
        'ai_recommendation': ('modules.ai_recommendation', 'ai_router', '/api/ai', 'AI智能推荐'),
        'token_sniper': ('modules.token_sniper', 'sniper_router', '/api/sniper', '新币狙击'),
        'data_transparency': ('modules.data_transparency', 'data_router', '/api/data', '数据透明'),
        'market_sentiment': ('modules.market_sentiment', 'sentiment_router', '/api/sentiment', '市场热度分析'),
        'solana_dex': ('modules.solana_dex', 'solana_dex_router', '/api/solana-dex', 'Solana DEX'),
        'bridge': ('modules.bridge', 'bridge_router', '/api/bridge', '跨链桥'),
        'flashbots': ('modules.flashbots', 'flashbots_router', '/api/flashbots', 'Flashbots防抢跑')
    }
    
    for module_name in selected_modules:
        if module_name in module_name_map:
            module_path, router_name, prefix, tag = module_name_map[module_name]
            module_imports.append(f"from {module_path} import router as {router_name}")
            module_registrations.append(f"app.include_router({router_name}, prefix=\"{prefix}\", tags=[\"{tag}\"])")
    
    # 添加导入语句
    for import_stmt in module_imports:
        script_content += f"{import_stmt}\n"
    
    script_content += "\n"
    
    # 添加注册语句
    for registration_stmt in module_registrations:
        script_content += f"{registration_stmt}\n"
    
    script_content += '''
# 健康检查端点
@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "modules": ''' + str(selected_modules) + '''
    }

# 根路径
@app.get("/")
async def root():
    """根路径"""
    return {
        "message": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "modules": ''' + str(selected_modules) + '''
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
'''
    
    # 使用UTF-8编码写入文件
    with open('main_custom.py', 'wb') as f:
        f.write(script_content.encode('utf-8'))
    
    print(f"\n已生成自定义启动文件: main_custom.py")

def main():
    """主函数"""
    print("欢迎使用 CryptoVault Pro 模块化安装程序")
    print("=" * 50)
    
    # 加载模块配置
    config = load_modules_config()
    modules = config['modules']
    
    # 显示模块列表
    display_modules(modules)
    
    # 获取用户选择
    selected_modules = get_user_selection(modules)
    
    print(f"\n您选择了以下模块:")
    for module_name in selected_modules:
        for module in modules:
            if module['name'] == module_name:
                print(f"  - {module['display_name']}")
    
    # 生成依赖文件
    requirements = generate_requirements(selected_modules, modules)
    write_requirements_file(requirements)
    
    # 创建自定义Dockerfile
    create_dockerfile(selected_modules)
    
    # 创建自定义启动文件
    create_startup_script(selected_modules)
    
    print("\n" + "=" * 50)
    print("安装配置完成!")
    print("\n接下来您可以:")
    print("1. 使用以下命令安装依赖:")
    print("   pip install -r requirements_custom.txt")
    print("2. 使用以下命令运行应用:")
    print("   python main_custom.py")
    print("3. 或使用Docker构建镜像:")
    print("   docker build -t cryptovault-pro -f Dockerfile.custom .")
    print("   docker run -p 8000:8000 cryptovault-pro")

if __name__ == "__main__":
    main()