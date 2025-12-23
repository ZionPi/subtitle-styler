# 默认端口
PORT := 8000

# 伪目标，防止文件名冲突
.PHONY: help install run clean

help:
	@echo "可用命令:"
	@echo "  make install   - 安装依赖 (请先激活你的 Conda 环境)"
	@echo "  make run       - 启动本地开发服务器"
	@echo "  make clean     - 清理临时文件"

install:
	pip install -r requirements.txt

run:
	@echo "正在启动服务，访问地址: http://localhost:$(PORT)"
	uvicorn app.main:app --reload --host 0.0.0.0 --port $(PORT)

clean:
	find . -type d -name "__pycache__" -exec rm -r {} +
	find . -type f -name "*.pyc" -delete