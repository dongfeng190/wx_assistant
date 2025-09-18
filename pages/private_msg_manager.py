import sys
import os
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QSplitter, QWidget, QGroupBox,
                             QSizePolicy, QFrame, QLabel, QTextEdit, QScrollArea, QPushButton, QDialog)
from PySide6.QtCore import Qt, QTimer, Signal, QThread
from PySide6.QtGui import QFont

from qfluentwidgets import (ScrollArea, LineEdit, PrimaryPushButton, PushButton,
                           StrongBodyLabel, SubtitleLabel, CheckBox)
from qfluentwidgets import FluentIcon as FIF

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from tools.style_sheet import StyleSheet
from tools.logger import append_log
from tools.fluent_message_box import FluentDialog, show_confirm
from tools.info_bar_utils import create_desktop_top_right_info_bar
from components.private_msg_task_dialog import PrivateMsgTaskDialog

class TaskTimelineWidget(ScrollArea):
    """任务时间轴组件 - 支持滚动"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.task_items = []
        # 设置滚动条属性
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)  # 关闭横向滚动条
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)     # 按需显示纵向滚动条
        self.setWidgetResizable(True)                             # 允许内容调整大小
        self.setup_ui()

    def setup_ui(self):
        """初始化时间轴界面 - 适配QScrollArea"""
        # 创建内容widget
        self.content_widget = QWidget()

        # 主布局
        layout = QVBoxLayout(self.content_widget)
        layout.setSpacing(20)
        layout.setContentsMargins(0, 0, 0, 0)

        # 任务容器
        self.tasks_container = QWidget()
        self.tasks_layout = QVBoxLayout()
        self.tasks_layout.setSpacing(15)
        self.tasks_container.setLayout(self.tasks_layout)

        # 无任务提示标签
        self.empty_label = QLabel("没有任务，请点击'创建任务'按钮创建新任务")
        self.empty_label.setStyleSheet("""
            color: #999999;
            font-size: 16px;
            font-weight: bold;
            padding: 50px;
            text-align: center;
        """)
        self.empty_label.setAlignment(Qt.AlignCenter)

        # 添加任务容器
        layout.addWidget(self.tasks_container)
        layout.addStretch()

        # 设置滚动区域的内容widget
        self.setWidget(self.content_widget)

        # 设置滚动条样式
        self.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QScrollBar:vertical {
                border: none;
                background: #f0f0f0;
                width: 12px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background: #c0c0c0;
                border-radius: 6px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background: #a0a0a0;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                border: none;
                background: none;
            }
        """)

        # 初始状态检查
        self.update_empty_state()

    def update_empty_state(self):
        """更新空状态显示"""
        has_tasks = len(self.task_items) > 0
        self.tasks_container.setVisible(has_tasks)

        # 如果没有任务，显示空标签，否则隐藏
        if not has_tasks:
            if self.empty_label.parent() is None:
                self.content_widget.layout().insertWidget(1, self.empty_label)
            self.empty_label.setVisible(True)
        else:
            self.empty_label.setVisible(False)

    def add_task_item(self, task_data):
        """添加任务项到时间轴"""
        task_item = TaskItemWidget(task_data)
        self.task_items.insert(0, task_item)  # 插入到列表开头
        self.tasks_layout.insertWidget(0, task_item)  # 插入到布局顶部

        # 更新空状态显示
        self.update_empty_state()

    def clear_tasks(self):
        """清空所有任务"""
        for item in self.task_items:
            item.deleteLater()
        self.task_items.clear()

        # 更新空状态显示
        self.update_empty_state()

    def update_task(self, task_id, task_data):
        """更新任务数据"""
        for item in self.task_items:
            if item.task_data.get('id') == task_id:
                item.update_data(task_data)
                break


class TaskItemWidget(QWidget):
    """单个任务项组件 - 紧凑布局优化版"""

    def __init__(self, task_data, parent=None):
        super().__init__(parent)
        self.task_data = task_data
        # 设置尺寸策略 - 紧凑固定高度
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        # self.setMinimumHeight(220)  # 优化高度：从450px减少到220px
        # self.setMaximumHeight(220)
        self.setup_ui()
        self.update_display()

    def setup_ui(self):
        """初始化任务项界面 - 紧凑布局优化"""
        # 主布局
        main_layout = QHBoxLayout()
        main_layout.setSpacing(8)  # 减少间距：12px → 8px
        main_layout.setContentsMargins(0, 5, 0, 5)  # 减少边距：10px → 5px

        # # 左侧：时间轴圆点
        # self.timeline_dot = self.create_timeline_dot()
        # main_layout.addWidget(self.timeline_dot, alignment=Qt.AlignTop)

        # 右侧：任务信息卡片
        card_widget = self.create_compact_task_card()
        main_layout.addWidget(card_widget, 1)  # 卡片占据主要空间

        self.setLayout(main_layout)

    # def create_timeline_dot(self):
    #     """创建时间轴圆点 - 修复：增强对比度和大小"""
    #     dot_widget = QWidget()
    #     dot_widget.setFixedSize(20, 20)

    #     status = self.task_data.get('status', '未开始')
    #     color_map = {
    #         '未开始': '#9e9e9e',
    #         '进行中': '#007bff',
    #         '已完成': '#28a745'
    #     }
    #     color = color_map.get(status, '#9e9e9e')

    #     dot_widget.setStyleSheet(f"""
    #         background-color: {color};
    #         border-radius: 10px;
    #         border: 3px solid white;
    #         margin: 5px;
    #     """)

    #     return dot_widget

    def create_compact_task_card(self):
        """创建紧凑任务信息卡片"""
        card = QWidget()
        # card.setMinimumSize(300, 120)  # 调整最小尺寸
        # card.setMaximumWidth(500)
        card.setStyleSheet("""
            background-color: #f8f9fa;
            border: 1px solid #e9ecef;
            border-radius: 6px;
            padding: 8px;
        """)

        # 主布局：垂直排列三行
        main_layout = QVBoxLayout()
        main_layout.setSpacing(4)  # 减少间距：8px → 4px
        main_layout.setContentsMargins(8, 8, 8, 8)  # 减少边距：15px → 8px

        # 第一行：创建时间 + 进度数字
        first_row = self.create_first_row()
        main_layout.addLayout(first_row)

        # 第二行：开始/完成时间 + 状态 + 按钮
        second_row = self.create_second_row()
        main_layout.addLayout(second_row)

        # 第三行：进度条（仅进行中状态显示）
        # self.progress_bar = self.create_progress_bar()
        # main_layout.addWidget(self.progress_bar)

        card.setLayout(main_layout)
        return card

    def create_first_row(self):
        """创建第一行：创建时间 + 进度数字"""
        layout = QHBoxLayout()
        layout.setSpacing(8)

        # 创建时间（标题，粗体）
        create_time = self.task_data.get('create_time', '--')
        self.create_time_label = QLabel(f"创建时间: {create_time}")
        self.create_time_label.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #2c3e50;
        """)
        layout.addWidget(self.create_time_label)

        # 弹性空间
        layout.addStretch()

        # 进度数字（横向排列）
        total = self.task_data.get('total_count', 0)
        sent = self.task_data.get('sent_count', 0)
        remaining = total - sent

        # 需发人数
        self.total_label = QLabel(f"需发: {total}人")
        self.total_label.setStyleSheet("color: #444; font-size: 12px;")
        layout.addWidget(self.total_label)

        # 已发人数
        self.sent_label = QLabel(f"已发: {sent}人")
        self.sent_label.setStyleSheet("color: #28a745; font-size: 12px; font-weight: 500;")
        layout.addWidget(self.sent_label)

        # 剩余人数
        self.remaining_label = QLabel(f"剩余: {remaining}人")
        self.remaining_label.setStyleSheet("color: #dc3545; font-size: 12px;")
        layout.addWidget(self.remaining_label)

        return layout

    def create_second_row(self):
        """创建第二行：开始/完成时间 + 状态 + 按钮"""
        layout = QHBoxLayout()
        layout.setSpacing(12)

        # 时间信息组
        time_group = QHBoxLayout()
        time_group.setSpacing(6)

        # 开始时间
        start_time = self.task_data.get('start_time', '--')
        self.start_time_label = StrongBodyLabel(f"开始时间: {start_time}")
        self.start_time_label.setStyleSheet("color: #555; font-size: 12px;")
        time_group.addWidget(self.start_time_label)

        # 完成时间
        complete_time = self.task_data.get('complete_time', '--')
        self.complete_time_label = StrongBodyLabel(f"完成时间: {complete_time}")
        self.complete_time_label.setStyleSheet("color: #555; font-size: 12px;")
        time_group.addWidget(self.complete_time_label)

        layout.addLayout(time_group)

        # 弹性空间
        layout.addStretch()

        # 状态标签
        status = self.task_data.get('status', '未开始')
        status_color = {
            '未开始': '#9e9e9e',
            '进行中': '#007bff',
            '已完成': '#28a745'
        }.get(status, '#9e9e9e')

        self.status_label = QLabel(f"[{status}]")
        self.status_label.setStyleSheet(f"""
            color: {status_color};
            font-weight: bold;
            font-size: 12px;
            padding: 3px 6px;
            /* background-color: {status_color}20; */
            border-radius: 3px;
        """)
        layout.addWidget(self.status_label)

        # 操作按钮（根据状态动态创建）
        self.create_action_buttons(layout)

        return layout

    def create_action_buttons(self, layout):
        """创建操作按钮（根据状态）"""
        status = self.task_data.get('status', '未开始')

        if status == '未开始':
            self.start_button = self.create_button("开始任务", "#28a745", '#34ce57', self.start_task)
            layout.addWidget(self.start_button)
        elif status == '进行中':
            self.continue_button = self.create_button("继续执行", "#007bff", '#339cff', self.continue_task)
            layout.addWidget(self.continue_button)
        # 已完成状态不显示按钮

    def create_button(self, text, color, hover_color, callback):
        """创建统一风格的按钮"""
        from qfluentwidgets import PushButton
        button = PushButton(text)
        button.setStyleSheet(f"""
            PushButton {{
                background-color: {color};
                color: white;
                border: none;
                border-radius: 4px;
                padding: 4px 8px;
                font-size: 12px;
                font-weight: 500;
                min-width: 60px;
            }}
            PushButton:hover {{
                background-color: {hover_color};
            }}
            PushButton:pressed {{
                background-color: {hover_color};
            }}
        """)
        button.clicked.connect(callback)
        return button

    # def create_progress_bar(self):
    #     """创建进度条（仅进行中状态显示）"""
    #     from qfluentwidgets import ProgressBar

    #     progress_bar = ProgressBar()
    #     progress_bar.setFixedHeight(6)  # 更细进度条
    #     progress_bar.setStyleSheet("""
    #         ProgressBar {
    #             background-color: #e9ecef;
    #             border-radius: 3px;
    #         }
    #         ProgressBar::chunk {
    #             background-color: #007bff;
    #             border-radius: 3px;
    #         }
    #     """)

    #     # 根据状态设置是否显示
    #     status = self.task_data.get('status', '未开始')
    #     if status == '进行中':
    #         total = self.task_data.get('total_count', 0)
    #         sent = self.task_data.get('sent_count', 0)
    #         if total > 0:
    #             progress_bar.setRange(0, total)
    #             progress_bar.setValue(sent)
    #         progress_bar.show()
    #     else:
    #         progress_bar.hide()

    #     return progress_bar

    def start_task(self):
        """开始任务"""
        print(f"开始任务: {self.task_data.get('id')}")
        # 这里可以添加实际的开始任务逻辑

    def continue_task(self):
        """继续执行任务"""
        print(f"继续执行任务: {self.task_data.get('id')}")
        # 这里可以添加实际的继续执行逻辑

    def create_task_card(self):
        """创建任务信息卡片 - 修复：保存控件引用以便后续更新"""
        card = QWidget()
        card.setMinimumSize(300, 150)  # 设置最小尺寸确保内容可见
        card.setMaximumWidth(500)      # 设置最大宽度避免过度扩张
        card.setStyleSheet("""
            background-color: #f8f9fa;
            border: 2px solid #e9ecef;
            border-radius: 8px;
            padding: 15px;
            margin: 5px 0px;
        """)

        layout = QVBoxLayout()
        layout.setSpacing(8)

        # 创建时间（完整格式）
        create_time = self.task_data.get('create_time', '--')
        self.create_time_label = QLabel(f"创建时间：{create_time}")
        self.create_time_label.setStyleSheet("""
            font-size: 16px;
            font-weight: bold;
            color: #2c3e50;
            margin-bottom: 8px;
        """)
        layout.addWidget(self.create_time_label)

        # 时间信息区域
        time_info_layout = QVBoxLayout()
        time_info_layout.setSpacing(5)

        # 开始时间
        start_time = self.task_data.get('start_time', '--:--')
        self.start_time_label = StrongBodyLabel(f"开始时间: {start_time}")
        self.start_time_label.setStyleSheet("color: #555; font-size: 14px; margin-left: 20px;")
        time_info_layout.addWidget(self.start_time_label)

        # 完成时间
        complete_time = self.task_data.get('complete_time', '--:--')
        self.complete_time_label = StrongBodyLabel(f"完成时间: {complete_time}")
        self.complete_time_label.setStyleSheet("color: #555; font-size: 14px; margin-left: 20px;")
        time_info_layout.addWidget(self.complete_time_label)

        layout.addLayout(time_info_layout)

        # 发送进度信息
        progress_layout = QHBoxLayout()
        progress_layout.setSpacing(15)

        total = self.task_data.get('total_count', 0)
        sent = self.task_data.get('sent_count', 0)
        remaining = total - sent

        # 各数值显示
        self.total_label = QLabel(f"需发:{total}人")
        self.sent_label = QLabel(f"已发:{sent}人")
        self.remaining_label = QLabel(f"剩余:{remaining}人")

        for label in [self.total_label, self.sent_label, self.remaining_label]:
            label.setStyleSheet("color: #444; font-size: 14px; font-weight: 500;")
            progress_layout.addWidget(label)

        progress_layout.addStretch()
        layout.addLayout(progress_layout)

        # 状态标签
        status = self.task_data.get('status', '未开始')
        status_color = {
            '未开始': '#9e9e9e',
            '进行中': '#2196f3',
            '已完成': '#4caf50'
        }.get(status, '#9e9e9e')

        self.status_label = QLabel(f"[{status}]")
        self.status_label.setStyleSheet(f"""
            color: {status_color};
            font-weight: bold;
            font-size: 14px;
            padding: 4px 8px;
            /* background-color: {status_color}20; */
            border-radius: 4px;
            margin-top: 8px;
        """)
        layout.addWidget(self.status_label)

        card.setLayout(layout)
        return card

    def update_data(self, task_data):
        """更新任务数据"""
        self.task_data = task_data
        self.update_display()

    def update_display(self):
        """更新显示 - 紧凑布局版本"""
        # 更新创建时间
        if hasattr(self, 'create_time_label') and self.create_time_label:
            create_time = self.task_data.get('create_time', '--')
            self.create_time_label.setText(f"创建时间: {create_time}")

        # 更新开始时间
        if hasattr(self, 'start_time_label') and self.start_time_label:
            start_time = self.task_data.get('start_time', '--')
            self.start_time_label.setText(f"开始时间: {start_time}")

        # 更新完成时间
        if hasattr(self, 'complete_time_label') and self.complete_time_label:
            complete_time = self.task_data.get('complete_time', '--')
            self.complete_time_label.setText(f"完成时间: {complete_time}")

        # 更新进度数字
        total = self.task_data.get('total_count', 0)
        sent = self.task_data.get('sent_count', 0)
        remaining = total - sent if total > 0 else 0

        if hasattr(self, 'total_label') and self.total_label:
            self.total_label.setText(f"需发: {total}人")

        if hasattr(self, 'sent_label') and self.sent_label:
            self.sent_label.setText(f"已发: {sent}人")

        if hasattr(self, 'remaining_label') and self.remaining_label:
            self.remaining_label.setText(f"剩余: {remaining}人")

        # 更新状态标签
        if hasattr(self, 'status_label') and self.status_label:
            status = self.task_data.get('status', '未开始')
            self.status_label.setText(f"[{status}]")

            # 更新状态颜色
            status_color = {
                '未开始': '#9e9e9e',
                '进行中': '#007bff',
                '已完成': '#28a745'
            }.get(status, '#9e9e9e')

            self.status_label.setStyleSheet(f"""
                color: {status_color};
                font-weight: bold;
                font-size: 12px;
                padding: 3px 6px;
                /* background-color: {status_color}20; */
                border-radius: 3px;
            """)

        # 更新进度条（仅进行中状态）
        if hasattr(self, 'progress_bar') and self.progress_bar:
            status = self.task_data.get('status', '未开始')
            if status == '进行中' and total > 0:
                self.progress_bar.setRange(0, total)
                self.progress_bar.setValue(sent)
                self.progress_bar.show()
            else:
                self.progress_bar.hide()

        # 更新按钮状态
        self.update_button_visibility()

        # 更新时间轴圆点颜色
        if hasattr(self, 'timeline_dot') and self.timeline_dot:
            self.update_timeline_dot_color()

    def update_button_visibility(self):
        """根据状态更新按钮显示"""
        status = self.task_data.get('status', '未开始')

        # 隐藏所有按钮
        if hasattr(self, 'start_button'):
            self.start_button.hide()
        if hasattr(self, 'continue_button'):
            self.continue_button.hide()

        # 根据状态显示对应按钮
        if status == '未开始' and hasattr(self, 'start_button'):
            self.start_button.show()
        elif status == '进行中' and hasattr(self, 'continue_button'):
            self.continue_button.show()

    def update_timeline_dot_color(self):
        """更新时间轴圆点颜色 - 修复：增强对比度和大小"""
        if hasattr(self, 'timeline_dot') and self.timeline_dot:
            status = self.task_data.get('status', '未开始')
            color_map = {
                '未开始': '#9e9e9e',
                '进行中': '#007bff',
                '已完成': '#28a745'
            }
            color = color_map.get(status, '#9e9e9e')

            self.timeline_dot.setStyleSheet(f"""
                background-color: {color};
                border-radius: 10px;
                border: 3px solid white;
                margin: 5px;
            """)


class privateMsgManager(ScrollArea):
    """私信管理页面"""
    log_message = Signal(str, str)  # 消息内容，级别

    def __init__(self, parent=None, global_manager=None):
        super().__init__(parent)

        # 保存全局管理器引用
        self.mainWindow = parent
        self.global_manager = global_manager
        self.tasks = []  # 任务数据列表
        self.initialized = False  # 初始化状态标记

        # 日志处理相关
        self._log_buffer = []  # 日志缓冲区
        self._log_text_ready = False  # UI日志组件是否就绪

        self.setObjectName("private-msg-manager")
        self.setup_ui()
        self.applyStyleSheet()

        # 连接日志信号到临时处理方法
        self.log_message.connect(self._on_log_message_buffered)

        # 检查微信连接状态并更新按钮
        self.update_wechat_button_status()

        # 连接微信状态变化信号
        if self.global_manager:
            self.global_manager.wechat_status_changed.connect(self.on_wechat_status_changed)

        # 使用定时器延迟加载任务
        QTimer.singleShot(100, self.delayed_load_tasks)

    def setup_ui(self):
        """初始化私信管理UI"""
        # 创建内部容器widget
        self.view = QWidget(self)
        self.view.setObjectName('view')

        # 创建主布局
        main_layout = QVBoxLayout(self.view)
        main_layout.setContentsMargins(20, 20, 20, 20) # 统一边距
        main_layout.setSpacing(20)
        main_layout.setAlignment(Qt.AlignTop)

        # 设置滚动区域属性
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setWidget(self.view)
        self.setWidgetResizable(True)

        # 创建工具栏
        self.create_toolbar(main_layout)

        # 创建主内容区域
        self.create_main_content(main_layout)

        self.setLayout(main_layout)

    def create_toolbar(self, main_layout):
        """创建工具栏"""
        toolbar = QHBoxLayout()

        # 左侧：创建任务按钮
        create_task_btn = PrimaryPushButton("创建新任务")
        create_task_btn.clicked.connect(self.create_new_task)
        toolbar.addWidget(create_task_btn)

        # 状态筛选复选框
        toolbar.addSpacing(20)  # 添加间距

        # 创建状态筛选复选框
        self.filter_not_started = CheckBox("未开始")
        self.filter_in_progress = CheckBox("进行中")
        self.filter_completed = CheckBox("已完成")

        # 默认全部选中
        self.filter_not_started.setChecked(True)
        self.filter_in_progress.setChecked(True)
        self.filter_completed.setChecked(True)

        # 连接信号槽
        self.filter_not_started.stateChanged.connect(self.apply_status_filters)
        self.filter_in_progress.stateChanged.connect(self.apply_status_filters)
        self.filter_completed.stateChanged.connect(self.apply_status_filters)

        # 添加到工具栏
        toolbar.addWidget(self.filter_not_started)
        toolbar.addWidget(self.filter_in_progress)
        toolbar.addWidget(self.filter_completed)

        toolbar.addStretch()

        # 右侧：连接微信按钮
        self.link_wechat_btn = PushButton(FIF.UPDATE, "微信未连接")
        self.link_wechat_btn.clicked.connect(self.connect_wechat)
        toolbar.addWidget(self.link_wechat_btn)

        main_layout.addLayout(toolbar)

    def apply_status_filters(self):
        """应用状态筛选器"""
        try:
            # 获取当前筛选状态
            show_not_started = self.filter_not_started.isChecked()
            show_in_progress = self.filter_in_progress.isChecked()
            show_completed = self.filter_completed.isChecked()

            # 统计筛选后的任务数量
            visible_count = 0

            # 遍历所有任务，控制显示/隐藏
            for task_item in self.timeline_widget.task_items:
                status = task_item.task_data.get('status')
                should_show = False

                if status == '未开始' and show_not_started:
                    should_show = True
                elif status == '进行中' and show_in_progress:
                    should_show = True
                elif status == '已完成' and show_completed:
                    should_show = True

                task_item.setVisible(should_show)
                if should_show:
                    visible_count += 1

            # 更新空状态显示
            self.timeline_widget.update_empty_state()

            # 记录筛选结果
            total_count = len(self.timeline_widget.task_items)
            if visible_count < total_count:
                self.log_message.emit(f"ℹ️ 任务筛选：显示 {visible_count}/{total_count} 个任务", "info")
            else:
                self.log_message.emit(f"✅ 显示所有任务（共 {total_count} 个）", "success")

        except Exception as e:
            error_msg = f"❌ 任务筛选失败：{str(e)}"
            self.log_message.emit(error_msg, "error")
            append_log(error_msg, "error")

    def create_main_content(self, main_layout):
        """创建主内容区域"""
        # 创建分割器
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        # 左侧：任务时间轴（添加边框样式与日志面板一致）
        timeline_group = QGroupBox("任务列表")
        timeline_group.setStyleSheet("""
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

        timeline_layout = QVBoxLayout()
        timeline_layout.setContentsMargins(15, 15, 15, 15)
        timeline_layout.setSpacing(10)

        self.timeline_widget = TaskTimelineWidget()
        # self.timeline_widget.setMinimumHeight(200)  # 设置最小高度确保显示空间
        # self.timeline_widget.setMaximumHeight(200)
        timeline_layout.addWidget(self.timeline_widget)

        timeline_group.setLayout(timeline_layout)
        splitter.addWidget(timeline_group)

        # 右侧：日志面板
        self.create_right_panel(splitter)

        splitter.setStretchFactor(0, 1)  # 时间轴占1份，给更多空间
        splitter.setStretchFactor(1, 1)  # 日志面板占1份

        main_layout.addWidget(splitter, 1)  # 添加拉伸因子

    def create_right_panel(self, parent):
        """创建右侧面板（日志）"""
        # 创建日志面板
        log_group = QGroupBox("操作日志")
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
        log_layout.setContentsMargins(15, 15, 15, 15)
        log_layout.setSpacing(10)

        # 创建日志文本区域
        self.log_text = QTextEdit()
        self.log_text.setObjectName("logText")
        self.log_text.setReadOnly(True)
        self.log_text.setFont(QFont("Arial", 10))
        self.log_text.setMinimumHeight(300)

        # 创建日志工具栏
        log_toolbar = QHBoxLayout()
        log_toolbar.setSpacing(10)
        clear_log_btn = PushButton("清空日志")
        clear_log_btn.clicked.connect(self.clear_log)
        log_toolbar.addWidget(clear_log_btn)
        log_toolbar.addStretch()

        log_layout.addLayout(log_toolbar)
        log_layout.addWidget(self.log_text)
        log_group.setLayout(log_layout)

        # 标记UI日志组件就绪，并刷新缓冲的日志
        self._log_text_ready = True
        self._flush_log_buffer()

        parent.addWidget(log_group)

    def delayed_load_tasks(self):
        """延迟加载任务列表"""
        try:
            self.log_message.emit("⏳ 正在初始化私信任务列表...", "info")
            self.load_tasks()
            self.log_message.emit("✅ 私信任务列表初始化完成", "success")

            self.initialized = True

        except Exception as e:
            self.log_message.emit(f"❌ 私信任务页面初始化失败：{str(e)}", "error")
            import traceback
            self.log_message.emit(f"❌ 详细错误：{traceback.format_exc()}", "error")

    def load_tasks(self):
        """加载任务列表"""
        try:
            # 检查是否有全局管理器
            if not self.global_manager:
                append_log("❌ 全局管理器未初始化，无法加载任务", "error")
                return

            db = self.global_manager.get_database()
            if db is None:
                append_log("❌ 数据库实例为None，无法加载任务", "error")
                return

            # 清空现有任务
            self.timeline_widget.clear_tasks()
            self.tasks.clear()

            # 从数据库加载任务（这里使用模拟数据，后续需要实现真实的数据库表）
            self.load_private_msg_tasks()
            
            # 模拟一些任务数据用于测试
            # self.load_demo_tasks()

            # 如果没有任务，显示提示信息
            if len(self.tasks) == 0:
                self.log_message.emit("ℹ️ 当前没有私信任务，点击'创建任务'按钮开始", "info")
            else:
                self.log_message.emit(f"✅ 私信任务加载完成，共 {len(self.tasks)} 个任务", "success")

            # 应用状态筛选器（确保复选框状态生效）
            if hasattr(self, 'filter_not_started') and self.filter_not_started:
                self.apply_status_filters()

        except Exception as e:
            error_msg = f"❌ 加载私信任务失败：{str(e)}"
            append_log(error_msg, "error")
            self.tasks = []

    def load_private_msg_tasks(self):
        """从数据库加载私信任务数据"""
        try:
            # 获取数据库管理器
            db = self.global_manager.get_database()
            if db is None:
                raise Exception("数据库实例为None")

            # 查询所有任务，按创建时间倒序排列
            sql = """
                SELECT id, create_time, start_time, finish_time,
                       all_count, sent_count, status
                FROM t_private_msg_task
                ORDER BY create_time DESC
            """

            # 执行查询
            result = db.execute(sql)
            if not result:
                self.log_message.emit("ℹ️ 当前没有私信任务", "info")
                return

            # 清空现有任务
            self.tasks.clear()
            self.timeline_widget.clear_tasks()

            # 状态映射字典
            status_map = {
                1: '未开始',
                2: '进行中',
                3: '已完成'
            }

            # 处理查询结果
            for row in result:
                task_id = row[0]
                create_time = self._format_time_display(row[1])
                start_time = self._format_time_display(row[2])
                finish_time = self._format_time_display(row[3])
                total_count = row[4] or 0
                sent_count = row[5] or 0
                status_code = row[6] or 1

                # 转换状态文本
                status_text = status_map.get(status_code, '未开始')

                # 构建任务数据（与demo格式完全一致）
                task_data = {
                    'id': task_id,
                    'create_time': create_time,
                    'start_time': start_time,
                    'complete_time': finish_time,
                    'total_count': total_count,
                    'sent_count': sent_count,
                    'status': status_text
                }

                # 添加到任务列表和时间轴
                self.tasks.append(task_data)
                self.timeline_widget.add_task_item(task_data)

            self.log_message.emit(f"✅ 成功加载 {len(self.tasks)} 个私信任务", "success")

        except Exception as e:
            error_msg = f"❌ 加载私信任务失败：{str(e)}"
            self.log_message.emit(error_msg, "error")
            append_log(error_msg, "error")
            self.tasks = []

    def _format_time_display(self, time_str):
        """格式化时间显示，空值转换为 '--:--'"""
        if not time_str or time_str.strip() == '':
            return '--:--'

        # 如果已经是标准格式（yyyy-MM-dd HH:mm），直接返回
        if len(time_str) >= 16 and ':' in time_str:
            return time_str[:16]  # 返回前16个字符，去掉秒数

        # 其他情况返回原值（数据库应该已经存储为标准格式）
        return time_str

    def load_demo_tasks(self):
        """加载演示任务数据（用于测试）"""
        # 用于测试无任务状态，可以注释掉下面的任务数据
        demo_tasks = [
            # 原有3条基础测试数据 - 使用标准时间格式 yyyy-MM-dd HH:mm
            {
                'id': 1,
                'create_time': '2024-09-15 09:15',
                'start_time': '2024-09-15 09:18',
                'complete_time': '--:--',
                'total_count': 100,
                'sent_count': 45,
                'status': '进行中'
            },
            {
                'id': 2,
                'create_time': '2024-09-15 08:30',
                'start_time': '2024-09-15 08:32',
                'complete_time': '2024-09-15 09:05',
                'total_count': 50,
                'sent_count': 50,
                'status': '已完成'
            },
            {
                'id': 3,
                'create_time': '2024-09-15 08:00',
                'start_time': '--:--',
                'complete_time': '--:--',
                'total_count': 80,
                'sent_count': 0,
                'status': '未开始'
            },
            {
                'id': 4,
                'create_time': '2024-09-15 10:45',
                'start_time': '2024-09-15 10:50',
                'complete_time': '--:--',
                'total_count': 200,
                'sent_count': 120,
                'status': '进行中'
            },
            {
                'id': 5,
                'create_time': '2024-09-15 07:15',
                'start_time': '2024-09-15 07:20',
                'complete_time': '2024-09-15 08:10',
                'total_count': 150,
                'sent_count': 150,
                'status': '已完成'
            },
            {
                'id': 6,
                'create_time': '2024-09-15 11:30',
                'start_time': '--:--',
                'complete_time': '--:--',
                'total_count': 75,
                'sent_count': 0,
                'status': '未开始'
            },
            {
                'id': 7,
                'create_time': '2024-09-15 11:30',
                'start_time': '--:--',
                'complete_time': '--:--',
                'total_count': 75,
                'sent_count': 0,
                'status': '未开始'
            },
            {
                'id': 8,
                'create_time': '2024-09-15 11:30',
                'start_time': '--:--',
                'complete_time': '--:--',
                'total_count': 75,
                'sent_count': 0,
                'status': '未开始'
            },
            {
                'id': 9,
                'create_time': '2024-09-15 11:30',
                'start_time': '--:--',
                'complete_time': '--:--',
                'total_count': 75,
                'sent_count': 0,
                'status': '未开始'
            },
            {
                'id': 10,
                'create_time': '2024-09-15 11:30',
                'start_time': '--:--',
                'complete_time': '--:--',
                'total_count': 75,
                'sent_count': 0,
                'status': '未开始'
            }
        ]

        # 如果要测试无任务状态，可以注释掉下面的循环
        for task in demo_tasks:
            self.tasks.append(task)
            self.timeline_widget.add_task_item(task)

    def create_new_task(self):
        """创建新任务"""
        self.log_message.emit("📝 正在打开创建新任务对话框...", "info")

        try:
            # 创建并显示对话框
            dialog = PrivateMsgTaskDialog(self, self.global_manager)
            result = dialog.exec()

            if result == QDialog.Accepted:
                self.log_message.emit("✅ 新任务创建成功", "success")

                # 重新加载任务列表
                self.load_tasks()
            else:
                self.log_message.emit("ℹ️ 取消创建新任务", "info")

        except Exception as e:
            error_msg = f"❌ 创建新任务失败：{str(e)}"
            self.log_message.emit(error_msg, "error")
            import traceback
            self.log_message.emit(f"❌ 详细错误：{traceback.format_exc()}", "error")

    def connect_wechat(self):
        """连接微信并重新初始化数据库"""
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

                # 重新加载任务列表
                self.log_message.emit("🔄 正在重新加载任务列表...", "info")
                self.load_tasks()

                # 更新按钮状态
                self.update_wechat_button_status()

                self.log_message.emit("🎉 微信连接和数据库初始化完成", "success")
            else:
                raise Exception("数据库初始化失败")

        except Exception as e:
            self.log_message.emit(f"❌ 连接微信失败: {str(e)}", "error")
            # 恢复按钮状态
            self.update_wechat_button_status()

    def update_wechat_button_status(self):
        """更新微信连接按钮状态"""
        if not self.global_manager:
            return

        try:
            # 获取当前系统状态信息
            is_wechat_connected = self.global_manager.is_wechat_connected()
            is_activated = self.global_manager.is_activated()
            has_nickname = bool(self.global_manager.get_current_nickname())

            # 确定状态类型
            if not is_activated:
                status_type = 'warning'  # 未激活
            elif is_wechat_connected and has_nickname:
                status_type = 'ready'    # 微信已连接
            elif not is_wechat_connected:
                status_type = 'error'    # 连接失败
            else:
                status_type = 'normal'   # 其他情况

            # 根据状态类型设置按钮文本
            if status_type == 'ready':
                self.link_wechat_btn.setText("微信已连接")
            else:
                self.link_wechat_btn.setText("微信未连接")

        except Exception as e:
            # 容错处理，默认显示未连接状态
            self.link_wechat_btn.setText("微信未连接")

    def on_wechat_status_changed(self, connected, message):
        """微信状态变化处理"""
        # 更新按钮状态
        self.update_wechat_button_status()

        # 日志输出到本地面板
        log_level = "success" if connected else "warning"
        self.log_message.emit(f"微信状态更新: {message}", log_level)

    def _on_log_message_buffered(self, message, level):
        """临时日志处理方法"""
        if self._log_text_ready:
            self.on_log_message(message, level)
        else:
            append_log(message, level.lower())
            self._log_buffer.append((message, level))

    def on_log_message(self, message, level):
        """处理日志消息"""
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
                "process": "#007bff"    # 蓝色（处理中状态）
            }
            color = color_map.get(level.lower(), "#6c757d")  # 默认灰色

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
        """刷新日志缓冲区"""
        if not self._log_buffer:
            return

        try:
            for message, level in self._log_buffer:
                self.on_log_message(message, level)

            # 清空缓冲区
            self._log_buffer.clear()

        except Exception as e:
            print(f"刷新日志缓冲区失败: {e}")

    def clear_log(self):
        """清空日志"""
        self.log_text.clear()

    def applyStyleSheet(self):
        """应用样式表"""
        StyleSheet.CONTACT_MANAGER.apply(self)

    def reloadStyleSheet(self):
        """重新加载样式表"""
        self.applyStyleSheet()

    def createDeskTopRightInfoBar(self, title: str, content: str, infoType: int, parent=None):
        """创建桌面右下角信息提示条"""
        create_desktop_top_right_info_bar(title, content, infoType, parent)

    def closeEvent(self, event):
        """页面关闭事件"""
        event.accept()