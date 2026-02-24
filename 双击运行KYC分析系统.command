#!/bin/bash
cd "$(dirname "$0")"

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "首次运行，正在创建虚拟环境..."
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
else
    source venv/bin/activate
fi

# 释放可能被占用的端口
lsof -ti:8502 | xargs kill -9 2>/dev/null
sleep 1

echo "正在启动 保险KYC客户分析系统..."
streamlit run streamlit_app.py --server.port 8502
