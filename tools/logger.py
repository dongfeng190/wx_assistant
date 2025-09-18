import sys
from datetime import datetime
from typing import Optional, Callable
from PySide6.QtWidgets import QTextEdit

class Logger:
    """全局日志管理器"""
    
    # 消息类型颜色映射
    COLOR_MAP = {
        "info": "#17a2b8",
        "success": "#28a745", 
        "warning": "#ffc107",
        "error": "#dc3545"
    }
    
    def __init__(self):
        self._text_edit: Optional[QTextEdit] = None
        self._log_file: Optional[str] = None
        self._console_output = True
        
    def set_text_edit(self, text_edit: QTextEdit):
        """设置QTextEdit组件用于显示日志"""
        self._text_edit = text_edit
        
    def set_log_file(self, file_path: str):
        """设置日志文件路径"""
        self._log_file = file_path
        
    def set_console_output(self, enabled: bool):
        """设置是否输出到控制台"""
        self._console_output = enabled
        
    def append_log(self, message: str, message_type: str = "info"):
        """添加日志消息
        
        Args:
            message: 日志消息内容
            message_type: 消息类型 ["info", "success", "warning", "error"]
        """
        # 获取当前时间
        time_str = datetime.now().strftime("%H:%M:%S")
        
        # 根据消息类型设置颜色
        color = self.COLOR_MAP.get(message_type, "#17a2b8")
        
        # 格式化消息
        formatted_message = f'<span style="color: {color};">[{time_str}] {message}</span>'
        
        # 输出到QTextEdit（如果设置了）
        if self._text_edit:
            self._text_edit.append(formatted_message)
            # 自动滚动到底部
            scrollbar = self._text_edit.verticalScrollBar()
            scrollbar.setValue(scrollbar.maximum())
            
        # 输出到控制台（如果启用）
        if self._console_output:
            try:
                print(f"[{time_str}] [{message_type.upper()}] {message}")
            except UnicodeEncodeError:
                # 如果控制台不支持emoji，使用替代字符
                clean_message = message.encode('gbk', errors='replace').decode('gbk')
                print(f"[{time_str}] [{message_type.upper()}] {clean_message}")
            
        # 写入日志文件（如果设置了）
        if self._log_file:
            try:
                with open(self._log_file, 'a', encoding='utf-8') as f:
                    f.write(f"[{time_str}] [{message_type.upper()}] {message}\n")
            except Exception as e:
                print(f"写入日志文件失败: {e}")

# 创建全局日志实例
logger = Logger()

# 便利函数，供全局调用
def append_log(message: str, message_type: str = "info"):
    """全局日志函数"""
    logger.append_log(message, message_type)

def set_log_text_edit(text_edit: QTextEdit):
    """设置日志显示的QTextEdit组件"""
    logger.set_text_edit(text_edit)