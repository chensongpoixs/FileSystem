# 房间功能说明

## 功能概述

系统现在支持房间功能，允许两个用户在同一个房间内进行文件操作指令的转发和同步。

## 主要特性

### 1. 房间管理

- **创建房间**: 如果房间不存在，登录时自动创建
- **加入房间**: 登录时指定房间名和房间密码
- **房间容量**: 支持多个用户（无人数限制）
- **房间密码**: 房间有密码保护
- **用户标识**: 每个用户有唯一的连接ID和用户名

### 2. 连接管理

- **连接ID**: 每个连接分配唯一的连接ID
- **连接标识**: 连接ID用于标识和转发消息
- **自动清理**: 连接断开时自动从房间移除

### 3. 文件操作转发

支持以下文件操作指令：

- **create**: 创建文件
- **delete**: 删除文件
- **modify**: 修改文件
- **rename**: 重命名文件
- **move**: 移动文件
- **copy**: 复制文件

**转发机制**:
- 当用户发送文件操作时，自动转发给房间内**所有其他用户**
- 支持点对点发送（通过 `to_connection_id` 指定接收者）
- 支持广播模式（`to_connection_id = 0` 表示广播给所有人）

## 使用流程

### 服务器端

```bash
python server.py
```

服务器会自动：
- 管理房间的创建和删除
- 验证房间密码
- 限制房间人数（最多2人）
- 转发房间内的文件操作指令

### 客户端1

```bash
python client.py
```

输入：
- 用户名: `admin`
- 密码: `admin123`
- 房间名: `room1`
- 房间密码: `pass123`

### 客户端2

```bash
python client.py
```

输入：
- 用户名: `test`
- 密码: `test123`
- 房间名: `room1`  (相同房间)
- 房间密码: `pass123`  (相同密码)

## 消息流程

### 登录流程

```
客户端1                   服务器                   客户端2
   |                        |                        |
   |-- LoginRequest ------>|                        |
   |   (room_name,         |                        |
   |    room_password)     |                        |
   |                        |                        |
   |<-- LoginResponse -----|                        |
   |   (connection_id,     |                        |
   |    room_id)           |                        |
   |                        |                        |
   |                        |<-- LoginRequest ------|
   |                        |   (room_name,         |
   |                        |    room_password)     |
   |                        |                        |
   |                        |-- LoginResponse ----->|
   |                        |   (connection_id,     |
   |                        |    room_id)           |
```

### 文件操作转发流程

```
客户端1                   服务器                   客户端2
   |                        |                        |
   |-- FileOperation ----->|                        |
   |   (create file)       |                        |
   |                        |                        |
   |                        |-- RoomMessage ------->|
   |                        |   (转发文件操作)      |
   |                        |                        |
```

## 消息格式

### 登录请求 (LoginRequest)

```protobuf
message LoginRequest {
    string username = 1;
    string password = 2;
    string room_name = 3;      // 房间名
    string room_password = 4;   // 房间密码
}
```

### 登录响应 (LoginResponse)

```protobuf
message LoginResponse {
    bool success = 1;
    string message = 2;
    UserInfo user_info = 3;
    string room_id = 4;         // 房间ID
    int32 connection_id = 5;   // 当前连接的ID
}
```

### 文件操作 (FileOperation)

```protobuf
message FileOperation {
    int32 connection_id = 1;  // 发送者连接ID
    string operation = 2;      // 操作类型
    string file_path = 3;      // 文件路径
    string old_path = 4;       // 旧路径
    string new_path = 5;       // 新路径
    bytes file_content = 6;    // 文件内容
    int64 file_size = 7;       // 文件大小
    string timestamp = 8;      // 时间戳
}
```

### 房间消息 (RoomMessage)

```protobuf
message RoomMessage {
    int32 from_connection_id = 1;  // 发送者连接ID
    int32 to_connection_id = 2;     // 接收者连接ID (0=广播)
    FileOperation file_operation = 3;
    string message = 4;
}
```

## 客户端命令

登录成功后，可以使用以下命令：

```
create <文件路径> [内容]  - 创建文件
delete <文件路径>          - 删除文件
modify <文件路径> [内容]   - 修改文件
rename <旧路径> <新路径>   - 重命名文件
move <旧路径> <新路径>     - 移动文件
copy <源路径> <目标路径>   - 复制文件
quit                      - 退出
```

## 示例场景

### 场景1: 多个用户协作编辑文件

1. **用户A** 登录房间 `room1`，密码 `pass123`
2. **用户B** 登录房间 `room1`，密码 `pass123`
3. **用户C** 登录房间 `room1`，密码 `pass123`
4. **用户A** 执行: `create /doc/file.txt Hello`
5. **用户B** 和 **用户C** 都收到文件创建通知
6. **用户B** 执行: `modify /doc/file.txt Hello World`
7. **用户A** 和 **用户C** 都收到文件修改通知
8. **用户C** 执行: `delete /doc/file.txt`
9. **用户A** 和 **用户B** 都收到文件删除通知

### 场景2: 多用户文件同步

1. **用户A** 在房间内执行文件操作
2. 所有操作自动转发给房间内**所有其他用户**（用户B、用户C等）
3. 所有用户都可以实时看到彼此的文件操作
4. 实现多用户之间的文件操作实时同步
5. 支持任意两个用户之间的点对点通信

## 测试账号

| 用户名 | 密码 |
|--------|------|
| admin | admin123 |
| test | test123 |
| user | user123 |

## 注意事项

1. **房间人数**: 支持多个用户（无人数限制）
2. **房间密码**: 必须输入正确的房间密码才能加入
3. **连接ID**: 系统自动分配，用于标识连接
4. **消息转发**: 文件操作会自动转发给房间内**所有其他用户**
5. **点对点通信**: 支持指定接收者进行点对点消息发送
6. **断开连接**: 用户断开连接后自动从房间移除
7. **多用户协作**: 多个用户可以同时在一个房间内，看到彼此的文件操作

## 扩展功能建议

1. **房间列表**: 查看所有可用房间
2. **房间状态**: 显示房间内用户信息
3. **文件内容同步**: 不仅转发操作，还同步文件内容
4. **操作历史**: 记录房间内的文件操作历史
5. **权限管理**: 不同用户有不同的操作权限

