# CryptoVault Pro - 区块链加密货币精确系统架构
## 真实加密货币交互、钱包管理、区块链集成的完整精确设计

---

## 核心概念澄清

### 🔑 系统中的两个不同"钱包"概念

```
┌────────────────────────────────────────────────────────────┐
│                   CryptoVault系统架构                       │
├────────────────────────────────────────────────────────────┤
│                                                             │
│  用户的加密货币钱包 (User's Crypto Wallet)               │
│  ├─ 位置: 区块链上 (On-Chain)                            │
│  ├─ 所有权: 用户拥有私钥                                  │
│  ├─ 示例: 0x742d35Cc6634C0532925a3b844Bc9e7595f2e40  │
│  ├─ 资产: 用户拥有的真实加密货币                          │
│  └─ 作用: 在区块链上发送、接收、交易                      │
│                                                             │
│             ↓ 用户向我们转账                              │
│             ↓ (链上交易)                                   │
│                                                             │
│  我们的服务合约 (Contract Address)                        │
│  ├─ 位置: 区块链上 (On-Chain)                            │
│  ├─ 所有权: 我们控制                                      │
│  ├─ 示例: 0x8ba1f109551bD432803012645Ac136ddd64DBA72  │
│  ├─ 功能: 接收和管理用户的加密货币                        │
│  └─ 记录: 所有交易都被记录在区块链上                      │
│                                                             │
│             ↓ 我们的服务器记录                            │
│             ↓ (数据库记录)                                 │
│                                                             │
│  我们的数据库 (Database)                                  │
│  ├─ 位置: 我们的服务器                                    │
│  ├─ 内容: 用户的账户余额、交易历史、用户等级              │
│  ├─ 用途: 业务逻辑、用户查询、分析报表                    │
│  ├─ 真实性: 所有数据都与区块链上的交易对应                │
│  └─ 验证: 定期与链上数据对账                              │
│                                                             │
│             ↓ 用户查询和使用服务                          │
│             ↓ (前端界面)                                   │
│                                                             │
│  用户账户 (User Account in Database)                      │
│  ├─ 用户ID、用户名、邮箱                                  │
│  ├─ 关联的钱包地址列表                                    │
│  ├─ 账户余额 (根据链上数据计算)                           │
│  ├─ 用户等级 (Bronze, Silver, Gold...)                  │
│  ├─ 推荐关系、VIP状态                                     │
│  └─ 交易历史、统计数据                                    │
│                                                             │
└────────────────────────────────────────────────────────────┘
```

---

## 第一部分：精确的数据库设计

### 1.1 核心数据表及关系

#### 表1: Users (用户表) - 基础信息层

```sql
CREATE TABLE users (
    -- 主键和身份
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    
    -- 加密货币相关（关键字段）
    primary_wallet_address VARCHAR(255) UNIQUE,  -- 用户的主钱包地址
    wallet_addresses JSON,  -- 多个关联的钱包地址列表
    
    -- 账户统计（来自链上数据）
    total_deposited DECIMAL(38, 18),  -- 用户存入的总加密货币（精确到18位小数）
    total_withdrawn DECIMAL(38, 18),  -- 用户提取的总加密货币
    current_balance DECIMAL(38, 18),  -- 当前余额 = total_deposited - total_withdrawn
    frozen_balance DECIMAL(38, 18),   -- 被冻结的余额（进行中的交易）
    available_balance DECIMAL(38, 18), -- 可用余额 = current_balance - frozen_balance
    
    -- 用户等级系统
    user_level_id INTEGER FOREIGN KEY REFERENCES user_levels(id),
    vip_level INTEGER DEFAULT 0,  -- 0=非VIP, 1=VIP1, 2=VIP2...
    membership_start_date TIMESTAMP,
    membership_expire_date TIMESTAMP,
    
    -- 推荐系统
    referral_code VARCHAR(50) UNIQUE,
    referred_by_id INTEGER FOREIGN KEY REFERENCES users(id),
    total_referral_count INTEGER DEFAULT 0,
    total_referral_rewards DECIMAL(38, 18) DEFAULT 0,
    
    -- 状态管理
    status VARCHAR(20) DEFAULT 'ACTIVE',  -- ACTIVE, SUSPENDED, FROZEN, DELETED
    is_banned BOOLEAN DEFAULT FALSE,
    ban_reason VARCHAR(500),
    ban_until TIMESTAMP,
    
    -- 时间戳
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login_at TIMESTAMP,
    
    -- 索引
    INDEX idx_primary_wallet (primary_wallet_address),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
);
```

**关键点：**
- `current_balance` 必须实时同步区块链数据
- `frozen_balance` 用于避免同时处理同一资金两次
- 所有金额使用DECIMAL(38, 18)以支持多种加密货币的精度

#### 表2: Wallets (钱包关联表) - 精确追踪

```sql
CREATE TABLE wallets (
    -- 主键
    id SERIAL PRIMARY KEY,
    user_id INTEGER FOREIGN KEY REFERENCES users(id) NOT NULL,
    
    -- 钱包信息（区块链上的真实钱包）
    blockchain_address VARCHAR(255) UNIQUE NOT NULL,  -- 例如 0x742d35Cc6634C0532925a3b844Bc9e7595f2e40
    chain_name VARCHAR(50) NOT NULL,  -- ethereum, bsc, polygon, solana, arbitrum
    chain_id INTEGER NOT NULL,  -- 1 for ethereum, 56 for bsc, 137 for polygon
    
    -- 钱包余额（从链上读取）
    on_chain_balance DECIMAL(38, 18),  -- 区块链上的实际余额
    db_balance DECIMAL(38, 18),  -- 我们数据库记录的余额
    balance_difference DECIMAL(38, 18),  -- 差异，用于检测异常
    
    -- 钱包状态
    is_active BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT FALSE,
    verified_at TIMESTAMP,
    
    -- 交易追踪
    total_transactions INTEGER DEFAULT 0,
    total_deposited DECIMAL(38, 18) DEFAULT 0,
    total_withdrawn DECIMAL(38, 18) DEFAULT 0,
    
    -- 安全相关
    encrypted_private_key VARCHAR(500),  -- 仅当我们代管时
    is_custodial BOOLEAN DEFAULT FALSE,  -- 是否由我们代管
    
    -- 时间戳
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_synced_at TIMESTAMP,  -- 上次同步链上数据的时间
    
    INDEX idx_user_id (user_id),
    INDEX idx_blockchain_address (blockchain_address),
    INDEX idx_chain (chain_name),
    UNIQUE KEY unique_wallet_per_user (blockchain_address, user_id)
);
```

**关键点：**
- `blockchain_address` 是区块链上的真实地址
- `on_chain_balance` 需要通过区块链RPC定期更新
- `balance_difference` 用于异常检测
- 需要完整的交易历史记录

#### 表3: Transactions (交易记录表) - 审计追踪

```sql
CREATE TABLE transactions (
    -- 主键
    id SERIAL PRIMARY KEY,
    transaction_hash VARCHAR(255) UNIQUE NOT NULL,  -- 区块链交易哈希，例如 0x1234...
    
    -- 用户信息
    user_id INTEGER FOREIGN KEY REFERENCES users(id) NOT NULL,
    wallet_id INTEGER FOREIGN KEY REFERENCES wallets(id) NOT NULL,
    
    -- 交易类型（非常关键）
    transaction_type VARCHAR(50) NOT NULL,  -- DEPOSIT, WITHDRAW, TRANSFER, TRADE, REWARD
    transaction_direction VARCHAR(10),  -- INBOUND (入账), OUTBOUND (出账)
    
    -- 交易金额（使用最高精度）
    amount DECIMAL(38, 18) NOT NULL,  -- 交易金额
    currency VARCHAR(10) NOT NULL,  -- ETH, USDC, USDT, BTC等
    
    -- 手续费相关
    gas_fee DECIMAL(38, 18),  -- 燃气费（以原链的Token计）
    service_fee DECIMAL(38, 18) DEFAULT 0,  -- 我们的服务费
    net_amount DECIMAL(38, 18),  -- 实际到账金额 = amount - gas_fee - service_fee
    
    -- 交易地址
    from_address VARCHAR(255) NOT NULL,  -- 发送方地址
    to_address VARCHAR(255) NOT NULL,   -- 接收方地址
    
    -- 区块链信息
    block_number INTEGER,  -- 区块号
    block_timestamp TIMESTAMP,  -- 区块时间（不是我们的服务器时间）
    confirmation_count INTEGER DEFAULT 0,  -- 确认数
    
    -- 交易状态（精确状态机）
    status VARCHAR(50) NOT NULL DEFAULT 'PENDING',  -- 
        -- PENDING: 待确认（已发送到区块链，等待打包）
        -- CONFIRMING: 确认中（已被打包，等待最终确认）
        -- CONFIRMED: 已确认（已获得足够确认数）
        -- FAILED: 失败（交易被拒或超时）
        -- CANCELLED: 已取消
        -- COMPLETED: 完成
    
    -- 错误处理
    error_message VARCHAR(1000),  -- 如果失败，记录错误信息
    retry_count INTEGER DEFAULT 0,  -- 重试次数
    
    -- 元数据和追踪
    description VARCHAR(500),  -- 交易描述
    metadata JSON,  -- 额外的交易数据
    
    -- 时间追踪
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,  -- 本地创建时间
    executed_at TIMESTAMP,  -- 实际执行时间（链上时间）
    confirmed_at TIMESTAMP,  -- 确认时间
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    -- 索引（用于快速查询）
    INDEX idx_user_id (user_id),
    INDEX idx_wallet_id (wallet_id),
    INDEX idx_transaction_hash (transaction_hash),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at),
    INDEX idx_type_status (transaction_type, status),
    INDEX idx_user_status (user_id, status),
    
    -- 约束
    CONSTRAINT chk_amount_positive CHECK (amount > 0),
    CONSTRAINT chk_gas_fee_non_negative CHECK (gas_fee >= 0)
);
```

**关键点：**
- `transaction_hash` 是区块链上的唯一标识
- `status` 必须精确反映交易的每个阶段
- 必须保存所有的链上数据（block_number, block_timestamp等）
- 用于完整的审计追踪

#### 表4: BlockchainSync (同步状态追踪) - 精确对账

```sql
CREATE TABLE blockchain_sync (
    -- 主键
    id SERIAL PRIMARY KEY,
    
    -- 同步对象
    chain_name VARCHAR(50) NOT NULL,  -- ethereum, bsc, polygon等
    chain_id INTEGER NOT NULL,
    
    -- 区块同步信息
    last_synced_block_number INTEGER,  -- 上次同步的区块号
    current_block_number INTEGER,  -- 当前区块号
    sync_status VARCHAR(50),  -- SYNCING, COMPLETED, FAILED
    
    -- 钱包同步
    contract_address VARCHAR(255),  -- 我们的合约地址
    total_users_synced INTEGER DEFAULT 0,
    total_transactions_synced INTEGER DEFAULT 0,
    
    -- 对账数据
    total_chain_balance DECIMAL(38, 18),  -- 链上总金额
    total_db_balance DECIMAL(38, 18),  -- DB记录的总金额
    balance_mismatch_count INTEGER DEFAULT 0,  -- 余额不匹配的用户数
    
    -- 错误处理
    last_error_message VARCHAR(1000),
    error_count INTEGER DEFAULT 0,
    
    -- 时间追踪
    last_sync_time TIMESTAMP,
    last_sync_duration_seconds INTEGER,  -- 上次同步耗时
    next_sync_time TIMESTAMP,
    
    UNIQUE KEY unique_chain (chain_name, chain_id)
);
```

**关键点：**
- 用于追踪区块链同步进度
- 对账检测（balance_mismatch_count）
- 同步失败处理

#### 表5: UserLevelRules (用户等级规则表) - 业务逻辑

```sql
CREATE TABLE user_level_rules (
    -- 主键
    id SERIAL PRIMARY KEY,
    
    -- 等级定义
    level_name VARCHAR(50) NOT NULL,  -- Bronze, Silver, Gold, Platinum, Diamond
    level_number INTEGER UNIQUE NOT NULL,  -- 1, 2, 3, 4, 5
    
    -- 升级条件（需要满足ALL条件）
    min_deposit_amount DECIMAL(38, 18),  -- 最少存入金额
    min_trading_volume DECIMAL(38, 18),  -- 最少交易量
    min_holding_days INTEGER,  -- 最少持有天数
    
    -- 等级权益
    trading_fee_discount DECIMAL(5, 2),  -- 交易费折扣，例如 0.90 表示打9折
    withdrawal_fee_discount DECIMAL(5, 2),  -- 提现费折扣
    max_daily_withdrawal DECIMAL(38, 18),  -- 最大日提现额度
    referral_commission_rate DECIMAL(5, 4),  -- 推荐返利比例，例如 0.05 表示5%
    
    -- 等级限制
    max_api_calls_per_day INTEGER,  -- API调用限制
    priority_support BOOLEAN DEFAULT FALSE,  -- 优先支持
    
    -- 时间戳
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 示例数据
INSERT INTO user_level_rules VALUES
(1, 'Bronze', 1, 0, 0, 0, 1.0, 1.0, 1000, 0, 100),
(2, 'Silver', 2, 1000, 5000, 30, 0.95, 0.95, 5000, 0.02, 500),
(3, 'Gold', 3, 5000, 25000, 90, 0.90, 0.90, 20000, 0.05, 2000),
(4, 'Platinum', 4, 25000, 100000, 180, 0.85, 0.85, 100000, 0.08, 5000),
(5, 'Diamond', 5, 100000, 500000, 365, 0.80, 0.80, 500000, 0.10, 10000);
```

**关键点：**
- 所有金额必须精确到小数
- 返利比例必须使用4位小数精度
- 所有条件使用AND逻辑（需要全部满足）

#### 表6: DepositTransactions (充值明细表) - 关键字段

```sql
CREATE TABLE deposit_transactions (
    -- 基础信息
    id SERIAL PRIMARY KEY,
    user_id INTEGER FOREIGN KEY REFERENCES users(id) NOT NULL,
    wallet_id INTEGER FOREIGN KEY REFERENCES wallets(id) NOT NULL,
    
    -- 交易详情
    amount DECIMAL(38, 18) NOT NULL,  -- 充值金额
    currency VARCHAR(10) NOT NULL,  -- ETH, USDC, USDT
    
    -- 链上信息
    tx_hash VARCHAR(255) UNIQUE NOT NULL,
    block_number INTEGER,
    confirmation_count INTEGER DEFAULT 0,
    
    -- 状态追踪
    status VARCHAR(50),  -- PENDING, CONFIRMING, CONFIRMED, FAILED
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    confirmed_at TIMESTAMP,
    
    -- 用于余额更新
    balance_updated BOOLEAN DEFAULT FALSE,  -- 是否已更新用户余额
    balance_updated_at TIMESTAMP,
    
    INDEX idx_user_status (user_id, status),
    INDEX idx_tx_hash (tx_hash)
);
```

---

## 第二部分：精确的业务逻辑

### 2.1 用户存款流程（最精确的逻辑）

```python
# services/deposit_service.py

from decimal import Decimal, getcontext
from datetime import datetime
from app.models.user import User
from app.models.wallet import Wallet
from app.models.transaction import Transaction
from app.models.deposit_transaction import DepositTransaction
from app.services.blockchain_service import BlockchainService
from sqlalchemy.orm import Session

# 设置Decimal精度到小数点后18位（支持所有加密货币）
getcontext().prec = 50  # 足够支持 DECIMAL(38, 18)

class DepositService:
    """
    存款服务 - 处理用户充值
    
    流程：
    1. 用户从他们的钱包转账到我们的合约地址
    2. 区块链RPC监听到交易
    3. 我们的服务验证并确认
    4. 更新用户余额
    5. 记录审计追踪
    """
    
    @staticmethod
    def monitor_deposits(db: Session, chain_name: str):
        """
        监听区块链上的新充值
        
        这个函数需要持续运行（通过Celery定时任务）
        """
        blockchain_service = BlockchainService()
        
        # 获取我们的合约地址
        contract_address = blockchain_service.get_contract_address(chain_name)
        
        # 从上次同步的区块开始
        last_sync_block = DepositService._get_last_sync_block(db, chain_name)
        current_block = blockchain_service.get_current_block(chain_name)
        
        # 获取范围内的所有转账事件
        transfer_events = blockchain_service.get_transfer_events(
            chain_name=chain_name,
            to_address=contract_address,
            from_block=last_sync_block,
            to_block=current_block
        )
        
        for event in transfer_events:
            DepositService._process_deposit_event(db, event, chain_name)
        
        # 更新同步状态
        DepositService._update_sync_block(db, chain_name, current_block)
    
    @staticmethod
    def _process_deposit_event(db: Session, event: dict, chain_name: str):
        """
        处理单个充值事件
        
        event结构：
        {
            'from': '0x用户钱包地址',
            'to': '0x我们的合约地址',
            'value': '转账金额',
            'transactionHash': '0x交易哈希',
            'blockNumber': 区块号,
            'logIndex': 日志索引
        }
        """
        
        try:
            # 1. 提取事件信息
            user_wallet_address = event['from'].lower()  # 标准化地址格式
            amount = Decimal(event['value']) / Decimal(10 ** 18)  # 转换为正确的单位
            tx_hash = event['transactionHash']
            block_number = event['blockNumber']
            
            # 2. 检查是否已经处理过这个交易
            existing_tx = db.query(DepositTransaction).filter(
                DepositTransaction.tx_hash == tx_hash
            ).first()
            
            if existing_tx:
                # 已处理，更新确认数
                DepositService._update_confirmation_count(
                    db, existing_tx, block_number, chain_name
                )
                return
            
            # 3. 找到用户
            wallet = db.query(Wallet).filter(
                Wallet.blockchain_address == user_wallet_address,
                Wallet.chain_name == chain_name
            ).first()
            
            if not wallet:
                # 未知的钱包地址，记录但不处理
                print(f"Warning: Unknown wallet address: {user_wallet_address}")
                return
            
            user = db.query(User).filter(User.id == wallet.user_id).first()
            
            if not user or user.status != 'ACTIVE':
                print(f"Warning: Inactive user for wallet: {user_wallet_address}")
                return
            
            # 4. 创建充值交易记录
            deposit_tx = DepositTransaction(
                user_id=user.id,
                wallet_id=wallet.id,
                amount=amount,
                currency=BlockchainService.get_currency(chain_name),
                tx_hash=tx_hash,
                block_number=block_number,
                confirmation_count=0,
                status='PENDING'
            )
            
            db.add(deposit_tx)
            db.commit()
            
            print(f"✅ New deposit recorded: User {user.id}, Amount {amount}, Hash {tx_hash}")
            
        except Exception as e:
            print(f"❌ Error processing deposit event: {str(e)}")
            db.rollback()
    
    @staticmethod
    def _update_confirmation_count(
        db: Session,
        deposit_tx: DepositTransaction,
        current_block: int,
        chain_name: str
    ):
        """
        更新交易的确认数
        
        确认数 = 当前区块 - 交易区块 + 1
        """
        confirmation_count = current_block - deposit_tx.block_number + 1
        
        # 确定需要的最小确认数
        required_confirmations = BlockchainService.get_required_confirmations(chain_name)
        
        # 更新确认数
        deposit_tx.confirmation_count = confirmation_count
        
        # 如果达到足够的确认数，标记为已确认
        if confirmation_count >= required_confirmations and deposit_tx.status == 'PENDING':
            deposit_tx.status = 'CONFIRMED'
            deposit_tx.confirmed_at = datetime.utcnow()
            
            # 更新用户余额
            DepositService._credit_user_balance(db, deposit_tx)
        
        db.commit()
    
    @staticmethod
    def _credit_user_balance(db: Session, deposit_tx: DepositTransaction):
        """
        将充值金额加入用户余额
        
        这是最关键的操作，必须原子性执行
        """
        
        user = db.query(User).filter(User.id == deposit_tx.user_id).first()
        
        # 使用Decimal确保精确计算
        previous_balance = user.current_balance
        
        # 加入充值金额
        user.current_balance += deposit_tx.amount
        user.total_deposited += deposit_tx.amount
        
        # 创建交易记录（用于审计）
        transaction = Transaction(
            transaction_hash=deposit_tx.tx_hash,
            user_id=user.id,
            wallet_id=deposit_tx.wallet_id,
            transaction_type='DEPOSIT',
            transaction_direction='INBOUND',
            amount=deposit_tx.amount,
            currency=deposit_tx.currency,
            status='COMPLETED',
            from_address=db.query(Wallet).filter(
                Wallet.id == deposit_tx.wallet_id
            ).first().blockchain_address,
            to_address=BlockchainService.get_contract_address(
                db.query(Wallet).filter(
                    Wallet.id == deposit_tx.wallet_id
                ).first().chain_name
            ),
            block_number=deposit_tx.block_number,
            block_timestamp=datetime.utcnow(),
            confirmed_at=deposit_tx.confirmed_at,
            net_amount=deposit_tx.amount
        )
        
        db.add(transaction)
        
        # 标记充值交易为已更新
        deposit_tx.balance_updated = True
        deposit_tx.balance_updated_at = datetime.utcnow()
        
        db.commit()
        
        print(f"✅ Balance credited: User {user.id}, "
              f"Previous: {previous_balance}, "
              f"Added: {deposit_tx.amount}, "
              f"New Balance: {user.current_balance}")
```

### 2.2 用户提现流程

```python
# services/withdrawal_service.py

class WithdrawalService:
    """
    提现服务 - 处理用户提现
    
    流程：
    1. 用户请求提现（指定金额和钱包地址）
    2. 验证用户余额充足
    3. 冻结相应金额
    4. 发起链上交易
    5. 监听交易确认
    6. 更新用户余额
    """
    
    @staticmethod
    def initiate_withdrawal(
        db: Session,
        user_id: int,
        amount: Decimal,
        to_address: str,
        chain_name: str
    ) -> dict:
        """
        发起提现请求
        """
        
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            return {"error": "User not found"}
        
        # 转换为Decimal确保精度
        amount = Decimal(str(amount))
        
        # 1. 验证余额
        if user.available_balance < amount:
            return {
                "error": "Insufficient balance",
                "required": float(amount),
                "available": float(user.available_balance)
            }
        
        # 2. 验证地址格式
        if not WithdrawalService._validate_address(to_address, chain_name):
            return {"error": "Invalid withdrawal address"}
        
        # 3. 验证用户等级限制
        user_level = db.query(UserLevelRule).filter(
            UserLevelRule.level_number == user.user_level_id
        ).first()
        
        if amount > user_level.max_daily_withdrawal:
            return {
                "error": "Exceeds daily withdrawal limit",
                "limit": float(user_level.max_daily_withdrawal),
                "requested": float(amount)
            }
        
        # 4. 冻结金额
        user.frozen_balance += amount
        user.available_balance -= amount
        
        # 5. 计算手续费
        withdrawal_fee = WithdrawalService._calculate_fee(
            amount, user_level, chain_name
        )
        
        net_amount = amount - withdrawal_fee
        
        # 6. 创建提现交易记录
        withdrawal_tx = WithdrawalTransaction(
            user_id=user_id,
            amount=amount,
            withdrawal_fee=withdrawal_fee,
            net_amount=net_amount,
            to_address=to_address,
            chain_name=chain_name,
            status='PENDING',
            created_at=datetime.utcnow()
        )
        
        db.add(withdrawal_tx)
        db.commit()
        
        # 7. 发起链上交易
        try:
            tx_hash = BlockchainService.send_transaction(
                to_address=to_address,
                amount=net_amount,
                chain_name=chain_name
            )
            
            withdrawal_tx.tx_hash = tx_hash
            withdrawal_tx.status = 'PROCESSING'
            db.commit()
            
            return {
                "success": True,
                "withdrawal_id": withdrawal_tx.id,
                "tx_hash": tx_hash,
                "amount": float(amount),
                "fee": float(withdrawal_fee),
                "net_amount": float(net_amount)
            }
            
        except Exception as e:
            # 恢复冻结的金额
            user.frozen_balance -= amount
            user.available_balance += amount
            
            withdrawal_tx.status = 'FAILED'
            withdrawal_tx.error_message = str(e)
            db.commit()
            
            return {"error": f"Failed to initiate withdrawal: {str(e)}"}
    
    @staticmethod
    def _calculate_fee(
        amount: Decimal,
        user_level,
        chain_name: str
    ) -> Decimal:
        """
        计算提现手续费
        
        手续费 = 基础手续费 * 等级折扣系数
        """
        
        base_fee_rate = BlockchainService.get_withdrawal_fee_rate(chain_name)
        
        # 应用等级折扣
        final_fee_rate = Decimal(str(base_fee_rate)) * Decimal(str(user_level.withdrawal_fee_discount))
        
        fee = amount * final_fee_rate
        
        return fee
```

---

## 第三部分：精确的余额计算逻辑

### 3.1 用户余额的三个层次

```python
# services/balance_service.py

class BalanceService:
    """
    余额服务 - 精确计算用户账户余额
    
    三个余额层次：
    1. total_balance = sum(所有充值) - sum(所有提现)
    2. current_balance = total_balance（数据库记录）
    3. available_balance = current_balance - frozen_balance（可用于提现）
    """
    
    @staticmethod
    def calculate_user_balance(db: Session, user_id: int) -> dict:
        """
        精确计算用户的余额
        
        这个函数用于:
        - 用户查询余额
        - 系统对账
        - 异常检测
        """
        
        user = db.query(User).filter(User.id == user_id).first()
        
        if not user:
            return {"error": "User not found"}
        
        # 1. 从确认的充值中计算
        confirmed_deposits = db.query(func.sum(DepositTransaction.amount)).filter(
            DepositTransaction.user_id == user_id,
            DepositTransaction.status == 'CONFIRMED',
            DepositTransaction.balance_updated == True
        ).scalar() or 0
        
        # 2. 从确认的提现中计算
        confirmed_withdrawals = db.query(func.sum(WithdrawalTransaction.amount)).filter(
            WithdrawalTransaction.user_id == user_id,
            WithdrawalTransaction.status == 'COMPLETED'
        ).scalar() or 0
        
        # 3. 计算当前余额
        calculated_balance = Decimal(str(confirmed_deposits)) - Decimal(str(confirmed_withdrawals))
        
        # 4. 比较数据库记录的余额和计算结果
        db_balance = user.current_balance
        balance_variance = abs(calculated_balance - db_balance)
        
        # 5. 检测异常
        variance_threshold = Decimal('0.0000000001')  # 10^-10，非常小的差异
        
        if balance_variance > variance_threshold:
            print(f"⚠️ Balance Variance detected for user {user_id}:")
            print(f"   Calculated: {calculated_balance}")
            print(f"   DB Record: {db_balance}")
            print(f"   Variance: {balance_variance}")
            # 这里需要人工审查
        
        # 获取冻结的金额
        pending_withdrawals = db.query(func.sum(WithdrawalTransaction.amount)).filter(
            WithdrawalTransaction.user_id == user_id,
            WithdrawalTransaction.status.in_(['PENDING', 'PROCESSING'])
        ).scalar() or 0
        
        frozen_balance = Decimal(str(pending_withdrawals))
        available_balance = calculated_balance - frozen_balance
        
        return {
            "user_id": user_id,
            "total_deposited": float(confirmed_deposits),
            "total_withdrawn": float(confirmed_withdrawals),
            "current_balance": float(calculated_balance),
            "frozen_balance": float(frozen_balance),
            "available_balance": float(available_balance),
            "balance_variance": float(balance_variance),
            "is_accurate": balance_variance <= variance_threshold
        }
    
    @staticmethod
    def reconcile_all_balances(db: Session) -> dict:
        """
        对账所有用户余额
        
        这个函数应该定期运行（每小时或每天一次）
        """
        
        users = db.query(User).all()
        
        reconciliation_report = {
            "total_users": len(users),
            "accurate_users": 0,
            "users_with_variance": [],
            "total_variance": Decimal('0')
        }
        
        for user in users:
            balance_info = BalanceService.calculate_user_balance(db, user.id)
            
            variance = Decimal(str(balance_info.get('balance_variance', 0)))
            
            if balance_info['is_accurate']:
                reconciliation_report['accurate_users'] += 1
            else:
                reconciliation_report['users_with_variance'].append({
                    "user_id": user.id,
                    "variance": float(variance),
                    "db_balance": float(balance_info['current_balance']),
                    "calculated_balance": float(balance_info['current_balance'] - variance)
                })
                reconciliation_report['total_variance'] += variance
        
        return reconciliation_report
```

---

## 第四部分：API对接与区块链交互

### 4.1 区块链服务层

```python
# services/blockchain_service.py

from web3 import Web3
import requests
from decimal import Decimal

class BlockchainService:
    """
    区块链服务 - 与区块链交互
    
    支持的链：
    - Ethereum (chain_id: 1)
    - BSC (chain_id: 56)
    - Polygon (chain_id: 137)
    - Arbitrum (chain_id: 42161)
    - Solana (chain_id: 101)
    """
    
    # 配置不同的链
    CHAIN_CONFIG = {
        'ethereum': {
            'rpc_url': 'https://eth-mainnet.g.alchemy.com/v2/{API_KEY}',
            'chain_id': 1,
            'contract_address': '0x8ba1f109551bD432803012645Ac136ddd64DBA72',
            'required_confirmations': 12,
            'currency': 'ETH',
            'explorer': 'https://etherscan.io'
        },
        'bsc': {
            'rpc_url': 'https://bsc-dataseed.alchemy.com:443/v2/{API_KEY}',
            'chain_id': 56,
            'contract_address': '0x...自己的BSC合约地址',
            'required_confirmations': 20,
            'currency': 'BNB',
            'explorer': 'https://bscscan.com'
        },
        'polygon': {
            'rpc_url': 'https://polygon-mainnet.g.alchemy.com/v2/{API_KEY}',
            'chain_id': 137,
            'contract_address': '0x...自己的Polygon合约地址',
            'required_confirmations': 128,
            'currency': 'MATIC',
            'explorer': 'https://polygonscan.com'
        },
        'arbitrum': {
            'rpc_url': 'https://arb-mainnet.g.alchemy.com/v2/{API_KEY}',
            'chain_id': 42161,
            'contract_address': '0x...自己的Arbitrum合约地址',
            'required_confirmations': 1,
            'currency': 'ETH',
            'explorer': 'https://arbiscan.io'
        }
    }
    
    @staticmethod
    def get_rpc_client(chain_name: str):
        """获取Web3客户端"""
        config = BlockchainService.CHAIN_CONFIG[chain_name]
        rpc_url = config['rpc_url'].format(API_KEY=os.getenv(f'{chain_name.upper()}_ALCHEMY_KEY'))
        return Web3(Web3.HTTPProvider(rpc_url))
    
    @staticmethod
    def get_transfer_events(
        chain_name: str,
        to_address: str,
        from_block: int,
        to_block: int,
        token_contract: str = None
    ) -> list:
        """
        获取区块链上的转账事件
        
        对于ETH直接转账：使用log_getTransactionByHash
        对于ERC20转账：使用Transfer事件过滤
        """
        
        w3 = BlockchainService.get_rpc_client(chain_name)
        to_address = Web3.to_checksum_address(to_address)
        
        if token_contract:
            # ERC20转账
            contract_abi = [...ERC20 ABI...]  # 标准ERC20 ABI
            contract = w3.eth.contract(
                address=Web3.to_checksum_address(token_contract),
                abi=contract_abi
            )
            
            events = contract.events.Transfer.getLogs(
                filters={'to': to_address},
                from_block=from_block,
                to_block=to_block
            )
            
            return [event['args'] for event in events]
        else:
            # 原生币（ETH/BNB/MATIC等）转账
            events = w3.eth.get_logs({
                'to': to_address,
                'from_block': from_block,
                'to_block': to_block
            })
            
            return events
    
    @staticmethod
    def send_transaction(
        to_address: str,
        amount: Decimal,
        chain_name: str,
        private_key: str
    ) -> str:
        """
        发送链上交易
        """
        
        w3 = BlockchainService.get_rpc_client(chain_name)
        config = BlockchainService.CHAIN_CONFIG[chain_name]
        
        # 准备交易
        account = w3.eth.account.from_key(private_key)
        to_address = Web3.to_checksum_address(to_address)
        
        # 转换金额（乘以10^18）
        amount_wei = int(amount * Decimal(10 ** 18))
        
        # 获取nonce
        nonce = w3.eth.get_transaction_count(account.address)
        
        # 获取gas价格
        gas_price = w3.eth.gas_price
        
        # 构建交易
        tx = {
            'nonce': nonce,
            'to': to_address,
            'value': amount_wei,
            'gas': 21000,  # 标准转账
            'gasPrice': gas_price,
            'chainId': config['chain_id']
        }
        
        # 签名交易
        signed_tx = w3.eth.account.sign_transaction(tx, private_key)
        
        # 发送交易
        tx_hash = w3.eth.send_raw_transaction(signed_tx.rawTransaction)
        
        return tx_hash.hex()
    
    @staticmethod
    def get_transaction_receipt(chain_name: str, tx_hash: str) -> dict:
        """
        获取交易收据
        """
        
        w3 = BlockchainService.get_rpc_client(chain_name)
        
        receipt = w3.eth.get_transaction_receipt(tx_hash)
        
        if receipt:
            return {
                'block_number': receipt['blockNumber'],
                'block_hash': receipt['blockHash'].hex(),
                'gas_used': receipt['gasUsed'],
                'status': receipt['status'],  # 1=成功, 0=失败
                'transaction_fee': Decimal(receipt['gasUsed']) * Decimal(receipt.get('gasPrice', 0)) / Decimal(10**18)
            }
        else:
            return None
    
    @staticmethod
    def verify_transaction(chain_name: str, tx_hash: str, from_address: str, to_address: str, amount: Decimal) -> bool:
        """
        验证交易
        
        检查：
        1. 交易存在
        2. 交易已确认
        3. from地址正确
        4. to地址正确
        5. 金额正确
        """
        
        w3 = BlockchainService.get_rpc_client(chain_name)
        config = BlockchainService.CHAIN_CONFIG[chain_name]
        
        tx = w3.eth.get_transaction(tx_hash)
        
        if not tx:
            return False, "Transaction not found"
        
        # 检查地址
        if tx['to'].lower() != Web3.to_checksum_address(to_address).lower():
            return False, "To address mismatch"
        
        if tx['from'].lower() != Web3.to_checksum_address(from_address).lower():
            return False, "From address mismatch"
        
        # 检查金额
        tx_amount = Decimal(tx['value']) / Decimal(10 ** 18)
        if tx_amount != amount:
            return False, f"Amount mismatch: {tx_amount} vs {amount}"
        
        # 检查确认数
        current_block = w3.eth.block_number
        tx_block = tx['blockNumber']
        confirmations = current_block - tx_block
        
        if confirmations < config['required_confirmations']:
            return False, f"Insufficient confirmations: {confirmations}"
        
        return True, "Valid"
```

---

## 第五部分：必须的数据校验和安全机制

### 5.1 关键数据校验

```python
# utils/validators.py

from decimal import Decimal
import re

class CryptoValidators:
    """加密货币数据校验"""
    
    @staticmethod
    def validate_ethereum_address(address: str) -> bool:
        """验证以太坊地址格式"""
        if not address or len(address) != 42:
            return False
        if not address.startswith('0x'):
            return False
        try:
            int(address, 16)
            return True
        except ValueError:
            return False
    
    @staticmethod
    def validate_amount(amount: Decimal, min_amount: Decimal = Decimal('0.00000001'), max_amount: Decimal = Decimal('999999999')) -> bool:
        """验证金额"""
        try:
            amount_dec = Decimal(str(amount))
            return min_amount <= amount_dec <= max_amount
        except:
            return False
    
    @staticmethod
    def validate_tx_hash(tx_hash: str, chain_name: str) -> bool:
        """验证交易哈希"""
        if chain_name == 'solana':
            # Solana使用Base58编码
            return len(tx_hash) == 88
        else:
            # EVM链使用十六进制
            return tx_hash.startswith('0x') and len(tx_hash) == 66 and all(c in '0123456789abcdefABCDEF' for c in tx_hash[2:])
    
    @staticmethod
    def validate_currency(currency: str, chain_name: str) -> bool:
        """验证币种是否对应链"""
        mapping = {
            'ethereum': ['ETH', 'USDC', 'USDT', 'DAI'],
            'bsc': ['BNB', 'USDC', 'USDT', 'BUSD'],
            'polygon': ['MATIC', 'USDC', 'USDT'],
            'arbitrum': ['ETH', 'USDC', 'USDT'],
        }
        return currency in mapping.get(chain_name, [])
```

### 5.2 审计追踪

```python
# services/audit_service.py

class AuditService:
    """
    审计服务 - 记录所有关键操作
    
    必须记录的操作：
    - 用户充值/提现
    - 余额变化
    - 权限变化
    - 管理员操作
    - API调用
    """
    
    @staticmethod
    def log_balance_change(
        db: Session,
        user_id: int,
        old_balance: Decimal,
        new_balance: Decimal,
        reason: str,
        tx_hash: str = None,
        admin_id: int = None
    ):
        """记录余额变化"""
        
        audit_log = AuditLog(
            user_id=user_id,
            action='BALANCE_CHANGE',
            old_value=str(old_balance),
            new_value=str(new_balance),
            reason=reason,
            tx_hash=tx_hash,
            admin_id=admin_id,
            timestamp=datetime.utcnow(),
            ip_address=get_client_ip(),
            user_agent=get_user_agent()
        )
        
        db.add(audit_log)
        db.commit()
```

---

## 总结：系统的精确性保证

### ✅ 确保精确性的关键措施

1. **使用DECIMAL(38, 18)** - 精确到小数点后18位
2. **区块链验证** - 所有充值必须在区块链上确认
3. **余额对账** - 定期与链上数据对比
4. **交易哈希追踪** - 每笔交易都有唯一的tx_hash
5. **确认数检查** - 等待足够的区块确认
6. **审计日志** - 所有变化都被记录
7. **异常检测** - 自动检测余额不匹配

### 🔒 安全机制

1. **原子交易** - 余额更新必须原子性
2. **冻结机制** - 未完成的操作冻结金额
3. **权限控制** - 管理员操作需要审批
4. **API密钥加密** - 所有敏感信息加密存储
5. **速率限制** - 防止同时处理相同资金

### 📊 数据完整性

1. **三层余额计算** - 确保余额准确
2. **完整的审计追踪** - 回溯任何变化
3. **区块链不可变性** - 链上数据作为最终真实来源
4. **定期对账** - 检测任何异常

这样的设计确保了您的系统可以：
- ✅ 精确处理真实加密货币
- ✅ 完整记录所有交易
- ✅ 防止资金双花
- ✅ 支持审计和合规
- ✅ 扩展到多个区块链
