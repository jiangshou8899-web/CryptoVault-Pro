# CryptoVault Pro 部署指南

## 简介

本文档介绍了如何部署 CryptoVault Pro 应用程序。我们提供了多种部署选项以适应不同的环境和需求。

## 部署选项

### 1. 本地开发部署（当前运行的简化版本）

当前您已经运行的简化版本可以通过以下方式访问：
- API 地址: http://localhost:8000
- API 文档: http://localhost:8000/docs
- 健康检查: http://localhost:8000/health

### 2. Docker 容器化部署（推荐用于生产环境）

#### 环境要求
- Docker 20.10+
- Docker Compose 1.27+

#### 部署步骤

1. 确保已安装 Docker 和 Docker Compose
2. 在项目根目录执行以下命令构建并启动服务：
   ```bash
   docker-compose up -d
   ```
3. 等待服务启动完成，可以通过以下地址访问：
   - API: http://localhost:8000
   - 文档: http://localhost:8000/docs
   - 数据库: localhost:5432

#### 停止服务
```bash
docker-compose down
```

#### 查看日志
```bash
docker-compose logs -f
```

### 3. 云平台部署

#### Railway（推荐）
1. 将代码推送到 GitHub 仓库
2. 在 [Railway](https://railway.app/) 创建新项目
3. 连接 GitHub 仓库
4. Railway 会自动检测并配置 Python 应用
5. 添加 PostgreSQL 数据库插件

#### Heroku
1. 安装 Heroku CLI
2. 登录 Heroku: `heroku login`
3. 在项目目录创建 Heroku 应用: `heroku create`
4. 部署应用: `git push heroku main`
5. 添加数据库: `heroku addons:create heroku-postgresql:hobby-dev`

## 配置说明

应用使用以下环境变量进行配置：
- `DATABASE_URL`: 数据库连接字符串
- `SECRET_KEY`: 应用密钥
- `ENVIRONMENT`: 运行环境 (development/production)

## 故障排除

### 依赖安装问题
如果遇到依赖安装问题，特别是在 Windows 系统上，建议使用 Docker 部署方式。

### 端口冲突
如果 8000 端口已被占用，可以修改 docker-compose.yml 中的端口映射。

### 数据库连接问题
确保数据库服务正常运行，并且连接字符串配置正确。