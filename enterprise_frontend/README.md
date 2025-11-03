# CryptoVault Pro 企业管理系统前端

CryptoVault Pro 是一个功能全面的企业级加密资产管理平台，提供用户管理、认证系统和管理员面板等功能。

## 功能特性

- 用户认证（注册、登录、双因素认证）
- 仪表板和数据分析
- 用户资料和设置管理
- 管理员面板（用户管理、KYC审批、审计日志）
- 响应式设计，支持移动端
- 国际化支持
- 实时数据更新
- 完整的错误处理机制

## 技术栈

- React 18
- TypeScript
- Redux Toolkit（状态管理）
- React Router（路由）
- Styled Components（样式）
- Axios（HTTP客户端）
- Recharts（数据可视化）
- Jest & React Testing Library（测试）

## 环境要求

- Node.js >= 14
- npm 或 yarn

## 快速开始

### 安装依赖

```bash
npm install
```

或使用 yarn：

```bash
yarn install
```

### 开发环境运行

```bash
npm start
```

或使用 yarn：

```bash
yarn start
```

应用将在 [http://localhost:3000](http://localhost:3000) 启动。

### 构建生产版本

```bash
npm run build
```

或使用 yarn：

```bash
yarn build
```

### 运行测试

```bash
npm test
```

或使用 yarn：

```bash
yarn test
```

## 项目结构

```
src/
├── components/          # 可复用的UI组件
├── pages/               # 页面组件
├── routes/              # 路由配置
├── store/               # Redux状态管理
├── services/            # API服务
├── hooks/               # 自定义Hooks
├── utils/               # 工具函数
├── styles/              # 样式文件
├── types/               # TypeScript类型定义
└── App.tsx              # 根组件
```

## 环境变量

创建 `.env` 文件并设置以下变量：

```
REACT_APP_API_BASE_URL=http://localhost:8000/api/v1
REACT_APP_APP_NAME=CryptoVault Pro
```

## Docker部署

构建Docker镜像：

```bash
docker build -t cryptovault-frontend .
```

运行容器：

```bash
docker run -p 3000:3000 cryptovault-frontend
```

## 代码规范

项目使用 ESLint 和 Prettier 保证代码质量：

```bash
# 检查代码规范
npm run lint

# 自动修复代码规范问题
npm run lint:fix

# 格式化代码
npm run format
```

## 测试

项目包含单元测试和集成测试：

```bash
# 运行测试
npm test

# 生成测试覆盖率报告
npm test -- --coverage
```

## 贡献

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 许可证

本项目仅供学习和参考使用。

## 联系方式

项目维护者：[Your Name]
项目链接：[https://github.com/yourusername/cryptovault-pro](https://github.com/yourusername/cryptovault-pro)