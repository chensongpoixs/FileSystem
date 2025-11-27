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
Socket客户端
支持房间功能和远端目录查询
"""

import socket
import sys
import time
import threading
from protocol import (
    Protocol, Message, MessageType, ProtocolException,
    create_login, create_directory_query, create_file_operation
)


class SocketClient:
    """
    @author chensong
    @date 2025-04-26
    @brief Socket客户端类（Socket Client Class）
    
    实现Socket客户端，用于连接服务器、登录房间、发送目录查询请求
    和接收房间消息。支持交互模式和自动测试模式。
    
    客户端功能：
    1. 连接管理：连接到服务器、断开连接
    2. 登录认证：发送登录请求，获取连接ID和房间ID
    3. 目录查询：发送目录查询请求，接收查询结果
    4. 消息监听：在后台线程监听房间消息
    
    客户端状态：
    - connection_id: 服务器分配的连接ID
    - room_id: 加入的房间ID
    - username: 登录的用户名
    - in_room: 是否在房间内（登录成功）
    
    @note 客户端支持多线程：主线程处理用户输入，后台线程监听消息
    @note 登录成功后会自动启动消息监听线程
    """
    
    def __init__(self, host: str = '127.0.0.1', port: int = 8888):
        """
        @author chensong
        @date 2025-04-26
        @brief 初始化客户端对象（Initialize Client Object）
        
        创建客户端实例，初始化连接参数和状态变量。
        
        @param host str 服务器地址（默认 '127.0.0.1'）
        @param port int 服务器端口（默认 8888）
        
        @note 初始化时未连接，需要调用 connect() 方法
        @note 所有状态变量初始化为默认值
        
        使用示例：
        @code
        client = SocketClient(host='127.0.0.1', port=8888)
        client.connect()
        @endcode
        """
        self.host = host
        self.port = port
        self.client_socket = None
        self.connection_id = 0
        self.room_id = ""
        self.username = ""
        self.in_room = False
    
    def connect(self):
        """
        @author chensong
        @date 2025-04-26
        @brief 连接到服务器（Connect to Server）
        
        建立与服务器的TCP连接。创建Socket并连接到指定地址和端口。
        
        @return bool 连接是否成功
        
        @note 连接失败会打印错误信息，但不抛出异常
        @note 连接成功后可以发送登录请求
        
        使用示例：
        @code
        if client.connect():
            client.send_login('admin', 'admin123', 'room1', 'pass123')
        @endcode
        """
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((self.host, self.port))
            print(f"[客户端] 已连接到服务器 {self.host}:{self.port}\n")
            return True
        except Exception as e:
            print(f"[客户端] 连接失败: {e}")
            return False
    
    def disconnect(self):
        """
        @author chensong
        @date 2025-04-26
        @brief 断开连接（Disconnect from Server）
        
        断开与服务器的连接，关闭Socket，重置状态标志。
        
        @note 设置 in_room = False 会停止消息监听线程
        @note 关闭Socket后不能再发送或接收消息
        
        使用示例：
        @code
        client.disconnect()
        @endcode
        """
        self.in_room = False
        if self.client_socket:
            self.client_socket.close()
            print("[客户端] 已断开连接")
    
    def send_login(self, username: str, password: str, room_name: str, room_password: str):
        """
        @author chensong
        @date 2025-04-26
        @brief 发送登录消息（Send Login Message）
        
        向服务器发送登录请求，包含用户名、密码和房间信息。接收
        登录响应，更新客户端状态（connection_id、room_id等）。
        
        处理流程：
        1. 创建登录请求消息
        2. 发送到服务器
        3. 接收登录响应
        4. 解析响应，更新状态
        5. 返回登录结果
        
        @param username str 用户名
        @param password str 密码
        @param room_name str 房间名称
        @param room_password str 房间密码
        
        @return tuple[bool, str, dict] (成功标志, 响应消息, 用户信息) 元组
        
        @note 登录成功后会设置 in_room = True，可以开始监听消息
        @note 登录失败不会断开连接，可以重试
        
        使用示例：
        @code
        success, message, user_info = client.send_login('admin', 'admin123', 'room1', 'pass123')
        if success:
            print("登录成功")
        @endcode
        """
        try:
            print(f"[客户端] 发送登录请求: 用户名={username}, 房间={room_name}")
            
            # 发送登录请求
            login = create_login(username, password, room_name, room_password)
            Protocol.send_message(self.client_socket, login)
            
            # 接收登录响应
            response = Protocol.receive_message(self.client_socket)
            
            if response.message_type == MessageType.LOGIN_RESPONSE:
                # 从 Protobuf 消息中获取数据
                login_resp = response.protobuf_msg
                success = login_resp.success
                message = login_resp.message
                
                # 获取用户信息
                user_info = {}
                if login_resp.HasField('user_info'):
                    user_info = {
                        'user_id': login_resp.user_info.user_id,
                        'username': login_resp.user_info.username,
                        'login_time': login_resp.user_info.login_time
                    }
                
                if success:
                    self.connection_id = login_resp.connection_id
                    self.room_id = login_resp.room_id
                    self.username = username
                    self.in_room = True
                    
                    print(f"[客户端] 登录成功!")
                    print(f"  消息: {message}")
                    print(f"  用户信息: {user_info}")
                    print(f"  连接ID: {self.connection_id}")
                    print(f"  房间ID: {self.room_id}\n")
                else:
                    print(f"[客户端] 登录失败!")
                    print(f"  消息: {message}\n")
                
                return success, message, user_info
            else:
                print(f"[客户端] 收到意外响应: {response.message_type.name}\n")
                return False, "未知响应类型", {}
        
        except Exception as e:
            print(f"[客户端] 错误: {e}\n")
            return False, str(e), {}
    
    def send_file_operation(self, operation: str, path: str, content: str = "",
                           content_bytes: bytes = b"", overwrite: bool = False,
                           recursive: bool = False):
        """
        @author chensong
        @date 2025-04-26
        @brief 发送文件操作请求（Send File Operation Request）
        
        向服务器发送文件操作请求，包括删除目录、删除文件、新建目录、
        创建文件、写入文件、读取文件等操作。
        
        操作类型说明：
        - "delete_dir": 删除目录（recursive 控制是否递归删除）
        - "delete_file": 删除文件
        - "create_dir": 创建目录
        - "create_file": 创建文件（overwrite 控制是否覆盖已存在的文件）
        - "write_file": 写入文件（overwrite=True 覆盖，False 追加）
        - "read_file": 读取文件内容
        
        @param operation str 操作类型
        @param path str 文件/目录路径
        @param content str 文本文件内容（用于 create_file, write_file，可选）
        @param content_bytes bytes 二进制文件内容（用于大文件，可选）
        @param overwrite bool 是否覆盖（用于 create_file, write_file，可选，默认False）
        @param recursive bool 是否递归（用于 delete_dir，可选，默认False）
        
        @return bool 发送是否成功
        
        @note 必须在登录成功后（in_room = True）才能发送操作
        @note 操作结果会通过 listen_room_messages 异步接收
        @note 文件操作在服务器端执行，客户端可以操作服务器端的文件系统
        
        使用示例：
        @code
        # 删除文件
        client.send_file_operation("delete_file", "/tmp/test.txt")
        
        # 创建目录
        client.send_file_operation("create_dir", "/tmp/newdir")
        
        # 创建文件
        client.send_file_operation("create_file", "/tmp/test.txt", content="Hello World", overwrite=True)
        
        # 读取文件
        client.send_file_operation("read_file", "/tmp/test.txt")
        @endcode
        """
        if not self.in_room:
            print("[客户端] 错误: 未在房间内\n")
            return False
        
        try:
            file_op_msg = create_file_operation(
                connection_id=self.connection_id,
                operation=operation,
                path=path,
                content=content,
                content_bytes=content_bytes,
                overwrite=overwrite,
                recursive=recursive
            )
            
            Protocol.send_message(self.client_socket, file_op_msg)
            print(f"[客户端] 已发送文件操作: {operation}, 路径={path}\n")
            return True
        
        except Exception as e:
            print(f"[客户端] 发送文件操作失败: {e}\n")
            return False
    
    def send_directory_query(self, path: str = "", query_type: str = "dir"):
        """
        @author chensong
        @date 2025-04-26
        @brief 发送目录查询请求（Send Directory Query Request）
        
        向服务器发送目录查询请求，查询服务器端的文件系统信息。
        查询结果会通过房间消息异步返回。
        
        查询类型说明：
        - "disks": 查询磁盘列表（path 可为空）
        - "dir": 查询目录内容（path 为空时查询当前目录）
        - "file_info": 查询文件/目录详细信息（path 必须指定）
        
        @param path str 查询路径，对于 "disks" 类型可为空（可选，默认空）
        @param query_type str 查询类型：disks、dir、file_info（可选，默认 "dir"）
        
        @return bool 发送是否成功
        
        @note 必须在登录成功后（in_room = True）才能发送查询
        @note 查询结果会通过 listen_room_messages 异步接收
        @note 查询在服务器端执行，客户端可以查询服务器端的文件系统
        
        使用示例：
        @code
        # 查询磁盘列表
        client.send_directory_query("", "disks")
        
        # 查询目录内容
        client.send_directory_query("C:\\Users", "dir")
        
        # 查询文件信息
        client.send_directory_query("/home/user/file.txt", "file_info")
        @endcode
        """
        if not self.in_room:
            print("[客户端] 错误: 未在房间内\n")
            return False
        
        try:
            query = create_directory_query(
                connection_id=self.connection_id,
                path=path,
                query_type=query_type
            )
            
            Protocol.send_message(self.client_socket, query)
            print(f"[客户端] 已发送目录查询: 类型={query_type}, 路径={path or '(当前目录)'}\n")
            return True
        
        except Exception as e:
            print(f"[客户端] 发送目录查询失败: {e}\n")
            return False
    
    def listen_room_messages(self):
        """
        @author chensong
        @date 2025-04-26
        @brief 监听房间消息（Listen Room Messages）
        
        在后台线程中持续接收和显示房间消息。处理目录查询响应
        和房间消息转发。
        
        处理流程：
        1. 循环接收消息（直到 in_room = False）
        2. 解析 ROOM_MESSAGE 类型的消息
        3. 显示文本消息
        4. 处理目录查询响应：
           - 如果是给自己的响应，格式化显示目录内容
           - 如果是其他用户的响应，显示简要信息
        5. 显示其他用户的目录查询请求
        
        @note 该方法应在独立线程中运行，避免阻塞主线程
        @note 当 in_room = False 时，循环会退出
        @note 目录查询响应会格式化显示，包含类型、名称、大小、修改时间
        
        使用示例：
        @code
        # 在登录成功后启动监听线程
        listen_thread = threading.Thread(target=self.listen_room_messages, daemon=True)
        listen_thread.start()
        @endcode
        """
        while self.in_room:
            try:
                message = Protocol.receive_message(self.client_socket)
                
                if message.message_type == MessageType.ROOM_MESSAGE:
                    room_msg = message.protobuf_msg
                    from_conn_id = room_msg.from_connection_id
                    
                    # 显示文本消息
                    if room_msg.message:
                        print(f"\n[房间消息] 来自连接 {from_conn_id}: {room_msg.message}")
                    
                    # 显示目录查询响应
                    if room_msg.HasField('directory_response'):
                        dir_resp = room_msg.directory_response
                        
                        if dir_resp.connection_id == self.connection_id:
                            # 这是给我的响应
                            print(f"\n{'='*60}")
                            print(f"目录查询响应: {dir_resp.path or '(磁盘列表)'}")
                            print(f"{'='*60}")
                            
                            if dir_resp.success:
                                if len(dir_resp.items) == 0:
                                    print("  (空目录)")
                                else:
                                    print(f"{'类型':<10} {'名称':<40} {'大小':<15} {'修改时间':<20}")
                                    print("-" * 60)
                                    for item in dir_resp.items:
                                        item_type = "[目录]" if item.is_directory else "[文件]"
                                        size_str = f"{item.size:,} 字节" if not item.is_directory else "-"
                                        print(f"{item_type:<10} {item.name:<40} {size_str:<15} {item.modified_time:<20}")
                            else:
                                print(f"  错误: {dir_resp.message}")
                            print(f"{'='*60}\n")
                        else:
                            # 这是其他用户的查询响应
                            print(f"\n[房间消息] 收到目录查询响应: 来自连接 {from_conn_id}")
                            print(f"  路径: {dir_resp.path}")
                            print(f"  结果: {'成功' if dir_resp.success else '失败'}")
                            if not dir_resp.success:
                                print(f"  错误: {dir_resp.message}\n")
                    
                    # 显示目录查询请求（其他用户发起的）
                    if room_msg.HasField('directory_query'):
                        query = room_msg.directory_query
                        print(f"\n[房间消息] 收到目录查询请求: 来自连接 {from_conn_id}")
                        print(f"  类型: {query.query_type}")
                        print(f"  路径: {query.path or '(磁盘列表)'}\n")
                    
                    # 显示文件操作响应
                    if room_msg.HasField('file_operation_response'):
                        file_resp = room_msg.file_operation_response
                        
                        if file_resp.connection_id == self.connection_id:
                            # 这是给我的响应
                            print(f"\n{'='*60}")
                            print(f"文件操作响应: {file_resp.operation} - {file_resp.path}")
                            print(f"{'='*60}")
                            
                            if file_resp.success:
                                print(f"  ✅ {file_resp.message}")
                                
                                # 如果是读取文件，显示内容
                                if file_resp.operation == "read_file":
                                    if file_resp.content_bytes:
                                        print(f"  文件大小: {file_resp.file_size:,} 字节 (二进制)")
                                        # 只显示前100字节的预览
                                        preview = file_resp.content_bytes[:100]
                                        print(f"  内容预览 (前100字节): {preview.hex()}")
                                    elif file_resp.content:
                                        print(f"  文件大小: {file_resp.file_size:,} 字节")
                                        print(f"  文件内容:\n{file_resp.content}")
                            else:
                                print(f"  ❌ 错误: {file_resp.message}")
                            print(f"{'='*60}\n")
                        else:
                            # 这是其他用户的操作响应
                            print(f"\n[房间消息] 收到文件操作响应: 来自连接 {from_conn_id}")
                            print(f"  操作: {file_resp.operation}")
                            print(f"  路径: {file_resp.path}")
                            print(f"  结果: {'成功' if file_resp.success else '失败'}")
                            if not file_resp.success:
                                print(f"  错误: {file_resp.message}\n")
                    
                    # 显示文件操作请求（其他用户发起的）
                    if room_msg.HasField('file_operation'):
                        file_op = room_msg.file_operation
                        print(f"\n[房间消息] 收到文件操作请求: 来自连接 {from_conn_id}")
                        print(f"  操作: {file_op.operation}")
                        print(f"  路径: {file_op.path}\n")
            
            except ProtocolException as e:
                if self.in_room:
                    print(f"[客户端] 协议错误: {e}\n")
                break
            except Exception as e:
                if self.in_room:
                    print(f"[客户端] 接收消息错误: {e}\n")
                break
    
    def interactive_mode(self):
        """
        @author chensong
        @date 2025-04-26
        @brief 交互模式（Interactive Mode）
        
        提供交互式命令行界面，允许用户输入登录信息和目录查询命令。
        登录成功后启动消息监听线程，然后循环接收用户输入并发送查询请求。
        
        交互流程：
        1. 提示用户输入用户名、密码、房间名、房间密码
        2. 发送登录请求
        3. 如果登录成功，启动消息监听线程
        4. 显示可用命令
        5. 循环接收用户输入：
           - "disks": 查询磁盘列表
           - "dir [路径]": 查询目录内容
           - "info <路径>": 查询文件/目录信息
           - "quit": 退出
        
        @note 该方法会阻塞运行，直到用户输入 "quit"
        @note 消息监听在后台线程运行，不会阻塞用户输入
        @note 目录查询结果会异步显示
        
        使用示例：
        @code
        client = SocketClient()
        client.connect()
        client.interactive_mode()
        @endcode
        """
        print("=" * 50)
        print("        登录客户端 (房间版)")
        print("=" * 50)
        
        # 获取登录信息
        username = input("请输入用户名: ").strip()
        password = input("请输入密码: ").strip()
        room_name = input("请输入房间名: ").strip()
        room_password = input("请输入房间密码: ").strip()
        
        # 发送登录请求
        success, message, user_info = self.send_login(username, password, room_name, room_password)
        
        if not success:
            print("=" * 50)
            print("登录失败，请检查用户名、密码和房间信息")
            print("=" * 50)
            return
        
        print("=" * 50)
        print("登录成功！已进入房间")
        print("=" * 50)
        print("\n可用命令:")
        print("  目录查询:")
        print("    disks                    - 查询磁盘列表")
        print("    dir [路径]                - 查询目录内容（默认当前目录）")
        print("    info <文件路径>           - 查询文件/目录信息")
        print("  文件操作:")
        print("    mkdir <目录路径>           - 创建目录")
        print("    rmdir <目录路径> [--recursive] - 删除目录（--recursive 递归删除）")
        print("    rm <文件路径>              - 删除文件")
        print("    create <文件路径> [内容]   - 创建文件（可选内容）")
        print("    write <文件路径> <内容>    - 写入文件（覆盖）")
        print("    append <文件路径> <内容>   - 追加内容到文件")
        print("    read <文件路径>            - 读取文件内容")
        print("  其他:")
        print("    quit                      - 退出")
        print("=" * 50)
        
        # 启动消息监听线程
        listen_thread = threading.Thread(target=self.listen_room_messages, daemon=True)
        listen_thread.start()
        
        # 主循环：接收用户输入并发送文件操作
        while self.in_room:
            try:
                command = input("\n请输入命令: ").strip()
                
                if not command:
                    continue
                
                if command == 'quit' or command == 'exit':
                    break
                
                # 解析命令
                parts = command.split()
                if len(parts) < 1:
                    continue
                
                operation = parts[0].lower()
                
                if operation == 'disks':
                    # 查询磁盘列表
                    self.send_directory_query("", "disks")
                
                elif operation == 'dir':
                    # 查询目录内容
                    path = ' '.join(parts[1:]) if len(parts) > 1 else ""
                    self.send_directory_query(path, "dir")
                
                elif operation == 'info':
                    # 查询文件/目录信息
                    if len(parts) < 2:
                        print("错误: info 需要文件路径")
                        continue
                    path = ' '.join(parts[1:])
                    self.send_directory_query(path, "file_info")
                
                elif operation == 'mkdir':
                    # 创建目录
                    if len(parts) < 2:
                        print("错误: mkdir 需要目录路径")
                        continue
                    path = ' '.join(parts[1:])
                    self.send_file_operation("create_dir", path)
                
                elif operation == 'rmdir':
                    # 删除目录
                    if len(parts) < 2:
                        print("错误: rmdir 需要目录路径")
                        continue
                    path = ' '.join(parts[1:])
                    recursive = '--recursive' in parts or '-r' in parts
                    self.send_file_operation("delete_dir", path, recursive=recursive)
                
                elif operation == 'rm':
                    # 删除文件
                    if len(parts) < 2:
                        print("错误: rm 需要文件路径")
                        continue
                    path = ' '.join(parts[1:])
                    self.send_file_operation("delete_file", path)
                
                elif operation == 'create':
                    # 创建文件
                    if len(parts) < 2:
                        print("错误: create 需要文件路径")
                        continue
                    path = parts[1]
                    content = ' '.join(parts[2:]) if len(parts) > 2 else ""
                    self.send_file_operation("create_file", path, content=content, overwrite=True)
                
                elif operation == 'write':
                    # 写入文件（覆盖）
                    if len(parts) < 3:
                        print("错误: write 需要文件路径和内容")
                        continue
                    path = parts[1]
                    content = ' '.join(parts[2:])
                    self.send_file_operation("write_file", path, content=content, overwrite=True)
                
                elif operation == 'append':
                    # 追加内容到文件
                    if len(parts) < 3:
                        print("错误: append 需要文件路径和内容")
                        continue
                    path = parts[1]
                    content = ' '.join(parts[2:])
                    self.send_file_operation("write_file", path, content=content, overwrite=False)
                
                elif operation == 'read':
                    # 读取文件
                    if len(parts) < 2:
                        print("错误: read 需要文件路径")
                        continue
                    path = ' '.join(parts[1:])
                    self.send_file_operation("read_file", path)
                
                else:
                    print(f"未知命令: {operation}")
            
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"错误: {e}")
    
    def automatic_test(self):
        """
        @author chensong
        @date 2025-04-26
        @brief 自动测试模式（Automatic Test Mode）
        
        执行一系列自动测试，验证客户端功能。包括登录测试和
        多种目录查询测试。
        
        测试流程：
        1. 测试登录：使用预设的用户名和密码登录
        2. 启动消息监听线程
        3. 测试查询磁盘列表
        4. 测试查询当前目录
        5. 测试查询指定目录（用户主目录）
        6. 等待5秒后退出
        
        @note 该方法用于自动化测试，不需要用户交互
        @note 测试使用固定的用户名和房间信息
        @note 测试结果会通过消息监听线程异步显示
        
        使用示例：
        @code
        client = SocketClient()
        client.connect()
        client.automatic_test()
        @endcode
        """
        print("\n开始自动测试...\n")
        
        # 测试登录
        print("--- 测试 1: 登录并加入房间 ---")
        success, message, user_info = self.send_login(
            'admin', 'admin123', 'test_room', 'room123'
        )
        
        if not success:
            print("登录失败，无法继续测试")
            return
        
        # 启动消息监听
        listen_thread = threading.Thread(target=self.listen_room_messages, daemon=True)
        listen_thread.start()
        
        # 测试目录查询
        time.sleep(1)
        print("\n--- 测试 2: 查询磁盘列表 ---")
        self.send_directory_query("", "disks")
        
        time.sleep(2)
        print("\n--- 测试 3: 查询当前目录 ---")
        self.send_directory_query("", "dir")
        
        time.sleep(2)
        print("\n--- 测试 4: 查询指定目录 ---")
        import os
        test_path = os.path.expanduser("~")
        self.send_directory_query(test_path, "dir")
        
        print("\n自动测试完成! ✅\n")
        print("等待5秒后退出...")
        time.sleep(5)


def main():
    """主函数"""
    # 解析命令行参数
    host = '127.0.0.1'
    port = 8888
    auto_test = False
    
    if len(sys.argv) >= 2:
        host = sys.argv[1]
    if len(sys.argv) >= 3:
        port = int(sys.argv[2])
    if len(sys.argv) >= 4 and sys.argv[3] == '--test':
        auto_test = True
    
    print("=" * 50)
    print("      Python Socket 客户端 (房间版)")
    print("=" * 50)
    print(f"连接到: {host}:{port}")
    print("=" * 50)
    
    # 创建客户端
    client = SocketClient(host, port)
    
    # 连接到服务器
    if not client.connect():
        return
    
    try:
        if auto_test:
            # 自动测试模式
            client.automatic_test()
        else:
            # 交互模式
            client.interactive_mode()
    
    except KeyboardInterrupt:
        print("\n[客户端] 收到中断信号")
    except Exception as e:
        print(f"[客户端] 错误: {e}")
    finally:
        client.disconnect()


if __name__ == '__main__':
    main()
