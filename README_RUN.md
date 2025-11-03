# 🚀 CryptoVault Pro - 运行指南

## 快速启动

### 步骤 1: 安装依赖

```bash
# 确保在项目根目录
cd D:\paypal

# 安装依赖（可能需要几分钟）
pip install -r requirements.txt
```

**注意**: 如果某些依赖安装失败（如TensorFlow），可以暂时跳过，核心功能仍可使用。

### 步骤 2: 测试导入

```bash
# 测试所有模块是否可以正常导入
python test_imports.py
```

如果看到 `✅ 所有模块导入成功！`，说明可以运行了。

### 步骤 3: 运行项目

**方法1（推荐）**:
```bash
python run.py
```

**方法2**:
```bash
python main.py
```

**方法3**:
```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

### 步骤 4: 访问API

启动成功后，你会看到：
```
🚀 CryptoVault Pro API 启动中...
📖 API文档: http://localhost:8000/docs
📊 健康检查: http://localhost:8000/health
```

在浏览器中打开：
- **Swagger API文档**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health
- **根路径**: http://localhost:8000/

## 📝 快速测试API

### 1. 健康检查
```bash
curl http://localhost:8000/health
```

### 2. 创建钱包
```bash
curl -X POST "http://localhost:8000/api/wallet/create" ^
  -H "Content-Type: application/json" ^
  -d "{\"name\":\"测试钱包\",\"password\":\"test123456\",\"chains\":[\"ethereum\"]}"
```

### 3. 获取AI推荐
```bash
curl -X POST "http://localhost:8000/api/ai/get-recommendations" ^
  -H "Content-Type: application/json" ^
  -d "{\"chain\":\"ethereum\",\"max_recommendations\":3}"
```

### 4. 技术分析
```bash
curl "http://localhost:8000/api/ai/technical-analysis/0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48?chain=ethereum"
```

### 5. 生成靓号地址
```bash
curl -X POST "http://localhost:8000/api/wallet/generate-vanity-address?chain=ethereum&prefix=dead&max_attempts=10000"
```

### 6. 查看数据透明度统计
```bash
curl "http://localhost:8000/api/data/statistics"
```

## 🎯 功能说明

### ✅ 可用功能

1. **多链冷钱包**
   - 创建/导入钱包
   - 余额查询（带区块浏览器校验）
   - 交易历史
   - 靓号地址生成

2. **AI智能推荐**
   - 技术面分析（RSI、MACD、布林带等）
   - 合约安全评分
   - 市场热度分析
   - 综合推荐评分

3. **DEX交易聚合**
   - 多DEX路由优化
   - 1inch/Paraswap API对接（需要API密钥）
   - 滑点计算
   - Gas估算

4. **新币狙击**
   - 新币事件监听
   - 蜜罐检测
   - 风险评估
   - 自动狙击

5. **数据透明度**
   - 完整数据溯源
   - 推荐准确度追踪
   - 准确度排行榜

### ⚠️ 注意事项

1. **API密钥**: 
   - 部分功能需要API密钥（如1inch、区块浏览器）
   - 不配置密钥时使用模拟数据
   - 在 `.env` 文件中配置（参见 `config.py`）

2. **数据存储**:
   - 钱包数据存储在 `wallets/` 目录
   - 日志存储在 `logs/` 目录
   - 首次运行会自动创建这些目录

3. **Python版本**:
   - 推荐 Python 3.11+
   - Python 3.9+ 也可运行

## 🐛 故障排除

### 问题1: 模块导入失败

**错误**: `ModuleNotFoundError: No module named 'xxx'`

**解决**:
```bash
# 确保在项目根目录
cd D:\paypal

# 重新安装依赖
pip install -r requirements.txt
```

### 问题2: 端口被占用

**错误**: `Address already in use`

**解决**:
- 修改 `config.py` 中的 `PORT = 8001`
- 或创建 `.env` 文件：`PORT=8001`

### 问题3: Solana相关错误

**解决**:
- Solana依赖是可选的，如果出错可以暂时不使用Solana功能
- 或者安装: `pip install solana`

### 问题4: TensorFlow安装失败

**解决**:
- TensorFlow主要用于AI模型训练
- 如果安装失败，核心功能仍可使用
- 可以稍后单独安装: `pip install tensorflow`

### 问题5: 异步函数错误

**错误**: `RuntimeError: Event loop is closed`

**解决**:
- 确保使用 `uvicorn` 运行，而不是直接运行Python文件
- 使用 `python run.py` 或 `uvicorn main:app --reload`

## 📚 更多信息

- **完整功能列表**: 查看 `IMPLEMENTATION_ROADMAP.md`
- **代码优化说明**: 查看 `OPTIMIZATION_SUMMARY.md`
- **实现状态**: 查看 `IMPLEMENTATION_STATUS.md`

## 🎉 开始使用

运行成功后，访问 http://localhost:8000/docs 查看完整的API文档并开始测试！





