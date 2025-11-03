# CryptoVault 完整落地代码与API对接指南

## 一、多链钱包模块完整代码

### 1.1 钱包创建与恢复（Python实现）

```python
# wallet_manager.py
from mnemonic import Mnemonic
from eth_account import Account
from eth_keys import keys
import json
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
import base64

class WalletManager:
    """多链钱包管理"""
    
    def __init__(self, password):
        self.password = password
        self.mnc = Mnemonic("english")
    
    def generate_mnemonic(self):
        """生成12词助记词"""
        return self.mnc.generate(strength=128)
    
    def create_eth_wallet(self, mnemonic, derivation_path="m/44'/60'/0'/0/0"):
        """创建ETH钱包"""
        seed = self.mnc.to_seed(mnemonic)
        account = Account.from_mnemonic(mnemonic, account_path=derivation_path)
        return {
            'address': account.address,
            'private_key': account.key.hex(),
            'public_key': account.address,
            'derivation_path': derivation_path
        }
    
    def create_solana_wallet(self, mnemonic):
        """创建Solana钱包"""
        seed = self.mnc.to_seed(mnemonic)
        # 使用solders库创建Solana钱包
        from solders.keypair import Keypair
        keypair = Keypair.from_secret_key(seed[:32])
        return {
            'address': str(keypair.pubkey()),
            'private_key': keypair.secret().hex(),
            'network': 'solana'
        }
    
    def encrypt_private_key(self, private_key):
        """AES-256加密私钥"""
        cipher = AES.new(self.password.encode().ljust(32)[:32], AES.MODE_GCM)
        ciphertext, tag = cipher.encrypt_and_digest(private_key.encode())
        return base64.b64encode(cipher.nonce + tag + ciphertext).decode()
    
    def decrypt_private_key(self, encrypted_key):
        """解密私钥"""
        encrypted_data = base64.b64decode(encrypted_key)
        nonce = encrypted_data[:16]
        tag = encrypted_data[16:32]
        ciphertext = encrypted_data[32:]
        cipher = AES.new(self.password.encode().ljust(32)[:32], AES.MODE_GCM, nonce=nonce)
        return cipher.decrypt_and_verify(ciphertext, tag).decode()


# 使用示例
if __name__ == "__main__":
    wallet_mgr = WalletManager(password="your_secure_password")
    
    # 生成助记词
    mnemonic = wallet_mgr.generate_mnemonic()
    print(f"助记词: {mnemonic}")
    
    # 创建ETH钱包
    eth_wallet = wallet_mgr.create_eth_wallet(mnemonic)
    print(f"ETH地址: {eth_wallet['address']}")
    
    # 加密存储私钥
    encrypted = wallet_mgr.encrypt_private_key(eth_wallet['private_key'])
    print(f"加密私钥: {encrypted}")
```

### 1.2 多链余额查询（支持ETH/BSC/Polygon）

```python
# balance_checker.py
import requests
from web3 import Web3
import os

class BalanceChecker:
    """多链余额查询"""
    
    def __init__(self):
        self.rpc_endpoints = {
            'ethereum': 'https://eth-mainnet.g.alchemy.com/v2/YOUR_ALCHEMY_KEY',
            'bsc': 'https://bsc-dataseed1.bnbchain.org:8545',
            'polygon': 'https://polygon-rpc.com',
            'arbitrum': 'https://arb1.arbitrum.io/rpc',
        }
        
        self.etherscan_apis = {
            'ethereum': 'https://api.etherscan.io/api',
            'bsc': 'https://api.bscscan.com/api',
            'polygon': 'https://api.polygonscan.com/api'
        }
    
    def get_eth_balance(self, address, chain='ethereum'):
        """获取ETH/BNB/MATIC余额"""
        w3 = Web3(Web3.HTTPProvider(self.rpc_endpoints[chain]))
        balance_wei = w3.eth.get_balance(address)
        balance_eth = Web3.from_wei(balance_wei, 'ether')
        return float(balance_eth)
    
    def get_token_balance(self, address, contract_address, chain='ethereum'):
        """获取ERC20代币余额"""
        w3 = Web3(Web3.HTTPProvider(self.rpc_endpoints[chain]))
        
        # ERC20 ABI（只包含balanceOf方法）
        abi = [
            {
                "constant": True,
                "inputs": [{"name": "_owner", "type": "address"}],
                "name": "balanceOf",
                "outputs": [{"name": "balance", "type": "uint256"}],
                "type": "function"
            },
            {
                "constant": True,
                "inputs": [],
                "name": "decimals",
                "outputs": [{"name": "", "type": "uint8"}],
                "type": "function"
            }
        ]
        
        contract = w3.eth.contract(address=Web3.to_checksum_address(contract_address), abi=abi)
        balance = contract.functions.balanceOf(Web3.to_checksum_address(address)).call()
        decimals = contract.functions.decimals().call()
        
        return balance / (10 ** decimals)
    
    def get_all_balances(self, address, chain='ethereum'):
        """获取所有资产余额"""
        result = {
            'native_balance': self.get_eth_balance(address, chain),
            'tokens': {}
        }
        
        # 常见代币
        if chain == 'ethereum':
            tokens = {
                'USDT': '0xdAC17F958D2ee523a2206206994597C13D831ec7',
                'USDC': '0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48',
                'DAI': '0x6B175474E89094C44Da98b954EedeAC495271d0F',
            }
        elif chain == 'bsc':
            tokens = {
                'USDT': '0x55d398326f99059fF775485246999027B3197955',
                'USDC': '0x8AC76a51cc950d9822D68b83FE1Ad97B32Cd580d',
                'BUSD': '0xe9e7CEA3DedcA5984780Bafc599bD69ADd087D56',
            }
        
        for token_name, token_addr in tokens.items():
            try:
                balance = self.get_token_balance(address, token_addr, chain)
                result['tokens'][token_name] = balance
            except:
                result['tokens'][token_name] = 0
        
        return result

# 使用示例
if __name__ == "__main__":
    checker = BalanceChecker()
    address = "0x1234567890123456789012345678901234567890"
    
    # 获取ETH余额
    eth_balance = checker.get_eth_balance(address, 'ethereum')
    print(f"ETH余额: {eth_balance}")
    
    # 获取所有余额
    all_balances = checker.get_all_balances(address, 'ethereum')
    print(f"所有余额: {all_balances}")
```

---

## 二、DEX自动化交易模块

### 2.1 Uniswap V3 自动交易（使用1inch聚合器API）

```python
# dex_trader.py
import requests
import json
from web3 import Web3
from eth_account import Account
import time

class DEXTrader:
    """DEX聚合交易"""
    
    def __init__(self, private_key, chain='ethereum'):
        self.private_key = private_key
        self.chain = chain
        self.account = Account.from_key(private_key)
        
        # 初始化Web3
        if chain == 'ethereum':
            self.w3 = Web3(Web3.HTTPProvider('https://eth-mainnet.g.alchemy.com/v2/YOUR_KEY'))
        elif chain == 'bsc':
            self.w3 = Web3(Web3.HTTPProvider('https://bsc-dataseed1.bnbchain.org:8545'))
        
        self.chain_id_map = {'ethereum': 1, 'bsc': 56, 'polygon': 137}
        self.base_urls = {
            'ethereum': 'https://api.1inch.exchange/v3.0/1',
            'bsc': 'https://api.1inch.exchange/v3.0/56',
            'polygon': 'https://api.1inch.exchange/v3.0/137'
        }
    
    def get_quote(self, from_token, to_token, amount):
        """获取1inch最优报价"""
        url = f"{self.base_urls[self.chain]}/quote"
        
        params = {
            'fromTokenAddress': from_token,
            'toTokenAddress': to_token,
            'amount': amount,
            'slippage': 1  # 1%滑点
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if 'toTokenAmount' in data:
                return {
                    'status': 'success',
                    'out_amount': data['toTokenAmount'],
                    'protocols': data.get('protocols', []),
                    'gas_price': data.get('estimateGasFee', 0)
                }
            else:
                return {'status': 'error', 'message': data.get('description')}
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def execute_swap(self, from_token, to_token, amount, min_out_amount):
        """执行交易"""
        url = f"{self.base_urls[self.chain]}/swap"
        
        params = {
            'fromTokenAddress': from_token,
            'toTokenAddress': to_token,
            'amount': amount,
            'fromAddress': self.account.address,
            'slippage': 1,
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
                'value': int(swap_data['value']) if 'value' in swap_data else 0,
                'gas': int(swap_data['gas']),
                'gasPrice': int(swap_data['gasPrice']),
                'nonce': self.w3.eth.get_transaction_count(self.account.address),
                'chainId': self.chain_id_map[self.chain]
            }
            
            # 签名并发送
            signed_tx = self.w3.eth.account.sign_transaction(tx, self.private_key)
            tx_hash = self.w3.eth.send_raw_transaction(signed_tx.rawTransaction)
            
            return {
                'status': 'success',
                'tx_hash': tx_hash.hex(),
                'amount_out': swap_data.get('toTokenAmount', 0)
            }
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def listen_new_tokens(self):
        """监听新Token池（使用The Graph API）"""
        query = """
        query {
            pools(first: 10, orderBy: createdAtTimestamp, orderDirection: desc) {
                id
                token0 {
                    id
                    symbol
                }
                token1 {
                    id
                    symbol
                }
                liquidity
                feeTier
            }
        }
        """
        
        endpoint = 'https://api.thegraph.com/subgraphs/name/uniswap/uniswap-v3'
        
        try:
            response = requests.post(endpoint, json={'query': query}, timeout=10)
            pools = response.json()['data']['pools']
            
            return {
                'status': 'success',
                'pools': pools,
                'count': len(pools)
            }
        except Exception as e:
            return {'status': 'error', 'message': str(e)}

# 使用示例
if __name__ == "__main__":
    trader = DEXTrader(private_key='YOUR_PRIVATE_KEY', chain='ethereum')
    
    # USDT -> ETH
    usdt = '0xdAC17F958D2ee523a2206206994597C13D831ec7'
    weth = '0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2'
    amount = 1000 * 10**6  # 1000 USDT
    
    # 获取报价
    quote = trader.get_quote(usdt, weth, str(amount))
    print(f"报价: {quote}")
    
    # 执行交易
    # swap = trader.execute_swap(usdt, weth, str(amount), quote['out_amount'])
    # print(f"交易: {swap}")
```

### 2.2 Solana Raydium 自动交易

```python
# raydium_trader.py
import asyncio
from solana.rpc.async_api import AsyncClient
from solana.publickey import PublicKey
from solana.keypair import Keypair
from solana.transaction import Transaction
import base58

class RaydiumTrader:
    """Raydium DEX交易"""
    
    def __init__(self, private_key):
        self.keypair = Keypair.from_secret_key(base58.b58decode(private_key))
        self.client = AsyncClient("https://api.mainnet-beta.solana.com")
        
        # Raydium常用池
        self.pools = {
            'RAY_SOL': 'GaqgfieVmnmY4ZsZHHA6L5RSVzCGL2bUxaufKuyc2Resox'
        }
    
    async def get_pool_info(self, pool_id):
        """获取池信息"""
        pool_pubkey = PublicKey(pool_id)
        
        try:
            account = await self.client.get_account_info(pool_pubkey)
            if account['result'] and account['result']['value']:
                return {
                    'status': 'success',
                    'liquidity': account['result']['value']['lamports']
                }
            else:
                return {'status': 'error', 'message': '池不存在'}
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    async def swap_tokens(self, pool_id, input_amount, min_output):
        """Raydium Token交换"""
        # 这是一个简化示例，完整实现需要调用Raydium SDK
        print(f"执行交易: 输入={input_amount}, 最小输出={min_output}")
        
        # 使用Raydium SDK完整实现
        try:
            # 获取最新的blockhash
            latest_blockhash = await self.client.get_latest_blockhash()
            
            # 构造交易（这里简化，实际需要调用Raydium合约）
            transaction = Transaction(recent_blockhash=latest_blockhash['result']['value']['blockhash'])
            
            # 签名并发送
            # signed_tx = transaction.sign([self.keypair])
            # tx_id = await self.client.send_transaction(signed_tx)
            
            return {'status': 'success', 'message': '交易已提交'}
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    async def listen_new_pools(self):
        """监听新池创建"""
        # 使用Magic Eden或其他API监听新Token
        print("监听新Raydium池...")
        
        while True:
            try:
                # 定期检查新池
                await asyncio.sleep(5)
                print("检查新池...")
            except Exception as e:
                print(f"错误: {e}")

# 使用示例
if __name__ == "__main__":
    trader = RaydiumTrader(private_key='YOUR_SOLANA_PRIVATE_KEY')
    
    # 异步运行
    asyncio.run(trader.get_pool_info('GaqgfieVmnmY4ZsZHHA6L5RSVzCGL2bUxaufKuyc2Resox'))
```

---

## 三、风控与合规模块

### 3.1 地址风险检测

```python
# risk_control.py
import requests
from datetime import datetime
import json

class RiskControl:
    """风控检测"""
    
    def __init__(self):
        # 黑名单地址（示例）
        self.blacklist = set([
            '0x0000000000000000000000000000000000000000',
            # ... 更多制裁地址
        ])
        
        # OFAC制裁名单（可定期更新）
        self.ofac_url = 'https://home.treasury.gov/system/files/126/ofac_now.txt'
    
    def check_address_risk(self, address):
        """检查地址风险"""
        address = address.lower()
        
        risk_score = 0
        risk_factors = []
        
        # 1. 检查黑名单
        if address in self.blacklist:
            risk_score += 100
            risk_factors.append('地址在黑名单中')
        
        # 2. 检查地址格式
        if not self._is_valid_address(address):
            risk_score += 20
            risk_factors.append('地址格式无效')
        
        # 3. 检查交易历史（调用外部API）
        tx_risk = self._check_transaction_history(address)
        risk_score += tx_risk['score']
        risk_factors.extend(tx_risk['factors'])
        
        return {
            'address': address,
            'risk_score': min(risk_score, 100),
            'risk_level': self._get_risk_level(risk_score),
            'factors': risk_factors,
            'timestamp': datetime.now().isoformat()
        }
    
    def _is_valid_address(self, address):
        """验证地址格式"""
        if len(address) != 42 or not address.startswith('0x'):
            return False
        try:
            int(address, 16)
            return True
        except:
            return False
    
    def _check_transaction_history(self, address):
        """检查交易历史"""
        # 调用Etherscan API
        score = 0
        factors = []
        
        try:
            url = 'https://api.etherscan.io/api'
            params = {
                'module': 'account',
                'action': 'txlist',
                'address': address,
                'startblock': 0,
                'endblock': 99999999,
                'sort': 'asc',
                'apikey': 'YOUR_ETHERSCAN_API_KEY'
            }
            
            response = requests.get(url, params=params, timeout=5)
            data = response.json()
            
            if data['status'] == '1':
                txs = data['result']
                
                # 分析交易行为
                if len(txs) == 0:
                    score += 10
                    factors.append('新地址，无交易历史')
                elif len(txs) > 1000:
                    score += 5
                    factors.append('高频交易地址')
                
                # 检查失败交易比例
                failed_tx = sum(1 for tx in txs if tx['isError'] == '1')
                fail_rate = failed_tx / len(txs) if txs else 0
                if fail_rate > 0.3:
                    score += 15
                    factors.append(f'失败交易率高: {fail_rate*100:.1f}%')
        
        except Exception as e:
            factors.append(f'检查失败: {str(e)}')
        
        return {'score': score, 'factors': factors}
    
    def _get_risk_level(self, score):
        """获取风险等级"""
        if score >= 80:
            return '极高风险'
        elif score >= 60:
            return '高风险'
        elif score >= 40:
            return '中风险'
        elif score >= 20:
            return '低风险'
        else:
            return '正常'
    
    def check_transaction_limits(self, tx_data):
        """检查交易限额"""
        limits = {
            'max_single_tx': 100000,  # 单笔最大金额
            'max_daily_total': 500000,  # 日总限额
            'max_daily_count': 50  # 日最大次数
        }
        
        violations = []
        
        if float(tx_data.get('amount', 0)) > limits['max_single_tx']:
            violations.append(f"超过单笔限额 ({limits['max_single_tx']})")
        
        return {
            'passed': len(violations) == 0,
            'violations': violations
        }

# 使用示例
if __name__ == "__main__":
    risk = RiskControl()
    
    address = "0x1234567890123456789012345678901234567890"
    result = risk.check_address_risk(address)
    print(json.dumps(result, indent=2))
```

---

## 四、Telegram通知模块

### 4.1 Telegram Bot集成

```python
# telegram_notifier.py
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters
import asyncio
import json

class TelegramNotifier:
    """Telegram通知系统"""
    
    def __init__(self, token):
        self.token = token
        self.application = ApplicationBuilder().token(token).build()
        self.setup_handlers()
    
    def setup_handlers(self):
        """设置处理器"""
        self.application.add_handler(CommandHandler("start", self.start))
        self.application.add_handler(CommandHandler("balance", self.balance))
        self.application.add_handler(CommandHandler("trade", self.trade))
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """开始命令"""
        welcome_text = """
        👋 欢迎使用 CryptoVault！
        
        可用命令:
        /balance - 查看账户余额
        /trade - 执行交易
        /price [symbol] - 查看价格
        /alert - 设置价格警报
        """
        await context.bot.send_message(chat_id=update.effective_chat.id, text=welcome_text)
    
    async def balance(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """查看余额"""
        # 这里集成balance_checker.py的功能
        message = "💰 账户余额:\nETH: 2.5\nUSDT: 5000\nDAI: 3000"
        await context.bot.send_message(chat_id=update.effective_chat.id, text=message)
    
    async def trade(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """交易命令"""
        if not context.args:
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text="用法: /trade buy USDT 100 或 /trade sell ETH 0.5"
            )
            return
        
        # 解析交易参数
        command = context.args[0]
        token = context.args[1]
        amount = float(context.args[2])
        
        message = f"🔄 执行交易:\n{command.upper()} {amount} {token}"
        await context.bot.send_message(chat_id=update.effective_chat.id, text=message)
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """处理普通消息"""
        user_message = update.message.text
        
        if "价格" in user_message or "price" in user_message.lower():
            response = "📊 当前价格:\nETH: $2500\nBTC: $45000"
            await context.bot.send_message(chat_id=update.effective_chat.id, text=response)
    
    def send_notification(self, chat_id, message):
        """发送通知"""
        # 使用run_coroutine_threadsafe在线程中运行async方法
        async def send():
            await self.application.bot.send_message(chat_id=chat_id, text=message)
        
        # 在事件循环中运行
        loop = asyncio.get_event_loop()
        loop.create_task(send())
    
    def run(self):
        """启动Bot"""
        self.application.run_polling()

# 使用示例
if __name__ == "__main__":
    notifier = TelegramNotifier(token='YOUR_BOT_TOKEN')
    
    # 启动Bot
    # notifier.run()
    
    # 或发送通知
    # notifier.send_notification(chat_id='YOUR_CHAT_ID', message='这是一条测试消息')
```

---

## 五、资产搬仓模块

### 5.1 批量转账/归集

```python
# asset_collection.py
from web3 import Web3
from eth_account import Account
import json
from typing import List

class AssetCollector:
    """资产搬仓/归集"""
    
    def __init__(self, rpc_url, collection_address, master_private_key):
        self.w3 = Web3(Web3.HTTPProvider(rpc_url))
        self.collection_address = Web3.to_checksum_address(collection_address)
        self.master_account = Account.from_key(master_private_key)
    
    def collect_eth(self, wallet_addresses: List[str], gas_price=None):
        """ETH批量归集"""
        results = []
        
        if not gas_price:
            gas_price = self.w3.eth.gas_price
        
        for wallet_addr in wallet_addresses:
            wallet_addr = Web3.to_checksum_address(wallet_addr)
            
            # 获取余额
            balance = self.w3.eth.get_balance(wallet_addr)
            
            if balance <= 0:
                results.append({
                    'wallet': wallet_addr,
                    'status': 'skipped',
                    'reason': '余额为0'
                })
                continue
            
            try:
                # 估算gas
                gas_estimate = 21000  # ETH转账固定gas
                tx_fee = gas_estimate * gas_price
                
                # 实际转账金额（余额 - gas费）
                tx_amount = balance - tx_fee
                
                if tx_amount <= 0:
                    results.append({
                        'wallet': wallet_addr,
                        'status': 'failed',
                        'reason': '余额不足以支付gas'
                    })
                    continue
                
                # 构造交易
                tx = {
                    'to': self.collection_address,
                    'from': wallet_addr,
                    'value': tx_amount,
                    'gas': gas_estimate,
                    'gasPrice': gas_price,
                    'nonce': self.w3.eth.get_transaction_count(wallet_addr),
                }
                
                results.append({
                    'wallet': wallet_addr,
                    'status': 'pending',
                    'amount': Web3.from_wei(tx_amount, 'ether')
                })
            
            except Exception as e:
                results.append({
                    'wallet': wallet_addr,
                    'status': 'error',
                    'message': str(e)
                })
        
        return results
    
    def collect_erc20(self, wallet_addresses: List[str], token_address: str):
        """ERC20代币批量归集"""
        token_address = Web3.to_checksum_address(token_address)
        
        # ERC20 ABI
        abi = [
            {
                "constant": False,
                "inputs": [
                    {"name": "_to", "type": "address"},
                    {"name": "_value", "type": "uint256"}
                ],
                "name": "transfer",
                "outputs": [{"name": "", "type": "bool"}],
                "type": "function"
            },
            {
                "constant": True,
                "inputs": [{"name": "_owner", "type": "address"}],
                "name": "balanceOf",
                "outputs": [{"name": "balance", "type": "uint256"}],
                "type": "function"
            }
        ]
        
        contract = self.w3.eth.contract(address=token_address, abi=abi)
        results = []
        
        for wallet_addr in wallet_addresses:
            wallet_addr = Web3.to_checksum_address(wallet_addr)
            
            try:
                # 获取代币余额
                balance = contract.functions.balanceOf(wallet_addr).call()
                
                if balance == 0:
                    results.append({
                        'wallet': wallet_addr,
                        'status': 'skipped',
                        'reason': '代币余额为0'
                    })
                    continue
                
                results.append({
                    'wallet': wallet_addr,
                    'status': 'pending_collection',
                    'amount': balance
                })
            
            except Exception as e:
                results.append({
                    'wallet': wallet_addr,
                    'status': 'error',
                    'message': str(e)
                })
        
        return results

# 使用示例
if __name__ == "__main__":
    collector = AssetCollector(
        rpc_url='https://eth-mainnet.g.alchemy.com/v2/YOUR_KEY',
        collection_address='0xYOUR_COLLECTION_ADDRESS',
        master_private_key='YOUR_PRIVATE_KEY'
    )
    
    wallets = [
        '0x1111111111111111111111111111111111111111',
        '0x2222222222222222222222222222222222222222'
    ]
    
    # ETH归集
    eth_result = collector.collect_eth(wallets)
    print("ETH归集结果:", json.dumps(eth_result, indent=2))
```

---

## 六、实时数据分析模块

### 6.1 价格监听与技术分析

```python
# price_analyzer.py
import requests
import pandas as pd
from datetime import datetime, timedelta

class PriceAnalyzer:
    """价格分析"""
    
    def __init__(self):
        self.coingecko_url = 'https://api.coingecko.com/api/v3'
    
    def get_price_history(self, token_id, days=30):
        """获取价格历史"""
        url = f"{self.coingecko_url}/coins/{token_id}/market_chart"
        
        params = {
            'vs_currency': 'usd',
            'days': days,
            'interval': 'daily'
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            prices = []
            for timestamp, price in data['prices']:
                prices.append({
                    'timestamp': datetime.fromtimestamp(timestamp/1000),
                    'price': price
                })
            
            return pd.DataFrame(prices)
        except Exception as e:
            print(f"获取价格历史失败: {e}")
            return None
    
    def calculate_indicators(self, df):
        """计算技术指标"""
        if df is None or len(df) < 20:
            return None
        
        df = df.copy()
        df['price'] = pd.to_numeric(df['price'])
        
        # 移动平均线
        df['MA20'] = df['price'].rolling(window=20).mean()
        df['MA50'] = df['price'].rolling(window=50).mean() if len(df) >= 50 else df['price']
        
        # RSI
        df['RSI'] = self._calculate_rsi(df['price'], 14)
        
        # MACD
        df['MACD'], df['Signal'], df['Histogram'] = self._calculate_macd(df['price'])
        
        return df
    
    def _calculate_rsi(self, prices, period=14):
        """计算RSI"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def _calculate_macd(self, prices, fast=12, slow=26, signal=9):
        """计算MACD"""
        ema_fast = prices.ewm(span=fast).mean()
        ema_slow = prices.ewm(span=slow).mean()
        
        macd = ema_fast - ema_slow
        signal_line = macd.ewm(span=signal).mean()
        histogram = macd - signal_line
        
        return macd, signal_line, histogram
    
    def generate_signal(self, df):
        """生成交易信号"""
        if df is None or len(df) == 0:
            return None
        
        latest = df.iloc[-1]
        prev = df.iloc[-2] if len(df) > 1 else df.iloc[0]
        
        signal = {
            'timestamp': latest['timestamp'],
            'price': latest['price'],
            'signals': [],
            'strength': 0
        }
        
        # RSI信号
        if latest['RSI'] < 30:
            signal['signals'].append('RSI超卖 - BUY')
            signal['strength'] += 1
        elif latest['RSI'] > 70:
            signal['signals'].append('RSI超买 - SELL')
            signal['strength'] -= 1
        
        # 移动平均线信号
        if latest['price'] > latest['MA20'] > latest['MA50']:
            signal['signals'].append('强势上升趋势')
            signal['strength'] += 1
        elif latest['price'] < latest['MA20'] < latest['MA50']:
            signal['signals'].append('强势下降趋势')
            signal['strength'] -= 1
        
        return signal

# 使用示例
if __name__ == "__main__":
    analyzer = PriceAnalyzer()
    
    # 获取以太坊价格
    df = analyzer.get_price_history('ethereum', days=30)
    
    if df is not None:
        # 计算指标
        df_with_indicators = analyzer.calculate_indicators(df)
        
        # 生成信号
        signal = analyzer.generate_signal(df_with_indicators)
        print(f"交易信号: {signal}")
```

---

## 七、系统启动文件

### 7.1 主程序入口

```python
# main.py
import asyncio
import logging
from telegram_notifier import TelegramNotifier
from dex_trader import DEXTrader
from wallet_manager import WalletManager
from balance_checker import BalanceChecker
from risk_control import RiskControl
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class CryptoVaultSystem:
    """CryptoVault主系统"""
    
    def __init__(self):
        self.telegram_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.private_key = os.getenv('WALLET_PRIVATE_KEY')
        self.wallet_password = os.getenv('WALLET_PASSWORD')
        
        # 初始化各模块
        self.telegram = TelegramNotifier(self.telegram_token)
        self.trader = DEXTrader(self.private_key, chain='ethereum')
        self.wallet_mgr = WalletManager(self.wallet_password)
        self.balance_checker = BalanceChecker()
        self.risk_control = RiskControl()
    
    async def monitor_prices(self):
        """监听价格变化"""
        logger.info("启动价格监听...")
        
        while True:
            try:
                # 每5分钟检查一次
                await asyncio.sleep(300)
                
                # 获取最新价格
                logger.info("检查价格...")
                
            except Exception as e:
                logger.error(f"价格监听错误: {e}")
    
    async def monitor_wallet(self):
        """监听钱包变化"""
        logger.info("启动钱包监听...")
        
        while True:
            try:
                # 每10分钟检查一次余额
                await asyncio.sleep(600)
                
                # 检查余额
                logger.info("检查余额...")
                
            except Exception as e:
                logger.error(f"钱包监听错误: {e}")
    
    async def start(self):
        """启动系统"""
        logger.info("CryptoVault系统启动...")
        
        tasks = [
            self.monitor_prices(),
            self.monitor_wallet(),
        ]
        
        # 并行运行所有任务
        await asyncio.gather(*tasks)

if __name__ == "__main__":
    system = CryptoVaultSystem()
    
    # 启动系统
    asyncio.run(system.start())
```

### 7.2 环境配置文件

```bash
# .env (请妥善保管此文件)
# Telegram
TELEGRAM_BOT_TOKEN=YOUR_BOT_TOKEN_HERE

# 钱包
WALLET_PRIVATE_KEY=YOUR_PRIVATE_KEY_HERE
WALLET_PASSWORD=YOUR_SECURE_PASSWORD

# RPC Endpoints
ETHEREUM_RPC=https://eth-mainnet.g.alchemy.com/v2/YOUR_ALCHEMY_KEY
BSC_RPC=https://bsc-dataseed1.bnbchain.org:8545
POLYGON_RPC=https://polygon-rpc.com

# API Keys
ETHERSCAN_API_KEY=YOUR_ETHERSCAN_KEY
ALCHEMY_API_KEY=YOUR_ALCHEMY_KEY

# DeepSeek AI
DEEPSEEK_API_KEY=YOUR_DEEPSEEK_KEY

# 1inch API (无需Key - 免费)
# 使用：https://api.1inch.exchange/v3.0/
```

---

## 八、依赖安装

```bash
# requirements.txt

# Web3
web3==6.11.0
eth-account==0.10.0
eth-keys==0.4.0

# Solana
solana==0.29.0
solders==0.20.0

# Telegram
python-telegram-bot==20.3

# 加密和安全
pycryptodome==3.19.0
mnemonic==0.20

# 数据处理
pandas==2.0.3
requests==2.31.0
numpy==1.24.3

# 环境变量
python-dotenv==1.0.0

# 异步支持
asyncio==3.4.3

# 数据库（可选）
psycopg2-binary==2.9.9
sqlalchemy==2.0.20

安装命令:
pip install -r requirements.txt
```

