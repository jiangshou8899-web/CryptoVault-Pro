#!/bin/bash

# 生产环境初始化脚本

echo "Initializing CryptoVault Pro Production Environment..."

# 创建SSL证书目录
mkdir -p ssl/certs

# 创建日志目录
mkdir -p logs

# 设置权限
chmod +x ./generate_ssl.sh

# 初始化数据库
echo "Initializing database..."
docker-compose -f docker-compose.prod.yml up -d db

# 等待数据库启动
echo "Waiting for database to start..."
sleep 10

# 运行数据库迁移
echo "Running database migrations..."
docker-compose -f docker-compose.prod.yml run --rm backend alembic upgrade head

# 创建初始管理员用户
echo "Creating initial admin user..."
docker-compose -f docker-compose.prod.yml run --rm backend python scripts/create_admin.py

# 启动所有服务
echo "Starting all services..."
docker-compose -f docker-compose.prod.yml up -d

echo "Production environment initialized successfully!"
echo "Access the application at https://localhost"