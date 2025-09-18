# coding:utf-8
"""
应用程序配置模块
"""
import os
from qfluentwidgets import QConfig, ConfigItem, Theme, qconfig, EnumSerializer

class Config(QConfig):
    """ 应用程序配置 """
    
    # 主题模式 - 适配现有的配置文件结构
    themeMode = ConfigItem("QFluentWidgets", "ThemeMode", Theme.AUTO, 
                          serializer=EnumSerializer(Theme))
    
    # DPI缩放设置
    dpiScale = ConfigItem("MainWindow", "DpiScale", "Auto")
    
    # 语言设置
    language = ConfigItem("MainWindow", "Language", "zh_CN")
    
    # Mica效果
    micaEnabled = ConfigItem("MainWindow", "MicaEnabled", True)

# 创建全局配置实例
cfg = Config()

# 确保配置目录存在
os.makedirs('config', exist_ok=True)

# 加载配置文件
try:
    qconfig.load('config/config.json', cfg)
    print(f"配置文件加载成功，当前主题模式: {cfg.themeMode.value}")
except Exception as e:
    print(f"配置文件加载失败，使用默认设置: {e}")
    # 如果加载失败，设置默认值
    cfg.themeMode.value = Theme.AUTO
    cfg.dpiScale.value = "Auto"
    cfg.language.value = "zh_CN"
    cfg.micaEnabled.value = True
    cfg.themeColor.value = "#ff009faa"