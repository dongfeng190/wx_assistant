import os
import sys

from PySide6.QtWidgets import (QWidget,  QVBoxLayout, QHBoxLayout, QDialog, QDialogButtonBox, 
                                QHeaderView, QSizePolicy)
from PySide6.QtCore import Qt, Signal as pyqtSignal, QTimer

from qfluentwidgets import (TableWidget, LineEdit, TextEdit, ComboBox, CheckBox, PushButton,
                            setTheme, FluentIcon, isDarkTheme, PrimaryPushButton)


class EditTableDialog(QDialog):
    """弹窗编辑对话框"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("编辑消息内容")
        self.setModal(True)
        self.resize(500, 400)

        # 创建布局
        layout = QVBoxLayout(self)

        # 创建文本编辑器 - 弹窗使用多行TextEdit
        self.text_edit = TextEdit(self)
        self.text_edit.setPlaceholderText("请输入消息内容...")
        layout.addWidget(self.text_edit)

        # 创建按钮框
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel,
            self
        )
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)

    def get_text(self):
        return self.text_edit.toPlainText()

    def set_text(self, text):
        self.text_edit.setPlainText(text)


class LineEditWithIcon(QWidget):
    """带编辑图标的LineEdit组件"""

    text_changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._message_type = 1  # 默认文本消息
        self.init_ui()

    def init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)  # 上下4px，左右8px边距，让组件有呼吸空间
        layout.setSpacing(8)  # 组件间距8px

        # 创建LineEdit - 高度撑满父容器
        self.text_edit = LineEdit(self)
        self.text_edit.setFixedHeight(27)  # 35px行高 - 8px边距 = 27px
        self.text_edit.setClearButtonEnabled(True)  # 启用清除按钮
        self.text_edit.textChanged.connect(self.on_text_changed)
        self.update_placeholder_text()  # 设置初始占位符

        # 设置占位符文本样式
        self.text_edit.setStyleSheet("""
            LineEdit {
                border-radius: 4px;
                padding: 4px 8px;
                font-size: 13px;
            }
        """)

        # 创建编辑按钮 - 与LineEdit同高
        self.edit_button = PushButton(self)
        self.edit_button.setIcon(FluentIcon.ZOOM)
        self.edit_button.setFixedSize(27, 27)  # 与LineEdit同高
        self.edit_button.setToolTip("点击编辑消息内容")
        self.edit_button.clicked.connect(self.open_edit_dialog)

        # 设置按钮样式，使其看起来更现代
        self.edit_button.setStyleSheet("""
            PushButton {
                border-radius: 4px;
                padding: 2px;
            }
            PushButton:hover {
                background-color: rgba(0, 0, 0, 10);
            }
        """)

        layout.addWidget(self.text_edit)
        layout.addWidget(self.edit_button)

    def on_text_changed(self):
        """文本变化时发出信号"""
        self.text_changed.emit(self.text_edit.text())

    def open_edit_dialog(self):
        """打开编辑对话框"""
        dialog = EditTableDialog(self)
        dialog.set_text(self.text_edit.text())

        if dialog.exec() == QDialog.DialogCode.Accepted:
            new_text = dialog.get_text()
            self.text_edit.setText(new_text)

    def set_text(self, text):
        self.text_edit.setText(text)

    def update_theme_style(self, is_dark):
        """更新LineEdit和按钮的主题样式"""
        if is_dark:
            self.text_edit.setStyleSheet("""
                LineEdit {
                    border-radius: 4px;
                    padding: 4px 8px;
                    font-size: 13px;
                    background-color: #3a3a3a;
                    color: #e0e0e0;
                    border: 1px solid #555555;
                }
                LineEdit:hover {
                    background-color: #444444;
                }
                LineEdit:focus {
                    border: 2px solid #1976d2;
                }
            """)
            self.edit_button.setStyleSheet("""
                PushButton {
                    border-radius: 4px;
                    padding: 2px;
                    background-color: rgba(255, 255, 255, 10);
                }
                PushButton:hover {
                    background-color: rgba(255, 255, 255, 20);
                }
            """)
        else:
            self.text_edit.setStyleSheet("""
                LineEdit {
                    border-radius: 4px;
                    padding: 4px 8px;
                    font-size: 13px;
                    background-color: white;
                    color: #424242;
                    border: 1px solid #e0e0e0;
                }
                LineEdit:hover {
                    background-color: #f5f5f5;
                }
                LineEdit:focus {
                    border: 2px solid #1976d2;
                }
            """)
            self.edit_button.setStyleSheet("""
                PushButton {
                    border-radius: 4px;
                    padding: 2px;
                    background-color: rgba(0, 0, 0, 10);
                }
                PushButton:hover {
                    background-color: rgba(0, 0, 0, 20);
                }
            """)

    def get_text(self):
        return self.text_edit.text()

    def set_message_type(self, message_type):
        """设置消息类型并更新占位符"""
        self._message_type = message_type
        self.update_placeholder_text()

    def update_placeholder_text(self):
        """根据消息类型更新占位符文本"""
        if self._message_type == 1:  # 文本消息
            self.text_edit.setPlaceholderText("请输入文本消息")
        elif self._message_type == 3:  # 公众号URL
            self.text_edit.setPlaceholderText("请输入公众号URL")
        else:  # 文件或其他类型
            self.text_edit.setPlaceholderText("")  # 文件类型不需要占位符


class FileSelectorCell(QWidget):
    """文件选择器单元格组件"""

    file_selected = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)  # 与LineEdit组件保持一致
        layout.setSpacing(8)

        # 创建文件选择器 - 设置固定高度撑满单元格
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from file_selector import FileSelectorWidget
        self.file_selector = FileSelectorWidget(self, show_preview=False)
        self.file_selector.fileSelected.connect(self.on_file_selected)

        # 设置文件选择器高度与LineEdit一致
        self.file_selector.setFixedHeight(27)

        # 优化文件选择器内部布局（如果支持）
        if hasattr(self.file_selector, 'file_path_edit'):
            self.file_selector.file_path_edit.setFixedHeight(27)
            self.file_selector.file_path_edit.setStyleSheet("""
                LineEdit {
                    border-radius: 4px;
                    padding: 4px 8px;
                    font-size: 13px;
                }
            """)

        layout.addWidget(self.file_selector)

    def on_file_selected(self, file_path):
        """文件选择回调"""
        self.file_selected.emit(file_path)

    def get_file_path(self):
        return self.file_selector.getSelectedFile()

    def set_file_path(self, file_path):
        self.file_selector.setSelectedFile(file_path)


class MessageTypeComboBox(ComboBox):
    """消息类型下拉框"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_items()

    def init_items(self):
        """初始化选项"""
        self.addItem("文本消息")
        self.addItem("文件(图片/视频/文件)")
        self.addItem("公众号URL")

        # 设置当前索引为0（文本消息）
        self.setCurrentIndex(0)


class DeleteButtonWidget(QWidget):
    """删除按钮组件"""

    delete_requested = pyqtSignal(int)  # 发送行号信号

    def __init__(self, row, parent=None):
        super().__init__(parent)
        self.row = row
        self.init_ui()

    def init_ui(self):
        """初始化UI"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # 创建删除按钮
        self.delete_button = PushButton(self)
        self.delete_button.setIcon(FluentIcon.DELETE)
        self.delete_button.setFixedSize(24, 24)  # 小尺寸按钮
        self.delete_button.setToolTip("删除此行")
        self.delete_button.clicked.connect(self.on_delete_clicked)

        # 设置按钮样式 - 扁平化设计
        self.delete_button.setStyleSheet("""
            PushButton {
                border-radius: 4px;
                padding: 2px;
                background-color: transparent;
                border: 1px solid transparent;
            }
            PushButton:hover {
                background-color: rgba(244, 67, 54, 20);
                border: 1px solid rgba(244, 67, 54, 100);
            }
            PushButton:pressed {
                background-color: rgba(244, 67, 54, 40);
            }
        """)

        layout.addWidget(self.delete_button)

    def on_delete_clicked(self):
        """删除按钮点击处理"""
        self.delete_requested.emit(self.row)

    def set_row(self, row):
        """更新行号"""
        self.row = row

    def update_theme_style(self, is_dark):
        """更新主题样式"""
        if is_dark:
            self.delete_button.setStyleSheet("""
                PushButton {
                    border-radius: 4px;
                    padding: 2px;
                    background-color: transparent;
                    border: 1px solid transparent;
                }
                PushButton:hover {
                    background-color: rgba(244, 67, 54, 30);
                    border: 1px solid rgba(244, 67, 54, 150);
                }
                PushButton:pressed {
                    background-color: rgba(244, 67, 54, 50);
                }
            """)
        else:
            self.delete_button.setStyleSheet("""
                PushButton {
                    border-radius: 4px;
                    padding: 2px;
                    background-color: transparent;
                    border: 1px solid transparent;
                }
                PushButton:hover {
                    background-color: rgba(244, 67, 54, 20);
                    border: 1px solid rgba(244, 67, 54, 100);
                }
                PushButton:pressed {
                    background-color: rgba(244, 67, 54, 40);
                }
            """)


class EditTableWidget(QWidget):
    """编辑表格组件"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.row_count = 1  # 默认1行
        self._last_theme = None  # 记录上次主题状态
        self.init_ui()
        self.init_table()
        self.setup_theme_system()

    def init_ui(self):
        """初始化UI"""
        # 创建主布局
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(12, 12, 12, 12)  # 增加外围边距，让整体有呼吸空间

        # 创建表格
        self.table_widget = TableWidget(self)
        self.table_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        # 设置表格样式 - 使用动态主题
        self.apply_theme_stylesheet()

        # 设置表格列
        self.table_widget.setColumnCount(4)
        self.table_widget.setHorizontalHeaderLabels(["消息类型", "消息内容", "带称呼", "删除"])

        # 设置列宽策略
        header = self.table_widget.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)  # 消息类型列固定宽度
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # 消息内容列自适应
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)  # 带称呼列固定宽度
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)  # 删除列固定宽度
        
        self.table_widget.setColumnWidth(0, 180)  # 消息类型列宽160px
        self.table_widget.setColumnWidth(2, 80)   # 带称呼列宽80px
        self.table_widget.setColumnWidth(3, 50)   # 删除列宽50px（紧凑设计）

        # 设置表格属性
        self.table_widget.setAlternatingRowColors(True)  # 交替行颜色
        self.table_widget.setShowGrid(False)  # 隐藏网格线，更现代的设计
        self.table_widget.setWordWrap(False)  # 不自动换行

        main_layout.addWidget(self.table_widget)

        # 创建底部按钮区 - 优化间距和样式
        bottom_layout = QHBoxLayout()
        bottom_layout.setContentsMargins(0, 12, 0, 0)  # 顶部增加12px间距
        bottom_layout.addStretch()

        self.add_row_button = PushButton("＋ 添加新行", self)
        self.add_row_button.clicked.connect(self.add_new_row)

        # 设置按钮样式
        self.add_row_button.setStyleSheet("""
            PushButton {
                background-color: #1976d2;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 6px;
                font-size: 13px;
                font-weight: 500;
            }
            PushButton:hover {
                background-color: #1565c0;
            }
            PushButton:pressed {
                background-color: #0d47a1;
            }
        """)

        bottom_layout.addWidget(self.add_row_button)

        main_layout.addLayout(bottom_layout)

    def setup_theme_system(self):
        """设置主题系统"""
        # 应用初始主题
        self.apply_theme_stylesheet()
        self.update_component_styles()

        # 设置主题变化监听器
        self.theme_timer = QTimer(self)
        self.theme_timer.timeout.connect(self.check_theme_change)
        self.theme_timer.start(500)  # 每500ms检查一次主题变化

    def apply_theme_stylesheet(self):
        """应用当前主题的样式表"""
        if isDarkTheme():
            self.apply_dark_theme()
        else:
            self.apply_light_theme()

    def check_theme_change(self):
        """检查主题是否发生变化"""
        current_theme = isDarkTheme()
        if not hasattr(self, '_last_theme_state'):
            self._last_theme_state = current_theme
        elif self._last_theme_state != current_theme:
            self._last_theme_state = current_theme
            self.apply_theme_stylesheet()
            self.update_component_styles()

    def setup_theme_system(self):
        """设置主题系统"""
        # 应用初始主题
        self.apply_theme_stylesheet()
        self.update_component_styles()

        # 设置主题变化监听器
        # self.theme_timer = QTimer(self)
        # self.theme_timer.timeout.connect(self.check_theme_change)
        # self.theme_timer.start(500)  # 每500ms检查一次主题变化

    def apply_theme_stylesheet(self):
        """应用当前主题的样式表"""
        if isDarkTheme():
            self.apply_dark_theme()
        else:
            self.apply_light_theme()

    def check_theme_change(self):
        """检查主题是否发生变化"""
        current_theme = isDarkTheme()
        if not hasattr(self, '_last_theme_state'):
            self._last_theme_state = current_theme
        elif self._last_theme_state != current_theme:
            self._last_theme_state = current_theme
            self.apply_theme_stylesheet()
            self.update_component_styles()

    def apply_light_theme(self):
        """应用亮色主题 - 优化视觉层次和舒适度"""
        self.table_widget.setStyleSheet("""
            TableWidget {
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                background-color: #ffffff;
                alternate-background-color: #f8f9fa;
                gridline-color: #e8e8e8;
                font-size: 13px;
                color: #212121;
                selection-background-color: #e3f2fd;
                selection-color: #1976d2;
            }
            TableWidget::item {
                padding: 6px 8px;
                border: none;
                color: #424242;
                background-color: transparent;
            }
            TableWidget::item:selected {
                background-color: #e3f2fd;
                color: #1976d2;
                border-radius: 4px;
            }
            TableWidget::item:hover {
                background-color: rgba(25, 118, 210, 15);
                border-radius: 4px;
            }
            TableWidget::item:focus {
                outline: 1px solid #1976d2;
                outline-offset: -1px;
            }
            QHeaderView::section {
                background-color: #f5f5f5;
                border: none;
                border-right: 1px solid #e0e0e0;
                border-bottom: 2px solid #bdbdbd;
                padding: 5px 12px;
                font-weight: 600;
                font-size: 14px;
                color: #424242;
                border-radius: 0px;
            }
            QHeaderView::section:hover {
                background-color: #eeeeee;
            }
            QHeaderView::section:pressed {
                background-color: #e0e0e0;
            }
            QHeaderView::section:first {
                border-top-left-radius: 8px;
            }
            QHeaderView::section:last {
                border-top-right-radius: 8px;
            }
            QScrollBar:vertical {
                background-color: #f0f0f0;
                width: 12px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background-color: #bdbdbd;
                border-radius: 6px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #9e9e9e;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                border: none;
                background: none;
            }
        """)

    def apply_dark_theme(self):
        """应用暗色主题 - 温润灰系护眼设计"""
        self.table_widget.setStyleSheet("""
            TableWidget {
                border: 1px solid #444444;
                border-radius: 8px;
                background-color: #2b2b2b;
                alternate-background-color: #252525;
                gridline-color: #3a3a3a;
                font-size: 13px;
                color: #e0e0e0;
                selection-background-color: #404040;
                selection-color: #e8e8e8;
            }
            TableWidget::item {
                padding: 6px 8px;
                border: none;
                color: #e0e0e0;
                background-color: transparent;
            }
            TableWidget::item:selected {
                background-color: #404040;
                color: #e8e8e8;
                border-radius: 4px;
            }
            TableWidget::item:hover {
                background-color: rgba(64, 64, 64, 50);
                border-radius: 4px;
            }
            TableWidget::item:focus {
                outline: 1px solid #606060;
                outline-offset: -1px;
            }
            QHeaderView::section {
                background-color: #333333;
                border: none;
                border-right: 1px solid #444444;
                border-bottom: 2px solid #505050;
                padding: 5px 12px;
                font-weight: 600;
                font-size: 14px;
                color: #d0d0d0;
                border-radius: 0px;
            }
            QHeaderView::section:hover {
                background-color: #3a3a3a;
            }
            QHeaderView::section:pressed {
                background-color: #2a2a2a;
            }
            QHeaderView::section:first {
                border-top-left-radius: 8px;
            }
            QHeaderView::section:last {
                border-top-right-radius: 8px;
            }
            QScrollBar:vertical {
                background-color: #2a2a2a;
                width: 12px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background-color: #555555;
                border-radius: 6px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #666666;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                border: none;
                background: none;
            }
        """)

    def update_component_styles(self):
        """更新所有组件的主题样式"""
        is_dark = isDarkTheme()

        # 更新添加按钮样式
        self.update_button_theme(is_dark)

        # 更新所有行的组件
        for row in range(self.table_widget.rowCount()):
            # 更新ComboBox
            combo = self.table_widget.cellWidget(row, 0)
            if combo:
                self.update_combo_theme(combo, is_dark)

            # 更新内容组件
            content_widget = self.table_widget.cellWidget(row, 1)
            if isinstance(content_widget, LineEditWithIcon):
                content_widget.update_theme_style(is_dark)
            elif isinstance(content_widget, FileSelectorCell):
                content_widget.update_theme_style(is_dark)

            # 更新删除按钮
            delete_widget = self.table_widget.cellWidget(row, 3)
            if isinstance(delete_widget, DeleteButtonWidget):
                delete_widget.update_theme_style(is_dark)

    def update_button_theme(self, is_dark):
        """更新按钮主题"""
        if is_dark:
            self.add_row_button.setStyleSheet("""
                PushButton {
                    background-color: #1976d2;
                    color: #ffffff;
                    border: none;
                    padding: 8px 16px;
                    border-radius: 6px;
                    font-size: 13px;
                    font-weight: 500;
                }
                PushButton:hover {
                    background-color: #1565c0;
                }
                PushButton:pressed {
                    background-color: #0d47a1;
                }
            """)
        else:
            self.add_row_button.setStyleSheet("""
                PushButton {
                    background-color: #1976d2;
                    color: #ffffff;
                    border: none;
                    padding: 8px 16px;
                    border-radius: 6px;
                    font-size: 13px;
                    font-weight: 500;
                }
                PushButton:hover {
                    background-color: #1565c0;
                }
                PushButton:pressed {
                    background-color: #0d47a1;
                }
            """)

    def update_combo_theme(self, combo, is_dark):
        """更新下拉框主题"""
        if is_dark:
            combo.setStyleSheet("""
                ComboBox {
                    border-radius: 4px;
                    padding: 4px 8px;
                    font-size: 13px;
                    background-color: #3a3a3a;
                    color: #e0e0e0;
                    border: 1px solid #555555;
                }
                ComboBox:hover {
                    background-color: #444444;
                }
                ComboBox:pressed {
                    background-color: #2a2a2a;
                }
                ComboBox::drop-down {
                    border: none;
                    width: 20px;
                }
                ComboBox::down-arrow {
                    image: none;
                }
            """)
        else:
            combo.setStyleSheet("""
                ComboBox {
                    border-radius: 4px;
                    padding: 4px 8px;
                    font-size: 13px;
                    background-color: #ffffff;
                    color: #424242;
                    border: 1px solid #e0e0e0;
                }
                ComboBox:hover {
                    background-color: #f5f5f5;
                }
                ComboBox:pressed {
                    background-color: #e0e0e0;
                }
                ComboBox::drop-down {
                    border: none;
                    width: 20px;
                }
                ComboBox::down-arrow {
                    image: none;
                }
            """)

    def init_table(self):
        """初始化表格数据"""
        self.table_widget.setRowCount(self.row_count)

        for row in range(self.row_count):
            self.setup_row(row)

    def setup_row(self, row):
        """设置单行组件"""
        # 消息类型下拉框 - 优化高度和样式
        type_combo = MessageTypeComboBox()
        type_combo.currentIndexChanged.connect(lambda: self.on_message_type_changed(row))

        # 设置下拉框高度与整体布局协调
        type_combo.setFixedHeight(27)
        type_combo.setStyleSheet("""
            ComboBox {
                border-radius: 4px;
                padding: 4px 8px;
                font-size: 13px;
            }
        """)

        # 消息内容组件 - 默认为LineEdit
        content_widget = LineEditWithIcon()
        content_widget.set_text("")

        # 带称呼复选框 - 居中显示
        salutation_check = CheckBox("带称呼")
        salutation_check.setChecked(False)

        # 创建居中容器
        check_container = QWidget()
        check_layout = QHBoxLayout(check_container)
        check_layout.setContentsMargins(0, 0, 0, 0)
        check_layout.setSpacing(0)
        check_layout.addWidget(salutation_check, 0, Qt.AlignmentFlag.AlignCenter)
        check_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # 删除按钮
        delete_button = DeleteButtonWidget(row)
        delete_button.delete_requested.connect(self.on_delete_row)

        # 设置表格单元格
        self.table_widget.setCellWidget(row, 0, type_combo)
        self.table_widget.setCellWidget(row, 1, content_widget)
        self.table_widget.setCellWidget(row, 2, check_container)
        self.table_widget.setCellWidget(row, 3, delete_button)

        # 设置行高
        self.table_widget.setRowHeight(row, 35)

    def on_message_type_changed(self, row):
        """消息类型变化处理"""
        # 获取当前行的组件
        type_combo = self.table_widget.cellWidget(row, 0)
        check_container = self.table_widget.cellWidget(row, 2)
        salutation_check = check_container.findChild(CheckBox)  # 从容器中找到CheckBox

        # 获取当前消息类型（使用索引判断）
        message_type = type_combo.currentIndex() + 1  # 索引0对应类型1，索引1对应类型2，索引2对应类型3

        # 保存当前内容
        current_content_widget = self.table_widget.cellWidget(row, 1)
        current_text = ""

        if isinstance(current_content_widget, LineEditWithIcon):
            current_text = current_content_widget.get_text()
        elif isinstance(current_content_widget, FileSelectorCell):
            current_text = current_content_widget.get_file_path()

        # 根据消息类型切换组件
        if message_type == 1:  # 文本消息
            new_content_widget = LineEditWithIcon()
            new_content_widget.set_message_type(1)  # 设置消息类型为文本消息
            new_content_widget.set_text(current_text)
            salutation_check.setVisible(True)

        elif message_type == 2:  # 文件
            new_content_widget = FileSelectorCell()
            if current_text:
                new_content_widget.set_file_path(current_text)
            salutation_check.setVisible(False)

        elif message_type == 3:  # 公众号URL
            new_content_widget = LineEditWithIcon()
            new_content_widget.set_message_type(3)  # 设置消息类型为公众号URL
            new_content_widget.set_text(current_text)
            salutation_check.setVisible(False)

        # 更新组件
        self.table_widget.setCellWidget(row, 1, new_content_widget)

    def add_new_row(self):
        """添加新行"""
        current_row = self.table_widget.rowCount()
        self.table_widget.insertRow(current_row)
        self.setup_row(current_row)

    def on_delete_row(self, row):
        """删除行处理"""
        # 确认删除操作
        if self.table_widget.rowCount() <= 1:
            # 保留至少一行
            return

        # 删除指定行
        self.table_widget.removeRow(row)

        # 更新后续行的行号引用
        for i in range(row, self.table_widget.rowCount()):
            delete_widget = self.table_widget.cellWidget(i, 3)
            if isinstance(delete_widget, DeleteButtonWidget):
                delete_widget.set_row(i)

    def get_table_data(self):
        """获取表格数据"""
        data = []

        for row in range(self.table_widget.rowCount()):
            row_data = {}

            # 获取消息类型
            type_combo = self.table_widget.cellWidget(row, 0)
            row_data['message_type'] = type_combo.currentIndex() + 1  # 索引+1作为类型值
            row_data['message_type_text'] = type_combo.currentText()

            # 获取消息内容
            content_widget = self.table_widget.cellWidget(row, 1)
            if isinstance(content_widget, LineEditWithIcon):
                row_data['content'] = content_widget.get_text()
            elif isinstance(content_widget, FileSelectorCell):
                row_data['content'] = content_widget.get_file_path()

            # 获取带称呼状态
            check_container = self.table_widget.cellWidget(row, 2)
            salutation_check = check_container.findChild(CheckBox)  # 从容器中找到CheckBox
            row_data['with_salutation'] = salutation_check.isChecked() if salutation_check and salutation_check.isVisible() else False

            data.append(row_data)

        return data

    def set_table_data(self, data):
        """设置表格数据"""
        self.table_widget.setRowCount(len(data))

        for row, row_data in enumerate(data):
            self.setup_row(row)

            # 设置消息类型
            type_combo = self.table_widget.cellWidget(row, 0)
            message_type = row_data.get('message_type', 1)
            # 类型值1-3对应索引0-2
            type_combo.setCurrentIndex(message_type - 1)

            # 设置消息内容
            content_widget = self.table_widget.cellWidget(row, 1)
            content = row_data.get('content', '')

            if isinstance(content_widget, LineEditWithIcon):
                content_widget.set_text(content)
            elif isinstance(content_widget, FileSelectorCell):
                content_widget.set_file_path(content)

            # 设置带称呼
            check_container = self.table_widget.cellWidget(row, 2)
            salutation_check = check_container.findChild(CheckBox)  # 从容器中找到CheckBox
            if salutation_check:
                with_salutation = row_data.get('with_salutation', False)
                salutation_check.setChecked(with_salutation)


if __name__ == "__main__":
    import sys
    import os
    from PySide6.QtWidgets import QApplication

    app = QApplication(sys.argv)

    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
    # 初始化主题
    from config import cfg
    setTheme(cfg.themeMode.value)

    # 测试组件
    widget = EditTableWidget()
    widget.resize(800, 600)
    widget.show()

    sys.exit(app.exec())