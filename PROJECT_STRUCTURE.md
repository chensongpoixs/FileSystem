# 项目目录结构

## 目录说明

```
file_system/
├── src/                    # 源代码目录
│   ├── client.py          # 客户端程序
│   ├── server.py          # 服务器端程序
│   └── protocol.py        # 协议处理模块
│
├── proto/                  # Protobuf 定义文件
│   └── message.proto      # 消息定义文件
│
├── docs/                   # 文档目录
│   ├── README.md          # 项目主文档
│   ├── QUICKSTART.md      # 快速开始指南
│   ├── MULTI_USER_GUIDE.md # 多用户使用指南
│   ├── README_PROTOBUF.md # Protobuf 使用说明
│   ├── ROOM_FEATURE.md    # 房间功能说明
│   └── DIRECTORY_QUERY_GUIDE.md # 目录查询指南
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
└── PROJECT_STRUCTURE.md  # 本文件（项目结构说明）
```

## 目录详细说明

### src/ - 源代码目录
包含所有核心源代码文件：
- **client.py**: Socket 客户端实现，支持交互模式和自动测试模式
- **server.py**: Socket 服务器实现，支持多客户端并发和房间管理
- **protocol.py**: 协议处理模块，负责消息编码/解码和 Protobuf 序列化

### proto/ - Protobuf 定义
包含 Protocol Buffers 消息定义文件：
- **message.proto**: 定义所有消息类型（登录、目录查询、文件操作等）

### docs/ - 文档目录
包含项目所有文档：
- **README.md**: 项目主文档，包含项目介绍、安装和使用说明
- **QUICKSTART.md**: 快速开始指南，帮助用户快速上手
- **MULTI_USER_GUIDE.md**: 多用户房间功能使用指南
- **README_PROTOBUF.md**: Protobuf 集成和使用说明
- **ROOM_FEATURE.md**: 房间功能详细说明
- **DIRECTORY_QUERY_GUIDE.md**: 目录查询功能使用指南

### tests/ - 测试目录
包含测试相关文件：
- **test_protocol.py**: 协议层单元测试
- **run_tests.bat**: Windows 平台测试运行脚本
- **run_tests.sh**: Linux/macOS 平台测试运行脚本

### scripts/ - 脚本目录
包含辅助脚本：
- **generate_protobuf.py**: 自动生成 Protobuf Python 模块的脚本
- **setup.py**: 一键安装依赖和生成 Protobuf 的脚本

## 使用说明

### 运行服务器
```bash
python src/server.py
```

### 运行客户端
```bash
python src/client.py
```

### 生成 Protobuf 文件
```bash
python scripts/generate_protobuf.py
```

### 运行测试
```bash
# Windows
tests\run_tests.bat

# Linux/macOS
bash tests/run_tests.sh
```

### 一键安装
```bash
python scripts/setup.py
```

## 注意事项

1. **Protobuf 文件生成**: 首次运行前需要生成 Protobuf Python 模块
2. **依赖安装**: 运行前需要安装 `requirements.txt` 中的依赖
3. **路径引用**: 代码中的相对路径可能需要根据新的目录结构调整

