from PySide6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTextEdit, QWidget
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout
from qfluentwidgets import (ScrollArea, PushButton, StrongBodyLabel, isDarkTheme)

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'test'))
from tools.style_sheet import StyleSheet
from tools.status_manager import get_status_color, get_button_status_color
from tools.logger import logger, append_log

class HomeManager(ScrollArea):
    """ Home page """
    page_loaded = Signal()  # 页面加载完成信号
    
    def __init__(self, parent=None, global_manager=None):
        super().__init__(parent)
        
        # 保存全局管理器引用
        self.global_manager = global_manager

        self.setObjectName("home-manager")
        self.setup_ui()
        self.applyStyleSheet()
        
        # 发射页面加载完成信号
        self.page_loaded.emit()
        
    def applyStyleSheet(self):
        """ 应用样式表 """
        StyleSheet.HOME_MANAGER.apply(self)
        
    def reloadStyleSheet(self):
        """ 重新加载样式表 """
        self.applyStyleSheet()

    def setup_ui(self):
        # 创建内部容器widget - 这是关键！
        self.view = QWidget(self)
        self.view.setObjectName('view')
        # 在容器上创建布局
        layout = QVBoxLayout(self.view)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        layout.setAlignment(Qt.AlignTop)
        
        # 设置滚动区域属性
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setWidget(self.view)
        self.setWidgetResizable(True)
        
        # 状态区域
        status_frame = QFrame()
        status_frame.setObjectName("statusFrame")
        status_layout = QVBoxLayout()
        
        # 状态标签
        self.status_label = StrongBodyLabel("系统状态: 未就绪")
        self.status_label.setObjectName("statusLabel")
        # self.status_label.setFont(QFont("Arial", 14))
        
        # 连接微信按钮
        self.connect_wechat_btn = PushButton("连接微信")
        self.connect_wechat_btn.setObjectName("connectWechatBtn")
        self.connect_wechat_btn.setFixedSize(100, 30)
        
        button_layout = QHBoxLayout()
        button_layout.addWidget(self.status_label)
        button_layout.addStretch()
        button_layout.addWidget(self.connect_wechat_btn)
        
        status_layout.addLayout(button_layout)
        status_frame.setLayout(status_layout)
        
        # 日志区域
        log_frame = QFrame()
        log_layout = QVBoxLayout()
        log_layout.setContentsMargins(0, 0, 0, 0)
        log_layout.setSpacing(5)
        
        # 日志标题和清除按钮
        log_header_layout = QHBoxLayout()
        log_label = QLabel("操作日志:")
        log_label.setObjectName("logLabel")
        # log_label.setFont(QFont("Arial", 12))
        
        self.clear_log_btn = QPushButton("清除日志")
        self.clear_log_btn.setObjectName("clearLogBtn")
        self.clear_log_btn.setFixedSize(80, 25)
        
        log_header_layout.addWidget(log_label)
        log_header_layout.addStretch()
        log_header_layout.addWidget(self.clear_log_btn)
        
        self.log_text = QTextEdit()
        self.log_text.setObjectName("logText")
        self.log_text.setReadOnly(True)
        self.log_text.setMinimumHeight(400)  # 增加最小高度
        
        log_layout.addLayout(log_header_layout)
        log_layout.addWidget(self.log_text)
        log_frame.setLayout(log_layout)
        
        layout.addWidget(status_frame)
        layout.addWidget(log_frame, 1)  # 设置拉伸因子，让日志区域占据更多空间
        
        self.setLayout(layout)
        
        # 连接清除日志按钮信号
        self.clear_log_btn.clicked.connect(self.clear_log)
        
        # 注册日志组件到全局日志器
        logger.set_text_edit(self.log_text)

        layout.addStretch()  # 添加弹性空间，让内容靠上
        
    def clear_log(self):
        """清除日志内容"""
        self.log_text.clear()
        
    def append_log(self, message, message_type="info"):
        """添加日志消息（保持向后兼容）"""
        append_log(message, message_type)
        
    def update_status(self, status_text, status_type=None):
        """更新状态标签，支持智能状态识别和多种状态类型
        
        Args:
            status_text: 状态文本
            status_type: 状态类型 ["normal", "ready", "error", "warning", "info"]
                      如果为None，则自动根据status_text判断
        """
        if status_type == 'ready':
            status_text = f'{status_text}    当前连接微信【{self.global_manager.get_current_nickname()}】' 
        self.status_label.setText(f"系统状态: {status_text}")
        
        # 如果没有指定状态类型，则智能判断
        if status_type is None:
            status_type = get_status_color(status_text)
        
        # 清除之前的状态属性（保持兼容性）
        for prop in ["ready", "status-type"]:
            self.status_label.setProperty(prop, None)
        
        # 设置新的状态类型属性（保持兼容性）
        self.status_label.setProperty("status-type", status_type)
        
        # 颜色映射 - 根据主题选择适当的颜色
        color_map = {
            "normal": "#b0b0b0" if isDarkTheme() else "#6c757d",
            "ready": "#28a745", 
            "error": "#dc3545",
            "warning": "#ffc107",
            "info": "#4fc3f7" if isDarkTheme() else "#17a2b8",
            "success": "#28a745"
        }
        color = color_map.get(status_type, "#6c757d")
        
        # 直接使用内联样式覆盖StrongBodyLabel的默认黑色样式
        self.status_label.setStyleSheet(f"color: {color}; font-weight: bold;")
        
        # 返回状态类型，方便外部使用
        return status_type
            
    def set_wechat_button_connected(self, connected, has_error=False):
        """设置微信连接按钮状态，支持错误状态显示
        
        Args:
            connected: 是否已连接
            has_error: 是否有错误（可选，用于错误状态显示）
        """
        # 获取按钮状态颜色
        button_status = get_button_status_color(connected, has_error)
        
        if connected:
            # 连接成功，显示绿色
            self.connect_wechat_btn.setProperty("connected", "true")
            # 可以根据状态设置不同的文本
            if has_error:
                self.connect_wechat_btn.setText("连接异常")
            else:
                # self.connect_wechat_btn.setText("微信已连接")
                pass  # 保持原有文本
        else:
            # 未连接或连接失败
            self.connect_wechat_btn.setText("连接微信")
            self.connect_wechat_btn.setProperty("connected", "false")
            
            # 如果有错误，可以设置错误状态属性（需要额外的样式支持）
            if has_error:
                self.connect_wechat_btn.setProperty("status-type", "error")
            else:
                self.connect_wechat_btn.setProperty("status-type", None)
        
        # 按钮背景颜色映射 - 基础状态和悬停状态颜色
        bg_color_map = {
            "normal": {"default": "#6c757d", "hover": "#7d8793", "pressed": "#5a6268"},
            "ready": {"default": "#28a745", "hover": "#34ce57", "pressed": "#218838"},
            "error": {"default": "#dc3545", "hover": "#e14a5a", "pressed": "#c82333"},
            "warning": {"default": "#ffc107", "hover": "#ffce3a", "pressed": "#e0a800"},
            "info": {"default": "#17a2b8", "hover": "#1fc1e0", "pressed": "#138496"}
        }
        
        # 根据连接状态和是否有错误确定颜色
        if has_error:
            colors = bg_color_map["error"]
        elif connected:
            colors = bg_color_map["ready"]
        else:
            colors = bg_color_map["normal"]
        
        # 直接使用内联样式设置按钮背景色，包含明显的悬停效果
        self.connect_wechat_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {colors['default']};
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
                padding: 8px 16px;
                width: 100px;
                height: 30px;
            }}
            QPushButton:hover {{
                background-color: {colors['hover']};
                border: 1px solid rgba(255, 255, 255, 0.3);
            }}
            QPushButton:pressed {{
                background-color: {colors['pressed']};
                border: 1px solid rgba(0, 0, 0, 0.2);
                padding: 9px 15px;  /* 创建按下时的位移效果 */
            }}
        """)
        
        # 返回按钮状态，方便外部使用
        return button_status
    
    def set_wechat_button_text(self, text):
        """设置微信连接按钮的文本"""
        self.connect_wechat_btn.setText(text)
    
    def set_wechat_button_callback(self, callback):
        """设置微信连接按钮的点击回调函数"""
        self.connect_wechat_btn.clicked.connect(callback)