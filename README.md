# Python Socket 客户端与服务器通信系统

一个简洁高效的Python Socket通信系统，使用6字节消息头协议。

## 特性

- ✅ 简单易用的Python实现
- ✅ 6字节消息头：[2字节消息ID][4字节消息大小]
- ✅ 基于TCP的可靠传输
- ✅ JSON格式消息体
- ✅ 多客户端并发支持（多线程）
- ✅ 交互式客户端和自动测试模式
- ✅ 完整的错误处理机制

## 项目结构

```
file_system/
├── protocol.py          # 协议处理模块
├── server.py            # 服务器端程序
├── client.py            # 客户端程序
├── README.md            # 项目说明文档
├── requirements.txt     # Python依赖
└── test_protocol.py     # 协议测试脚本
```

## 消息协议

### 消息包格式

```
+----------------+----------------+------------------+
| 消息ID (2字节) | 长度 (4字节)   | 消息体 (N字节)    |
+----------------+----------------+------------------+
|    0    |  1   |  2  | 3  | 4  | 5  |    6 ~ N     |
+----------------+----------------+------------------+
```

### 字段说明

- **消息ID** (2字节): 标识消息类型 (1=LOGIN, 2=LOGIN_RESPONSE)
- **长度** (4字节): 消息体的字节长度
- **消息体** (N字节): **Protocol Buffers 序列化的二进制数据**

**字节序**: 网络字节序 (大端序)

**序列化格式**: Protocol Buffers (二进制格式，比 JSON 更高效、更紧凑)

### 消息类型

```python
class MessageType(IntEnum):
    LOGIN = 1              # 登录请求
    LOGIN_RESPONSE = 2     # 登录返回
```

## 安装

### 要求

- Python 3.7 或更高版本
- Protocol Buffers 编译器 (protoc)
- protobuf Python 库

### 快速开始

1. **安装依赖**
```bash
pip install -r requirements.txt
```

2. **生成 Protobuf 模块**
```bash
python generate_protobuf.py
```

或者使用安装脚本（自动完成以上步骤）：
```bash
python setup.py
```

3. **测试协议模块**
```bash
python protocol.py
```

> 📖 **详细说明**: 请参阅 [README_PROTOBUF.md](README_PROTOBUF.md) 了解 Protobuf 使用详情

## 使用方法

### 启动服务器

**基本用法**:
```bash
python server.py
```

**指定端口**:
```bash
python server.py 9000
```

**指定主机和端口**:
```bash
python server.py 9000 0.0.0.0
```

**服务器输出示例**:
```
==================================================
      Python Socket 服务器
==================================================
监听地址: 0.0.0.0:8888
按 Ctrl+C 停止服务器
==================================================
[服务器] 服务器已启动，等待连接...
```

### 启动客户端

#### 交互模式

**基本用法**:
```bash
python client.py
```

**连接到指定服务器**:
```bash
python client.py 192.168.1.100 9000
```

**客户端交互**:
```
==================================================
        登录客户端
==================================================
请输入用户名: admin
请输入密码: admin123
[客户端] 发送登录请求: 用户名=admin
[客户端] 登录成功!
  消息: 登录成功
  用户信息: {'user_id': 123, 'username': 'admin', 'login_time': '2024-01-01 12:00:00'}
==================================================
登录成功！欢迎使用系统
==================================================
```

#### 自动测试模式

```bash
python client.py 127.0.0.1 8888 --test
```

**测试输出示例**:
```
开始自动测试...

--- 测试 1: 登录测试 (用户名=admin) ---
[客户端] 发送登录请求: 用户名=admin
[客户端] 登录成功!
  消息: 登录成功
  用户信息: {'user_id': 123, 'username': 'admin', ...}
  ✅ 测试通过: 登录成功

--- 测试 2: 登录测试 (用户名=test) ---
...

--- 测试 3: 登录测试 (用户名=wrong) ---
[客户端] 登录失败!
  消息: 用户名或密码错误
  ✅ 测试通过: 用户名或密码错误

自动测试完成! ✅
```

## 功能说明

本系统专注于登录功能，支持：

- ✅ 客户端发送登录请求（用户名和密码）
- ✅ 服务器验证登录信息
- ✅ 服务器返回登录结果和用户信息
- ✅ 支持多客户端并发登录
- ✅ 完整的错误处理机制

## API 使用示例

### 基本协议使用

```python
from protocol import Protocol, Message, MessageType, create_login, create_login_response

# 创建登录消息
login = create_login('admin', 'admin123')

# 编码消息
encoded = Protocol.encode_message(login)

# 发送到socket
socket.sendall(encoded)

# 接收登录响应
response = Protocol.receive_message(socket)
if response.message_type == MessageType.LOGIN_RESPONSE:
    print(f"登录结果: {response.data['success']}")
    print(f"消息: {response.data['message']}")
```

### 自定义服务器

```python
from server import SocketServer

# 创建服务器
server = SocketServer(host='0.0.0.0', port=8888)

# 启动服务器（阻塞）
server.start()
```

### 自定义客户端

```python
from client import SocketClient

# 创建客户端
client = SocketClient(host='127.0.0.1', port=8888)

# 连接
if client.connect():
    # 发送登录请求
    success, message, user_info = client.send_login('admin', 'admin123')
    
    if success:
        print(f"登录成功! 用户信息: {user_info}")
    else:
        print(f"登录失败: {message}")
    
    # 断开连接
    client.disconnect()
```

## 登录功能

### 登录消息格式

**登录请求 (LOGIN)**:
```python
{
    'type': 1,  # MessageType.LOGIN
    'data': {
        'username': '用户名',
        'password': '密码'
    }
}
```

**登录返回 (LOGIN_RESPONSE)**:
```python
{
    'type': 2,  # MessageType.LOGIN_RESPONSE
    'data': {
        'success': True/False,
        'message': '登录结果消息',
        'user_info': {
            'user_id': 用户ID,
            'username': '用户名',
            'login_time': '登录时间'
        }
    }
}
```

### 测试账号

服务器内置以下测试账号：

| 用户名 | 密码 | 说明 |
|--------|------|------|
| `admin` | `admin123` | 管理员账号 |
| `test` | `test123` | 测试账号 |
| `user` | `user123` | 普通用户账号 |

## 协议详解

### 编码示例

**LOGIN 消息 (消息ID=1)**:
```python
# 原始消息
message = Message(MessageType.LOGIN, {
    'username': 'admin',
    'password': 'admin123'
})

# 编码后 (十六进制)
# 00 01 00 00 00 3C [60字节JSON数据]
# │  │  │
# │  │  └─ 长度 = 60 (0x0000003C)
# │  └─ 消息ID = 1 (0x0001)
# └─ 大端序
```

**LOGIN_RESPONSE 消息 (消息ID=2)**:
```python
# 原始消息
message = Message(MessageType.LOGIN_RESPONSE, {
    'success': True,
    'message': '登录成功',
    'user_info': {'user_id': 123, 'username': 'admin'}
})

# 编码后 (十六进制)
# 00 02 00 00 00 5A [90字节JSON数据]
# │  │  │
# │  │  └─ 长度 = 90 (0x0000005A)
# │  └─ 消息ID = 2 (0x0002)
# └─ 大端序
```

### 解码示例

```python
# 接收6字节头部
header = socket.recv(6)

# 解析消息ID和长度
message_id, message_size = struct.unpack('>HI', header)
# message_id = 3, message_size = 60

# 接收消息体
body = socket.recv(message_size)

# 解析JSON
data = json.loads(body)
```

## 测试

### 运行协议测试

```bash
python protocol.py
```

预期输出：
```
=== 协议测试 ===

测试1: PING消息
原始消息: Message(type=PING, data={'timestamp': 1234567890.123})
编码后 (十六进制): 000100000028 + 40字节数据
总大小: 46字节

测试2: REQUEST消息
...

测试3: 编码解码往返
...

✅ 所有测试通过!
```

### 完整功能测试

**终端1 - 启动服务器**:
```bash
python server.py
```

**终端2 - 运行客户端测试**:
```bash
python client.py 127.0.0.1 8888 --test
```

### 压力测试

**多客户端并发测试**:
```bash
# 同时启动多个客户端
python client.py 127.0.0.1 8888 --test &
python client.py 127.0.0.1 8888 --test &
python client.py 127.0.0.1 8888 --test &
wait
```

## 扩展功能

### 修改登录验证逻辑

在 `server.py` 的 `handle_login` 方法中修改验证逻辑：

```python
def handle_login(self, client_socket: socket.socket, message: Message):
    username = message.data.get('username', '')
    password = message.data.get('password', '')
    
    # 连接数据库验证
    # user = database.get_user(username)
    # if user and user.verify_password(password):
    #     # 登录成功
    # else:
    #     # 登录失败
```

### 添加新的消息类型

在 `protocol.py` 中扩展 `MessageType` 枚举：

```python
class MessageType(IntEnum):
    LOGIN = 1
    LOGIN_RESPONSE = 2
    # 新增自定义类型
    CUSTOM = 3
```

## 性能特性

### 消息开销

- **头部开销**: 6 字节 (固定)
- **最小消息**: 6 字节 (仅头部)
- **典型消息**: 50-500 字节

### 吞吐量

- **本地回环**: 可达 1000+ 消息/秒
- **局域网**: 取决于网络带宽
- **并发支持**: 理论上无限制（受系统资源限制）

### 延迟

- **本地回环**: < 1 ms
- **局域网**: < 10 ms

## 安全考虑

### 消息大小限制

默认限制为 10MB，防止内存耗尽攻击：

```python
MAX_MESSAGE_SIZE = 10 * 1024 * 1024  # 10MB
```

### 消息ID验证

接收时验证头部消息ID与消息体中的类型字段是否一致。

### 异常处理

所有网络操作都包含完整的异常处理：

```python
try:
    message = Protocol.receive_message(socket)
except ProtocolException as e:
    print(f"协议错误: {e}")
except Exception as e:
    print(f"网络错误: {e}")
```

## 调试技巧

### 启用详细日志

在代码中添加调试输出：

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### 查看原始字节

```python
encoded = Protocol.encode_message(message)
print(f"十六进制: {encoded[:6].hex()}")
print(f"总大小: {len(encoded)}字节")
```

### 使用 Wireshark 抓包

```bash
# Linux
sudo tcpdump -i lo -X port 8888

# Windows
# 使用 Wireshark 过滤 tcp.port == 8888
```

## 常见问题

### Q1: 如何修改默认端口？

**服务器**:
```bash
python server.py 9000
```

**客户端**:
```bash
python client.py 127.0.0.1 9000
```

### Q2: 如何处理中文？

使用 UTF-8 编码（已内置支持）：

```python
client.send_request('echo', '你好，世界！')
```

### Q3: 如何增加消息大小限制？

修改 `protocol.py`:
```python
MAX_MESSAGE_SIZE = 50 * 1024 * 1024  # 改为50MB
```

### Q4: 服务器如何后台运行？

**Linux/macOS**:
```bash
nohup python server.py > server.log 2>&1 &
```

**Windows**:
```bash
start /B python server.py
```

## 优势特点

✅ **简单**: 纯Python实现，代码清晰易懂  
✅ **高效**: 最小的协议开销，高性能传输  
✅ **可靠**: TCP保证消息顺序和完整性  
✅ **灵活**: JSON格式支持复杂数据结构  
✅ **跨平台**: Windows、Linux、macOS 通用  
✅ **可扩展**: 易于添加新功能和消息类型  

## 与其他语言互操作

### 协议兼容性

本协议使用标准的网络字节序，可与其他语言实现互操作：

- **C/C++**: 使用 `htons()`, `htonl()` 处理字节序
- **Java**: 使用 `ByteBuffer` 大端序模式
- **Go**: 使用 `binary.BigEndian`
- **JavaScript**: 使用 `DataView` 手动处理字节序

### 示例：与C++互操作

C++客户端可以连接到Python服务器，只需实现相同的6字节头部协议。

## 许可证

本项目仅供学习和参考使用。

## 作者

Python Socket 通信系统

## 反馈

如有问题或建议，欢迎提出！

