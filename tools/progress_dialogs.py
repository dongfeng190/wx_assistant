from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QVBoxLayout

from qfluentwidgets import (MessageBoxBase, SubtitleLabel, BodyLabel, 
                           IndeterminateProgressBar, ProgressBar)


class FetchProgressBox(MessageBoxBase):
    """通用获取进度框（不确定进度）"""
    
    def __init__(self, title: str, content: str, parent=None):
        super().__init__(parent=parent)
        self.titleLabel = SubtitleLabel(title, self.widget)
        self.contentLabel = BodyLabel(content, self.widget)
        self.progressBar = IndeterminateProgressBar(self.widget, start=True)
        
        # 设置进度条样式 - 更美观的动画效果
        self.progressBar.setFixedHeight(8)
        self.progressBar.setStyleSheet("""
            IndeterminateProgressBar {
                background-color: rgba(0, 0, 0, 0.1);
                border-radius: 4px;
            }
            IndeterminateProgressBar::chunk {
                background-color: #0078d4;
                border-radius: 4px;
            }
        """)
        
        # 关键：先设置主要内容布局，再设置按钮区域布局
        self.setup_main_content_layout()
        self.setup_progress_in_button_area()
        
        # 设置窗口大小 - 增加高度以适应进度条显示
        self.widget.setFixedSize(400, 240)
    
    def setup_main_content_layout(self):
        """设置主要内容区域布局"""
        # 清空viewLayout中的现有内容
        while self.viewLayout.count():
            child = self.viewLayout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        # 添加标题和内容到viewLayout
        self.viewLayout.addWidget(self.titleLabel)
        self.viewLayout.addSpacing(10)
        self.viewLayout.addWidget(self.contentLabel)
        self.viewLayout.addStretch()  # 添加弹性空间撑开内容

    def setup_progress_in_button_area(self):
        """在按钮区域设置进度条"""
        # 隐藏原有按钮
        self.yesButton.hide()
        self.cancelButton.hide()
        
        # 清空buttonLayout
        while self.buttonLayout.count():
            child = self.buttonLayout.takeAt(0)
            if child.widget():
                child.widget().hide()
        
        # 将进度条添加到buttonLayout中
        self.buttonLayout.addWidget(self.progressBar)
        
        # 调整buttonGroup高度以适应进度条
        self.buttonGroup.setFixedHeight(50)  # 稍微增加高度，让进度条显示更舒适
        
        # 设置进度条在buttonGroup中的边距
        self.buttonLayout.setContentsMargins(24, 15, 24, 15)  # 增加上下边距，让进度条显示更舒适


class SaveProgressBox(MessageBoxBase):
    """通用保存进度框（确定进度）"""
    
    def __init__(self, title: str, content: str, total_items: int, parent=None):
        super().__init__(parent=parent)
        self.titleLabel = SubtitleLabel(title, self.widget)
        self.contentLabel = BodyLabel(content, self.widget)
        self.progressBar = ProgressBar(self.widget)
        self.progressLabel = BodyLabel("准备开始...", self.widget)
        
        # 设置进度条属性
        self.progressBar.setFixedHeight(8)
        self.progressBar.setStyleSheet("""
            IndeterminateProgressBar {
                background-color: rgba(0, 0, 0, 0.1);
                border-radius: 4px;
            }
            IndeterminateProgressBar::chunk {
                background-color: #0078d4;
                border-radius: 4px;
            }
        """)
        self.total_items = total_items
        self.progressBar.setRange(0, total_items)
        self.progressBar.setValue(0)
        self.progressLabel.setAlignment(Qt.AlignCenter)
        
        # 关键：先设置主要内容布局，再设置按钮区域布局
        self.setup_main_content_layout()
        self.setup_progress_in_button_area()
        
        # 设置窗口大小
        self.widget.setFixedSize(450, 260)
    
    def setup_main_content_layout(self):
        """设置主要内容区域布局"""
        # 清空viewLayout中的现有内容
        while self.viewLayout.count():
            child = self.viewLayout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        # 添加标题和内容到viewLayout
        self.viewLayout.addWidget(self.titleLabel)
        self.viewLayout.addSpacing(10)
        self.viewLayout.addWidget(self.contentLabel)
        self.viewLayout.addStretch()  # 添加弹性空间撑开内容
    
    def setup_progress_in_button_area(self):
        """在按钮区域设置进度条和标签"""
        # 隐藏原有按钮
        self.yesButton.hide()
        self.cancelButton.hide()
        
        # 清空buttonLayout
        while self.buttonLayout.count():
            child = self.buttonLayout.takeAt(0)
            if child.widget():
                child.widget().hide()
        
        # 创建垂直布局来放置进度条和标签
        progress_layout = QVBoxLayout()
        progress_layout.addWidget(self.progressBar)
        progress_layout.addWidget(self.progressLabel)
        progress_layout.setSpacing(5)
        progress_layout.setContentsMargins(0, 0, 0, 0)
        
        # 将进度布局添加到buttonLayout中
        self.buttonLayout.addLayout(progress_layout)
        
        # 调整buttonGroup高度以适应进度条和标签
        self.buttonGroup.setFixedHeight(60)  # 比原来的81px更矮，但比获取框高一些
        
        # 设置进度条在buttonGroup中的边距
        self.buttonLayout.setContentsMargins(24, 10, 24, 10)  # 上下边距减小
    
    def update_progress(self, current: int, total: int):
        """更新进度"""
        self.progressBar.setValue(current)
        percentage = int((current / total) * 100) if total > 0 else 0
        self.progressLabel.setText(f"进度: {current}/{total} ({percentage}%)")
        
        # 完成时自动关闭
        if current >= total:
            QTimer.singleShot(800, self.accept)