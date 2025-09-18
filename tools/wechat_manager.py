'''
Author: dongfeng dongfeng@17qj.co
Date: 2025-09-03 16:33:14
LastEditors: dongfeng dongfeng@17qj.co
LastEditTime: 2025-09-13 19:57:41
FilePath: \sqllite_demo\wechat_manager.py
Description: WeChat管理器，集成激活管理和微信连接
'''

import os
import json
from typing import Optional, Dict, Any
from datetime import datetime, timedelta

class ActivationManager:
    """激活管理器 - 负责软件激活状态管理"""
    
    def __init__(self):
        self._activation_cache: Optional[bool] = None
        self._cache_file = './cache/activation_cache.json'
        self._cache_expiry = timedelta(hours=1)  # 缓存1小时
    
    def is_activated(self, force_refresh: bool = False) -> bool:
        """检查软件是否已激活
        
        Args:
            force_refresh: 是否强制刷新缓存
            
        Returns:
            bool: True表示已激活，False表示未激活或检查失败
        """
        try:
            # print(f"[DEBUG] 检查激活状态，强制刷新: {force_refresh}")
            
            # 如果不需要强制刷新，先检查缓存
            if not force_refresh and self._check_cache():
                # print(f"[DEBUG] 使用缓存的激活状态: {self._activation_cache}")
                return self._activation_cache or False
            
            # 检查激活状态
            print("[DEBUG] 正在导入 wxautox.utils.useful 模块...")
            from wxautox.utils.useful import check_license
            print("[DEBUG] 成功导入 check_license 函数")
            
            print("[DEBUG] 正在调用 check_license()...")
            activated = check_license()
            print(f"[DEBUG] check_license() 返回: {activated}")
            
            # 更新缓存
            self._update_cache(activated)
            self._activation_cache = activated
            
            return activated
            
        except ImportError as e:
            # 如果无法导入激活模块，返回True（开发模式）
            print(f"⚠️ 无法导入激活检查模块: {e}")
            print("⚠️ 返回True（开发模式），跳过激活检查")
            return True
        except Exception as e:
            print(f"❌ 激活检查失败: {e}")
            import traceback
            print(f"[DEBUG] 详细错误信息:\n{traceback.format_exc()}")
            return False
    
    def activate(self, license_code: str) -> Dict[str, Any]:
        """激活软件
        
        Args:
            license_code: 激活码
            
        Returns:
            Dict: 包含激活结果的字典
        """
        result = {
            'success': False,
            'message': '',
            'activated': False
        }
        
        if not license_code or not license_code.strip():
            result['message'] = "请输入有效的激活码"
            return result
        
        try:
            from wxautox.utils.useful import authenticate, check_license
            
            # 执行激活
            authenticate(license_code.strip())
            
            # 验证激活结果
            activated = check_license()
            
            if activated:
                self._update_cache(True)
                self._activation_cache = True
                result.update({
                    'success': True,
                    'message': "软件激活成功！",
                    'activated': True
                })
            else:
                result['message'] = "激活码无效或已达到使用限制"
                
        except ImportError:
            result['message'] = "激活模块不可用"
        except Exception as e:
            result['message'] = f"激活失败: {str(e)}"
        
        return result
    
    def _check_cache(self) -> bool:
        """检查缓存是否有效"""
        if not os.path.exists(self._cache_file):
            return False
        
        try:
            with open(self._cache_file, 'r', encoding='utf-8') as f:
                cache_data = json.load(f)
                
            # 检查缓存时间
            cache_time = datetime.fromisoformat(cache_data.get('timestamp', ''))
            if datetime.now() - cache_time < self._cache_expiry:
                self._activation_cache = cache_data.get('activated', False)
                return True
                
        except (json.JSONDecodeError, ValueError, KeyError):
            pass
        
        return False
    
    def _update_cache(self, activated: bool):
        """更新激活状态缓存"""
        try:
            cache_data = {
                'activated': activated,
                'timestamp': datetime.now().isoformat()
            }
            
            with open(self._cache_file, 'w', encoding='utf-8') as f:
                json.dump(cache_data, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            print(f"⚠️ 缓存更新失败: {e}")
    
    def clear_cache(self):
        """清除激活缓存"""
        self._activation_cache = None
        if os.path.exists(self._cache_file):
            try:
                os.remove(self._cache_file)
            except Exception as e:
                print(f"⚠️ 清除缓存失败: {e}")


class WeChatManager:
    """微信管理器 - 负责微信连接和激活管理"""
    
    def __init__(self):
        self._WeChat = None
        self._WX_AVAILABLE = False
        self._wx_instance = None
        self.activation_manager = ActivationManager()
    
    @property
    def WeChat(self):
        """延迟加载WeChat类"""
        if self._WeChat is None:
            try:
                from wxautox import WeChat
                self._WeChat = WeChat
                self._WX_AVAILABLE = True
            except ImportError:
                self._WeChat = None
                self._WX_AVAILABLE = False
        return self._WeChat
    
    def init_wechat(self) -> Optional[Any]:
        """初始化微信连接"""
        try:
            if not self.is_activated():
                print("❌ 软件未激活，无法连接微信")
                return None
                
            WeChatClass = self.WeChat
            if WeChatClass is None:
                print("❌ wxautox库不可用")
                return None
                
            print("🔄 正在连接微信...")
            wx = WeChatClass()
            print("✅ 微信连接成功！")
            self._wx_instance = wx
            return wx
            
        except Exception as e:
            print(f"❌ 微信连接失败: {e}")
            return None
    
    def get_wx_instance(self) -> Optional[Any]:
        """获取已初始化的微信实例"""
        return self._wx_instance
    
    def is_activated(self) -> bool:
        """检查软件是否已激活"""
        return self.activation_manager.is_activated()
    
    def activate(self, license_code: str) -> Dict[str, Any]:
        """激活软件"""
        return self.activation_manager.activate(license_code)
    
    def is_available(self) -> bool:
        """检查wxautox库是否可用"""
        return self._WX_AVAILABLE
    
    def get_nickname(self) -> Optional[str]:
        """获取微信昵称"""
        if self._wx_instance:
            try:
                return self._wx_instance.nickname
            except AttributeError:
                pass
        return None


if __name__ == '__main__':
    # from wxautox.utils.useful import check_license
    # state = check_license()  # True or False判断是否已激活
    # if state:
    #     print("已激活")
    # else:
    #     print("未激活")
    # 测试代码
    wechat_manager = WeChatManager()
    
    # 检查激活状态
    if not wechat_manager.is_activated():
        print("软件未激活，请先激活")
        license_code = input("请输入激活码：")
        result = wechat_manager.activate(license_code)
        print(result['message'])
    
    # 初始化微信
    wx = wechat_manager.init_wechat()
    if wx:
        print(f"微信连接成功，用户：{wechat_manager.get_nickname()}")
    else:
        print("微信连接失败")