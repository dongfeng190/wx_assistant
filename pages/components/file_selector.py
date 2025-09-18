from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QFileDialog, QLabel
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFocusEvent, QMouseEvent
from qfluentwidgets import LineEdit, PushButton, PrimaryPushButton, ToolButton, FluentIcon as FI

class FileSelectorWidget(QWidget):
    """最佳文件选择组件 - 现代化设计"""

    fileSelected = Signal(str)  # 文件选择信号

    def __init__(self, parent=None, file_types="所有文件 (*.*)", show_preview=True):
        super().__init__(parent)
        self.file_types = file_types
        self.show_preview = show_preview
        self._selected_file = ""
        self.initUI()

    def initUI(self):
        """初始化UI - 现代化布局"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # 文件路径输入框 - 现代化设计
        self.file_path_edit = LineEdit()
        self.file_path_edit.setReadOnly(True)
        self.file_path_edit.setPlaceholderText("点击选择文件或拖拽文件到此处...")
        # self.file_path_edit.setClearButtonEnable(False)
        # self.file_path_edit.setTextMargins(8, 0, 8, 0)  # 内边距

        # 设置拖拽功能
        self.file_path_edit.setAcceptDrops(True)
        self.file_path_edit.dragEnterEvent = self.dragEnterEvent
        self.file_path_edit.dropEvent = self.dropEvent

        # 文件大小显示（可选）
        if self.show_preview:
            self.file_size_label = QLabel()
            self.file_size_label.setStyleSheet("color: #666; font-size: 12px;")
            self.file_size_label.hide()

        # 浏览按钮 - 使用主题色
        self.browse_button = PrimaryPushButton("浏览")
        self.browse_button.setFixedWidth(80)
        self.browse_button.setIcon(FI.FOLDER)
        self.browse_button.clicked.connect(self.selectFile)

        # 清除按钮 - 图标式
        self.clear_button = ToolButton(FI.CLOSE)
        self.clear_button.setFixedSize(28, 28)
        self.clear_button.clicked.connect(self.clearSelection)
        self.clear_button.hide()  # 初始隐藏

        # 添加到布局
        layout.addWidget(self.file_path_edit, 1)  # 占主要空间
        layout.addWidget(self.clear_button)
        layout.addWidget(self.browse_button)

        # 连接信号
        self.file_path_edit.textChanged.connect(self.onTextChanged)

    def dragEnterEvent(self, event):
        """拖拽进入事件"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.file_path_edit.setStyleSheet("background-color: #e3f2fd;")

    def dropEvent(self, event):
        """拖拽放下事件"""
        files = [u.toLocalFile() for u in event.mimeData().urls()]
        if files:
            self.setSelectedFile(files[0])
            self.file_path_edit.setStyleSheet("")

    def selectFile(self):
        """选择文件 - 增强版"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择文件",
            "",
            self.file_types,
            options=QFileDialog.Option.ReadOnly
        )

        if file_path:
            self.setSelectedFile(file_path)

    def setSelectedFile(self, file_path: str):
        """设置选中的文件 - 包含验证"""
        if not file_path:
            return

        self._selected_file = file_path
        self.file_path_edit.setText(file_path)
        self.fileSelected.emit(file_path)

        # 显示文件信息（如果启用）
        if self.show_preview:
            try:
                import os
                size = os.path.getsize(file_path)
                size_str = self.formatFileSize(size)
                self.file_size_label.setText(f"大小: {size_str}")
                self.file_size_label.show()
            except:
                pass

    def clearSelection(self):
        """清除选择"""
        self._selected_file = ""
        self.file_path_edit.clear()
        if self.show_preview:
            self.file_size_label.hide()

    def onTextChanged(self, text):
        """文本变化事件"""
        self.clear_button.setVisible(bool(text))

    def formatFileSize(self, size: int) -> str:
        """格式化文件大小"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"

    def getSelectedFile(self) -> str:
        """获取选中的文件路径"""
        return self._selected_file

    def setEnabled(self, enabled: bool):
        """设置启用状态"""
        super().setEnabled(enabled)
        self.file_path_edit.setEnabled(enabled)
        self.browse_button.setEnabled(enabled)
        self.clear_button.setEnabled(enabled and bool(self._selected_file))


class AdvancedFileSelectorWidget(QWidget):
    """高级文件选择组件 - 支持多文件和文件夹"""

    filesSelected = Signal(list)  # 多文件选择信号

    def __init__(self, parent=None, mode="file", multiple=False):
        super().__init__(parent)
        self.mode = mode  # file/folder
        self.multiple = multiple  # 是否多选
        self.selected_files = []
        self.initUI()

    def initUI(self):
        """初始化高级UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # 主要选择区域
        selector_layout = QHBoxLayout()
        selector_layout.setContentsMargins(0, 0, 0, 0)

        self.file_list_edit = LineEdit()
        self.file_list_edit.setReadOnly(True)
        self.file_list_edit.setPlaceholderText(f"点击选择{self.getModeText()}...")

        self.select_button = PrimaryPushButton(f"选择{self.getModeText()}")
        self.select_button.setFixedWidth(100)
        self.select_button.clicked.connect(self.selectFiles)

        selector_layout.addWidget(self.file_list_edit, 1)
        selector_layout.addWidget(self.select_button)

        layout.addLayout(selector_layout)

        # 文件数量提示
        self.count_label = QLabel()
        self.count_label.setStyleSheet("color: #666; font-size: 12px;")
        self.count_label.hide()
        layout.addWidget(self.count_label)

    def getModeText(self):
        """获取模式文本"""
        if self.mode == "folder":
            return "文件夹"
        return "文件"

    def selectFiles(self):
        """选择文件/文件夹"""
        if self.mode == "file":
            if self.multiple:
                files, _ = QFileDialog.getOpenFileNames(self, f"选择多个{self.getModeText()}", "", "所有文件 (*.*)")
            else:
                files, _ = QFileDialog.getOpenFileName(self, f"选择{self.getModeText()}", "", "所有文件 (*.*)")
                files = [files] if files else []
        else:  # folder
            folder = QFileDialog.getExistingDirectory(self, f"选择{self.getModeText()}")
            files = [folder] if folder else []

        if files:
            self.setSelectedFiles(files)

    def setSelectedFiles(self, files: list):
        """设置选中的文件列表"""
        self.selected_files = files

        # 显示文件列表
        if len(files) == 1:
            self.file_list_edit.setText(files[0])
        else:
            self.file_list_edit.setText(f"已选择 {len(files)} 个{self.getModeText()}")

        # 更新计数
        self.count_label.setText(f"共选择了 {len(files)} 个{self.getModeText()}")
        self.count_label.show()

        self.filesSelected.emit(files)

    def getSelectedFiles(self) -> list:
        """获取选中的文件列表"""
        return self.selected_files


# 使用示例
if __name__ == "__main__":
    import sys
    from PySide6.QtWidgets import QApplication, QVBoxLayout, QLabel, QWidget

    app = QApplication(sys.argv)

    window = QWidget()
    window.setWindowTitle("文件选择组件演示")
    window.resize(600, 400)

    layout = QVBoxLayout(window)
    layout.setSpacing(20)
    layout.setContentsMargins(20, 20, 20, 20)

    # 基础版本
    basic_label = QLabel("基础文件选择器：")
    basic_selector = FileSelectorWidget(
        file_types="图片文件 (*.jpg *.png *.gif);;所有文件 (*.*)",
        show_preview=False
    )

    # 高级版本
    advanced_label = QLabel("高级文件选择器（多文件）：")
    advanced_selector = AdvancedFileSelectorWidget(
        mode="file",
        multiple=True
    )

    layout.addWidget(basic_label)
    layout.addWidget(basic_selector)
    layout.addWidget(advanced_label)
    layout.addWidget(advanced_selector)
    layout.addStretch()

    # 连接信号
    basic_selector.fileSelected.connect(lambda f: print(f"基础选择器选中: {f}"))
    advanced_selector.filesSelected.connect(lambda files: print(f"高级选择器选中: {files}"))

    window.show()
    sys.exit(app.exec())