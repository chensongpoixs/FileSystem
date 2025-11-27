"""
created: 		2025-4-26

author:			chensong

purpose:		 

输赢不重要，答案对你们有什么意义才重要。

光阴者，百代之过客也，唯有奋力奔跑，方能生风起时，是时代造英雄，英雄存在于时代。或许世人道你轻狂，可你本就年少啊。 看护好，自己的理想和激情。

我可能会遇到很多的人，听他们讲好2多的故事，我来写成故事或编成歌，用我学来的各种乐器演奏它。

然后还可能在一个国家遇到一个心仪我的姑娘，她可能会被我帅气的外表捕获，又会被我深邃的内涵吸引，在某个下雨的夜晚，她会全身淋透然后要在我狭小的住处换身上的湿衣服。

3小时候后她告诉我她其实是这个国家的公主，她愿意向父皇求婚。我不得已告诉她我是穿越而来的男主角，我始终要回到自己的世界。

然后我的身影慢慢消失，我看到她眼里的泪水，心里却没有任何痛苦，我才知道，原来我的心被丢掉了，我游历全世界的原因，就是要找回自己的本心。

于是我开始有意寻找各种各样失去心的人，我变成一块砖头，一颗树，一滴水，一朵白云，去听大家为什么会失去自己的本心。

我发现，刚出生的宝宝，本心还在，慢慢的，他们的本心就会消失，收到了各种黑暗之光的侵蚀。

从一次争论，到嫉妒和悲愤，还有委屈和痛苦，我看到一只只无形的手，把他们的本心扯碎，蒙蔽，偷走，再也回不到主人都身边。

我叫他本心猎手。他可能是和宇宙同在的级别 但是我并不害怕，我仔细回忆自己平淡的一生 寻找本心猎手的痕迹。

沿着自己的回忆，一个个的场景忽闪而过，最后发现，我的本心，在我写代码的时候，会回来。

安静，淡然，代码就是我的一切，写代码就是我本心回归的最好方式，我还没找到本心猎手，但我相信，顺着这个线索，我一定能顺藤摸瓜，把他揪出来。
"""
"""
Socket服务器端
支持房间功能和文件操作转发
"""

import socket
import threading
import time
import uuid
import os
import platform
import logging
from datetime import datetime
from collections import defaultdict
import sys
# 添加 src 目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from protocol import (
    Protocol, Message, MessageType, ProtocolException,
    create_login_response, create_room_message, create_directory_response,
    create_file_operation_response
)
from logger import get_server_logger


class Room:
    """
    @author chensong
    @date 2025-04-26
    @brief 房间类（Room Class）
    
    管理房间内的连接和消息转发。每个房间可以容纳多个用户连接，
    支持广播消息和点对点消息发送。
    
    房间功能：
    1. 连接管理：添加、移除连接，维护连接列表
    2. 消息转发：支持广播和点对点消息发送
    3. 用户信息：存储每个连接的用户名等信息
    
    房间属性：
    - room_id: 房间唯一标识（UUID）
    - room_name: 房间名称
    - room_password: 房间密码
    - connections: 连接字典 {connection_id: socket}
    - connection_info: 连接信息字典 {connection_id: {'username': ...}}
    - created_time: 房间创建时间
    
    @note 房间支持多个用户同时在线（无人数限制）
    @note 房间密码用于验证用户加入权限
    """
    def __init__(self, room_id: str, room_name: str, room_password: str, logger=None):
        """
        @author chensong
        @date 2025-04-26
        @brief 初始化房间对象（Initialize Room Object）
        
        创建新房间，初始化房间的基本信息和连接管理结构。
        
        @param room_id str 房间唯一标识（UUID格式）
        @param room_name str 房间名称，用于标识和查找房间
        @param room_password str 房间密码，用于验证用户加入权限
        
        @note 房间创建后会自动记录创建时间
        @note connections 和 connection_info 初始为空字典
        """
        self.room_id = room_id
        self.room_name = room_name
        self.room_password = room_password
        self.connections = {}  # {connection_id: client_socket}
        self.connection_info = {}  # {connection_id: {'username': username}}
        self.created_time = time.time()
        self.logger = logger  # 日志记录器（可选）
    
    def add_connection(self, connection_id: int, client_socket: socket.socket, username: str = ""):
        """
        @author chensong
        @date 2025-04-26
        @brief 添加连接到房间（Add Connection to Room）
        
        将客户端连接添加到房间，同时记录连接信息和用户名。
        连接添加后，该用户就可以接收房间内的消息。
        
        @param connection_id int 连接的唯一标识ID
        @param client_socket socket 客户端Socket连接对象
        @param username str 用户名，用于标识和显示（可选）
        
        @note 如果连接ID已存在，会覆盖之前的连接
        @note 添加连接后会自动更新房间人数统计
        
        使用示例：
        @code
        room.add_connection(connection_id=1, client_socket=socket, username='admin')
        @endcode
        """
        self.connections[connection_id] = client_socket
        self.connection_info[connection_id] = {
            'username': username,
            'join_time': time.strftime('%Y-%m-%d %H:%M:%S')
        }
        if self.logger:
            self.logger.info(f"[房间 {self.room_name}] 连接 {connection_id} ({username}) 加入，当前人数: {len(self.connections)}")
    
    def remove_connection(self, connection_id: int):
        """
        @author chensong
        @date 2025-04-26
        @brief 从房间移除连接（Remove Connection from Room）
        
        从房间中移除指定的连接，清理连接信息和Socket引用。
        当用户断开连接时调用此方法。
        
        @param connection_id int 要移除的连接ID
        
        @note 如果连接不存在，方法会安全地忽略
        @note 移除连接后会自动更新房间人数统计
        
        使用示例：
        @code
        room.remove_connection(connection_id=1)
        @endcode
        """
        if connection_id in self.connections:
            username = self.connection_info.get(connection_id, {}).get('username', '')
            del self.connections[connection_id]
            if connection_id in self.connection_info:
                del self.connection_info[connection_id]
            if self.logger:
                self.logger.info(f"[房间 {self.room_name}] 连接 {connection_id} ({username}) 离开，当前人数: {len(self.connections)}")
    
    def get_connection_list(self) -> list:
        """
        @author chensong
        @date 2025-04-26
        @brief 获取房间内所有连接的ID列表（Get Connection List）
        
        返回房间内所有活跃连接的ID列表，用于查询房间状态。
        
        @return list 连接ID列表
        
        @note 返回的列表是连接ID的副本，修改不会影响原始数据
        
        使用示例：
        @code
        connections = room.get_connection_list()
        print(f"房间内有 {len(connections)} 个连接")
        @endcode
        """
        return list(self.connections.keys())
    
    def get_connection_info(self, connection_id: int) -> dict:
        """
        @author chensong
        @date 2025-04-26
        @brief 获取连接信息（Get Connection Information）
        
        获取指定连接的详细信息，包括用户名等。
        
        @param connection_id int 连接ID
        
        @return dict 连接信息字典，如果连接不存在返回空字典
        
        @note 返回的字典包含 'username' 等字段
        
        使用示例：
        @code
        info = room.get_connection_info(connection_id=1)
        username = info.get('username', 'Unknown')
        @endcode
        """
        return self.connection_info.get(connection_id, {})
    
    def broadcast(self, message: Message, exclude_connection_id: int = None):
        """
        @author chensong
        @date 2025-04-26
        @brief 向房间内所有连接广播消息（Broadcast Message to Room）
        
        向房间内所有连接发送消息，可以排除指定的连接（通常是消息发送者）。
        用于实现房间内的消息广播功能。
        
        广播流程：
        1. 遍历房间内所有连接
        2. 排除指定的连接（如果提供）
        3. 向每个连接发送消息
        4. 统计成功发送的数量
        
        @param message Message 要广播的消息对象
        @param exclude_connection_id int 要排除的连接ID，通常为消息发送者（可选）
        
        @return int 成功发送消息的连接数量
        
        @note 如果某个连接发送失败，会记录错误但继续处理其他连接
        @note 返回的计数只包括成功发送的连接
        
        使用示例：
        @code
        # 广播给所有人（排除发送者）
        sent_count = room.broadcast(message, exclude_connection_id=sender_id)
        print(f"已发送给 {sent_count} 个用户")
        @endcode
        """
        sent_count = 0
        for conn_id, sock in self.connections.items():
            if conn_id != exclude_connection_id:
                try:
                    Protocol.send_message(sock, message)
                    sent_count += 1
                except Exception as e:
                    self.logger.info(f"[房间 {self.room_name}] 向连接 {conn_id} 发送消息失败: {e}")
        return sent_count
    
    def send_to(self, connection_id: int, message: Message):
        """
        @author chensong
        @date 2025-04-26
        @brief 向指定连接发送消息（Send Message to Specific Connection）
        
        向房间内指定的连接发送点对点消息，用于实现私密通信。
        
        @param connection_id int 目标连接的ID
        @param message Message 要发送的消息对象
        
        @return bool 发送是否成功
        
        @note 如果连接不存在，返回 False
        @note 如果发送过程中出错，返回 False 并记录错误
        
        使用示例：
        @code
        if room.send_to(connection_id=2, message=msg):
            print("消息发送成功")
        else:
            print("消息发送失败")
        @endcode
        """
        if connection_id in self.connections:
            try:
                Protocol.send_message(self.connections[connection_id], message)
                return True
            except Exception as e:
                self.logger.info(f"[房间 {self.room_name}] 向连接 {connection_id} 发送消息失败: {e}")
                return False
        return False


class SocketServer:
    """
    @author chensong
    @date 2025-04-26
    @brief Socket服务器类（Socket Server Class）
    
    实现多客户端并发连接的Socket服务器，支持房间管理和目录查询功能。
    服务器为每个客户端连接创建独立线程，支持多用户同时在线。
    
    服务器功能：
    1. 连接管理：接受客户端连接，分配唯一连接ID
    2. 房间管理：创建房间、验证房间密码、管理房间内连接
    3. 消息处理：处理登录、目录查询等消息
    4. 目录查询：查询本地磁盘目录信息并返回结果
    
    服务器架构：
    - 主线程：接受客户端连接
    - 工作线程：每个客户端一个独立线程处理消息
    - 房间管理：维护房间列表和连接映射
    
    @note 服务器支持多客户端并发连接
    @note 使用线程锁保护连接ID生成
    @note 房间支持多个用户（无人数限制）
    """
    
    def __init__(self, host: str = '0.0.0.0', port: int = 8888):
        """
        @author chensong
        @date 2025-04-26
        @brief 初始化服务器对象（Initialize Server Object）
        
        创建服务器实例，初始化Socket、房间管理和连接管理相关的数据结构。
        
        @param host str 监听地址，'0.0.0.0' 表示监听所有网络接口（默认）
        @param port int 监听端口号（默认8888）
        
        @note host='0.0.0.0' 允许从任何网络接口连接
        @note host='127.0.0.1' 只允许本地连接
        @note 初始化时服务器未启动，需要调用 start() 方法
        
        使用示例：
        @code
        server = SocketServer(host='0.0.0.0', port=8888)
        server.start()
        @endcode
        """
        self.host = host
        self.port = port
        self.server_socket = None
        self.running = False
        self.clients = []
        self.start_time = time.time()  # 记录启动时间，用于计算运行时长
        
        # 房间管理
        self.rooms = {}  # {room_id: Room}
        self.room_by_name = {}  # {room_name: Room} 用于快速查找
        
        # 连接管理
        self.connections = {}  # {connection_id: {'socket': socket, 'room_id': room_id, 'username': username}}
        self.connection_counter = 0
        self.connection_lock = threading.Lock()
        
        # Web服务器（可选）
        self.web_server = None
        
        # 日志系统
        self.logger = get_server_logger(log_dir='logs', level=logging.INFO, backup_count=7)
        self.logger.info(f"Socket服务器初始化: host={host}, port={port}")
        
        # 日志系统
        self.logger = get_server_logger(log_dir='logs', level=logging.INFO, backup_count=7)
        self.logger.info(f"Socket服务器初始化: host={host}, port={port}")
    
    def generate_connection_id(self) -> int:
        """
        @author chensong
        @date 2025-04-26
        @brief 生成唯一的连接ID（Generate Unique Connection ID）
        
        为每个客户端连接生成唯一的递增ID，用于标识和追踪连接。
        使用线程锁确保ID生成的线程安全性。
        
        @return int 唯一的连接ID，从1开始递增
        
        @note 使用线程锁保护，确保多线程环境下ID的唯一性
        @note 连接ID在整个服务器生命周期内唯一
        
        使用示例：
        @code
        connection_id = server.generate_connection_id()
        print(f"新连接ID: {connection_id}")
        @endcode
        """
        with self.connection_lock:
            self.connection_counter += 1
            return self.connection_counter
    
    def get_or_create_room(self, room_name: str, room_password: str) -> Room:
        """
        @author chensong
        @date 2025-04-26
        @brief 获取或创建房间（Get or Create Room）
        
        根据房间名获取已存在的房间，或创建新房间。如果房间已存在，
        会验证房间密码是否正确。
        
        处理流程：
        1. 检查房间是否已存在
        2. 如果存在，验证密码
        3. 如果不存在或密码错误，创建新房间
        4. 返回房间对象
        
        @param room_name str 房间名称
        @param room_password str 房间密码
        
        @return Room 房间对象
        
        @throws ValueError 如果房间已存在但密码错误
        
        @note 房间ID使用UUID生成，确保全局唯一
        @note 房间名和房间ID都会记录，便于快速查找
        
        使用示例：
        @code
        try:
            room = server.get_or_create_room('room1', 'pass123')
        except ValueError as e:
            print(f"房间操作失败: {e}")
        @endcode
        """
        # 如果房间已存在，验证密码
        if room_name in self.room_by_name:
            room = self.room_by_name[room_name]
            if room.room_password == room_password:
                return room
            else:
                raise ValueError("房间密码错误")
        
        # 创建新房间
        room_id = str(uuid.uuid4())
        room = Room(room_id, room_name, room_password, logger=self.logger)
        self.rooms[room_id] = room
        self.room_by_name[room_name] = room
        self.logger.info(f"[服务器] 创建新房间: {room_name} (ID: {room_id})")
        return room
    
    def start(self):
        """
        @author chensong
        @date 2025-04-26
        @brief 启动服务器（Start Server）
        
        启动Socket服务器，开始监听客户端连接。服务器会为每个客户端
        连接创建独立的工作线程，支持多客户端并发访问。
        
        启动流程：
        1. 创建TCP Socket
        2. 设置Socket选项（SO_REUSEADDR）
        3. 绑定地址和端口
        4. 开始监听连接
        5. 循环接受客户端连接
        6. 为每个连接创建独立线程
        
        @note 服务器会一直运行直到收到中断信号（Ctrl+C）
        @note 使用超时机制定期检查 running 标志，便于优雅关闭
        @note 每个客户端连接在独立线程中处理，互不干扰
        
        使用示例：
        @code
        server = SocketServer(host='0.0.0.0', port=8888)
        server.start()  # 阻塞运行
        @endcode
        """
        try:
            # 创建TCP socket
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            
            # 设置socket选项
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            
            # 绑定地址
            self.server_socket.bind((self.host, self.port))
            
            # 开始监听
            self.server_socket.listen(10)
            
            self.running = True
            self.start_time = time.time()  # 更新启动时间
            
            self.logger.info("=" * 50)
            self.logger.info("      Python Socket 服务器 (房间版)")
            self.logger.info("=" * 50)
            self.logger.info(f"监听地址: {self.host}:{self.port}")
            if self.web_server:
                self.logger.info(f"Web监控: http://{self.web_server.host}:{self.web_server.port}")
            self.logger.info("按 Ctrl+C 停止服务器")
            self.logger.info("=" * 50)
            self.logger.info("[服务器] 服务器已启动，等待连接...")
            
            # 接受客户端连接
            while self.running:
                try:
                    # 设置超时以便定期检查running标志
                    self.server_socket.settimeout(1.0)
                    client_socket, client_address = self.server_socket.accept()
                    
                    # 为每个客户端创建新线程
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_socket, client_address),
                        daemon=True
                    )
                    client_thread.start()
                    self.clients.append(client_thread)
                    
                except socket.timeout:
                    continue
                except Exception as e:
                    if self.running:
                        self.logger.info(f"[服务器] 错误: {e}")
        
        except KeyboardInterrupt:
            self.logger.warning("\n[服务器] 收到中断信号，正在关闭...")
        except Exception as e:
            self.logger.info(f"[服务器] 致命错误: {e}")
        finally:
            self.stop()
    
    def stop(self):
        """
        @author chensong
        @date 2025-04-26
        @brief 停止服务器（Stop Server）
        
        停止服务器运行，关闭Socket连接。设置 running 标志为 False，
        关闭服务器Socket，停止接受新连接。
        
        @note 已建立的连接会继续处理，直到客户端断开
        @note 调用此方法后，start() 方法的循环会退出
        
        使用示例：
        @code
        server.stop()
        @endcode
        """
        self.running = False
        if self.server_socket:
            self.server_socket.close()
        self.logger.info("[服务器] 服务器已关闭")
    
    def handle_client(self, client_socket: socket.socket, client_address: tuple):
        """
        @author chensong
        @date 2025-04-26
        @brief 处理客户端连接（Handle Client Connection）
        
        在独立线程中处理客户端连接。首先接收登录消息，验证成功后
        进入房间消息处理循环。
        
        处理流程：
        1. 接收客户端发送的第一个消息（必须是登录消息）
        2. 验证消息类型，如果不是登录消息则拒绝
        3. 调用 handle_login 处理登录
        4. 如果登录成功，调用 handle_room_messages 处理房间消息
        5. 连接断开时清理资源
        
        @param client_socket socket 客户端Socket连接对象
        @param client_address tuple 客户端地址 (IP, port)
        
        @note 该方法在独立线程中运行，每个客户端一个线程
        @note 如果客户端未发送登录消息，会发送错误响应并断开
        @note 连接断开时会自动清理连接信息和房间信息
        
        使用示例：
        @code
        # 由 start() 方法自动调用
        client_thread = threading.Thread(
            target=self.handle_client,
            args=(client_socket, client_address)
        )
        @endcode
        """
        self.logger.info(f"[服务器] 客户端连接: {client_address[0]}:{client_address[1]}")
        
        connection_id = None
        room_id = None
        
        try:
            # 接收登录消息
            message = Protocol.receive_message(client_socket)
            
            self.logger.info(f"[服务器] 收到消息类型: {message.message_type.name}, 来自 {client_address}")
            
            # 处理登录消息
            if message.message_type == MessageType.LOGIN:
                connection_id, room_id = self.handle_login(client_socket, message, client_address)
                
                # 如果登录成功，继续处理房间内的消息
                if connection_id and room_id:
                    self.handle_room_messages(client_socket, connection_id, room_id)
            else:
                self.logger.info(f"[服务器] 未知消息类型: {message.message_type}")
                # 发送错误响应
                response = create_login_response(False, "请先登录")
                Protocol.send_message(client_socket, response)
        
        except ProtocolException as e:
            self.logger.info(f"[服务器] 协议错误: {e}")
        except Exception as e:
            self.logger.info(f"[服务器] 处理客户端时出错: {e}")
        finally:
            # 清理连接
            if connection_id:
                self.remove_connection(connection_id, room_id)
            client_socket.close()
            self.logger.info(f"[服务器] 客户端断开: {client_address[0]}:{client_address[1]}")
    
    def handle_login(self, client_socket: socket.socket, message: Message, client_address: tuple) -> tuple[int, str]:
        """
        @author chensong
        @date 2025-04-26
        @brief 处理登录消息（Handle Login Message）
        
        处理客户端登录请求，验证用户名、密码和房间信息。登录成功后
        分配连接ID，将用户添加到房间，并返回连接ID和房间ID。
        
        处理流程：
        1. 从 Protobuf 消息中提取用户名、密码、房间名、房间密码
        2. 验证用户名和密码（与预定义用户列表对比）
        3. 验证房间信息（获取或创建房间）
        4. 生成唯一连接ID
        5. 将连接添加到房间
        6. 记录连接信息
        7. 发送登录响应（成功或失败）
        
        @param client_socket socket 客户端Socket连接对象
        @param message Message 登录请求消息（LOGIN类型）
        @param client_address tuple 客户端地址 (IP, port)
        
        @return tuple[int, str] (connection_id, room_id) 元组，登录失败返回 (None, None)
        
        @note 用户名和密码验证使用硬编码的用户列表（可扩展为数据库验证）
        @note 房间支持多个用户，不限制人数
        @note 登录失败会发送错误响应，但不立即断开连接
        
        使用示例：
        @code
        connection_id, room_id = server.handle_login(client_socket, message, client_address)
        if connection_id:
            # 登录成功，继续处理房间消息
        @endcode
        """
        # 从 Protobuf 消息中获取数据
        login_req = message.protobuf_msg
        username = login_req.username
        password = login_req.password
        room_name = login_req.room_name
        room_password = login_req.room_password
        
        self.logger.info(f"[服务器] 收到登录请求: 用户名={username}, 房间={room_name}")
        
        # 验证用户名和密码
        valid_users = {
            'admin': 'admin123',
            'test': 'test123',
            'user': 'user123'
        }
        
        if username not in valid_users or valid_users[username] != password:
            response = create_login_response(
                success=False,
                message="用户名或密码错误"
            )
            Protocol.send_message(client_socket, response)
            self.logger.info(f"[服务器] 登录失败: 用户名={username}")
            return None, None
        
        # 验证房间
        try:
            if not room_name:
                raise ValueError("房间名不能为空")
            
            room = self.get_or_create_room(room_name, room_password)
            
            # 房间支持多个用户，不限制人数
            
            # 生成连接ID
            connection_id = self.generate_connection_id()
            
            # 添加到房间
            room.add_connection(connection_id, client_socket, username)
            
            # 记录连接信息
            self.connections[connection_id] = {
                'socket': client_socket,
                'room_id': room.room_id,
                'username': username
            }
            
            # 登录成功
            user_info = {
                'user_id': hash(username) % 10000,
                'username': username,
                'login_time': time.strftime("%Y-%m-%d %H:%M:%S")
            }
            
            response = create_login_response(
                success=True,
                message="登录成功，已加入房间",
                user_info=user_info,
                room_id=room.room_id,
                connection_id=connection_id
            )
            
            Protocol.send_message(client_socket, response)
            self.logger.info(f"[服务器] 登录成功: {username}, 连接ID={connection_id}, 房间={room_name}")
            
            # 通知Web服务器房间信息变化
            if self.web_server:
                self.web_server.notify_rooms_changed()
            
            return connection_id, room.room_id
            
        except ValueError as e:
            response = create_login_response(
                success=False,
                message=str(e)
            )
            Protocol.send_message(client_socket, response)
            self.logger.info(f"[服务器] 登录失败: {e}")
            return None, None
    
    def handle_room_messages(self, client_socket: socket.socket, connection_id: int, room_id: str):
        """
        @author chensong
        @date 2025-04-26
        @brief 处理房间内的消息（Handle Room Messages）
        
        在登录成功后，持续接收和处理房间内的消息。支持目录查询
        和房间消息转发功能。
        
        处理流程：
        1. 获取房间对象
        2. 循环接收消息
        3. 根据消息类型分发处理：
           - DIRECTORY_QUERY: 处理目录查询请求
           - ROOM_MESSAGE: 转发房间消息
        4. 连接断开或出错时退出循环
        
        @param client_socket socket 客户端Socket连接对象
        @param connection_id int 连接ID
        @param room_id str 房间ID
        
        @note 该方法会阻塞运行，直到连接断开或出错
        @note 目录查询会在服务器端执行，然后转发结果给客户端
        @note 房间消息支持广播和点对点发送
        
        使用示例：
        @code
        # 在 handle_client 中调用
        if connection_id and room_id:
            self.handle_room_messages(client_socket, connection_id, room_id)
        @endcode
        """
        room = self.rooms.get(room_id)
        if not room:
            return
        
        self.logger.info(f"[房间 {room.room_name}] 连接 {connection_id} 开始接收消息")
        
        while self.running:
            try:
                # 接收消息
                message = Protocol.receive_message(client_socket)
                
                if message.message_type == MessageType.DIRECTORY_QUERY:
                    # 目录查询请求，查询本地目录并转发响应
                    self.handle_directory_query(room, connection_id, message)
                
                elif message.message_type == MessageType.ROOM_MESSAGE:
                    # 房间消息，检查是否包含文件操作
                    room_msg = message.protobuf_msg
                    if room_msg.HasField('file_operation'):
                        # 处理文件操作请求
                        self.handle_file_operation(room, connection_id, room_msg.file_operation)
                    else:
                        # 普通房间消息，转发
                        self.handle_room_message(room, connection_id, message)
                
                else:
                    self.logger.info(f"[房间 {room.room_name}] 未知消息类型: {message.message_type}")
            
            except ProtocolException as e:
                self.logger.info(f"[房间 {room.room_name}] 协议错误: {e}")
                break
            except Exception as e:
                self.logger.info(f"[房间 {room.room_name}] 处理消息时出错: {e}")
                break
    
    def query_directory(self, path: str, query_type: str) -> list:
        """
        @author chensong
        @date 2025-04-26
        @brief 查询目录信息（Query Directory Information）
        
        根据查询类型查询本地文件系统的目录信息。支持查询磁盘列表、
        目录内容和文件/目录详细信息。
        
        查询类型说明：
        - "disks": 查询磁盘列表
          - Windows: 返回所有存在的盘符（A:\\, B:\\, C:\\, ...）
          - Linux/macOS: 返回根目录 "/"
        
        - "dir": 查询目录内容
          - 如果 path 为空，使用当前工作目录
          - 返回目录下所有文件和子目录的列表
          - 包含名称、路径、类型、大小、修改时间等信息
        
        - "file_info": 查询文件/目录详细信息
          - 返回指定文件或目录的详细信息
          - 包含名称、路径、类型、大小、修改时间等
        
        @param path str 查询路径，对于 "disks" 类型可为空
        @param query_type str 查询类型：disks、dir、file_info
        
        @return list 目录项列表，每个项是包含 name、path、is_directory、size、modified_time 的字典
        
        @throws FileNotFoundError 如果路径不存在
        @throws NotADirectoryError 如果路径不是目录（dir类型）
        
        @note 跨平台支持：Windows、Linux、macOS
        @note 对于无法访问的文件，会跳过并继续处理其他文件
        @note 目录的大小为0，文件的大小为实际字节数
        
        使用示例：
        @code
        # 查询磁盘列表
        disks = server.query_directory("", "disks")
        
        # 查询目录内容
        items = server.query_directory("C:\\Users", "dir")
        
        # 查询文件信息
        info = server.query_directory("/home/user/file.txt", "file_info")
        @endcode
        """
        items = []
        
        try:
            if query_type == "disks":
                # 查询磁盘列表
                if platform.system() == "Windows":
                    import string
                    for letter in string.ascii_uppercase:
                        disk = f"{letter}:\\"
                        if os.path.exists(disk):
                            items.append({
                                'name': disk,
                                'path': disk,
                                'is_directory': True,
                                'size': 0,
                                'modified_time': ''
                            })
                else:
                    # Linux/macOS
                    items.append({
                        'name': '/',
                        'path': '/',
                        'is_directory': True,
                        'size': 0,
                        'modified_time': ''
                    })
            
            elif query_type == "dir":
                # 查询目录内容
                if not path:
                    path = os.getcwd()
                
                if not os.path.exists(path):
                    raise FileNotFoundError(f"路径不存在: {path}")
                
                if not os.path.isdir(path):
                    raise NotADirectoryError(f"不是目录: {path}")
                
                for item_name in os.listdir(path):
                    item_path = os.path.join(path, item_name)
                    try:
                        stat_info = os.stat(item_path)
                        is_dir = os.path.isdir(item_path)
                        
                        items.append({
                            'name': item_name,
                            'path': item_path,
                            'is_directory': is_dir,
                            'size': stat_info.st_size if not is_dir else 0,
                            'modified_time': datetime.fromtimestamp(stat_info.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
                        })
                    except Exception as e:
                        # 跳过无法访问的文件
                        continue
            
            elif query_type == "file_info":
                # 查询文件信息
                if not os.path.exists(path):
                    raise FileNotFoundError(f"文件不存在: {path}")
                
                stat_info = os.stat(path)
                items.append({
                    'name': os.path.basename(path),
                    'path': path,
                    'is_directory': os.path.isdir(path),
                    'size': stat_info.st_size,
                    'modified_time': datetime.fromtimestamp(stat_info.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
                })
        
        except Exception as e:
            raise e
        
        return items
    
    def handle_directory_query(self, room: Room, from_connection_id: int, message: Message):
        """
        @author chensong
        @date 2025-04-26
        @brief 处理目录查询请求（Handle Directory Query Request）
        
        处理客户端发送的目录查询请求，在服务器端执行实际的目录查询
        操作，然后将结果封装为响应消息发送回客户端。
        
        处理流程：
        1. 从消息中提取查询类型和路径
        2. 调用 query_directory 执行实际查询
        3. 创建 DirectoryResponse 消息
        4. 封装为 RoomMessage 并发送给查询者
        5. 如果查询失败，发送错误响应
        
        @param room Room 房间对象
        @param from_connection_id int 发送查询请求的连接ID
        @param message Message DIRECTORY_QUERY 类型的消息
        
        @note 查询在服务器端执行，客户端可以查询服务器端的文件系统
        @note 查询结果只发送给查询者（点对点），不广播
        @note 查询失败时会发送包含错误信息的响应
        
        使用示例：
        @code
        # 在 handle_room_messages 中调用
        if message.message_type == MessageType.DIRECTORY_QUERY:
            self.handle_directory_query(room, connection_id, message)
        @endcode
        """
        query = message.protobuf_msg
        
        from_username = room.get_connection_info(from_connection_id).get('username', f'连接{from_connection_id}')
        self.logger.info(f"[房间 {room.room_name}] 收到目录查询: 来自 {from_username}({from_connection_id}), "
              f"类型={query.query_type}, 路径={query.path}")
        
        # 查询目录信息
        try:
            items = self.query_directory(query.path, query.query_type)
            
            # 创建目录响应
            dir_response = create_directory_response(
                connection_id=from_connection_id,
                success=True,
                path=query.path,
                message="查询成功",
                items=items
            )
            
            # 创建房间消息并转发给查询者
            room_msg = create_room_message(
                from_connection_id=0,  # 0表示服务器
                to_connection_id=from_connection_id,
                directory_response=dir_response.protobuf_msg,
                message=f"目录查询响应: {query.query_type}"
            )
            
            # 发送给查询者
            if room.send_to(from_connection_id, room_msg):
                self.logger.info(f"[房间 {room.room_name}] 已发送目录查询响应给 {from_username}({from_connection_id}), "
                      f"返回 {len(items)} 项")
            else:
                self.logger.info(f"[房间 {room.room_name}] 发送失败: 连接 {from_connection_id} 不存在")
        
        except Exception as e:
            # 查询失败，发送错误响应
            error_response = create_directory_response(
                connection_id=from_connection_id,
                success=False,
                path=query.path,
                message=str(e),
                items=[]
            )
            
            room_msg = create_room_message(
                from_connection_id=0,
                to_connection_id=from_connection_id,
                directory_response=error_response.protobuf_msg,
                message=f"目录查询失败: {str(e)}"
            )
            
            room.send_to(from_connection_id, room_msg)
            self.logger.info(f"[房间 {room.room_name}] 目录查询失败: {e}")
    
    def execute_file_operation(self, operation: str, path: str, content: str = "", 
                              content_bytes: bytes = b"", overwrite: bool = False, 
                              recursive: bool = False) -> tuple[bool, str, str, bytes, int]:
        """
        @author chensong
        @date 2025-04-26
        @brief 执行文件操作（Execute File Operation）
        
        在服务器端执行文件操作，包括删除目录、删除文件、新建目录、
        创建文件、写入文件、读取文件等操作。
        
        操作类型说明：
        - "delete_dir": 删除目录（recursive 控制是否递归删除）
        - "delete_file": 删除文件
        - "create_dir": 创建目录（如果目录已存在会失败）
        - "create_file": 创建文件（overwrite 控制是否覆盖已存在的文件）
        - "write_file": 写入文件（overwrite=True 覆盖，False 追加）
        - "read_file": 读取文件内容
        
        @param operation str 操作类型
        @param path str 文件/目录路径
        @param content str 文本文件内容（用于 create_file, write_file，可选）
        @param content_bytes bytes 二进制文件内容（用于大文件，可选）
        @param overwrite bool 是否覆盖（用于 create_file, write_file，可选）
        @param recursive bool 是否递归（用于 delete_dir，可选）
        
        @return tuple[bool, str, str, bytes, int] (成功标志, 消息, 文本内容, 二进制内容, 文件大小)
        
        @throws FileNotFoundError 如果文件/目录不存在
        @throws PermissionError 如果权限不足
        @throws OSError 如果操作失败
        
        @note 跨平台支持：Windows、Linux、macOS
        @note 删除目录时，如果目录非空且 recursive=False，会失败
        @note 读取文件时，优先返回 content_bytes，如果没有则返回 content
        
        使用示例：
        @code
        # 删除文件
        success, msg, _, _, _ = server.execute_file_operation("delete_file", "/tmp/test.txt")
        
        # 创建目录
        success, msg, _, _, _ = server.execute_file_operation("create_dir", "/tmp/newdir")
        
        # 读取文件
        success, msg, text, binary, size = server.execute_file_operation("read_file", "/tmp/test.txt")
        @endcode
        """
        try:
            if operation == "delete_dir":
                if not os.path.exists(path):
                    return False, f"目录不存在: {path}", "", b"", 0
                if not os.path.isdir(path):
                    return False, f"不是目录: {path}", "", b"", 0
                
                if recursive:
                    import shutil
                    shutil.rmtree(path)
                else:
                    os.rmdir(path)
                return True, "目录删除成功", "", b"", 0
            
            elif operation == "delete_file":
                if not os.path.exists(path):
                    return False, f"文件不存在: {path}", "", b"", 0
                if os.path.isdir(path):
                    return False, f"是目录，不是文件: {path}", "", b"", 0
                
                os.remove(path)
                return True, "文件删除成功", "", b"", 0
            
            elif operation == "create_dir":
                if os.path.exists(path):
                    return False, f"目录已存在: {path}", "", b"", 0
                
                os.makedirs(path, exist_ok=False)
                return True, "目录创建成功", "", b"", 0
            
            elif operation == "create_file":
                if os.path.exists(path) and not overwrite:
                    return False, f"文件已存在: {path}", "", b"", 0
                
                # 优先使用二进制内容
                if content_bytes:
                    with open(path, 'wb') as f:
                        f.write(content_bytes)
                elif content:
                    with open(path, 'w', encoding='utf-8') as f:
                        f.write(content)
                else:
                    # 创建空文件
                    open(path, 'a').close()
                
                return True, "文件创建成功", "", b"", 0
            
            elif operation == "write_file":
                if not os.path.exists(path):
                    return False, f"文件不存在: {path}", "", b"", 0
                
                mode = 'wb' if content_bytes else 'w'
                if overwrite:
                    # 覆盖模式
                    if content_bytes:
                        with open(path, 'wb') as f:
                            f.write(content_bytes)
                    else:
                        with open(path, 'w', encoding='utf-8') as f:
                            f.write(content)
                else:
                    # 追加模式
                    if content_bytes:
                        with open(path, 'ab') as f:
                            f.write(content_bytes)
                    else:
                        with open(path, 'a', encoding='utf-8') as f:
                            f.write(content)
                
                return True, "文件写入成功", "", b"", 0
            
            elif operation == "read_file":
                if not os.path.exists(path):
                    return False, f"文件不存在: {path}", "", b"", 0
                if os.path.isdir(path):
                    return False, f"是目录，不是文件: {path}", "", b"", 0
                
                # 尝试读取为文本
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        text_content = f.read()
                    file_size = len(text_content.encode('utf-8'))
                    return True, "文件读取成功", text_content, b"", file_size
                except UnicodeDecodeError:
                    # 如果无法解码为文本，读取为二进制
                    with open(path, 'rb') as f:
                        binary_content = f.read()
                    file_size = len(binary_content)
                    return True, "文件读取成功", "", binary_content, file_size
            
            else:
                return False, f"未知操作类型: {operation}", "", b"", 0
        
        except PermissionError as e:
            return False, f"权限不足: {str(e)}", "", b"", 0
        except OSError as e:
            return False, f"操作失败: {str(e)}", "", b"", 0
        except Exception as e:
            return False, f"错误: {str(e)}", "", b"", 0
    
    def handle_file_operation(self, room: Room, from_connection_id: int, file_op):
        """
        @author chensong
        @date 2025-04-26
        @brief 处理文件操作请求（Handle File Operation Request）
        
        处理客户端发送的文件操作请求，在服务器端执行实际的文件操作，
        然后将结果封装为响应消息发送回客户端。
        
        处理流程：
        1. 从 FileOperation 消息中提取操作信息
        2. 调用 execute_file_operation 执行实际操作
        3. 创建 FileOperationResponse 消息
        4. 封装为 RoomMessage 并发送给请求者
        5. 如果操作失败，发送错误响应
        
        @param room Room 房间对象
        @param from_connection_id int 发送操作请求的连接ID
        @param file_op Protobuf FileOperation 对象
        
        @note 文件操作在服务器端执行，客户端可以操作服务器端的文件系统
        @note 操作结果只发送给请求者（点对点），不广播
        @note 操作失败时会发送包含错误信息的响应
        
        使用示例：
        @code
        # 在 handle_room_messages 中调用
        if room_msg.HasField('file_operation'):
            self.handle_file_operation(room, connection_id, room_msg.file_operation)
        @endcode
        """
        from_username = room.get_connection_info(from_connection_id).get('username', f'连接{from_connection_id}')
        self.logger.info(f"[房间 {room.room_name}] 收到文件操作: 来自 {from_username}({from_connection_id}), "
              f"操作={file_op.operation}, 路径={file_op.path}")
        
        # 执行文件操作
        success, msg, text_content, binary_content, file_size = self.execute_file_operation(
            operation=file_op.operation,
            path=file_op.path,
            content=file_op.content if file_op.content else "",
            content_bytes=file_op.content_bytes if file_op.content_bytes else b"",
            overwrite=file_op.overwrite,
            recursive=file_op.recursive
        )
        
        # 创建文件操作响应
        file_resp = create_file_operation_response(
            connection_id=from_connection_id,
            success=success,
            operation=file_op.operation,
            path=file_op.path,
            message=msg,
            content=text_content,
            content_bytes=binary_content,
            file_size=file_size
        )
        
        # 发送给请求者
        if room.send_to(from_connection_id, file_resp):
            self.logger.info(f"[房间 {room.room_name}] 已发送文件操作响应给 {from_username}({from_connection_id}), "
                  f"操作={file_op.operation}, 结果={'成功' if success else '失败'}")
        else:
            self.logger.info(f"[房间 {room.room_name}] 发送失败: 连接 {from_connection_id} 不存在")
    
    def handle_room_message(self, room: Room, from_connection_id: int, message: Message):
        """
        @author chensong
        @date 2025-04-26
        @brief 处理房间消息（Handle Room Message）
        
        处理房间内的普通消息转发（不包括文件操作）。支持广播和点对点发送。
        
        @param room Room 房间对象
        @param from_connection_id int 发送者的连接ID
        @param message Message ROOM_MESSAGE 类型的消息
        
        @note 文件操作由 handle_file_operation 单独处理
        @note to_connection_id = 0 表示广播，> 0 表示点对点
        """
        room_msg = message.protobuf_msg
        to_connection_id = room_msg.to_connection_id
        
        from_username = room.get_connection_info(from_connection_id).get('username', f'连接{from_connection_id}')
        
        if to_connection_id == 0:
            # 广播给所有人（除了发送者）
            self.logger.info(f"[房间 {room.room_name}] 收到房间消息: 从 {from_username}({from_connection_id}) 广播")
            sent_count = room.broadcast(message, exclude_connection_id=from_connection_id)
            self.logger.info(f"[房间 {room.room_name}] 已广播给 {sent_count} 个用户")
        else:
            # 发送给指定用户（点对点）
            to_username = room.get_connection_info(to_connection_id).get('username', f'连接{to_connection_id}')
            self.logger.info(f"[房间 {room.room_name}] 收到房间消息: 从 {from_username}({from_connection_id}) 到 {to_username}({to_connection_id})")
            if room.send_to(to_connection_id, message):
                self.logger.info(f"[房间 {room.room_name}] 已发送给 {to_username}({to_connection_id})")
            else:
                self.logger.info(f"[房间 {room.room_name}] 发送失败: 目标连接 {to_connection_id} 不存在")
    
    def remove_connection(self, connection_id: int, room_id: str):
        """
        @author chensong
        @date 2025-04-26
        @brief 移除连接（Remove Connection）
        
        从服务器和房间中移除指定的连接，清理相关资源。如果房间
        变空，可以选择删除房间。
        
        清理流程：
        1. 从全局连接字典中移除连接
        2. 从房间中移除连接
        3. 如果房间为空，删除房间
        
        @param connection_id int 要移除的连接ID
        @param room_id str 房间ID（可选）
        
        @note 该方法在客户端断开连接时自动调用
        @note 空房间会被自动删除，释放资源
        
        使用示例：
        @code
        # 在 handle_client 的 finally 块中调用
        if connection_id:
            self.remove_connection(connection_id, room_id)
        @endcode
        """
        if connection_id in self.connections:
            del self.connections[connection_id]
        
        if room_id and room_id in self.rooms:
            room = self.rooms[room_id]
            room.remove_connection(connection_id)
            
            # 如果房间为空，可以选择删除房间
            if len(room.connections) == 0:
                self.logger.info(f"[服务器] 房间 {room.room_name} 已清空，删除房间")
                del self.rooms[room_id]
                if room.room_name in self.room_by_name:
                    del self.room_by_name[room.room_name]
            
            # 通知Web服务器房间信息变化
            if self.web_server:
                self.web_server.notify_rooms_changed()


def main():
    """主函数"""
    import sys
    
    # 解析命令行参数
    host = '0.0.0.0'
    port = 8888
    web_port = 5000
    enable_web = True
    
    if len(sys.argv) >= 2:
        port = int(sys.argv[1])
    if len(sys.argv) >= 3:
        host = sys.argv[2]
    if len(sys.argv) >= 4:
        web_port = int(sys.argv[3])
    if len(sys.argv) >= 5:
        enable_web = sys.argv[4].lower() in ('true', '1', 'yes', 'on')
    
    # 创建Socket服务器
    server = SocketServer(host, port)
    
    # 启动Web服务器（如果启用）
    if enable_web:
        try:
            from web_server import WebServer
            server.web_server = WebServer(server, host='0.0.0.0', port=web_port)
            server.web_server.start()
        except ImportError as e:
            print(f"[警告] 无法启动Web服务器: {e}")
            print("[提示] 请确保已安装 Flask 和 psutil: pip install flask psutil")
        except Exception as e:
            print(f"[警告] Web服务器启动失败: {e}")
    
    # 启动Socket服务器
    server.start()


if __name__ == '__main__':
    main()
