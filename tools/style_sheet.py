# coding:utf-8
"""
样式表管理模块
"""
from enum import Enum
from qfluentwidgets import StyleSheetBase, Theme, isDarkTheme, qconfig

class StyleSheet(StyleSheetBase, Enum):
    """ 应用程序样式表 """
    
    HOME_MANAGER = "home_manager"
    CONTACT_MANAGER = "contact_manager"
    MOMENTS_MANAGER = "moments_manager"
    SETTINGS_MANAGER = "settings_manager"

    def path(self, theme=Theme.AUTO):
        theme = qconfig.theme if theme == Theme.AUTO else theme
        return f"qss/{theme.value.lower()}/{self.value}.qss"