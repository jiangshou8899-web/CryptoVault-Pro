from sqlalchemy import Column, Integer, String, DECIMAL, DateTime, Boolean, ForeignKey, Index, Text, Enum, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from .base import BaseModel

class BlockchainNetwork(str, enum.Enum):
    ETHEREUM = "ethereum"
    BINANCE_SMART_CHAIN = "binance_smart_chain"
    POLYGON = "polygon"
    AVALANCHE = "avalanche"
    FANTOM = "fantom"
    ARBITRUM = "arbitrum"
    OPTIMISM = "optimism"
    SOLANA = "solana"
    BITCOIN = "bitcoin"

class TokenType(str, enum.Enum):
    NATIVE = "native"  # 原生代币如ETH, BTC
    ERC20 = "erc20"    # ERC20代币
    BEP20 = "bep20"    # BEP20代币
    SPL = "spl"        # Solana程序库代币

class OrderType(str, enum.Enum):
    MARKET = "market"
    LIMIT = "limit"
    STOP_LOSS = "stop_loss"
    TAKE_PROFIT = "take_profit"

class OrderStatus(str, enum.Enum):
    OPEN = "open"
    FILLED = "filled"
    CANCELLED = "cancelled"
    PARTIALLY_FILLED = "partially_filled"
    REJECTED = "rejected"

class TradeStatus(str, enum.Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    FAILED = "failed"

class NotificationType(str, enum.Enum):
    PRICE_ALERT = "price_alert"
    ORDER_EXECUTED = "order_executed"
    WALLET_ACTIVITY = "wallet_activity"
    SYSTEM_ALERT = "system_alert"

class MarketPair(BaseModel):
    """交易对表"""
    __tablename__ = "crypto_market_pairs"
    
    base_token_id = Column(Integer, ForeignKey("crypto_tokens.id"), nullable=False)
    quote_token_id = Column(Integer, ForeignKey("crypto_tokens.id"), nullable=False)
    exchange = Column(String(100), nullable=False, index=True)  # 交易所
    pair_symbol = Column(String(50), nullable=False, index=True)  # 交易对符号，如ETH/USDT
    price = Column(DECIMAL(20, 10), nullable=False)  # 当前价格
    price_change_24h = Column(DECIMAL(10, 4))  # 24小时价格变化百分比
    volume_24h = Column(DECIMAL(30, 10))  # 24小时交易量
    liquidity = Column(DECIMAL(30, 10))  # 流动性
    is_active = Column(Boolean, default=True)
    last_updated = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    base_token = relationship("Token", foreign_keys=[base_token_id])
    quote_token = relationship("Token", foreign_keys=[quote_token_id])

class ApiKey(BaseModel):
    """API密钥表"""
    __tablename__ = "crypto_api_keys"
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(100), nullable=False)
    key_hash = Column(String(255), unique=True, index=True, nullable=False)  # API密钥哈希值
    permissions = Column(JSON)  # 权限列表
    is_active = Column(Boolean, default=True)
    expires_at = Column(DateTime)
    last_used_at = Column(DateTime)
    
    # 关系
    user = relationship("User", back_populates="crypto_api_keys")

class CryptoNotification(BaseModel):
    """加密货币通知表"""
    __tablename__ = "crypto_notifications"
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    notification_type = Column(Enum(NotificationType), nullable=False)
    title = Column(String(200), nullable=False)
    content = Column(Text)
    is_read = Column(Boolean, default=False)
    read_at = Column(DateTime)
    priority = Column(Enum("low", "medium", "high", name="notification_priority_enum"), default="medium")
    related_object_id = Column(Integer)  # 关联对象ID（如订单ID、交易ID等）
    related_object_type = Column(String(50))  # 关联对象类型
    
    # 关系
    user = relationship("User", back_populates="crypto_notifications")

class WalletAddress(BaseModel):
    """钱包地址表"""
    __tablename__ = "crypto_wallet_addresses"
    
    wallet_id = Column(Integer, ForeignKey("crypto_wallets.id"), nullable=False)
    address = Column(String(255), unique=True, index=True, nullable=False)
    label = Column(String(100))  # 地址标签
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    wallet = relationship("Wallet", back_populates="addresses")

class Wallet(BaseModel):
    """加密货币钱包表"""
    __tablename__ = "crypto_wallets"
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(100), nullable=False)
    address = Column(String(255), unique=True, index=True, nullable=False)
    private_key_encrypted = Column(Text)  # 加密存储私钥
    blockchain = Column(Enum(BlockchainNetwork), nullable=False)
    token_type = Column(Enum(TokenType), nullable=False)
    contract_address = Column(String(255))  # 合约地址（对于代币）
    balance = Column(DECIMAL(38, 18), default=0)  # 18位小数精度
    frozen_balance = Column(DECIMAL(38, 18), default=0)  # 冻结余额
    is_active = Column(Boolean, default=True)
    last_synced_at = Column(DateTime)  # 最后同步时间
    
    # 关系
    user = relationship("User", back_populates="crypto_wallets")
    orders = relationship("Order", back_populates="wallet")
    tokens = relationship("Token", back_populates="wallet")
    addresses = relationship("WalletAddress", back_populates="wallet")

class Token(BaseModel):
    """代币信息表"""
    __tablename__ = "crypto_tokens"
    
    wallet_id = Column(Integer, ForeignKey("crypto_wallets.id"), nullable=False)
    name = Column(String(100), nullable=False)
    symbol = Column(String(20), nullable=False)
    contract_address = Column(String(255), index=True)
    decimals = Column(Integer, default=18)
    token_type = Column(Enum(TokenType), nullable=False)
    blockchain = Column(Enum(BlockchainNetwork), nullable=False)
    icon_url = Column(String(500))
    is_active = Column(Boolean, default=True)
    price_usd = Column(DECIMAL(20, 10), default=0)
    price_updated_at = Column(DateTime)
    
    # 关系
    wallet = relationship("Wallet", back_populates="tokens")
    orders = relationship("Order", back_populates="token")
    price_history = relationship("PriceHistory", back_populates="token")

class PriceHistory(BaseModel):
    """价格历史表"""
    __tablename__ = "crypto_price_history"
    
    token_id = Column(Integer, ForeignKey("crypto_tokens.id"), nullable=False)
    price_usd = Column(DECIMAL(20, 10), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # 关系
    token = relationship("Token", back_populates="price_history")

class Order(BaseModel):
    """交易订单表"""
    __tablename__ = "crypto_orders"
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    token_id = Column(Integer, ForeignKey("crypto_tokens.id"), nullable=False)
    wallet_id = Column(Integer, ForeignKey("crypto_wallets.id"), nullable=False)
    order_type = Column(Enum(OrderType), nullable=False)
    amount = Column(DECIMAL(38, 18), nullable=False)
    price = Column(DECIMAL(20, 10), nullable=False)  # 单价
    total_value = Column(DECIMAL(30, 10), nullable=False)  # 总价值
    fee = Column(DECIMAL(30, 10), default=0)
    status = Column(Enum(OrderStatus), default=OrderStatus.OPEN)
    filled_amount = Column(DECIMAL(38, 18), default=0)
    avg_fill_price = Column(DECIMAL(20, 10), default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    user = relationship("User", back_populates="crypto_orders")
    token = relationship("Token", back_populates="orders")
    wallet = relationship("Wallet", back_populates="orders")

class Trade(BaseModel):
    """交易记录表"""
    __tablename__ = "crypto_trades"
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    token_id = Column(Integer, ForeignKey("crypto_tokens.id"), nullable=False)
    order_id = Column(Integer, ForeignKey("crypto_orders.id"), nullable=False)
    trade_type = Column(Enum("buy", "sell", name="trade_type_enum"), nullable=False)
    amount = Column(DECIMAL(20, 10), nullable=False)
    price = Column(DECIMAL(20, 10), nullable=False)
    total_value = Column(DECIMAL(20, 10), nullable=False)
    fee = Column(DECIMAL(20, 10), default=0)
    status = Column(Enum(TradeStatus), nullable=False, default=TradeStatus.PENDING)
    transaction_hash = Column(String(255), nullable=True, index=True)
    executed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    user = relationship("User", back_populates="crypto_trades")
    token = relationship("Token", back_populates="trades")
    order = relationship("Order", back_populates="trades")

class PriceAlert(BaseModel):
    """价格提醒表"""
    __tablename__ = "crypto_price_alerts"
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    token_id = Column(Integer, ForeignKey("crypto_tokens.id"), nullable=False)
    alert_type = Column(Enum("above", "below", name="alert_type_enum"), nullable=False)
    target_price = Column(DECIMAL(20, 10), nullable=False)
    current_price = Column(DECIMAL(20, 10))
    is_active = Column(Boolean, default=True)
    triggered_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    user = relationship("User", back_populates="crypto_price_alerts")
    token = relationship("Token", back_populates="alerts")

class Portfolio(BaseModel):
    """投资组合表"""
    __tablename__ = "crypto_portfolios"
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    total_value = Column(DECIMAL(30, 10), default=0)  # 总价值(USD)
    daily_pnl = Column(DECIMAL(30, 10), default=0)    # 日盈亏
    total_pnl = Column(DECIMAL(30, 10), default=0)    # 总盈亏
    pnl_percentage = Column(DECIMAL(10, 4), default=0) # 盈亏百分比
    last_updated = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    user = relationship("User", back_populates="crypto_portfolio")

class PortfolioAsset(BaseModel):
    """投资组合资产表"""
    __tablename__ = "crypto_portfolio_assets"
    
    portfolio_id = Column(Integer, ForeignKey("crypto_portfolios.id"), nullable=False)
    token_id = Column(Integer, ForeignKey("crypto_tokens.id"), nullable=False)
    amount = Column(DECIMAL(38, 18), nullable=False)
    value_usd = Column(DECIMAL(30, 10), nullable=False)  # 当前价值(USD)
    avg_buy_price = Column(DECIMAL(20, 10), default=0)   # 平均买入价
    current_price = Column(DECIMAL(20, 10))              # 当前价格
    pnl = Column(DECIMAL(30, 10), default=0)             # 盈亏
    pnl_percentage = Column(DECIMAL(10, 4), default=0)   # 盈亏百分比
    
    # 关系
    portfolio = relationship("Portfolio", back_populates="assets")
    token = relationship("Token")

class AIRecommendation(BaseModel):
    """AI推荐表"""
    __tablename__ = "crypto_ai_recommendations"
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    token_id = Column(Integer, ForeignKey("crypto_tokens.id"), nullable=False)
    recommendation_type = Column(Enum("buy", "sell", "hold", name="recommendation_type_enum"), nullable=False)
    confidence_score = Column(DECIMAL(5, 4))  # 置信度分数(0-1)
    reason = Column(Text)  # 推荐理由
    technical_analysis = Column(JSON)  # 技术分析数据
    fundamental_analysis = Column(JSON)  # 基本面分析数据
    risk_assessment = Column(JSON)  # 风险评估
    target_price = Column(DECIMAL(20, 10))  # 目标价格
    stop_loss = Column(DECIMAL(20, 10))    # 止损价格
    validity_period = Column(DateTime)     # 有效期
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    user = relationship("User", back_populates="crypto_ai_recommendations")
    token = relationship("Token", back_populates="recommendations")

class SniperConfig(BaseModel):
    """抢币配置表"""
    __tablename__ = "crypto_sniper_configs"
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    token_name = Column(String(100), nullable=False)  # 代币名称
    contract_address = Column(String(255), nullable=False)  # 合约地址
    blockchain = Column(Enum(BlockchainNetwork), nullable=False)
    buy_amount = Column(DECIMAL(20, 10), nullable=False)  # 购买金额
    max_price = Column(DECIMAL(20, 10))  # 最高买入价
    sell_target = Column(DECIMAL(5, 4))  # 卖出目标(倍数)
    stop_loss = Column(DECIMAL(5, 4))   # 止损(百分比)
    gas_price = Column(DECIMAL(10, 2))  # Gas价格
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    user = relationship("User", back_populates="crypto_sniper_configs")

class SniperTransaction(BaseModel):
    """抢币交易记录表"""
    __tablename__ = "crypto_sniper_transactions"
    
    config_id = Column(Integer, ForeignKey("crypto_sniper_configs.id"), nullable=False)
    transaction_hash = Column(String(255), unique=True, index=True)
    status = Column(Enum("pending", "success", "failed", name="sniper_transaction_status_enum"), nullable=False)
    amount_in = Column(DECIMAL(20, 10))  # 买入数量
    amount_out = Column(DECIMAL(20, 10)) # 卖出数量
    buy_price = Column(DECIMAL(20, 10))  # 买入价格
    sell_price = Column(DECIMAL(20, 10)) # 卖出价格
    profit = Column(DECIMAL(20, 10))     # 利润
    gas_used = Column(DECIMAL(20, 10))   # Gas消耗
    error_message = Column(Text)         # 错误信息
    executed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    config = relationship("SniperConfig", back_populates="transactions")