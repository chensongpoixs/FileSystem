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
生成 Protobuf Python 模块的脚本
"""

import subprocess
import sys
import os

def generate_protobuf():
    """生成 Protobuf Python 代码"""
    proto_file = 'message.proto'
    output_dir = '.'
    
    if not os.path.exists(proto_file):
        print(f"错误: 找不到 {proto_file} 文件")
        return False
    
    try:
        # 使用 protoc 命令生成 Python 代码
        cmd = [
            'protoc',
            f'--python_out={output_dir}',
            proto_file
        ]
        
        print(f"正在生成 Protobuf Python 模块...")
        print(f"命令: {' '.join(cmd)}")
        
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        
        if os.path.exists('message_pb2.py'):
            print("✅ 成功生成 message_pb2.py")
            return True
        else:
            print("❌ 生成失败: 未找到 message_pb2.py")
            return False
            
    except subprocess.CalledProcessError as e:
        print(f"❌ 生成失败: {e}")
        print(f"错误输出: {e.stderr}")
        print("\n请确保已安装 protobuf 编译器:")
        print("  pip install protobuf")
        print("  或")
        print("  apt-get install protobuf-compiler  # Linux")
        print("  brew install protobuf              # macOS")
        return False
    except FileNotFoundError:
        print("❌ 错误: 找不到 protoc 命令")
        print("\n请安装 Protocol Buffers 编译器:")
        print("  Windows: 下载并安装 https://github.com/protocolbuffers/protobuf/releases")
        print("  Linux:   sudo apt-get install protobuf-compiler")
        print("  macOS:   brew install protobuf")
        return False


if __name__ == '__main__':
    success = generate_protobuf()
    sys.exit(0 if success else 1)

