@echo off
chcp 65001 >nul
echo ============================================================
echo 🔍 环境诊断工具
echo ============================================================
echo.

echo [1] 检查Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python未安装或未添加到PATH
    echo.
    echo 📥 请安装Python 3.11+
    echo 下载地址: https://www.python.org/downloads/
    echo.
    echo 安装时请勾选 "Add Python to PATH"
    echo.
) else (
    python --version
    echo ✅ Python已安装
)
echo.

echo [2] 检查pip...
pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ pip未安装
) else (
    pip --version
    echo ✅ pip已安装
)
echo.

echo [3] 检查Python3...
python3 --version >nul 2>&1
if errorlevel 1 (
    echo ⚠️  python3命令不可用（可能需要使用python命令）
) else (
    python3 --version
    echo ✅ python3可用
)
echo.

echo [4] 检查py命令（Windows Python Launcher）...
py --version >nul 2>&1
if errorlevel 1 (
    echo ❌ py命令不可用
) else (
    py --version
    echo ✅ py命令可用（可以使用 py run.py 运行）
)
echo.

echo ============================================================
echo 📋 诊断结果
echo ============================================================
echo.
echo 如果Python未安装:
echo   1. 访问 https://www.python.org/downloads/
echo   2. 下载Python 3.11或更高版本
echo   3. 安装时勾选 "Add Python to PATH"
echo   4. 重启命令行窗口
echo.
echo 如果Python已安装但命令不可用:
echo   1. 检查环境变量PATH是否包含Python目录
echo   2. 尝试使用 py 命令: py run.py
echo   3. 或使用完整路径运行Python
echo.
pause





