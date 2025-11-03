"""
靓号地址生成器 - Solana前缀/后缀定制地址
"""
import secrets
from typing import Optional, Tuple
from eth_account import Account

# Solana相关导入（可选）
try:
    from solana.keypair import Keypair
    from solana.publickey import PublicKey
    SOLANA_AVAILABLE = True
except ImportError:
    SOLANA_AVAILABLE = False
    Keypair = None
    PublicKey = None

from utils.logger import logger
from .models import ChainType


class VanityAddressGenerator:
    """靓号地址生成器"""
    
    def __init__(self):
        self.max_attempts = 1000000  # 最大尝试次数
    
    def generate_ethereum_vanity(
        self,
        prefix: Optional[str] = None,
        suffix: Optional[str] = None,
        max_attempts: Optional[int] = None
    ) -> Tuple[str, str]:
        """
        生成以太坊靓号地址
        
        Args:
            prefix: 地址前缀（不包含0x）
            suffix: 地址后缀
            max_attempts: 最大尝试次数
        
        Returns:
            (address, private_key) 元组
        """
        if prefix and len(prefix) > 6:
            logger.warning(f"前缀过长 ({len(prefix)}), 生成可能需要很长时间")
        
        if suffix and len(suffix) > 6:
            logger.warning(f"后缀过长 ({len(suffix)}), 生成可能需要很长时间")
        
        max_attempts = max_attempts or self.max_attempts
        prefix = prefix.lower() if prefix else ""
        suffix = suffix.lower() if suffix else ""
        
        for attempt in range(max_attempts):
            # 生成随机私钥
            private_key = "0x" + secrets.token_hex(32)
            account = Account.from_key(private_key)
            address = account.address.lower()
            
            # 检查是否匹配
            if prefix and not address.startswith("0x" + prefix):
                continue
            
            if suffix and not address.endswith(suffix):
                continue
            
            logger.info(f"找到靓号地址: {address} (尝试次数: {attempt + 1})")
            return address, private_key
        
        raise ValueError(
            f"在 {max_attempts} 次尝试后未找到匹配的地址。"
            f"请尝试较短的前缀/后缀或增加 max_attempts。"
        )
    
    def generate_solana_vanity(
        self,
        prefix: Optional[str] = None,
        suffix: Optional[str] = None,
        max_attempts: Optional[int] = None
    ) -> Tuple[str, bytes]:
        """
        生成Solana靓号地址
        
        Args:
            prefix: Base58编码地址的前缀（如 "jiangshou"）
            suffix: Base58编码地址的后缀（如 "888888"）
            max_attempts: 最大尝试次数
        
        Returns:
            (public_key, secret_key) 元组
        """
        if not SOLANA_AVAILABLE:
            raise ImportError("Solana库未安装，无法生成Solana靓号地址。请运行: pip install solana")
        
        if prefix and len(prefix) > 8:
            logger.warning(f"前缀过长 ({len(prefix)}), 生成可能需要很长时间")
        
        if suffix and len(suffix) > 8:
            logger.warning(f"后缀过长 ({len(suffix)}), 生成可能需要很长时间")
        
        max_attempts = max_attempts or self.max_attempts
        
        for attempt in range(max_attempts):
            # 生成随机密钥对
            keypair = Keypair.generate()
            public_key_str = str(keypair.public_key)
            
            # 检查前缀
            if prefix and not public_key_str.startswith(prefix):
                continue
            
            # 检查后缀
            if suffix and not public_key_str.endswith(suffix):
                continue
            
            logger.info(f"找到Solana靓号地址: {public_key_str} (尝试次数: {attempt + 1})")
            return public_key_str, keypair.secret_key
        
        raise ValueError(
            f"在 {max_attempts} 次尝试后未找到匹配的Solana地址。"
            f"请尝试较短的前缀/后缀或增加 max_attempts。"
        )
    
    def estimate_generation_time(
        self,
        prefix_length: int,
        suffix_length: int,
        chain: str = "ethereum"
    ) -> dict:
        """
        估算生成时间
        
        Args:
            prefix_length: 前缀长度
            suffix_length: 后缀长度
            chain: 链类型
        
        Returns:
            估算信息字典
        """
        # 十六进制字符空间（以太坊）
        if chain == "ethereum":
            char_space = 16
            avg_time_per_check = 0.0001  # 秒
        # Base58字符空间（Solana）
        elif chain == "solana":
            char_space = 58
            avg_time_per_check = 0.00005  # 秒
        else:
            return {"error": "不支持的链类型"}
        
        total_chars = prefix_length + suffix_length
        if total_chars == 0:
            return {
                "estimated_attempts": 1,
                "estimated_time_seconds": 0,
                "estimated_time_minutes": 0
            }
        
        # 估算尝试次数（简化计算）
        estimated_attempts = char_space ** total_chars
        estimated_time = estimated_attempts * avg_time_per_check
        
        return {
            "estimated_attempts": estimated_attempts,
            "estimated_time_seconds": estimated_time,
            "estimated_time_minutes": estimated_time / 60,
            "estimated_time_hours": estimated_time / 3600,
            "warning": "实际时间可能因硬件性能而异"
        }

