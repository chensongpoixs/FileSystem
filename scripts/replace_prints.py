#!/usr/bin/env python3
"""
批量替换 server.py 中的 print 语句为 logger 调用
"""
import re
import os

def replace_prints_in_server():
    server_file = os.path.join(os.path.dirname(__file__), '..', 'src', 'server.py')
    
    with open(server_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 替换 Room 类中的 print（需要传入 logger）
    # 由于 Room 类没有 logger，我们需要先修改 Room 类来接收 logger
    # 但为了简化，我们先替换 SocketServer 中的 print
    
    # 替换所有 self.logger 相关的 print（如果 Room 有 logger）
    # 替换 [服务器] 开头的 print
    patterns = [
        (r'print\(f"\[服务器\] ([^"]+)"\)', r'self.logger.info(f"[服务器] \1")'),
        (r'print\(f"\[房间 \{room\.room_name\}\] ([^"]+)"\)', r'self.logger.info(f"[房间 {room.room_name}] \1")'),
        (r'print\(f"\[房间 \{self\.room_name\}\] ([^"]+)"\)', r'self.logger.info(f"[房间 {self.room_name}] \1")'),
        (r'print\("=" \* 50\)', r'self.logger.info("=" * 50)'),
        (r'print\("      Python Socket 服务器 \(房间版\)"\)', r'self.logger.info("      Python Socket 服务器 (房间版)")'),
        (r'print\(f"监听地址: \{self\.host\}:\{self\.port\}"\)', r'self.logger.info(f"监听地址: {self.host}:{self.port}")'),
        (r'print\(f"Web监控: http://\{self\.web_server\.host\}:\{self\.web_server\.port\}"\)', r'self.logger.info(f"Web监控: http://{self.web_server.host}:{self.web_server.port}")'),
        (r'print\("按 Ctrl\+C 停止服务器"\)', r'self.logger.info("按 Ctrl+C 停止服务器")'),
        (r'print\("\[服务器\] 服务器已启动，等待连接\.\.\.\\n"\)', r'self.logger.info("[服务器] 服务器已启动，等待连接...")'),
        (r'print\(f"\[服务器\] 错误: \{e\}"\)', r'self.logger.error(f"[服务器] 错误: {e}")'),
        (r'print\("\\n\[服务器\] 收到中断信号，正在关闭\.\.\."\)', r'self.logger.warning("\\n[服务器] 收到中断信号，正在关闭...")'),
        (r'print\(f"\[服务器\] 致命错误: \{e\}"\)', r'self.logger.critical(f"[服务器] 致命错误: {e}")'),
        (r'print\("\[服务器\] 服务器已关闭"\)', r'self.logger.info("[服务器] 服务器已关闭")'),
        (r'print\(f"\[服务器\] 协议错误: \{e\}"\)', r'self.logger.error(f"[服务器] 协议错误: {e}")'),
        (r'print\(f"\[服务器\] 处理客户端时出错: \{e\}"\)', r'self.logger.exception(f"[服务器] 处理客户端时出错: {e}")'),
    ]
    
    for pattern, replacement in patterns:
        content = re.sub(pattern, replacement, content)
    
    with open(server_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("替换完成")

if __name__ == '__main__':
    replace_prints_in_server()

