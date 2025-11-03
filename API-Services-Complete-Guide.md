# CryptoVault API 与服务对接完全指南

## 第一部分：免费AI模型API（无需信用卡）

### 1. DeepSeek API - 风控与智能分析首选

**官网**: https://www.deepseek.com/
**免费额度**: 10元人民币（~125万tokens）+ 每日10万tokens

**获取步骤**：
1. 访问 https://platform.deepseek.com/
2. 邮箱注册（支持国内邮箱）
3. 完成邮箱验证
4. 进入API Keys页面生成密钥
5. 无需信用卡，直接获得10元免费额度

**代码集成示例**：
```python
import requests
import json

def deepseek_risk_analysis(transaction_data):
    """使用DeepSeek进行风险分析"""
    
    api_key = "YOUR_DEEPSEEK_API_KEY"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "deepseek-chat",
        "messages": [
            {
                "role": "system",
                "content": "你是一个加密资产风控专家，需要分析交易风险"
            },
            {
                "role": "user",
                "content": f"请分析这笔交易的风险: {json.dumps(transaction_data)}"
            }
        ],
        "temperature": 0.7,
        "max_tokens": 500
    }
    
    response = requests.post(
        "https://api.deepseek.com/chat/completions",
        json=payload,
        headers=headers,
        timeout=30
    )
    
    if response.status_code == 200:
        result = response.json()
        return result['choices'][0]['message']['content']
    else:
        return f"错误: {response.text}"

# 使用示例
tx_data = {
    "from_address": "0x1234...",
    "to_address": "0x5678...",
    "amount": 1000,
    "token": "USDT",
    "gas_price": "high"
}

analysis = deepseek_risk_analysis(tx_data)
print(analysis)
```

**定价**（2025年）：
- 输入tokens：$0.56/百万（普通），$0.14/百万（缓存命中）
- 输出tokens：$1.68/百万
- DeepSeek R1：$15/百万输入，$60/百万输出

---

### 2. OpenAI API - 通用AI能力备选方案

**官网**: https://openai.com/
**免费试用**: 
- o3-mini 模型向所有用户免费开放
- 开启数据共享：每天 $5 免费额度

**获取步骤**：
1. 访问 https://platform.openai.com/signup
2. 使用Google/Microsoft账号或邮箱注册
3. 完成邮箱验证
4. 绑定支付方式（仅用于超额）
5. 前往API Keys生成密钥

**代码集成示例**：
```python
import openai

def openai_smart_analysis(prompt):
    """使用OpenAI进行智能分析"""
    
    openai.api_key = "YOUR_OPENAI_API_KEY"
    
    response = openai.ChatCompletion.create(
        model="gpt-4o-mini",  # 免费模型
        messages=[
            {
                "role": "system",
                "content": "你是一个加密货币交易分析师"
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.7,
        max_tokens=500
    )
    
    return response['choices'][0]['message']['content']
```

**推荐场景**: 通用文本分析、市场评论生成

---

### 3. 其他免费/低成本AI API

| API服务 | 免费额度 | 获取地址 | 特点 |
|--------|--------|--------|------|
| Claude (Anthropic) | 每月 $5 额度 | https://console.anthropic.com/ | 擅长复杂推理 |
| Groq Cloud | 无限免费（有限速） | https://groq.com/groqcloud | 超快推理速度 |
| Cerebras | 每日 1M tokens | https://inference.cerebras.ai/ | 高效且低成本 |
| GitHub Models | 限制额度 | https://github.com/models | 需GitHub账户 |
| 无问芯穹GenStudio | DeepSeek 满血免费 | https://cloud.infini-ai.com/genstudio | 国内友好 |

---

## 第二部分：DEX和交易所API

### 1. Uniswap V3/V4 API - 以太坊交易首选

**官网**: https://uniswap.org/
**API类型**: GraphQL (The Graph)
**费用**: 免费（通过The Graph）

**获取步骤**：
1. 访问 https://thegraph.com/studio/
2. 连接Wallet或使用邮箱注册
3. 创建Subgraph API Key
4. 获取Uniswap V3 subgraph地址

**主要接口**：
```python
import requests

def get_uniswap_v3_pools():
    """获取Uniswap V3池子信息"""
    
    query = """
    query {
        pools(first: 100, orderBy: volumeUSD, orderDirection: desc) {
            id
            token0 {
                id
                symbol
                name
            }
            token1 {
                id
                symbol
                name
            }
            feeTier
            liquidity
            sqrtPrice
            tick
            volumeUSD
            feesUSD
            txCount
            createdAtTimestamp
        }
    }
    """
    
    # Uniswap V3 subgraph endpoint
    endpoint = "https://api.thegraph.com/subgraphs/name/uniswap/uniswap-v3"
    
    response = requests.post(endpoint, json={"query": query})
    return response.json()

def get_swap_routes(token_in, token_out, amount_in):
    """获取最优swap路由"""
    
    query = f"""
    query {{
        swapRoutes(
            tokenIn: "{token_in}"
            tokenOut: "{token_out}"
            amount: "{amount_in}"
        ) {{
            route
            amountOut
            priceImpact
        }}
    }}
    """
    
    endpoint = "https://api.thegraph.com/subgraphs/name/uniswap/uniswap-v3"
    response = requests.post(endpoint, json={"query": query})
    return response.json()

# 使用示例
pools = get_uniswap_v3_pools()
print(f"获取到 {len(pools['data']['pools'])} 个池子")
```

**成本**: 完全免费

---

### 2. 1inch DEX聚合器API - 最优报价

**官网**: https://1inch.io/
**API类型**: REST
**费用**: 完全免费（300请求/秒限制）

**获取步骤**：
1. 无需注册！直接使用API
2. 频率限制：300请求/秒/IP

**主要接口**：
```python
import requests

class OneInchAggregator:
    """1inch DEX聚合器"""
    
    def __init__(self):
        self.base_url = "https://api.1inch.io/v5.0"
        self.chain_ids = {
            'ethereum': 1,
            'bsc': 56,
            'polygon': 137,
            'arbitrum': 42161,
            'optimism': 10,
            'base': 8453
        }
    
    def get_quote(self, chain, token_in, token_out, amount):
        """获取报价"""
        
        chain_id = self.chain_ids[chain]
        
        url = f"{self.base_url}/{chain_id}/quote"
        
        params = {
            'tokenIn': token_in,
            'tokenOut': token_out,
            'amount': amount
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            return {
                'status': 'success',
                'amount_out': data['toTokenAmount'],
                'price_impact': data.get('priceImpact', 0),
                'gas_estimate': data.get('estimateGas', 0),
                'protocols': data.get('protocols', [])
            }
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def get_swap_data(self, chain, token_in, token_out, amount, wallet):
        """获取swap交易数据"""
        
        chain_id = self.chain_ids[chain]
        
        url = f"{self.base_url}/{chain_id}/swap"
        
        params = {
            'tokenIn': token_in,
            'tokenOut': token_out,
            'amount': amount,
            'fromAddress': wallet,
            'slippage': 1  # 1% 滑点
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            return response.json()
        except Exception as e:
            return {'status': 'error', 'message': str(e)}

# 使用示例
aggregator = OneInchAggregator()

# 以太坊 USDT -> ETH
usdt = '0xdAC17F958D2ee523a2206206994597C13D831ec7'
weth = '0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2'

quote = aggregator.get_quote('ethereum', usdt, weth, '1000000000')
print(f"报价: {quote}")
```

**支持链**: Ethereum、BSC、Polygon、Arbitrum、Optimism、Base、Solana等

**成本**: 完全免费

---

### 3. Binance API - 中心化交易所

**官网**: https://www.binance.com/
**API类型**: REST + WebSocket
**费用**: 免费（有速率限制）

**获取步骤**：
1. 注册币安账户 https://www.binance.com/register
2. 进入"API管理" → 创建新API Key
3. 选择权限：现货交易读写
4. 复制API Key和Secret Key

**代码集成示例**：
```python
from binance.client import Client
from binance.exceptions import BinanceAPIException

class BinanceTrader:
    """币安交易"""
    
    def __init__(self, api_key, api_secret):
        self.client = Client(api_key, api_secret)
    
    def get_price(self, symbol):
        """获取当前价格"""
        try:
            ticker = self.client.get_symbol_ticker(symbol=symbol)
            return float(ticker['price'])
        except Exception as e:
            return None
    
    def place_market_buy(self, symbol, quantity):
        """市价买单"""
        try:
            order = self.client.order_market_buy(
                symbol=symbol,
                quantity=quantity
            )
            return {
                'status': 'success',
                'order_id': order['orderId'],
                'price': order['fills'][0]['price']
            }
        except BinanceAPIException as e:
            return {'status': 'error', 'message': str(e)}
    
    def place_limit_sell(self, symbol, quantity, price):
        """限价卖单"""
        try:
            order = self.client.order_limit_sell(
                symbol=symbol,
                quantity=quantity,
                price=price
            )
            return {'status': 'success', 'order_id': order['orderId']}
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def get_account_balance(self):
        """获取账户余额"""
        try:
            account = self.client.get_account()
            balances = {}
            
            for asset in account['balances']:
                if float(asset['free']) > 0 or float(asset['locked']) > 0:
                    balances[asset['asset']] = {
                        'free': float(asset['free']),
                        'locked': float(asset['locked'])
                    }
            
            return balances
        except Exception as e:
            return None

# 使用示例
trader = BinanceTrader(
    api_key='YOUR_BINANCE_API_KEY',
    api_secret='YOUR_BINANCE_API_SECRET'
)

# 获取BTC价格
btc_price = trader.get_price('BTCUSDT')
print(f"BTC价格: ${btc_price}")

# 获取账户余额
balance = trader.get_account_balance()
print(f"账户余额: {balance}")
```

**安装**: `pip install python-binance`

**成本**: 免费（有速率限制）

---

### 4. Solana Raydium API - Solana DEX

**官网**: https://raydium.io/
**API类型**: SDK + RPC
**费用**: 免费

**获取步骤**：
1. Raydium无需API Key
2. 使用Solana RPC端点

**RPC端点选项**：
- 官方: https://api.mainnet-beta.solana.com
- 免费快速: https://api.rpc.solflare.com
- 备选: https://rpc.helius.xyz/?api-key=free

**代码示例**：
```python
from solana.rpc.api import Client
from solana.publickey import PublicKey
import requests

class RaydiumDEX:
    """Raydium DEX交易"""
    
    def __init__(self, rpc_url="https://api.mainnet-beta.solana.com"):
        self.client = Client(rpc_url)
        self.raydium_program = PublicKey("675kPX9MHTjS2zt1qfr1NYHuzeLXfQM9H24wFSUt1xrS")
    
    def get_pool_info(self, pool_id):
        """获取池信息"""
        try:
            pool_pubkey = PublicKey(pool_id)
            account_info = self.client.get_account_info(pool_pubkey)
            
            if account_info['result']:
                return {
                    'status': 'success',
                    'data': account_info['result']['value']
                }
            return {'status': 'not_found'}
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def get_all_pools(self):
        """获取所有Raydium池"""
        # 使用Magic Eden API作为替代
        url = "https://api-v3.magiceden.dev/v2/launchpad/collections?offset=0&limit=100"
        
        try:
            response = requests.get(url, timeout=10)
            return response.json()
        except Exception as e:
            return {'status': 'error', 'message': str(e)}

# 使用示例
raydium = RaydiumDEX()

# 获取特定池信息
pool_info = raydium.get_pool_info('POOL_ADDRESS')
print(f"池信息: {pool_info}")
```

**成本**: 完全免费

---

### 5. OKX DEX API - 多链聚合

**官网**: https://www.okx.com/
**API类型**: REST
**费用**: 免费（体验版）

**获取步骤**：
1. 注册OKX账户 https://www.okx.com/
2. 创建API Key（Web3 API）
3. 获取Project Key和Secret

**主要端点**：
```python
import requests
import hmac
import hashlib
import json
from datetime import datetime

class OKXDEXAggregator:
    """OKX DEX聚合器"""
    
    def __init__(self, project_key, secret_key):
        self.project_key = project_key
        self.secret_key = secret_key
        self.base_url = "https://www.okx.com/api/v5/dex"
    
    def _generate_signature(self, timestamp, body):
        """生成签名"""
        message = timestamp + 'GET' + '/api/v5/dex/aggregator/quote' + body
        signature = hmac.new(
            self.secret_key.encode(),
            message.encode(),
            hashlib.sha256
        ).hexdigest()
        return signature
    
    def get_quote(self, chain_id, from_token, to_token, amount):
        """获取报价"""
        
        url = f"{self.base_url}/aggregator/quote"
        
        params = {
            'chainId': chain_id,  # 1=Ethereum, 56=BSC, 137=Polygon
            'fromTokenAddress': from_token,
            'toTokenAddress': to_token,
            'amount': amount
        }
        
        headers = {
            'OK-ACCESS-PROJECT': self.project_key,
            'Content-Type': 'application/json'
        }
        
        try:
            response = requests.get(url, params=params, headers=headers, timeout=10)
            return response.json()
        except Exception as e:
            return {'status': 'error', 'message': str(e)}

# 使用示例
okx = OKXDEXAggregator(
    project_key='YOUR_OKX_PROJECT_KEY',
    secret_key='YOUR_OKX_SECRET_KEY'
)

# 获取Ethereum USDT -> ETH报价
quote = okx.get_quote(
    chain_id='1',
    from_token='0xdAC17F958D2ee523a2206206994597C13D831ec7',
    to_token='0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2',
    amount='1000000000'
)
```

**成本**: 免费体验版本

---

## 第三部分：数据源与监听API

### 1. The Graph - 区块链数据索引（完全免费）

**官网**: https://thegraph.com/
**用途**: DEX数据、交易事件、资产变化监听

**免费Subgraphs**：
- Uniswap V3: `uniswap/uniswap-v3`
- Uniswap V2: `uniswap/uniswap-v2`
- SushiSwap: `sushiswap/sushiswap-subgraph`
- Aave: `aave/aave-v3`

**使用示例**：
```python
import requests

class TheGraphClient:
    """The Graph数据查询"""
    
    def __init__(self):
        self.endpoints = {
            'uniswap_v3': 'https://api.thegraph.com/subgraphs/name/uniswap/uniswap-v3',
            'uniswap_v2': 'https://api.thegraph.com/subgraphs/name/uniswap/uniswap-v2',
            'sushiswap': 'https://api.thegraph.com/subgraphs/name/sushiswap/exchange'
        }
    
    def query(self, subgraph_key, query):
        """执行GraphQL查询"""
        endpoint = self.endpoints.get(subgraph_key)
        
        try:
            response = requests.post(
                endpoint,
                json={'query': query},
                timeout=30
            )
            return response.json()
        except Exception as e:
            return {'error': str(e)}
    
    def get_recent_swaps(self, limit=10):
        """获取最近的交换"""
        query = f"""
        {{
            swaps(first: {limit}, orderBy: timestamp, orderDirection: desc) {{
                id
                transaction {{
                    id
                    blockNumber
                    timestamp
                }}
                pool {{
                    token0 {{
                        symbol
                    }}
                    token1 {{
                        symbol
                    }}
                }}
                amount0
                amount1
            }}
        }}
        """
        
        return self.query('uniswap_v3', query)
    
    def get_pool_stats(self, pool_id):
        """获取池统计"""
        query = f"""
        {{
            pool(id: "{pool_id}") {{
                id
                feeTier
                liquidity
                sqrtPrice
                tick
                volumeUSD
                feesUSD
                txCount
                token0 {{
                    symbol
                    decimals
                }}
                token1 {{
                    symbol
                    decimals
                }}
            }}
        }}
        """
        
        return self.query('uniswap_v3', query)

# 使用示例
graph = TheGraphClient()

# 获取最近交换
swaps = graph.get_recent_swaps(limit=20)
print(f"最近交换: {swaps}")
```

**成本**: 完全免费

---

### 2. CoinGecko API - 价格和市场数据

**官网**: https://www.coingecko.com/api
**费用**: 免费版本每分钟10-50次请求

**获取步骤**：
1. 无需注册即可使用免费API
2. 可选：注册账户获得更高限制

**主要接口**：
```python
import requests

class CoinGecko:
    """CoinGecko价格数据"""
    
    def __init__(self):
        self.base_url = "https://api.coingecko.com/api/v3"
    
    def get_price(self, token_ids, vs_currencies=['usd']):
        """获取价格"""
        
        url = f"{self.base_url}/simple/price"
        
        params = {
            'ids': ','.join(token_ids),
            'vs_currencies': ','.join(vs_currencies),
            'include_market_cap': 'true',
            'include_24hr_vol': 'true'
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            return response.json()
        except Exception as e:
            return {'error': str(e)}
    
    def get_market_chart(self, token_id, days=30):
        """获取K线数据"""
        
        url = f"{self.base_url}/coins/{token_id}/market_chart"
        
        params = {
            'vs_currency': 'usd',
            'days': days,
            'interval': 'daily'
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            return response.json()
        except Exception as e:
            return {'error': str(e)}
    
    def search_token(self, query):
        """搜索代币"""
        
        url = f"{self.base_url}/search"
        
        params = {'query': query}
        
        try:
            response = requests.get(url, params=params, timeout=10)
            return response.json()
        except Exception as e:
            return {'error': str(e)}

# 使用示例
coingecko = CoinGecko()

# 获取ETH价格
prices = coingecko.get_price(['ethereum', 'bitcoin'])
print(f"价格: {prices}")

# 获取30天K线
chart = coingecko.get_market_chart('ethereum', days=30)
print(f"K线数据: {chart}")
```

**安装**: `pip install pycoingecko`

**成本**: 免费（有速率限制），付费版本解锁更多功能

---

### 3. Etherscan API - 以太坊区块浏览器

**官网**: https://etherscan.io/apis
**费用**: 免费版本

**获取步骤**：
1. 访问 https://etherscan.io/apis
2. 注册或登录
3. 创建API Key
4. 获得免费额度

**代码示例**：
```python
import requests

class Etherscan:
    """Etherscan API"""
    
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://api.etherscan.io/api"
    
    def get_account_balance(self, address):
        """获取账户余额"""
        
        params = {
            'module': 'account',
            'action': 'balance',
            'address': address,
            'tag': 'latest',
            'apikey': self.api_key
        }
        
        try:
            response = requests.get(self.base_url, params=params)
            return response.json()
        except Exception as e:
            return {'error': str(e)}
    
    def get_transactions(self, address, start_block=0):
        """获取地址交易列表"""
        
        params = {
            'module': 'account',
            'action': 'txlist',
            'address': address,
            'startblock': start_block,
            'endblock': 99999999,
            'sort': 'desc',
            'apikey': self.api_key
        }
        
        try:
            response = requests.get(self.base_url, params=params)
            return response.json()
        except Exception as e:
            return {'error': str(e)}

# 使用示例
etherscan = Etherscan(api_key='YOUR_ETHERSCAN_API_KEY')

balance = etherscan.get_account_balance('0x1234567890123456789012345678901234567890')
print(f"余额: {balance}")
```

**成本**: 免费（500万请求/天限制）

---

## 第四部分：RPC节点提供商（免费额度）

### 1. Alchemy - 推荐首选

**官网**: https://www.alchemy.com/
**免费额度**: 每月380万次请求

**获取步骤**：
1. 访问 https://www.alchemy.com/
2. 注册账户
3. 创建App
4. 获取API Key

**支持链**: Ethereum、Polygon、Arbitrum、Optimism、Base、Solana

**代码集成**：
```python
from web3 import Web3

# 使用Alchemy RPC
alchemy_rpc = 'https://eth-mainnet.g.alchemy.com/v2/YOUR_ALCHEMY_KEY'
w3 = Web3(Web3.HTTPProvider(alchemy_rpc))

# 获取区块号
block_number = w3.eth.block_number
print(f"当前区块: {block_number}")
```

**成本**: 免费（380万请求/月）+ 付费升级

---

### 2. Infura - MetaMask默认提供商

**官网**: https://infura.io/
**免费额度**: 每天100000个请求

**获取步骤**：
1. 注册账户 https://infura.io/
2. 创建Project
3. 获取Project ID

**成本**: 免费 + 付费版本

---

### 3. QuickNode - 快速可靠

**官网**: https://www.quicknode.com/
**免费额度**: 每月250,000个请求

**成本**: 免费 + 按需计费

---

## 第五部分：Telegram Bot API（推送通知）

**官网**: https://core.telegram.org/bots/api
**费用**: 完全免费

**获取Bot Token**：
1. 在Telegram搜索 `@BotFather`
2. 发送命令 `/newbot`
3. 按照指示创建机器人
4. 获得Bot Token

**代码集成**：
```python
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler

# 设置日志
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text="👋 CryptoVault Bot已启动！"
    )

async def send_trade_alert(bot_token, chat_id, message):
    """发送交易提醒"""
    import requests
    
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {
        'chat_id': chat_id,
        'text': message,
        'parse_mode': 'Markdown'
    }
    
    response = requests.post(url, json=payload)
    return response.json()

if __name__ == '__main__':
    application = ApplicationBuilder().token('YOUR_BOT_TOKEN').build()
    application.add_handler(CommandHandler("start", start))
    application.run_polling()
```

**成本**: 完全免费

---

## 第六部分：快速API配置检查清单

```bash
# 必须配置的API（按优先级）

□ Alchemy RPC (Ethereum/Polygon)
  - 地址: https://www.alchemy.com/
  - 获取: API Key for eth-mainnet
  - 测试: curl https://eth-mainnet.g.alchemy.com/v2/YOUR_KEY

□ 1inch DEX聚合器
  - 地址: https://1inch.io/
  - 获取: 无需API Key！
  - 测试: curl https://api.1inch.io/v5.0/1/quote...

□ The Graph (数据索引)
  - 地址: https://thegraph.com/studio/
  - 获取: 免费Subgraph endpoints
  - 测试: GraphQL查询Uniswap数据

□ DeepSeek AI (风控分析)
  - 地址: https://platform.deepseek.com/
  - 获取: 10元免费额度 (无需信用卡)
  - 测试: Python requests调用API

□ Telegram Bot (推送通知)
  - 地址: Telegram @BotFather
  - 获取: 免费Bot Token
  - 测试: /start 命令

□ CoinGecko (价格数据)
  - 地址: https://www.coingecko.com/api
  - 获取: 无需API Key！
  - 测试: curl https://api.coingecko.com/api/v3/simple/price...

□ Etherscan (区块浏览器)
  - 地址: https://etherscan.io/apis
  - 获取: 免费API Key
  - 测试: 查询地址余额和交易
```

---

## 第七部分：环境变量配置模板

```bash
# .env.example - 复制为 .env 并填入实际值

# ========== AI模型API ==========
# DeepSeek
DEEPSEEK_API_KEY=sk-xxxxx
DEEPSEEK_API_URL=https://api.deepseek.com/v1/chat/completions

# OpenAI
OPENAI_API_KEY=sk-xxxxx
OPENAI_API_URL=https://api.openai.com/v1/chat/completions

# ========== DEX和交易所API ==========
# Binance
BINANCE_API_KEY=xxxxx
BINANCE_API_SECRET=xxxxx

# OKX
OKX_PROJECT_KEY=xxxxx
OKX_SECRET_KEY=xxxxx

# ========== RPC节点 ==========
ALCHEMY_API_KEY=xxxxx
ETHEREUM_RPC=https://eth-mainnet.g.alchemy.com/v2/YOUR_KEY
BSC_RPC=https://bsc-dataseed1.bnbchain.org:8545
POLYGON_RPC=https://polygon-rpc.com
SOLANA_RPC=https://api.mainnet-beta.solana.com

# ========== 数据源API ==========
ETHERSCAN_API_KEY=xxxxx
POLYGONSCAN_API_KEY=xxxxx
COINGECKO_API_KEY=  # 免费版无需Key

# The Graph
THEGRAPH_API_KEY=  # 免费版无需Key

# ========== Telegram通知 ==========
TELEGRAM_BOT_TOKEN=xxxxx
TELEGRAM_CHAT_ID=xxxxx

# ========== 钱包配置 ==========
WALLET_PRIVATE_KEY=xxxxx
WALLET_PASSWORD=xxxxx
MASTER_WALLET_ADDRESS=0xxxxxxx

# ========== 系统配置 ==========
LOG_LEVEL=INFO
ENVIRONMENT=production
```

---

## 第八部分：快速测试脚本

```python
# test_all_apis.py - 测试所有API连接

import requests
import json
import os
from dotenv import load_dotenv

load_dotenv()

def test_deepseek():
    """测试DeepSeek API"""
    api_key = os.getenv('DEEPSEEK_API_KEY')
    if not api_key:
        print("❌ DeepSeek: API Key未配置")
        return False
    
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json'
    }
    
    data = {
        'model': 'deepseek-chat',
        'messages': [{'role': 'user', 'content': 'Hello'}],
        'max_tokens': 50
    }
    
    try:
        response = requests.post(
            'https://api.deepseek.com/chat/completions',
            headers=headers,
            json=data,
            timeout=10
        )
        if response.status_code == 200:
            print("✅ DeepSeek API: 连接成功")
            return True
        else:
            print(f"❌ DeepSeek API: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ DeepSeek API: {str(e)}")
        return False

def test_1inch():
    """测试1inch API"""
    try:
        response = requests.get(
            'https://api.1inch.io/v5.0/1/quote',
            params={
                'tokenIn': '0xeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee',
                'tokenOut': '0xdAC17F958D2ee523a2206206994597C13D831ec7',
                'amount': '1000000000000000000'
            },
            timeout=10
        )
        
        if response.status_code == 200:
            print("✅ 1inch API: 连接成功")
            return True
        else:
            print(f"❌ 1inch API: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 1inch API: {str(e)}")
        return False

def test_coingecko():
    """测试CoinGecko API"""
    try:
        response = requests.get(
            'https://api.coingecko.com/api/v3/simple/price',
            params={
                'ids': 'ethereum',
                'vs_currencies': 'usd'
            },
            timeout=10
        )
        
        if response.status_code == 200:
            print("✅ CoinGecko API: 连接成功")
            return True
        else:
            print(f"❌ CoinGecko API: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ CoinGecko API: {str(e)}")
        return False

def test_alchemy():
    """测试Alchemy RPC"""
    api_key = os.getenv('ALCHEMY_API_KEY')
    if not api_key:
        print("❌ Alchemy: API Key未配置")
        return False
    
    try:
        response = requests.post(
            f'https://eth-mainnet.g.alchemy.com/v2/{api_key}',
            json={
                'jsonrpc': '2.0',
                'method': 'eth_blockNumber',
                'params': [],
                'id': 1
            },
            timeout=10
        )
        
        if response.status_code == 200:
            print("✅ Alchemy RPC: 连接成功")
            return True
        else:
            print(f"❌ Alchemy RPC: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Alchemy RPC: {str(e)}")
        return False

if __name__ == '__main__':
    print("🔍 开始测试所有API连接...\n")
    
    results = {
        'DeepSeek': test_deepseek(),
        '1inch': test_1inch(),
        'CoinGecko': test_coingecko(),
        'Alchemy': test_alchemy()
    }
    
    print("\n📊 测试结果:")
    print("=" * 40)
    for api_name, success in results.items():
        status = "✅" if success else "❌"
        print(f"{status} {api_name}")
    
    passed = sum(results.values())
    total = len(results)
    print(f"\n成功率: {passed}/{total}")
```

---

## 总结：最小化投资方案（月成本$0）

| 组件 | 提供商 | 费用 | 额度 |
|------|------|------|------|
| DEX聚合 | 1inch | 免费 | 无限（300req/s） |
| 价格数据 | CoinGecko | 免费 | 50req/min |
| 区块链数据 | The Graph | 免费 | 无限 |
| RPC节点 | Alchemy | 免费 | 380万req/月 |
| AI分析 | DeepSeek | $0*10元 | 10元额度 |
| 通知系统 | Telegram | 免费 | 无限 |
| 交易所 | Binance | 免费 | 1200req/min |

**总月成本：$0**（仅需10元初始充值DeepSeek）

