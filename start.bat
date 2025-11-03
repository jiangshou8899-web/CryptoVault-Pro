@echo off
chcp 65001 >nul
echo ============================================================
echo 🚀 CryptoVault Pro API - 启动脚本
echo ============================================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未检测到Python，请先安装Python 3.11+
    echo.
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✅ Python已安装
python --version
echo.

REM 检查依赖
echo 📦 检查依赖...
pip show fastapi >nul 2>&1
if errorlevel 1 (
    echo ⚠️  检测到缺少依赖，正在安装...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ❌ 依赖安装失败，请手动运行: pip install -r requirements.txt
        pause
        exit /b 1
    )
) else (
    echo ✅ 依赖已安装
)
echo.

REM 测试导入
echo 🧪 测试模块导入...
python test_imports.py
if errorlevel 1 (
    echo.
    echo ❌ 模块导入测试失败，请检查错误信息
    pause
    exit /b 1
)
echo.

REM 创建必要目录
if not exist "wallets" mkdir wallets
if not exist "logs" mkdir logs
echo ✅ 目录结构已就绪
echo.

REM 启动服务
echo ============================================================
echo 🚀 正在启动服务...
echo ============================================================
echo.
echo 📖 API文档: http://localhost:8000/docs
echo 📊 健康检查: http://localhost:8000/health
echo.
echo 按 Ctrl+C 停止服务
echo ============================================================
echo.

python run.py

pause





