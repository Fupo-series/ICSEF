"""
框架核心模块 - 管理exploit模块的加载和执行
"""

import os
import importlib.util
import importlib
from typing import Optional, List, Tuple, Dict, Any
from core.exploit import Exploit


class Framework:
    """ICVSF框架核心类"""
    
    def __init__(self, exploits_dir: str = "./exploits"):
        """初始化框架"""
        self.exploits_dir = exploits_dir
        self.exploits_cache = {}  # 缓存已加载的exploit类
        self.exploits_list = []   # exploit路径列表
        
        # 扫描exploits目录
        self._scan_exploits()
    
    def _scan_exploits(self):
        """扫描exploits目录，构建可用模块列表"""
        self.exploits_list = []
        
        if not os.path.exists(self.exploits_dir):
            print(f"[!] Exploits目录不存在: {self.exploits_dir}")
            return
        
        for root, dirs, files in os.walk(self.exploits_dir):
            for file in files:
                if file.endswith('.py') and not file.startswith('__'):
                    # 构建相对路径
                    full_path = os.path.join(root, file)
                    rel_path = os.path.relpath(full_path, '.')
                    # 去掉.py后缀
                    module_path = rel_path[:-3].replace(os.sep, '/')
                    self.exploits_list.append(module_path)
    
    def list_exploits(self, category: Optional[str] = None) -> List[str]:
        """
        列出所有exploit模块
        
        参数:
            category: 可选的分类过滤（如'siemens', 'omron'等）
        
        返回:
            exploit路径列表
        """
        if category:
            return [e for e in self.exploits_list if category.lower() in e.lower()]
        return self.exploits_list
    
    def search_exploits(self, keyword: str) -> List[Tuple[str, Dict[str, Any]]]:
        """
        搜索exploit模块
        
        参数:
            keyword: 搜索关键词
        
        返回:
            匹配的exploit列表 [(路径, 信息字典), ...]
        """
        results = []
        keyword_lower = keyword.lower()
        
        for exploit_path in self.exploits_list:
            # 检查路径是否匹配
            if keyword_lower in exploit_path.lower():
                # 尝试加载获取详细信息
                try:
                    exploit = self.load_exploit(exploit_path)
                    if exploit:
                        info = exploit.get_info()
                        results.append((exploit_path, info))
                except:
                    results.append((exploit_path, {'Name': 'N/A'}))
        
        return results
    
    def load_exploit(self, exploit_path: str) -> Optional[Exploit]:
        """
        加载指定的exploit模块
        
        参数:
            exploit_path: exploit路径（如 'exploits/siemens/S7_300_Crash'）
        
        返回:
            Exploit实例，失败返回None
        """
        try:
            # 规范化路径
            if not exploit_path.startswith('exploits/'):
                exploit_path = f'exploits/{exploit_path}'
            
            # 检查缓存
            if exploit_path in self.exploits_cache:
                # 返回新实例
                return self.exploits_cache[exploit_path]()
            
            # 转换为文件路径
            file_path = exploit_path.replace('/', os.sep) + '.py'
            
            if not os.path.exists(file_path):
                print(f"[!] Exploit文件不存在: {file_path}")
                return None
            
            # 动态导入模块
            spec = importlib.util.spec_from_file_location(
                exploit_path.replace('/', '.'),
                file_path
            )
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            # 查找Exploit子类
            exploit_class = None
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                if (isinstance(attr, type) and 
                    issubclass(attr, Exploit) and 
                    attr is not Exploit):
                    exploit_class = attr
                    break
            
            if not exploit_class:
                print(f"[!] 未找到Exploit类: {exploit_path}")
                return None
            
            # 缓存类定义
            self.exploits_cache[exploit_path] = exploit_class
            
            # 返回实例
            return exploit_class()
            
        except Exception as e:
            print(f"[!] 加载exploit失败: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def reload_exploits(self):
        """重新扫描exploits目录"""
        self.exploits_cache.clear()
        self._scan_exploits()
        print(f"[+] 已重新加载，找到 {len(self.exploits_list)} 个exploit模块")
    
    def get_stats(self) -> Dict[str, Any]:
        """获取框架统计信息"""
        stats = {
            'total_exploits': len(self.exploits_list),
            'categories': {}
        }
        
        for exploit_path in self.exploits_list:
            parts = exploit_path.split('/')
            if len(parts) >= 2:
                category = parts[1]
                stats['categories'][category] = stats['categories'].get(category, 0) + 1
        
        return stats
