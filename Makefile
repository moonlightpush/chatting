# ChatX 项目快捷命令

# 一键启动所有服务（PostgreSQL + Redis + 后端 + 前端）
dev:
	@echo "🚀 启动所有服务..."
	@brew services start postgresql@15 2>/dev/null; brew services start redis 2>/dev/null
	@echo "✅ 数据库服务已启动"
	@cd backend && uvicorn app.main:app --reload --port 8000 & echo $$! > ../.backend.pid
	@sleep 2
	@cd frontend && npm run dev -- --host & echo $$! > ../.frontend.pid
	@echo "✅ 全部启动完成"
	@echo "   后端: http://localhost:8000"
	@echo "   前端: http://localhost:5173"

# 一键停止前后端
stop:
	@echo "🛑 停止服务..."
	@-kill $$(cat .backend.pid 2>/dev/null) 2>/dev/null; rm -f .backend.pid
	@-kill $$(cat .frontend.pid 2>/dev/null) 2>/dev/null; rm -f .frontend.pid
	@-pkill -f "uvicorn app.main:app" 2>/dev/null
	@-pkill -f "vite" 2>/dev/null
	@echo "✅ 前后端已停止"

# 一键停止所有（包括数据库服务）
stop-all: stop
	@brew services stop postgresql@15
	@brew services stop redis
	@echo "✅ 所有服务已停止"

# 初始化本地数据库（首次运行一次就行）
setup-db:
	@echo "🔧 创建数据库用户和数据库..."
	-createuser -s chatx
	psql postgres -c "ALTER USER chatx PASSWORD 'chatx_dev_password';"
	-createdb chatx -O chatx
	@echo "✅ 数据库就绪"

# 安装后端依赖
install:
	cd backend && pip3 install -r requirements.txt

# 启动后端
backend:
	cd backend && uvicorn app.main:app --reload --port 8000

# 启动前端
frontend:
	cd frontend && npm run dev -- --host

# 一键初始化（首次用）：建库 + 装依赖
init: setup-db install
	@echo "✅ 初始化完成，运行 make dev 一键启动"

# 启动本地服务（PostgreSQL + Redis）
services-start:
	brew services start postgresql@15
	brew services start redis

# 停止本地服务
services-stop:
	brew services stop postgresql@15
	brew services stop redis

# 查看服务状态
status:
	brew services list

.PHONY: dev stop stop-all setup-db install backend frontend init services-start services-stop status
