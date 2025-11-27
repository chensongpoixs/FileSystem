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
安装和生成脚本
"""

import subprocess
import sys
import os

def install_dependencies():
    """安装依赖"""
    print("正在安装依赖...")
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
        print("✅ 依赖安装成功")
        return True
    except subprocess.CalledProcessError:
        print("❌ 依赖安装失败")
        return False

def generate_protobuf():
    """生成 Protobuf 代码"""
    print("正在生成 Protobuf 代码...")
    try:
        subprocess.check_call([sys.executable, 'generate_protobuf.py'])
        return True
    except subprocess.CalledProcessError:
        return False

def main():
    """主函数"""
    print("=" * 50)
    print("  Python Socket 通信系统 - 安装脚本")
    print("=" * 50)
    print()
    
    # 安装依赖
    if not install_dependencies():
        sys.exit(1)
    
    print()
    
    # 生成 Protobuf
    if not generate_protobuf():
        print("❌ Protobuf 生成失败，请手动运行: python generate_protobuf.py")
        sys.exit(1)
    
    print()
    print("=" * 50)
    print("✅ 安装完成!")
    print("=" * 50)
    print()
    print("使用方法:")
    print("  启动服务器: python server.py")
    print("  启动客户端: python client.py")
    print()

if __name__ == '__main__':
    main()

