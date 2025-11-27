#!/usr/bin/env python3
"""
ICSEF - Industrial Control System Exploitation Framework
工业控制系统漏洞利用框架 v2.0

作者: Anonymous
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.framework import Framework
from core.console import Console


def main():
    """主函数"""
    try:
        # 初始化框架
        framework = Framework(exploits_dir="./exploits")
        
        # 显示统计信息
        stats = framework.get_stats()
        print(f"\n[+] 框架初始化完成")
        print(f"[+] 已加载 {stats['total_exploits']} 个exploit模块")
        
        if stats['categories']:
            print(f"[+] 模块分类:")
            for category, count in sorted(stats['categories'].items()):
                print(f"    - {category}: {count} 个")
        
        # 启动控制台
        console = Console(framework)
        console.cmdloop()
        
    except KeyboardInterrupt:
        print("\n\n[!] 用户中断，正在退出...")
        sys.exit(0)
    except Exception as e:
        print(f"\n[!] 发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
