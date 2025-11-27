# 快速开始指南

## 5分钟快速上手

### 步骤 1: 安装依赖

```bash
pip install -r requirements.txt
```

### 步骤 2: 生成 Protobuf 代码

```bash
python generate_protobuf.py
```

**或者使用一键安装脚本**:
```bash
python setup.py
```

### 步骤 3: 测试协议

```bash
python protocol.py
```

如果看到 "✅ 所有测试通过!"，说明安装成功。

### 步骤 4: 启动服务器

```bash
python server.py
```

### 步骤 5: 启动客户端（新终端）

**交互模式**:
```bash
python client.py
```

**自动测试模式**:
```bash
python client.py 127.0.0.1 8888 --test
```

## 测试账号

| 用户名 | 密码 |
|--------|------|
| admin | admin123 |
| test | test123 |
| user | user123 |

## 常见问题

### Q: 找不到 message_pb2.py

**解决**: 运行 `python generate_protobuf.py`

### Q: ImportError: No module named 'protobuf'

**解决**: 运行 `pip install protobuf`

### Q: 找不到 protoc 命令

**解决**: 
- Windows: 下载并安装 [Protocol Buffers](https://github.com/protocolbuffers/protobuf/releases)
- Linux: `sudo apt-get install protobuf-compiler`
- macOS: `brew install protobuf`

## 下一步

- 阅读 [README.md](README.md) 了解详细功能
- 阅读 [README_PROTOBUF.md](README_PROTOBUF.md) 了解 Protobuf 使用
- 运行 `python test_protocol.py` 进行完整测试

