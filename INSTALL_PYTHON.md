# Python安装指南

## 🐍 安装Python

### Windows系统

#### 方法1: 官方安装程序（推荐）

1. **下载Python**
   - 访问: https://www.python.org/downloads/
   - 下载最新版本的Python 3.11或更高版本

2. **安装Python**
   - 双击下载的安装程序
   - ⚠️ **重要**: 勾选 "Add Python to PATH"（添加到环境变量）
   - 点击 "Install Now"
   - 等待安装完成

3. **验证安装**
   - 打开新的命令行窗口（重要：必须重新打开）
   - 输入: `python --version`
   - 应该显示: `Python 3.11.x` 或类似

#### 方法2: Microsoft Store

1. 打开Microsoft Store
2. 搜索 "Python"
3. 安装 "Python 3.11" 或更高版本
4. 安装后会自动添加到PATH

### 验证安装

运行诊断脚本：
```bash
check_environment.bat
```

或者在命令行测试：
```bash
python --version
pip --version
```

## ⚠️ 常见问题

### 问题1: "Python不是内部或外部命令"

**原因**: Python未添加到PATH环境变量

**解决**:
1. 重新安装Python，确保勾选 "Add Python to PATH"
2. 或者手动添加到PATH：
   - 找到Python安装目录（通常在 `C:\Users\用户名\AppData\Local\Programs\Python\`）
   - 添加到系统环境变量PATH中
   - 重启命令行

### 问题2: 安装后仍然找不到Python

**解决**:
1. **重启命令行窗口**（必须重新打开新的命令行）
2. 尝试使用 `py` 命令代替 `python`：
   ```bash
   py --version
   py run.py
   ```
3. 检查安装路径，使用完整路径运行

### 问题3: 多个Python版本冲突

**解决**:
使用 `py` 命令指定版本：
```bash
py -3.11 run.py  # 使用Python 3.11
```

## ✅ 安装完成后的步骤

1. **验证安装**
   ```bash
   python --version
   ```

2. **安装项目依赖**
   ```bash
   cd D:\paypal
   pip install -r requirements.txt
   ```

3. **测试导入**
   ```bash
   python test_imports.py
   ```

4. **启动服务**
   ```bash
   python run.py
   ```

## 🆘 仍然无法运行？

如果安装Python后仍然无法运行：

1. **使用py命令**:
   ```bash
   py run.py
   ```

2. **检查Python路径**:
   ```bash
   where python
   where py
   ```

3. **重新安装Python**:
   - 卸载旧版本
   - 重新下载安装
   - **确保勾选 "Add Python to PATH"**

4. **使用Anaconda** (替代方案):
   - 下载: https://www.anaconda.com/products/distribution
   - 安装后使用 `conda` 环境





