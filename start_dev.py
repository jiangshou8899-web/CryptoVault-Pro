#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
本地开发启动脚本
用于启动CryptoVault Pro简化版本
"""

import os
import sys
import subprocess
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def check_python():
    """检查Python版本"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 9):
        logger.error("需要Python 3.9或更高版本")
        return False
    logger.info(f"Python版本: {sys.version}")
    return True

def install_requirements():
    """安装简化版依赖"""
    try:
        logger.info("安装简化版依赖...")
        # 安装基本依赖
        subprocess.run([sys.executable, "-m", "pip", "install", "fastapi", "uvicorn"], 
                      check=True, capture_output=True)
        logger.info("基本依赖安装完成")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"依赖安装失败: {e}")
        return False

def start_app():
    """启动应用"""
    try:
        logger.info("启动CryptoVault Pro简化版...")
        logger.info("应用将在 http://0.0.0.0:8000 上运行")
        logger.info("API文档地址: http://0.0.0.0:8000/docs")
        logger.info("按 Ctrl+C 停止应用")
        
        # 启动简化版应用
        subprocess.run([sys.executable, "minimal_app.py"], check=True)
        
    except KeyboardInterrupt:
        logger.info("应用已停止")
    except subprocess.CalledProcessError as e:
        logger.error(f"启动失败: {e}")

def main():
    """主函数"""
    logger.info("开始启动CryptoVault Pro开发环境...")
    
    # 检查Python版本
    if not check_python():
        sys.exit(1)
    
    # 安装依赖
    install_requirements()
    
    # 启动应用
    start_app()

if __name__ == "__main__":
    main()