#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生产环境启动脚本
用于配置和启动CryptoVault Pro应用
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

def check_docker():
    """检查Docker是否已安装"""
    try:
        result = subprocess.run(['docker', '--version'], 
                              capture_output=True, text=True, check=True)
        logger.info(f"Docker版本: {result.stdout.strip()}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        logger.error("未找到Docker，请先安装Docker")
        return False

def check_docker_compose():
    """检查Docker Compose是否已安装"""
    try:
        result = subprocess.run(['docker-compose', '--version'], 
                              capture_output=True, text=True, check=True)
        logger.info(f"Docker Compose版本: {result.stdout.strip()}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        try:
            # 检查新的docker compose命令
            result = subprocess.run(['docker', 'compose', 'version'], 
                                  capture_output=True, text=True, check=True)
            logger.info(f"Docker Compose版本: {result.stdout.strip()}")
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            logger.error("未找到Docker Compose，请先安装Docker Compose")
            return False

def build_and_run():
    """构建并运行Docker容器"""
    try:
        logger.info("开始构建Docker镜像...")
        # 使用新的docker compose命令
        subprocess.run(['docker', 'compose', 'build'], check=True)
        
        logger.info("启动Docker容器...")
        subprocess.run(['docker', 'compose', 'up', '-d'], check=True)
        
        logger.info("应用已成功启动！")
        logger.info("可以通过以下地址访问:")
        logger.info("  API: http://localhost:8000")
        logger.info("  文档: http://localhost:8000/docs")
        logger.info("  数据库: localhost:5432")
        
    except subprocess.CalledProcessError as e:
        logger.error(f"启动失败: {e}")
        sys.exit(1)

def main():
    """主函数"""
    logger.info("开始部署CryptoVault Pro...")
    
    # 检查必要工具
    if not check_docker():
        sys.exit(1)
        
    if not check_docker_compose():
        sys.exit(1)
    
    # 构建并运行
    build_and_run()

if __name__ == "__main__":
    main()