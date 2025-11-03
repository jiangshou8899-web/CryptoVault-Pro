-- CryptoVault Pro 数据库初始化脚本

-- 创建用户等级表
CREATE TABLE IF NOT EXISTS user_levels (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    level INTEGER NOT NULL DEFAULT 0,
    description TEXT,
    min_trading_volume DECIMAL(20,8) DEFAULT 0,
    min_account_age_days INTEGER DEFAULT 0,
    min_verification_level INTEGER DEFAULT 0,
    daily_withdrawal_limit DECIMAL(20,8) DEFAULT 0,
    daily_trading_limit DECIMAL(20,8) DEFAULT 0,
    transaction_fee_discount DECIMAL(5,4) DEFAULT 1.0000,
    priority_support BOOLEAN DEFAULT FALSE,
    exclusive_features TEXT,
    referral_bonus_rate DECIMAL(5,4) DEFAULT 0.0000,
    color_code VARCHAR(7),
    icon_url TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建用户表
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(20) UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    real_name VARCHAR(100),
    avatar_url TEXT,
    bio VARCHAR(500),
    email_verified BOOLEAN DEFAULT FALSE,
    phone_verified BOOLEAN DEFAULT FALSE,
    kyc_status VARCHAR(20) DEFAULT 'PENDING',
    kyc_level INTEGER DEFAULT 1,
    user_level_id INTEGER REFERENCES user_levels(id),
    vip_level INTEGER DEFAULT 0,
    membership_start_date TIMESTAMP,
    membership_expire_date TIMESTAMP,
    total_trading_volume DECIMAL(20,8) DEFAULT 0,
    total_transactions INTEGER DEFAULT 0,
    account_balance DECIMAL(20,8) DEFAULT 0,
    frozen_balance DECIMAL(20,8) DEFAULT 0,
    two_fa_enabled BOOLEAN DEFAULT FALSE,
    two_fa_secret VARCHAR(255),
    security_questions VARCHAR(500),
    security_answers_hash VARCHAR(500),
    referral_code VARCHAR(50) UNIQUE,
    referred_by_id INTEGER REFERENCES users(id),
    referral_count INTEGER DEFAULT 0,
    referral_rewards DECIMAL(20,8) DEFAULT 0,
    status VARCHAR(20) DEFAULT 'ACTIVE',
    is_banned BOOLEAN DEFAULT FALSE,
    ban_reason VARCHAR(500),
    ban_until TIMESTAMP,
    last_login_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建管理员表
CREATE TABLE IF NOT EXISTS admins (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) NOT NULL,
    admin_level VARCHAR(20) NOT NULL,
    permissions TEXT,
    total_operations INTEGER DEFAULT 0,
    last_operation_at TIMESTAMP,
    can_approve_kyc BOOLEAN DEFAULT FALSE,
    can_approve_payments BOOLEAN DEFAULT FALSE,
    can_ban_users BOOLEAN DEFAULT FALSE,
    can_manage_admins BOOLEAN DEFAULT FALSE,
    can_view_analytics BOOLEAN DEFAULT FALSE,
    department VARCHAR(100),
    manager_id INTEGER REFERENCES admins(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建交易表
CREATE TABLE IF NOT EXISTS transactions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) NOT NULL,
    transaction_type VARCHAR(20) NOT NULL,
    status VARCHAR(20) DEFAULT 'PENDING',
    amount DECIMAL(20,8) NOT NULL,
    fee DECIMAL(20,8) DEFAULT 0,
    currency VARCHAR(10) DEFAULT 'USD',
    from_address TEXT,
    to_address TEXT,
    transaction_hash TEXT,
    processed_at TIMESTAMP,
    confirmed_at TIMESTAMP,
    description TEXT,
    metadata TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建钱包表
CREATE TABLE IF NOT EXISTS wallets (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) NOT NULL,
    currency VARCHAR(10) NOT NULL,
    address TEXT NOT NULL,
    balance DECIMAL(20,8) DEFAULT 0,
    frozen_balance DECIMAL(20,8) DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    is_primary BOOLEAN DEFAULT FALSE,
    label VARCHAR(100),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建通知表
CREATE TABLE IF NOT EXISTS notifications (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) NOT NULL,
    notification_type VARCHAR(20) NOT NULL,
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    is_read BOOLEAN DEFAULT FALSE,
    is_important BOOLEAN DEFAULT FALSE,
    send_email BOOLEAN DEFAULT FALSE,
    send_sms BOOLEAN DEFAULT FALSE,
    send_in_app BOOLEAN DEFAULT TRUE,
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    read_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建权限表
CREATE TABLE IF NOT EXISTS permissions (
    id SERIAL PRIMARY KEY,
    resource VARCHAR(50) NOT NULL,
    action VARCHAR(50) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建审计日志表
CREATE TABLE IF NOT EXISTS audit_logs (
    id SERIAL PRIMARY KEY,
    admin_id INTEGER REFERENCES admins(id),
    action VARCHAR(100) NOT NULL,
    target_user_id INTEGER REFERENCES users(id),
    changes TEXT,
    ip_address VARCHAR(45),
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 插入初始用户等级数据
INSERT INTO user_levels (name, level, description, daily_withdrawal_limit, daily_trading_limit, transaction_fee_discount, priority_support, referral_bonus_rate) VALUES
    ('青铜会员', 0, '基础会员等级', 10000, 50000, 1.0000, FALSE, 0.0100),
    ('白银会员', 1, '初级会员等级，需要交易量达到10万', 50000, 200000, 0.9500, FALSE, 0.0200),
    ('黄金会员', 2, '中级会员等级，需要交易量达到50万', 200000, 1000000, 0.9000, TRUE, 0.0300),
    ('铂金会员', 3, '高级会员等级，需要交易量达到200万', 1000000, 5000000, 0.8500, TRUE, 0.0400),
    ('钻石会员', 4, '顶级会员等级，需要交易量达到1000万', 5000000, 20000000, 0.8000, TRUE, 0.0500)
ON CONFLICT DO NOTHING;

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_status ON users(status);
CREATE INDEX IF NOT EXISTS idx_transactions_user_id ON transactions(user_id);
CREATE INDEX IF NOT EXISTS idx_transactions_status ON transactions(status);
CREATE INDEX IF NOT EXISTS idx_wallets_user_id ON wallets(user_id);
CREATE INDEX IF NOT EXISTS idx_wallets_currency ON wallets(currency);
CREATE INDEX IF NOT EXISTS idx_notifications_user_id ON notifications(user_id);
CREATE INDEX IF NOT EXISTS idx_notifications_is_read ON notifications(is_read);
CREATE INDEX IF NOT EXISTS idx_audit_logs_admin_id ON audit_logs(admin_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_action ON audit_logs(action);