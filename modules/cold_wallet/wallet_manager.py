"""
冷钱包管理模块
支持多种区块链的钱包创建、导入和安全管理
"""

import os
import json
from typing import Dict, Optional
from mnemonic import Mnemonic
from eth_account import Account
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Protocol.KDF import PBKDF2
import base64
try:
    from solana.keypair import Keypair
    SOLANA_AVAILABLE = True
except Exception:
    Keypair = None  # type: ignore
    SOLANA_AVAILABLE = False
import binascii

# 尝试导入数据透明度服务
try:
    from modules.data_transparency.service import transparency_service
    DATA_TRANSPARENCY_AVAILABLE = True
except ImportError:
    DATA_TRANSPARENCY_AVAILABLE = False
    transparency_service = None

class WalletManager:
    """多链钱包管理器"""
    
    def __init__(self, password: Optional[str] = "default_password"):
        self.password = password or "default_password"
        self.mnemonic_generator = Mnemonic("english")
        self.wallets_dir = "wallets"
        
        # 确保钱包目录存在
        if not os.path.exists(self.wallets_dir):
            os.makedirs(self.wallets_dir)
    
    def generate_mnemonic(self) -> str:
        """生成12词助记词"""
        mnemonic = self.mnemonic_generator.generate(strength=128)
        
        # 记录数据流
        if DATA_TRANSPARENCY_AVAILABLE and transparency_service:
            transparency_service.register_data_flow(
                "cold_wallet", "system", "mnemonic_generation", 
                {"length": len(mnemonic.split())}
            )
        
        return mnemonic
    
    def create_eth_wallet(self, mnemonic: str, derivation_path: str = "m/44'/60'/0'/0/0") -> Dict:
        """创建以太坊钱包"""
        try:
            account = Account.from_mnemonic(mnemonic, account_path=derivation_path)
            wallet_data = {
                'address': account.address,
                'public_key': account.address,  # Ethereum中地址即公钥哈希
                'derivation_path': derivation_path,
                'network': 'ethereum'
            }
            
            # 记录数据流
            if DATA_TRANSPARENCY_AVAILABLE and transparency_service:
                transparency_service.register_data_flow(
                    "cold_wallet", "system", "eth_wallet_creation", 
                    {"address": wallet_data['address'][:10] + "..."}
                )
            
            return wallet_data
        except Exception as e:
            raise Exception(f"创建以太坊钱包失败: {str(e)}")
    
    def create_solana_wallet(self, mnemonic: str) -> Dict:
        """创建Solana钱包"""
        try:
            if not SOLANA_AVAILABLE:
                raise Exception("Solana 依赖未安装，请执行: pip install solana")
            seed = self.mnemonic_generator.to_seed(mnemonic)
            keypair = Keypair.from_seed(seed[:32])
            
            wallet_data = {
                'address': str(keypair.pubkey()),
                'public_key': str(keypair.pubkey()),
                'network': 'solana'
            }
            
            # 记录数据流
            if DATA_TRANSPARENCY_AVAILABLE and transparency_service:
                transparency_service.register_data_flow(
                    "cold_wallet", "system", "solana_wallet_creation", 
                    {"address": wallet_data['address'][:10] + "..."}
                )
            
            return wallet_data
        except Exception as e:
            raise Exception(f"创建Solana钱包失败: {str(e)}")
    
    def encrypt_private_key(self, private_key: str) -> str:
        """使用AES-256加密私钥"""
        # 生成盐值
        salt = get_random_bytes(16)
        
        # 使用PBKDF2派生密钥
        key = PBKDF2(self.password, salt, 32, count=100000)
        
        # 创建加密器
        cipher = AES.new(key, AES.MODE_GCM)
        ciphertext, tag = cipher.encrypt_and_digest(private_key.encode())
        
        # 编码所有数据
        encrypted_data = base64.b64encode(salt + cipher.nonce + tag + ciphertext).decode()
        
        # 记录数据流
        if DATA_TRANSPARENCY_AVAILABLE and transparency_service:
            transparency_service.register_data_flow(
                "cold_wallet", "security", "private_key_encryption", 
                {"method": "AES-256-GCM"}
            )
        
        return encrypted_data
    
    def decrypt_private_key(self, encrypted_key: str) -> str:
        """解密私钥"""
        try:
            # 解码数据
            encrypted_data = base64.b64decode(encrypted_key)
            
            # 提取各部分
            salt = encrypted_data[:16]
            nonce = encrypted_data[16:32]
            tag = encrypted_data[32:48]
            ciphertext = encrypted_data[48:]
            
            # 派生密钥
            key = PBKDF2(self.password, salt, 32, count=100000)
            
            # 解密
            cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
            private_key = cipher.decrypt_and_verify(ciphertext, tag).decode()
            
            # 记录数据流
            if DATA_TRANSPARENCY_AVAILABLE and transparency_service:
                transparency_service.register_data_flow(
                    "cold_wallet", "security", "private_key_decryption", 
                    {"method": "AES-256-GCM"}
                )
            
            return private_key
        except Exception as e:
            raise Exception(f"解密私钥失败: {str(e)}")
    
    def save_wallet(self, wallet_name: str, wallet_data: Dict, encrypted_private_key: str) -> bool:
        """保存钱包到文件"""
        try:
            wallet_file = os.path.join(self.wallets_dir, f"{wallet_name}.json")
            
            wallet_info = {
                "name": wallet_name,
                "address": wallet_data.get("address"),
                "public_key": wallet_data.get("public_key"),
                "network": wallet_data.get("network"),
                "derivation_path": wallet_data.get("derivation_path"),
                "encrypted_private_key": encrypted_private_key,
                "created_at": json.dumps(wallet_data.get("created_at", {}), default=str)
            }
            
            with open(wallet_file, 'w') as f:
                json.dump(wallet_info, f, indent=2)
            
            # 记录数据流
            if DATA_TRANSPARENCY_AVAILABLE and transparency_service:
                transparency_service.register_data_flow(
                    "cold_wallet", "storage", "wallet_save", 
                    {"wallet_name": wallet_name, "network": wallet_data.get("network")}
                )
            
            return True
        except Exception as e:
            raise Exception(f"保存钱包失败: {str(e)}")
    
    def load_wallet(self, wallet_name: str) -> Dict:
        """从文件加载钱包"""
        try:
            wallet_file = os.path.join(self.wallets_dir, f"{wallet_name}.json")
            
            if not os.path.exists(wallet_file):
                raise Exception(f"钱包文件不存在: {wallet_name}")
            
            with open(wallet_file, 'r') as f:
                wallet_info = json.load(f)
            
            # 记录数据流
            if DATA_TRANSPARENCY_AVAILABLE and transparency_service:
                transparency_service.register_data_flow(
                    "cold_wallet", "storage", "wallet_load", 
                    {"wallet_name": wallet_name, "network": wallet_info.get("network")}
                )
            
            return wallet_info
        except Exception as e:
            raise Exception(f"加载钱包失败: {str(e)}")

# 使用示例和测试代码
if __name__ == "__main__":
    # 创建钱包管理器
    wallet_manager = WalletManager("test_password")
    
    # 生成助记词
    mnemonic = wallet_manager.generate_mnemonic()
    print(f"助记词: {mnemonic}")
    
    # 创建ETH钱包
    eth_wallet = wallet_manager.create_eth_wallet(mnemonic)
    print(f"ETH钱包: {eth_wallet}")
    
    # 创建Solana钱包
    solana_wallet = wallet_manager.create_solana_wallet(mnemonic)
    print(f"Solana钱包: {solana_wallet}")
    
    # 加密私钥示例
    private_key = "0123456789abcdef" * 4  # 模拟私钥
    encrypted = wallet_manager.encrypt_private_key(private_key)
    print(f"加密私钥: {encrypted}")
    
    # 解密私钥
    decrypted = wallet_manager.decrypt_private_key(encrypted)
    print(f"解密私钥: {decrypted}")