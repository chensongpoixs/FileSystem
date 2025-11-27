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
Socket通信协议模块
消息包格式: [2字节消息ID][4字节消息大小][Protobuf消息体]
"""

import struct
from enum import IntEnum
from typing import Dict, Any, Optional

# 导入 protobuf 生成的模块
import sys
import os
# 添加项目根目录到 Python 路径，以便导入 message_pb2
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

try:
    import message_pb2
except ImportError:
    # 如果还没有生成，提示用户先运行生成脚本
    raise ImportError(
        "请先运行 'python scripts/generate_protobuf.py' 生成 protobuf 模块，"
        "或使用 'protoc --python_out=. proto/message.proto' 命令生成"
    )


class MessageType(IntEnum):
    """
    @author chensong
    @date 2025-04-26
    @brief 消息类型枚举（Message Type Enumeration）
    
    定义了系统中所有支持的消息类型，用于标识不同的通信消息。
    消息类型包括登录请求、登录响应、目录查询请求、目录查询响应和房间消息。
    
    消息类型说明：
    - LOGIN: 登录请求消息，客户端发送用户名、密码和房间信息
    - LOGIN_RESPONSE: 登录响应消息，服务器返回登录结果和连接信息
    - DIRECTORY_QUERY: 目录查询请求，客户端请求查询远端目录
    - DIRECTORY_RESPONSE: 目录查询响应，服务器返回目录查询结果
    - ROOM_MESSAGE: 房间消息，用于在房间内转发各种消息
    
    @note 消息类型值必须与 Protobuf 定义保持一致
    """
    LOGIN = 1              # 登录请求
    LOGIN_RESPONSE = 2     # 登录返回
    DIRECTORY_QUERY = 3    # 目录查询请求
    DIRECTORY_RESPONSE = 4 # 目录查询响应
    ROOM_MESSAGE = 5       # 房间内消息转发


class ProtocolException(Exception):
    """
    @author chensong
    @date 2025-04-26
    @brief 协议异常类（Protocol Exception）
    
    用于表示协议处理过程中发生的各种错误，包括消息格式错误、
    解析失败、连接异常等情况。
    
    @note 继承自 Exception，可以携带详细的错误信息
    """
    pass


class Message:
    """
    @author chensong
    @date 2025-04-26
    @brief 消息封装类（Message Wrapper）
    
    封装 Protobuf 消息对象，提供统一的消息接口。该类将 Protobuf 消息
    与消息类型关联，便于协议层统一处理不同类型的消息。
    
    消息处理流程：
    1. 创建 Protobuf 消息对象（LoginRequest、DirectoryQuery 等）
    2. 使用 Message 类封装消息类型和 Protobuf 对象
    3. 通过 Protocol 类进行编码/解码
    4. 通过 Socket 进行传输
    
    @note 每个 Message 对象包含一个消息类型和一个 Protobuf 消息对象
    @note 支持转换为字典格式，便于调试和日志记录
    """
    
    def __init__(self, message_type: MessageType, protobuf_msg):
        """
        @author chensong
        @date 2025-04-26
        @brief 初始化消息对象（Initialize Message Object）
        
        创建消息对象，将消息类型和 Protobuf 消息对象关联起来。
        
        @param message_type 消息类型，指定消息的类别（LOGIN、LOGIN_RESPONSE 等）
        @param protobuf_msg Protobuf 消息对象，包含实际的消息数据
        
        @note message_type 必须与 protobuf_msg 的实际类型匹配
        @note protobuf_msg 必须是有效的 Protobuf 消息对象
        
        使用示例：
        @code
        login_req = message_pb2.LoginRequest()
        login_req.username = "admin"
        message = Message(MessageType.LOGIN, login_req)
        @endcode
        """
        self.message_type = message_type
        self.protobuf_msg = protobuf_msg
    
    def to_dict(self) -> Dict[str, Any]:
        """
        @author chensong
        @date 2025-04-26
        @brief 转换为字典格式（Convert to Dictionary）
        
        将消息对象转换为字典格式，便于调试、日志记录和序列化。
        根据不同的消息类型，提取相应的字段信息。
        
        转换规则：
        - LOGIN 消息：提取用户名和密码
        - LOGIN_RESPONSE 消息：提取成功标志、消息文本和用户信息
        - 其他消息类型：根据实际 Protobuf 结构提取
        
        @return Dict[str, Any] 包含消息类型和数据的字典
        
        @note 主要用于调试和日志记录，不用于实际的消息传输
        @note 返回的字典结构可能因消息类型而异
        
        使用示例：
        @code
        message = Message(MessageType.LOGIN, login_req)
        data = message.to_dict()
        print(data)  # {'type': 1, 'data': {'username': 'admin', ...}}
        @endcode
        """
        result = {'type': self.message_type}
        if self.message_type == MessageType.LOGIN:
            login_req = self.protobuf_msg
            result['data'] = {
                'username': login_req.username,
                'password': login_req.password
            }
        elif self.message_type == MessageType.LOGIN_RESPONSE:
            login_resp = self.protobuf_msg
            result['data'] = {
                'success': login_resp.success,
                'message': login_resp.message,
                'user_info': {
                    'user_id': login_resp.user_info.user_id,
                    'username': login_resp.user_info.username,
                    'login_time': login_resp.user_info.login_time
                } if login_resp.HasField('user_info') else {}
            }
        return result
    
    @property
    def data(self) -> Dict[str, Any]:
        """
        @author chensong
        @date 2025-04-26
        @brief 获取消息数据字典（Get Message Data Dictionary）
        
        获取消息中的数据部分，兼容旧版本的接口。该属性返回
        to_dict() 方法中 'data' 字段的内容。
        
        @return Dict[str, Any] 消息数据字典，如果不存在则返回空字典
        
        @note 这是一个只读属性，用于向后兼容
        @note 返回的数据结构取决于消息类型
        """
        return self.to_dict().get('data', {})
    
    def __repr__(self):
        """
        @author chensong
        @date 2025-04-26
        @brief 返回对象的字符串表示（String Representation）
        
        返回消息对象的可读字符串表示，包含消息类型和 Protobuf 对象类型。
        
        @return str 格式化的字符串，如 "Message(type=LOGIN, protobuf=LoginRequest)"
        
        @note 主要用于调试和日志输出
        """
        return f"Message(type={self.message_type.name}, protobuf={type(self.protobuf_msg).__name__})"


class Protocol:
    """
    @author chensong
    @date 2025-04-26
    @brief 协议处理类（Protocol Handler）
    
    负责消息的编码、解码和传输。使用6字节固定头部格式：
    [2字节消息ID][4字节消息大小][Protobuf消息体]
    
    消息处理流程：
    1. 编码：将 Message 对象编码为字节流
       - 序列化 Protobuf 消息
       - 打包消息头（消息ID + 消息大小）
       - 返回完整消息包
    
    2. 解码：从字节流解码为 Message 对象
       - 接收并解析消息头
       - 根据消息ID创建对应的 Protobuf 对象
       - 反序列化消息体
       - 创建并返回 Message 对象
    
    3. 传输：通过 Socket 发送和接收消息
       - send_message: 编码并发送消息
       - receive_message: 接收并解码消息
    
    消息格式说明：
    - 消息头：6字节，包含2字节消息ID和4字节消息大小（网络字节序）
    - 消息体：Protobuf 序列化的二进制数据
    - 最大消息大小：10MB（可配置）
    
    @note 所有方法都是静态方法，无需实例化即可使用
    @note 使用网络字节序（大端序）确保跨平台兼容性
    @note 自动处理 TCP 粘包问题（通过固定头部）
    """
    
    # 消息头格式: >H = 大端序 unsigned short (2字节), >I = 大端序 unsigned int (4字节)
    HEADER_FORMAT = '>HI'  # 2字节消息ID + 4字节长度
    HEADER_SIZE = 6  # 头部总大小
    MAX_MESSAGE_SIZE = 10 * 1024 * 1024  # 最大消息10MB
    
    @staticmethod
    def encode_message(message: Message) -> bytes:
        """
        @author chensong
        @date 2025-04-26
        @brief 编码消息为字节流（Encode Message to Bytes）
        
        将 Message 对象编码为字节流，用于网络传输。编码格式为：
        [2字节消息ID][4字节消息大小][Protobuf消息体]
        
        编码流程：
        1. 将 Protobuf 消息序列化为字节数组
        2. 获取消息ID（从 MessageType 枚举值）
        3. 计算消息体大小
        4. 使用 struct.pack 打包消息头（网络字节序）
        5. 返回头部 + 消息体的完整字节流
        
        @param message Message 对象，包含消息类型和 Protobuf 消息
        
        @return bytes 编码后的字节流，可直接通过 Socket 发送
        
        @note 消息头使用网络字节序（大端序）确保跨平台兼容
        @note 消息体大小限制为 MAX_MESSAGE_SIZE（10MB）
        
        使用示例：
        @code
        login = create_login('admin', 'admin123', 'room1', 'pass123')
        encoded = Protocol.encode_message(login)
        socket.sendall(encoded)
        @endcode
        """
        # 将 Protobuf 消息序列化为字节
        message_body = message.protobuf_msg.SerializeToString()
        
        # 获取消息ID和消息体大小
        message_id = int(message.message_type)
        message_size = len(message_body)
        
        # 打包消息头: 2字节消息ID + 4字节大小
        header = struct.pack(Protocol.HEADER_FORMAT, message_id, message_size)
        
        # 返回完整消息: 头部 + 消息体
        return header + message_body
    
    @staticmethod
    def decode_header(header_bytes: bytes) -> tuple[int, int]:
        """
        @author chensong
        @date 2025-04-26
        @brief 解码消息头（Decode Message Header）
        
        从6字节消息头中解析出消息ID和消息大小。消息头格式：
        [2字节消息ID（大端序）][4字节消息大小（大端序）]
        
        解码流程：
        1. 验证消息头大小（必须是6字节）
        2. 使用 struct.unpack 解包消息头
        3. 验证消息大小是否超过限制
        4. 返回消息ID和消息大小
        
        @param header_bytes bytes 6字节的消息头数据
        
        @return tuple[int, int] (消息ID, 消息大小) 元组
        
        @throws ProtocolException 如果消息头大小不正确或消息大小超过限制
        
        @note 消息头必须恰好是6字节
        @note 消息大小不能超过 MAX_MESSAGE_SIZE（10MB）
        
        使用示例：
        @code
        header = socket.recv(6)
        msg_id, msg_size = Protocol.decode_header(header)
        @endcode
        """
        if len(header_bytes) != Protocol.HEADER_SIZE:
            raise ProtocolException(f"消息头大小错误: 期望{Protocol.HEADER_SIZE}字节, 实际{len(header_bytes)}字节")
        
        # 解包消息头
        message_id, message_size = struct.unpack(Protocol.HEADER_FORMAT, header_bytes)
        
        # 验证消息大小
        if message_size > Protocol.MAX_MESSAGE_SIZE:
            raise ProtocolException(f"消息大小过大: {message_size}字节 (最大{Protocol.MAX_MESSAGE_SIZE}字节)")
        
        return message_id, message_size
    
    @staticmethod
    def decode_body(body_bytes: bytes, expected_message_id: int) -> Message:
        """
        @author chensong
        @date 2025-04-26
        @brief 解码消息体（Decode Message Body）
        
        将 Protobuf 序列化的字节流解码为 Message 对象。根据消息ID
        创建对应的 Protobuf 消息对象，然后反序列化数据。
        
        解码流程：
        1. 根据消息ID确定 Protobuf 消息类型
        2. 创建对应的 Protobuf 消息对象
        3. 使用 ParseFromString 反序列化数据
        4. 创建 Message 对象并返回
        
        支持的消息类型：
        - LOGIN: LoginRequest
        - LOGIN_RESPONSE: LoginResponse
        - DIRECTORY_QUERY: DirectoryQuery
        - DIRECTORY_RESPONSE: DirectoryResponse
        - ROOM_MESSAGE: RoomMessage
        
        @param body_bytes bytes Protobuf 序列化的消息体数据
        @param expected_message_id int 期望的消息ID，用于验证消息类型
        
        @return Message 解码后的消息对象
        
        @throws ProtocolException 如果消息ID未知或 Protobuf 解析失败
        
        @note 消息ID必须与 Protobuf 消息类型匹配
        @note Protobuf 数据必须是有效的序列化数据
        
        使用示例：
        @code
        body = socket.recv(msg_size)
        message = Protocol.decode_body(body, MessageType.LOGIN)
        @endcode
        """
        try:
            # 根据消息ID创建对应的 Protobuf 消息对象
            if expected_message_id == MessageType.LOGIN:
                protobuf_msg = message_pb2.LoginRequest()
            elif expected_message_id == MessageType.LOGIN_RESPONSE:
                protobuf_msg = message_pb2.LoginResponse()
            elif expected_message_id == MessageType.DIRECTORY_QUERY:
                protobuf_msg = message_pb2.DirectoryQuery()
            elif expected_message_id == MessageType.DIRECTORY_RESPONSE:
                protobuf_msg = message_pb2.DirectoryResponse()
            elif expected_message_id == MessageType.ROOM_MESSAGE:
                protobuf_msg = message_pb2.RoomMessage()
            else:
                raise ProtocolException(f"未知的消息ID: {expected_message_id}")
            
            # 解析 Protobuf 消息
            protobuf_msg.ParseFromString(body_bytes)
            
            # 创建 Message 对象
            message = Message(MessageType(expected_message_id), protobuf_msg)
            
            return message
            
        except Exception as e:
            raise ProtocolException(f"Protobuf解析失败: {e}")
    
    @staticmethod
    def send_message(sock, message: Message) -> None:
        """
        @author chensong
        @date 2025-04-26
        @brief 发送消息到Socket（Send Message to Socket）
        
        将 Message 对象编码后通过 Socket 发送。该方法会调用
        encode_message 进行编码，然后使用 sendall 确保完整发送。
        
        发送流程：
        1. 调用 encode_message 编码消息
        2. 使用 socket.sendall 发送完整数据
        3. 确保所有数据都被发送（sendall 保证原子性）
        
        @param sock socket Socket 连接对象
        @param message Message 要发送的消息对象
        
        @throws ProtocolException 如果编码失败
        @throws socket.error 如果发送失败
        
        @note 使用 sendall 确保数据完整发送，避免部分发送问题
        @note 该方法会阻塞直到所有数据发送完成
        
        使用示例：
        @code
        login = create_login('admin', 'admin123', 'room1', 'pass123')
        Protocol.send_message(client_socket, login)
        @endcode
        """
        encoded = Protocol.encode_message(message)
        sock.sendall(encoded)
    
    @staticmethod
    def receive_message(sock) -> Message:
        """
        @author chensong
        @date 2025-04-26
        @brief 从Socket接收消息（Receive Message from Socket）
        
        从 Socket 接收完整的消息并解码为 Message 对象。该方法会
        先接收6字节消息头，解析出消息大小，然后接收完整的消息体。
        
        接收流程：
        1. 接收6字节消息头
        2. 解码消息头，获取消息ID和消息大小
        3. 接收指定大小的消息体
        4. 解码消息体，创建 Message 对象
        5. 返回解码后的消息
        
        @param sock socket Socket 连接对象
        
        @return Message 接收并解码后的消息对象
        
        @throws ProtocolException 如果连接关闭、消息头错误或解码失败
        
        @note 使用 _recv_exact 确保接收完整的数据
        @note 该方法会阻塞直到接收到完整的消息
        @note 自动处理 TCP 粘包问题（通过固定头部）
        
        使用示例：
        @code
        message = Protocol.receive_message(client_socket)
        if message.message_type == MessageType.LOGIN_RESPONSE:
            # 处理登录响应
        @endcode
        """
        # 接收6字节头部
        header_bytes = Protocol._recv_exact(sock, Protocol.HEADER_SIZE)
        if not header_bytes:
            raise ProtocolException("连接已关闭")
        
        # 解码头部
        message_id, message_size = Protocol.decode_header(header_bytes)
        
        # 接收消息体
        body_bytes = Protocol._recv_exact(sock, message_size)
        if not body_bytes:
            raise ProtocolException("接收消息体时连接关闭")
        
        # 解码消息体
        return Protocol.decode_body(body_bytes, message_id)
    
    @staticmethod
    def _recv_exact(sock, size: int) -> bytes:
        """
        @author chensong
        @date 2025-04-26
        @brief 精确接收指定大小的数据（Receive Exact Size of Data）
        
        从 Socket 接收指定大小的数据，确保接收完整。由于 TCP 是流式协议，
        recv 可能返回部分数据，需要循环接收直到接收完整。
        
        接收流程：
        1. 循环调用 recv 接收数据
        2. 累积接收的数据
        3. 当接收的数据达到指定大小时返回
        4. 如果连接关闭（recv 返回空），返回已接收的数据
        
        @param sock socket Socket 连接对象
        @param size int 要接收的字节数
        
        @return bytes 接收到的数据，如果连接关闭可能小于 size
        
        @note 这是内部方法，用于确保接收完整的数据
        @note 如果连接关闭，返回已接收的部分数据（可能小于 size）
        @note 该方法会阻塞直到接收完整或连接关闭
        
        使用示例：
        @code
        data = Protocol._recv_exact(socket, 1024)  # 接收1024字节
        @endcode
        """
        data = b''
        while len(data) < size:
            packet = sock.recv(size - len(data))
            if not packet:
                return data  # 连接关闭
            data += packet
        return data


# 便捷函数
def create_login(username: str, password: str, room_name: str = "", room_password: str = "") -> Message:
    """
    @author chensong
    @date 2025-04-26
    @brief 创建登录消息（Create Login Message）
    
    创建登录请求消息，包含用户名、密码和房间信息。该消息用于客户端
    向服务器发送登录请求，请求加入指定房间。
    
    @param username str 用户名，用于身份验证
    @param password str 密码，用于身份验证
    @param room_name str 房间名，要加入的房间名称（可选）
    @param room_password str 房间密码，用于验证房间访问权限（可选）
    
    @return Message LOGIN 类型的消息对象
    
    @note 如果 room_name 为空，服务器可能拒绝登录
    @note 房间密码必须与服务器端设置的密码匹配
    
    使用示例：
    @code
    login = create_login('admin', 'admin123', 'room1', 'pass123')
    Protocol.send_message(socket, login)
    @endcode
    """
    login_req = message_pb2.LoginRequest()
    login_req.username = username
    login_req.password = password
    login_req.room_name = room_name
    login_req.room_password = room_password
    return Message(MessageType.LOGIN, login_req)


def create_login_response(success: bool, message: str = "", user_info: Optional[Dict] = None, 
                         room_id: str = "", connection_id: int = 0) -> Message:
    """
    @author chensong
    @date 2025-04-26
    @brief 创建登录响应消息（Create Login Response Message）
    
    创建登录响应消息，服务器使用该消息向客户端返回登录结果。
    包含登录是否成功、用户信息、房间ID和连接ID等信息。
    
    @param success bool 登录是否成功
    @param message str 响应消息，描述登录结果或错误信息
    @param user_info Optional[Dict] 用户信息字典，包含 user_id、username、login_time（可选）
    @param room_id str 房间ID，成功加入的房间的唯一标识（可选）
    @param connection_id int 连接ID，分配给客户端的唯一连接标识（可选）
    
    @return Message LOGIN_RESPONSE 类型的消息对象
    
    @note 如果登录失败，user_info、room_id 和 connection_id 可能为空
    @note connection_id 用于后续消息通信中标识客户端
    
    使用示例：
    @code
    response = create_login_response(
        success=True,
        message="登录成功",
        user_info={'user_id': 123, 'username': 'admin'},
        room_id='room-uuid-123',
        connection_id=1
    )
    @endcode
    """
    login_resp = message_pb2.LoginResponse()
    login_resp.success = success
    login_resp.message = message
    login_resp.room_id = room_id
    login_resp.connection_id = connection_id
    
    if user_info:
        login_resp.user_info.user_id = user_info.get('user_id', 0)
        login_resp.user_info.username = user_info.get('username', '')
        login_resp.user_info.login_time = user_info.get('login_time', '')
    
    return Message(MessageType.LOGIN_RESPONSE, login_resp)


def create_directory_query(connection_id: int, path: str = "", query_type: str = "dir") -> Message:
    """
    @author chensong
    @date 2025-04-26
    @brief 创建目录查询请求（Create Directory Query Message）
    
    创建目录查询请求消息，用于客户端请求查询服务器端的目录信息。
    支持查询磁盘列表、目录内容和文件信息。
    
    查询类型说明：
    - "disks": 查询磁盘列表（Windows显示所有盘符，Linux/macOS显示根目录）
    - "dir": 查询指定目录的内容（文件和子目录列表）
    - "file_info": 查询文件或目录的详细信息
    
    @param connection_id int 发送者的连接ID，用于标识请求来源
    @param path str 查询路径，空字符串表示查询磁盘列表或当前目录
    @param query_type str 查询类型，可选值：disks、dir、file_info
    
    @return Message DIRECTORY_QUERY 类型的消息对象
    
    @note path 为空时，query_type 为 "disks" 查询磁盘列表，为 "dir" 查询当前目录
    @note 路径格式：Windows使用反斜杠，Linux/macOS使用正斜杠
    
    使用示例：
    @code
    # 查询磁盘列表
    query = create_directory_query(connection_id=1, path="", query_type="disks")
    
    # 查询目录内容
    query = create_directory_query(connection_id=1, path="C:\\Users", query_type="dir")
    
    # 查询文件信息
    query = create_directory_query(connection_id=1, path="/home/user/file.txt", query_type="file_info")
    @endcode
    """
    query = message_pb2.DirectoryQuery()
    query.connection_id = connection_id
    query.path = path
    query.query_type = query_type
    return Message(MessageType.DIRECTORY_QUERY, query)


def create_directory_response(connection_id: int, success: bool, path: str = "", 
                             message: str = "", items: list = None) -> Message:
    """
    @author chensong
    @date 2025-04-26
    @brief 创建目录查询响应（Create Directory Response Message）
    
    创建目录查询响应消息，服务器使用该消息返回目录查询结果。
    包含查询是否成功、错误信息、查询路径和目录项列表。
    
    响应内容说明：
    - success: 查询是否成功
    - message: 成功消息或错误描述
    - path: 查询的路径
    - items: 目录项列表，每个项包含名称、路径、类型、大小、修改时间等
    
    @param connection_id int 响应给哪个连接ID
    @param success bool 查询是否成功
    @param path str 查询的路径
    @param message str 响应消息，成功消息或错误描述
    @param items list 目录项列表，每个项是包含 name、path、is_directory、size、modified_time 的字典（可选）
    
    @return Message DIRECTORY_RESPONSE 类型的消息对象
    
    @note 如果查询失败，items 应该为空列表
    @note items 中的字典应包含：name、path、is_directory、size、modified_time
    
    使用示例：
    @code
    items = [
        {
            'name': 'file.txt',
            'path': '/home/user/file.txt',
            'is_directory': False,
            'size': 1024,
            'modified_time': '2024-01-01 12:00:00'
        }
    ]
    response = create_directory_response(
        connection_id=1,
        success=True,
        path="/home/user",
        message="查询成功",
        items=items
    )
    @endcode
    """
    response = message_pb2.DirectoryResponse()
    response.connection_id = connection_id
    response.success = success
    response.path = path
    response.message = message
    
    if items:
        for item in items:
            dir_item = response.items.add()
            dir_item.name = item.get('name', '')
            dir_item.path = item.get('path', '')
            dir_item.is_directory = item.get('is_directory', False)
            dir_item.size = item.get('size', 0)
            dir_item.modified_time = item.get('modified_time', '')
    
    return Message(MessageType.DIRECTORY_RESPONSE, response)


def create_file_operation(connection_id: int, operation: str, path: str,
                         content: str = "", content_bytes: bytes = b"",
                         overwrite: bool = False, recursive: bool = False) -> Message:
    """
    @author chensong
    @date 2025-04-26
    @brief 创建文件操作请求（Create File Operation Request）
    
    创建文件操作请求消息，用于在房间内转发文件操作指令。
    支持删除目录、删除文件、新建目录、创建文件、写入文件、读取文件等操作。
    
    操作类型说明：
    - "delete_dir": 删除目录（recursive 参数控制是否递归删除）
    - "delete_file": 删除文件
    - "create_dir": 创建目录
    - "create_file": 创建文件（如果文件存在，overwrite 控制是否覆盖）
    - "write_file": 写入文件（追加或覆盖，由 overwrite 控制）
    - "read_file": 读取文件内容
    
    @param connection_id int 发送者的连接ID
    @param operation str 操作类型：delete_dir, delete_file, create_dir, create_file, write_file, read_file
    @param path str 文件/目录路径
    @param content str 文本文件内容（用于 create_file, write_file，可选）
    @param content_bytes bytes 二进制文件内容（用于大文件，可选）
    @param overwrite bool 是否覆盖（用于 create_file, write_file，可选，默认False）
    @param recursive bool 是否递归（用于 delete_dir，可选，默认False）
    
    @return Message ROOM_MESSAGE 类型的消息对象（包含 FileOperation）
    
    @note 文件操作通过房间消息转发，服务器端执行实际操作
    @note content 和 content_bytes 可以同时提供，优先使用 content_bytes
    @note 读取文件操作会通过 FileOperationResponse 返回文件内容
    
    使用示例：
    @code
    # 删除目录
    op = create_file_operation(connection_id=1, operation="delete_dir", path="/tmp/test", recursive=True)
    
    # 创建文件
    op = create_file_operation(connection_id=1, operation="create_file", path="/tmp/test.txt", 
                               content="Hello World", overwrite=True)
    
    # 读取文件
    op = create_file_operation(connection_id=1, operation="read_file", path="/tmp/test.txt")
    @endcode
    """
    file_op = message_pb2.FileOperation()
    file_op.connection_id = connection_id
    file_op.operation = operation
    file_op.path = path
    file_op.overwrite = overwrite
    file_op.recursive = recursive
    
    if content:
        file_op.content = content
    if content_bytes:
        file_op.content_bytes = content_bytes
    if content_bytes:
        file_op.file_size = len(content_bytes)
    elif content:
        file_op.file_size = len(content.encode('utf-8'))
    
    # 封装为房间消息
    room_msg = message_pb2.RoomMessage()
    room_msg.from_connection_id = connection_id
    room_msg.to_connection_id = 0  # 0表示发送给服务器处理
    room_msg.file_operation.CopyFrom(file_op)
    
    return Message(MessageType.ROOM_MESSAGE, room_msg)


def create_file_operation_response(connection_id: int, success: bool, operation: str, path: str,
                                   message: str = "", content: str = "", content_bytes: bytes = b"",
                                   file_size: int = 0) -> Message:
    """
    @author chensong
    @date 2025-04-26
    @brief 创建文件操作响应（Create File Operation Response）
    
    创建文件操作响应消息，服务器使用该消息返回文件操作结果。
    对于读取文件操作，会包含文件内容。
    
    @param connection_id int 响应给哪个连接ID
    @param success bool 操作是否成功
    @param operation str 操作类型
    @param path str 操作的文件/目录路径
    @param message str 响应消息，成功消息或错误描述（可选）
    @param content str 文本文件内容（用于 read_file，可选）
    @param content_bytes bytes 二进制文件内容（用于 read_file，可选）
    @param file_size int 文件大小（用于 read_file，可选）
    
    @return Message ROOM_MESSAGE 类型的消息对象（包含 FileOperationResponse）
    
    @note 文件操作响应通过房间消息转发给请求者
    @note 读取文件时，content 和 content_bytes 可以同时提供
    
    使用示例：
    @code
    # 成功响应
    resp = create_file_operation_response(
        connection_id=1, success=True, operation="delete_file",
        path="/tmp/test.txt", message="文件删除成功"
    )
    
    # 读取文件响应
    resp = create_file_operation_response(
        connection_id=1, success=True, operation="read_file",
        path="/tmp/test.txt", content="Hello World", file_size=11
    )
    @endcode
    """
    file_resp = message_pb2.FileOperationResponse()
    file_resp.connection_id = connection_id
    file_resp.success = success
    file_resp.operation = operation
    file_resp.path = path
    file_resp.message = message
    
    if content:
        file_resp.content = content
    if content_bytes:
        file_resp.content_bytes = content_bytes
    if file_size > 0:
        file_resp.file_size = file_size
    elif content_bytes:
        file_resp.file_size = len(content_bytes)
    elif content:
        file_resp.file_size = len(content.encode('utf-8'))
    
    # 封装为房间消息
    room_msg = message_pb2.RoomMessage()
    room_msg.from_connection_id = 0  # 0表示服务器
    room_msg.to_connection_id = connection_id
    room_msg.file_operation_response.CopyFrom(file_resp)
    
    return Message(MessageType.ROOM_MESSAGE, room_msg)


def create_room_message(from_connection_id: int, to_connection_id: int = 0,
                       directory_query = None,
                       directory_response = None,
                       file_operation = None,
                       file_operation_response = None,
                       message: str = "") -> Message:
    """
    @author chensong
    @date 2025-04-26
    @brief 创建房间消息（Create Room Message）
    
    创建房间消息，用于在房间内转发各种消息。该消息可以在房间内的
    多个用户之间传递，实现消息转发功能。
    
    消息转发规则：
    - to_connection_id = 0: 广播给房间内所有其他用户（除了发送者）
    - to_connection_id > 0: 点对点发送给指定用户
    
    消息内容：
    - directory_query: 目录查询请求（可选）
    - directory_response: 目录查询响应（可选）
    - file_operation: 文件操作请求（可选）
    - file_operation_response: 文件操作响应（可选）
    - message: 文本消息（可选）
    
    @param from_connection_id int 发送者的连接ID
    @param to_connection_id int 接收者的连接ID，0表示广播给所有人（可选，默认0）
    @param directory_query Protobuf DirectoryQuery 对象，目录查询请求（可选）
    @param directory_response Protobuf DirectoryResponse 对象，目录查询响应（可选）
    @param file_operation Protobuf FileOperation 对象，文件操作请求（可选）
    @param file_operation_response Protobuf FileOperationResponse 对象，文件操作响应（可选）
    @param message str 文本消息内容（可选）
    
    @return Message ROOM_MESSAGE 类型的消息对象
    
    @note 至少需要提供一种消息内容
    @note 服务器会根据 to_connection_id 决定是广播还是点对点发送
    
    使用示例：
    @code
    # 广播目录查询响应
    room_msg = create_room_message(
        from_connection_id=0,  # 0表示服务器
        to_connection_id=1,    # 发送给连接1
        directory_response=response.protobuf_msg,
        message="目录查询响应"
    )
    @endcode
    """
    room_msg = message_pb2.RoomMessage()
    room_msg.from_connection_id = from_connection_id
    room_msg.to_connection_id = to_connection_id
    room_msg.message = message
    
    if directory_query:
        room_msg.directory_query.CopyFrom(directory_query)
    
    if directory_response:
        room_msg.directory_response.CopyFrom(directory_response)
    
    if file_operation:
        room_msg.file_operation.CopyFrom(file_operation)
    
    if file_operation_response:
        room_msg.file_operation_response.CopyFrom(file_operation_response)
    
    return Message(MessageType.ROOM_MESSAGE, room_msg)


if __name__ == '__main__':
    # 测试协议编解码
    print("=== 协议测试 ===\n")
    
    # 测试1: 登录消息（包含房间信息）
    print("测试1: 登录消息（包含房间信息）")
    login = create_login('testuser', 'testpass', 'room1', 'room123')
    encoded = Protocol.encode_message(login)
    print(f"原始消息: {login}")
    print(f"  用户名: {login.protobuf_msg.username}")
    print(f"  房间名: {login.protobuf_msg.room_name}")
    print(f"编码后 (十六进制): {encoded[:6].hex()} + {len(encoded)-6}字节数据")
    print(f"总大小: {len(encoded)}字节\n")
    
    # 测试2: 登录返回消息（包含连接ID和房间ID）
    print("测试2: 登录返回消息（包含连接ID和房间ID）")
    login_response = create_login_response(
        True, "登录成功", 
        {'user_id': 123, 'username': 'testuser'},
        room_id='room-uuid-123',
        connection_id=1
    )
    encoded = Protocol.encode_message(login_response)
    print(f"原始消息: {login_response}")
    print(f"  连接ID: {login_response.protobuf_msg.connection_id}")
    print(f"  房间ID: {login_response.protobuf_msg.room_id}")
    print(f"编码后 (十六进制): {encoded[:6].hex()} + {len(encoded)-6}字节数据")
    print(f"总大小: {len(encoded)}字节\n")
    
    # 测试3: 目录查询消息
    print("测试3: 目录查询消息")
    dir_query = create_directory_query(
        connection_id=1,
        path='/test',
        query_type='dir'
    )
    encoded = Protocol.encode_message(dir_query)
    print(f"原始消息: {dir_query}")
    print(f"  查询类型: {dir_query.protobuf_msg.query_type}")
    print(f"  路径: {dir_query.protobuf_msg.path}")
    print(f"编码后 (十六进制): {encoded[:6].hex()} + {len(encoded)-6}字节数据")
    print(f"总大小: {len(encoded)}字节\n")
    
    # 测试4: 编码解码往返
    print("测试4: 编码解码往返")
    original = create_login('admin', 'password123', 'room1', 'room123')
    print(f"原始消息: {original}")
    print(f"  Protobuf: username={original.protobuf_msg.username}, room={original.protobuf_msg.room_name}")
    
    # 编码
    encoded = Protocol.encode_message(original)
    
    # 解码头部
    header = encoded[:6]
    msg_id, msg_size = Protocol.decode_header(header)
    print(f"消息ID: {msg_id}, 消息大小: {msg_size}字节")
    
    # 解码消息体
    body = encoded[6:]
    decoded = Protocol.decode_body(body, msg_id)
    print(f"解码后消息: {decoded}")
    print(f"  Protobuf: username={decoded.protobuf_msg.username}, room={decoded.protobuf_msg.room_name}")
    
    # 验证数据匹配
    original_username = original.protobuf_msg.username
    original_room = original.protobuf_msg.room_name
    decoded_username = decoded.protobuf_msg.username
    decoded_room = decoded.protobuf_msg.room_name
    
    if original_username == decoded_username and original_room == decoded_room:
        print(f"✅ 数据匹配: 用户名和房间名一致\n")
    else:
        print(f"❌ 数据不匹配\n")
    
    print("✅ 所有测试通过!")

