# 🔧 故障排除指南

## 问题诊断步骤

### 步骤1: 运行环境检查

```bash
# 运行简化测试（不需要安装依赖）
python simplified_test.py
```

或双击: `check_environment.bat`

### 步骤2: 检查具体错误

根据错误信息选择对应的解决方案：

---

## ❌ 错误: "Python不是内部或外部命令"

### 原因
Python未安装或未添加到PATH环境变量

### 解决方案

**方案1: 安装Python**
1. 下载: https://www.python.org/downloads/
2. 安装时**必须勾选** "Add Python to PATH"
3. 重启命令行窗口

**方案2: 使用py命令**
```bash
# 如果安装了Python但python命令不可用
py --version
py run.py
```

**方案3: 手动添加到PATH**
1. 找到Python安装路径（如: `C:\Python311\`）
2. 添加到系统环境变量PATH
3. 重启命令行

---

## ❌ 错误: "No module named 'xxx'"

### 原因
缺少必要的Python包

### 解决方案

```bash
# 安装所有依赖
pip install -r requirements.txt

# 如果pip不可用，尝试
python -m pip install -r requirements.txt

# 或使用py命令
py -m pip install -r requirements.txt
```

**如果某些包安装失败**（如TensorFlow），可以：
1. 暂时跳过，核心功能仍可使用
2. 单独安装: `pip install tensorflow`

---

## ❌ 错误: "Cannot import module"

### 原因
导入路径问题或模块缺失

### 解决方案

**检查1: 确保在项目根目录**
```bash
cd D:\paypal
python run.py
```

**检查2: 验证文件结构**
```bash
# 应该能看到这些文件
dir main.py
dir config.py
dir modules\
dir utils\
```

**检查3: 测试导入**
```bash
python test_imports.py
```

---

## ❌ 错误: "Address already in use" (端口占用)

### 原因
8000端口被其他程序占用

### 解决方案

**方案1: 修改端口**
编辑 `config.py`:
```python
PORT: int = 8001  # 改为其他端口
```

**方案2: 关闭占用端口的程序**
```bash
# Windows查看端口占用
netstat -ano | findstr :8000
# 结束进程（替换PID为实际进程ID）
taskkill /PID <进程ID> /F
```

---

## ❌ 错误: 启动后立即退出

### 原因
代码错误或依赖问题

### 解决方案

**查看详细错误信息:**
```bash
# 直接运行查看错误
python main.py

# 或使用详细模式
python -u run.py
```

**常见原因:**
1. 缺少依赖 → 安装依赖
2. 模块导入错误 → 检查test_imports.py
3. 配置文件错误 → 检查config.py

---

## ❌ 错误: "Event loop is closed"

### 原因
异步代码执行环境问题

### 解决方案

**必须使用uvicorn运行:**
```bash
# 使用run.py（推荐）
python run.py

# 或直接使用uvicorn
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

**不要直接运行:**
```bash
# ❌ 错误方式
python -c "from main import app"
```

---

## 🔍 诊断命令

### 检查Python环境
```bash
# Python版本
python --version
py --version

# pip版本
pip --version

# Python路径
where python
where py
```

### 检查项目文件
```bash
# Windows
dir /b
dir modules
dir utils

# 检查关键文件
type main.py
type config.py
```

### 测试导入
```bash
# 基础测试（不需要依赖）
python simplified_test.py

# 完整测试
python test_imports.py
```

---

## 💡 快速修复清单

1. ✅ Python已安装并添加到PATH
2. ✅ 在项目根目录运行（D:\paypal）
3. ✅ 依赖已安装（pip install -r requirements.txt）
4. ✅ 端口未被占用
5. ✅ 使用正确的启动命令（python run.py）
6. ✅ 查看错误日志了解具体问题

---

## 🆘 仍然无法解决？

如果以上方法都无法解决：

1. **提供错误信息**:
   - 完整的错误堆栈
   - 运行的命令
   - Python版本

2. **检查日志**:
   - 查看 `logs/app.log`（如果存在）
   - 查看命令行输出的完整错误

3. **尝试最小化运行**:
   ```bash
   # 只测试基础功能
   python -c "from main import app; print('OK')"
   ```

---

## 📞 需要帮助？

请提供以下信息：
- Python版本: `python --version`
- 操作系统版本
- 完整的错误信息
- 已尝试的解决方案





