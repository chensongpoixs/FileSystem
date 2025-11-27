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
协议单元测试
"""

import struct
import json
from protocol import (
    Protocol, Message, MessageType, ProtocolException,
    create_login, create_login_response
)


def test_header_encode_decode():
    """测试消息头编码解码"""
    print("测试1: 消息头编码解码")
    
    # 测试数据
    message_id = 1  # LOGIN
    message_size = 100
    
    # 编码
    header = struct.pack(Protocol.HEADER_FORMAT, message_id, message_size)
    print(f"  编码: ID={message_id}, Size={message_size}")
    print(f"  十六进制: {header.hex()}")
    
    # 解码
    decoded_id, decoded_size = Protocol.decode_header(header)
    print(f"  解码: ID={decoded_id}, Size={decoded_size}")
    
    # 验证
    assert decoded_id == message_id, "消息ID不匹配"
    assert decoded_size == message_size, "消息大小不匹配"
    
    print("  ✅ 通过\n")


def test_message_roundtrip():
    """测试消息编码解码往返"""
    print("测试2: 消息编码解码往返")
    
    # 创建各种类型的消息
    messages = [
        create_login('admin', 'admin123'),
        create_login_response(True, '登录成功', {'user_id': 123, 'username': 'admin'}),
        create_login_response(False, '登录失败')
    ]
    
    for i, original_msg in enumerate(messages, 1):
        print(f"  测试消息 {i}: {original_msg.message_type.name}")
        
        # 编码
        encoded = Protocol.encode_message(original_msg)
        print(f"    编码大小: {len(encoded)}字节")
        
        # 解码头部
        header = encoded[:Protocol.HEADER_SIZE]
        msg_id, msg_size = Protocol.decode_header(header)
        print(f"    消息ID: {msg_id}, 消息体大小: {msg_size}字节")
        
        # 解码消息体
        body = encoded[Protocol.HEADER_SIZE:]
        decoded_msg = Protocol.decode_body(body, msg_id)
        
        # 验证
        assert decoded_msg.message_type == original_msg.message_type, "消息类型不匹配"
        assert decoded_msg.data == original_msg.data, "消息数据不匹配"
        
        print(f"    ✅ 通过")
    
    print()


def test_message_format():
    """测试消息格式"""
    print("测试3: 消息格式验证")
    
    # 创建LOGIN消息
    login = create_login('testuser', 'testpass')
    encoded = Protocol.encode_message(login)
    
    # 验证头部格式
    print(f"  完整消息: {len(encoded)}字节")
    print(f"  消息头 (十六进制): {encoded[:6].hex()}")
    
    # 手动解析头部
    msg_id_bytes = encoded[0:2]
    size_bytes = encoded[2:6]
    
    msg_id = struct.unpack('>H', msg_id_bytes)[0]
    msg_size = struct.unpack('>I', size_bytes)[0]
    
    print(f"  消息ID: {msg_id} (应为 {MessageType.LOGIN})")
    print(f"  消息体大小: {msg_size}字节")
    
    # 验证
    assert msg_id == MessageType.LOGIN, "消息ID错误"
    assert msg_size == len(encoded) - 6, "消息大小错误"
    
    # 验证消息体是有效的JSON
    body = encoded[6:]
    data = json.loads(body.decode('utf-8'))
    print(f"  消息体 (JSON): {json.dumps(data, ensure_ascii=False)}")
    
    assert data['type'] == MessageType.LOGIN, "消息体类型错误"
    
    print("  ✅ 通过\n")


def test_large_message():
    """测试大消息"""
    print("测试4: 大消息处理")
    
    # 创建1MB的用户名和密码（极端测试）
    large_username = 'X' * (512 * 1024)
    large_password = 'Y' * (512 * 1024)
    login = create_login(large_username, large_password)
    
    # 编码
    encoded = Protocol.encode_message(request)
    print(f"  大消息大小: {len(encoded) / 1024 / 1024:.2f} MB")
    
    # 解码头部
    header = encoded[:6]
    msg_id, msg_size = Protocol.decode_header(header)
    print(f"  消息ID: {msg_id}, 消息体大小: {msg_size / 1024 / 1024:.2f} MB")
    
    # 解码消息体
    body = encoded[6:]
    decoded_msg = Protocol.decode_body(body, msg_id)
    
    # 验证
    assert decoded_msg.data['username'] == large_username, "大消息用户名不匹配"
    assert decoded_msg.data['password'] == large_password, "大消息密码不匹配"
    
    print("  ✅ 通过\n")


def test_error_handling():
    """测试错误处理"""
    print("测试5: 错误处理")
    
    # 测试无效消息头大小
    print("  测试5.1: 无效消息头大小")
    try:
        Protocol.decode_header(b'\x00\x01\x00')  # 只有3字节
        assert False, "应该抛出异常"
    except ProtocolException as e:
        print(f"    捕获异常: {e}")
        print("    ✅ 通过")
    
    # 测试超大消息
    print("  测试5.2: 超大消息检测")
    try:
        # 创建一个声称有100MB的消息头
        header = struct.pack('>HI', 1, 100 * 1024 * 1024)
        Protocol.decode_header(header)
        assert False, "应该抛出异常"
    except ProtocolException as e:
        print(f"    捕获异常: {e}")
        print("    ✅ 通过")
    
    # 测试消息ID不匹配
    print("  测试5.3: 消息ID不匹配检测")
    try:
        # 创建一个消息
        message = create_login('admin', 'admin123')
        message_dict = message.to_dict()
        
        # 修改类型
        message_dict['type'] = MessageType.LOGIN_RESPONSE
        body = json.dumps(message_dict).encode('utf-8')
        
        # 尝试用错误的ID解码
        Protocol.decode_body(body, MessageType.LOGIN)
        assert False, "应该抛出异常"
    except ProtocolException as e:
        print(f"    捕获异常: {e}")
        print("    ✅ 通过")
    
    print()


def test_chinese_support():
    """测试中文支持"""
    print("测试6: 中文字符支持")
    
    # 创建包含中文的登录消息
    chinese_username = "测试用户"
    chinese_password = "密码123"
    login = create_login(chinese_username, chinese_password)
    
    # 编码
    encoded = Protocol.encode_message(login)
    print(f"  中文消息大小: {len(encoded)}字节")
    
    # 解码
    header = encoded[:6]
    msg_id, msg_size = Protocol.decode_header(header)
    body = encoded[6:]
    decoded_msg = Protocol.decode_body(body, msg_id)
    
    # 验证
    assert decoded_msg.data['username'] == chinese_username, "中文用户名不匹配"
    assert decoded_msg.data['password'] == chinese_password, "中文密码不匹配"
    print(f"  原始用户名: {chinese_username}")
    print(f"  解码用户名: {decoded_msg.data['username']}")
    
    print("  ✅ 通过\n")


def test_byte_order():
    """测试字节序（大端序）"""
    print("测试7: 字节序验证")
    
    # 测试消息ID字节序 (使用实际的LOGIN ID)
    message_id = MessageType.LOGIN  # 1 = 0x0001
    message_size = 0x56789ABC
    
    header = struct.pack('>HI', message_id, message_size)
    
    print(f"  消息ID: 0x{message_id:04X} ({message_id})")
    print(f"  消息大小: 0x{message_size:08X}")
    print(f"  编码 (十六进制): {header.hex()}")
    
    # 验证大端序
    # 消息ID 1 (0x0001) 应该编码为 00 01
    assert header[0] == 0x00, "消息ID高字节错误"
    assert header[1] == 0x01, "消息ID低字节错误"
    
    # 消息大小 0x56789ABC 应该编码为 56 78 9A BC
    assert header[2] == 0x56, "消息大小字节1错误"
    assert header[3] == 0x78, "消息大小字节2错误"
    assert header[4] == 0x9A, "消息大小字节3错误"
    assert header[5] == 0xBC, "消息大小字节4错误"
    
    print("  ✅ 通过\n")


def run_all_tests():
    """运行所有测试"""
    print("=" * 60)
    print("         协议单元测试")
    print("=" * 60)
    print()
    
    try:
        test_header_encode_decode()
        test_message_roundtrip()
        test_message_format()
        test_large_message()
        test_error_handling()
        test_chinese_support()
        test_byte_order()
        
        print("=" * 60)
        print("✅ 所有测试通过!")
        print("=" * 60)
        
    except AssertionError as e:
        print(f"\n❌ 测试失败: {e}")
    except Exception as e:
        print(f"\n❌ 测试出错: {e}")


if __name__ == '__main__':
    run_all_tests()

