# CryptoVault Pro 企业级加密资产管理平台

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)
![FastAPI](https://img.shields.io/badge/fastapi-0.104.1-green.svg)
![React](https://img.shields.io/badge/react-18.2.0-blue.svg)

CryptoVault Pro 是一个功能全面的企业级加密资产管理平台，提供用户管理、认证系统、管理员面板和实时数据分析等功能。

## 功能特性

- 🔐 **用户认证系统** - 注册、登录、双因素认证、密码重置
- 👤 **用户管理** - 个人资料、等级系统、推荐机制
- 🛡️ **管理员面板** - 用户管理、KYC审批、审计日志
- 📊 **实时数据分析** - 仪表板、图表、统计信息
- 🌐 **国际化支持** - 多语言切换及格式化功能
- 📱 **响应式设计** - 支持桌面和移动设备
- 🛠️ **完整的开发工具** - Docker支持、测试套件、CI/CD
- ⚡ **实时数据更新** - 通过WebSocket实现实时通信与数据同步
- 🛡️ **完整错误处理机制** - 包含自定义错误类型、全局异常捕获和用户友好提示
- 📈 **性能监控与优化** - 涵盖页面加载、资源使用、内存和长任务监控
- 🔒 **安全加固措施** - 实现CSRF保护、输入验证、安全存储等安全机制

## 技术栈

### 后端
- Python 3.9+
- FastAPI (高性能API框架)
- PostgreSQL (主数据库)
- Redis (缓存和会话)
- Celery (任务队列)
- Web3.py (区块链交互)
- Docker (容器化部署)

### 前端
- React 18+
- TypeScript
- Redux Toolkit (状态管理)
- React Router (路由)
- Recharts (数据可视化)
- Tailwind CSS (样式)
- WebSocket (实时通信)


## 快速开始

### 开发环境

```bash
# 克隆仓库
git clone <repository-url>
cd cryptovault-pro

# 启动开发环境
docker-compose up -d

# 访问应用
# 前端: http://localhost:3000
# API文档: http://localhost:8000/docs
```

### 直接运行系统

```bash
# 在Windows上运行
start_system.bat

# 或直接运行Python脚本
python start_system.py
```

### 生产环境部署

```bash
# 构建并启动生产环境
./scripts/init_prod.sh

# 或在Windows上
scripts\init_prod.bat

# 访问应用
# 前端: https://localhost
# API文档: https://localhost/docs
```

## 数据库设计

系统包含19个核心表：
1. users - 用户表
2. admins - 管理员表
3. user_levels - 用户等级表
4. permissions - 权限表
5. wallets - 钱包表
6. transactions - 交易表
7. tokens - 代币表
8. orders - 订单表
9. portfolios - 投资组合表
10. portfolio_items - 投资组合项目表
11. watchlists - 自选列表表
12. watchlist_items - 自选列表项目表
13. notifications - 通知表
14. audit_logs - 审计日志表
15. api_keys - API密钥表
16. system_settings - 系统设置表
17. price_histories - 价格历史表
18. wallet_addresses - 钱包地址表
19. wallet_transactions - 钱包交易表

## 环境变量

### 后端环境变量

创建 `enterprise_backend/.env` 文件:

```env
# 应用配置
APP_NAME=CryptoVault Pro Enterprise
DEBUG=False

# 数据库配置
DATABASE_URL=postgresql://cryptovault_user:password@localhost:5432/cryptovault_enterprise

# JWT配置
JWT_SECRET_KEY=your-super-secret-jwt-key-change-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# 安全配置
PASSWORD_MIN_LENGTH=8

# Redis配置
REDIS_URL=redis://localhost:6379/0
```

### 前端环境变量

创建 `enterprise_frontend/.env` 文件:

```env
# API基础URL
REACT_APP_API_BASE_URL=http://localhost:8000/api/v1
```

## API文档

启动后端服务后，可以访问以下API文档:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API端点

系统提供88个API端点，包括：

### 认证相关
- POST /api/v1/auth/login - 用户登录
- POST /api/v1/auth/register - 用户注册
- POST /api/v1/auth/refresh - 刷新令牌
- POST /api/v1/auth/logout - 用户登出

### 用户管理
- GET /api/v1/users/profile - 获取用户资料
- PUT /api/v1/users/profile - 更新用户资料
- PUT /api/v1/users/password - 修改密码
- DELETE /api/v1/users/profile - 删除账户

### 钱包管理
- GET /api/v1/wallets - 获取钱包列表
- POST /api/v1/wallets - 创建钱包
- GET /api/v1/wallets/{id} - 获取特定钱包
- PUT /api/v1/wallets/{id} - 更新钱包
- DELETE /api/v1/wallets/{id} - 删除钱包

### 交易处理
- GET /api/v1/transactions - 获取交易列表
- POST /api/v1/transactions - 创建交易
- GET /api/v1/transactions/{id} - 获取特定交易
- PUT /api/v1/transactions/{id} - 更新交易
- DELETE /api/v1/transactions/{id} - 删除交易

### 区块链集成
- GET /api/v1/blockchain/balance - 查询余额
- POST /api/v1/blockchain/withdraw - 提现申请
- GET /api/v1/blockchain/transactions - 查看交易
- POST /api/v1/blockchain/reconcile - 系统对账

### 投资组合
- GET /api/v1/portfolio - 获取投资组合列表
- POST /api/v1/portfolio - 创建投资组合
- GET /api/v1/portfolio/{id} - 获取特定投资组合
- PUT /api/v1/portfolio/{id} - 更新投资组合
- DELETE /api/v1/portfolio/{id} - 删除投资组合

### 市场数据
- GET /api/v1/market/tokens - 获取代币市场数据
- GET /api/v1/market/tokens/{id}/price-history - 获取价格历史
- GET /api/v1/market/overview - 获取市场概览
- GET /api/v1/market/trending - 获取热门代币

### 管理员功能
- GET /api/v1/admin/users - 获取用户列表
- GET /api/v1/admin/users/{id} - 获取特定用户
- PUT /api/v1/admin/users/{id} - 更新用户
- DELETE /api/v1/admin/users/{id} - 删除用户
- GET /api/v1/admin/transactions - 获取所有交易
- GET /api/v1/admin/analytics - 获取分析数据


## 部署架构

### 开发环境
使用docker-compose.yml定义的多容器架构：
- PostgreSQL数据库
- Redis缓存
- FastAPI后端
- React前端
- Nginx反向代理

### 生产环境
使用docker-compose.prod.yml定义的高可用架构：
- PostgreSQL主从复制
- Redis集群
- 多实例FastAPI后端
- 多实例React前端
- Nginx负载均衡
- SSL终端
- Celery任务队列



## 性能优化

1. **数据库索引**: 为常用查询字段添加索引
2. **Redis缓存**: 缓存热点数据
3. **数据库连接池**: 优化数据库连接
4. **异步处理**: 使用Celery处理耗时任务
5. **CDN支持**: 静态资源CDN加速
6. **Gzip压缩**: 减少网络传输大小

## 贡献指南

1. Fork项目
2. 创建功能分支
3. 提交更改
4. 发起Pull Request

## 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 联系方式

项目维护者 - [@yourusername](https://github.com/yourusername)

项目链接: [https://github.com/yourusername/cryptovault-pro](https://github.com/yourusername/cryptovault-pro)