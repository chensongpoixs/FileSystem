"""
@author chensong
@date 2025-04-26
@brief Web服务器模块（Web Server Module）

提供Web界面查看服务器状态、房间信息、人员信息和系统资源使用情况。
使用Flask-SocketIO实现WebSocket实时推送。
"""

from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO, emit
import psutil
import platform
import threading
import time
import os
import sys
from datetime import datetime

# 添加 src 目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class WebServer:
    """
    @author chensong
    @date 2025-04-26
    @brief Web服务器类（Web Server Class）
    
    提供Web界面和WebSocket实时推送，用于查看服务器状态信息。
    包括房间列表、房间内人员信息、系统CPU和内存使用情况等。
    
    Web功能：
    1. 房间信息展示：实时显示所有房间及其详细信息
    2. 人员信息展示：实时显示每个房间内的用户列表
    3. 系统监控：实时推送CPU和内存使用情况
    4. WebSocket推送：使用WebSocket实现实时数据推送
    
    @note 使用Flask-SocketIO框架，在独立线程中运行
    @note 与SocketServer共享数据，需要传入SocketServer实例
    @note 通过WebSocket实时推送数据，无需轮询
    """
    
    def __init__(self, socket_server, host='0.0.0.0', port=5000):
        """
        @author chensong
        @date 2025-04-26
        @brief 初始化Web服务器（Initialize Web Server）
        
        创建Flask-SocketIO应用实例，配置路由和WebSocket事件。
        
        @param socket_server SocketServer Socket服务器实例，用于获取房间和连接信息
        @param host str Web服务器监听地址（默认 '0.0.0.0'）
        @param port int Web服务器监听端口（默认 5000）
        
        @note Web服务器需要访问SocketServer的rooms和connections数据
        """
        self.socket_server = socket_server
        self.host = host
        self.port = port
        
        # 获取项目根目录
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        template_dir = os.path.join(project_root, 'web', 'templates')
        static_dir = os.path.join(project_root, 'web', 'static')
        
        self.app = Flask(__name__, 
                        template_folder=template_dir,
                        static_folder=static_dir)
        self.socketio = SocketIO(self.app, cors_allowed_origins="*", async_mode='threading')
        self.running = False
        self.thread = None
        self.broadcast_thread = None
        
        # 配置路由和WebSocket事件
        self._setup_routes()
        self._setup_socketio_events()
    
    def _setup_routes(self):
        """
        @author chensong
        @date 2025-04-26
        @brief 配置路由（Setup Routes）
        
        配置所有Web路由，包括页面路由和API路由。
        """
        @self.app.route('/')
        def index():
            """主页：显示服务器监控面板"""
            return render_template('index.html')
        
        @self.app.route('/api/rooms')
        def api_rooms():
            """API: 获取所有房间信息（兼容旧接口）"""
            return jsonify(self.get_rooms_info())
        
        @self.app.route('/api/system')
        def api_system():
            """API: 获取系统信息（兼容旧接口）"""
            return jsonify(self.get_system_info())
        
        @self.app.route('/api/status')
        def api_status():
            """API: 获取服务器整体状态（兼容旧接口）"""
            return jsonify(self.get_server_status())
    
    def _setup_socketio_events(self):
        """
        @author chensong
        @date 2025-04-26
        @brief 配置WebSocket事件（Setup WebSocket Events）
        
        配置WebSocket连接、断开和消息事件处理。
        """
        @self.socketio.on('connect')
        def handle_connect():
            """
            @author chensong
            @date 2025-04-26
            @brief 处理WebSocket连接（Handle WebSocket Connection）
            
            客户端连接时，立即发送当前所有数据。
            """
            print(f"[WebSocket] 客户端已连接")
            # 立即发送所有数据
            self.socketio.emit('server_status', self.get_server_status())
            self.socketio.emit('rooms_info', self.get_rooms_info())
            self.socketio.emit('system_info', self.get_system_info())
        
        @self.socketio.on('disconnect')
        def handle_disconnect():
            """
            @author chensong
            @date 2025-04-26
            @brief 处理WebSocket断开（Handle WebSocket Disconnection）
            """
            print(f"[WebSocket] 客户端已断开")
        
        @self.socketio.on('request_update')
        def handle_request_update():
            """
            @author chensong
            @date 2025-04-26
            @brief 处理更新请求（Handle Update Request）
            
            客户端请求更新数据时，立即推送所有数据。
            """
            self.socketio.emit('server_status', self.get_server_status())
            self.socketio.emit('rooms_info', self.get_rooms_info())
            self.socketio.emit('system_info', self.get_system_info())
    
    def start_broadcast(self):
        """
        @author chensong
        @date 2025-04-26
        @brief 启动数据广播（Start Data Broadcast）
        
        在后台线程中定期推送系统信息和房间信息。
        每2秒推送一次系统信息，房间信息变化时立即推送。
        """
        if self.broadcast_thread and self.broadcast_thread.is_alive():
            return
        
        def broadcast_loop():
            last_rooms_hash = None
            while self.running:
                try:
                    # 每2秒推送系统信息
                    system_info = self.get_system_info()
                    self.socketio.emit('system_info', system_info)
                    
                    # 每2秒推送服务器状态
                    server_status = self.get_server_status()
                    self.socketio.emit('server_status', server_status)
                    
                    # 检查房间信息是否变化
                    rooms_info = self.get_rooms_info()
                    current_rooms_hash = hash(str(rooms_info))
                    
                    if current_rooms_hash != last_rooms_hash:
                        # 房间信息变化，立即推送
                        self.socketio.emit('rooms_info', rooms_info)
                        last_rooms_hash = current_rooms_hash
                    
                    time.sleep(2)  # 每2秒推送一次
                    
                except Exception as e:
                    print(f"[WebSocket] 广播错误: {e}")
                    time.sleep(2)
        
        self.broadcast_thread = threading.Thread(target=broadcast_loop, daemon=True)
        self.broadcast_thread.start()
        print(f"[WebSocket] 数据广播已启动")
    
    def notify_rooms_changed(self):
        """
        @author chensong
        @date 2025-04-26
        @brief 通知房间信息变化（Notify Rooms Changed）
        
        当房间信息发生变化时（用户加入/离开），立即推送更新。
        由SocketServer在房间变化时调用。
        """
        if self.running:
            rooms_info = self.get_rooms_info()
            self.socketio.emit('rooms_info', rooms_info)
    
    def get_rooms_info(self):
        """
        @author chensong
        @date 2025-04-26
        @brief 获取房间信息（Get Rooms Information）
        
        获取所有房间的详细信息，包括房间ID、名称、创建时间、
        房间内的人员列表等。
        
        @return dict 包含房间列表的字典
        
        房间信息结构：
        - room_id: 房间ID
        - room_name: 房间名称
        - created_time: 创建时间
        - user_count: 用户数量
        - users: 用户列表（包含连接ID、用户名等）
        """
        rooms_data = []
        
        for room_id, room in self.socket_server.rooms.items():
            users = []
            for conn_id in room.get_connection_list():
                conn_info = room.get_connection_info(conn_id)
                users.append({
                    'connection_id': conn_id,
                    'username': conn_info.get('username', 'Unknown'),
                    'join_time': conn_info.get('join_time', 'N/A')
                })
            
            rooms_data.append({
                'room_id': room_id,
                'room_name': room.room_name,
                'created_time': datetime.fromtimestamp(room.created_time).strftime('%Y-%m-%d %H:%M:%S'),
                'user_count': len(room.connections),
                'users': users
            })
        
        return {
            'rooms': rooms_data,
            'total_rooms': len(rooms_data),
            'total_users': sum(len(room.connections) for room in self.socket_server.rooms.values()),
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    
    def get_system_info(self):
        """
        @author chensong
        @date 2025-04-26
        @brief 获取系统信息（Get System Information）
        
        获取服务器系统的CPU、内存、磁盘等资源使用情况。
        
        @return dict 包含系统信息的字典
        
        系统信息包括：
        - cpu_percent: CPU使用率（%）
        - cpu_count: CPU核心数
        - memory_total: 总内存（GB）
        - memory_used: 已用内存（GB）
        - memory_percent: 内存使用率（%）
        - disk_usage: 磁盘使用情况
        - platform: 操作系统信息
        """
        # CPU信息
        cpu_percent = psutil.cpu_percent(interval=0.1)
        cpu_count = psutil.cpu_count()
        
        # 获取每个CPU核心的使用率
        cpu_per_core = psutil.cpu_percent(interval=0.1, percpu=True)
        
        # 内存信息
        memory = psutil.virtual_memory()
        memory_total_gb = memory.total / (1024 ** 3)
        memory_used_gb = memory.used / (1024 ** 3)
        memory_percent = memory.percent
        
        # 磁盘信息（跨平台支持）
        if platform.system() == 'Windows':
            disk = psutil.disk_usage('C:\\')
        else:
            disk = psutil.disk_usage('/')
        disk_total_gb = disk.total / (1024 ** 3)
        disk_used_gb = disk.used / (1024 ** 3)
        disk_percent = disk.percent
        
        return {
            'cpu': {
                'percent': cpu_percent,
                'count': cpu_count,
                'per_core': cpu_per_core,
                'frequency': psutil.cpu_freq().current if hasattr(psutil.cpu_freq(), 'current') else None
            },
            'memory': {
                'total_gb': round(memory_total_gb, 2),
                'used_gb': round(memory_used_gb, 2),
                'available_gb': round(memory.available / (1024 ** 3), 2),
                'percent': memory_percent,
                'total_bytes': memory.total,
                'used_bytes': memory.used,
                'available_bytes': memory.available
            },
            'disk': {
                'total_gb': round(disk_total_gb, 2),
                'used_gb': round(disk_used_gb, 2),
                'free_gb': round(disk.free / (1024 ** 3), 2),
                'percent': disk_percent
            },
            'platform': {
                'system': platform.system(),
                'release': platform.release(),
                'version': platform.version(),
                'machine': platform.machine(),
                'processor': platform.processor()
            },
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    
    def get_server_status(self):
        """
        @author chensong
        @date 2025-04-26
        @brief 获取服务器状态（Get Server Status）
        
        获取Socket服务器的整体状态信息。
        
        @return dict 包含服务器状态的字典
        """
        return {
            'running': self.socket_server.running,
            'host': self.socket_server.host,
            'port': self.socket_server.port,
            'total_connections': len(self.socket_server.connections),
            'total_rooms': len(self.socket_server.rooms),
            'uptime_seconds': int(time.time() - getattr(self.socket_server, 'start_time', time.time())),
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    
    def start(self):
        """
        @author chensong
        @date 2025-04-26
        @brief 启动Web服务器（Start Web Server）
        
        在独立线程中启动Flask-SocketIO Web服务器，并启动数据广播。
        
        @note 使用daemon线程，主程序退出时自动停止
        """
        if self.running:
            return
        
        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
        
        # 等待服务器启动后启动广播
        time.sleep(1)
        self.start_broadcast()
        
        print(f"[Web服务器] 已启动，访问地址: http://{self.host}:{self.port}")
        print(f"[WebSocket] 实时数据推送已启用")
    
    def _run(self):
        """
        @author chensong
        @date 2025-04-26
        @brief 运行Web服务器（Run Web Server）
        
        Flask-SocketIO应用的运行方法，在独立线程中执行。
        """
        try:
            self.socketio.run(self.app, host=self.host, port=self.port, 
                            debug=False, use_reloader=False, allow_unsafe_werkzeug=True)
        except Exception as e:
            print(f"[Web服务器] 错误: {e}")
            self.running = False
    
    def stop(self):
        """
        @author chensong
        @date 2025-04-26
        @brief 停止Web服务器（Stop Web Server）
        
        停止Web服务器运行。
        """
        self.running = False
        # Flask-SocketIO在daemon线程中运行，主程序退出时会自动停止
