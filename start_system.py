#!/usr/bin/env python3
"""
CryptoVault Pro - 启动脚本
用于启动完整的加密资产管理系统
"""

import os
import sys
import subprocess
import time
import signal
import threading

class CryptoVaultRunner:
    def __init__(self):
        self.processes = []
        self.running = False
        
    def start_backend(self):
        """启动后端服务"""
        print("启动后端服务...")
        try:
            # 更改到后端目录
            os.chdir("enterprise_backend")
            
            # 安装依赖
            print("安装后端依赖...")
            subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                          check=True, capture_output=True)
            
            # 启动FastAPI应用
            backend_process = subprocess.Popen([
                sys.executable, "-m", "uvicorn", 
                "app.main:app", 
                "--host", "0.0.0.0", 
                "--port", "8000"
            ])
            
            self.processes.append(backend_process)
            os.chdir("..")  # 返回根目录
            print("后端服务已启动，端口: 8000")
            return True
            
        except Exception as e:
            print(f"启动后端服务失败: {e}")
            return False
    
    def start_frontend(self):
        """启动前端服务"""
        print("启动前端服务...")
        try:
            # 更改到前端目录
            os.chdir("enterprise_frontend")
            
            # 安装依赖
            print("安装前端依赖...")
            subprocess.run(["npm", "install"], check=True, capture_output=True)
            
            # 启动React应用
            frontend_process = subprocess.Popen(["npm", "start"])
            
            self.processes.append(frontend_process)
            os.chdir("..")  # 返回根目录
            print("前端服务已启动，端口: 3000")
            return True
            
        except Exception as e:
            print(f"启动前端服务失败: {e}")
            return False
    
    def start_system(self):
        """启动整个系统"""
        print("启动CryptoVault Pro系统...")
        
        # 启动后端
        if not self.start_backend():
            print("无法启动后端服务")
            return False
        
        # 等待后端启动
        print("等待后端服务启动...")
        time.sleep(5)
        
        # 启动前端
        if not self.start_frontend():
            print("无法启动前端服务")
            return False
        
        self.running = True
        print("\n" + "="*50)
        print("CryptoVault Pro 系统已启动!")
        print("="*50)
        print("后端API:     http://localhost:8000")
        print("前端界面:    http://localhost:3000")
        print("API文档:     http://localhost:8000/docs")
        print("健康检查:    http://localhost:8000/health")
        print("="*50)
        print("按 Ctrl+C 停止系统")
        print("="*50)
        
        return True
    
    def stop_system(self):
        """停止整个系统"""
        print("\n正在停止系统...")
        self.running = False
        
        for process in self.processes:
            try:
                process.terminate()
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
        
        print("系统已停止")
    
    def signal_handler(self, signum, frame):
        """信号处理器"""
        print("\n收到停止信号...")
        self.stop_system()
        sys.exit(0)

def main():
    runner = CryptoVaultRunner()
    
    # 注册信号处理器
    signal.signal(signal.SIGINT, runner.signal_handler)
    signal.signal(signal.SIGTERM, runner.signal_handler)
    
    try:
        if runner.start_system():
            # 保持主进程运行
            while runner.running:
                time.sleep(1)
        else:
            print("系统启动失败")
            sys.exit(1)
            
    except KeyboardInterrupt:
        runner.stop_system()
    except Exception as e:
        print(f"系统运行出错: {e}")
        runner.stop_system()
        sys.exit(1)

if __name__ == "__main__":
    main()