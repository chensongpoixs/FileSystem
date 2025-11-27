#!/bin/bash

# Linux/macOS 测试脚本

echo "========================================"
echo "  Python Socket 通信系统 - 测试"
echo "========================================"
echo

echo "1. 运行协议单元测试..."
echo "----------------------------------------"
python3 test_protocol.py
if [ $? -ne 0 ]; then
    echo "协议测试失败!"
    exit 1
fi

echo
echo "2. 启动服务器进行集成测试..."
echo "----------------------------------------"
echo "在后台启动服务器..."
python3 server.py &
SERVER_PID=$!

# 等待服务器启动
sleep 2

echo "运行客户端自动测试..."
python3 client.py 127.0.0.1 8888 --test

# 停止服务器
echo
echo "停止服务器..."
kill $SERVER_PID

echo
echo "========================================"
echo "✅ 所有测试完成!"
echo "========================================"

