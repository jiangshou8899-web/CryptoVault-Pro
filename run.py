"""
快速启动脚本（兼容控制台不支持表情的环境）
"""
import uvicorn
from main import app

if __name__ == "__main__":
    print("=" * 60)
    print("CryptoVault Pro API 启动中...")
    print("=" * 60)
    print("API文档: http://localhost:8000/docs")
    print("健康检查: http://localhost:8000/health")
    print("=" * 60)
    
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=9000,
        reload=False,
        log_level="info"
    )





