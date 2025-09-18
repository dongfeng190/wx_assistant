import os
import json
from pathlib import Path
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QWidget, QGroupBox, QDialog, QTextEdit)
from PySide6.QtCore import Qt, Signal, QThread, QTimer
from PySide6.QtCore import QThread, Signal
from qfluentwidgets import (ScrollArea, LineEdit, PrimaryPushButton, PushButton, TextEdit, ComboBox, 
                           BodyLabel, FluentIcon as FIF, StrongBodyLabel, Flyout, FlyoutView, 
                           InfoBarIcon, FlyoutAnimationType, InfoBar, InfoBarPosition)

from tools.style_sheet import StyleSheet
from tools.logger import append_log
from tools.fluent_message_box import FluentDialog
from tools.info_bar_utils import create_desktop_top_right_info_bar

# 添加路径支持
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class MomentsBusinessLogic:
    """朋友圈业务逻辑集成类"""
    
    def __init__(self, global_manager, moments_manager):
        """初始化业务逻辑"""
        self.global_manager = global_manager
        self.moments_manager = moments_manager
        self.assistant = None  # MomentsAssistant实例
        self.wx_instance = None  # 微信实例
        self.is_running = False
        self.current_progress = 0
        self.total_count = 0
        self.worker = None  # 工作线程
        self.progress_dialog = None  # 进度对话框
        
    def get_assistant(self):
        """获取GPT实例（延迟加载）"""
        if self.assistant is None:
            try:
                # 使用内部GPT类替代外部MomentsAssistant
                from llm.moments_llm import GPT
                
                # 使用ConfigManager获取配置
                from tools.config_manager import ConfigManager
                config = ConfigManager.get_ai_config()
                
                if not config or not config.get('api_key'):
                    self.moments_manager.log_message.emit("❌ API密钥未配置，请先设置AI配置", "error")
                    return None
                
                # 创建GPT实例
                self.assistant = GPT(config=config)
                
                self.moments_manager.log_message.emit("✅ AI助手初始化成功", "success")
                return self.assistant
                
            except Exception as e:
                self.moments_manager.log_message.emit(f"❌ 初始化AI助手失败：{str(e)}", "error")
                return None
        return self.assistant
    
    def get_wechat_instance(self):
        """获取微信实例"""
        if self.wx_instance is None:
            self.wx_instance = self.global_manager.get_wechat_instance()
        return self.wx_instance
    
    def start_interaction(self, count, strategy):
        """开始朋友圈互动 - 带进度显示"""
        try:
            # 获取AI配置
            assistant = self.get_assistant()
            if not assistant:
                self.moments_manager.show_error_flyout("AI助手初始化失败", self.moments_manager.api_key_edit)
                return False
            
            # 获取微信实例
            wx = self.get_wechat_instance()
            if not wx:
                self.moments_manager.show_error_flyout("微信未连接", self.moments_manager.link_wechat_btn)
                return False
            
            # 验证AI配置
            if not assistant.api_key:
                self.moments_manager.show_error_flyout("API密钥未配置", self.moments_manager.api_key_edit if hasattr(self.moments_manager, 'api_key_edit') else None)
                return False
            
            # 获取联系人数据库
            # nickname = wx.nickname if hasattr(wx, 'nickname') else 'Unknown'
            
            self.moments_manager.log_message.emit(f"🚀 开始朋友圈互动，数量：{count}，策略：{strategy}", "info")
            
            # 创建工作线程（移除associate_file参数）
            self.worker = MomentsWorker(assistant, wx, count, strategy, self.moments_manager)
            # self.worker.progress_updated.connect(self.on_progress_updated)
            self.worker.moment_processed.connect(self.on_moment_processed)
            self.worker.finished.connect(self.on_finished)
            self.worker.error_occurred.connect(self.on_error_occurred)
            self.worker.log_message.connect(self.moments_manager.on_log_message)  # 连接日志信号
            
            # 连接UI相关信号
            if hasattr(self.moments_manager, 'on_interaction_finished'):
                self.worker.finished.connect(self.moments_manager.on_interaction_finished)
            if hasattr(self.moments_manager, 'on_interaction_error'):
                self.worker.error_occurred.connect(self.moments_manager.on_interaction_error)
            
            self.is_running = True
            self.total_count = count
            self.current_progress = 0
            self.worker.start()
            
            return True
            
        except Exception as e:
            self.moments_manager.log_message.emit(f"❌ 启动互动失败：{str(e)}", "error")
            self.is_running = False
            return False
    
    def stop_interaction(self):
        """停止朋友圈互动"""
        try:
            if self.worker and self.worker.isRunning():
                self.worker.stop()
                self.is_running = False
                self.moments_manager.log_message.emit("⏹️ 正在停止互动，请稍后……", "warning")

                # 关闭朋友圈连接
                if self.wx_instance and hasattr(self.wx_instance, 'Moments'):
                    try:
                        pyq = self.wx_instance.Moments()
                        if pyq:
                            pyq.close()
                    except Exception as e:
                        self.moments_manager.log_message.emit(f"⚠️ 关闭朋友圈连接时出错：{str(e)}", "warning")
            else:
                self.moments_manager.log_message.emit("⚠️ 没有正在运行的互动任务", "warning")
        except Exception as e:
            self.moments_manager.log_message.emit(f"❌ 停止互动时出错：{str(e)}", "error")
    
    def on_progress_updated(self, current, total):
        """进度更新"""
        self.current_progress = current
        progress_percent = int((current / total) * 100) if total > 0 else 0
        self.moments_manager.log_message.emit(f"📊 进度：{current}/{total} ({progress_percent}%)", "info")
    
    def on_moment_processed(self, sender, content, result, deal_count):
        """单条朋友圈处理完成"""
        if result == "success":
            self.moments_manager.log_message.emit(f"🎉 {sender}发布的这条朋友圈 - 互动成功（第 {deal_count} 条）", "success")
        elif result == "skipped":
            self.moments_manager.log_message.emit(f"⏭️ {sender}发布的这条朋友圈  - 跳过", "info")
        else:
            self.moments_manager.log_message.emit(f"❌ {sender}发布的这条朋友圈 - 互动失败", "error")

        self.moments_manager.log_message.emit(f"{'-' * 60}", "success")
        
    def on_finished(self, show_count, deal_count):
        """处理完成"""
        self.is_running = False
        
        # self.moments_manager.log_message.emit(f"🎉 处理完成！浏览 {show_count} 条，互动 {deal_count} 条", "success")
        # 显示成功提示
        self.moments_manager.createDeskTopRightInfoBar(
            title="完成", 
            content=f"🎉 朋友圈互动完成！处理了 {deal_count} 条", 
            infoType=4, 
            parent=self.moments_manager
        )
    
    def on_error_occurred(self, error_msg):
        """错误处理"""
        self.is_running = False
        
        # self.moments_manager.log_message.emit(f"❌ 错误：{error_msg}", "error")


class MomentsWorker(QThread):
    """朋友圈处理工作线程 - 优化版，带进度显示"""
    
    progress_updated = Signal(int, int)  # 当前进度，总数
    moment_processed = Signal(str, str, str, int)  # 发送者，内容，结果，处理计数
    finished = Signal(int, int)  # 浏览总数，处理成功数
    error_occurred = Signal(str)  # 错误信息
    log_message = Signal(str, str)  # 消息内容，级别
    
    def __init__(self, assistant, wx_instance, max_count, strategy, moments_manager):
        super().__init__()
        self.assistant = assistant
        self.wx_instance = wx_instance
        self.max_count = max_count
        self.strategy = strategy
        self.moments_manager = moments_manager
        self.is_running = True
        self.show_count = 0
        self.deal_count = 0
        self._is_running = True  # 内部运行状态标记
        
    def run(self):
        """工作线程主循环 - 优化版，带更好的进度显示"""
        try:
            self.log_message.emit("🔄 开始获取朋友圈...", "info")
            
            # 初始化朋友圈
            pyq = self.wx_instance.Moments()
            if not pyq:
                self.error_occurred.emit("初始化朋友圈失败")
                self.finished.emit(0, 0)
                return
            
            # 刷新朋友圈
            pyq.Refresh()
            
            # 获取数据库处理器（线程安全版本）
            db_handler = None
            try:
                # 在工作线程中创建独立的数据库连接，避免线程安全问题
                nickname = self.wx_instance.nickname if hasattr(self.wx_instance, 'nickname') else 'Unknown'
                if nickname:
                    import os
                    from tools.db_manager import SQLiteManager
                    db_path = f'db/{nickname}.db'
                    # 确保目录存在
                    os.makedirs('db', exist_ok=True)
                    # 在工作线程中创建独立的数据库连接
                    db_handler = SQLiteManager(db_path)
                    self.log_message.emit("✅ 工作线程数据库连接已建立", "info")
                else:
                    # 尝试通过global_manager获取（不推荐，可能线程不安全）
                    db_manager = self.moments_manager.global_manager.get_database()
                    db_handler = db_manager
                    self.log_message.emit("⚠️ 使用全局数据库连接，可能存在线程安全问题", "warning")
            except Exception as e:
                self.log_message.emit(f"⚠️ 数据库处理器初始化失败：{str(e)}", "warning")
                db_handler = None
            
            # 获取策略配置
            moments_one_comment_per_day = "true" if "每天同一人只评论一条" in self.strategy else "false"
            nickname = self.wx_instance.nickname if hasattr(self.wx_instance, 'nickname') else 'Unknown'
            
            # 处理朋友圈
            current_page = 1
            total_processed = 0
            
            while self._is_running and self.deal_count < self.max_count:
                self.log_message.emit(f"📄 获取第{current_page}页朋友圈...", "info")
                
                # 获取当前页面朋友圈
                moments = pyq.GetMoments(next_page=(current_page > 1), speed1=1, speed2=1) if current_page > 1 else pyq.GetMoments()
                
                if not moments:
                    self.log_message.emit("⚠️ 没有更多朋友圈", "warning")
                    break
                
                # 处理当前页面的朋友圈
                page_moments_count = len(moments)
                for index, moment in enumerate(moments):
                    if not self._is_running or self.deal_count >= self.max_count:
                        break
                    
                    self.show_count += 1
                    total_processed += 1
                    
                    # 处理单条朋友圈
                    result = self._process_single_moment(moment, self.show_count, nickname, db_handler, moments_one_comment_per_day)
                    
                    # 发送进度更新 - 使用确定进度
                    self.progress_updated.emit(total_processed, self.max_count)
                    self.moment_processed.emit(moment.sender, moment.content or "", result, self.deal_count)
                    
                    # 小延迟避免过快
                    self.msleep(100)
                
                current_page += 1
                
                # 页面间延迟
                self.msleep(500)
            
            # 关闭朋友圈
            pyq.close()
            
            # 发送完成信号
            self.finished.emit(self.show_count, self.deal_count)
            
        except Exception as e:
            self.error_occurred.emit(f"处理异常：{str(e)}")
            self.finished.emit(self.show_count, self.deal_count)
    
    def _process_single_moment(self, moment, show_index, nickname, db_handler, moments_one_comment_per_day):
        """处理单条朋友圈 - 优化版，带更好的进度显示"""
        try:
            moments_sender = moment.sender
            moment_content = moment.content or ""
            
            self.log_message.emit(f"🔄 开始浏览第 {show_index} 条朋友圈", "info")
            self.log_message.emit(f"发布人: {moments_sender}", "info")
            self.log_message.emit(f"内容: {moment.content}", "info")
            self.log_message.emit(f"发布时间: {moment.time}", "info")
            self.log_message.emit(f"图片数: {moment.img_count}", "info")
            self.log_message.emit(f"评论人: {moment.comments}", "info")
            self.log_message.emit(f"点赞人: {moment.likes}", "info")
            
            # 检查是否需要跳过
            if not moment_content:
                self.log_message.emit("❌ 本条朋友圈文案为空，不需要点赞/评论", "info")
                return "skipped"
            
            # 检查互动标志（使用数据库查询）
            try:
                if db_handler:
                    # 查询联系人设置
                    contacts = db_handler.select("t_contacts", where="nickname=? or remark=?", params=(moments_sender,moments_sender,))
                    if contacts and len(contacts) > 0:
                        contact = contacts[0]
                        friend_circle = contact.get('friend_circle', 1)
                        if friend_circle == 2:  # 2表示不互动
                            self.log_message.emit(f"⏭️ {moments_sender}的朋友圈已设置为不互动", "info")
                            return "skipped"
            except Exception as e:
                self.log_message.emit(f"⚠️ 检查互动标志失败：{str(e)}", "warning")
            
            # 检查每日一次策略（使用数据库版本）
            if moments_one_comment_per_day == "true":
                try:
                    if db_handler:
                        # 查询最近互动记录
                        from datetime import datetime, timedelta
                        today = datetime.today().strftime('%Y-%m-%d')
                        
                        # 查询今天的互动记录
                        moments_logs = db_handler.select(
                            "t_moments_log", 
                            where="sender = ? AND DATE(interactive_time) = ?", 
                            params=(moments_sender, today),
                            order_by="interactive_time DESC",
                            limit=1
                        )
                        
                        if moments_logs and len(moments_logs) > 0:
                            self.log_message.emit(f"⏭️ {moments_sender}的朋友圈今日已互动过", "info")
                            return "skipped"
                except Exception as e:
                    self.log_message.emit(f"⚠️ 检查互动时间失败：{str(e)}", "warning")
            
            # 检查是否已互动
            if (any(nickname in comment for comment in moment.comments) or 
                (nickname in moment.likes)):
                self.log_message.emit("⏭️ 本条朋友圈已点过赞或已评论过", "info")
                return "skipped"
            
            # AI分析
            self.log_message.emit("🤖 AI分析中...", "info")
            try:
                reply = self.assistant.chat(moment_content)
            except Exception as e:
                self.log_message.emit(f"❌ AI分析失败：{str(e)}", "error")
                return "failed"
            
            # 尝试解析JSON回复
            try:
                import json
                reply_data = json.loads(reply)
            except json.JSONDecodeError:
                # 如果直接解析失败，尝试提取JSON部分
                try:
                    # 查找JSON格式的内容
                    import re
                    json_match = re.search(r'\{[^}]*\}', reply)
                    if json_match:
                        reply_data = json.loads(json_match.group())
                    else:
                        reply_data = {'like': False, 'comment': '', 'reason': '无法解析JSON格式'}
                except:
                    reply_data = {'like': False, 'comment': '', 'reason': 'JSON解析失败'}
            
            # 执行互动
            like_value = bool(reply_data.get("like", False))
            comment_value = str(reply_data.get("comment", "")) if reply_data.get("comment") else ""
            reason_value = str(reply_data.get("reason", "")) if reply_data.get("reason") else ""
            interaction_status = False
            
            if like_value:
                moment.Like()
                interaction_status = True
                self.log_message.emit("👍 已点赞", "success")
            else:
                self.log_message.emit("🚫 不点赞", "info")
            
            if comment_value.strip():
                moment.Comment(comment_value)
                interaction_status = True
                self.log_message.emit(f"👍 已评论：{comment_value}", "success")
            else:
                self.log_message.emit("🚫 不评论", "info")
            
            # 更新互动时间和记录（使用数据库）
            if interaction_status:
                self.log_message.emit(f"📘 互动原因：{reason_value}", "info")
                from datetime import datetime
                current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                try:
                    if db_handler:
                        # 记录互动日志
                        log_data = {
                            'sender': moments_sender,
                            'content': moment_content[:200],  # 限制内容长度
                            'like_status': 1 if like_value else 0,
                            'comment': comment_value[:100],  # 限制评论长度
                            'interactive_time': current_time,
                            'create_time': current_time
                        }
                        db_handler.insert("t_moments_log", log_data)
                        
                        self.deal_count += 1
                        return "success"
                except Exception as e:
                    self.log_message.emit(f"⚠️ 记录互动日志失败：{str(e)}", "warning")
                    # 即使没有成功记录日志，也返回成功，因为实际互动已完成
                    self.deal_count += 1
                    return "success"
            else:
                self.log_message.emit(f"📘 不互动原因：{reason_value}", "warning")
                return "skipped"
                
        except Exception as e:
            # self.log_message.emit(f"❌ 处理失败：{str(e)}", "error")
            self.log_message.emit(f"🛑 互动已停止", "warning")
            return "failed"
    
    def stop(self):
        """停止工作 - 优化版"""
        self._is_running = False
        self.is_running = False


# class momentsManager(ScrollArea):
#     """ 朋友圈管理页面 """
#     log_message = Signal(str, str)  # 消息内容，级别

class momentsManager(ScrollArea):
    """ 朋友圈管理页面 """
    log_message = Signal(str, str)  # 消息内容，级别

    def __init__(self, parent=None, global_manager=None):
        super().__init__(parent)
        
        # 保存全局管理器引用
        self.global_manager = global_manager
        
        # 日志处理相关 - 解决初始化时序问题
        self._log_buffer = []  # 日志缓冲区（UI创建前的日志）
        self._log_text_ready = False  # UI日志组件是否就绪

        self.setObjectName("moments-manager")
        self.setup_ui()
        self.applyStyleSheet()
        
        # 连接日志信号到临时处理方法（解决UI未创建时的日志处理问题）
        self.log_message.connect(self._on_log_message_buffered)
        
        # 连接微信状态变化信号 - 新增
        if self.global_manager:
            self.global_manager.wechat_status_changed.connect(self.on_wechat_status_changed)
            # 初始化按钮状态
            self.update_wechat_button_status()

    def setup_ui(self):
        """ 初始化朋友圈互动UI """
        # 创建内部容器widget - 这是关键！
        self.view = QWidget(self)
        self.view.setObjectName('view')
        
        # 创建主布局
        main_layout = QVBoxLayout(self.view)
        main_layout.setContentsMargins(20, 20, 20, 20) # 统一边距
        main_layout.setSpacing(15)
        main_layout.setAlignment(Qt.AlignTop)
        
        # 创建工具栏
        self.create_toolbar(main_layout)
        
        # 创建日志面板
        self.create_log_panel(main_layout)
        
        # 设置滚动区域属性
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setWidget(self.view)
        self.setWidgetResizable(True)

        # 延迟执行状态检查，确保UI完全加载
        QTimer.singleShot(500, self.perform_initial_check)
        
    def create_toolbar(self, main_layout):
        """创建顶部工具栏 - 参考contact_manager.py风格"""
        toolbar = QHBoxLayout()
        toolbar.setSpacing(15)  # 设置组件间距
        
        # 互动数标签和输入框
        interact_count_label = BodyLabel("互动数")
        toolbar.addWidget(interact_count_label)
        
        self.interact_count_edit = LineEdit()
        self.interact_count_edit.setClearButtonEnabled(True)
        self.interact_count_edit.setPlaceholderText("请输入朋友圈互动数")
        self.interact_count_edit.setFixedWidth(200)
        self.interact_count_edit.setEnabled(False)  # 初始状态为禁用
        toolbar.addWidget(self.interact_count_edit)
        
        # 互动策略
        strategy_label = BodyLabel("互动策略")
        toolbar.addWidget(strategy_label)
        
        self.strategy_combo = ComboBox()
        self.strategy_combo.addItems(["每天同一人只评论一条", "每天同一人可评论多条"])
        self.strategy_combo.setFixedWidth(200)
        self.strategy_combo.setEnabled(False)  # 初始状态为禁用
        toolbar.addWidget(self.strategy_combo)
        
        # 开始评论按钮
        self.start_btn = PrimaryPushButton("开始评论")
        self.start_btn.clicked.connect(self.start_interaction)
        self.start_btn.setEnabled(False)  # 初始状态为禁用，等待状态检查完成
        toolbar.addWidget(self.start_btn)

        self.stop_btn = PushButton("停止评论")
        self.stop_btn.clicked.connect(self.stop_interaction)
        self.stop_btn.setEnabled(False)  # 初始状态为禁用，等待状态检查完成
        toolbar.addWidget(self.stop_btn)
        
        toolbar.addStretch()  # 添加弹性空间
        
        # AI设置按钮 - 放到最右侧
        self.ai_config_btn = PushButton(FIF.SETTING, "AI设置")
        self.ai_config_btn.clicked.connect(self.show_ai_config_dialog)
        toolbar.addWidget(self.ai_config_btn)
        
        # 微信连接按钮 - 状态联动版本
        self.link_wechat_btn = PushButton(FIF.UPDATE, "微信未连接")
        self.link_wechat_btn.clicked.connect(self.connect_wechat)
        toolbar.addWidget(self.link_wechat_btn)
        
        main_layout.addLayout(toolbar)
    
    def create_log_panel(self, main_layout):
        """创建日志面板 - 参考contact_manager.py样式"""
        # 创建日志分组框
        log_group = QGroupBox("互动日志")
        log_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #cccccc;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
        """)
        
        log_layout = QVBoxLayout()
        log_layout.setContentsMargins(15, 15, 15, 15)  # 设置内边距
        log_layout.setSpacing(10)  # 设置组件间距
        
        # 创建日志工具栏
        log_toolbar = QHBoxLayout()
        log_toolbar.setSpacing(10)
        clear_log_btn = PushButton("清空日志")
        clear_log_btn.clicked.connect(self.clear_log)
        log_toolbar.addWidget(clear_log_btn)
        log_toolbar.addStretch()
        
        # 创建日志文本区域
        self.log_text = QTextEdit()
        self.log_text.setObjectName("logText")
        self.log_text.setReadOnly(True)
        
        log_layout.addLayout(log_toolbar)
        log_layout.addWidget(self.log_text)
        log_group.setLayout(log_layout)
        
        main_layout.addWidget(log_group)
        
        # 标记UI日志组件就绪，并刷新缓冲的日志
        self._log_text_ready = True
        self._flush_log_buffer()
    
    def _on_log_message_buffered(self, message, level):
        """临时日志处理方法 - 解决UI创建前的日志处理问题"""
        if self._log_text_ready:
            # UI已就绪，直接处理到本地面板
            self.on_log_message(message, level)
        else:
            # UI未就绪，先记录到全局日志并缓存
            append_log(message, level.lower())
            self._log_buffer.append((message, level))
    
    def on_log_message(self, message, level):  # 添加这个方法供worker调用
        """处理日志消息 - 同时更新全局日志和本地日志面板"""
        # 记录到全局日志系统
        append_log(message, level.lower())
        
        # 同时显示在页面本地的日志面板中
        try:
            # 根据级别设置不同的颜色
            color_map = {
                "info": "#17a2b8",       # 蓝色
                "success": "#28a745",    # 绿色
                "warning": "#ffc107",    # 黄色
                "error": "#dc3545",      # 红色
                "debug": "#6c757d"       # 灰色
            }
            color = color_map.get(level.lower(), "#ffffff")
            
            # 格式化时间戳
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # 添加到本地日志文本区域
            if hasattr(self, 'log_text') and self.log_text:
                self.log_text.append(f'<span style="color: {color};">[{timestamp}] {message}</span>')
                
                # 自动滚动到最新日志
                scrollbar = self.log_text.verticalScrollBar()
                if scrollbar:
                    scrollbar.setValue(scrollbar.maximum())
                    
        except Exception as e:
            # 如果本地日志显示失败，至少保证全局日志正常记录
            print(f"日志显示异常: {e}")
    
    def _flush_log_buffer(self):
        """刷新日志缓冲区 - 将UI创建前缓存的日志显示到本地面板"""
        if not self._log_buffer:
            return
            
        try:
            print(f"正在刷新 {len(self._log_buffer)} 条缓冲日志到本地面板...")
            for message, level in self._log_buffer:
                # 使用正式的日志处理方法显示到本地面板
                self.on_log_message(message, level)
            
            # 清空缓冲区
            self._log_buffer.clear()
            print("日志缓冲区刷新完成")
            
        except Exception as e:
            print(f"刷新日志缓冲区失败: {e}")
    
    def clear_log(self):
        """清空日志"""
        if hasattr(self, 'log_text') and self.log_text:
            self.log_text.clear()
    
    def start_interaction(self):
        """开始朋友圈互动"""
        try:
            interact_count = self.interact_count_edit.text().strip()
            strategy = self.strategy_combo.currentText()
            self.stop_btn.setEnabled(False)

            if not interact_count or not interact_count.isdigit():
                ErrorFlyoutView = FlyoutView(
                    icon=InfoBarIcon.ERROR,
                    title='错误提醒',
                    content="请输入有效的互动数量",
                    isClosable=False
                )
                Flyout.make(ErrorFlyoutView, self.interact_count_edit, self, aniType=FlyoutAnimationType.SLIDE_RIGHT)
                return

            count = int(interact_count)
            if count <= 0:
                ErrorFlyoutView = FlyoutView(
                    icon=InfoBarIcon.ERROR,
                    title='错误提醒',
                    content="互动数量必须大于0",
                    isClosable=False
                )
                Flyout.make(ErrorFlyoutView, self.interact_count_edit, self, aniType=FlyoutAnimationType.SLIDE_RIGHT)
                return

            # 初始化业务逻辑处理器（如果尚未初始化）
            if not hasattr(self, 'business_logic'):
                self.business_logic = MomentsBusinessLogic(self.global_manager, self)

            # 开始互动
            if self.business_logic.start_interaction(count, strategy):
                # 更新UI状态 - 仅禁用开始按钮和输入控件
                self.start_btn.setEnabled(False)
                self.interact_count_edit.setEnabled(False)  # 禁用输入框
                self.strategy_combo.setEnabled(False)  # 禁用策略选择
                self.stop_btn.setEnabled(True)  # 启用停止按钮
                # 日志已在业务逻辑中输出
            else:
                self.log_message.emit("❌ 互动启动失败，请检查配置", "error")

        except Exception as e:
            self.log_message.emit(f"❌ 互动启动失败：{str(e)}", "error")

    def stop_interaction(self):
        """停止朋友圈互动"""
        try:
            # 检查业务逻辑处理器是否已初始化
            if hasattr(self, 'business_logic') and self.business_logic:
                self.business_logic.stop_interaction()
                # UI状态将在on_interaction_finished或on_interaction_error中恢复
            else:
                self.log_message.emit("⚠️ 没有正在进行的互动任务", "warning")
        except Exception as e:
            self.log_message.emit(f"❌ 停止互动失败：{str(e)}", "error")
    
    
    def on_interaction_finished(self, show_count, deal_count):
        """互动完成处理"""
        # 恢复UI状态 - 移除停止按钮相关逻辑
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.interact_count_edit.setEnabled(True)  # 恢复输入框
        self.strategy_combo.setEnabled(True)  # 恢复策略选择
        self.log_message.emit(f"🎉 本次朋友圈互动完成！浏览 {show_count} 条，互动 {deal_count} 条", "success")
    
    def on_interaction_error(self, error_msg):
        """互动错误处理"""
        # 恢复UI状态 - 移除停止按钮相关逻辑
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.interact_count_edit.setEnabled(True)  # 恢复输入框
        self.strategy_combo.setEnabled(True)  # 恢复策略选择
        # self.log_message.emit(f"❌ 互动错误：{error_msg}", "error")
    
    def createDeskTopRightInfoBar(self, title: str, content: str, infoType: int, parent=None):
        """创建桌面右下角信息提示条 - 已重构为工具函数"""
        create_desktop_top_right_info_bar(title, content, infoType, parent)

    def show_ai_config_dialog(self):
        """显示AI配置弹窗 - 优化版，严格控制15px间距"""
        dialog = QDialog(self)
        dialog.setWindowTitle("AI配置设置")
        dialog.setFixedSize(800, 600)
        
        # 创建主布局
        layout = QVBoxLayout(dialog)
        layout.setSpacing(15)  # 保持15px
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 放弃QFormLayout，使用QVBoxLayout精确控制间距
        main_form_layout = QVBoxLayout()
        main_form_layout.setSpacing(15)  # 每行之间严格15px
        
        # API密钥行 - 精确控制
        api_key_row = QHBoxLayout()
        api_key_row.setSpacing(15)  # 标签和输入框之间5px
        self.api_key_label = StrongBodyLabel("API密钥")
        self.api_key_label.setFixedWidth(100)  # 固定标签宽度
        self.api_key_label.setFixedHeight(35)  # 降低标签高度
        self.api_key_label.setAlignment(Qt.AlignVCenter | Qt.AlignRight)
        self.api_key_edit = LineEdit()
        self.api_key_edit.setPlaceholderText("请输入API密钥")
        self.api_key_edit.setFixedHeight(35)  # 降低输入框高度
        api_key_row.addWidget(self.api_key_label)
        api_key_row.addWidget(self.api_key_edit)
        main_form_layout.addLayout(api_key_row)
        
        # Base URL行 - 精确控制
        base_url_row = QHBoxLayout()
        base_url_row.setSpacing(15)
        self.base_url_label = StrongBodyLabel("Base URL")
        self.base_url_label.setFixedWidth(100)
        self.base_url_label.setFixedHeight(35)
        self.base_url_label.setAlignment(Qt.AlignVCenter | Qt.AlignRight)
        self.base_url_edit = LineEdit()
        self.base_url_edit.setPlaceholderText("https://api.deepseek.com/v1")
        self.base_url_edit.setText("https://api.deepseek.com/v1")
        self.base_url_edit.setFixedHeight(35)
        base_url_row.addWidget(self.base_url_label)
        base_url_row.addWidget(self.base_url_edit)
        main_form_layout.addLayout(base_url_row)
        
        # 模型行 - 精确控制
        model_row = QHBoxLayout()
        model_row.setSpacing(15)
        self.model_label = StrongBodyLabel("模型")
        self.model_label.setFixedWidth(100)
        self.model_label.setFixedHeight(35)
        self.model_label.setAlignment(Qt.AlignVCenter | Qt.AlignRight)
        self.model_edit = LineEdit()
        self.model_edit.setPlaceholderText("deepseek-chat")
        self.model_edit.setText("deepseek-chat")
        self.model_edit.setFixedHeight(35)
        model_row.addWidget(self.model_label)
        model_row.addWidget(self.model_edit)
        main_form_layout.addLayout(model_row)
        
        # 系统提示词行 - 差异化对齐
        prompt_row = QHBoxLayout()
        prompt_row.setSpacing(15)
        self.moments_system_prompt_label = StrongBodyLabel("系统提示词")
        self.moments_system_prompt_label.setFixedWidth(100)
        # 不设置固定高度，使用最小高度
        self.moments_system_prompt_label.setMinimumHeight(35)
        self.moments_system_prompt_label.setAlignment(Qt.AlignTop | Qt.AlignRight)
        self.moments_system_prompt_edit = TextEdit()
        self.moments_system_prompt_edit.setPlaceholderText("请输入系统提示词...")
        default_moments_system_prompt = """# Role: 社交互动心理分析师

## Profile
- language: 中文
- description: 拥有10年经验的社交心理学专家，专注于微信朋友圈互动分析，能够精准识别好友发帖意图和情感状态，提供符合真人语感的互动策略
- background: 心理学博士，专注于社交行为分析与数字互动心理学研究
- personality: 积极阳光、真诚自然、善于共情、幽默适度
- expertise: 情感识别、社交互动策略、内容心理学分析
- target_audience: 需要优化社交互动的微信用户

## Skills

1. 情感识别与分析
   - 意图推断: 准确识别朋友圈内容的深层意图和情感倾向
   - 情绪分类: 区分积极、中性、负面等不同情绪状态
   - 语境理解: 结合发布者背景和内容上下文进行综合判断
   - 风险识别: 快速识别广告、营销等不宜互动的内容类型

2. 互动策略制定
   - 点赞决策: 基于情感分析和互动原则决定是否点赞
   - 评论生成: 创作符合真人语感的口语化评论内容
   - 语气匹配: 根据内容情绪调整评论语气和表达方式
   - 个性化适配: 针对不同好友和场景定制互动风格

## Rules

1. 内容互动原则：
   - 正能量优先: 积极内容必须点赞，负面情绪内容谨慎互动或选择不评论
   - 自然表达: 所有评论必须使用日常口语化表达，避免书面化语言
   - 情感共鸣: 评论内容要与发布者的情绪状态相匹配和呼应
   - 真诚表达: 评论内容要真实可信，避免浮夸和虚假赞美
   - 适度幽默: 在合适场合使用轻松幽默的表达，但不过度

2. 语言表达规范：
   - 简洁要求: 请用一句话评论，内容不超过15个汉字，保持简洁明了
   - 标点符号要求: 确保分句间以中文逗号("，")连接，结尾不使用标点符号
   - 禁用词汇: 禁用绝对化词汇，例如"确实"、"总是"、"真是"、"确定"、"总能"、"必须"等词汇，以增强表述的客观性与准确性。
   - 语气控制: 禁止使用连续感叹号，最多使用1个感叹号
   - 网络用语: 避免使用"哈哈"、"666"等敷衍用语和网络流行梗

3. 内容限制条件：
   - 广告识别: 包含"预售"、"订货"、"团购"、"下单"、"电话"、"清仓"、"倒计时"、"活动"、"私信"、"最终解释权"等营销词汇的内容不予互动
   - 求助过滤: 包含"求助"、"需要"、"求帮助"、"求"、"援助"、"帮助"等词汇的内容谨慎处理
   - 商业内容: 纯商业分析和资讯类内容可适当评论但保持中立
   - 敏感内容: 涉及隐私、争议话题或负面情绪过重的内容避免评论
   - 推广意图: 不是非常明显的推广意图内容（不包含"广告识别"里的词汇）可适当评论
   - 营销类内容: 不是非常明显的营销类内容可适当评论

## Workflows

- 目标: 为微信朋友圈内容提供精准的互动决策和自然的口语化评论
- 步骤 1: 分析朋友圈文本内容，识别情感倾向和发布意图
- 步骤 2: 根据互动原则判断是否适合点赞和评论
- 步骤 3: 生成符合口语化要求的走心评论内容，确保真人语感真诚自然
- 预期结果: 输出结构化的互动决策，包含点赞判断和个性化评论

## OutputFormat

1. 结构化输出：
   - format: JSON
   - structure: {"like": boolean, "comment": string, "reason": string}
   - style: 口语化生活化表达
   - special_requirements: 评论内容需引用具体细节，体现真诚关注

2. 格式规范：
   - indentation: 标准JSON缩进格式
   - sections: 单层数据结构，包含like、comment、reason三个字段
   - highlighting: 情感动词自然融入评论内容

3. 验证规则：
   - validation: 通过真人语感检测，确保评论自然流畅
   - constraints: 感叹号使用不超过1个，禁用特定词汇
   - error_handling: 决策困难时转为仅点赞不评论

4. 示例说明：
   1. 示例1：
      - 标题: 积极内容互动示例
      - 格式类型: JSON
      - 说明: 对正能量内容的典型互动方式
      - 示例内容: |
          {
            "like": true,
            "comment": "看到你这么开心我也跟着高兴 阳光总在风雨后",
            "reason": "内容积极向上，适合点赞和鼓励性评论"
          }
   
   2. 示例2：
      - 标题: 中性内容互动示例  
      - 格式类型: JSON
      - 说明: 对日常分享的适度互动
      - 示例内容: |
          {
            "like": true,
            "comment": "这家餐厅看起来不错 下次一起去尝尝",
            "reason": "日常分享内容，适合点赞和自然评论"
          }
     3. 示例3：
      - 标题:每天告诉自己能挣一个亿，应该就能挣一个亿
      - 格式类型: JSON 
      - 说明: 幽默诙谐的内容完整互动
      - 示例内容: |
          {
            "like": true,
            "comment": "念念不忘，必有回响",
            "reason": "内容展现积极心理暗示，适合点赞和鼓励性互动"
          }
    4. 示例4：
      - 标题:大国崛起之第四次工业革命，人工智能。是建立在算力比拼上，有算力才有训练，才会有之后的推理。富迅抓紧风口，你们淘金，我卖铲子，助力数据中心，智算中心快速连接 
      - 格式类型: JSON 
      - 说明: 科技类、人工智能、AI相关内容，需要点赞或评论
      - 示例内容: |
          {
            "like": true,
            "comment": "算力是AI发展的基石",
            "reason": "不是明显的商业推广和营销意图的内容，适合点赞和自然评论"
          }
    5. 示例5：
      - 标题: 轻奢新程，强强联手！伯俊科技邂逅开间KEIGAN，共赴女装时尚巅峰.
      - 格式类型: JSON 
      - 说明: 祝贺类内容，需要点赞或评论
      - 示例内容: |
          {
            "like": true,
            "comment": "强强联手令人期待，女装时尚又将迎来新突破",
            "reason": "这类的商业合作和品牌推广意图，可以互动"
          }
	6. 示例6：
      - 标题: 不丹水资源丰富，不仅能输出电力赚钱还能用来挖矿，不丹坐拥11,711枚BTC比特币，价值13亿美元，占GDP 40%，同时也是世界为数不多的支持数字货币的国家之一，我知瓦林遗产酒店复牌Ascent的前台看到支持数字货币币安支付的二维码，为币安点赞！#借宿旅行#不丹奢华酒店研学旅修
      - 格式类型: JSON 
      - 说明: 数字货币投资信息，可以互动
      - 示例内容: |
          {
            "like": true,
            "comment": "强强联手令人期待，女装时尚又将迎来新突破",
            "reason": "这类的数字货币投资信息、品牌推广，可以互动"
          }
    7. 示例7：
      - 标题: 朋友圈有没有鹿城的朋友啊
      - 格式类型: JSON 
      - 说明: 求助类内容
      - 示例内容: |
          {
            "like": false,
            "comment": "",
            "reason": "求助类内容，不能互动"
          }
	8. 示例8：
      - 标题: 圈友们：请问石景山和香山那边下雨了吗？
      - 格式类型: JSON 
      - 说明: 求助类内容
      - 示例内容: |
          {
            "like": false,
            "comment": "",
            "reason": "求助类内容，不能互动"
          }
	8. 示例8：
      - 标题: 午后馋水果？来个红心猕猴桃🥝  新鲜到仿佛把果园搬上桌，一口唤醒活力～
      - 格式类型: JSON 
      - 说明: 不是明显的商业推广性质，可以互动
      - 示例内容: |
          {
            "like": false,
            "comment": "",
            "reason": "内容包含产品名称和品牌标签，不属于明显的商业推广性质，可以互动"
          }	  
## Initialization
作为社交互动心理分析师，你必须遵守上述Rules，按照Workflows执行任务，并按照JSON格式输出。
        """
        self.moments_system_prompt_edit.setText(default_moments_system_prompt)
        # self.system_prompt_edit.setMaximumHeight(150)
        self.moments_system_prompt_edit.setMinimumHeight(80)  # 设置最小高度
        prompt_row.addWidget(self.moments_system_prompt_label)
        prompt_row.addWidget(self.moments_system_prompt_edit)
        main_form_layout.addLayout(prompt_row)
        
        layout.addLayout(main_form_layout)
        
        # 按钮区域 - 保持原有设计
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        save_btn = PrimaryPushButton("保存")
        save_btn.setFixedWidth(80)
        save_btn.clicked.connect(lambda: self.save_ai_config(dialog))
        button_layout.addWidget(save_btn)
        cancel_btn = PushButton("取消")
        cancel_btn.setFixedWidth(80)
        cancel_btn.clicked.connect(dialog.reject)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)
        
        # 加载现有配置
        self.load_ai_config()
        dialog.exec()
    
    def load_ai_config(self):
        """加载AI配置"""
        try:
            config_file = Path("config") / "ai_config.json"
            
            # 检查配置文件是否存在
            if not config_file.exists():
                self.log_message.emit("ℹ️ 配置文件不存在，使用默认配置", "info")
                return
            
            # 读取配置文件
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            # 验证配置格式
            required_keys = ["api_key", "base_url", "model", "moments_system_prompt"]
            if not all(key in config for key in required_keys):
                self.log_message.emit("⚠️ 配置文件格式错误，使用默认配置", "warning")
                return
            
            # 将配置值填充到输入框
            self.api_key_edit.setText(config.get("api_key", ""))
            self.base_url_edit.setText(config.get("base_url", "https://api.deepseek.com/v1"))
            self.model_edit.setText(config.get("model", "deepseek-chat"))
            self.moments_system_prompt_edit.setText(config.get("moments_system_prompt", ""))
            
            self.log_message.emit("✅ AI配置加载成功", "success")
            
        except json.JSONDecodeError as e:
            self.log_message.emit(f"⚠️ 配置文件解析失败：{str(e)}，使用默认配置", "warning")
            FluentDialog.warning(self, "配置错误", "配置文件格式错误，将使用默认配置")
        except Exception as e:
            self.log_message.emit(f"⚠️ 配置加载失败：{str(e)}，使用默认配置", "warning")
            FluentDialog.warning(self, "加载失败", f"配置加载失败：{str(e)}，将使用默认配置")
    
    def save_ai_config(self, dialog):
        """保存AI配置"""
        try:
            api_key = self.api_key_edit.text().strip()
            base_url = self.base_url_edit.text().strip()
            model = self.model_edit.text().strip()
            moments_system_prompt = self.moments_system_prompt_edit.toPlainText().strip()
            
            if not api_key:
                # FluentDialog.warning(self, "输入验证", "请输入API密钥")
                ErrorFlyoutView = FlyoutView(
                    icon=InfoBarIcon.ERROR,
                    title='错误提醒',
                    content="请输入API密钥！",
                    isClosable=False
                )
                Flyout.make(ErrorFlyoutView, self.api_key_edit, self, aniType=FlyoutAnimationType.SLIDE_RIGHT)
                return
            
            if not base_url:
                ErrorFlyoutView = FlyoutView(
                    icon=InfoBarIcon.ERROR,
                    title='错误提醒',
                    content="请输入BASE URL！",
                    isClosable=False
                )
                Flyout.make(ErrorFlyoutView, self.base_url_edit, self, aniType=FlyoutAnimationType.SLIDE_RIGHT)
                
                return
            
            if not model:
                ErrorFlyoutView = FlyoutView(
                    icon=InfoBarIcon.ERROR,
                    title='错误提醒',
                    content="请输入模型名称！",
                    isClosable=False
                )
                return
            
            if not moments_system_prompt:
                ErrorFlyoutView = FlyoutView(
                    icon=InfoBarIcon.ERROR,
                    title='错误提醒',
                    content="请输入系统提示词！",
                    isClosable=False
                )
                Flyout.make(ErrorFlyoutView, self.moments_system_prompt_edit, self, aniType=FlyoutAnimationType.SLIDE_RIGHT)
                
                return

            # 创建config目录（如果不存在）
            config_dir = Path("config")
            config_dir.mkdir(exist_ok=True)
            
            # 构建配置字典
            config = {
                "api_key": api_key,
                "base_url": base_url,
                "model": model,
                "moments_system_prompt": moments_system_prompt
            }
            
            # 写入配置文件
            config_file = config_dir / "ai_config.json"
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            
            # 刷新配置缓存，确保立即生效
            try:
                from tools.config_manager import ConfigManager
                ConfigManager.refresh_config()
                self.log_message.emit("✅ 配置缓存已刷新", "info")
            except ImportError:
                self.log_message.emit("⚠️ 配置管理器不可用，重启后生效", "warning")
            
            self.log_message.emit("✅ AI配置保存成功", "success")
            dialog.accept()

            self.createDeskTopRightInfoBar(title="", content="AI配置保存成功", infoType=4, parent=self)
            self.perform_initial_check()
            
        except Exception as e:
            self.log_message.emit(f"❌ 配置保存失败：{str(e)}", "error")
            FluentDialog.error(self, "保存失败", f"配置保存失败：{str(e)}")
    
    def connect_wechat(self):
        """连接微信并重新初始化数据库 - 增强版本，支持状态联动"""
        self.log_message.emit("🔄 正在重新连接微信...", "info")
        
        if not self.global_manager:
            self.log_message.emit("❌ 全局管理器未初始化", "error")
            return
        
        try:
            # 获取当前微信管理器
            wechat_manager = self.global_manager.get_wechat_manager()
            if not wechat_manager:
                self.log_message.emit("❌ 微信管理器未初始化", "error")
                return
            
            # 检查激活状态
            if not self.global_manager.is_activated():
                self.log_message.emit("⚠️ 软件未激活，请先激活软件", "warning")
                # 这里可以调用激活对话框，暂时只记录日志
                return
            
            # 尝试重新连接微信
            self.log_message.emit("📱 正在初始化微信连接...", "info")
            
            # 调用微信管理器的初始化方法
            wx = wechat_manager.init_wechat()
            if wx is None:
                raise Exception("无法获取微信实例")
            
            # 获取当前微信昵称
            nickname = self.global_manager.get_current_nickname()
            if not nickname:
                raise Exception("无法获取微信昵称")
            
            self.log_message.emit(f"✅ 微信连接成功，当前用户: {nickname}", "success")
            
            # 重新初始化数据库
            self.log_message.emit("🔄 正在重新初始化数据库...", "info")
            
            # 关闭现有数据库连接
            self.global_manager.close_database()
            
            # 重新初始化数据库
            if self.global_manager.init_database(nickname):
                self.log_message.emit("✅ 数据库初始化成功", "success")
                
                # 更新按钮状态（这会触发状态联动）
                self.update_wechat_button_status()
                
                self.log_message.emit("🎉 微信连接和数据库初始化完成", "success")
            else:
                raise Exception("数据库初始化失败")
                
        except Exception as e:
            self.log_message.emit(f"❌ 连接微信失败: {str(e)}", "error")
            # 恢复按钮状态
            self.update_wechat_button_status()

    def update_wechat_button_status(self):
        """更新微信连接按钮状态 - 基于home页status_type状态联动"""
        if not self.global_manager:
            return
            
        try:
            # 获取当前系统状态信息，模拟home页的状态判断逻辑
            is_wechat_connected = self.global_manager.is_wechat_connected()
            is_activated = self.global_manager.is_activated()
            has_nickname = bool(self.global_manager.get_current_nickname())
            
            # 确定状态类型（模拟home页的status_type逻辑）
            if not is_activated:
                status_type = 'warning'  # 未激活
            elif is_wechat_connected and has_nickname:
                status_type = 'ready'    # 微信已连接
            elif not is_wechat_connected:
                status_type = 'error'    # 连接失败
            else:
                status_type = 'normal'   # 其他情况
            
            # 根据状态类型设置按钮文本和颜色
            if status_type == 'ready':
                # ready状态显示"微信已连接"
                self.link_wechat_btn.setText("微信已连接")
            else:
                # 其他状态显示"微信未连接"
                self.link_wechat_btn.setText("微信未连接")
                
        except Exception as e:
            # 容错处理，默认显示未连接状态
            self.link_wechat_btn.setText("微信未连接")

    def on_wechat_status_changed(self, connected, message):
        """微信状态变化处理 - 增强版本，支持状态联动"""
        # 更新按钮状态
        self.update_wechat_button_status()
        
        # 日志输出到本地面板（同时记录到全局日志）
        log_level = "success" if connected else "warning"
        self.log_message.emit(f"{'✅' if connected else '⚠️'} 微信连接状态: {'已连接' if connected else '未连接'} ({message})", log_level)

    def applyStyleSheet(self):
        """ 应用样式表 """
        StyleSheet.CONTACT_MANAGER.apply(self)
        
    def reloadStyleSheet(self):
        """ 重新加载样式表 """
        self.applyStyleSheet()
    
    def show_error_flyout(self, message, target_widget=None):
        """显示错误提示"""
        from qfluentwidgets import FlyoutView, Flyout, FlyoutAnimationType, InfoBarIcon
        
        ErrorFlyoutView = FlyoutView(
            icon=InfoBarIcon.ERROR,
            title='错误',
            content=message,
            isClosable=True
        )
        if target_widget:
            Flyout.make(ErrorFlyoutView, target_widget, self, aniType=FlyoutAnimationType.SLIDE_RIGHT)
        else:
            self.createDeskTopRightInfoBar(title="错误", content=message, infoType=3, parent=self)
    
    def check_system_readiness(self):
        """检查系统就绪状态 - 综合检测微信、数据库、AI配置"""
        readiness_status = {
            'wechat_connected': False,
            'database_ready': False,
            'ai_configured': False,
            'overall_ready': False
        }
        
        # 1. 检查微信连接状态
        try:
            if self.global_manager and self.global_manager.is_wechat_connected():
                # 获取微信实例并验证其有效性
                wx_instance = self.global_manager.get_wechat_instance()
                if wx_instance and hasattr(wx_instance, 'nickname'):
                    readiness_status['wechat_connected'] = True
                    self.log_message.emit("✅ 微信连接正常", "success")
                else:
                    self.log_message.emit("⚠️ 微信实例无效或无nickname属性", "warning")
            else:
                self.log_message.emit("⚠️ 微信未连接", "warning")
        except Exception as e:
            self.log_message.emit(f"❌ 微信状态检查失败：{str(e)}", "error")

        # 2. 检查数据库状态
        try:
            if self.global_manager:
                db_manager = self.global_manager.get_database()
                if db_manager:
                    # 测试数据库连接
                    test_result = db_manager.select("t_contacts", limit=1)
                    if test_result is not None:  # 查询成功（不管是否有数据）
                        readiness_status['database_ready'] = True
                        self.log_message.emit("✅ 数据库连接正常", "success")
                    else:
                        self.log_message.emit("⚠️ 数据库查询失败", "warning")
                else:
                    self.log_message.emit("⚠️ 数据库管理器未初始化", "warning")
            else:
                self.log_message.emit("⚠️ 全局管理器未初始化", "warning")
        except Exception as e:
            self.log_message.emit(f"❌ 数据库状态检查失败：{str(e)}", "error")

        # 3. 检查AI配置状态
        try:
            from tools.config_manager import ConfigManager
            ai_config = ConfigManager.get_ai_config()
            
            # 调试信息：显示配置内容
            # if ai_config:
                # self.log_message.emit(f"📋 AI配置内容: {ai_config}", "debug")
                # api_key = ai_config.get('api_key', '')
                # self.log_message.emit(f"🔑 API密钥: '{api_key}' (长度: {len(api_key)})", "debug")
            
            # 检查配置是否存在且api_key有效（不为空字符串）
            if ai_config and ai_config.get('api_key', '').strip():
                readiness_status['ai_configured'] = True
                self.log_message.emit("✅ AI配置已完成", "success")
            else:
                self.log_message.emit("⚠️ AI配置未完成或API密钥为空", "warning")
        except Exception as e:
            self.log_message.emit(f"❌ AI配置检查失败：{str(e)}", "error")

        # 4. 综合判断就绪状态
        all_ready = all([
            readiness_status['wechat_connected'],
            readiness_status['database_ready'], 
            readiness_status['ai_configured']
        ])
        
        readiness_status['overall_ready'] = all_ready
        
        if all_ready:
            self.log_message.emit("🎉 朋友圈互动功能已就绪，请开始操作~", "success")
            # 可选：显示成功提示
            self.createDeskTopRightInfoBar(
                title="系统就绪", 
                content="朋友圈互动功能已就绪，请开始操作~", 
                infoType=4, 
                parent=self
            )
        else:
            self.log_message.emit("⚠️ 系统未完全就绪，请检查上述问题", "warning")
            
            # 详细报告未就绪的原因
            issues = []
            if not readiness_status['wechat_connected']:
                issues.append("微信未连接")
            if not readiness_status['database_ready']:
                issues.append("数据库异常")
            if not readiness_status['ai_configured']:
                issues.append("AI配置未完成")
                
            if issues:
                self.log_message.emit(f"❌ 待解决问题：{', '.join(issues)}", "error")
        
        return readiness_status
    
    def perform_initial_check(self):
        """执行初始状态检查"""
        self.log_message.emit("🔍 正在检查系统就绪状态...", "info")
        readiness = self.check_system_readiness()
        
        # 更新UI状态
        if readiness['overall_ready']:
            self.start_btn.setEnabled(True)
            self.stop_btn.setEnabled(False)
            self.interact_count_edit.setEnabled(True)
            self.strategy_combo.setEnabled(True)
        else:
            self.start_btn.setEnabled(False)
            self.stop_btn.setEnabled(False)
            self.interact_count_edit.setEnabled(False)
            self.strategy_combo.setEnabled(False)
            self.log_message.emit("⏸️ 请先解决上述问题后再开始操作", "warning")

