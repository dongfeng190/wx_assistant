#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全局功能管理器
包含软件激活验证、微信连接管理、数据库初始化等核心功能
供所有模块共享使用
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime
from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QScrollArea, QWidget, QDialogButtonBox
from PySide6.QtCore import Qt, QObject, Signal
from PySide6.QtGui import QFont

from qfluentwidgets import PushButton

from tools.wechat_manager import WeChatManager
from tools.db_manager import SQLiteManager
from tools.fluent_message_box import FluentMessageBox, show_info, show_success, show_warning, show_error, show_confirm

class CustomMessageBox:
    """自定义消息提示框 - 基于qfluentwidgets的封装"""
    
    @staticmethod
    def show_formatted_info(parent, title, details, result=None, next_action=None):
        """显示格式化信息消息框"""
        content = CustomMessageBox._format_message(details, result, next_action)
        return show_info(parent, title, content)
    
    @staticmethod
    def show_formatted_warning(parent, title, issue, solutions=None):
        """显示格式化警告消息框"""
        content = CustomMessageBox._format_warning_message(issue, solutions)
        return show_warning(parent, title, content)
    
    @staticmethod
    def show_formatted_error(parent, title, error, solutions=None):
        """显示格式化错误消息框"""
        content = CustomMessageBox._format_error_message(error, solutions)
        return show_error(parent, title, content)
    
    @staticmethod
    def show_formatted_success(parent, title, details, result=None, next_action=None):
        """显示格式化成功消息框"""
        content = CustomMessageBox._format_message(details, result, next_action)
        return show_success(parent, title, content)
    
    @staticmethod
    def show_formatted_question(parent, title, question, consequences=None):
        """显示格式化确认消息框"""
        content = CustomMessageBox._format_question_message(question, consequences)
        return show_confirm(parent, title, content)
    
    @staticmethod
    def show_info(parent, title, text):
        """显示信息消息框"""
        return show_info(parent, title, text)
    
    @staticmethod
    def show_warning(parent, title, text):
        """显示警告消息框"""
        return show_warning(parent, title, text)
    
    @staticmethod
    def show_error(parent, title, text):
        """显示错误消息框"""
        return show_error(parent, title, text)
    
    @staticmethod
    def show_success(parent, title, text):
        """显示成功消息框"""
        return show_success(parent, title, text)
    
    @staticmethod
    def show_question(parent, title, text):
        """显示确认对话框"""
        return show_confirm(parent, title, text)
    
    @staticmethod
    def _format_message(details, result=None, next_action=None):
        """格式化消息内容"""
        content = details
        if result:
            content += f"\n结果: {result}"
        if next_action:
            content += f"\n下一步: {next_action}"
        return content
    
    @staticmethod
    def _format_warning_message(issue, solutions=None):
        """格式化警告消息"""
        content = f"问题: {issue}"
        if solution:
            if isinstance(solutions, list):
                content += "\n解决方案:"
                for i, solution in enumerate(solutions, 1):
                    content += f"\n{i}. {solution}"
            else:
                content += f"\n解决方案: {solutions}"
        return content
    
    @staticmethod
    def _format_error_message(error, solutions=None):
        """格式化错误消息"""
        content = f"错误: {error}"
        if solutions:
            if isinstance(solutions, list):
                content += "\n解决方案:"
                for i, solution in enumerate(solutions, 1):
                    content += f"\n{i}. {solution}"
            else:
                content += f"\n解决方案: {solutions}"
        return content
    
    @staticmethod
    def _format_question_message(question, consequences=None):
        """格式化确认消息"""
        content = question
        if consequences:
            content += f"\n注意: {consequences}"
        return content

class ActivationDialog(QDialog):
    """激活码输入对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("软件激活")
        self.setModal(True)
        self.setFixedSize(400, 160)  # 进一步减小高度以适应紧凑布局
        
        layout = QVBoxLayout()
        layout.setContentsMargins(25, 20, 25, 20)  # 减小边距
        
        # 标题 - 左对齐
        title_label = QLabel("请输入激活码以继续使用软件：")
        title_label.setAlignment(Qt.AlignmentFlag.AlignLeft)  # 改为左对齐
        title_label.setStyleSheet("font-size: 16px; font-weight: bold; padding: 0px; margin: 0px;")  # 减小字体大小并移除内边距
        title_label.setFixedHeight(20)  # 设置固定高度，紧贴文本
        
        # 激活码输入框
        self.license_edit = QLineEdit()
        self.license_edit.setPlaceholderText("请输入激活码")
        self.license_edit.setFixedHeight(40)  # 进一步减小高度
        self.license_edit.setStyleSheet("""
            QLineEdit {
                padding: 8px;  /* 减小内边距 */
                font-size: 14px;  /* 减小字体大小 */
                border: 1px solid #ccc;
                border-radius: 4px;  /* 稍微减小圆角 */
            }
            QLineEdit:focus {
                border-color: #007bff;
                outline: none;
            }
        """)
        
        # 按钮布局 - 右对齐
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.setSpacing(10)  # 按钮之间间距
        
        button_style = """
            PushButton {
                background-color: #34495e;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 6px 16px;  /* 减小内边距 */
                font-size: 13px;  /* 减小字体大小 */
                font-weight: bold;
                min-width: 80px;  /* 设置最小宽度 */
            }
            PushButton:hover {
                background-color: #3498db;
            }
            PushButton:pressed {
                background-color: #2980b9;
            }
        """
        
        cancel_btn = PushButton("取消")
        cancel_btn.setStyleSheet(button_style)
        cancel_btn.clicked.connect(self.reject)
        
        activate_btn = PushButton("激活")
        activate_btn.setStyleSheet(button_style)
        activate_btn.clicked.connect(self.accept)
        
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(activate_btn)
        
        # 精确控制间距
        layout.addWidget(title_label)
        
        # 添加10像素的间距（title_label与license_edit之间）
        layout.addSpacing(0)
        
        layout.addWidget(self.license_edit)
        
        # 添加30像素的间距（license_edit与按钮之间）
        layout.addSpacing(30)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def get_license_code(self):
        """获取激活码"""
        return self.license_edit.text().strip()

class GlobalManager(QObject):
    """全局功能管理器"""
    
    # 定义信号
    activation_status_changed = Signal(bool)
    wechat_status_changed = Signal(bool, str)
    database_status_changed = Signal(bool, str)
    
    def __init__(self):
        super().__init__()
        self._is_activated = False
        self.wechat_manager = WeChatManager()
        self.db_manager = None
        self.current_nickname = None
        self.wx_instance = None
        
    def is_activated(self):
        """返回当前激活状态"""
        return self._is_activated
        
    def check_activation(self, parent=None):
        # """检查软件是否已激活"""
        # print("[DEBUG] GlobalManager.check_activation() 被调用")
        try:
            # 使用wechat_manager的激活管理器
            # print("[DEBUG] 调用 wechat_manager.is_activated()...")
            is_activated = self.wechat_manager.is_activated()
            # print(f"[DEBUG] wechat_manager.is_activated() 返回: {is_activated}")
            
            if is_activated:
                self._is_activated = True
                self.activation_status_changed.emit(True)
                # print("[DEBUG] 软件已激活，返回True")
                return True
            
            # print("[DEBUG] 软件未激活，显示激活对话框")
            # 使用FluentInputDialog替换原有的ActivationDialog
            while True:
                from tools.fluent_message_box import show_input
                result, license_code = show_input(parent, "软件激活", "请输入激活码以继续使用软件：", placeholder="请输入激活码")
                
                if result:  # 用户点击了确定
                    if license_code.strip():
                        result = self.wechat_manager.activate(license_code.strip())
                        if result['success']:
                            self._is_activated = True
                            self.activation_status_changed.emit(True)
                            return True
                        else:
                            CustomMessageBox.show_formatted_error(parent, "激活失败", result['message'], 
                                solutions=["检查激活码是否正确输入", "联系客服获取有效激活码", "确保网络连接正常"])
                    else:
                        CustomMessageBox.show_formatted_warning(parent, "激活码无效", 
                            "激活码为空或格式不正确",
                            solution="请输入有效的激活码后重试")
                else:  # 用户点击了取消
                    self._is_activated = False
                    self.activation_status_changed.emit(False)
                    return False
                    
        except Exception as e:
            # print(f"[DEBUG] check_activation 发生异常: {e}")
            import traceback
            # print(f"[DEBUG] 异常堆栈:\n{traceback.format_exc()}")
            # 如果激活检查失败，允许用户选择是否继续
            reply = CustomMessageBox.show_formatted_question(parent, "软件激活异常", 
                "软件激活检查过程中发生异常",
                consequences="可能导致部分功能无法正常使用")
            return reply == 1
    
    def init_wechat_connection(self, parent=None):
        """初始化微信连接"""
        try:
            self.wx_instance = self.wechat_manager.init_wechat()
            
            if self.wx_instance is None:
                self.wechat_status_changed.emit(False, "微信初始化失败")
                return False
            
            # 获取微信昵称
            nickname = self.wechat_manager.get_nickname()
            if not nickname:
                nickname = "default"
            
            self.current_nickname = nickname
            self.wechat_status_changed.emit(True, nickname)
            return True
            
        except Exception as e:
            self.wechat_status_changed.emit(False, str(e))
            return False
    
    def init_database(self, nickname=None):
        """初始化数据库连接"""
        try:
            if nickname is None:
                nickname = self.current_nickname
            
            if nickname is None:
                return False
            
            # 根据微信昵称创建数据库
            db_path = f'db/{nickname}.db'
            
            # 确保目录存在
            os.makedirs('db', exist_ok=True)
            
            # 连接数据库
            self.db_manager = SQLiteManager(db_path)
            
            # 创建联系人表 friend_circle: 1-可互动 2-不互动 private_message: 1-发私信 2-不发私信 status: 1-正常 2-删除
            self.db_manager.create_table("t_contacts", """
                id               INTEGER PRIMARY KEY AUTOINCREMENT,
                wechat_no        TEXT,
                nickname         TEXT,
                phone            TEXT,
                wechat_tag       TEXT,
                area             TEXT,
                remark           TEXT,
                common_group     TEXT,
                signature        TEXT,
                source           TEXT,
                contact_groups   TEXT,
                birthday         TEXT,
                friend_circle    INTEGER DEFAULT 1,
                private_message  INTEGER DEFAULT 1,
                calling          TEXT,
                send_status      INTEGER DEFAULT 1,
                send_time        TEXT,
                interaction_time TEXT,
                create_time      TEXT,
                update_time      TEXT,
                delete_time      TEXT,
                status           INTEGER DEFAULT 1
            """)

            # 创建朋友圈互动日志表
            self.db_manager.create_table("t_moments_log", """
                id                  INTEGER PRIMARY KEY AUTOINCREMENT,
                sender              TEXT,
                content             TEXT,
                like_status         INTEGER,
                comment             TEXT,
                interactive_time    TEXT,
                create_time         TEXT
            """)

            # 创建1v1私信任务表 task_type: 1-联系人 2-微信标签 3-分组 status: 1-未开始 2-进行中 3-已完成
            self.db_manager.create_table("t_private_msg_task", """
                id                  INTEGER PRIMARY KEY AUTOINCREMENT,
                task_type           INTEGER DEFAULT 1,
                wx_label,           TEXT,
                contact_groups      TEXT,
                msgs_id             INTEGER,
                all_count           INTEGER DEFAULT 0,
                sent_count          INTEGER DEFAULT 0,
                status              INTEGER DEFAULT 1,
                start_time          TEXT,
                finish_time         TEXT,
                create_time         TEXT
            """)
            
            # 创建1v1私信任务联系人明细表
            self.db_manager.create_table("t_private_msg_task_detail", """
                id                  INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id             INTEGER,
                contact_id          INTEGER,
                send_status         INTEGER,
                create_time         TEXT
            """)

            self.database_status_changed.emit(True, nickname)
            return True
            
        except Exception as e:
            self.database_status_changed.emit(False, str(e))
            return False
    
    def get_database(self):
        """获取数据库管理器"""
        return self.db_manager
    
    def get_wechat_manager(self):
        """获取微信管理器"""
        return self.wechat_manager
    
    def get_wechat_instance(self):
        """获取微信实例"""
        return self.wx_instance
    
    def get_current_nickname(self):
        """获取当前微信昵称"""
        return self.current_nickname
    
    def is_wechat_connected(self):
        """检查微信是否已连接"""
        return self.wx_instance is not None
    
    def close_database(self):
        """关闭数据库连接"""
        if self.db_manager:
            self.db_manager.close()
            self.db_manager = None
    
    def get_ai_config(self):
        """获取AI配置"""
        try:
            config_file = Path("config") / "ai_config.json"
            if config_file.exists():
                with open(config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"读取AI配置失败: {e}")
        return None