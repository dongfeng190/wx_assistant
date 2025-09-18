# coding:utf-8
"""
状态管理器 - 提供统一的状态颜色映射和管理
"""

class StatusManager:
    """统一的状态颜色管理器"""
    
    # 状态文本到颜色类型的映射
    STATUS_COLOR_MAP = {
        # 初始化相关
        "未就绪": "normal",
        "正在初始化系统": "info",
        "正在检查软件激活状态": "info",
        "正在连接微信": "info",
        "正在初始化数据库": "info",
        "系统初始化开始": "info",
        "系统初始化完成": "success",
        "系统就绪": "ready",
        "初始化失败": "error",
        
        # 激活相关
        "已激活": "ready",
        "未激活": "warning",
        "激活检查失败": "error",
        "激活检查异常": "error",
        "软件激活验证通过": "success",
        "软件未激活": "warning",
        
        # 微信连接相关
        "连接微信": "normal",
        "微信已连接": "ready",
        "微信连接失败": "error",
        "微信连接异常": "error",
        "微信连接成功": "success",
        "微信连接状态: 已连接": "success",
        "微信连接状态: 未连接": "error",
        
        # 数据库相关
        "数据库初始化完成": "success",
        "数据库就绪": "ready",
        "数据库初始化失败": "error",
        "数据库初始化异常": "error",
        "数据库状态: 初始化完成": "success",
        "数据库状态: 初始化失败": "error",
        
        # 通用状态
        "成功": "success",
        "失败": "error",
        "错误": "error",
        "警告": "warning",
        "信息": "info",
        "正常": "normal",
    }
    
    @staticmethod
    def get_status_color_type(status_text):
        """根据状态文本获取对应的颜色类型
        
        Args:
            status_text: 状态文本
            
        Returns:
            str: 颜色类型 ["normal", "ready", "error", "warning", "info"]
        """
        # 精确匹配
        if status_text in StatusManager.STATUS_COLOR_MAP:
            return StatusManager.STATUS_COLOR_MAP[status_text]
        
        # 模糊匹配 - 包含关键词
        if "错误" in status_text or "失败" in status_text or "异常" in status_text:
            return "error"
        if "成功" in status_text or "就绪" in status_text or "已激活" in status_text or "已连接" in status_text:
            return "ready"
        if "警告" in status_text or "未激活" in status_text:
            return "warning"
        if "信息" in status_text or "正在" in status_text or "检查" in status_text or "连接" in status_text:
            return "info"
        
        # 默认返回正常状态
        return "normal"
    
    @staticmethod
    def is_ready_state(status_text):
        """判断是否为就绪状态
        
        Args:
            status_text: 状态文本
            
        Returns:
            bool: 是否为就绪状态
        """
        color_type = StatusManager.get_status_color_type(status_text)
        return color_type == "ready"
    
    @staticmethod
    def is_error_state(status_text):
        """判断是否为错误状态
        
        Args:
            status_text: 状态文本
            
        Returns:
            bool: 是否为错误状态
        """
        color_type = StatusManager.get_status_color_type(status_text)
        return color_type == "error"
    
    @staticmethod
    def get_button_color_type(is_connected, has_error=False):
        """获取按钮颜色类型
        
        Args:
            is_connected: 是否已连接
            has_error: 是否有错误
            
        Returns:
            str: 按钮颜色类型
        """
        if has_error:
            return "error"
        return "ready" if is_connected else "normal"

# 便捷函数
def get_status_color(status_text):
    """便捷函数：获取状态颜色类型"""
    return StatusManager.get_status_color_type(status_text)

def is_system_ready(status_text):
    """便捷函数：判断系统是否就绪"""
    return StatusManager.is_ready_state(status_text)

def get_button_status_color(is_connected, has_error=False):
    """便捷函数：获取按钮状态颜色"""
    return StatusManager.get_button_color_type(is_connected, has_error)