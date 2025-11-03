@echo off
REM 生产环境初始化脚本 (Windows)

echo Initializing CryptoVault Pro Production Environment...

REM 创建SSL证书目录
if not exist "ssl\certs" mkdir ssl\certs

REM 创建日志目录
if not exist "logs" mkdir logs

REM 初始化数据库
echo Initializing database...
docker-compose -f docker-compose.prod.yml up -d db

REM 等待数据库启动
echo Waiting for database to start...
timeout /t 10 /nobreak >nul

REM 运行数据库迁移
echo Running database migrations...
docker-compose -f docker-compose.prod.yml run --rm backend alembic upgrade head

REM 创建初始管理员用户
echo Creating initial admin user...
docker-compose -f docker-compose.prod.yml run --rm backend python scripts/create_admin.py

REM 启动所有服务
echo Starting all services...
docker-compose -f docker-compose.prod.yml up -d

echo Production environment initialized successfully!
echo Access the application at https://localhost