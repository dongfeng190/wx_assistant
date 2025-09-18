# coding:utf-8
"""
设置管理界面
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel
from PySide6.QtCore import Qt
from qfluentwidgets import (ScrollArea, StrongBodyLabel, isDarkTheme, setTheme, Theme,
                            OptionsSettingCard, SwitchSettingCard, SettingCardGroup,
                            ColorSettingCard, CustomColorSettingCard)
from qfluentwidgets import FluentIcon as FIF

from config import cfg
from tools.style_sheet import StyleSheet

class SettingsManager(ScrollArea):
    """ 设置管理界面 """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.setObjectName("settings-manager")
        self.setup_ui()
        self.applyStyleSheet()
        
    def applyStyleSheet(self):
        """ 应用样式表 """
        StyleSheet.SETTINGS_MANAGER.apply(self)
        
    def reloadStyleSheet(self):
        """ 重新加载样式表 """
        self.applyStyleSheet()
        
    def setup_ui(self):
        """ 设置UI """
        # 创建内部容器
        self.view = QWidget(self)
        self.view.setObjectName('view')
        
        # 创建布局
        layout = QVBoxLayout(self.view)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        layout.setAlignment(Qt.AlignTop)
        
        # 设置滚动区域
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setWidget(self.view)
        self.setWidgetResizable(True)
        
        # 标题
        title_label = StrongBodyLabel("设置", self.view)
        title_label.setObjectName('titleLabel')
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # 主题设置组
        self.theme_group = SettingCardGroup("主题设置", self.view)
        
        # 主题模式选择
        self.theme_mode_card = OptionsSettingCard(
            cfg.themeMode,
            FIF.PALETTE,
            "主题模式",
            "选择应用程序的主题模式",
            ["自动", "浅色", "深色"],
            [Theme.AUTO, Theme.LIGHT, Theme.DARK],
            self.theme_group
        )
        
        # 主题颜色选择
        self.theme_color_card = ColorSettingCard(
            cfg.themeColor,
            FIF.BRUSH,
            "主题颜色",
            "选择应用程序的主题颜色",
            self.theme_group
        )
        
        # Mica效果开关
        self.mica_card = SwitchSettingCard(
            FIF.TRANSPARENT,
            "Mica效果",
            "启用或禁用Mica背景效果（Windows 11）",
            cfg.micaEnabled,
            self.theme_group
        )
        
        self.theme_group.addSettingCard(self.theme_mode_card)
        self.theme_group.addSettingCard(self.theme_color_card)
        self.theme_group.addSettingCard(self.mica_card)
        
        layout.addWidget(self.theme_group)
        
        # 外观设置组
        self.appearance_group = SettingCardGroup("外观设置", self.view)
        
        # DPI缩放
        self.dpi_scale_card = OptionsSettingCard(
            cfg.dpiScale,
            FIF.ZOOM,
            "DPI缩放",
            "设置应用程序的DPI缩放模式",
            ["自动", "100%", "125%", "150%", "175%", "200%"],
            ["Auto", 1, 1.25, 1.5, 1.75, 2],
            self.appearance_group
        )
        
        self.appearance_group.addSettingCard(self.dpi_scale_card)
        layout.addWidget(self.appearance_group)
        
        # 语言设置组
        self.language_group = SettingCardGroup("语言设置", self.view)
        
        # 语言选择
        self.language_card = OptionsSettingCard(
            cfg.language,
            FIF.LANGUAGE,
            "语言",
            "选择应用程序的语言",
            ["简体中文", "English"],
            ["zh_CN", "en"],
            self.language_group
        )
        
        self.language_group.addSettingCard(self.language_card)
        layout.addWidget(self.language_group)
        
        # 添加弹性空间
        layout.addStretch()
        
        # 连接配置变化信号
        self.connect_config_signals()
        
    def connect_config_signals(self):
        """ 连接配置变化信号 """
        # 主题模式变化
        cfg.themeMode.valueChanged.connect(self.on_theme_mode_changed)
        
        # 主题颜色变化
        cfg.themeColor.valueChanged.connect(self.on_theme_color_changed)
        
        # Mica效果变化
        cfg.micaEnabled.valueChanged.connect(self.on_mica_enabled_changed)
        
    def on_theme_mode_changed(self, theme):
        """ 主题模式变化处理 """
        print(f"主题模式已更改为: {theme.value}")
        # 主题变化时重新加载样式
        if hasattr(self.parent(), 'reloadStyleSheets'):
            self.parent().reloadStyleSheets()
            
    def on_theme_color_changed(self, color):
        """ 主题颜色变化处理 """
        print(f"主题颜色已更改为: {color}")
        
    def on_mica_enabled_changed(self, enabled):
        """ Mica效果变化处理 """
        print(f"Mica效果已{'启用' if enabled else '禁用'}")
        if hasattr(self.parent(), 'setMicaEffectEnabled'):
            self.parent().setMicaEffectEnabled(enabled)