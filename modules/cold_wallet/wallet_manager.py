
import os
import json
import uuid
import secrets
import hashlib
from datetime import datetime
from typing import List, Dict, Optional, Tuple, Any
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from base64 import b64encode, b64decode
from eth_account import Account
from eth_account.messages import encode_defunct
from web3 import Web3

# Solana相关导入（可选）
try:
    from solana.keypair import Keypair
    from solana.publickey import PublicKey
    SOLANA_AVAILABLE = True
except ImportError:
    SOLANA_AVAILABLE = False
    import logging
    logger = logging.getLogger(__name__)
    logger.warning("Solana库未安装，Solana相关功能将不可用")

from config import get_settings, get_rpc_url
from utils.logger import logger
from .block_explorer import BlockExplorer

from .models import (
    Wallet, WalletStatus, ChainType, AddressInfo, 
    Transaction, TransactionType, TransactionStatus, Balance
)

class WalletManager:
    """冷钱包管理器，负责创建、导入和管理多链钱包"""

    def __init__(self):
        self.settings = get_settings()
        self.wallets = {}  # 钱包数据存储，实际应用中应使用数据库
        self.wallet_dir = self.settings.WALLET_DIR
        self.web3_connections = {}  # 缓存Web3连接
        self.block_explorer = BlockExplorer()  # 区块浏览器客户端
        self._ensure_wallet_dir()

    def _ensure_wallet_dir(self):
        """确保钱包存储目录存在"""
        if not os.path.exists(self.wallet_dir):
            os.makedirs(self.wallet_dir)

    def _generate_wallet_id(self) -> str:
        """生成唯一的钱包ID"""
        return str(uuid.uuid4())

    def _get_web3_connection(self, chain: str) -> Optional[Web3]:
        """获取Web3连接（带缓存）"""
        if chain not in self.web3_connections:
            rpc_url = get_rpc_url(chain)
            if not rpc_url:
                logger.warning(f"无法获取链 {chain} 的RPC URL")
                return None
            try:
                self.web3_connections[chain] = Web3(Web3.HTTPProvider(rpc_url))
                if not self.web3_connections[chain].is_connected():
                    logger.error(f"无法连接到链 {chain} 的RPC节点")
                    return None
            except Exception as e:
                logger.error(f"连接链 {chain} 的RPC节点失败: {e}")
                return None
        return self.web3_connections[chain]

    def _derive_key_from_password(self, password: str, salt: bytes) -> bytes:
        """从密码派生加密密钥"""
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=self.settings.WALLET_ENCRYPTION_ITERATIONS,
        )
        key = kdf.derive(password.encode())
        return key

    def _encrypt_private_key(self, private_key: str, password: str) -> Tuple[bytes, bytes, bytes]:
        """加密私钥"""
        salt = os.urandom(16)
        key = self._derive_key_from_password(password, salt)
        f = Fernet(b64encode(key))
        encrypted_key = f.encrypt(private_key.encode())
        return encrypted_key, salt, b64encode(key).decode()

    def _decrypt_private_key(self, encrypted_key: bytes, salt: bytes, password: str) -> str:
        """解密私钥"""
        key = self._derive_key_from_password(password, salt)
        f = Fernet(b64encode(key))
        decrypted_key = f.decrypt(encrypted_key).decode()
        return decrypted_key

    def _get_ethereum_address(self, private_key: str) -> str:
        """从私钥获取以太坊地址"""
        account = Account.from_key(private_key)
        return account.address

    def _get_solana_keypair(self, private_key: str):
        """从私钥获取Solana密钥对"""
        if not SOLANA_AVAILABLE:
            raise ImportError("Solana库未安装，无法使用Solana功能。请运行: pip install solana")
        # 实际应用中需要更复杂的转换逻辑
        keypair = Keypair.from_secret_key(bytes.fromhex(private_key))
        return keypair

    def _get_chain_address(self, private_key: str, chain: ChainType) -> str:
        """根据链类型获取对应地址"""
        if chain == ChainType.ETHEREUM or chain in [ChainType.BSC, ChainType.POLYGON, ChainType.ARBITRUM, ChainType.AVALANCHE]:
            return self._get_ethereum_address(private_key)
        elif chain == ChainType.SOLANA:
            keypair = self._get_solana_keypair(private_key)
            return str(keypair.public_key)
        else:
            raise ValueError(f"不支持的链类型: {chain}")

    def _save_wallet(self, wallet_id: str, wallet_data: Dict) -> None:
        """保存钱包数据到文件"""
        file_path = os.path.join(self.wallet_dir, f"{wallet_id}.json")
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(wallet_data, f, indent=2, default=str, ensure_ascii=False)
        except Exception as e:
            logger.error(f"保存钱包文件失败: {file_path}, 错误: {e}")
            raise

    def _load_wallet(self, wallet_id: str) -> Dict:
        """从文件加载钱包数据"""
        file_path = os.path.join(self.wallet_dir, f"{wallet_id}.json")
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"钱包不存在: {wallet_id}")

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            logger.error(f"钱包文件格式错误: {file_path}")
            raise ValueError(f"钱包文件格式错误: {wallet_id}") from e
        except Exception as e:
            logger.error(f"读取钱包文件失败: {file_path}, 错误: {e}")
            raise

    def _get_wallet_addresses(self, private_key: str, chains: List[ChainType]) -> List[AddressInfo]:
        """获取钱包在所有链上的地址"""
        addresses = []
        for chain in chains:
            address = self._get_chain_address(private_key, chain)
            addresses.append(AddressInfo(chain=chain, address=address))
        return addresses

    def create_wallet(self, name: str, password: str, chains: List[ChainType]) -> Wallet:
        """创建新的冷钱包"""
        wallet_id = self._generate_wallet_id()
        private_key = "0x" + secrets.token_hex(32)  # 生成随机私钥

        # 加密私钥
        encrypted_key, salt, _ = self._encrypt_private_key(private_key, password)

        # 获取各链地址
        addresses = self._get_wallet_addresses(private_key, chains)

        # 创建钱包数据
        wallet_data = {
            "id": wallet_id,
            "name": name,
            "chains": [chain.value for chain in chains],
            "status": WalletStatus.ACTIVE.value,
            "encrypted_private_key": b64encode(encrypted_key).decode(),
            "salt": b64encode(salt).decode(),
            "addresses": [addr.dict() for addr in addresses],
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }

        # 保存钱包
        self._save_wallet(wallet_id, wallet_data)

        # 返回钱包对象
        return Wallet(**wallet_data)

    def import_wallet(self, name: str, private_key: str, password: str, chains: List[ChainType]) -> Wallet:
        """导入现有钱包"""
        wallet_id = self._generate_wallet_id()

        # 加密私钥
        encrypted_key, salt, _ = self._encrypt_private_key(private_key, password)

        # 获取各链地址
        addresses = self._get_wallet_addresses(private_key, chains)

        # 创建钱包数据
        wallet_data = {
            "id": wallet_id,
            "name": name,
            "chains": [chain.value for chain in chains],
            "status": WalletStatus.ACTIVE.value,
            "encrypted_private_key": b64encode(encrypted_key).decode(),
            "salt": b64encode(salt).decode(),
            "addresses": [addr.dict() for addr in addresses],
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }

        # 保存钱包
        self._save_wallet(wallet_id, wallet_data)

        # 返回钱包对象
        return Wallet(**wallet_data)

    def list_wallets(self) -> List[Wallet]:
        """获取所有钱包列表"""
        wallets = []
        for filename in os.listdir(self.wallet_dir):
            if filename.endswith(".json"):
                wallet_id = filename[:-5]  # 去掉.json后缀
                wallet_data = self._load_wallet(wallet_id)
                wallets.append(Wallet(**wallet_data))
        return wallets

    async def _get_chain_balance(self, address: str, chain: str) -> Optional[str]:
        """获取特定链的余额（辅助方法，带区块浏览器校验）"""
        try:
            # 首先从RPC节点获取余额
            w3 = self._get_web3_connection(chain)
            rpc_balance = None
            
            if w3 and chain != "solana":
                try:
                    balance_wei = w3.eth.get_balance(address)
                    rpc_balance = w3.from_wei(balance_wei, 'ether')
                except Exception as e:
                    logger.warning(f"RPC获取余额失败: {e}")
            
            # 从区块浏览器获取余额（验证）
            try:
                explorer_data = await self.block_explorer.get_balance(address, chain)
                explorer_balance = explorer_data.get("balance", 0)
                
                # 数据一致性检查
                if rpc_balance is not None:
                    difference = abs(float(rpc_balance) - float(explorer_balance))
                    if difference > 0.0001:  # 允许小的差异
                        logger.warning(
                            f"余额数据不一致: RPC={rpc_balance}, "
                            f"Explorer={explorer_balance}, 差异={difference}"
                        )
                
                # 返回区块浏览器的数据（更可信）
                return str(explorer_balance)
            except Exception as e:
                logger.error(f"区块浏览器获取余额失败: {e}")
                # 如果区块浏览器失败，返回RPC数据
                return str(rpc_balance) if rpc_balance is not None else None
        
        except Exception as e:
            logger.error(f"获取链 {chain} 地址 {address} 的余额失败: {e}")
            return None

    async def get_balance(self, wallet_id: str, chain: Optional[str] = None) -> Dict[str, Any]:
        """获取钱包余额"""
        wallet_data = self._load_wallet(wallet_id)
        balances = {}

        if chain:
            # 获取特定链的余额
            try:
                chain_type = ChainType(chain)
            except ValueError:
                raise ValueError(f"不支持的链类型: {chain}")
            
            address = next(
                (addr["address"] for addr in wallet_data["addresses"] if addr["chain"] == chain),
                None
            )
            if not address:
                raise ValueError(f"钱包在链 {chain} 上不存在地址")
            
            balance = await self._get_chain_balance(address, chain)
            if balance is not None:
                balances[chain] = {"address": address, "balance": balance}
        else:
            # 获取所有链的余额
            import asyncio
            tasks = []
            for addr_info in wallet_data["addresses"]:
                chain_str = addr_info["chain"]
                address = addr_info["address"]
                tasks.append(self._get_chain_balance(address, chain_str))
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for i, (addr_info, balance) in enumerate(zip(wallet_data["addresses"], results)):
                if not isinstance(balance, Exception) and balance is not None:
                    chain_str = addr_info["chain"]
                    address = addr_info["address"]
                    balances[chain_str] = {"address": address, "balance": balance}

        return balances

    def _get_chain_transactions(
        self, 
        address: str, 
        chain: str, 
        wallet_id: str, 
        limit: int
    ) -> List[Transaction]:
        """获取特定链的交易历史（辅助方法，消除重复代码）"""
        if chain == "solana":
            # Solana需要不同的实现
            logger.warning("Solana交易历史查询暂未实现")
            return []
        
        w3 = self._get_web3_connection(chain)
        if not w3:
            return []
        
        transactions = []
        try:
            latest_block = w3.eth.block_number
            # 搜索交易（简化版，实际应用中需要更复杂的逻辑）
            # 这里仅作为示例，实际应用中应使用专门的API或服务
            scan_blocks = min(1000, limit * 10)  # 限制扫描区块数
            
            for i in range(latest_block, max(latest_block - scan_blocks, 0), -1):
                if len(transactions) >= limit:
                    break

                block = w3.eth.get_block(i, full_transactions=True)
                if not block or not block.transactions:
                    continue
                
                for tx in block.transactions:
                    if len(transactions) >= limit:
                        break
                    
                    # 检查是否是相关交易
                    tx_from = tx.get('from', '')
                    tx_to = tx.get('to')
                    
                    if tx_from and tx_to and (tx_to == address or tx_from == address):
                        chain_type = ChainType(chain)
                        tx_type = TransactionType.RECEIVE if tx_to == address else TransactionType.SEND
                        tx_status = TransactionStatus.CONFIRMED

                        transaction = Transaction(
                            id=tx['hash'].hex(),
                            wallet_id=wallet_id,
                            chain=chain_type,
                            hash=tx['hash'].hex(),
                            type=tx_type,
                            status=tx_status,
                            from_address=tx_from,
                            to_address=tx_to or "",
                            amount=str(w3.from_wei(tx.get('value', 0), 'ether')),
                            gas_used=str(tx.get('gas', 0)),
                            gas_price=str(w3.from_wei(tx.get('gasPrice', 0), 'gwei')),
                            block_number=tx.get('blockNumber'),
                            timestamp=datetime.fromtimestamp(block['timestamp'])
                        )
                        transactions.append(transaction)
        except Exception as e:
            logger.error(f"获取链 {chain} 地址 {address} 的交易历史失败: {e}")
        
        return transactions

    def get_transactions(self, wallet_id: str, chain: Optional[str] = None, limit: int = 50) -> List[Transaction]:
        """获取钱包交易历史"""
        if limit <= 0 or limit > 1000:
            raise ValueError("limit必须在1-1000之间")
        
        wallet_data = self._load_wallet(wallet_id)
        transactions = []

        if chain:
            # 获取特定链的交易历史
            try:
                chain_type = ChainType(chain)
            except ValueError:
                raise ValueError(f"不支持的链类型: {chain}")
            
            address = next(
                (addr["address"] for addr in wallet_data["addresses"] if addr["chain"] == chain),
                None
            )
            if not address:
                raise ValueError(f"钱包在链 {chain} 上不存在地址")
            
            transactions = self._get_chain_transactions(address, chain, wallet_id, limit)
        else:
            # 获取所有链的交易历史
            per_chain_limit = max(1, limit // len(wallet_data["addresses"]))
            
            for addr_info in wallet_data["addresses"]:
                chain_str = addr_info["chain"]
                address = addr_info["address"]
                chain_transactions = self._get_chain_transactions(
                    address, chain_str, wallet_id, per_chain_limit
                )
                transactions.extend(chain_transactions)
                
                if len(transactions) >= limit:
                    break

        # 按时间戳排序（最新的在前）
        transactions.sort(key=lambda x: x.timestamp, reverse=True)

        return transactions[:limit]

    def aggregate_addresses(self, wallet_id: str) -> Dict[str, str]:
        """聚合钱包地址"""
        wallet_data = self._load_wallet(wallet_id)

        # 聚合所有链上的地址
        addresses = {}
        for addr_info in wallet_data["addresses"]:
            addresses[addr_info["chain"]] = addr_info["address"]

        return addresses
