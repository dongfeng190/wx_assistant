# coding:utf-8
"""
简化设置界面
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QComboBox, QCheckBox
from PySide6.QtCore import Qt
from qfluentwidgets import ScrollArea, StrongBodyLabel, isDarkTheme, setTheme, Theme
from qfluentwidgets import FluentIcon as FIF

from config import cfg
from tools.style_sheet import StyleSheet

class SimpleSettingsManager(ScrollArea):
    """ 简化设置管理界面 """
    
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
        theme_group = QWidget(self.view)
        theme_layout = QVBoxLayout(theme_group)
        
        theme_title = StrongBodyLabel("主题设置", theme_group)
        theme_title.setObjectName('groupTitle')
        theme_layout.addWidget(theme_title)
        
        # 主题模式选择
        theme_mode_layout = QHBoxLayout()
        theme_mode_label = QLabel("主题模式:", theme_group)
        self.theme_mode_combo = QComboBox(theme_group)
        self.theme_mode_combo.addItems(["自动", "浅色", "深色"])
        
        # 设置当前主题
        current_theme = cfg.themeMode.value
        if current_theme == Theme.AUTO:
            self.theme_mode_combo.setCurrentIndex(0)
        elif current_theme == Theme.LIGHT:
            self.theme_mode_combo.setCurrentIndex(1)
        else:
            self.theme_mode_combo.setCurrentIndex(2)
            
        self.theme_mode_combo.currentIndexChanged.connect(self.on_theme_mode_changed)
        
        theme_mode_layout.addWidget(theme_mode_label)
        theme_mode_layout.addWidget(self.theme_mode_combo)
        theme_mode_layout.addStretch()
        
        theme_layout.addLayout(theme_mode_layout)
        
        # Mica效果开关
        mica_layout = QHBoxLayout()
        self.mica_checkbox = QCheckBox("启用Mica效果 (Windows 11)", theme_group)
        self.mica_checkbox.setChecked(cfg.micaEnabled.value)
        self.mica_checkbox.stateChanged.connect(self.on_mica_changed)
        
        mica_layout.addWidget(self.mica_checkbox)
        mica_layout.addStretch()
        
        theme_layout.addLayout(mica_layout)
        
        # 主题颜色设置（暂时移除，避免兼容性问题）
        # color_layout = QHBoxLayout()
        # color_label = QLabel("主题颜色:", theme_group)
        # self.color_button = QPushButton("选择颜色", theme_group)
        # self.color_button.clicked.connect(self.on_color_changed)
        # 
        # color_layout.addWidget(color_label)
        # color_layout.addWidget(self.color_button)
        # color_layout.addStretch()
        # 
        # theme_layout.addLayout(color_layout)
        
        layout.addWidget(theme_group)
        
        # 外观设置组
        appearance_group = QWidget(self.view)
        appearance_layout = QVBoxLayout(appearance_group)
        
        appearance_title = StrongBodyLabel("外观设置", appearance_group)
        appearance_title.setObjectName('groupTitle')
        appearance_layout.addWidget(appearance_title)
        
        # DPI缩放
        dpi_layout = QHBoxLayout()
        dpi_label = QLabel("DPI缩放:", appearance_group)
        self.dpi_combo = QComboBox(appearance_group)
        self.dpi_combo.addItems(["自动", "100%", "125%", "150%", "175%", "200%"])
        
        # 设置当前DPI
        dpi_values = ["Auto", 1, 1.25, 1.5, 1.75, 2]
        current_dpi = cfg.dpiScale.value
        if current_dpi in dpi_values:
            self.dpi_combo.setCurrentIndex(dpi_values.index(current_dpi))
        
        self.dpi_combo.currentIndexChanged.connect(self.on_dpi_changed)
        
        dpi_layout.addWidget(dpi_label)
        dpi_layout.addWidget(self.dpi_combo)
        dpi_layout.addStretch()
        
        appearance_layout.addLayout(dpi_layout)
        
        layout.addWidget(appearance_group)
        
        # 语言设置组
        language_group = QWidget(self.view)
        language_layout = QVBoxLayout(language_group)
        
        language_title = StrongBodyLabel("语言设置", language_group)
        language_title.setObjectName('groupTitle')
        language_layout.addWidget(language_title)
        
        # 语言选择
        language_layout2 = QHBoxLayout()
        language_label = QLabel("语言:", language_group)
        self.language_combo = QComboBox(language_group)
        self.language_combo.addItems(["简体中文", "English"])
        
        # 设置当前语言
        current_lang = cfg.language.value
        if current_lang == "zh_CN":
            self.language_combo.setCurrentIndex(0)
        else:
            self.language_combo.setCurrentIndex(1)
            
        self.language_combo.currentIndexChanged.connect(self.on_language_changed)
        
        language_layout2.addWidget(language_label)
        language_layout2.addWidget(self.language_combo)
        language_layout2.addStretch()
        
        language_layout.addLayout(language_layout2)
        
        layout.addWidget(language_group)
        
        # 保存按钮
        save_button = QPushButton("保存设置", self.view)
        save_button.clicked.connect(self.save_settings)
        layout.addWidget(save_button)
        
        # 添加弹性空间
        layout.addStretch()
        
    def on_theme_mode_changed(self, index):
        """ 主题模式变化处理 """
        themes = [Theme.AUTO, Theme.LIGHT, Theme.DARK]
        new_theme = themes[index]
        
        if new_theme != cfg.themeMode.value:
            cfg.themeMode.value = new_theme
            setTheme(new_theme)
            
            # 重新加载样式
            if hasattr(self.parent(), 'reloadStyleSheets'):
                self.parent().reloadStyleSheets()
            
            print(f"主题已切换到: {new_theme.value}")
            
    def on_mica_changed(self, state):
        """ Mica效果变化处理 """
        enabled = state == Qt.Checked
        cfg.micaEnabled.value = enabled
        print(f"Mica效果已{'启用' if enabled else '禁用'}")
        
    def on_dpi_changed(self, index):
        """ DPI缩放变化处理 """
        dpi_values = ["Auto", 1, 1.25, 1.5, 1.75, 2]
        new_dpi = dpi_values[index]
        cfg.dpiScale.value = new_dpi
        print(f"DPI缩放已设置为: {new_dpi}")
        
    def on_language_changed(self, index):
        """ 语言变化处理 """
        languages = ["zh_CN", "en"]
        new_lang = languages[index]
        cfg.language.value = new_lang
        print(f"语言已切换到: {'简体中文' if new_lang == 'zh_CN' else 'English'}")
        
    def save_settings(self):
        """ 保存设置 """
        try:
            cfg.save()
            print("设置已保存到配置文件")
            
            # 显示保存成功提示
            from qfluentwidgets import InfoBar, InfoBarPosition
            InfoBar.success(
                title="保存成功",
                content="设置已保存到配置文件",
                orient=Qt.Horizontal,
                isClosable=True,
                position=InfoBarPosition.TOP,
                duration=2000,
                parent=self
            )
        except Exception as e:
            print(f"保存设置失败: {e}")
            
            # 显示错误提示
            from qfluentwidgets import InfoBar, InfoBarPosition
            InfoBar.error(
                title="保存失败",
                content=f"保存设置失败: {e}",
                orient=Qt.Horizontal,
                isClosable=True,
                position=InfoBarPosition.TOP,
                duration=2000,
                parent=self
            )