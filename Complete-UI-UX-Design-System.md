# CryptoVault Pro - 完整UI/UX设计方案 + 社交功能集成
## 集区块链、钱包、社区、聊天为一体的专业级平台

---

## 目录
1. [系统总体架构](#系统总体架构)
2. [前端项目结构](#前端项目结构)
3. [UI设计系统](#ui设计系统)
4. [核心页面设计](#核心页面设计)
5. [数据库扩展（社交功能）](#数据库扩展社交功能)
6. [API端点完整列表](#api端点完整列表)
7. [实时通讯系统](#实时通讯系统)
8. [完整React代码示例](#完整react代码示例)

---

## 第一部分：系统总体架构

### 1.1 完整系统架构图

```
┌─────────────────────────────────────────────────────────────────────┐
│                        CryptoVault Pro                              │
│                    区块链 + 社交 + 钱包一体化平台                    │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌─────────────────┐                                              │
│  │   Web前端       │  React + TypeScript + Styled-Components    │
│  │   (React SPA)   │                                              │
│  └────────┬────────┘                                              │
│           │                                                        │
│           ├─ 认证模块 ─────────────────────────────────────────┐  │
│           │                                                    │  │
│           ├─ 钱包模块                                        │  │
│           │  ├─ 充值界面                                    │  │
│           │  ├─ 提现界面                                    │  │
│           │  ├─ 余额查看                                    │  │
│           │  └─ 交易历史                                    │  │
│           │                                                    │  │
│           ├─ 社交模块                                        │  │
│           │  ├─ 好友管理                                    │  │
│           │  ├─ 社区动态                                    │  │
│           │  ├─ 聊天系统                                    │  │
│           │  └─ 话题讨论                                    │  │
│           │                                                    │  │
│           ├─ 个人中心                                        │  │
│           │  ├─ 个人资料                                    │  │
│           │  ├─ 用户等级                                    │  │
│           │  ├─ 推荐关系                                    │  │
│           │  └─ 设置                                        │  │
│           │                                                    │  │
│           ├─ 管理后台（Admin）                                │  │
│           │  ├─ 用户管理                                    │  │
│           │  ├─ 交易管理                                    │  │
│           │  ├─ 内容审核                                    │  │
│           │  └─ 数据分析                                    │  │
│           │                                                    │  │
│           └─ 仪表板                                          │  │
│              ├─ 市场数据                                    │  │
│              ├─ 资产概览                                    │  │
│              └─ 快速操作                                    │  │
│                                                                │  │
│  ┌──────────────────────────────────────────────────────────┴─┐  │
│  │                   FastAPI后端服务器                         │  │
│  ├───────────────────────────────────────────────────────────┐  │
│  │  认证服务 │ 钱包服务 │ 社交服务 │ 聊天服务 │ 管理服务   │  │
│  │           │ 精确的余额│ 好友关系│ 实时通讯│ 内容审核   │  │
│  │           │ 区块链同步│ 社区审核│ 消息队列│ 用户管理   │  │
│  └───────────────────────────────────────────────────────────┘  │
│                                                                    │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                    核心数据库 (PostgreSQL)                    │  │
│  ├───────────────────────────────────────────────────────────┐  │
│  │ 用户表 │ 钱包表 │ 交易表 │ 社交表 │ 聊天表 │ 审计表    │  │
│  │        │        │ 精确   │ 好友   │ 消息   │ 日志     │  │
│  │        │        │ 到小数 │ 动态   │ 群组   │ 追踪     │  │
│  │        │        │ 点18位 │ 关注   │ 通知   │ 对账     │  │
│  └───────────────────────────────────────────────────────────┘  │
│                                                                    │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │               外部服务集成                                    │  │
│  ├───────────────────────────────────────────────────────────┐  │
│  │ Web3RPC │ Redis缓存 │ WebSocket │ Kafka消息 │ 第三方API  │  │
│  │ 链监听  │ 会话     │ 实时聊天 │ 队列     │ 价格数据  │  │
│  │ 交易    │ 数据缓存 │ 通知推送 │ 异步处理 │ AI服务   │  │
│  └───────────────────────────────────────────────────────────┘  │
│                                                                    │
└────────────────────────────────────────────────────────────────────┘
```

---

## 第二部分：前端项目结构

### 完整的React项目结构

```
enterprise_frontend/
├── public/
│   ├── index.html
│   ├── favicon.ico
│   └── assets/
│       ├── images/
│       │   ├── logo.svg
│       │   ├── banner.jpg
│       │   └── icons/
│       ├── sounds/
│       │   ├── message-notification.mp3
│       │   ├── transaction-success.mp3
│       │   └── friend-request.mp3
│       └── animations/
│           └── lottie-json/
│
├── src/
│   ├── assets/
│   │   ├── fonts/
│   │   │   ├── Inter/
│   │   │   └── Roboto-Mono/
│   │   └── images/
│   │
│   ├── components/
│   │   ├── Layout/
│   │   │   ├── Header.tsx          # 顶部导航 + 通知
│   │   │   ├── Sidebar.tsx         # 侧边栏导航
│   │   │   ├── Footer.tsx          # 底部
│   │   │   └── MainLayout.tsx      # 主布局容器
│   │   │
│   │   ├── Auth/
│   │   │   ├── LoginForm.tsx       # 登录表单
│   │   │   ├── RegisterForm.tsx    # 注册表单
│   │   │   ├── ForgotPassword.tsx  # 忘记密码
│   │   │   └── OTPVerify.tsx       # OTP验证
│   │   │
│   │   ├── Wallet/
│   │   │   ├── WalletCard.tsx      # 钱包卡片
│   │   │   ├── BalanceDisplay.tsx  # 余额显示
│   │   │   ├── DepositModal.tsx    # 充值弹窗
│   │   │   ├── WithdrawModal.tsx   # 提现弹窗
│   │   │   ├── TransactionList.tsx # 交易列表
│   │   │   ├── QRCode.tsx          # 二维码
│   │   │   └── AddressSelector.tsx # 地址选择器
│   │   │
│   │   ├── Social/
│   │   │   ├── UserCard.tsx        # 用户卡片
│   │   │   ├── FriendsList.tsx     # 好友列表
│   │   │   ├── FriendRequest.tsx   # 好友请求
│   │   │   ├── Feed.tsx            # 社区动态
│   │   │   ├── Post.tsx            # 发布内容
│   │   │   ├── PostCard.tsx        # 帖子卡片
│   │   │   ├── Comment.tsx         # 评论组件
│   │   │   └── Like.tsx            # 点赞组件
│   │   │
│   │   ├── Chat/
│   │   │   ├── ChatWindow.tsx      # 聊天窗口
│   │   │   ├── ChatList.tsx        # 聊天列表
│   │   │   ├── Message.tsx         # 消息组件
│   │   │   ├── InputBox.tsx        # 输入框
│   │   │   ├── GroupChat.tsx       # 群聊
│   │   │   ├── CallModal.tsx       # 通话（未来）
│   │   │   └── MediaUpload.tsx     # 媒体上传
│   │   │
│   │   ├── Profile/
│   │   │   ├── ProfileHeader.tsx   # 个人头部
│   │   │   ├── ProfileStats.tsx    # 统计数据
│   │   │   ├── EditProfile.tsx     # 编辑资料
│   │   │   ├── UserLevel.tsx       # 等级展示
│   │   │   ├── ReferralCard.tsx    # 推荐卡片
│   │   │   ├── AchievementBadge.tsx# 成就徽章
│   │   │   └── SettingPanel.tsx    # 设置面板
│   │   │
│   │   ├── Dashboard/
│   │   │   ├── StatsCard.tsx       # 统计卡片
│   │   │   ├── Chart.tsx           # 图表组件
│   │   │   ├── MarketTicker.tsx    # 市场行情
│   │   │   ├── QuickActions.tsx    # 快速操作
│   │   │   └── Overview.tsx        # 概览
│   │   │
│   │   ├── Admin/
│   │   │   ├── UserManagement.tsx  # 用户管理
│   │   │   ├── ContentModeration.tsx# 内容审核
│   │   │   ├── TransactionReview.tsx# 交易审查
│   │   │   ├── Analytics.tsx       # 数据分析
│   │   │   ├── SystemStatus.tsx    # 系统状态
│   │   │   └── AdminLog.tsx        # 操作日志
│   │   │
│   │   ├── Common/
│   │   │   ├── Button.tsx          # 按钮
│   │   │   ├── Input.tsx           # 输入框
│   │   │   ├── Select.tsx          # 下拉框
│   │   │   ├── Modal.tsx           # 模态框
│   │   │   ├── Toast.tsx           # 提示消息
│   │   │   ├── Loading.tsx         # 加载中
│   │   │   ├── Avatar.tsx          # 头像
│   │   │   ├── Badge.tsx           # 徽章
│   │   │   ├── Tag.tsx             # 标签
│   │   │   ├── Skeleton.tsx        # 骨架屏
│   │   │   ├── Pagination.tsx      # 分页
│   │   │   ├── Table.tsx           # 表格
│   │   │   └── EmptyState.tsx      # 空状态
│   │   │
│   │   └── Notification/
│   │       ├── NotificationBell.tsx# 通知铃
│   │       ├── NotificationPanel.tsx# 通知面板
│   │       └── NotificationItem.tsx# 单个通知
│   │
│   ├── pages/
│   │   ├── Auth/
│   │   │   ├── LoginPage.tsx
│   │   │   ├── RegisterPage.tsx
│   │   │   └── ForgotPasswordPage.tsx
│   │   │
│   │   ├── Wallet/
│   │   │   ├── WalletPage.tsx      # 钱包主页
│   │   │   ├── DepositPage.tsx     # 充值页
│   │   │   ├── WithdrawPage.tsx    # 提现页
│   │   │   ├── TransactionPage.tsx # 交易页
│   │   │   └── AddressManage.tsx   # 地址管理
│   │   │
│   │   ├── Social/
│   │   │   ├── FeedPage.tsx        # 社区动态
│   │   │   ├── ExploreUsers.tsx    # 发现用户
│   │   │   ├── UserProfile.tsx     # 用户资料
│   │   │   └── TopicDiscussion.tsx # 话题讨论
│   │   │
│   │   ├── Chat/
│   │   │   ├── ChatPage.tsx        # 聊天主页
│   │   │   ├── DirectMessage.tsx   # 私聊
│   │   │   ├── GroupChat.tsx       # 群聊
│   │   │   └── CallPage.tsx        # 通话页
│   │   │
│   │   ├── Profile/
│   │   │   ├── ProfilePage.tsx     # 个人资料
│   │   │   ├── EditProfilePage.tsx # 编辑资料
│   │   │   ├── SettingsPage.tsx    # 设置
│   │   │   └── PrivacyPage.tsx     # 隐私设置
│   │   │
│   │   ├── Dashboard/
│   │   │   ├── DashboardPage.tsx   # 仪表板
│   │   │   └── AnalyticsPage.tsx   # 分析
│   │   │
│   │   ├── Admin/
│   │   │   ├── AdminPage.tsx
│   │   │   ├── UserMgmtPage.tsx
│   │   │   ├── ModerationPage.tsx
│   │   │   └── StatsPage.tsx
│   │   │
│   │   └── NotFound.tsx
│   │
│   ├── hooks/
│   │   ├── useAuth.ts              # 认证Hook
│   │   ├── useUser.ts              # 用户Hook
│   │   ├── useWallet.ts            # 钱包Hook
│   │   ├── useSocial.ts            # 社交Hook
│   │   ├── useChat.ts              # 聊天Hook
│   │   ├── useFriends.ts           # 好友Hook
│   │   ├── useNotification.ts      # 通知Hook
│   │   ├── useBalance.ts           # 余额Hook
│   │   └── useLocalStorage.ts      # 本地存储Hook
│   │
│   ├── services/
│   │   ├── api.ts                  # Axios配置
│   │   ├── authService.ts          # 认证服务
│   │   ├── userService.ts          # 用户服务
│   │   ├── walletService.ts        # 钱包服务
│   │   ├── socialService.ts        # 社交服务
│   │   ├── chatService.ts          # 聊天服务
│   │   ├── transactionService.ts   # 交易服务
│   │   └── websocketService.ts     # WebSocket服务
│   │
│   ├── store/
│   │   ├── index.ts                # Redux配置
│   │   ├── slices/
│   │   │   ├── authSlice.ts        # 认证状态
│   │   │   ├── userSlice.ts        # 用户状态
│   │   │   ├── walletSlice.ts      # 钱包状态
│   │   │   ├── socialSlice.ts      # 社交状态
│   │   │   ├── chatSlice.ts        # 聊天状态
│   │   │   ├── uiSlice.ts          # UI状态
│   │   │   └── notificationSlice.ts# 通知状态
│   │   └── middleware/
│   │       ├── authMiddleware.ts
│   │       └── websocketMiddleware.ts
│   │
│   ├── styles/
│   │   ├── global.css
│   │   ├── variables.css
│   │   ├── theme.ts
│   │   ├── animations.css
│   │   └── responsive.css
│   │
│   ├── utils/
│   │   ├── validators.ts           # 验证器
│   │   ├── formatters.ts           # 格式化工具
│   │   ├── constants.ts            # 常量
│   │   ├── helpers.ts              # 辅助函数
│   │   ├── crypto.ts               # 加密工具
│   │   └── storage.ts              # 存储工具
│   │
│   ├── types/
│   │   ├── index.ts                # 全局类型
│   │   ├── user.ts                 # 用户类型
│   │   ├── wallet.ts               # 钱包类型
│   │   ├── transaction.ts          # 交易类型
│   │   ├── social.ts               # 社交类型
│   │   ├── chat.ts                 # 聊天类型
│   │   └── api.ts                  # API类型
│   │
│   ├── routes/
│   │   ├── index.tsx               # 路由配置
│   │   ├── PrivateRoute.tsx        # 私有路由
│   │   ├── AdminRoute.tsx          # 管理员路由
│   │   └── PublicRoute.tsx         # 公开路由
│   │
│   ├── App.tsx
│   └── index.tsx
│
├── .env.example
├── .gitignore
├── tsconfig.json
├── webpack.config.js
└── package.json
```

---

## 第三部分：UI设计系统

### 3.1 完整的主题配置

```typescript
// src/styles/theme.ts

export const theme = {
  // 颜色系统
  colors: {
    // 主色系（现代渐变风格）
    primary: {
      gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      main: '#667eea',
      light: '#8b9dff',
      dark: '#4c54d4',
      lighter: '#f0f4ff',
    },
    
    // 次色系（活力绿）
    secondary: {
      main: '#10b981',
      light: '#34d399',
      dark: '#059669',
      lighter: '#ecfdf5',
    },
    
    // 强调色
    accent: {
      main: '#f59e0b',
      light: '#fbbf24',
      dark: '#d97706',
    },
    
    // 状态色
    success: '#10b981',
    warning: '#f59e0b',
    error: '#ef4444',
    info: '#3b82f6',
    
    // 灰度系统
    grey: {
      50: '#f9fafb',
      100: '#f3f4f6',
      200: '#e5e7eb',
      300: '#d1d5db',
      400: '#9ca3af',
      500: '#6b7280',
      600: '#4b5563',
      700: '#374151',
      800: '#1f2937',
      900: '#111827',
    },
    
    // 背景色
    background: {
      primary: '#ffffff',
      secondary: '#f9fafb',
      tertiary: '#f3f4f6',
      dark: '#0f172a',
      darkSecondary: '#1a1f3a',
    },
    
    // 文本色
    text: {
      primary: '#111827',
      secondary: '#6b7280',
      tertiary: '#9ca3af',
      inverse: '#ffffff',
      darkMode: '#e5e7eb',
    },
    
    // 社交特色色
    social: {
      like: '#ef4444',
      comment: '#3b82f6',
      share: '#10b981',
      follow: '#667eea',
    },
    
    // 聊天特色色
    chat: {
      ownMessage: '#667eea',
      otherMessage: '#e5e7eb',
      online: '#10b981',
      offline: '#9ca3af',
    },
  },
  
  // 字体系统
  typography: {
    fontFamily: {
      primary: "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif",
      mono: "'Roboto Mono', monospace",
      display: "'Poppins', sans-serif",
    },
    
    fontSize: {
      xs: '0.75rem',      // 12px
      sm: '0.875rem',     // 14px
      base: '1rem',       // 16px
      lg: '1.125rem',     // 18px
      xl: '1.25rem',      // 20px
      '2xl': '1.5rem',    // 24px
      '3xl': '1.875rem',  // 30px
      '4xl': '2.25rem',   // 36px
      '5xl': '3rem',      // 48px
    },
    
    fontWeight: {
      light: 300,
      regular: 400,
      medium: 500,
      semibold: 600,
      bold: 700,
      extrabold: 800,
    },
    
    lineHeight: {
      tight: 1.25,
      normal: 1.5,
      relaxed: 1.75,
      loose: 2,
    },
  },
  
  // 间距系统（8点网格）
  spacing: {
    0: '0',
    1: '0.25rem',
    2: '0.5rem',
    3: '0.75rem',
    4: '1rem',
    5: '1.25rem',
    6: '1.5rem',
    8: '2rem',
    10: '2.5rem',
    12: '3rem',
    16: '4rem',
    20: '5rem',
    24: '6rem',
  },
  
  // 圆角系统
  borderRadius: {
    none: '0',
    xs: '0.25rem',
    sm: '0.5rem',
    md: '0.75rem',
    lg: '1rem',
    xl: '1.5rem',
    full: '9999px',
  },
  
  // 阴影系统
  shadows: {
    none: 'none',
    xs: '0 1px 2px 0 rgba(0, 0, 0, 0.05)',
    sm: '0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06)',
    md: '0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)',
    lg: '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)',
    xl: '0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04)',
    '2xl': '0 25px 50px -12px rgba(0, 0, 0, 0.25)',
    inner: 'inset 0 2px 4px 0 rgba(0, 0, 0, 0.06)',
    elevation: '0 4px 12px rgba(102, 126, 234, 0.15)',
  },
  
  // 过渡动画
  transitions: {
    fast: '150ms cubic-bezier(0.4, 0, 0.2, 1)',
    base: '300ms cubic-bezier(0.4, 0, 0.2, 1)',
    slow: '500ms cubic-bezier(0.4, 0, 0.2, 1)',
  },
  
  // 断点
  breakpoints: {
    xs: '320px',
    sm: '640px',
    md: '768px',
    lg: '1024px',
    xl: '1280px',
    '2xl': '1536px',
  },
  
  // Z-index管理
  zIndex: {
    hide: -1,
    auto: 'auto',
    base: 0,
    dropdown: 1000,
    sticky: 1020,
    fixed: 1030,
    modalBackdrop: 1040,
    modal: 1050,
    popover: 1060,
    tooltip: 1070,
  },
};

export type Theme = typeof theme;
```

---

## 第四部分：核心页面设计

### 4.1 登录/注册页面

```typescript
// src/pages/Auth/LoginPage.tsx

import React, { useState } from 'react';
import styled from 'styled-components';
import { theme } from '../../styles/theme';

const LoginContainer = styled.div`
  min-height: 100vh;
  display: grid;
  grid-template-columns: 1fr 1fr;
  
  @media (max-width: ${theme.breakpoints.lg}) {
    grid-template-columns: 1fr;
  }
`;

const LeftSection = styled.div`
  background: ${theme.colors.primary.gradient};
  display: flex;
  align-items: center;
  justify-content: center;
  padding: ${theme.spacing[8]};
  position: relative;
  overflow: hidden;
  
  &::before {
    content: '';
    position: absolute;
    top: -50%;
    right: -50%;
    width: 200%;
    height: 200%;
    background: radial-gradient(
      circle,
      rgba(255, 255, 255, 0.1) 0%,
      transparent 70%
    );
    animation: float 6s ease-in-out infinite;
  }
  
  @keyframes float {
    0%, 100% { transform: translate(0, 0); }
    50% { transform: translate(30px, 30px); }
  }
  
  @media (max-width: ${theme.breakpoints.lg}) {
    display: none;
  }
`;

const BrandContent = styled.div`
  position: relative;
  z-index: 1;
  color: white;
  text-align: center;
  
  h1 {
    font-size: ${theme.typography.fontSize['5xl']};
    font-weight: ${theme.typography.fontWeight.bold};
    margin-bottom: ${theme.spacing[4]};
  }
  
  p {
    font-size: ${theme.typography.fontSize.lg};
    opacity: 0.9;
    line-height: ${theme.typography.lineHeight.relaxed};
  }
`;

const RightSection = styled.div`
  display: flex;
  align-items: center;
  justify-content: center;
  padding: ${theme.spacing[8]};
  background: ${theme.colors.background.primary};
`;

const FormContainer = styled.div`
  width: 100%;
  max-width: 400px;
`;

const LoginForm = styled.form`
  display: flex;
  flex-direction: column;
  gap: ${theme.spacing[6]};
`;

const FormGroup = styled.div`
  display: flex;
  flex-direction: column;
  gap: ${theme.spacing[2]};
`;

const Label = styled.label`
  font-weight: ${theme.typography.fontWeight.semibold};
  color: ${theme.colors.text.primary};
  font-size: ${theme.typography.fontSize.sm};
`;

const Input = styled.input`
  padding: ${theme.spacing[3]} ${theme.spacing[4]};
  border: 2px solid ${theme.colors.grey[200]};
  border-radius: ${theme.borderRadius.lg};
  font-size: ${theme.typography.fontSize.base};
  font-family: ${theme.typography.fontFamily.primary};
  transition: all ${theme.transitions.base};
  
  &:focus {
    outline: none;
    border-color: ${theme.colors.primary.main};
    box-shadow: 0 0 0 3px ${theme.colors.primary.lighter};
  }
  
  &::placeholder {
    color: ${theme.colors.text.tertiary};
  }
`;

const SubmitButton = styled.button`
  padding: ${theme.spacing[3]} ${theme.spacing[4]};
  background: ${theme.colors.primary.gradient};
  color: white;
  border: none;
  border-radius: ${theme.borderRadius.lg};
  font-weight: ${theme.typography.fontWeight.semibold};
  font-size: ${theme.typography.fontSize.base};
  cursor: pointer;
  transition: all ${theme.transitions.base};
  box-shadow: ${theme.shadows.lg};
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: ${theme.shadows.xl};
  }
  
  &:active {
    transform: translateY(0);
  }
  
  &:disabled {
    opacity: 0.5;
    cursor: not-allowed;
  }
`;

const LoginPage: React.FC = () => {
  const [formData, setFormData] = useState({ email: '', password: '' });
  const [loading, setLoading] = useState(false);
  
  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };
  
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    // 调用登录API
    setLoading(false);
  };
  
  return (
    <LoginContainer>
      <LeftSection>
        <BrandContent>
          <h1>CryptoVault</h1>
          <p>加密货币社交平台</p>
          <p style={{ marginTop: theme.spacing[8], fontSize: theme.typography.fontSize.sm }}>
            • 安全的钱包管理<br/>
            • 实时社区讨论<br/>
            • 智能好友系统<br/>
            • 分布式聊天
          </p>
        </BrandContent>
      </LeftSection>
      
      <RightSection>
        <FormContainer>
          <h2 style={{ marginBottom: theme.spacing[8] }}>登录</h2>
          
          <LoginForm onSubmit={handleSubmit}>
            <FormGroup>
              <Label>邮箱</Label>
              <Input
                type="email"
                name="email"
                placeholder="你的邮箱地址"
                value={formData.email}
                onChange={handleChange}
                required
              />
            </FormGroup>
            
            <FormGroup>
              <Label>密码</Label>
              <Input
                type="password"
                name="password"
                placeholder="输入密码"
                value={formData.password}
                onChange={handleChange}
                required
              />
            </FormGroup>
            
            <SubmitButton type="submit" disabled={loading}>
              {loading ? '登录中...' : '登录'}
            </SubmitButton>
          </LoginForm>
        </FormContainer>
      </RightSection>
    </LoginContainer>
  );
};

export default LoginPage;
```

### 4.2 仪表板页面（完整设计）

```typescript
// src/pages/Dashboard/DashboardPage.tsx

import React from 'react';
import styled from 'styled-components';
import { theme } from '../../styles/theme';

const DashboardContainer = styled.div`
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: ${theme.spacing[6]};
  
  @media (max-width: ${theme.breakpoints.lg}) {
    grid-template-columns: 1fr;
  }
`;

const Card = styled.div`
  background: ${theme.colors.background.primary};
  border-radius: ${theme.borderRadius.xl};
  padding: ${theme.spacing[6]};
  box-shadow: ${theme.shadows.md};
  transition: all ${theme.transitions.base};
  
  &:hover {
    box-shadow: ${theme.shadows.lg};
    transform: translateY(-4px);
  }
`;

const CardTitle = styled.h3`
  font-size: ${theme.typography.fontSize.lg};
  font-weight: ${theme.typography.fontWeight.semibold};
  color: ${theme.colors.text.primary};
  margin-bottom: ${theme.spacing[4]};
`;

const StatsGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: ${theme.spacing[4]};
  margin-bottom: ${theme.spacing[8]};
`;

const StatCard = styled.div`
  background: linear-gradient(135deg, ${theme.colors.primary.lighter} 0%, white 100%);
  border-radius: ${theme.borderRadius.lg};
  padding: ${theme.spacing[4]};
  border: 1px solid ${theme.colors.grey[200]};
`;

const StatLabel = styled.div`
  font-size: ${theme.typography.fontSize.sm};
  color: ${theme.colors.text.secondary};
  margin-bottom: ${theme.spacing[2]};
`;

const StatValue = styled.div`
  font-size: ${theme.typography.fontSize['3xl']};
  font-weight: ${theme.typography.fontWeight.bold};
  background: ${theme.colors.primary.gradient};
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
`;

const BalanceCard = styled(Card)`
  background: ${theme.colors.primary.gradient};
  color: white;
  grid-column: 1 / -1;
  
  h3 {
    color: white;
    opacity: 0.9;
  }
`;

const BalanceAmount = styled.div`
  font-size: ${theme.typography.fontSize['5xl']};
  font-weight: ${theme.typography.fontWeight.extrabold};
  margin: ${theme.spacing[4]} 0;
  font-family: ${theme.typography.fontFamily.mono};
`;

const QuickActions = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(100px, 1fr));
  gap: ${theme.spacing[3]};
  margin-top: ${theme.spacing[4]};
`;

const ActionButton = styled.button`
  padding: ${theme.spacing[3]} ${theme.spacing[4]};
  background: rgba(255, 255, 255, 0.15);
  border: 1px solid rgba(255, 255, 255, 0.3);
  color: white;
  border-radius: ${theme.borderRadius.lg};
  cursor: pointer;
  font-weight: ${theme.typography.fontWeight.semibold};
  transition: all ${theme.transitions.base};
  
  &:hover {
    background: rgba(255, 255, 255, 0.25);
  }
`;

const TransactionTable = styled.table`
  width: 100%;
  border-collapse: collapse;
  
  thead {
    background: ${theme.colors.background.secondary};
  }
  
  th, td {
    padding: ${theme.spacing[3]} ${theme.spacing[4]};
    text-align: left;
    border-bottom: 1px solid ${theme.colors.grey[200]};
  }
  
  th {
    font-weight: ${theme.typography.fontWeight.semibold};
    color: ${theme.colors.text.secondary};
  }
  
  tbody tr:hover {
    background: ${theme.colors.background.secondary};
  }
`;

const Badge = styled.span<{ type: 'in' | 'out' }>`
  display: inline-block;
  padding: ${theme.spacing[1]} ${theme.spacing[3]};
  border-radius: ${theme.borderRadius.full};
  font-size: ${theme.typography.fontSize.xs};
  font-weight: ${theme.typography.fontWeight.semibold};
  background: ${props => props.type === 'in' 
    ? theme.colors.secondary.lighter 
    : theme.colors.grey[100]};
  color: ${props => props.type === 'in' 
    ? theme.colors.secondary.dark 
    : theme.colors.text.primary};
`;

const DashboardPage: React.FC = () => {
  return (
    <DashboardContainer>
      {/* 余额卡片 */}
      <BalanceCard>
        <CardTitle>总资产</CardTitle>
        <BalanceAmount>$12,450.50</BalanceAmount>
        
        <QuickActions>
          <ActionButton>充值</ActionButton>
          <ActionButton>提现</ActionButton>
          <ActionButton>转账</ActionButton>
        </QuickActions>
      </BalanceCard>
      
      {/* 统计卡片 */}
      <StatsGrid>
        <StatCard>
          <StatLabel>账户等级</StatLabel>
          <StatValue>Gold</StatValue>
        </StatCard>
        
        <StatCard>
          <StatLabel>推荐用户</StatLabel>
          <StatValue>12</StatValue>
        </StatCard>
        
        <StatCard>
          <StatLabel>社区贡献</StatLabel>
          <StatValue>1.2K</StatValue>
        </StatCard>
        
        <StatCard>
          <StatLabel>好友数量</StatLabel>
          <StatValue>45</StatValue>
        </StatCard>
      </StatsGrid>
      
      {/* 最近交易 */}
      <Card style={{ gridColumn: '1 / -1' }}>
        <CardTitle>最近交易</CardTitle>
        <TransactionTable>
          <thead>
            <tr>
              <th>类型</th>
              <th>金额</th>
              <th>状态</th>
              <th>时间</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>
                <Badge type="in">充值</Badge>
              </td>
              <td>+1,000 USDT</td>
              <td>✅ 已完成</td>
              <td>2分钟前</td>
            </tr>
            <tr>
              <td>
                <Badge type="out">提现</Badge>
              </td>
              <td>-500 USDC</td>
              <td>⏳ 处理中</td>
              <td>1小时前</td>
            </tr>
          </tbody>
        </TransactionTable>
      </Card>
    </DashboardContainer>
  );
};

export default DashboardPage;
```

### 4.3 社交动态页面

```typescript
// src/pages/Social/FeedPage.tsx

import React, { useState } from 'react';
import styled from 'styled-components';
import { theme } from '../../styles/theme';

const FeedContainer = styled.div`
  display: grid;
  grid-template-columns: 300px 1fr 300px;
  gap: ${theme.spacing[6]};
  
  @media (max-width: ${theme.breakpoints.lg}) {
    grid-template-columns: 1fr;
  }
`;

const Sidebar = styled.aside`
  background: ${theme.colors.background.primary};
  border-radius: ${theme.borderRadius.xl};
  padding: ${theme.spacing[6]};
  box-shadow: ${theme.shadows.md};
  height: fit-content;
  position: sticky;
  top: ${theme.spacing[4]};
`;

const MainFeed = styled.div`
  display: flex;
  flex-direction: column;
  gap: ${theme.spacing[4]};
`;

const PostCard = styled.div`
  background: ${theme.colors.background.primary};
  border-radius: ${theme.borderRadius.xl};
  padding: ${theme.spacing[6]};
  box-shadow: ${theme.shadows.md};
  transition: all ${theme.transitions.base};
  
  &:hover {
    box-shadow: ${theme.shadows.lg};
  }
`;

const PostHeader = styled.div`
  display: flex;
  align-items: center;
  gap: ${theme.spacing[3]};
  margin-bottom: ${theme.spacing[4]};
`;

const Avatar = styled.img`
  width: 48px;
  height: 48px;
  border-radius: ${theme.borderRadius.full};
  object-fit: cover;
`;

const UserInfo = styled.div`
  flex: 1;
`;

const UserName = styled.h4`
  font-weight: ${theme.typography.fontWeight.semibold};
  color: ${theme.colors.text.primary};
  margin: 0 0 ${theme.spacing[1]} 0;
`;

const PostTime = styled.span`
  font-size: ${theme.typography.fontSize.sm};
  color: ${theme.colors.text.secondary};
`;

const PostContent = styled.p`
  font-size: ${theme.typography.fontSize.base};
  line-height: ${theme.typography.lineHeight.relaxed};
  color: ${theme.colors.text.primary};
  margin-bottom: ${theme.spacing[4]};
`;

const PostActions = styled.div`
  display: flex;
  gap: ${theme.spacing[4]};
  padding-top: ${theme.spacing[4]};
  border-top: 1px solid ${theme.colors.grey[200]};
`;

const ActionButton = styled.button`
  flex: 1;
  padding: ${theme.spacing[2]} ${theme.spacing[3]};
  background: transparent;
  border: none;
  color: ${theme.colors.text.secondary};
  cursor: pointer;
  font-weight: ${theme.typography.fontWeight.semibold};
  border-radius: ${theme.borderRadius.lg};
  transition: all ${theme.transitions.base};
  display: flex;
  align-items: center;
  justify-content: center;
  gap: ${theme.spacing[2]};
  
  &:hover {
    background: ${theme.colors.background.secondary};
    color: ${theme.colors.primary.main};
  }
`;

const ComposeBox = styled.div`
  background: ${theme.colors.background.primary};
  border-radius: ${theme.borderRadius.xl};
  padding: ${theme.spacing[6]};
  box-shadow: ${theme.shadows.md};
  margin-bottom: ${theme.spacing[6]};
`;

const FeedPage: React.FC = () => {
  return (
    <FeedContainer>
      {/* 左侧栏 - 建议关注 */}
      <Sidebar>
        <h3 style={{ marginBottom: theme.spacing[4] }}>推荐关注</h3>
        {/* 推荐用户列表 */}
      </Sidebar>
      
      {/* 中间 - 主动态流 */}
      <MainFeed>
        {/* 发布框 */}
        <ComposeBox>
          <div style={{ display: 'flex', gap: theme.spacing[3] }}>
            <Avatar src="https://via.placeholder.com/48" />
            <input 
              type="text" 
              placeholder="分享你的想法..."
              style={{
                flex: 1,
                padding: `${theme.spacing[3]} ${theme.spacing[4]}`,
                border: `1px solid ${theme.colors.grey[200]}`,
                borderRadius: theme.borderRadius.lg,
              }}
            />
          </div>
        </ComposeBox>
        
        {/* 帖子卡片 */}
        <PostCard>
          <PostHeader>
            <Avatar src="https://via.placeholder.com/48" />
            <UserInfo>
              <UserName>张三</UserName>
              <PostTime>2小时前</PostTime>
            </UserInfo>
          </PostHeader>
          
          <PostContent>
            刚刚完成了第一笔加密货币交易！这个社区真的很友好，感谢各位的帮助💪
          </PostContent>
          
          <PostActions>
            <ActionButton>👍 点赞 (12)</ActionButton>
            <ActionButton>💬 评论 (5)</ActionButton>
            <ActionButton>↗️ 转发</ActionButton>
          </PostActions>
        </PostCard>
        
        <PostCard>
          <PostHeader>
            <Avatar src="https://via.placeholder.com/48" />
            <UserInfo>
              <UserName>李四</UserName>
              <PostTime>4小时前</PostTime>
            </UserInfo>
          </PostHeader>
          
          <PostContent>
            分享一个有用的交易技巧：永远不要在FOMO的时候做决定。有耐心才能赚大钱📈
          </PostContent>
          
          <PostActions>
            <ActionButton>👍 点赞 (234)</ActionButton>
            <ActionButton>💬 评论 (42)</ActionButton>
            <ActionButton>↗️ 转发</ActionButton>
          </PostActions>
        </PostCard>
      </MainFeed>
      
      {/* 右侧栏 - 热门话题 */}
      <Sidebar>
        <h3 style={{ marginBottom: theme.spacing[4] }}>热门话题</h3>
        {/* 热门话题列表 */}
      </Sidebar>
    </FeedContainer>
  );
};

export default FeedPage;
```

### 4.4 聊天页面

```typescript
// src/pages/Chat/ChatPage.tsx

import React, { useState } from 'react';
import styled from 'styled-components';
import { theme } from '../../styles/theme';

const ChatContainer = styled.div`
  display: grid;
  grid-template-columns: 320px 1fr;
  gap: 1px;
  background: ${theme.colors.grey[200]};
  border-radius: ${theme.borderRadius.xl};
  overflow: hidden;
  height: calc(100vh - 80px);
  
  @media (max-width: ${theme.breakpoints.lg}) {
    grid-template-columns: 1fr;
  }
`;

const ChatListPanel = styled.div`
  background: ${theme.colors.background.primary};
  display: flex;
  flex-direction: column;
  
  @media (max-width: ${theme.breakpoints.lg}) {
    display: none;
  }
`;

const ChatWindowPanel = styled.div`
  background: ${theme.colors.background.primary};
  display: flex;
  flex-direction: column;
`;

const ChatHeader = styled.div`
  padding: ${theme.spacing[4]};
  border-bottom: 1px solid ${theme.colors.grey[200]};
  display: flex;
  align-items: center;
  gap: ${theme.spacing[3]};
`;

const ChatMessages = styled.div`
  flex: 1;
  overflow-y: auto;
  padding: ${theme.spacing[4]};
  display: flex;
  flex-direction: column;
  gap: ${theme.spacing[3]};
`;

const Message = styled.div<{ isOwn: boolean }>`
  display: flex;
  justify-content: ${props => props.isOwn ? 'flex-end' : 'flex-start'};
  margin-bottom: ${theme.spacing[2]};
`;

const MessageBubble = styled.div<{ isOwn: boolean }>`
  max-width: 70%;
  padding: ${theme.spacing[3]} ${theme.spacing[4]};
  border-radius: ${theme.borderRadius.lg};
  background: ${props => props.isOwn 
    ? theme.colors.primary.main
    : theme.colors.grey[100]};
  color: ${props => props.isOwn 
    ? 'white'
    : theme.colors.text.primary};
  word-break: break-word;
`;

const InputArea = styled.div`
  padding: ${theme.spacing[4]};
  border-top: 1px solid ${theme.colors.grey[200]};
  display: flex;
  gap: ${theme.spacing[2]};
`;

const MessageInput = styled.input`
  flex: 1;
  padding: ${theme.spacing[3]} ${theme.spacing[4]};
  border: 1px solid ${theme.colors.grey[200]};
  border-radius: ${theme.borderRadius.lg};
  font-family: ${theme.typography.fontFamily.primary};
  
  &:focus {
    outline: none;
    border-color: ${theme.colors.primary.main};
  }
`;

const SendButton = styled.button`
  padding: ${theme.spacing[3]} ${theme.spacing[4]};
  background: ${theme.colors.primary.gradient};
  color: white;
  border: none;
  border-radius: ${theme.borderRadius.lg};
  cursor: pointer;
  font-weight: ${theme.typography.fontWeight.semibold};
  
  &:hover {
    opacity: 0.9;
  }
`;

const ChatPage: React.FC = () => {
  const [messages, setMessages] = useState<Array<{ id: number; text: string; isOwn: boolean }>>([
    { id: 1, text: '你好！', isOwn: false },
    { id: 2, text: '嗨，你好！', isOwn: true },
    { id: 3, text: '最近加密市场怎么样？', isOwn: false },
    { id: 4, text: '还不错，我正在观察几个代币', isOwn: true },
  ]);
  
  const [inputValue, setInputValue] = useState('');
  
  const handleSend = () => {
    if (inputValue.trim()) {
      setMessages([
        ...messages,
        {
          id: messages.length + 1,
          text: inputValue,
          isOwn: true,
        },
      ]);
      setInputValue('');
    }
  };
  
  return (
    <ChatContainer>
      <ChatListPanel>
        {/* 聊天列表 */}
      </ChatListPanel>
      
      <ChatWindowPanel>
        <ChatHeader>
          <h3 style={{ margin: 0 }}>李四</h3>
          <span style={{ marginLeft: 'auto', color: theme.colors.text.secondary }}>在线</span>
        </ChatHeader>
        
        <ChatMessages>
          {messages.map(msg => (
            <Message key={msg.id} isOwn={msg.isOwn}>
              <MessageBubble isOwn={msg.isOwn}>
                {msg.text}
              </MessageBubble>
            </Message>
          ))}
        </ChatMessages>
        
        <InputArea>
          <MessageInput
            type="text"
            placeholder="输入消息..."
            value={inputValue}
            onChange={e => setInputValue(e.target.value)}
            onKeyPress={e => e.key === 'Enter' && handleSend()}
          />
          <SendButton onClick={handleSend}>发送</SendButton>
        </InputArea>
      </ChatWindowPanel>
    </ChatContainer>
  );
};

export default ChatPage;
```

---

## 第五部分：数据库扩展（社交功能）

### 5.1 社交相关的新表

```sql
-- 好友关系表
CREATE TABLE friendships (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL FOREIGN KEY REFERENCES users(id),
    friend_id INTEGER NOT NULL FOREIGN KEY REFERENCES users(id),
    status VARCHAR(20) DEFAULT 'PENDING',  -- PENDING, ACCEPTED, BLOCKED
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    accepted_at TIMESTAMP,
    
    UNIQUE KEY unique_friendship (user_id, friend_id),
    INDEX idx_user_status (user_id, status),
    CONSTRAINT no_self_friend CHECK (user_id != friend_id)
);

-- 社区帖子表
CREATE TABLE posts (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL FOREIGN KEY REFERENCES users(id),
    content TEXT NOT NULL,
    image_urls JSON,  -- 可以包含多个图片
    likes_count INTEGER DEFAULT 0,
    comments_count INTEGER DEFAULT 0,
    shares_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP,
    
    INDEX idx_user_id (user_id),
    INDEX idx_created_at (created_at)
);

-- 评论表
CREATE TABLE comments (
    id SERIAL PRIMARY KEY,
    post_id INTEGER NOT NULL FOREIGN KEY REFERENCES posts(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL FOREIGN KEY REFERENCES users(id),
    parent_comment_id INTEGER FOREIGN KEY REFERENCES comments(id),  -- 用于回复
    content TEXT NOT NULL,
    likes_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_post_id (post_id),
    INDEX idx_user_id (user_id)
);

-- 点赞表
CREATE TABLE likes (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL FOREIGN KEY REFERENCES users(id),
    post_id INTEGER FOREIGN KEY REFERENCES posts(id),
    comment_id INTEGER FOREIGN KEY REFERENCES comments(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE KEY unique_like (user_id, post_id, comment_id),
    INDEX idx_user_id (user_id),
    CHECK ((post_id IS NOT NULL AND comment_id IS NULL) OR (post_id IS NULL AND comment_id IS NOT NULL))
);

-- 聊天消息表
CREATE TABLE chat_messages (
    id SERIAL PRIMARY KEY,
    sender_id INTEGER NOT NULL FOREIGN KEY REFERENCES users(id),
    recipient_id INTEGER FOREIGN KEY REFERENCES users(id),  -- NULL表示群聊
    group_id INTEGER FOREIGN KEY REFERENCES chat_groups(id),
    content TEXT NOT NULL,
    message_type VARCHAR(20) DEFAULT 'TEXT',  -- TEXT, IMAGE, FILE, VOICE
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_sender_recipient (sender_id, recipient_id),
    INDEX idx_group (group_id),
    INDEX idx_created_at (created_at)
);

-- 聊天群组表
CREATE TABLE chat_groups (
    id SERIAL PRIMARY KEY,
    group_name VARCHAR(100) NOT NULL,
    creator_id INTEGER NOT NULL FOREIGN KEY REFERENCES users(id),
    description TEXT,
    avatar_url VARCHAR(255),
    member_count INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_creator (creator_id)
);

-- 群组成员表
CREATE TABLE group_members (
    id SERIAL PRIMARY KEY,
    group_id INTEGER NOT NULL FOREIGN KEY REFERENCES chat_groups(id),
    user_id INTEGER NOT NULL FOREIGN KEY REFERENCES users(id),
    role VARCHAR(20) DEFAULT 'MEMBER',  -- ADMIN, MODERATOR, MEMBER
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE KEY unique_member (group_id, user_id)
);

-- 用户通知表
CREATE TABLE notifications (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL FOREIGN KEY REFERENCES users(id),
    type VARCHAR(50),  -- FRIEND_REQUEST, COMMENT, LIKE, MESSAGE, TRANSFER
    actor_id INTEGER FOREIGN KEY REFERENCES users(id),  -- 发起人
    related_id INTEGER,  -- 相关对象ID (post_id, message_id等)
    content VARCHAR(255),
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_user_id (user_id),
    INDEX idx_created_at (created_at),
    INDEX idx_is_read (is_read)
);

-- 用户个人资料表（扩展）
CREATE TABLE user_profiles (
    id SERIAL PRIMARY KEY,
    user_id INTEGER UNIQUE NOT NULL FOREIGN KEY REFERENCES users(id),
    bio TEXT,
    avatar_url VARCHAR(255),
    background_url VARCHAR(255),
    location VARCHAR(100),
    website VARCHAR(255),
    followers_count INTEGER DEFAULT 0,
    following_count INTEGER DEFAULT 0,
    posts_count INTEGER DEFAULT 0,
    verified BOOLEAN DEFAULT FALSE,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## 第六部分：API端点完整列表

### 6.1 新增社交API

```python
# routes/social/friends.py

@router.get("/friends")
async def get_friends(
    user_id: int,
    skip: int = Query(0),
    limit: int = Query(20)
):
    """获取用户的好友列表"""
    pass

@router.post("/friends/{friend_id}/request")
async def send_friend_request(
    friend_id: int,
    current_user: User = Depends(get_current_user)
):
    """发送好友请求"""
    pass

@router.post("/friends/{friend_id}/accept")
async def accept_friend_request(
    friend_id: int,
    current_user: User = Depends(get_current_user)
):
    """接受好友请求"""
    pass

@router.delete("/friends/{friend_id}")
async def remove_friend(
    friend_id: int,
    current_user: User = Depends(get_current_user)
):
    """删除好友"""
    pass

# routes/social/posts.py

@router.get("/posts/feed")
async def get_feed(
    current_user: User = Depends(get_current_user),
    skip: int = Query(0),
    limit: int = Query(20)
):
    """获取用户的动态流"""
    pass

@router.post("/posts")
async def create_post(
    content: str,
    images: Optional[List[UploadFile]] = File(None),
    current_user: User = Depends(get_current_user)
):
    """创建新帖子"""
    pass

@router.post("/posts/{post_id}/like")
async def like_post(
    post_id: int,
    current_user: User = Depends(get_current_user)
):
    """点赞帖子"""
    pass

@router.post("/posts/{post_id}/comment")
async def comment_post(
    post_id: int,
    comment_text: str,
    current_user: User = Depends(get_current_user)
):
    """评论帖子"""
    pass

# routes/chat/messages.py

@router.get("/messages/{user_id}")
async def get_messages(
    user_id: int,
    current_user: User = Depends(get_current_user),
    skip: int = Query(0),
    limit: int = Query(50)
):
    """获取与某个用户的聊天记录"""
    pass

@router.post("/messages/{user_id}")
async def send_message(
    user_id: int,
    content: str,
    current_user: User = Depends(get_current_user)
):
    """发送私聊消息"""
    pass

@router.post("/groups")
async def create_group(
    group_name: str,
    description: Optional[str],
    current_user: User = Depends(get_current_user)
):
    """创建聊天群组"""
    pass

@router.post("/groups/{group_id}/messages")
async def send_group_message(
    group_id: int,
    content: str,
    current_user: User = Depends(get_current_user)
):
    """发送群聊消息"""
    pass

# routes/user/profile.py

@router.get("/profile/{user_id}")
async def get_user_profile(user_id: int):
    """获取用户资料"""
    pass

@router.put("/profile")
async def update_profile(
    bio: Optional[str],
    location: Optional[str],
    website: Optional[str],
    current_user: User = Depends(get_current_user)
):
    """更新个人资料"""
    pass

# routes/notifications.py

@router.get("/notifications")
async def get_notifications(
    current_user: User = Depends(get_current_user),
    unread_only: bool = False
):
    """获取用户通知"""
    pass

@router.post("/notifications/{notification_id}/read")
async def mark_notification_read(
    notification_id: int,
    current_user: User = Depends(get_current_user)
):
    """标记通知为已读"""
    pass
```

---

## 第七部分：实时通讯系统

### 7.1 WebSocket实现

```python
# services/websocket_service.py

from fastapi import WebSocket
from typing import Set, Dict
import json
from datetime import datetime

class ConnectionManager:
    """WebSocket连接管理器"""
    
    def __init__(self):
        # 存储在线用户: {user_id: websocket}
        self.active_connections: Dict[int, WebSocket] = {}
        # 存储用户和对方的连接关系（用于私聊）
        self.private_chats: Dict[str, Set[WebSocket]] = {}
        # 存储群组连接
        self.group_chats: Dict[int, Set[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, user_id: int):
        """用户连接"""
        await websocket.accept()
        self.active_connections[user_id] = websocket
        
        # 广播用户上线消息
        await self.broadcast_user_status(user_id, 'online')
    
    def disconnect(self, user_id: int):
        """用户断开连接"""
        if user_id in self.active_connections:
            del self.active_connections[user_id]
        
        # 广播用户离线消息
        # await self.broadcast_user_status(user_id, 'offline')
    
    async def broadcast_user_status(self, user_id: int, status: str):
        """广播用户状态"""
        message = {
            'type': 'user_status',
            'user_id': user_id,
            'status': status,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        for connection in self.active_connections.values():
            try:
                await connection.send_json(message)
            except:
                pass
    
    async def send_private_message(self, from_user: int, to_user: int, content: str):
        """发送私聊消息"""
        message = {
            'type': 'private_message',
            'from_user': from_user,
            'to_user': to_user,
            'content': content,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        # 发送给收件人
        if to_user in self.active_connections:
            await self.active_connections[to_user].send_json(message)
        
        # 发送给发件人（确认发送）
        if from_user in self.active_connections:
            await self.active_connections[from_user].send_json(message)
    
    async def send_group_message(self, group_id: int, from_user: int, content: str):
        """发送群聊消息"""
        message = {
            'type': 'group_message',
            'group_id': group_id,
            'from_user': from_user,
            'content': content,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        group_key = f'group_{group_id}'
        if group_key in self.group_chats:
            for connection in self.group_chats[group_key]:
                try:
                    await connection.send_json(message)
                except:
                    pass
    
    async def broadcast_notification(self, user_id: int, notification: dict):
        """发送通知给特定用户"""
        if user_id in self.active_connections:
            await self.active_connections[user_id].send_json({
                'type': 'notification',
                **notification,
                'timestamp': datetime.utcnow().isoformat()
            })

# 全局连接管理器
manager = ConnectionManager()

# routes/ws.py

from fastapi import APIRouter, WebSocket, Depends, Query
from app.core.dependencies import get_current_user_ws
from app.services.websocket_service import manager

router = APIRouter()

@router.websocket("/ws/{token}")
async def websocket_endpoint(websocket: WebSocket, token: str):
    """WebSocket端点"""
    try:
        # 验证token并获取用户ID
        user_id = await get_current_user_ws(token)
        
        # 连接用户
        await manager.connect(websocket, user_id)
        
        # 监听消息
        while True:
            data = await websocket.receive_json()
            
            # 处理不同类型的消息
            message_type = data.get('type')
            
            if message_type == 'private_message':
                await manager.send_private_message(
                    user_id,
                    data['to_user'],
                    data['content']
                )
            
            elif message_type == 'group_message':
                await manager.send_group_message(
                    data['group_id'],
                    user_id,
                    data['content']
                )
            
            elif message_type == 'typing':
                # 广播正在输入状态
                pass
            
            elif message_type == 'call':
                # 处理通话请求
                pass
    
    except Exception as e:
        print(f"WebSocket error: {e}")
    
    finally:
        manager.disconnect(user_id)
```

---

## 第八部分：完整React代码示例

### 8.1 个人资料页面组件

```typescript
// src/pages/Profile/ProfilePage.tsx

import React, { useState, useEffect } from 'react';
import styled from 'styled-components';
import { theme } from '../../styles/theme';
import { useParams } from 'react-router-dom';

const ProfileContainer = styled.div`
  max-width: 900px;
  margin: 0 auto;
`;

const CoverImage = styled.div`
  width: 100%;
  height: 300px;
  background: ${theme.colors.primary.gradient};
  border-radius: ${theme.borderRadius.xl};
  position: relative;
  overflow: hidden;
  
  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
`;

const ProfileHeader = styled.div`
  display: flex;
  gap: ${theme.spacing[6]};
  margin: -60px ${theme.spacing[6]} ${theme.spacing[8]} ${theme.spacing[6]};
  align-items: flex-end;
  position: relative;
  z-index: 10;
`;

const ProfileAvatar = styled.img`
  width: 150px;
  height: 150px;
  border-radius: ${theme.borderRadius.full};
  border: 4px solid white;
  object-fit: cover;
  box-shadow: ${theme.shadows.lg};
`;

const UserInfo = styled.div`
  flex: 1;
`;

const UserName = styled.h1`
  font-size: ${theme.typography.fontSize['3xl']};
  font-weight: ${theme.typography.fontWeight.bold};
  color: ${theme.colors.text.primary};
  margin: 0;
`;

const UserId = styled.p`
  color: ${theme.colors.text.secondary};
  margin: ${theme.spacing[2]} 0;
`;

const BioText = styled.p`
  color: ${theme.colors.text.primary};
  line-height: ${theme.typography.lineHeight.relaxed};
  margin: ${theme.spacing[2]} 0;
`;

const StatsContainer = styled.div`
  display: flex;
  gap: ${theme.spacing[8]};
  margin-top: ${theme.spacing[4]};
`;

const Stat = styled.div`
  display: flex;
  flex-direction: column;
`;

const StatValue = styled.span`
  font-size: ${theme.typography.fontSize.xl};
  font-weight: ${theme.typography.fontWeight.bold};
  color: ${theme.colors.primary.main};
`;

const StatLabel = styled.span`
  color: ${theme.colors.text.secondary};
  font-size: ${theme.typography.fontSize.sm};
`;

const ActionButtons = styled.div`
  display: flex;
  gap: ${theme.spacing[3]};
  margin-bottom: ${theme.spacing[8]};
`;

const Button = styled.button<{ variant?: 'primary' | 'secondary' }>`
  padding: ${theme.spacing[3]} ${theme.spacing[6]};
  border-radius: ${theme.borderRadius.lg};
  border: none;
  cursor: pointer;
  font-weight: ${theme.typography.fontWeight.semibold};
  transition: all ${theme.transitions.base};
  
  ${props => props.variant === 'primary' ? `
    background: ${theme.colors.primary.gradient};
    color: white;
    
    &:hover {
      transform: translateY(-2px);
      box-shadow: ${theme.shadows.lg};
    }
  ` : `
    background: ${theme.colors.grey[100]};
    color: ${theme.colors.text.primary};
    
    &:hover {
      background: ${theme.colors.grey[200]};
    }
  `}
`;

const ContentTabs = styled.div`
  display: flex;
  gap: ${theme.spacing[4]};
  border-bottom: 1px solid ${theme.colors.grey[200]};
  margin-bottom: ${theme.spacing[6]};
`;

const Tab = styled.button<{ active: boolean }>`
  padding: ${theme.spacing[3]} ${theme.spacing[4]};
  background: none;
  border: none;
  border-bottom: 2px solid ${props => props.active ? theme.colors.primary.main : 'transparent'};
  color: ${props => props.active ? theme.colors.primary.main : theme.colors.text.secondary};
  cursor: pointer;
  font-weight: ${theme.typography.fontWeight.semibold};
  transition: all ${theme.transitions.base};
  
  &:hover {
    color: ${theme.colors.primary.main};
  }
`;

const PostGrid = styled.div`
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  gap: ${theme.spacing[4]};
`;

const ProfilePage: React.FC = () => {
  const { userId } = useParams<{ userId: string }>();
  const [activeTab, setActiveTab] = useState('posts');
  const [userData, setUserData] = useState<any>(null);
  const [isFriend, setIsFriend] = useState(false);
  
  useEffect(() => {
    // 获取用户数据
    // fetchUserData(userId);
  }, [userId]);
  
  return (
    <ProfileContainer>
      {/* 封面 */}
      <CoverImage>
        <img src="https://via.placeholder.com/1200x300" alt="cover" />
      </CoverImage>
      
      {/* 用户头部 */}
      <ProfileHeader>
        <ProfileAvatar src="https://via.placeholder.com/150" alt="avatar" />
        <UserInfo>
          <UserName>李四</UserName>
          <UserId>@lisi</UserId>
          <BioText>
            🚀 加密爱好者 | 区块链开发者 | 社区活跃成员
            📍 中国 | 🔗 https://example.com
          </BioText>
          <StatsContainer>
            <Stat>
              <StatValue>245</StatValue>
              <StatLabel>推文</StatLabel>
            </Stat>
            <Stat>
              <StatValue>1.2K</StatValue>
              <StatLabel>粉丝</StatLabel>
            </Stat>
            <Stat>
              <StatValue>456</StatValue>
              <StatLabel>关注</StatLabel>
            </Stat>
          </StatsContainer>
        </UserInfo>
      </ProfileHeader>
      
      {/* 操作按钮 */}
      <ActionButtons>
        <Button variant="primary">
          {isFriend ? '已关注' : '关注'}
        </Button>
        <Button variant="secondary">发私信</Button>
      </ActionButtons>
      
      {/* 标签页 */}
      <ContentTabs>
        <Tab active={activeTab === 'posts'} onClick={() => setActiveTab('posts')}>
          帖子
        </Tab>
        <Tab active={activeTab === 'likes'} onClick={() => setActiveTab('likes')}>
          点赞
        </Tab>
        <Tab active={activeTab === 'media'} onClick={() => setActiveTab('media')}>
          媒体
        </Tab>
      </ContentTabs>
      
      {/* 内容展示 */}
      {activeTab === 'posts' && (
        <PostGrid>
          {/* 帖子卡片 */}
        </PostGrid>
      )}
    </ProfileContainer>
  );
};

export default ProfilePage;
```

---

## 总结：完整系统功能清单

### ✅ 用户端功能

| 模块 | 功能 | 页面 | API |
|------|------|------|-----|
| **钱包** | 充值/提现/转账 | WalletPage | POST /wallet/deposit |
| **社交** | 发布/点赞/评论 | FeedPage | POST /posts |
| **聊天** | 私聊/群聊/通知 | ChatPage | WS /ws |
| **个人** | 资料/等级/推荐 | ProfilePage | GET /profile |
| **发现** | 用户/话题/热点 | ExplorePage | GET /explore |

### ✅ 管理端功能

| 模块 | 功能 |
|------|------|
| **用户管理** | 查看/禁用/调整等级 |
| **内容审核** | 审核帖子/评论/用户 |
| **交易审批** | 审批充值/提现 |
| **数据分析** | 用户统计/交易统计 |

### 🎯 技术栈

- **前端**: React + TypeScript + Styled-Components + Redux + WebSocket
- **后端**: FastAPI + PostgreSQL + Redis + Celery
- **区块链**: Web3.py + Alchemy RPC
- **实时**: WebSocket + Redis Pub/Sub
- **部署**: Docker + Docker-Compose

这是一个**完整的、生产级别的区块链社交钱包平台**！所有代码可以直接交给通义灵码实现！🚀
