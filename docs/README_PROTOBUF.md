# Protocol Buffers 使用说明

本项目使用 Protocol Buffers 作为数据序列化格式，替代了原来的 JSON 格式。

## 安装步骤

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

或者使用安装脚本：

```bash
python setup.py
```

### 2. 生成 Protobuf Python 模块

**方法1: 使用生成脚本（推荐）**

```bash
python generate_protobuf.py
```

**方法2: 手动生成**

```bash
protoc --python_out=. message.proto
```

生成成功后，会创建 `message_pb2.py` 文件。

### 3. 验证安装

```bash
python protocol.py
```

如果看到测试输出，说明安装成功。

## 消息格式

### Protobuf 定义

消息定义在 `message.proto` 文件中：

```protobuf
// 登录请求消息
message LoginRequest {
    string username = 1;
    string password = 2;
}

// 登录返回消息
message LoginResponse {
    bool success = 1;
    string message = 2;
    UserInfo user_info = 3;
}

// 用户信息
message UserInfo {
    int32 user_id = 1;
    string username = 2;
    string login_time = 3;
}
```

### 消息包格式

```
+----------------+----------------+------------------+
| 消息ID (2字节) | 长度 (4字节)   | Protobuf消息体    |
+----------------+----------------+------------------+
```

- **消息ID**: 1 = LOGIN, 2 = LOGIN_RESPONSE
- **长度**: Protobuf 序列化后的字节数
- **消息体**: Protobuf 序列化的二进制数据

## 使用示例

### 创建登录消息

```python
from protocol import create_login

# 创建登录请求
login = create_login('admin', 'admin123')

# 发送消息
Protocol.send_message(socket, login)
```

### 接收并解析消息

```python
from protocol import Protocol, MessageType

# 接收消息
message = Protocol.receive_message(socket)

if message.message_type == MessageType.LOGIN:
    # 获取 Protobuf 消息对象
    login_req = message.protobuf_msg
    username = login_req.username
    password = login_req.password
```

### 创建登录响应

```python
from protocol import create_login_response

# 创建登录响应
response = create_login_response(
    success=True,
    message="登录成功",
    user_info={
        'user_id': 123,
        'username': 'admin',
        'login_time': '2024-01-01 12:00:00'
    }
)
```

## 优势

### 相比 JSON 的优势

1. **更小的体积**: Protobuf 是二进制格式，比 JSON 更紧凑
2. **更快的速度**: 序列化/反序列化速度更快
3. **类型安全**: 强类型定义，减少错误
4. **向后兼容**: 支持字段添加和删除，保持兼容性
5. **跨语言**: 支持多种编程语言

### 性能对比

| 特性 | JSON | Protobuf |
|------|------|----------|
| 数据大小 | 100% | ~60-70% |
| 序列化速度 | 基准 | 2-3x 更快 |
| 反序列化速度 | 基准 | 2-3x 更快 |
| 类型安全 | 弱 | 强 |
| 可读性 | 高 | 低（二进制） |

## 常见问题

### Q1: 找不到 message_pb2.py

**解决**: 运行生成脚本：
```bash
python generate_protobuf.py
```

### Q2: ImportError: No module named 'message_pb2'

**解决**: 
1. 确保已运行生成脚本生成 `message_pb2.py`
2. 确保 `message_pb2.py` 在当前目录或 Python 路径中

### Q3: 如何修改消息结构？

1. 修改 `message.proto` 文件
2. 重新运行生成脚本：`python generate_protobuf.py`
3. 更新代码以使用新的字段

### Q4: 如何查看 Protobuf 消息内容？

```python
# 方法1: 使用 to_dict() (调试用)
print(message.to_dict())

# 方法2: 直接访问 Protobuf 字段
print(message.protobuf_msg.username)

# 方法3: 使用 Protobuf 的文本格式
from google.protobuf import text_format
print(text_format.MessageToString(message.protobuf_msg))
```

## 开发建议

1. **版本控制**: 不要将 `message_pb2.py` 提交到版本控制（已添加到 .gitignore）
2. **CI/CD**: 在构建流程中自动生成 Protobuf 代码
3. **文档**: 修改 `.proto` 文件时更新相关文档
4. **测试**: 确保 Protobuf 消息的兼容性测试

## 参考资料

- [Protocol Buffers 官方文档](https://developers.google.com/protocol-buffers)
- [Python Protobuf 指南](https://developers.google.com/protocol-buffers/docs/pythontutorial)

