# coding:utf-8
"""
自定义SplashScreen类 - 基于qfluentwidgets
提供应用程序启动时的加载界面，支持进度显示和状态更新
"""

from PySide6.QtCore import Qt, QTimer, QSize, Signal, QPoint
from PySide6.QtGui import QIcon, QPainter, QFont, QColor
from PySide6.QtWidgets import QApplication
from qfluentwidgets import SplashScreen


class CustomSplashScreen(SplashScreen):
    """自定义启动屏幕类"""
    
    # 定义信号
    progress_updated = Signal(int, str)  # 进度值，状态文本
    
    def __init__(self, icon=None, parent=None):
        """
        初始化启动屏幕
        
        Args:
            icon: 应用程序图标
            parent: 父窗口
        """
        # 使用应用程序图标或默认图标
        if icon is None:
            icon = QIcon(':/qfluentwidgets/images/logo.png')
        
        super().__init__(icon, parent)
        
        # 设置图标大小
        self.setIconSize(QSize(120, 120))
        
        # 设置窗口属性
        self.setWindowFlag(Qt.WindowStaysOnTopHint)
        self.setWindowModality(Qt.ApplicationModal)
        
        # 初始化属性
        self._progress = 0
        self._status_text = "正在启动..."
        self._title_text = "微信自动化营销助手"
        self._version_text = "v1.0.0"
        
        # 连接信号
        self.progress_updated.connect(self._on_progress_updated)
    
    def paintEvent(self, event):
        """自定义绘制事件"""
        super().paintEvent(event)
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # 获取窗口大小
        width = self.width()
        height = self.height()
        
        # 设置字体
        title_font = QFont("Microsoft YaHei", 16, QFont.Bold)
        status_font = QFont("Microsoft YaHei", 12)
        progress_font = QFont("Microsoft YaHei", 10)
        
        # 绘制标题
        painter.setFont(title_font)
        painter.setPen(QColor("#333333"))
        title_rect = self.rect()
        title_rect.adjust(0, height // 2 + 60, 0, 0)  # 在图标下方
        painter.drawText(title_rect, Qt.AlignHCenter | Qt.AlignTop, self._title_text)
        
        # 绘制版本信息
        painter.setFont(progress_font)
        painter.setPen(QColor("#666666"))
        version_rect = self.rect()
        version_rect.adjust(0, height // 2 + 90, 0, 0)
        painter.drawText(version_rect, Qt.AlignHCenter | Qt.AlignTop, self._version_text)
        
        # 绘制状态文本
        painter.setFont(status_font)
        painter.setPen(QColor("#555555"))
        status_rect = self.rect()
        status_rect.adjust(0, height - 100, 0, -40)
        painter.drawText(status_rect, Qt.AlignHCenter | Qt.AlignVCenter, self._status_text)
        
        # 绘制进度文本
        painter.setFont(progress_font)
        painter.setPen(QColor("#777777"))
        progress_rect = self.rect()
        progress_rect.adjust(0, height - 40, 0, -10)
        painter.drawText(progress_rect, Qt.AlignHCenter | Qt.AlignVCenter, f"{self._progress}%")
        
        painter.end()
    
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
        
        # 发射信号（线程安全）
        self.progress_updated.emit(self._progress, self._status_text)
        
        # 重绘界面
        self.update()
        
        # 自动关闭（当进度达到100%）
        if progress >= 100:
            QTimer.singleShot(500, self.finish)
    
    def _on_progress_updated(self, progress, status_text):
        """处理进度更新信号"""
        # 这里可以添加额外的逻辑
        pass
    
    def finish_with_delay(self, delay=1000):
        """
        延迟关闭启动屏幕
        
        Args:
            delay: 延迟时间（毫秒）
        """
        QTimer.singleShot(delay, self.finish)
    
    def set_version(self, version):
        """设置版本信息"""
        self._version_text = f"v{version}"
        self.update()
    
    def set_title(self, title):
        """设置标题文本"""
        self._title_text = title
        self.update()
    
    def set_icon_size(self, size):
        """设置图标大小"""
        self.setIconSize(QSize(size, size))


class SplashScreenManager:
    """启动屏幕管理器 - 单例模式"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, 'initialized'):
            self.splash_screen = None
            self.initialized = True
    
    def create_splash_screen(self, icon=None, parent=None):
        """创建启动屏幕"""
        if self.splash_screen is None:
            self.splash_screen = CustomSplashScreen(icon, parent)
        return self.splash_screen
    
    def get_splash_screen(self):
        """获取当前启动屏幕实例"""
        return self.splash_screen
    
    def close_splash_screen(self):
        """关闭启动屏幕"""
        if self.splash_screen:
            self.splash_screen.finish()
            self.splash_screen = None
    
    def update_progress(self, progress, status_text=""):
        """更新启动屏幕进度"""
        if self.splash_screen:
            self.splash_screen.update_progress(progress, status_text)


# 全局实例
splash_manager = SplashScreenManager()