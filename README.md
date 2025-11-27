# Python Socket 客户端与服务器通信系统

一个基于 Socket 和 Protocol Buffers 的跨平台通信系统，支持多用户房间、目录查询和文件操作功能。

## 项目结构

```
file_system/
├── src/                    # 源代码目录
│   ├── client.py          # 客户端程序
│   ├── server.py          # 服务器端程序
│   ├── protocol.py        # 协议处理模块
│   └── web_server.py      # Web服务器模块
│
├── web/                    # Web界面文件
│   ├── templates/         # HTML模板
│   │   └── index.html    # 监控面板页面
│   └── static/           # 静态资源（CSS、JS等）
│
├── proto/                  # Protobuf 定义文件
│   └── message.proto      # 消息定义文件
│
├── docs/                   # 文档目录
│   ├── README.md          # 项目主文档（本文件）
│   ├── QUICKSTART.md      # 快速开始指南
│   ├── MULTI_USER_GUIDE.md # 多用户使用指南
│   ├── README_PROTOBUF.md # Protobuf 使用说明
│   ├── ROOM_FEATURE.md    # 房间功能说明
│   ├── DIRECTORY_QUERY_GUIDE.md # 目录查询指南
│   └── PROJECT_STRUCTURE.md # 项目结构说明
│
├── tests/                  # 测试目录
│   ├── test_protocol.py  # 协议测试脚本
│   ├── run_tests.bat     # Windows 测试运行脚本
│   └── run_tests.sh      # Linux/macOS 测试运行脚本
│
├── scripts/                # 脚本目录
│   ├── generate_protobuf.py # Protobuf 生成脚本
│   └── setup.py           # 一键安装脚本
│
├── .gitignore             # Git 忽略文件配置
├── requirements.txt       # Python 依赖包列表
└── README.md             # 本文件
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 生成 Protobuf 文件

```bash
python scripts/generate_protobuf.py
```

或使用一键安装脚本：

```bash
python scripts/setup.py
```

### 3. 启动服务器

```bash
python src/server.py
```

启动后，Web监控面板会自动启动，访问地址：
```
http://localhost:5000
```

在Web界面可以查看：
- 服务器运行状态和连接信息
- 所有房间及其用户列表
- 系统CPU、内存、磁盘使用情况

### 4. 启动客户端

```bash
python src/client.py
```

## 主要功能

- ✅ **多用户房间系统**: 支持多个用户同时在线，房间内消息转发
- ✅ **目录查询**: 查询服务器端磁盘、目录和文件信息
- ✅ **文件操作**: 支持删除目录/文件、创建目录/文件、读写文件等操作
- ✅ **Web监控面板**: 使用WebSocket实时推送服务器状态、房间信息、系统资源（CPU、内存、磁盘）
- ✅ **Protocol Buffers**: 使用 Protobuf 进行高效的消息序列化
- ✅ **6字节消息头**: [2字节消息ID][4字节消息大小]的紧凑协议
- ✅ **跨平台支持**: Windows、Linux、macOS

## 详细文档

- [快速开始指南](docs/QUICKSTART.md)
- [多用户使用指南](docs/MULTI_USER_GUIDE.md)
- [Protobuf 使用说明](docs/README_PROTOBUF.md)
- [房间功能说明](docs/ROOM_FEATURE.md)
- [目录查询指南](docs/DIRECTORY_QUERY_GUIDE.md)
- [Web监控面板指南](docs/WEB_MONITOR.md)
- [项目结构说明](docs/PROJECT_STRUCTURE.md)

## 许可证

本项目采用 MIT 许可证。

