# 🎯 快速运行指南

## 方式1: 使用批处理文件（Windows）

**最简单的方法** - 双击运行：
```
start.bat
```

这个脚本会自动：
1. ✅ 检查Python是否安装
2. ✅ 安装缺失的依赖
3. ✅ 测试模块导入
4. ✅ 启动服务

## 方式2: 手动运行

### 1. 打开命令行
```bash
cd D:\paypal
```

### 2. 安装依赖
```bash
pip install -r requirements.txt
```

### 3. 测试导入
```bash
python test_imports.py
```

### 4. 启动服务
```bash
python run.py
```

## 🌐 访问服务

启动成功后，在浏览器打开：

- **API文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health

## 📝 快速测试

在浏览器访问 http://localhost:8000/docs，你会看到一个交互式API文档界面，可以直接测试所有API！

### 推荐的测试顺序：

1. **健康检查** - `GET /health`
2. **创建钱包** - `POST /api/wallet/create`
3. **获取AI推荐** - `POST /api/ai/get-recommendations`
4. **技术分析** - `GET /api/ai/technical-analysis/{token_address}`
5. **生成靓号地址** - `POST /api/wallet/generate-vanity-address`

## ⚡ 常见问题

**Q: 启动失败怎么办？**
A: 查看错误信息，通常是：
- Python未安装 → 安装Python 3.11+
- 依赖缺失 → 运行 `pip install -r requirements.txt`
- 端口占用 → 修改 `config.py` 中的端口

**Q: 如何修改端口？**
A: 编辑 `config.py` 或创建 `.env` 文件设置 `PORT=8001`

**Q: 某些功能返回错误？**
A: 部分功能需要API密钥，不配置时会使用模拟数据。这是正常的，核心功能可以测试。

## 📚 下一步

- 查看 `README_RUN.md` 了解详细功能
- 查看 `IMPLEMENTATION_ROADMAP.md` 了解完整功能列表
- 在API文档中测试各个API端点

---

**开始使用**: 双击 `start.bat` 或运行 `python run.py`





