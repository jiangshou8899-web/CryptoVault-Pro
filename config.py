"""
配置管理模块（无第三方依赖版本）
使用环境变量管理所有配置项，兼容 Python 3.14，避免 pydantic 依赖。
"""
import os
from functools import lru_cache
from typing import List, Optional


def _get_bool(env_name: str, default: bool) -> bool:
    value = os.getenv(env_name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _get_int(env_name: str, default: int) -> int:
    value = os.getenv(env_name)
    if value is None:
        return default
    try:
        return int(value)
    except ValueError:
        return default


def _get_list(env_name: str, default: List[str]) -> List[str]:
    value = os.getenv(env_name)
    if not value:
        return default
    return [item.strip() for item in value.split(",") if item.strip()]


class Settings:
    """应用配置类（轻量实现）"""

    # 应用配置
    APP_NAME: str
    APP_VERSION: str
    DEBUG: bool

    # 服务器配置
    HOST: str
    PORT: int
    RELOAD: bool

    # CORS配置
    CORS_ORIGINS: List[str]
    CORS_ALLOW_CREDENTIALS: bool
    CORS_ALLOW_METHODS: List[str]
    CORS_ALLOW_HEADERS: List[str]

    # 数据库配置
    DATABASE_URL: Optional[str]
    REDIS_URL: Optional[str]

    # 区块链RPC配置
    ETHEREUM_RPC_URL: str
    BSC_RPC_URL: str
    POLYGON_RPC_URL: str
    ARBITRUM_RPC_URL: str
    AVALANCHE_RPC_URL: str
    SOLANA_RPC_URL: str

    # Infura配置
    INFURA_API_KEY: Optional[str]

    # 钱包配置
    WALLET_DIR: str
    WALLET_ENCRYPTION_ITERATIONS: int

    # 日志配置
    LOG_LEVEL: str
    LOG_FILE: Optional[str]
    LOG_ROTATION: str
    LOG_RETENTION: str

    # API配置
    API_TIMEOUT: int

    def __init__(self) -> None:
        # 应用配置
        self.APP_NAME = os.getenv("APP_NAME", "CryptoVault Pro API")
        self.APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
        self.DEBUG = _get_bool("DEBUG", False)

        # 服务器配置
        self.HOST = os.getenv("HOST", "0.0.0.0")
        self.PORT = _get_int("PORT", 8000)
        self.RELOAD = _get_bool("RELOAD", True)

        # CORS配置
        self.CORS_ORIGINS = _get_list(
            "CORS_ORIGINS", ["http://localhost:3000", "http://localhost:8080"]
        )
        self.CORS_ALLOW_CREDENTIALS = _get_bool("CORS_ALLOW_CREDENTIALS", True)
        self.CORS_ALLOW_METHODS = _get_list("CORS_ALLOW_METHODS", ["*"])
        self.CORS_ALLOW_HEADERS = _get_list("CORS_ALLOW_HEADERS", ["*"])

        # 数据库配置
        self.DATABASE_URL = os.getenv("DATABASE_URL")
        self.REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

        # 区块链RPC配置
        self.ETHEREUM_RPC_URL = os.getenv(
            "ETHEREUM_RPC_URL", "https://mainnet.infura.io/v3/YOUR_INFURA_KEY"
        )
        self.BSC_RPC_URL = os.getenv("BSC_RPC_URL", "https://bsc-dataseed1.binance.org")
        self.POLYGON_RPC_URL = os.getenv("POLYGON_RPC_URL", "https://polygon-rpc.com")
        self.ARBITRUM_RPC_URL = os.getenv("ARBITRUM_RPC_URL", "https://arb1.arbitrum.io/rpc")
        self.AVALANCHE_RPC_URL = os.getenv(
            "AVALANCHE_RPC_URL", "https://api.avax.network/ext/bc/C/rpc"
        )
        self.SOLANA_RPC_URL = os.getenv("SOLANA_RPC_URL", "https://api.mainnet-beta.solana.com")

        # Infura配置
        self.INFURA_API_KEY = os.getenv("INFURA_API_KEY")

        # 钱包配置
        self.WALLET_DIR = os.getenv("WALLET_DIR", "wallets")
        self.WALLET_ENCRYPTION_ITERATIONS = _get_int("WALLET_ENCRYPTION_ITERATIONS", 100000)

        # 日志配置
        self.LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
        self.LOG_FILE = os.getenv("LOG_FILE", "logs/app.log")
        self.LOG_ROTATION = os.getenv("LOG_ROTATION", "100 MB")
        self.LOG_RETENTION = os.getenv("LOG_RETENTION", "30 days")

        # API配置
        self.API_TIMEOUT = _get_int("API_TIMEOUT", 30)


@lru_cache()
def get_settings() -> Settings:
    """获取配置实例（单例模式）"""
    return Settings()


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

