# 通义灵码AI Agent专用指令文档
## CryptoVault Pro 企业级系统生成指南

---

## 第一部分：系统全景指令

### 👉 复制以下指令到通义灵码，让Agent一键生成完整系统

```
@CryptoVault-Enterprise-Management-System.md @CryptoVault-Complete-Code.md @API-Services-Complete-Guide.md

请使用Agent模式为CryptoVault Pro生成完整的企业级系统。

【第一阶段：数据库和模型层】
1. 使用SQLAlchemy创建所有数据库模型：
   - User (用户表 + 所有字段)
   - Admin (管理员表 + 权限管理)
   - UserLevel (等级表)
   - Permission (权限表)
   - AuditLog (审计日志)
   - Transaction (交易记录)

2. 为每个模型生成：
   - 完整的字段定义
   - 验证器和约束
   - 关系和外键
   - 索引优化

【第二阶段：认证和安全】
1. 生成密码加密系统：
   - bcrypt密码哈希
   - 密码强度验证
   - 临时密码生成

2. 生成JWT认证系统：
   - Access Token生成和验证
   - Refresh Token管理
   - Token过期处理
   - 2FA双因素认证

3. 生成OAuth2流程：
   - 钱包连接认证
   - 签名验证
   - 会话管理

【第三阶段：API端点（FastAPI）】
1. 认证端点 (/api/v1/auth/):
   - POST /register - 用户注册
   - POST /login - 用户登录
   - POST /refresh - Token刷新
   - POST /logout - 用户登出
   - POST /forgot-password - 忘记密码
   - POST /verify-email - 邮箱验证
   - POST /2fa/setup - 2FA设置

2. 用户端点 (/api/v1/users/):
   - GET /profile - 获取个人资料
   - PUT /profile - 更新个人资料
   - GET /level - 获取用户等级
   - GET /transactions - 获取交易历史
   - GET /referrals - 获取推荐数据
   - POST /upgrade-vip - VIP升级
   - GET /wallets - 获取钱包列表

3. 管理员端点 (/api/v1/admin/):
   - GET /dashboard - 管理员仪表板
   - GET /users - 用户列表（带分页和搜索）
   - POST /users/{user_id}/ban - 禁用用户
   - POST /users/{user_id}/verify-kyc - KYC审批
   - GET /audit-logs - 审计日志
   - POST /create-admin - 创建管理员
   - GET /analytics - 分析数据
   - POST /announcements - 发布公告

4. 交易端点 (/api/v1/trading/):
   - GET /price - 获取价格
   - GET /quote - 获取报价
   - POST /trade - 执行交易
   - GET /history - 交易历史

【第四阶段：用户等级和收费系统】
1. 等级管理：
   - 自动计算用户等级
   - 等级升级和降级逻辑
   - VIP会员系统
   - 等级权益管理

2. 收费系统：
   - 订阅制收费
   - 手续费返现
   - 推荐返利系统
   - 支付处理

【第五阶段：管理员系统】
1. 权限管理：
   - 基于角色的访问控制 (RBAC)
   - 权限验证装饰器
   - 权限检查中间件

2. 管理员功能：
   - 用户管理（增删改查、禁用）
   - KYC审批流程
   - 交易审批
   - 系统监控

3. 审计系统：
   - 所有操作日志记录
   - 修改历史追踪
   - IP和设备记录

【第六阶段：前端页面（React+TypeScript）】
1. 认证页面：
   - /login - 登录页面（专业设计）
   - /register - 注册页面（表单验证）
   - /forgot-password - 忘记密码页面
   - /2fa - 2FA验证页面

2. 用户页面：
   - /dashboard - 仪表板（数据可视化）
   - /profile - 个人资料
   - /wallets - 钱包管理
   - /trading - 交易页面
   - /history - 交易历史
   - /referrals - 推荐管理
   - /level - 等级和权益

3. 管理员页面：
   - /admin/dashboard - 管理员仪表板
   - /admin/users - 用户管理列表
   - /admin/kyc - KYC审批
   - /admin/transactions - 交易审批
   - /admin/audit-logs - 审计日志
   - /admin/analytics - 数据分析
   - /admin/settings - 系统设置

4. 共通组件：
   - 顶部导航栏（含用户菜单）
   - 侧边栏（含权限控制）
   - 数据表格（分页、搜索、排序）
   - 图表组件（Recharts）
   - 模态框和通知
   - 表单组件（验证、错误提示）

【第七阶段：UI/UX优化】
1. 视觉设计：
   - 专业的颜色方案
   - 一致的间距和排版
   - 响应式布局（移动友好）
   - 深色主题支持

2. 用户体验：
   - 加载状态提示
   - 错误处理和反馈
   - 成功提示
   - 确认对话框

3. 可访问性：
   - 适当的对比度
   - 键盘导航支持
   - 屏幕阅读器兼容

【第八阶段：测试和质量保证】
1. 后端测试：
   - 单元测试（pytest）
   - API集成测试
   - 数据库测试

2. 前端测试：
   - 组件测试（React Testing Library）
   - 集成测试

【第九阶段：部署配置】
1. Docker化：
   - Dockerfile（后端）
   - docker-compose.yml
   - 环境变量配置

2. 数据库初始化：
   - 创建所有表
   - 初始化基础数据
   - 创建索引

3. 生成文档：
   - API文档（Swagger/OpenAPI）
   - 用户手册
   - 管理员指南
   - 部署指南

【质量检查清单】
- [ ] 所有API端点都已实现
- [ ] 所有前端页面都已创建
- [ ] 所有测试都通过
- [ ] 没有TypeScript错误
- [ ] 没有Python lint错误
- [ ] 数据库迁移成功
- [ ] 所有权限检查已实现
- [ ] 审计日志完整记录
- [ ] UI在不同设备上看起来专业
- [ ] 文档完整清晰

【最终验证】
请确保：
1. 用户可以注册和登录
2. 不同等级的用户有不同的权限
3. 管理员可以管理所有用户
4. 所有操作都被记录在审计日志中
5. UI看起来专业和现代
6. 系统可以立即部署到生产环境

开始执行！
```

---

## 第二部分：分阶段指令

### 如果你想分阶段执行，使用以下指令：

#### 第1步：只生成数据库

```
@CryptoVault-Enterprise-Management-System.md

请使用Agent为CryptoVault生成数据库层。具体要求：

1. 使用SQLAlchemy ORM创建所有模型文件
2. 生成数据库迁移脚本（Alembic）
3. 创建初始化脚本，包括：
   - 创建所有表
   - 插入初始用户等级数据
   - 插入初始权限数据
   - 创建演示管理员账户

4. 为每个表生成：
   - 所有字段和数据类型
   - 所有验证器
   - 所有索引
   - 外键关系

5. 生成数据库连接工具
6. 生成数据库备份脚本

文件结构应该是：
models/
├── base.py
├── user.py
├── admin.py
├── transaction.py
├── audit.py
└── __init__.py

migrations/
├── env.py
├── script.py.mako
└── versions/
    └── initial_schema.py

database.py (连接管理)
init_db.py (初始化脚本)
```

#### 第2步：只生成认证系统

```
@CryptoVault-Enterprise-Management-System.md

请为CryptoVault生成完整的认证系统：

1. 密码管理模块：
   - bcrypt密码哈希
   - 密码验证
   - 临时密码生成
   - 密码强度检查

2. JWT认证：
   - Token生成
   - Token验证
   - Token刷新
   - Token黑名单（可选）

3. 2FA系统：
   - 2FA设置流程
   - 2FA验证
   - 备用码生成

4. 认证API端点：
   - /register (注册)
   - /login (登录)
   - /verify-email (邮箱验证)
   - /forgot-password (忘记密码)
   - /2fa/setup (2FA设置)
   - /2fa/verify (2FA验证)
   - /refresh (Token刷新)
   - /logout (登出)

5. 认证中间件：
   - 请求验证中间件
   - 权限检查中间件

所有代码应该包含完整的错误处理和日志记录。
```

#### 第3步：只生成管理员系统

```
@CryptoVault-Enterprise-Management-System.md

请为CryptoVault生成管理员系统：

1. 管理员模型和权限系统
2. RBAC（基于角色的访问控制）
3. 管理员API端点：
   - 用户管理
   - KYC审批
   - 交易审批
   - 系统监控
   - 统计分析

4. 审计日志系统：
   - 记录所有管理员操作
   - 变更追踪
   - 日志查询

5. 管理员权限装饰器：
   - require_admin()
   - require_permission()
   - log_action()

生成的代码应该能立即在FastAPI应用中使用。
```

#### 第4步：只生成前端页面

```
@CryptoVault-Enterprise-Management-System.md

请为CryptoVault生成所有前端页面（React+TypeScript）：

使用以下库：
- React 18+
- React Router v6
- Styled Components (样式)
- Axios (HTTP请求)
- React Query (数据缓存)
- Recharts (数据可视化)
- React Hook Form (表单管理)

页面列表：
1. 认证页面：
   - Login.tsx
   - Register.tsx
   - ForgotPassword.tsx
   - TwoFASetup.tsx

2. 用户页面：
   - Dashboard.tsx
   - Profile.tsx
   - Wallets.tsx
   - Trading.tsx
   - TransactionHistory.tsx
   - Referrals.tsx
   - UserLevel.tsx

3. 管理员页面：
   - AdminDashboard.tsx
   - UserManagement.tsx
   - KYCApproval.tsx
   - TransactionApproval.tsx
   - AuditLogs.tsx
   - Analytics.tsx
   - AdminSettings.tsx

4. 共通组件：
   - Navigation.tsx
   - Sidebar.tsx
   - DataTable.tsx
   - Chart.tsx
   - Modal.tsx
   - Form.tsx
   - Notification.tsx

所有页面应该：
- 使用TypeScript类型
- 包含完整的表单验证
- 有专业的UI设计
- 响应式布局
- 加载和错误状态

整个项目结构应该清晰，易于维护和扩展。
```

---

## 第三部分：UI设计细节指令

### 让Agent生成高质量的UI

```
@CryptoVault-Enterprise-Management-System.md

请为CryptoVault的所有页面生成高质量的UI设计代码：

【颜色系统】
- 主色：#3B82F6（蓝色）
- 辅色：#10B981（绿色）
- 警告：#EF4444（红色）
- 背景：#F8FAFC（浅灰）
- 深色背景：#0F172A（深蓝黑）

【设计原则】
1. 现代化 - 使用最新的设计趋势
2. 专业感 - 让用户感到可信任
3. 易用性 - 直观的界面
4. 响应式 - 支持所有设备

【登录页】
- 左侧：品牌展示和文案
- 右侧：登录表单
- 渐变背景
- 完整的表单验证和错误提示

【仪表板】
- 顶部：欢迎信息和用户菜单
- 中间：统计卡片（账户余额、交易量、等级等）
- 下面：图表区域（交易趋势、资产配置）
- 侧边栏：导航菜单

【用户等级页】
- 等级进度条
- 升级条件展示
- VIP权益对比表
- 升级按钮

【管理员仪表板】
- 关键指标卡片
- 用户增长趋势
- 待审批项目计数
- 系统健康状态

【所有页面共同要求】
- 加载骨架屏（Skeleton）
- 平滑的过渡动画
- 深色主题支持
- 完整的响应式布局
- 无障碍支持（ARIA标签）

生成的代码应该是即插即用的，无需调整即可看起来专业。
```

---

## 第四部分：快速检查清单

### 执行前检查

```
在输入以上指令前，请确保：

□ 文件已复制到项目目录：
  - CryptoVault-Enterprise-Management-System.md
  - CryptoVault-Complete-Code.md
  - API-Services-Complete-Guide.md

□ 通义灵码已启用：
  - Agent Mode: 开启
  - Engineering Awareness: 开启
  - Web Tools: 开启

□ 项目结构已准备

□ .env文件已创建（留空或使用示例值）

□ 已理解指令要求

□ 准备好等待Agent执行（可能需要1-4小时）
```

---

## 第五部分：执行后验证

### Agent完成后应该检查

```
【后端验证】
□ 所有模型文件已创建
□ 所有API端点已实现
□ 数据库表已创建
□ migrations已生成
□ API文档已生成（Swagger）

【前端验证】
□ 所有页面组件已创建
□ 路由配置已完成
□ 样式文件已生成
□ 所有页面都能正常渲染

【功能验证】
□ 可以注册新用户
□ 可以登录
□ 可以查看仪表板
□ 管理员可以访问管理后台
□ 所有表单验证正常工作

【测试验证】
□ pytest测试通过
□ ESLint无错误
□ TypeScript类型检查通过

【UI验证】
□ 所有页面都看起来专业
□ 响应式设计在不同设备上正常
□ 颜色方案一致
□ 字体和间距适当

如果有任何项目未完成，告诉Agent修复它。
```

---

## 第六部分：一键部署指令

### 如果一切都完成了，使用这个指令部署

```
@.

现在请为整个系统生成部署配置：

1. Docker化所有服务：
   - Dockerfile for backend
   - Dockerfile for frontend
   - docker-compose.yml

2. 环境配置：
   - .env.example（示例）
   - .env.production（生产配置）
   - 配置说明文档

3. 初始化脚本：
   - init.sh（一键初始化）
   - deploy.sh（一键部署）

4. 监控和日志：
   - 日志配置
   - 错误追踪配置
   - 性能监控

5. 生成部署文档：
   - 本地开发指南
   - 部署到云服务器指南
   - 故障排查指南

6. 生成快速启动脚本：
   使用后立即可以：
   ./start.sh  # 启动所有服务
```

---

## 最后建议

### 使用通义灵码的黄金法则

```
1. 输入指令时：
   ✓ 复制完整指令
   ✓ 检查所有文件都在项目中
   ✓ 启用所有必要的Agent能力

2. Agent执行时：
   ✓ 不要中断它
   ✓ 让它完整执行
   ✓ 观察其进度

3. 完成后：
   ✓ 仔细检查生成的代码
   ✓ 如果有问题，告诉Agent修复
   ✓ 按照检查清单验证

4. 遇到问题：
   ✓ 告诉Agent具体错误
   ✓ 请求它修复并重新测试
   ✓ 迭代直到完美

注意：第一次执行通常需要2-4小时。
让Agent在后台工作，你可以做其他事情。
```

---

现在你拥有了所有需要的指令！
选择合适的指令，复制到通义灵码，让Agent为你工作！🚀

