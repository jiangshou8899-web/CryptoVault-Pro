# 快速启动指南

## 📋 前置要求

- Python 3.11+
- pip

## 🚀 快速启动步骤

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量（可选）

创建 `.env` 文件（如果不存在）：

```env
# 应用配置
DEBUG=true
PORT=8000

# CORS配置
CORS_ORIGINS=http://localhost:3000,http://localhost:8080

# 区块链RPC（可选，有默认值）
ETHEREUM_RPC_URL=https://mainnet.infura.io/v3/YOUR_KEY
BSC_RPC_URL=https://bsc-dataseed1.binance.org

# 区块浏览器API Key（可选）
INFURA_API_KEY=your_key_here
```

### 3. 运行项目

**方式1: 使用运行脚本**
```bash
python run.py
```

**方式2: 直接运行main.py**
```bash
python main.py
```

**方式3: 使用uvicorn命令**
```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

### 4. 访问API

- **API文档（Swagger）**: http://localhost:8000/docs
- **健康检查**: http://localhost:8000/health
- **根路径**: http://localhost:8000/

## 📝 API端点示例

### 创建钱包
```bash
curl -X POST "http://localhost:8000/api/wallet/create" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "测试钱包",
    "password": "test123456",
    "chains": ["ethereum", "bsc"]
  }'
```

### 获取AI推荐
```bash
curl -X POST "http://localhost:8000/api/ai/get-recommendations" \
  -H "Content-Type: application/json" \
  -d '{
    "chain": "ethereum",
    "risk_tolerance": "medium",
    "max_recommendations": 5
  }'
```

### 获取技术分析
```bash
curl "http://localhost:8000/api/ai/technical-analysis/0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48?chain=ethereum"
```

### 生成靓号地址
```bash
curl -X POST "http://localhost:8000/api/wallet/generate-vanity-address?chain=solana&prefix=test&suffix=888"
```

### 获取准确度排行榜
```bash
curl "http://localhost:8000/api/data/leaderboard?timeframe=30d&limit=10"
```

## ⚠️ 注意事项

1. **首次运行**: 系统会自动创建必要的目录（如 `wallets/`, `logs/`）

2. **API密钥**: 
   - 如果不配置API密钥，部分功能可能使用模拟数据
   - 区块浏览器API需要密钥才能获取真实数据

3. **端口冲突**: 如果8000端口被占用，可以修改 `config.py` 或 `.env` 中的 `PORT`

4. **依赖安装**: 
   - TensorFlow较大，安装可能需要一些时间
   - 如果遇到问题，可以单独安装：`pip install tensorflow`

## 🐛 常见问题

### 问题1: 导入错误
```bash
# 确保在项目根目录运行
cd D:\paypal
python run.py
```

### 问题2: 端口被占用
```bash
# 修改端口
# 编辑 config.py 或创建 .env 文件
PORT=8001
```

### 问题3: 依赖安装失败
```bash
# 尝试升级pip
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 问题4: Solana相关错误
```bash
# Solana依赖是可选的，如果出错可以注释掉相关导入
# 或者安装: pip install solana
```

## 📚 更多信息

查看 `IMPLEMENTATION_ROADMAP.md` 了解完整功能列表
查看 `OPTIMIZATION_SUMMARY.md` 了解代码优化详情





