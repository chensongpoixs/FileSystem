@echo off
REM Windows 测试脚本

echo ========================================
echo   Python Socket 通信系统 - 测试
echo ========================================
echo.

echo 1. 运行协议单元测试...
echo ----------------------------------------
python test_protocol.py
if %ERRORLEVEL% NEQ 0 (
    echo 协议测试失败!
    pause
    exit /b 1
)

echo.
echo 2. 启动服务器进行集成测试...
echo ----------------------------------------
echo 请在另一个终端运行: python client.py 127.0.0.1 8888 --test
echo.
echo 按任意键启动服务器...
pause > nul

python server.py

pause

