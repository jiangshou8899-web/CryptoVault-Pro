# CryptoVault 快速部署与实施指南

## 第一部分：本地开发环境快速搭建（5分钟）

### 1.1 环境要求
- Python 3.8+
- Git
- 文本编辑器（VS Code推荐）
- Telegram账户

### 1.2 一键安装脚本

```bash
#!/bin/bash
# install.sh

# 克隆项目
git clone https://github.com/yourrepo/cryptovault.git
cd cryptovault

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows

# 安装依赖
pip install --upgrade pip
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env

# 编辑.env文件
echo "请编辑 .env 文件并填入API Key"
```

### 1.3 快速验证

```bash
# 测试所有API连接
python test_all_apis.py

# 启动系统
python main.py
```

---

## 第二部分：API快速配置（15分钟）

### 步骤1：获取DeepSeek API Key（最重要）

```bash
# 1. 访问 https://platform.deepseek.com/
# 2. 邮箱注册
# 3. 邮箱验证
# 4. 进入API Keys页面
# 5. 点击"创建API密钥"
# 6. 复制密钥到.env文件

# .env 中添加：
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx
```

### 步骤2：获取Alchemy RPC Key

```bash
# 1. 访问 https://www.alchemy.com/
# 2. 右上角"Sign Up"
# 3. 用邮箱或Google账号注册
# 4. 邮箱验证
# 5. Dashboard → Create App
# 6. 选择 Ethereum，Name随意
# 7. 复制API Key到.env

# .env 中添加：
ALCHEMY_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
ETHEREUM_RPC=https://eth-mainnet.g.alchemy.com/v2/${ALCHEMY_API_KEY}
```

### 步骤3：创建Telegram Bot

```bash
# 1. 打开Telegram，搜索 @BotFather
# 2. 发送命令：/newbot
# 3. 输入Bot名称（例如：CryptoVaultBot）
# 4. 输入Bot用户名（必须以_bot结尾）
# 5. 复制获得的Token到.env

# .env 中添加：
TELEGRAM_BOT_TOKEN=123456:ABCDEFGHIJKLMNOPQRSTUVWXYZabcdef

# 获取自己的Chat ID：
# 1. 与刚创建的Bot对话
# 2. 发送任意消息
# 3. 访问：https://api.telegram.org/botYOUR_BOT_TOKEN/getUpdates
# 4. 复制 message.chat.id

# .env 中添加：
TELEGRAM_CHAT_ID=123456789
```

### 步骤4：配置Binance API（可选，用于交易）

```bash
# 1. 登录 https://www.binance.com/
# 2. 用户中心 → 账户权限
# 3. API Keys → 创建API Key
# 4. 名称随意，类型选"现货交易"
# 5. 创建 → 邮箱验证 → 手机验证
# 6. 复制API Key和Secret Key

# .env 中添加：
BINANCE_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxx
BINANCE_API_SECRET=yyyyyyyyyyyyyyyyyyyyyyyyyyyyy
```

### 步骤5：获取Etherscan API Key（可选，用于查询）

```bash
# 1. 访问 https://etherscan.io/
# 2. 右上角Sign In → Create an Account
# 3. 邮箱注册验证
# 4. 登录后，点击用户名 → API Keys
# 5. Add New Key → 名称随意
# 6. 复制API Key

# .env 中添加：
ETHERSCAN_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### 配置后的.env示例

```bash
# ===== AI Models =====
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxx
OPENAI_API_KEY=  # 可选

# ===== RPC Nodes =====
ALCHEMY_API_KEY=xxxxxxxxxxxxxxxxxxxxx
ETHEREUM_RPC=https://eth-mainnet.g.alchemy.com/v2/xxxxxxxxxxxxxxxxxxxxx
BSC_RPC=https://bsc-dataseed1.bnbchain.org:8545
POLYGON_RPC=https://polygon-rpc.com
SOLANA_RPC=https://api.mainnet-beta.solana.com

# ===== DEX APIs =====
# 1inch: 无需API Key (完全免费)
# Uniswap V3: 通过 The Graph (完全免费)
# Raydium: 无需API Key (完全免费)

# ===== Trading APIs =====
BINANCE_API_KEY=xxxxxxxxxxxxxxxxxxxxx
BINANCE_API_SECRET=yyyyyyyyyyyyyyyyyyyyy

# ===== Block Explorer APIs =====
ETHERSCAN_API_KEY=xxxxxxxxxxxxxxxxxxxxx

# ===== Telegram Bot =====
TELEGRAM_BOT_TOKEN=123456:ABCDEFGHIJKLMNOPQRSTUVWXYZabcdef
TELEGRAM_CHAT_ID=123456789

# ===== Wallet Config =====
WALLET_PRIVATE_KEY=0x... # 仅用于测试！生产环境应使用钱包管理器
WALLET_PASSWORD=your_secure_password
```

---

## 第三部分：核心功能快速实现

### 3.1 最小化MVP：价格监听 + Telegram通知

```python
# minimal_bot.py
import asyncio
import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler
import logging

logging.basicConfig(level=logging.INFO)

class MinimalCryptoBot:
    def __init__(self, bot_token):
        self.application = ApplicationBuilder().token(bot_token).build()
        self.setup_handlers()
        
        # 要监听的币种
        self.tokens = {
            'ethereum': {'symbol': 'ETH', 'threshold': 0.05},  # 5%波动
            'bitcoin': {'symbol': 'BTC', 'threshold': 0.03},   # 3%波动
        }
        
        # 上次价格
        self.last_prices = {}
    
    def setup_handlers(self):
        self.application.add_handler(CommandHandler("start", self.start))
        self.application.add_handler(CommandHandler("price", self.get_price))
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text="✅ CryptoVault Bot已启动！\n\n命令:\n/price - 查看价格\n/start - 开始"
        )
    
    async def get_price(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """获取当前价格"""
        prices = self.get_coingecko_prices()
        
        message = "📊 当前价格:\n\n"
        for token_id, data in prices.items():
            symbol = self.tokens[token_id]['symbol']
            price = data['usd']
            message += f"{symbol}: ${price:,.2f}\n"
        
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=message
        )
    
    def get_coingecko_prices(self):
        """从CoinGecko获取价格"""
        url = "https://api.coingecko.com/api/v3/simple/price"
        
        params = {
            'ids': ','.join(self.tokens.keys()),
            'vs_currencies': 'usd',
            'include_24hr_change': 'true'
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            return response.json()
        except:
            return {}
    
    async def monitor_prices(self):
        """持续监听价格"""
        while True:
            try:
                prices = self.get_coingecko_prices()
                
                for token_id, data in prices.items():
                    current_price = data['usd']
                    last_price = self.last_prices.get(token_id, current_price)
                    
                    # 计算波动百分比
                    change_pct = abs(current_price - last_price) / last_price
                    threshold = self.tokens[token_id]['threshold']
                    
                    # 如果超过阈值，发送通知
                    if change_pct > threshold:
                        symbol = self.tokens[token_id]['symbol']
                        direction = "📈" if current_price > last_price else "📉"
                        message = f"{direction} {symbol} 价格变动!\n"\
                                f"旧价格: ${last_price:,.2f}\n"\
                                f"新价格: ${current_price:,.2f}\n"\
                                f"变化: {change_pct*100:.2f}%"
                        
                        # 这里可以发送Telegram通知
                        print(message)
                    
                    self.last_prices[token_id] = current_price
                
                # 每60秒检查一次
                await asyncio.sleep(60)
            
            except Exception as e:
                print(f"错误: {e}")
                await asyncio.sleep(60)
    
    async def run(self):
        """运行Bot"""
        # 启动价格监听任务
        monitor_task = asyncio.create_task(self.monitor_prices())
        
        # 启动Bot
        async with self.application:
            await self.application.start()
            await self.application.updater.start_polling()
            
            # 保持运行
            await asyncio.sleep(float('inf'))

if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    bot = MinimalCryptoBot(bot_token)
    
    asyncio.run(bot.run())
```

**运行**:
```bash
python minimal_bot.py
```

---

### 3.2 DEX自动交易模块（简化版）

```python
# simple_trading.py
import requests
from web3 import Web3
import json

class SimpleTrader:
    """简化交易模块"""
    
    def __init__(self, private_key):
        self.private_key = private_key
        self.account = Web3.eth.account.from_key(private_key)
        self.w3 = Web3(Web3.HTTPProvider('https://eth-mainnet.g.alchemy.com/v2/YOUR_KEY'))
    
    def get_best_price(self, token_in, token_out, amount):
        """获取最优价格（使用1inch）"""
        
        url = "https://api.1inch.io/v5.0/1/quote"
        
        params = {
            'tokenIn': token_in,
            'tokenOut': token_out,
            'amount': amount,
            'complexity': 'simple'
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if 'toTokenAmount' in data:
                return {
                    'success': True,
                    'output': data['toTokenAmount'],
                    'gas_estimate': data.get('estimateGas', 0),
                    'protocols': data.get('protocols', [])
                }
            else:
                return {'success': False, 'error': data.get('description')}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def execute_swap(self, token_in, token_out, amount, slippage=1):
        """执行交换"""
        
        # 获取报价
        quote = self.get_best_price(token_in, token_out, amount)
        if not quote['success']:
            return {'success': False, 'error': quote['error']}
        
        # 获取交易数据
        url = "https://api.1inch.io/v5.0/1/swap"
        
        params = {
            'tokenIn': token_in,
            'tokenOut': token_out,
            'amount': amount,
            'fromAddress': self.account.address,
            'slippage': slippage,
            'disableEstimate': True
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            swap_data = response.json()
            
            # 构造交易
            tx = {
                'to': Web3.to_checksum_address(swap_data['to']),
                'from': self.account.address,
                'data': swap_data['data'],
                'value': int(swap_data.get('value', 0)),
                'gas': int(swap_data['gas']),
                'gasPrice': int(swap_data['gasPrice']),
                'nonce': self.w3.eth.get_transaction_count(self.account.address),
                'chainId': 1
            }
            
            # 签名
            signed_tx = self.w3.eth.account.sign_transaction(tx, self.private_key)
            
            # 发送
            tx_hash = self.w3.eth.send_raw_transaction(signed_tx.rawTransaction)
            
            return {
                'success': True,
                'tx_hash': tx_hash.hex(),
                'output': quote['output']
            }
        
        except Exception as e:
            return {'success': False, 'error': str(e)}

# 使用示例
if __name__ == "__main__":
    trader = SimpleTrader(private_key='YOUR_PRIVATE_KEY')
    
    # USDT -> ETH
    usdt = '0xdAC17F958D2ee523a2206206994597C13D831ec7'
    weth = '0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2'
    
    # 获取报价
    quote = trader.get_best_price(usdt, weth, '1000000000')  # 1000 USDT
    print(f"报价: {json.dumps(quote, indent=2)}")
    
    # 执行交易（需要真实私钥，谨慎！）
    # result = trader.execute_swap(usdt, weth, '1000000000')
    # print(f"交易结果: {json.dumps(result, indent=2)}")
```

---

## 第四部分：生产环境部署

### 4.1 Docker部署

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制代码
COPY . .

# 暴露端口（如果有API服务）
EXPOSE 8000

# 运行
CMD ["python", "main.py"]
```

```bash
# 构建镜像
docker build -t cryptovault:latest .

# 运行容器
docker run -d \
    --name cryptovault \
    --env-file .env \
    -v $(pwd)/logs:/app/logs \
    cryptovault:latest
```

### 4.2 云部署选项

#### 选项1：Railway.app（最简单）

```bash
# 1. 访问 https://railway.app/
# 2. 用GitHub账号登录
# 3. New Project → Deploy from GitHub Repo
# 4. 连接你的GitHub仓库
# 5. 在Environment中配置.env变量
# 6. 自动部署完成！
```

#### 选项2：Render.com（免费额度）

```bash
# 1. 访问 https://render.com/
# 2. Sign up
# 3. New + → Web Service
# 4. 连接GitHub仓库
# 5. 配置：
#    - Runtime: Python 3.11
#    - Build: pip install -r requirements.txt
#    - Start: python main.py
# 6. 添加Environment Variables
# 7. 部署
```

#### 选项3：Heroku替代 - Fly.io

```bash
# 1. 安装 fly cli：curl https://fly.io/install.sh | sh
# 2. 登录：fly auth login
# 3. 初始化项目：fly launch
# 4. 配置 fly.toml
# 5. 部署：fly deploy
```

### 4.3 监控与日志

```python
# monitoring.py
import logging
import os
from datetime import datetime

class MonitoringSetup:
    @staticmethod
    def setup_logging():
        """设置日志"""
        log_dir = 'logs'
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # 日志格式
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # 文件处理器
        file_handler = logging.FileHandler(
            f'{log_dir}/cryptovault_{datetime.now().strftime("%Y%m%d")}.log'
        )
        file_handler.setFormatter(formatter)
        
        # 控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        
        # 获取根日志记录器
        logger = logging.getLogger()
        logger.setLevel(logging.INFO)
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        
        return logger
    
    @staticmethod
    def setup_alerts(telegram_token, chat_id):
        """设置告警"""
        def send_alert(message):
            import requests
            url = f"https://api.telegram.org/bot{telegram_token}/sendMessage"
            data = {
                'chat_id': chat_id,
                'text': f"🚨 告警：{message}",
                'parse_mode': 'Markdown'
            }
            requests.post(url, json=data)
        
        return send_alert
```

---

## 第五部分：常见问题与解决方案

### Q1: 私钥怎么安全存储？

**不推荐方案**: 
- ❌ 硬编码在代码中
- ❌ 存储在.env文件（容易被上传到GitHub）

**推荐方案**:
```python
# 方案1：使用环境变量 + Docker Secrets
# 方案2：使用AWS Secrets Manager
# 方案3：使用HashiCorp Vault
# 方案4：使用钱包连接库（WalletConnect、MetaMask）

# 临时方案（开发环境）：
from cryptography.fernet import Fernet
import os

class SecureKeyManager:
    def __init__(self):
        # 生成密钥：python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key())"
        self.cipher_key = os.getenv('CIPHER_KEY')
        self.cipher = Fernet(self.cipher_key)
    
    def encrypt_key(self, private_key):
        return self.cipher.encrypt(private_key.encode()).decode()
    
    def decrypt_key(self):
        encrypted = os.getenv('ENCRYPTED_PRIVATE_KEY')
        return self.cipher.decrypt(encrypted.encode()).decode()
```

### Q2: API速率限制怎么处理？

```python
import time
from functools import wraps

def rate_limit(calls_per_second=1):
    """速率限制装饰器"""
    min_interval = 1.0 / calls_per_second
    last_called = [0]
    
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            elapsed = time.time() - last_called[0]
            if elapsed < min_interval:
                time.sleep(min_interval - elapsed)
            
            result = func(*args, **kwargs)
            last_called[0] = time.time()
            return result
        
        return wrapper
    return decorator

# 使用
@rate_limit(calls_per_second=10)
def api_call():
    # 最多每秒10次调用
    pass
```

### Q3: 网络错误怎么自动重试？

```python
import requests
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry

def get_session_with_retries():
    """创建带重试的session"""
    session = requests.Session()
    
    # 定义重试策略
    retry_strategy = Retry(
        total=3,  # 最多重试3次
        backoff_factor=1,  # 等待时间：1s, 2s, 4s
        status_forcelist=[429, 500, 502, 503, 504]
    )
    
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    
    return session

# 使用
session = get_session_with_retries()
response = session.get(url)
```

---

## 第六部分：完整启动清单

```bash
# ✅ 完整部署清单

□ 环境准备
  □ Python 3.8+ 安装
  □ Git 安装
  □ 虚拟环境创建：python -m venv venv
  □ 依赖安装：pip install -r requirements.txt

□ API配置
  □ DeepSeek API Key 获取和配置
  □ Alchemy RPC Key 获取和配置
  □ Telegram Bot Token 获取和配置
  □ Binance API Key 配置（可选）
  □ Etherscan API Key 配置（可选）

□ 测试
  □ 运行 test_all_apis.py 验证所有API
  □ 测试Telegram通知
  □ 测试价格获取
  □ 测试交易路由（1inch）

□ 本地运行
  □ 启动主程序：python main.py
  □ 查看日志：tail -f logs/cryptovault_*.log
  □ 与Bot交互测试

□ 部署
  □ 代码提交到GitHub
  □ 配置.gitignore（排除.env）
  □ 选择部署平台（Railway/Render/Fly.io）
  □ 配置环境变量
  □ 部署应用
  □ 验证服务运行

□ 监控
  □ 查看日志
  □ 监控告警
  □ 定期检查账户余额
  □ 更新API密钥
```

---

## 总结

| 步骤 | 所需时间 | 成本 |
|------|--------|------|
| 环境安装 | 5分钟 | $0 |
| API配置 | 15分钟 | $0 |
| 本地测试 | 10分钟 | $0 |
| 云部署 | 10分钟 | $0 (免费额度) |
| **总计** | **40分钟** | **$0** |

现在您已经拥有完整的CryptoVault系统，可以立即开始部署！

