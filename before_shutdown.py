#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
关机前准备脚本
用于保存当前工作状态和清理临时文件
"""

import os
import shutil
import logging
from datetime import datetime

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def clean_temp_files():
    """清理临时文件"""
    temp_dirs = ['__pycache__', '.pytest_cache']
    temp_extensions = ['.pyc', '.pyo', '.pyd', '.log']
    
    logger.info("开始清理临时文件...")
    
    for root, dirs, files in os.walk('.'):
        # 清理临时目录
        for temp_dir in temp_dirs:
            if temp_dir in dirs:
                dir_path = os.path.join(root, temp_dir)
                try:
                    shutil.rmtree(dir_path)
                    logger.info(f"已删除临时目录: {dir_path}")
                except Exception as e:
                    logger.warning(f"删除临时目录失败 {dir_path}: {e}")
        
        # 清理临时文件
        for file in files:
            if any(file.endswith(ext) for ext in temp_extensions):
                file_path = os.path.join(root, file)
                try:
                    os.remove(file_path)
                    logger.info(f"已删除临时文件: {file_path}")
                except Exception as e:
                    logger.warning(f"删除临时文件失败 {file_path}: {e}")
    
    logger.info("临时文件清理完成")

def backup_important_files():
    """备份重要文件"""
    backup_dir = 'backup_' + datetime.now().strftime('%Y%m%d_%H%M%S')
    
    important_files = [
        'main.py',
        'config.py',
        'minimal_app.py'
    ]
    
    important_dirs = [
        'modules',
        'utils',
        'tasks'
    ]
    
    try:
        os.makedirs(backup_dir, exist_ok=True)
        logger.info(f"创建备份目录: {backup_dir}")
        
        # 备份重要文件
        for file in important_files:
            if os.path.exists(file):
                shutil.copy2(file, backup_dir)
                logger.info(f"已备份文件: {file}")
        
        # 备份重要目录
        for directory in important_dirs:
            if os.path.exists(directory):
                shutil.copytree(directory, os.path.join(backup_dir, directory), dirs_exist_ok=True)
                logger.info(f"已备份目录: {directory}")
                
        logger.info(f"重要文件备份完成，备份位置: {backup_dir}")
        
    except Exception as e:
        logger.error(f"备份过程中出现错误: {e}")

def save_work_status():
    """保存工作状态"""
    status_file = 'work_status.txt'
    
    status_info = {
        'timestamp': datetime.now().isoformat(),
        'status': 'Ready for reboot',
        'completed_tasks': [
            'Created minimal application',
            'Prepared deployment configurations',
            'Created documentation',
            'Installed basic dependencies'
        ],
        'next_steps': [
            'Restart computer',
            'Verify application after restart',
            'Install remaining dependencies if needed'
        ]
    }
    
    try:
        with open(status_file, 'w', encoding='utf-8') as f:
            f.write(f"Work Status Report\n")
            f.write(f"==================\n")
            f.write(f"Timestamp: {status_info['timestamp']}\n")
            f.write(f"Status: {status_info['status']}\n\n")
            
            f.write(f"Completed Tasks:\n")
            for task in status_info['completed_tasks']:
                f.write(f"- {task}\n")
            
            f.write(f"\nNext Steps:\n")
            for step in status_info['next_steps']:
                f.write(f"- {step}\n")
        
        logger.info(f"工作状态已保存到: {status_file}")
        
    except Exception as e:
        logger.error(f"保存工作状态失败: {e}")

def main():
    """主函数"""
    logger.info("开始执行关机前准备工作...")
    
    # 清理临时文件
    clean_temp_files()
    
    # 备份重要文件
    backup_important_files()
    
    # 保存工作状态
    save_work_status()
    
    logger.info("关机前准备工作完成")
    logger.info("您可以安全地重启计算机了")

if __name__ == "__main__":
    main()