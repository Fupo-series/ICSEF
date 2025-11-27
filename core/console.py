"""
控制台模块 - 提供交互式命令行界面
"""

import cmd
import os
from typing import Optional
from core.exploit import Exploit


class Console(cmd.Cmd):
    """ICSEF交互式控制台"""
    
    intro = """

    ██╗ ██████╗███████╗███████╗███████╗
    ██║██╔════╝██╔════╝██╔════╝██╔════╝
    ██║██║     ███████╗█████╗  █████╗  
    ██║██║     ╚════██║██╔══╝  ██╔══╝  
    ██║╚██████╗███████║███████╗██║     
    ╚═╝ ╚═════╝╚══════╝╚══════╝╚═╝     
                                        
    ───────────────────────────────────
    Industrial Control System 
    Exploitation Framework v2.0
    ───────────────────────────────────

    ⚡ 17 Exploits Loaded | 3 Vendors Supported
    🎯 Type 'help' for available commands
    💀 Use at your own risk - For research only

"""
    
    prompt = "\033[1;36mICSEF\033[0m > "
    
    def __init__(self, framework):
        """初始化控制台"""
        super().__init__()
        self.framework = framework
        self.current_exploit: Optional[Exploit] = None
        self.current_exploit_name = ""
    
    def update_prompt(self):
        """更新命令提示符"""
        if self.current_exploit_name:
            self.prompt = f"\033[1;36mICSEF\033[0m(\033[91m{self.current_exploit_name}\033[0m) > "
        else:
            self.prompt = "\033[1;36mICSEF\033[0m > "
    
    # ==================== 命令实现 ====================
    
    def do_search(self, arg):
        """搜索可用的exploit模块
        用法: search <关键词>
        示例: search S7_300
        """
        if not arg:
            print("[!] 请指定搜索关键词")
            return
        
        results = self.framework.search_exploits(arg)
        if results:
            print(f"\n找到 {len(results)} 个匹配的exploit:\n")
            print(f"{'路径':<50} {'名称':<30}")
            print("=" * 80)
            for path, info in results:
                print(f"{path:<50} {info.get('Name', 'N/A'):<30}")
            print()
        else:
            print("[!] 未找到匹配的exploit")
    
    def do_list(self, arg):
        """列出所有可用的exploit模块
        用法: list [分类]
        示例: list
              list siemens
        """
        exploits = self.framework.list_exploits(arg if arg else None)
        
        if not exploits:
            print("[!] 没有找到exploit模块")
            return
        
        print(f"\n可用Exploit模块 ({len(exploits)}个):\n")
        
        # 按分类显示
        categories = {}
        for path in exploits:
            parts = path.split('/')
            if len(parts) >= 2:
                category = parts[1]
                if category not in categories:
                    categories[category] = []
                categories[category].append(path)
        
        for category, items in sorted(categories.items()):
            print(f"\n[{category.upper()}]")
            for item in sorted(items):
                print(f"  - {item}")
        print()
    
    def do_use(self, arg):
        """加载指定的exploit模块
        用法: use <exploit路径>
        示例: use exploits/siemens/S7_300_StopOrStart
        """
        if not arg:
            print("[!] 用法: use <exploit路径>")
            return
        
        exploit = self.framework.load_exploit(arg)
        if exploit:
            self.current_exploit = exploit
            self.current_exploit_name = arg
            self.update_prompt()
            print(f"[+] 已加载exploit: {arg}")
            print(f"[*] 输入 'show options' 查看配置选项")
        else:
            print(f"[!] 加载失败: {arg}")
    
    def do_show(self, arg):
        """显示信息
        用法: show <类型>
        可用类型:
          - options  : 显示当前exploit的选项
          - info     : 显示当前exploit的详细信息
          - exploits : 列出所有exploit（等同于list命令）
        """
        if not arg:
            print("[!] 用法: show <类型>")
            print("[!] 可用类型: options, info, exploits")
            return
        
        arg = arg.lower()
        
        if arg == 'options':
            if not self.current_exploit:
                print("[!] 请先使用'use'命令加载exploit")
                return
            
            options = self.current_exploit.get_options()
            if not options:
                print("[!] 当前exploit没有可配置选项")
                return
            
            print(f"\nExploit选项配置:\n")
            print(f"{'选项名':<20} {'当前值':<25} {'必需':<8} {'说明':<40}")
            print("=" * 100)
            for name, opt in options.items():
                required = "是" if opt['Required'] else "否"
                value = str(opt['Value']) if opt['Value'] else opt['Default']
                print(f"{name:<20} {value:<25} {required:<8} {opt['Description']:<40}")
            print()
        
        elif arg == 'info':
            if not self.current_exploit:
                print("[!] 请先使用'use'命令加载exploit")
                return
            
            info = self.current_exploit.get_info()
            print(f"\nExploit信息:\n")
            for key, value in info.items():
                if isinstance(value, list):
                    print(f"{key}:")
                    for item in value:
                        print(f"  - {item}")
                else:
                    print(f"{key}: {value}")
            print()
        
        elif arg == 'exploits':
            self.do_list('')
        
        else:
            print(f"[!] 未知类型: {arg}")
    
    def do_set(self, arg):
        """设置exploit选项
        用法: set <选项名> <值>
        示例: set ip 192.168.1.1
              set port 502
        """
        if not self.current_exploit:
            print("[!] 请先使用'use'命令加载exploit")
            return
        
        args = arg.split(maxsplit=1)
        if len(args) != 2:
            print("[!] 用法: set <选项名> <值>")
            return
        
        option_name, value = args
        if self.current_exploit.set_option(option_name, value):
            print(f"[+] {option_name} => {value}")
        else:
            print(f"[!] 未知选项: {option_name}")
    
    def do_run(self, arg):
        """运行当前的exploit
        用法: run
        别名: exploit
        """
        if not self.current_exploit:
            print("[!] 请先使用'use'命令加载exploit")
            return
        
        print(f"[*] 正在运行exploit: {self.current_exploit_name}")
        print("=" * 60)
        self.current_exploit.run()
        print("=" * 60)
    
    def do_exploit(self, arg):
        """运行当前的exploit（run命令的别名）"""
        self.do_run(arg)
    
    def do_check(self, arg):
        """检查目标是否可利用
        用法: check
        """
        if not self.current_exploit:
            print("[!] 请先使用'use'命令加载exploit")
            return
        
        valid, error = self.current_exploit.validate_options()
        if not valid:
            print(f"[!] {error}")
            return
        
        print("[*] 正在检查目标...")
        if self.current_exploit.check():
            print("[+] 目标可能存在漏洞")
        else:
            print("[-] 目标可能不存在漏洞")
    
    def do_back(self, arg):
        """返回主菜单，取消当前加载的exploit
        用法: back
        """
        if self.current_exploit:
            self.current_exploit = None
            self.current_exploit_name = ""
            self.update_prompt()
            print("[*] 已返回主菜单")
        else:
            print("[!] 当前未加载任何exploit")
    
    def do_clear(self, arg):
        """清屏
        用法: clear
        """
        os.system('clear' if os.name != 'nt' else 'cls')
    
    def do_exit(self, arg):
        """退出ICSEF框架
        用法: exit 或 quit
        """
        print("\n[*] 感谢使用ICSEF框架，再见!\n")
        return True
    
    def do_quit(self, arg):
        """退出ICSEF框架（exit命令的别名）"""
        return self.do_exit(arg)
    
    def do_banner(self, arg):
        """显示欢迎横幅
        用法: banner
        """
        print(self.intro)
    
    # ==================== 命令补全 ====================
    
    def complete_use(self, text, line, begidx, endidx):
        """use命令的自动补全"""
        exploits = self.framework.list_exploits()
        if not text:
            return exploits
        return [e for e in exploits if e.startswith(text)]
    
    def complete_show(self, text, line, begidx, endidx):
        """show命令的自动补全"""
        options = ['options', 'info', 'exploits']
        if not text:
            return options
        return [o for o in options if o.startswith(text)]
    
    def complete_set(self, text, line, begidx, endidx):
        """set命令的自动补全"""
        if not self.current_exploit:
            return []
        
        options = list(self.current_exploit.get_options().keys())
        if not text:
            return options
        return [o for o in options if o.startswith(text)]
    
    # ==================== 错误处理 ====================
    
    def emptyline(self):
        """处理空行输入"""
        pass
    
    def default(self, line):
        """处理未知命令"""
        print(f"[!] 未知命令: {line}")
        print("[*] 输入 'help' 查看可用命令")
