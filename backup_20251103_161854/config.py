"""
配置管理模块
使用环境变量管理所有配置项
"""
import os
from typing import List, Optional
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """应用配置类"""
    
    # 应用配置
    APP_NAME: str = "CryptoVault Pro API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # 服务器配置
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    RELOAD: bool = True
    
    # CORS配置
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8080"]
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: List[str] = ["*"]
    CORS_ALLOW_HEADERS: List[str] = ["*"]
    
    # 数据库配置
    DATABASE_URL: Optional[str] = None
    REDIS_URL: Optional[str] = "redis://localhost:6379/0"
    
    # 区块链RPC配置
    ETHEREUM_RPC_URL: str = "https://mainnet.infura.io/v3/YOUR_INFURA_KEY"
    BSC_RPC_URL: str = "https://bsc-dataseed1.binance.org"
    POLYGON_RPC_URL: str = "https://polygon-rpc.com"
    ARBITRUM_RPC_URL: str = "https://arb1.arbitrum.io/rpc"
    AVALANCHE_RPC_URL: str = "https://api.avax.network/ext/bc/C/rpc"
    SOLANA_RPC_URL: str = "https://api.mainnet-beta.solana.com"
    
    # Infura配置
    INFURA_API_KEY: Optional[str] = None
    
    # 钱包配置
    WALLET_DIR: str = "wallets"
    WALLET_ENCRYPTION_ITERATIONS: int = 100000
    
    # 日志配置
    LOG_LEVEL: str = "INFO"
    LOG_FILE: Optional[str] = "logs/app.log"
    LOG_ROTATION: str = "100 MB"
    LOG_RETENTION: str = "30 days"
    
    # API配置
    API_TIMEOUT: int = 30
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """获取配置实例（单例模式）"""
    return Settings()


# 获取RPC URL的辅助函数
def get_rpc_url(chain: str) -> str:
    """根据链名称获取RPC URL"""
    settings = get_settings()
    rpc_urls = {
        "ethereum": settings.ETHEREUM_RPC_URL,
        "bsc": settings.BSC_RPC_URL,
        "polygon": settings.POLYGON_RPC_URL,
        "arbitrum": settings.ARBITRUM_RPC_URL,
        "avalanche": settings.AVALANCHE_RPC_URL,
        "solana": settings.SOLANA_RPC_URL,
    }
    
    url = rpc_urls.get(chain.lower())
    
    # 如果URL包含占位符，尝试使用INFURA_API_KEY替换
    if url and "YOUR_INFURA_KEY" in url and settings.INFURA_API_KEY:
        url = url.replace("YOUR_INFURA_KEY", settings.INFURA_API_KEY)
    
    return url or rpc_urls.get("ethereum", "")

