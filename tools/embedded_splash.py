# coding:utf-8
"""
内嵌式SplashScreen遮罩类
作为主窗口的遮罩层，提供无缝的加载体验
"""

from PySide6.QtCore import Qt, QTimer, Signal, QPropertyAnimation, QRect, QEasingCurve
from PySide6.QtGui import QPainter, QColor, QFont, QPixmap
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QProgressBar, QGraphicsOpacityEffect
from qfluentwidgets import ProgressRing, BodyLabel, StrongBodyLabel, ImageLabel


class EmbeddedSplashScreen(QWidget):
    """内嵌式启动屏幕遮罩"""
    
    # 定义信号
    progress_updated = Signal(int, str)  # 进度值，状态文本
    loading_completed = Signal()  # 加载完成信号
    
    def __init__(self, parent=None):
        """
        初始化内嵌式启动屏幕
        
        Args:
            parent: 父窗口（通常是主窗口的中央部件）
        """
        super().__init__(parent)
        
        # 设置遮罩属性
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("background-color: rgba(0, 0, 0, 210);")  # 半透明黑色背景
        
        # 初始化属性
        self._progress = 0
        self._status_text = "正在加载..."
        self._title_text = "微信自动化营销助手"
        self._version_text = "v1.0.0"
        self._is_loading_completed = False
        self._fade_animation = None
        
        # 设置窗口属性
        self.setWindowFlag(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, False)  # 阻止鼠标事件穿透
        
        # 确保SplashScreen作为顶层widget显示
        self.setAttribute(Qt.WA_DeleteOnClose, False)
        self.setFocusPolicy(Qt.NoFocus)
        
        # 创建UI
        self._setup_ui()
        
        # 连接信号
        self.progress_updated.connect(self._on_progress_updated)
        self.loading_completed.connect(self._on_loading_completed)
        
        # 初始时显示遮罩
        self.show()
    
    def _setup_ui(self):
        """设置UI界面"""
        # 创建主布局
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)
        layout.addSpacing(50)
        layout.setAlignment(Qt.AlignCenter)
        
        # 应用图标
        self.icon_label = ImageLabel(":/qfluentwidgets/images/logo.png")
        self.icon_label.setFixedSize(120, 120)
        self.icon_label.setScaledContents(True)
        layout.addWidget(self.icon_label, alignment=Qt.AlignCenter)
        
        # 应用标题
        self.title_label = StrongBodyLabel(self._title_text)
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            color: white;
            margin-top: 20px;
        """)
        layout.addWidget(self.title_label)
        
        # 版本信息
        self.version_label = BodyLabel(self._version_text)
        self.version_label.setAlignment(Qt.AlignCenter)
        self.version_label.setStyleSheet("""
            font-size: 14px;
            color: #cccccc;
            margin-bottom: 30px;
        """)
        layout.addWidget(self.version_label)
        
        # 加载动画容器
        animation_widget = QWidget()
        animation_widget.setFixedSize(200, 200)
        animation_layout = QVBoxLayout(animation_widget)
        animation_layout.setContentsMargins(0, 0, 0, 0)
        animation_layout.setAlignment(Qt.AlignCenter)
        
        # 进度环
        self.progress_ring = ProgressRing()
        self.progress_ring.setFixedSize(80, 80)
        self.progress_ring.setTextVisible(True)
        self.progress_ring.setValue(0)
        animation_layout.addWidget(self.progress_ring, alignment=Qt.AlignCenter)
        
        layout.addWidget(animation_widget)
        
        # 状态文本
        self.status_label = BodyLabel(self._status_text)
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("""
            font-size: 16px;
            color: #dddddd;
            margin-top: 20px;
        """)
        layout.addWidget(self.status_label)
        
        # 添加弹性空间
        layout.addStretch()
        
        # 创建透明效果（用于淡出动画）
        self.opacity_effect = QGraphicsOpacityEffect()
        self.opacity_effect.setOpacity(1.0)
        self.setGraphicsEffect(self.opacity_effect)
    
    def update_progress(self, progress, status_text=""):
        """
        更新进度和状态文本
        
        Args:
            progress: 进度值 (0-100)
            status_text: 状态文本
        """
        self._progress = max(0, min(100, progress))
        if status_text:
            self._status_text = status_text
        
        # 发射信号
        self.progress_updated.emit(self._progress, self._status_text)
        
        # 更新UI
        self.progress_ring.setValue(self._progress)
        self.status_label.setText(self._status_text)
        
        # 检查是否完成
        if progress >= 100 and not self._is_loading_completed:
            self._is_loading_completed = True
            self.loading_completed.emit()
    
    def _on_progress_updated(self, progress, status_text):
        """处理进度更新信号"""
        # 可以在这里添加额外的逻辑
        pass
    
    def _on_loading_completed(self):
        """处理加载完成信号"""
        # 延迟执行淡出动画
        QTimer.singleShot(500, self.start_fade_out)
    
    def start_fade_out(self):
        """开始淡出动画"""
        if self._fade_animation is None:
            self._fade_animation = QPropertyAnimation(self.opacity_effect, b"opacity")
            self._fade_animation.setDuration(500)  # 500ms淡出时间
            self._fade_animation.setStartValue(1.0)
            self._fade_animation.setEndValue(0.0)
            self._fade_animation.setEasingCurve(QEasingCurve.OutQuad)
            self._fade_animation.finished.connect(self.hide)
        
        self._fade_animation.start()
    
    def set_version(self, version):
        """设置版本信息"""
        self._version_text = f"v{version}"
        self.version_label.setText(self._version_text)
    
    def set_title(self, title):
        """设置标题文本"""
        self._title_text = title
        self.title_label.setText(self._title_text)
    
    def showEvent(self, event):
        """显示事件 - 确保遮罩覆盖整个父窗口"""
        super().showEvent(event)
        if self.parent():
            # 调整大小以覆盖父窗口的完整区域
            self._update_geometry()
    
    def resizeEvent(self, event):
        """大小调整事件 - 重新调整遮罩大小"""
        super().resizeEvent(event)
        if self.parent():
            # 调整大小以覆盖父窗口的完整区域
            self._update_geometry()
    
    def _update_geometry(self):
        """更新遮罩的几何形状以完全覆盖父窗口"""
        if self.parent():
            # 获取父窗口的大小和位置
            parent_rect = self.parent().rect()
            # 设置遮罩完全覆盖父窗口
            self.setGeometry(parent_rect)
            # 确保遮罩在父窗口的顶层
            self.raise_()
    
    def hideEvent(self, event):
        """隐藏事件 - 清理资源"""
        super().hideEvent(event)
        if self._fade_animation and self._fade_animation.state() == QPropertyAnimation.Running:
            self._fade_animation.stop()
    
    def force_close(self):
        """强制关闭（用于异常情况）"""
        self.hide()
        if self._fade_animation:
            self._fade_animation.stop()


class EmbeddedSplashManager:
    """内嵌式启动屏幕管理器 - 单例模式"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, 'initialized'):
            self.splash_screen = None
            self.parent_widget = None
            self.initialized = True
    
    def create_splash_screen(self, parent=None):
        """创建内嵌式启动屏幕"""
        if self.splash_screen is None and parent is not None:
            self.parent_widget = parent
            self.splash_screen = EmbeddedSplashScreen(parent)
        return self.splash_screen
    
    def get_splash_screen(self):
        """获取当前启动屏幕实例"""
        return self.splash_screen
    
    def update_progress(self, progress, status_text=""):
        """更新启动屏幕进度"""
        if self.splash_screen:
            self.splash_screen.update_progress(progress, status_text)
    
    def close_splash_screen(self):
        """关闭启动屏幕"""
        if self.splash_screen:
            self.splash_screen.force_close()
            self.splash_screen = None
    
    def is_splash_visible(self):
        """检查启动屏幕是否可见"""
        return self.splash_screen is not None and self.splash_screen.isVisible()


# 全局实例
embedded_splash_manager = EmbeddedSplashManager()