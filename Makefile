# CryptoVault Pro Makefile

# 变量定义
PYTHON := python3
PIP := pip
DOCKER := docker
DOCKER_COMPOSE := docker-compose

# 默认目标
.PHONY: help
help:
	@echo "CryptoVault Pro - 企业级加密资产管理平台"
	@echo ""
	@echo "可用命令:"
	@echo "  help            显示此帮助信息"
	@echo "  install         安装后端依赖"
	@echo "  install-frontend 安装前端依赖"
	@echo "  run             运行后端开发服务器"
	@echo "  run-frontend    运行前端开发服务器"
	@echo "  test            运行后端测试"
	@echo "  test-frontend   运行前端测试"
	@echo "  build           构建后端Docker镜像"
	@echo "  build-frontend  构建前端Docker镜像"
	@echo "  up              启动所有服务"
	@echo "  down            停止所有服务"
	@echo "  logs            查看服务日志"
	@echo "  clean           清理构建文件"
	@echo "  init-db         初始化数据库"
	@echo "  migrate         运行数据库迁移"
	@echo "  lint            运行代码检查"
	@echo "  format          格式化代码"

# 安装后端依赖
.PHONY: install
install:
	$(PIP) install -r enterprise_backend/requirements.txt

# 安装前端依赖
.PHONY: install-frontend
install-frontend:
	cd enterprise_frontend && npm install

# 运行后端开发服务器
.PHONY: run
run:
	cd enterprise_backend && $(PYTHON) -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 运行前端开发服务器
.PHONY: run-frontend
run-frontend:
	cd enterprise_frontend && npm start

# 运行后端测试
.PHONY: test
test:
	cd enterprise_backend && $(PYTHON) -m pytest tests/ -v

# 运行前端测试
.PHONY: test-frontend
test-frontend:
	cd enterprise_frontend && npm test

# 构建后端Docker镜像
.PHONY: build
build:
	$(DOCKER) build -t cryptovault-backend -f enterprise_backend/Dockerfile .

# 构建前端Docker镜像
.PHONY: build-frontend
build-frontend:
	$(DOCKER) build -t cryptovault-frontend -f enterprise_frontend/Dockerfile .

# 启动所有服务
.PHONY: up
up:
	$(DOCKER_COMPOSE) up -d

# 停止所有服务
.PHONY: down
down:
	$(DOCKER_COMPOSE) down

# 查看服务日志
.PHONY: logs
logs:
	$(DOCKER_COMPOSE) logs -f

# 清理构建文件
.PHONY: clean
clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	rm -rf enterprise_frontend/node_modules
	rm -rf enterprise_frontend/build
	rm -rf enterprise_backend/*.egg-info
	rm -rf enterprise_backend/dist

# 初始化数据库
.PHONY: init-db
init-db:
	cd enterprise_backend && $(PYTHON) scripts/init_db.py

# 运行数据库迁移
.PHONY: migrate
migrate:
	cd enterprise_backend && alembic upgrade head

# 运行代码检查
.PHONY: lint
lint:
	cd enterprise_backend && pylint app/
	cd enterprise_frontend && npm run lint

# 格式化代码
.PHONY: format
format:
	cd enterprise_backend && black .
	cd enterprise_frontend && npm run format