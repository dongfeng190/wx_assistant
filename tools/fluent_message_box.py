# coding:utf-8
"""
基于qfluentwidgets的统一消息提示框 - 最终优化版本
使用Qt原生方式集成SVG图标，提供更好的显示效果和兼容性
"""

import sys
import os
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QPixmap, QIcon
from PySide6.QtWidgets import QLabel, QHBoxLayout, QWidget, QApplication
from qfluentwidgets import (FluentWindow, Dialog, MessageBox, InfoBarIcon, MessageBoxBase, 
                           PrimaryPushButton, PushButton, BodyLabel, SubtitleLabel, ImageLabel)


class FluentMessageBox:
    """基于qfluentwidgets的统一消息提示框类"""
    
    # SVG图标路径映射
    ICON_PATHS = {
        "info": "resource/info.svg",
        "success": "resource/success.svg", 
        "warning": "resource/warning.svg",
        "error": "resource/error.svg",
        "confirm": "resource/confirm.svg"
    }
    
    @staticmethod
    def info(parent, title, content):
        """显示信息提示框"""
        return FluentMessageBox._show_message_box(parent, title, content, InfoBarIcon.INFORMATION)
    
    @staticmethod
    def success(parent, title, content):
        """显示成功提示框"""
        return FluentMessageBox._show_message_box(parent, title, content, InfoBarIcon.SUCCESS)
    
    @staticmethod
    def warning(parent, title, content):
        """显示警告提示框"""
        return FluentMessageBox._show_message_box(parent, title, content, InfoBarIcon.WARNING)
    
    @staticmethod
    def error(parent, title, content):
        """显示错误提示框"""
        return FluentMessageBox._show_message_box(parent, title, content, InfoBarIcon.ERROR)
    
    @staticmethod
    def confirm(parent, title, content):
        """显示确认对话框，返回True/False"""
        dialog = MessageBox(title, content, parent)
        dialog.setContentCopyable(True)
        
        # 设置按钮文本
        dialog.yesButton.setText('确定')
        dialog.cancelButton.setText('取消')
        
        result = dialog.exec()
        return result == 1  # 1表示用户点击了确定
    
    @staticmethod
    def _show_message_box(parent, title, content, icon_type):
        """内部方法：显示消息框"""
        dialog = MessageBox(title, content, parent)
        dialog.setContentCopyable(True)
        
        # 设置按钮文本
        dialog.yesButton.setText('确定')
        dialog.cancelButton.setText('关闭')
        
        # 根据图标类型设置不同的按钮可见性
        if icon_type in [InfoBarIcon.INFORMATION, InfoBarIcon.SUCCESS, InfoBarIcon.WARNING, InfoBarIcon.ERROR]:
            dialog.cancelButton.hide()  # 信息类对话框只显示确定按钮
        
        result = dialog.exec()
        return result == 1


class FluentDialog:
    """基于qfluentwidgets的Dialog组件封装 - 最终优化版本"""
    
    # SVG图标路径映射
    ICON_PATHS = {
        "info": "resource/info.svg",
        "success": "resource/success.svg", 
        "warning": "resource/warning.svg",
        "error": "resource/error.svg",
        "confirm": "resource/confirm.svg"
    }
    
    @staticmethod
    def show(parent, title, content):
        """显示基础对话框"""
        dialog = Dialog(title, content, parent)
        dialog.setContentCopyable(True)
        
        result = dialog.exec()
        return result == 1
    
    @staticmethod
    def info(parent, title, content):
        """信息对话框 - 使用SVG图标"""
        return FluentDialog._show_dialog_with_svg_icon_v2(parent, title, content, "info")
    
    @staticmethod
    def success(parent, title, content):
        """成功对话框 - 使用SVG图标"""
        return FluentDialog._show_dialog_with_svg_icon_v2(parent, title, content, "success")
    
    @staticmethod
    def warning(parent, title, content):
        """警告对话框 - 使用SVG图标"""
        return FluentDialog._show_dialog_with_svg_icon_v2(parent, title, content, "warning")
    
    @staticmethod
    def error(parent, title, content):
        """错误对话框 - 使用SVG图标"""
        return FluentDialog._show_dialog_with_svg_icon_v2(parent, title, content, "error")
    
    @staticmethod
    def _show_dialog_with_svg_icon_v2(parent, title, content, icon_type):
        """方案2：使用Qt原生图标系统显示SVG图标"""
        try:
            # 获取图标路径
            icon_path = FluentDialog.ICON_PATHS.get(icon_type)
            
            if icon_path and os.path.exists(icon_path):
                # 创建对话框
                dialog = Dialog(title, content, parent)
                dialog.cancelButton.hide()
                dialog.setContentCopyable(True)
                
                # 加载SVG图标
                icon = QIcon(icon_path)
                if not icon.isNull():
                    # 设置窗口图标
                    dialog.setWindowIcon(icon)
                    
                    # 尝试获取标题栏标签并设置图标
                    try:
                        # 查找标题标签（qfluentwidgets的内部实现）
                        title_label = None
                        for child in dialog.findChildren(QLabel):
                            if child.text() == title:
                                title_label = child
                                break
                        
                        if title_label:
                            # 创建带图标的标题
                            icon_size = QSize(20, 20)
                            pixmap = icon.pixmap(icon_size)
                            if not pixmap.isNull():
                                # 创建富文本标题
                                rich_title = f'<table><tr><td style="vertical-align:middle;"><img src="data:image/svg+xml;base64,{FluentDialog._svg_to_base64(icon_path)}" width="20" height="20"></td><td style="vertical-align:middle;">&nbsp;&nbsp;{title}</td></tr></table>'
                                title_label.setText(rich_title)
                    except Exception as e:
                        print(f"设置标题图标失败: {e}")
                
                result = dialog.exec()
                return result == 1
            else:
                # 回退到emoji方案
                print(f"SVG图标文件不存在: {icon_path}")
                return FluentDialog._show_dialog_with_icon_fallback(parent, title, content, icon_type)
                
        except Exception as e:
            print(f"SVG图标对话框显示失败: {e}")
            # 回退到emoji方案
            return FluentDialog._show_dialog_with_icon_fallback(parent, title, content, icon_type)
    
    @staticmethod
    def _show_dialog_with_icon_fallback(parent, title, content, icon_type):
        """回退方案：使用emoji图标"""
        emoji_map = {
            "info": "ℹ️",
            "success": "✅", 
            "warning": "⚠️",
            "error": "❌",
            "confirm": "❓"
        }
        emoji = emoji_map.get(icon_type, "ℹ️")
        dialog = Dialog(f"{emoji} {title}", content, parent)
        dialog.cancelButton.hide()
        dialog.setContentCopyable(True)
        result = dialog.exec()
        return result == 1

    @staticmethod
    def _show_dialog_with_icon(parent, title, content, icon_emoji):
        """内部方法：显示带图标的对话框（保持向后兼容）"""
        # 创建自定义对话框
        dialog = Dialog(f"{icon_emoji} {title}", content, parent)
        dialog.cancelButton.hide()
        dialog.setContentCopyable(True)
        
        result = dialog.exec()
        return result == 1
    
    @staticmethod
    def _svg_to_base64(svg_path):
        """将SVG文件转换为base64编码"""
        try:
            with open(svg_path, 'rb') as f:
                import base64
                return base64.b64encode(f.read()).decode('utf-8')
        except:
            return ""

    @staticmethod
    def _create_icon_title_widget(icon_path, title, parent=None):
        """创建包含图标和标题的自定义部件"""
        widget = QWidget(parent)
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        
        # 图标标签
        icon_label = ImageLabel(icon_path, widget)
        icon_label.setFixedSize(20, 20)
        icon_label.setAspectRatioMode(Qt.AspectRatioMode.KeepAspectRatio)
        
        # 标题标签
        title_label = QLabel(title, widget)
        title_label.setStyleSheet("font-weight: bold;")
        
        layout.addWidget(icon_label)
        layout.addWidget(title_label)
        layout.addStretch()
        
        return widget


class FluentConfirmDialog(MessageBoxBase):
    """自定义确认对话框"""
    
    def __init__(self, title, content, parent=None):
        super().__init__(parent)
        
        # 创建标题和内容标签
        self.titleLabel = SubtitleLabel(title, self)
        self.contentLabel = BodyLabel(content, self)
        
        # 设置内容标签属性
        self.contentLabel.setWordWrap(True)
        self.contentLabel.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        
        # 添加到布局
        self.viewLayout.addWidget(self.titleLabel)
        self.viewLayout.addWidget(self.contentLabel)
        self.viewLayout.addSpacing(10)
        
        # 设置按钮文本
        self.yesButton.setText('确定')
        self.cancelButton.setText('取消')
        
        # 设置最小宽度
        self.widget.setMinimumWidth(400)
        
    def exec(self):
        """执行对话框并返回结果"""
        return super().exec() == 1


class FluentInputDialog(MessageBoxBase):
    """自定义输入对话框"""
    
    def __init__(self, title, content, placeholder="", parent=None):
        super().__init__(parent)
        
        # 创建标题和内容标签
        self.titleLabel = SubtitleLabel(title, self)
        self.contentLabel = BodyLabel(content, self)
        
        # 创建输入框
        from qfluentwidgets import LineEdit
        self.inputLineEdit = LineEdit(self)
        self.inputLineEdit.setPlaceholderText(placeholder)
        self.inputLineEdit.setClearButtonEnabled(True)
        
        # 设置内容标签属性
        self.contentLabel.setWordWrap(True)
        
        # 添加到布局
        self.viewLayout.addWidget(self.titleLabel)
        self.viewLayout.addWidget(self.contentLabel)
        self.viewLayout.addWidget(self.inputLineEdit)
        self.viewLayout.addSpacing(10)
        
        # 设置按钮文本
        self.yesButton.setText('确定')
        self.cancelButton.setText('取消')
        
        # 设置最小宽度
        self.widget.setMinimumWidth(400)
        
        # 连接信号
        self.inputLineEdit.textChanged.connect(self._onTextChanged)
        self.yesButton.setEnabled(False)
        
    def _onTextChanged(self, text):
        """输入框文本变化处理"""
        self.yesButton.setEnabled(bool(text.strip()))
        
    def getText(self):
        """获取输入的文本"""
        return self.inputLineEdit.text().strip()
        
    def exec(self):
        """执行对话框并返回结果和文本"""
        result = super().exec() == 1
        return result, self.getText()


# 便捷的函数封装
def show_info(parent, title, content):
    """显示信息提示框"""
    return FluentMessageBox.info(parent, title, content)

def show_success(parent, title, content):
    """显示成功提示框"""
    return FluentMessageBox.success(parent, title, content)

def show_warning(parent, title, content):
    """显示警告提示框"""
    return FluentMessageBox.warning(parent, title, content)

def show_error(parent, title, content):
    """显示错误提示框"""
    return FluentMessageBox.error(parent, title, content)

def show_confirm(parent, title, content):
    """显示确认对话框"""
    return FluentMessageBox.confirm(parent, title, content)

def show_input(parent, title, content, placeholder=""):
    """显示输入对话框"""
    dialog = FluentInputDialog(title, content, placeholder, parent)
    return dialog.exec()
class MainWindow(FluentWindow):
    def __init__(self):
        super().__init__()
    
        self.hBoxLayout = QHBoxLayout(self)
        self.hBoxLayout.addWidget(self.picker, 0, Qt.AlignCenter)
        self.resize(500, 500)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    

    app.exec()