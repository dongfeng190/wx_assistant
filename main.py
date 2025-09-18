import sys
import os

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QApplication, QFrame, QHBoxLayout
from qfluentwidgets import (NavigationItemPosition, FluentTranslator, setTheme, FluentWindow, 
                            SubtitleLabel, setFont, isDarkTheme)
from qfluentwidgets import FluentIcon as FIF

from pages.home_manager import HomeManager
from pages.simple_settings import SimpleSettingsManager
from config import cfg

# 添加工具目录到路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'tools'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'pages'))

from tools.global_manager import GlobalManager
from tools.embedded_splash import embedded_splash_manager
from tools.fluent_message_box import FluentConfirmDialog

# class Widget(QFrame):
#     def __init__(self, text: str, parent=None):
#         super().__init__(parent)
#         self.label = SubtitleLabel(text)
#         self.hBoxLayout = QHBoxLayout(self)

#         setFont(self.label, 24)
#         self.label.setAlignment(Qt.AlignCenter)
#         self.hBoxLayout.addWidget(self.label, 1, Qt.AlignCenter)
#         self.setObjectName(text.replace(' ', '-'))

class MainWindow(FluentWindow):

    def __init__(self):
        super().__init__()
        
        # 初始化全局管理器
        self.global_manager = GlobalManager()
        self.is_system_ready = False
        
        # 连接全局管理器的信号
        self.global_manager.activation_status_changed.connect(self.on_activation_status_changed)
        self.global_manager.wechat_status_changed.connect(self.on_wechat_status_changed)
        self.global_manager.database_status_changed.connect(self.on_database_status_changed)
        
        # 设置应用程序主题
        self.initTheme()
        
        # 初始化主窗口
        self.initWindow()
        
        # 创建子界面 - 懒加载模式
        # 首页立即可用（系统状态显示、日志等核心功能）
        self.homeManager = HomeManager(self, self.global_manager)
        
        # 延迟显示SplashScreen，确保stackedWidget完全初始化
        QTimer.singleShot(100, self.show_embedded_splash)
        
        # 其他页面延迟创建
        self.contactManager = None
        self.momentsManager = None
        self.privateMsgManager = None
        self.settingsManager = SimpleSettingsManager(self)  # 设置页面保持可用

        # 初始化导航（在homeManager创建之后）
        self.initNavigation()
        
        # 连接微信按钮事件
        self.homeManager.set_wechat_button_callback(self.connect_wechat)
        
        # 连接home_manager的加载完成信号
        self.homeManager.page_loaded.connect(self.on_home_page_loaded)
        
        # 延迟初始化系统（给SplashScreen显示时间）
        QTimer.singleShot(500, self.initialize_system)
        

    def initTheme(self):
        """ 初始化主题设置 """
        # 从配置中读取主题设置
        theme = cfg.themeMode.value
        setTheme(theme)
        
        # 创建配置目录
        os.makedirs('config', exist_ok=True)
        
    def show_embedded_splash(self):
        """显示内嵌式启动屏幕遮罩"""
        try:
            # 使用stackedWidget作为父窗口，确保覆盖整个内容区域
            splash = embedded_splash_manager.create_splash_screen(parent=self)
            if splash:
                splash.set_title("微信自动化营销助手")
                splash.set_version("1.0.0")
                splash.update_progress(0, "正在启动应用程序...")
                
                # 确保遮罩覆盖整个内容区域
                splash.raise_()  # 提升到最上层
                
                # 确保遮罩的大小和位置正确
                splash.setGeometry(self.stackedWidget.rect())
                
                # 延迟更新几何形状，确保stackedWidget已完全布局
                QTimer.singleShot(50, lambda: self._ensure_splash_geometry())
                
        except Exception as e:
            print(f"显示SplashScreen失败: {e}")
    
    def _ensure_splash_geometry(self):
        """确保SplashScreen几何形状正确"""
        splash = embedded_splash_manager.get_splash_screen()
        if splash and self.stackedWidget:
            splash.setGeometry(self.stackedWidget.rect())
            splash.raise_()
    
    def update_embedded_splash_progress(self, progress, status_text=""):
        """更新内嵌式启动屏幕进度"""
        embedded_splash_manager.update_progress(progress, status_text)
    
    def on_home_page_loaded(self):
        """首页加载完成处理"""
        # 更新启动屏幕进度
        embedded_splash_manager.update_progress(30, "首页加载完成...")
        
    def update_splash_progress(self, progress, status_text=""):
        """更新启动屏幕进度"""
        embedded_splash_manager.update_progress(progress, status_text)
        
    def reloadStyleSheets(self):
        """ 重新加载样式表 """
        # 通知所有子界面重新加载样式 - 检查页面是否已创建
        interfaces_to_reload = []
        
        # 检查首页是否已创建
        if hasattr(self, 'homeManager') and self.homeManager is not None:
            interfaces_to_reload.append(self.homeManager)
        
        # 只重新加载已创建的页面
        if self.contactManager is not None:
            interfaces_to_reload.append(self.contactManager)
        if self.momentsManager is not None:
            interfaces_to_reload.append(self.momentsManager)
        if self.privateMsgManager is not None:
            interfaces_to_reload.append(self.privateMsgManager)
        if self.settingsManager is not None:
            interfaces_to_reload.append(self.settingsManager)
        
        for interface in interfaces_to_reload:
            if hasattr(interface, 'reloadStyleSheet'):
                interface.reloadStyleSheet()
        
        # 更新导航图标颜色
        self.updateNavigationIcons()
        
    def updateNavigationIcons(self):
        """ 更新导航图标颜色 """
        color = 'dark' if isDarkTheme() else 'light'
        # 这里可以更新导航项的图标
        # 由于addSubInterface已经设置了图标路径，主题变化时会自动更新
        
    def initThemeControls(self):
        """ 简化的主题切换功能 - 主要通过设置界面管理 """
        # 主题切换功能已经集成到设置界面中，这里不需要额外处理
        pass

    def initNavigation(self):
        """初始化导航栏 - 支持懒加载"""
        color = 'dark' if isDarkTheme() else 'light'
        
        # 首页立即可用
        self.addSubInterface(self.homeManager, f'./resource/{color}_home.svg', '首页')
        
        # 添加占位符导航项，延迟创建实际页面
        # 使用唯一的routeKey来标识不同的页面
        self.contactNavItem = self.navigationInterface.addItem(
            routeKey='contact',
            icon=f'./resource/{color}_contacts.svg',
            text='联系人',
            onClick=self.createContactPage,
            position=NavigationItemPosition.TOP
        )
        
        self.momentsNavItem = self.navigationInterface.addItem(
            routeKey='moments',
            icon=f'./resource/{color}_moments.svg',
            text='朋友圈',
            onClick=self.createMomentsPage,
            position=NavigationItemPosition.TOP
        )
        
        self.privateMsgNavItem = self.navigationInterface.addItem(
            routeKey='private_msg',
            icon=f'./resource/{color}_private_msg.svg',
            text='发私信',
            onClick=self.createPrivateMsgPage,
            position=NavigationItemPosition.TOP
        )
        
        # 添加分隔线
        self.navigationInterface.addSeparator()
        
        # 设置界面立即可用（用户可能需要随时访问设置）
        self.addSubInterface(self.settingsManager, FIF.SETTING, '设置', NavigationItemPosition.BOTTOM)

    def createContactPage(self):
        """创建联系人页面 - 懒加载"""
        if self.contactManager is None:
            try:
                self.homeManager.append_log("📂 正在加载联系人管理页面...", "info")
                from pages.contact_manager import contactManager
                self.contactManager = contactManager(self, self.global_manager)
                
                # 使用已有的导航项添加子界面
                self.stackedWidget.addWidget(self.contactManager)
                
                self.homeManager.append_log("✅ 联系人管理页面加载完成", "success")
            except Exception as e:
                self.homeManager.append_log(f"❌ 联系人管理页面加载失败: {str(e)}", "error")
                return
        
        # 切换到联系人页面
        self.stackedWidget.setCurrentWidget(self.contactManager)

    def createMomentsPage(self):
        """创建朋友圈页面 - 懒加载"""
        if self.momentsManager is None:
            try:
                self.homeManager.append_log("📂 正在加载朋友圈互动页面...", "info")
                # self.momentsManager = Widget('进入朋友圈 Interface', self)
                from pages.moments_manager import momentsManager
                self.momentsManager = momentsManager(self, self.global_manager)
                self.stackedWidget.addWidget(self.momentsManager)
                self.homeManager.append_log("✅ 朋友圈互动页面加载完成", "success")
            except Exception as e:
                self.homeManager.append_log(f"❌ 朋友圈互动页面加载失败: {str(e)}", "error")
                return
        
        # 切换到朋友圈页面
        self.stackedWidget.setCurrentWidget(self.momentsManager)

    def createPrivateMsgPage(self):
        """创建发私信页面 - 懒加载"""
        if self.privateMsgManager is None:
            try:
                self.homeManager.append_log("📂 正在加载发私信管理页面...", "info")
                from pages.private_msg_manager import privateMsgManager
                self.privateMsgManager = privateMsgManager(self, self.global_manager)
                self.stackedWidget.addWidget(self.privateMsgManager)
                self.homeManager.append_log("✅ 1v1发私信页面加载完成", "success")
            except Exception as e:
                self.homeManager.append_log(f"❌ 1v1发私信页面加载失败: {str(e)}", "error")
                return
        
        # 切换到发私信页面
        self.stackedWidget.setCurrentWidget(self.privateMsgManager)

    def initWindow(self):
        self.resize(1400, 900)
        # self.setWindowIcon(QIcon(':/qfluentwidgets/images/logo.png'))
        self.setWindowTitle('微信自动化营销助手')
        desktop = QApplication.screens()[0].availableGeometry()
        w, h = desktop.width(), desktop.height()
        self.move(w//2 - self.width()//2, h/2 - self.height()//2)

    def initialize_system(self):
        """增强的系统初始化（检查激活、连接微信、初始化数据库）"""
        try:
            self.homeManager.append_log("🔄 系统初始化开始", "info")
            self.update_embedded_splash_progress(10, "开始系统初始化...")
            
            # 步骤1：检查激活状态
            self.update_embedded_splash_progress(20, "检查软件激活状态...")
            if not self._check_activation_safely():
                self.update_embedded_splash_progress(100, "初始化中断")
                return
            
            # 步骤2：连接微信
            self.update_embedded_splash_progress(50, "连接微信...")
            if not self._connect_wechat_safely():
                self.update_embedded_splash_progress(100, "初始化中断")
                return
            
            # 步骤3：初始化数据库
            self.update_embedded_splash_progress(80, "初始化数据库...")
            if not self._init_database_safely():
                self.update_embedded_splash_progress(100, "初始化中断")
                return
                
            # 所有步骤成功
            self.is_system_ready = True
            self.update_embedded_splash_progress(100, "系统初始化完成")
            self.homeManager.append_log("🎉 系统初始化完成", "success")
            self.homeManager.update_status("系统就绪", "ready")
            
        except Exception as e:
            self.update_embedded_splash_progress(100, "初始化失败")
            self.homeManager.append_log(f"❌ 系统初始化异常: {str(e)}", "error")
            self.homeManager.update_status("初始化失败", "error")
    
    def _check_activation_safely(self):
        """安全的激活检查"""
        try:
            self.homeManager.append_log("🔄 正在检查软件激活状态...", "info")
            
            # 检查激活
            if not self.global_manager.check_activation(self):
                self.homeManager.append_log("软件未激活", "warning")
                self.homeManager.update_status("未激活", "warning")
                self.homeManager.set_wechat_button_text("激活软件")
                return False
            
            self.homeManager.append_log("✅ 软件激活验证通过", "info")
            return True
            
        except Exception as e:
            self.homeManager.append_log(f"❌ 激活检查失败: {str(e)}", "error")
            self.homeManager.update_status("激活检查失败", "error")
            return False

    def _connect_wechat_safely(self):
        """安全的微信连接"""
        try:
            self.homeManager.append_log("🔄 正在连接微信...", "info")
            
            if self.global_manager.init_wechat_connection(self):
                nickname = self.global_manager.get_current_nickname()
                self.homeManager.append_log(f"✅ 微信连接成功，当前用户: {nickname}", "info")
                self.homeManager.set_wechat_button_connected(True)
                return True
            else:
                self.homeManager.append_log("❌ 微信连接失败，请检查微信是否已登录", "error")
                self.homeManager.set_wechat_button_connected(False)
                self.homeManager.update_status("微信连接失败", "error")
                return False
                
        except Exception as e:
            self.homeManager.append_log(f"❌ 微信连接异常: {str(e)}", "error")
            self.homeManager.set_wechat_button_connected(False)
            self.homeManager.update_status("微信连接异常", "error")
            return False
    
    def _init_database_safely(self):
        """安全的数据库初始化"""
        try:
            self.homeManager.append_log("🔄 正在初始化数据库...", "info")
            
            nickname = self.global_manager.get_current_nickname()
            if not nickname:
                self.homeManager.append_log("❌ 无法获取微信昵称，数据库初始化失败", "error")
                return False
            
            if self.global_manager.init_database(nickname):
                self.homeManager.append_log("✅ 数据库初始化完成", "info")
                self.homeManager.update_status("系统就绪", "ready")
                return True
            else:
                self.homeManager.append_log("❌ 数据库初始化失败", "error")
                self.homeManager.update_status("数据库初始化失败", "error")
                return False
                
        except Exception as e:
            self.homeManager.append_log(f"❌ 数据库初始化异常: {str(e)}", "error")
            self.homeManager.update_status("数据库初始化异常", "error")
            return False

    def clear_loaded_pages(self):
        """清空所有已加载的页面，强制重新加载"""
        try:
            self.homeManager.append_log("🔄 正在清空已加载的页面...", "info")

            # 清理页面实例
            pages_to_clear = []

            if self.contactManager is not None:
                # 先关闭页面（如果有清理方法）
                if hasattr(self.contactManager, 'cleanup_threads'):
                    self.contactManager.cleanup_threads()
                # 从stackedWidget中移除
                self.stackedWidget.removeWidget(self.contactManager)
                self.contactManager = None
                pages_to_clear.append("联系人管理")

            if self.momentsManager is not None:
                self.stackedWidget.removeWidget(self.momentsManager)
                self.momentsManager = None
                pages_to_clear.append("朋友圈管理")

            if self.privateMsgManager is not None:
                self.stackedWidget.removeWidget(self.privateMsgManager)
                self.privateMsgManager = None
                pages_to_clear.append("私信管理")

            if pages_to_clear:
                self.homeManager.append_log(f"✅ 已清空页面: {', '.join(pages_to_clear)}", "success")
            else:
                self.homeManager.append_log("ℹ️ 没有已加载的页面需要清空", "info")

        except Exception as e:
            self.homeManager.append_log(f"❌ 清空页面失败: {str(e)}", "error")

    def connect_wechat(self):
        """手动连接微信（根据激活状态决定行为）"""
        # 检查是否已激活
        if not self.global_manager.is_activated():
            # 未激活，触发激活流程
            self.homeManager.append_log("⚠️ 软件未激活，请先激活软件", "warning")
            self.show_activation_dialog()
            return

        # 显示用户确认对话框，询问是否重新连接微信
        confirm_dialog = FluentConfirmDialog(
            "重新连接微信确认",
            "确定要重新连接微信吗？\n\n此操作将重新加载微信联系人，清空已加载的页面……",
            self
        )

        if confirm_dialog.exec():
            # 用户点击了确定，开始连接微信
            self.homeManager.append_log("用户确认重新连接微信", "info")

            # 使用安全的连接方法
            if self._connect_wechat_safely():
                # 连接成功后，自动清空已加载的页面
                self.homeManager.append_log("微信连接成功，正在清空已加载页面...", "info")
                self.clear_loaded_pages()
                self._init_database_safely()
        else:
            # 用户点击了取消，记录日志但不执行连接
            self.homeManager.append_log("用户取消重新连接微信", "info")

    def show_activation_dialog(self):
        """显示激活码输入对话框"""
        # 使用GlobalManager中已有的激活对话框逻辑
        result = self.global_manager.check_activation(self)
        
        # 检查激活后的状态
        if result and self.global_manager.is_activated():
            # 激活成功，更新按钮文本
            self.homeManager.set_wechat_button_text("连接微信")
            self.homeManager.append_log("✅ 软件激活成功", "info")
            # 使用新的安全连接方法（需要用户确认）
            self.connect_wechat()
        else:
            # 用户取消了激活或激活失败
            self.homeManager.append_log("❌ 软件未激活", "error")
            self.homeManager.set_wechat_button_text("激活软件")

    def on_activation_status_changed(self, activated):
        """激活状态变化处理 - 增强版本"""
        if activated:
            self.homeManager.append_log("✅ 软件激活状态: 已激活", "success")
            self.homeManager.update_status("已激活", "ready")
        else:
            self.homeManager.append_log("⚠️ 软件激活状态: 未激活", "warning")
            self.homeManager.update_status("未激活", "warning")
    
    def on_wechat_status_changed(self, connected, message):
        """微信连接状态变化处理 - 增强版本"""
        if connected:
            self.homeManager.append_log(f"🎉 微信连接状态: 已连接 ({message})", "success")
            self.homeManager.set_wechat_button_connected(True)
            self.homeManager.update_status(f"微信已连接: {message}", "ready")
        else:
            self.homeManager.append_log(f"❌ 微信连接状态: 未连接 ({message})", "error")
            self.homeManager.set_wechat_button_connected(False)
            self.homeManager.update_status("微信连接失败", "error")
    
    def on_database_status_changed(self, initialized, message):
        """数据库初始化状态变化处理 - 增强版本"""
        if initialized:
            self.homeManager.append_log(f"✅ 数据库状态: 初始化完成 ({message})", "success")
            self.homeManager.update_status("数据库就绪", "ready")
        else:
            self.homeManager.append_log(f"❌ 数据库状态: 初始化失败 ({message})", "error")
            self.homeManager.update_status("数据库初始化失败", "error")

if __name__ == '__main__':
    # 启用高DPI缩放 - PySide6 使用新的方式
    os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "1"
    os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"
    
    # 创建应用程序
    app = QApplication(sys.argv)
    app.setAttribute(Qt.AA_DontCreateNativeWidgetSiblings)
    
    # install translator
    translator = FluentTranslator()
    app.installTranslator(translator)

    # 初始化主题
    setTheme(cfg.themeMode.value)
    
    # 创建主窗口（这将自动显示SplashScreen）
    w = MainWindow()
    w.show()
    
    app.exec()