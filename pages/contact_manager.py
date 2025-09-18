from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QSplitter, QWidget, QGroupBox, QSizePolicy,
                            QHeaderView, QDialog, QFormLayout, QTableWidgetItem, QTextEdit,
                            QListWidgetItem, QFrame, QStyledItemDelegate)
from PySide6.QtCore import Qt, QTimer, Signal, QThread, QPropertyAnimation, QRect, QEasingCurve
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QHBoxLayout

from qfluentwidgets import (ScrollArea, LineEdit, PrimaryPushButton, PushButton, TableWidget,
                           FastCalendarPicker, StrongBodyLabel, CheckBox as FluentCheckBox,
                           ListWidget, BodyLabel, isDarkTheme)
from qfluentwidgets import FluentIcon as FIF

from tools.style_sheet import StyleSheet
from tools.logger import append_log
from tools.fluent_message_box import FluentDialog, show_confirm
from tools.progress_dialogs import FetchProgressBox, SaveProgressBox
from tools.info_bar_utils import create_desktop_top_right_info_bar
from tools.contact_group_manager import ContactGroupManager

class FetchContactsProgressBox(FetchProgressBox):
    """获取微信联系人进度框（不确定进度）"""
    
    def __init__(self, title: str, content: str, parent=None):
        super().__init__(title, content, parent)


class SaveContactsProgressBox(SaveProgressBox):
    """保存微信联系人进度框（确定进度）"""
    
    def __init__(self, title: str, content: str, total_contacts: int, parent=None):
        super().__init__(title, content, total_contacts, parent)

class ContactFetchWorker(QThread):
    """后台联系人获取工作线程"""
    progress = Signal(int, int)  # 当前进度，总数
    log_message = Signal(str, str)  # 消息内容，级别
    finished = Signal(list)  # 完成信号，返回联系人列表
    error = Signal(str)  # 错误信号
    show_info_bar = Signal(str, str, int, object)  # 显示信息条信号：标题，内容，类型，父窗口
    
    def __init__(self, wechat_manager):
        super().__init__()
        self._is_running = True
        self.wechat_manager = wechat_manager
    
    def stop(self):
        """停止线程"""
        self._is_running = False
    
    def is_running(self):
        """检查是否正在运行"""
        return self._is_running
    
    def run(self):
        """执行联系人获取"""
        try:
            if not self.wechat_manager.is_available():
                self.log_message.emit("⚠️ wxautox库不可用，无法获取微信联系人", "WARNING")
                self.finished.emit([])
                return
            
            self.log_message.emit("🌀 开始读取微信联系人，预计10~30分钟，请稍后……", "PROCESS")
            
            try:
                wx = self.wechat_manager.init_wechat()
                if wx is None:
                    raise Exception("无法获取微信实例")
                contacts = wx.GetFriendDetails()
            except Exception as e:
                self.log_message.emit(f"❌ 读取微信联系人失败：{str(e)}", "ERROR")
                self.error.emit(str(e))
                return
            
            if not self._is_running:
                self.log_message.emit("🛑 用户取消了读取联系人", "WARNING")
                self.finished.emit([])
                return
            
            self.log_message.emit(f"🎉 读取微信联系人完成，共 {len(contacts)} 个联系人", "SUCCESS")
            self.log_message.emit(f"contacts: {contacts}", "info")
            self.show_info_bar.emit(
                "完成",
                f"🎉 读取微信联系人完成！共 {len(contacts)} 个联系人",
                4,
                None
            )
            self.finished.emit(contacts)
            
        except Exception as e:
            self.error.emit(str(e))

class ContactSaveWorker(QThread):
    """后台联系人保存工作线程"""
    progress = Signal(int, int)  # 当前进度，总数
    log_message = Signal(str, str)  # 消息内容，级别
    finished = Signal(int, int, int)  # 新增，更新，跳过
    error = Signal(str)  # 错误信号
    contact_data_ready = Signal(list)  # 联系人数据准备就绪，发送到主线程处理
    show_info_bar = Signal(str, str, int, object)  # 显示信息条信号：标题，内容，类型，父窗口
    
    def __init__(self, contacts):
        super().__init__()
        self.contacts = contacts
        self._is_running = True

    def stop(self):
        """停止线程"""
        self._is_running = False
    
    def run(self):
        """执行联系人保存 - 只处理数据，不直接操作数据库"""
        try:
            self.log_message.emit("⏳ 开始保存微信联系人，预计10~30分钟，请稍后……", "PROCESS")
            
            # from datetime import datetime
            # current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            contact_data_list = []
            total_contacts = len(self.contacts)
            
            for index, contact in enumerate(self.contacts):
                if not self._is_running:
                    self.log_message.emit("🛑 用户取消了保存联系人", "WARNING")
                    self.finished.emit(0, 0, 0)
                    return
                
                wechat_no = contact.get('微信号', '')
                if not wechat_no:
                    # 跳过无微信号的联系人也更新进度
                    self.progress.emit(index + 1, total_contacts)
                    continue
                
                contact_data = {
                    'wechat_no': wechat_no,
                    'nickname': contact.get('昵称', ''),
                    'phone': contact.get('手机号', ''),
                    'wechat_tag': contact.get('标签', ''),
                    'area': contact.get('地区', ''),
                    'remark': contact.get('备注', ''),
                    'common_group': contact.get('共同群聊', ''),
                    'signature': contact.get('个性签名', ''),
                    'source': contact.get('来源', ''),
                }
                
                # 添加到列表，稍后由主线程批量处理
                contact_data_list.append(contact_data)
                
                # 发送进度更新 - 确保每个联系人都更新进度
                self.progress.emit(index + 1, total_contacts)
                
                # 短暂休眠，避免界面卡顿
                self.msleep(10)
            
            # 发送数据给主线程处理
            self.contact_data_ready.emit(contact_data_list)
            self.log_message.emit(f"🎉 保存微信联系人成功，共 {len(contact_data_list)} 个联系人", "SUCCESS")

            self.show_info_bar.emit(
                "完成",
                f"🎉 保存联系人成功！共 {len(contact_data_list)} 个联系人",
                4,
                None
            )
        except Exception as e:
            self.error.emit(str(e))

class ContactEditorDialog(QDialog):
    """联系人编辑对话框 - 仅显示可编辑字段"""
    
    def __init__(self, parent=None, contact_data=None):
        super().__init__(parent)
        self.contact_data = contact_data or {}
        
        self.init_ui()
        self.load_contact_data()
    
    def init_ui(self):
        """初始化界面 - 优化显示和编辑区域布局"""
        self.setWindowTitle("编辑联系人")
        self.setModal(True)
        self.setFixedSize(500, 600)  # 进一步增大窗口尺寸，避免组件拥挤
        
        layout = QVBoxLayout()
        layout.setSpacing(20)  # 增大组间间距
        layout.setContentsMargins(20, 20, 20, 20)  # 设置窗口内边距
        
        # 创建联系人信息展示区域 - 样式将通过主题系统统一更新
        info_group = QGroupBox("微信信息")
        info_layout = QVBoxLayout()
        info_layout.setContentsMargins(15, 15, 15, 15)  # 设置内边距
        info_layout.setSpacing(10)  # 设置组件间距
        
        self.contact_info_label = QTextEdit()
        self.contact_info_label.setReadOnly(True)
        self.contact_info_label.setFont(QFont("Arial", 10))
        
        info_layout.addWidget(self.contact_info_label)
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        # 创建可编辑字段区域 - 增大编辑区域
        edit_group = QGroupBox("编辑联系人")
        edit_layout = QFormLayout()
        edit_layout.setVerticalSpacing(15)  # 统一垂直间距为15px
        edit_layout.setContentsMargins(25, 25, 25, 25)  # 进一步增大内边距
        edit_layout.setLabelAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight)
        edit_layout.setFormAlignment(Qt.AlignmentFlag.AlignVCenter)

        # 称呼 - 优化版，使用FixedHeight确保精确高度和对齐
        calling_row = QHBoxLayout()
        calling_row.setSpacing(15)
        calling_label = StrongBodyLabel("称呼")
        calling_label.setFixedWidth(60)
        calling_label.setFixedHeight(35)  # 使用FixedHeight确保精确高度
        calling_label.setAlignment(Qt.AlignVCenter | Qt.AlignRight)  # 明确设置垂直居中和右对齐
        self.calling_edit = LineEdit()
        self.calling_edit.setPlaceholderText("请输入称呼")
        self.calling_edit.setFixedHeight(35)
        calling_row.addWidget(calling_label)
        calling_row.addWidget(self.calling_edit)
        edit_layout.addRow(calling_row)
        
        # 生日 - 优化版，使用FastCalendarPicker
        birthday_row = QHBoxLayout()
        birthday_row.setSpacing(15)
        birthday_label = StrongBodyLabel("生日")
        birthday_label.setFixedWidth(60)
        birthday_label.setFixedHeight(35)  # 使用FixedHeight确保精确高度
        birthday_label.setAlignment(Qt.AlignVCenter | Qt.AlignRight)  # 明确设置垂直居中和右对齐
        self.birthday_edit = FastCalendarPicker()
        self.birthday_edit.setText("请输入日期")
        self.birthday_edit.setResetEnabled(True)
        self.birthday_edit.setFixedHeight(35)
        birthday_row.addWidget(birthday_label)
        birthday_row.addWidget(self.birthday_edit)
        edit_layout.addRow(birthday_row)
        
        # 朋友圈互动 - 优化版，使用FixedHeight确保精确高度和对齐
        friend_circle_row = QHBoxLayout()
        friend_circle_row.setSpacing(15)
        friend_circle_label = StrongBodyLabel("朋友圈")
        friend_circle_label.setFixedWidth(60)
        friend_circle_label.setFixedHeight(35)  # 使用FixedHeight确保精确高度
        friend_circle_label.setAlignment(Qt.AlignVCenter | Qt.AlignRight)  # 明确设置垂直居中和右对齐
        self.friend_circle_check = FluentCheckBox("启用朋友圈互动")
        self.friend_circle_check.setFixedHeight(35)  # 使用FixedHeight确保精确高度
        self.friend_circle_check.setStyleSheet("QCheckBox { padding-top: 3px; }")  # 微调垂直位置，确保完美居中
        friend_circle_row.addWidget(friend_circle_label)
        friend_circle_row.addWidget(self.friend_circle_check)
        edit_layout.addRow(friend_circle_row)
        
        # 私信消息 - 优化版，使用FixedHeight确保精确高度和对齐
        private_message_row = QHBoxLayout()
        private_message_row.setSpacing(15)
        private_message_label = StrongBodyLabel("私信消息")
        private_message_label.setFixedWidth(60)
        private_message_label.setFixedHeight(35)  # 使用FixedHeight确保精确高度
        private_message_label.setAlignment(Qt.AlignVCenter | Qt.AlignRight)  # 明确设置垂直居中和右对齐
        self.private_message_check = FluentCheckBox("启用发送私信消息")
        self.private_message_check.setFixedHeight(35)  # 使用FixedHeight确保精确高度
        self.private_message_check.setStyleSheet("QCheckBox { padding-top: 3px; }")  # 微调垂直位置，确保完美居中
        private_message_row.addWidget(private_message_label)
        private_message_row.addWidget(self.private_message_check)
        edit_layout.addRow(private_message_row)
        
        edit_group.setLayout(edit_layout)
        layout.addWidget(edit_group)
        
        # 底部按钮 - 增大按钮尺寸
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        cancel_btn = PushButton("取消")
        # cancel_btn.setFixedHeight(40)
        cancel_btn.setFixedWidth(80)
        cancel_btn.clicked.connect(self.reject)
        
        save_btn = PrimaryPushButton("保存")
        # save_btn.setFixedHeight(40)
        save_btn.setFixedWidth(80)
        save_btn.clicked.connect(self.on_save_clicked)
        
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(save_btn)
        button_layout.setSpacing(15)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def load_contact_data(self):
        """加载联系人数据到表单"""
        # 显示联系人基本信息（只读）
        wechat_no = self.contact_data.get('wechat_no', '')
        nickname = self.contact_data.get('nickname', '')
        remark = self.contact_data.get('remark', '')
        wechat_tag = self.contact_data.get('wechat_tag', '')
        area = self.contact_data.get('area', '')
        common_group = self.contact_data.get('common_group', '')
        signature = self.contact_data.get('signature', '')
        source = self.contact_data.get('source', '')
        info_text = f"""
<b>微信号:</b> {wechat_no or ''}<br>
<b>昵称:</b> {nickname or ''}<br>
<b>地区:</b> {area or ''}<br>
<b>微信标签:</b> {wechat_tag or ''}<br>
<b>备注:</b> {remark or ''}<br>
<b>共同群聊:</b> {common_group or ''}<br>
<b>个性签名:</b> {signature or ''}<br>
<b>来源:</b> {source or ''}<br>
        """
        self.contact_info_label.setHtml(info_text.strip())
        
        # 设置可编辑字段
        birthday_str = self.contact_data.get('birthday', '')
        if birthday_str:
            from PySide6.QtCore import QDate
            try:
                year, month, day = map(int, birthday_str.split('-'))
                date = QDate(year, month, day)
                self.birthday_edit.setDate(date)
            except:
                pass
        
        self.calling_edit.setText(self.contact_data.get('calling', ''))
        
        # 设置开关状态（根据数据库中的值，1为启用，2为禁用）
        friend_circle_value = self.contact_data.get('friend_circle', 1)
        self.friend_circle_check.setChecked(friend_circle_value == 1)
        
        private_message_value = self.contact_data.get('private_message', 1)
        self.private_message_check.setChecked(private_message_value == 1)
    
    def get_contact_data(self):
        """获取表单数据（仅可编辑字段）"""

        birthday_date = self.birthday_edit.date
        birthday = birthday_date.toString("yyyy-MM-dd") if birthday_date and birthday_date.isValid() else ""
        
        return {
            'birthday': birthday,
            'calling': self.calling_edit.text().strip(),
            'friend_circle': 1 if self.friend_circle_check.isChecked() else 2,
            'private_message': 1 if self.private_message_check.isChecked() else 2
        }
    
    def on_save_clicked(self):
        """保存按钮点击事件处理"""

        self.accept()

class ContactGroupSettingDialog(QDialog):
    """联系人分组设置对话框"""

    def __init__(self, parent=None, global_manager=None, selected_contacts=None):
        super().__init__(parent)
        self.global_manager = global_manager
        self.selected_contacts = selected_contacts or []
        self.selected_tags = set()  # 存储选中的分组标签

        # 初始化分组管理器 - 使用配置文件目录
        self.group_manager = ContactGroupManager(".\\config")

        # 从JSON文件加载分组数据，移除演示数据
        self.available_groups = self._load_available_groups()

        self.init_ui()

    def _load_available_groups(self):
        """从JSON文件加载可用分组列表（排除"无分组"）"""
        try:
            groups = self.group_manager.load_groups()
            # 排除"无分组"（ID为0），只返回其他分组名称
            return [group['name'] for group in groups if group['id'] != 0]
        except Exception as e:
            print(f"加载可用分组失败: {e}")
            return []

    def merge_contact_groups(self, existing_groups: str, new_groups: str) -> str:
        """
        合并现有分组和新分组

        Args:
            existing_groups: 现有分组字符串（逗号分隔）
            new_groups: 新分组字符串（逗号分隔）

        Returns:
            合并后的分组字符串（逗号分隔，去重）
        """
        # 分割现有分组并去除空格
        existing_list = []
        if existing_groups:
            existing_list = [group.strip() for group in existing_groups.split(',') if group.strip()]

        # 分割新分组并去除空格
        new_list = []
        if new_groups:
            new_list = [group.strip() for group in new_groups.split(',') if group.strip()]

        # 合并分组并去重
        merged_set = set(existing_list + new_list)

        # 排序后返回
        return ', '.join(sorted(merged_set))

    def init_ui(self):
        """初始化界面"""
        self.setWindowTitle("设置分组")
        self.setModal(True)
        self.resize(500, 400)

        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # 标题
        title_label = StrongBodyLabel("设置分组")
        title_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title_label)

        # 分组文本框
        self.group_edit = LineEdit()
        self.group_edit.setPlaceholderText("选择的分组将显示在这里")
        self.group_edit.setDisabled(True)
        layout.addWidget(self.group_edit)

        # 分组标签区域
        tags_label = BodyLabel("所有分组标签：")
        layout.addWidget(tags_label)

        # 使用FlowLayout创建标签区域
        from qfluentwidgets import FlowLayout
        self.tags_container = QWidget()
        self.tags_layout = FlowLayout(self.tags_container, needAni=True)
        self.tags_layout.setAnimation(250, QEasingCurve.OutQuad)
        self.tags_layout.setContentsMargins(0, 0, 0, 0)
        self.tags_layout.setVerticalSpacing(10)
        self.tags_layout.setHorizontalSpacing(8)

        # 创建分组标签按钮
        self.tag_buttons = {}
        for group_name in self.available_groups:
            btn = PushButton(group_name)
            btn.setCheckable(True)
            btn.setFixedHeight(30)
            btn.setStyleSheet("""
                QPushButton {
                    padding: 5px 10px;
                    border: 1px solid #ccc;
                    border-radius: 3px;
                    background-color: white;
                    color: #333;
                    font-size: 12px;
                }
                QPushButton:hover {
                    background-color: #f0f0f0;
                }
                QPushButton:checked {
                    background-color: #4CAF50;
                    border-color: #4CAF50;
                    color: white;
                }
            """)
            btn.clicked.connect(lambda checked, name=group_name: self.on_tag_clicked(name))
            self.tag_buttons[group_name] = btn
            self.tags_layout.addWidget(btn)

        layout.addWidget(self.tags_container)
        layout.addStretch()

        # 按钮区域
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        cancel_btn = PushButton("取消")
        cancel_btn.clicked.connect(self.reject)

        ok_btn = PrimaryPushButton("确定")
        ok_btn.clicked.connect(self.on_ok_clicked)

        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(ok_btn)

        layout.addLayout(button_layout)
        self.setLayout(layout)

    def on_tag_clicked(self, tag_name):
        """标签点击事件处理"""
        btn = self.tag_buttons[tag_name]

        if btn.isChecked():
            # 选中标签
            self.selected_tags.add(tag_name)
        else:
            # 取消选中标签
            self.selected_tags.discard(tag_name)

        # 更新文本框内容
        self.update_group_edit()

    def update_group_edit(self):
        """更新分组文本框内容"""
        if self.selected_tags:
            # 按选择顺序显示标签
            self.group_edit.setText(", ".join(sorted(self.selected_tags)))
        else:
            self.group_edit.clear()

    def on_ok_clicked(self):
        """确定按钮点击事件 - 保存到contact_groups字段并合并现有分组"""
        if not self.selected_tags:
            FluentDialog.warning(self, "提示", "请至少选择一个分组")
            return

        if not self.selected_contacts:
            FluentDialog.warning(self, "提示", "没有选中的联系人")
            return

        try:
            # 获取数据库连接
            db = self.global_manager.get_database()
            if not db:
                FluentDialog.error(self, "错误", "无法连接数据库")
                return

            # 将选中的分组合并到现有联系人分组中
            new_groups_str = ", ".join(sorted(self.selected_tags))
            updated_count = 0

            for contact in self.selected_contacts:
                contact_id = contact.get('id')
                if contact_id:
                    # 查询现有contact_groups字段值
                    existing_result = db.select("t_contacts",
                                              where="id = ?",
                                              params=(contact_id,))

                    existing_groups = ""
                    if existing_result and len(existing_result) > 0:
                        existing_groups = existing_result[0].get('contact_groups', '') or ''

                    # 合并现有分组和新分组
                    merged_groups = self.merge_contact_groups(existing_groups, new_groups_str)

                    # 更新数据库 - 保存到contact_groups字段，同时更新update_time
                    current_time = self.get_current_time()
                    db.update("t_contacts",
                             {
                                 "contact_groups": merged_groups,
                                 "update_time": current_time
                             },
                             "id = ?", (contact_id,))
                    updated_count += 1

            FluentDialog.success(self, "成功", f"分组设置完成！共更新 {updated_count} 个联系人")
            self.accept()

        except Exception as e:
            FluentDialog.error(self, "错误", f"保存分组失败：{str(e)}")

    def check_database_connection(self):
        """检查数据库连接状态"""
        try:
            db = self.global_manager.get_database()
            if not db:
                return False, "数据库连接不可用"

            # 尝试执行简单查询测试连接
            db.select("t_contacts", limit=1)
            return True, "数据库连接正常"

        except Exception as e:
            return False, f"数据库连接测试失败: {str(e)}"

    def show_database_error(self, error_msg):
        """显示数据库错误提示"""
        from tools.fluent_message_box import FluentDialog
        FluentDialog.error(self, "数据库错误", f"无法完成操作：{error_msg}")

    def check_database_connection(self):
        """检查数据库连接状态"""
        try:
            db = self.global_manager.get_database()
            if not db:
                return False, "数据库连接不可用"

            # 尝试执行简单查询测试连接
            db.select("t_contacts", limit=1)
            return True, "数据库连接正常"

        except Exception as e:
            return False, f"数据库连接测试失败: {str(e)}"

    def show_database_error(self, error_msg):
        """显示数据库错误提示"""
        from tools.fluent_message_box import FluentDialog
        FluentDialog.error(self, "数据库错误", f"无法完成操作：{error_msg}")

    def get_current_time(self):
        """获取当前时间"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class ContactGroupDialog(QDialog):
    """联系人分组管理对话框"""

    def __init__(self, parent=None, global_manager=None, contacts=None):
        super().__init__(parent)
        self.global_manager = global_manager
        self.contacts = contacts or []
        self.current_group = None
        self.selected_contacts = set()
        self.original_contacts = contacts or []  # 保存原始联系人列表

        # 初始化分组管理器 - 使用配置文件目录
        self.group_manager = ContactGroupManager(".\\config")

        # 分组数据 - 初始化为空，稍后从JSON加载
        self.groups = []

        self.init_ui()
        self.load_groups()

        # 检查数据库连接状态
        # db_ok, db_msg = self.check_database_connection()
        # if db_ok:
        #     self.load_contacts()
        #     # 默认选中"无分组"（只有在数据库可用时才加载）
        #     self.set_default_group_selection()
        # else:
        #     print(f"⚠️ 数据库连接问题：{db_msg}")
        #     # 数据库不可用时的处理
        #     self.contacts = []
        #     self.original_contacts = []
        #     self.display_contacts()
        #     # 显示数据库错误提示
        #     QTimer.singleShot(500, lambda: self.show_database_error(db_msg))

        self.on_group_selected(item = self.group_list.item(0))
        # # 默认选中"无分组"（只有在数据库可用时才加载）
        self.set_default_group_selection()

        # 动画状态管理
        self._animation_running = False
        self._pending_visibility_change = False
        self._checkbox_timer = None
        self._pending_checkbox_changes = set()
        self._target_visibility = None  # 目标显示状态
        self._theme_check_timer = None  # 主题检查定时器

        # 启动主题检查定时器（可选）
        self._start_theme_check_timer()

    def init_ui(self):
        """初始化界面"""
        self.setWindowTitle("联系人分组管理")
        self.setModal(True)
        self.resize(1000, 700)

        # 主布局
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        # 创建分割器
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # 左侧面板 - 分组列表
        self.create_left_panel(splitter)

        # 右侧面板 - 联系人表格
        self.create_right_panel(splitter)

        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 4)

        main_layout.addWidget(splitter)

        self.setLayout(main_layout)

    def create_left_panel(self, parent):
        """创建左侧面板 - 分组列表"""
        left_widget = QWidget()
        left_layout = QVBoxLayout()
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(10)

        # 分组列表标题
        group_title = StrongBodyLabel("联系人分组")
        left_layout.addWidget(group_title)

        # 分组列表
        self.group_list = ListWidget()
        self.group_list.itemClicked.connect(self.on_group_selected)
        left_layout.addWidget(self.group_list)

        # 增加新分组按钮
        add_group_btn = PushButton("+ 新增分组")
        add_group_btn.clicked.connect(self.add_new_group)
        left_layout.addWidget(add_group_btn)

        left_widget.setLayout(left_layout)
        parent.addWidget(left_widget)

    def create_right_panel(self, parent):
        """创建右侧面板 - 联系人表格（重构为布局结构，避免遮挡）"""
        right_widget = QWidget()
        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)
        right_widget.setLayout(right_layout)

        # 创建内容容器（搜索框 + 表格）
        content_container = QWidget()
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(10)
        content_container.setLayout(content_layout)

        # 搜索框
        self.search_edit = LineEdit()
        self.search_edit.setClearButtonEnabled(True)
        self.search_edit.setPlaceholderText("搜索联系人（昵称或备注）...")
        self.search_edit.textChanged.connect(self.filter_contacts)
        content_layout.addWidget(self.search_edit)

        # 联系人表格
        self.contact_table = TableWidget()
        self.contact_table.setBorderVisible(True)
        self.contact_table.setBorderRadius(8)
        self.contact_table.setColumnCount(4)
        self.contact_table.setHorizontalHeaderLabels(["", "昵称", "备注", "分组"])

        # 表格设置
        self.contact_table.setSelectionBehavior(TableWidget.SelectionBehavior.SelectRows)
        self.contact_table.setEditTriggers(TableWidget.EditTrigger.NoEditTriggers)
        self.contact_table.setAlternatingRowColors(True)
        self.contact_table.verticalHeader().setVisible(False)  # 隐藏纵向表头

        # 设置列宽
        self.contact_table.setColumnWidth(0, 60)  # checkbox列
        self.contact_table.setColumnWidth(1, 200)  # 昵称列
        self.contact_table.setColumnWidth(2, 200)  # 备注列
        self.contact_table.horizontalHeader().setStretchLastSection(True)  # 分组列自适应

        # 连接信号
        self.contact_table.itemChanged.connect(self.on_contact_checkbox_changed)

        content_layout.addWidget(self.contact_table)

        # 将内容容器添加到右侧面板
        right_layout.addWidget(content_container)

        # 创建底部操作面板（不再是浮层）
        self.create_bottom_panel(right_layout)

        # 将右侧面板添加到分割器
        parent.addWidget(right_widget)

        # 保存引用
        self.right_panel_widget = right_widget
        self.content_container = content_container

    

    def create_bottom_panel(self, parent_layout):
        """创建底部操作面板（整合到布局中）- 主题感知版本"""
        # 底部面板容器 - 使用正常布局，不再绝对定位
        self.bottom_panel = QFrame()
        self.bottom_panel.setFrameStyle(QFrame.Shape.Box)
        self.bottom_panel.setFixedHeight(60)  # 固定高度

        # 根据当前主题设置颜色
        if isDarkTheme():
            bg_color = "#2d2d30"
            border_color = "#3e3e42"
            text_color = "#ffffff"
            button_bg = "#0e639c"
            button_hover = "#1177bb"
            button_pressed = "#0c4d7a"
        else:
            bg_color = "#ffffff"
            border_color = "#cccccc"
            text_color = "#333333"
            button_bg = "#007acc"
            button_hover = "#005a9e"
            button_pressed = "#004a80"

        self.bottom_panel.setStyleSheet(f"""
            QFrame {{
                background-color: {bg_color};
                border: 1px solid {border_color};
                border-radius: 5px;
            }}
        """)

        # 初始隐藏
        self.bottom_panel.setVisible(False)

        bottom_layout = QHBoxLayout()
        bottom_layout.setContentsMargins(20, 15, 20, 15)

        # 左侧 - 选择状态
        self.selection_label = BodyLabel("已选0人")
        self.selection_label.setStyleSheet(f"color: {text_color};")
        bottom_layout.addWidget(self.selection_label)

        self.cancel_selection_btn = PushButton("取消选择")
        self.cancel_selection_btn.clicked.connect(self.cancel_selection)
        bottom_layout.addWidget(self.cancel_selection_btn)

        bottom_layout.addStretch()

        # 右侧 - 操作按钮
        self.remove_group_btn = PushButton("移除分组")
        self.remove_group_btn.clicked.connect(self.remove_from_group)
        bottom_layout.addWidget(self.remove_group_btn)

        self.add_group_btn = PushButton("添加分组")
        self.add_group_btn.clicked.connect(self.add_to_group)
        bottom_layout.addWidget(self.add_group_btn)

        self.bottom_panel.setLayout(bottom_layout)

        # 设置按钮样式
        button_style = f"""
            QPushButton {{
                background-color: {button_bg};
                color: white;
                border: none;
                border-radius: 4px;
                padding: 6px 12px;
                font-weight: 500;
                min-width: 80px;
            }}
            QPushButton:hover {{
                background-color: {button_hover};
            }}
            QPushButton:pressed {{
                background-color: {button_pressed};
                padding: 7px 11px 5px 13px;
            }}
            QPushButton:disabled {{
                background-color: #888888;
                color: #cccccc;
            }}
        """

        self.cancel_selection_btn.setStyleSheet(button_style)
        self.remove_group_btn.setStyleSheet(button_style)
        self.add_group_btn.setStyleSheet(button_style)

        # 创建高度动画（替代几何动画）
        self.bottom_animation = QPropertyAnimation(self.bottom_panel, b"maximumHeight")
        self.bottom_animation.setDuration(300)
        self.bottom_animation.setStartValue(0)
        self.bottom_animation.setEndValue(60)

        # 将底部面板添加到布局
        parent_layout.addWidget(self.bottom_panel)

    def eventFilter(self, obj, event):
        """事件过滤器 - 布局版本不再需要处理大小变化"""
        # 布局版本不再需要手动处理大小变化
        return super().eventFilter(obj, event)

    def set_default_group_selection(self):
        """设置默认选中无分组"""
        # 找到无分组项并选中
        for i in range(self.group_list.count()):
            item = self.group_list.item(i)
            group_data = item.data(Qt.ItemDataRole.UserRole)
            if group_data and group_data['id'] == 0:  # 无分组ID为0
                self.group_list.setCurrentItem(item)
                self.current_group = group_data
                # 显示无分组的联系人
                self.on_group_selected(item)
                break

    def update_bottom_panel_geometry(self):
        """更新底部面板几何信息（布局版本，不再需要）"""
        # 布局版本不再需要手动更新几何信息
        pass

    def load_groups(self):
        """从JSON文件加载分组数据"""
        try:
            # 使用分组管理器从JSON文件加载数据
            self.groups = self.group_manager.load_groups()
            self.refresh_group_list()
        except Exception as e:
            print(f"加载分组数据失败: {e}")
            # 如果加载失败，使用默认分组
            self.groups = [{"id": 0, "name": "无分组", "count": 0}]
            self.refresh_group_list()

    def init_no_group_contacts(self):
        """初始化的时候获取无分组联系人列表"""
        try:
            db = self.global_manager.get_database()
            if not db:
                print("无法获取数据库连接")
                return 0
            
            result = db.select(
                    "t_contacts",
                    where="(contact_groups IS NULL OR contact_groups = '') AND status = 1"
                )
        except Exception as e:
            print(f"获取分组人数失败: {e}")
            return 0

    def get_group_contact_count(self, group_id):
        """从数据库获取分组中的联系人数量（实时统计）"""
        try:
            db = self.global_manager.get_database()
            if not db:
                print("无法获取数据库连接")
                return 0

            # 根据分组ID获取分组名称
            group_info = None
            for group in self.groups:
                if group['id'] == group_id:
                    group_info = group
                    break

            if not group_info:
                return 0

            group_name = group_info['name']

            # 统计分组人数
            if group_id == 0:  # 无分组
                # 查询contact_groups为空且status=1的联系人
                result = db.select(
                    "t_contacts",
                    where="(contact_groups IS NULL OR contact_groups = '') AND status = 1"
                )
            else:  # 其他分组
                # 查询contact_groups包含分组名称且status=1的联系人
                # 使用LIKE进行模糊匹配，前后加逗号确保精确匹配
                result = db.select(
                    "t_contacts",
                    where="contact_groups LIKE ? AND status = 1",
                    params=(f"%{group_name}%",)
                )

            return len(result) if result else 0

        except Exception as e:
            print(f"获取分组人数失败: {e}")
            return 0

    def refresh_group_list(self):
        """刷新分组列表显示，使用数据库实时统计人数"""
        self.group_list.clear()

        for group in self.groups:
            # 从数据库实时获取分组人数
            actual_count = self.get_group_contact_count(group['id'])

            # 更新分组数据中的count字段
            group['count'] = actual_count

            # 显示分组名称和实时人数
            item_text = f"{group['name']} ({actual_count})"
            item = QListWidgetItem(item_text)
            item.setData(Qt.ItemDataRole.UserRole, group)
            self.group_list.addItem(item)

    def load_contacts(self):
        """加载联系人数据（强制从数据库获取准确数据）"""
        try:
            # 优先从数据库获取准确的联系人数据
            db = self.global_manager.get_database()
            if db:
                # 从数据库获取所有启用的联系人
                self.contacts = db.select("t_contacts", where="status = 1", order_by="nickname")
                print(f"从数据库成功加载 {len(self.contacts)} 个联系人")
            else:
                # 数据库不可用，使用传入的数据但显示警告
                print("⚠️ 数据库连接不可用，使用传入的联系人数据")
                self.contacts = self.contacts or []

        except Exception as e:
            print(f"❌ 从数据库加载联系人失败: {e}")
            # 数据库查询失败，回退到传入的数据
            self.contacts = self.contacts or []

        # 保存原始数据副本（用于内存过滤时的备用）
        self.original_contacts = self.contacts.copy()
        self.display_contacts()

    def display_contacts(self, contacts=None):
        """显示联系人列表"""
        if contacts is None:
            contacts = self.contacts

        self.contact_table.clearContents()
        self.contact_table.setRowCount(len(contacts))

        for row, contact in enumerate(contacts):
            # Checkbox列
            checkbox_item = QTableWidgetItem()
            checkbox_item.setCheckState(Qt.CheckState.Unchecked)
            checkbox_item.setData(Qt.ItemDataRole.UserRole, contact)
            self.contact_table.setItem(row, 0, checkbox_item)

            # 昵称
            nickname = contact.get('nickname', '') or contact.get('wechat_no', '')
            self.contact_table.setItem(row, 1, QTableWidgetItem(nickname))

            # 备注
            remark = contact.get('remark', '')
            self.contact_table.setItem(row, 2, QTableWidgetItem(remark))

            # 分组
            group_name = self.get_contact_group_name_from_field(contact.get('contact_groups', ''))
            self.contact_table.setItem(row, 3, QTableWidgetItem(group_name))

    def get_contact_group_name(self, group_id):
        """获取联系人分组名称（基于group_id - 保留用于兼容性）"""
        if not group_id:
            return "无分组"

        for group in self.groups:
            if group['id'] == group_id:
                return group['name']

        return "无分组"

    def get_contact_group_name_from_field(self, contact_groups):
        """根据contact_groups字段获取联系人分组名称"""
        if not contact_groups or contact_groups.strip() == '':
            return "无分组"

        # 返回第一个分组名称，或者完整的分组字符串
        groups = [g.strip() for g in contact_groups.split(',') if g.strip()]
        if len(groups) == 0:
            return "无分组"
        elif len(groups) == 1:
            return groups[0]
        else:
            # 如果有多个分组，显示第一个分组名称和数量
 
            # return f"{groups[0]} (+{len(groups)-1})"
            return contact_groups

    def on_group_selected(self, item):
        """分组选择事件 - 只有切换不同分组时才执行操作"""
        group_data = item.data(Qt.ItemDataRole.UserRole)
        if not group_data:
            return

        # 如果点击的是当前已选中的分组，不做任何操作
        if self.current_group and self.current_group['id'] == group_data['id']:
            return

        self.current_group = group_data

        # 根据分组从数据库实时查询联系人
        try:
            db = self.global_manager.get_database()
            if not db:
                print("❌ 无法获取数据库连接")
                # 数据库不可用时显示空列表，避免显示错误数据
                self.contacts = []
                self.log_message.emit("⚠️ 数据库连接失败，无法加载分组联系人", "warning")
                return

            if group_data['id'] == 0:  # 无分组
                # 查询contact_groups为空且status=1的联系人
                self.contacts = db.select(
                    "t_contacts",
                    where="(contact_groups IS NULL OR contact_groups = '') AND status = 1",
                    order_by="nickname"
                )
                print(f"✅ 成功加载无分组联系人：{len(self.contacts)} 个")
            else:  # 其他分组
                # 查询contact_groups包含分组名称且status=1的联系人
                group_name = group_data['name']
                self.contacts = db.select(
                    "t_contacts",
                    where="contact_groups LIKE ? AND status = 1",
                    params=(f"%{group_name}%",),
                    order_by="nickname"
                )
                print(f"✅ 成功加载分组 '{group_name}' 的联系人：{len(self.contacts)} 个")

        except Exception as e:
            print(f"❌ 从数据库查询分组联系人失败: {e}")
            # 数据库查询失败时显示错误信息，回退到空列表
            self.contacts = []
            # 显示友好的错误提示
            from tools.fluent_message_box import FluentDialog
            FluentDialog.error(self, "数据加载失败", f"无法加载分组联系人：{str(e)}")

        # 切换分组时：关闭浮层并清空checkbox
        self.clear_all_selections()
        self.display_contacts()

        # 立即隐藏浮层（无需动画）
        self.bottom_panel.setVisible(False)

    def filter_contacts(self, search_text):
        """搜索过滤联系人 - 搜索时关闭浮层并清空checkbox"""
        # 清除分组选中的分组
        self.current_group = None  # 重置当前分组
        if self.group_list.currentItem():
            self.group_list.setCurrentItem(None)  # 清除列表选中状态

        if not search_text.strip():
            try:
                db = self.global_manager.get_database()
                if db:
                    self.contacts = db.select("t_contacts", where="status = 1", order_by="nickname")
                else:
                    print("❌ 无法获取数据库连接")
                    self.contacts = []
            except Exception as e:
                print(f"❌ 从数据库查询所有联系人失败: {e}")
                self.contacts = []
        else:
            # 搜索当前分组内的联系人
            search_text = search_text.lower()
            try:
                db = self.global_manager.get_database()
                if not db:
                    print("无法获取数据库连接")
                    return

                # 搜索所有联系人
                all_contacts = db.select("t_contacts", where="status = 1", order_by="nickname")
                self.contacts = [c for c in all_contacts
                                if (search_text in (c.get('nickname', '') or '').lower() or
                                    search_text in (c.get('remark', '') or '').lower())]

            except Exception as e:
                print(f"❌ 搜索联系人失败: {e}")
                # 数据库查询失败时显示错误信息
                self.contacts = []
                print(f"⚠️ 搜索过滤失败：{str(e)}")

        # 搜索时：关闭浮层并清空checkbox
        self.clear_all_selections()
        self.display_contacts()

        # 立即隐藏浮层（无需动画）
        self.bottom_panel.setVisible(False)

    def on_contact_checkbox_changed(self, item):
        """联系人checkbox状态改变 - 增强版防抖处理"""
        if item.column() != 0:  # 只处理checkbox列
            return

        contact = item.data(Qt.ItemDataRole.UserRole)
        if not contact:
            return

        # 检查属性是否存在，如果不存在则初始化（防御性编程）
        if not hasattr(self, '_checkbox_timer'):
            self._checkbox_timer = None
            self._pending_checkbox_changes = set()

        # 使用QTimer延迟处理，避免快速连续点击导致的冲突
        if self._checkbox_timer is None:
            self._checkbox_timer = QTimer()
            self._checkbox_timer.setSingleShot(True)
            self._checkbox_timer.timeout.connect(self._process_checkbox_changes)
        else:
            self._checkbox_timer.stop()

        # 临时存储变化，等待延迟处理
        self._pending_checkbox_changes.add((contact['id'], item.checkState() == Qt.CheckState.Checked))
        self._checkbox_timer.start(100)  # 100ms延迟

    def _process_checkbox_changes(self):
        """处理累积的checkbox变化"""
        # 检查属性是否存在，如果不存在则初始化（防御性编程）
        if not hasattr(self, '_pending_checkbox_changes'):
            self._pending_checkbox_changes = set()

        if not self._pending_checkbox_changes:
            return

        for contact_id, is_checked in self._pending_checkbox_changes:
            if is_checked:
                self.selected_contacts.add(contact_id)
            else:
                self.selected_contacts.discard(contact_id)

        self._pending_checkbox_changes.clear()
        self.update_bottom_panel()

    def update_bottom_panel(self):
        """更新底部操作面板 - 修复状态竞争问题"""
        selected_count = len(self.selected_contacts)

        # 如果动画正在运行，延迟更新，但记录当前目标状态
        if self._animation_running:
            # 记录目标状态，而不是简单延迟重试
            self._target_visibility = selected_count > 0
            QTimer.singleShot(150, lambda: self._check_animation_state())
            return

        # 清除目标状态记录
        self._target_visibility = None

        if selected_count > 0:
            # 显示底部面板
            self.selection_label.setText(f"已选{selected_count}人")

            # 根据当前状态调整按钮
            is_ungroup = self.current_group and self.current_group['id'] == 0
            is_search = bool(self.search_edit.text().strip())

            if is_ungroup or is_search:
                # 无分组或搜索状态：只显示添加分组按钮
                self.remove_group_btn.setVisible(False)
            else:
                # 普通分组：显示移除和添加分组按钮
                self.remove_group_btn.setVisible(True)

            # 显示浮层（带动画效果）
            if not self.bottom_panel.isVisible():
                self.show_bottom_panel_with_animation()

        else:
            # 隐藏底部面板
            self.hide_bottom_panel_with_animation()

    def _check_animation_state(self):
        """检查动画状态并恢复目标显示状态"""
        if self._animation_running:
            # 如果动画还在运行，继续等待
            QTimer.singleShot(50, lambda: self._check_animation_state())
            return

        # 动画已完成，根据目标状态更新
        if self._target_visibility is not None:
            target_visible = self._target_visibility
            self._target_visibility = None

            if target_visible and not self.bottom_panel.isVisible():
                self.show_bottom_panel_with_animation()
            elif not target_visible and self.bottom_panel.isVisible():
                self.hide_bottom_panel_with_animation()

    def show_bottom_panel_with_animation(self):
        """显示底部面板（带动画）- 布局版本"""
        # 如果动画正在运行，标记待处理状态
        if self._animation_running:
            self._pending_visibility_change = True
            return

        # 防止重复显示
        if self.bottom_panel.isVisible() and not self._animation_running:
            return

        self._animation_running = True

        # 停止任何正在运行的动画
        self.bottom_animation.stop()

        # 设置面板可见
        self.bottom_panel.setVisible(True)

        # 设置动画（从高度0到60）
        self.bottom_animation.setStartValue(0)
        self.bottom_animation.setEndValue(60)

        # 动画完成回调
        def on_show_animation_finished():
            self._animation_running = False
            if self._pending_visibility_change:
                self._pending_visibility_change = False
                # 重新检查当前状态 - 使用目标状态
                QTimer.singleShot(50, lambda: self._check_animation_state())
            elif self._target_visibility is not None:
                # 如果有目标状态，检查是否需要调整
                QTimer.singleShot(50, lambda: self._check_animation_state())

        # 关键：先断开之前的所有连接，确保只有一个回调
        try:
            self.bottom_animation.finished.disconnect()
        except TypeError:
            # 如果没有连接的回调，disconnect会抛出TypeError，忽略即可
            pass

        self.bottom_animation.finished.connect(on_show_animation_finished)
        self.bottom_animation.start()

    def hide_bottom_panel_with_animation(self):
        """隐藏底部面板（带动画）- 布局版本"""
        if not self.bottom_panel.isVisible():
            return

        # 设置动画（从高度60到0）
        self.bottom_animation.setStartValue(60)
        self.bottom_animation.setEndValue(0)

        # 关键：先断开之前的所有连接，再连接新的回调
        self.bottom_animation.finished.disconnect()
        self.bottom_animation.finished.connect(self._on_hide_animation_finished)

        self.bottom_animation.start()

    def _on_hide_animation_finished(self):
        """隐藏动画完成回调 - 布局版本"""
        self.bottom_panel.setVisible(False)
        # 重置最大高度，为下次显示做准备
        self.bottom_panel.setMaximumHeight(60)

    def clear_all_selections(self):
        """清空所有表格中的checkbox选择"""
        self.selected_contacts.clear()

        # 清除表格中所有行的checkbox
        for row in range(self.contact_table.rowCount()):
            item = self.contact_table.item(row, 0)  # checkbox列
            if item:
                item.setCheckState(Qt.CheckState.Unchecked)

    def cancel_selection(self):
        """取消选择"""
        self.clear_all_selections()
        self.update_bottom_panel()

    def add_new_group(self):
        """添加新分组"""
        # 创建自定义输入对话框
        dialog = QDialog(self)
        dialog.setWindowTitle("添加分组")
        dialog.setModal(True)
        dialog.resize(300, 150)

        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # 提示标签
        label = BodyLabel("请输入新分组名称：")
        layout.addWidget(label)

        # 输入框
        input_edit = LineEdit()
        input_edit.setPlaceholderText("分组名称")
        layout.addWidget(input_edit)

        # 按钮
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        cancel_btn = PushButton("取消")
        cancel_btn.clicked.connect(dialog.reject)
        button_layout.addWidget(cancel_btn)

        ok_btn = PrimaryPushButton("确定")
        ok_btn.clicked.connect(dialog.accept)
        button_layout.addWidget(ok_btn)

        layout.addLayout(button_layout)
        dialog.setLayout(layout)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            group_name = input_edit.text().strip()
            if group_name:
                self.create_new_group(group_name)

    def create_new_group(self, group_name):
        """创建新分组并保存到JSON文件"""
        try:
            # 使用分组管理器添加新分组
            new_group = self.group_manager.add_group(group_name)

            # 更新本地列表
            self.groups.append(new_group)
            self.refresh_group_list()

            print(f"创建分组成功：{group_name} (ID: {new_group['id']})")
            return True

        except ValueError as e:
            # 分组已存在
            FluentDialog.warning(self, "提示", str(e))
            return False
        except Exception as e:
            # 其他错误
            error_msg = f"创建分组失败：{str(e)}"
            print(error_msg)
            FluentDialog.error(self, "错误", error_msg)
            return False

    def remove_from_group(self):
        """从分组中移除联系人 - 更新数据库并重新加载"""
        if not self.current_group or self.current_group['id'] == 0:
            return

        if not self.selected_contacts:
            return

        try:
            db = self.global_manager.get_database()
            if not db:
                FluentDialog.error(self, "错误", "无法连接数据库")
                return

            print(f"从分组 '{self.current_group['name']}' 中移除联系人: {self.selected_contacts}")

            # 获取当前分组名称
            current_group_name = self.current_group['name']
            updated_count = 0

            # 从数据库中更新选中的联系人
            for contact_id in self.selected_contacts:
                # 查询现有contact_groups字段值
                existing_result = db.select("t_contacts",
                                          where="id = ?",
                                          params=(contact_id,))

                if existing_result and len(existing_result) > 0:
                    existing_groups = existing_result[0].get('contact_groups', '') or ''

                    # 从现有分组中移除当前分组
                    if existing_groups:
                        # 分割并清理分组列表
                        groups = [g.strip() for g in existing_groups.split(',') if g.strip()]
                        # 移除当前分组
                        if current_group_name in groups:
                            groups.remove(current_group_name)

                        # 重新组合分组字符串
                        new_groups = ', '.join(groups) if groups else ''

                        # 更新数据库
                        from datetime import datetime
                        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        db.update("t_contacts",
                                {
                                    "contact_groups": new_groups,
                                    "update_time": current_time
                                },
                                "id = ?", (contact_id,))
                        updated_count += 1

            print(f"成功从分组中移除 {updated_count} 个联系人")

            # 关键修复：强制重新加载当前分组的联系人数据
            # 保存当前分组信息
            current_group = self.current_group
            current_item = self.group_list.currentItem()

            # 临时清空当前分组，绕过on_group_selected的早期返回检查
            self.current_group = None

            # 重新加载分组数据（这会强制从数据库重新查询）
            if current_item:
                self.on_group_selected(current_item)

            # 确保当前分组信息正确恢复
            self.current_group = current_group

            # 刷新分组列表并重新统计人数
            self.refresh_group_list()

            self.selected_contacts.clear()
            self.update_bottom_panel()

        except Exception as e:
            error_msg = f"从分组中移除联系人失败：{str(e)}"
            print(error_msg)
            FluentDialog.error(self, "错误", error_msg)

    def add_to_group(self):
        """添加联系人到分组 - 使用ContactGroupSettingDialog"""
        if not self.selected_contacts:
            return

        # 获取选中的联系人详细信息
        selected_contacts_info = []
        for contact_id in self.selected_contacts:
            for contact in self.original_contacts:
                if contact['id'] == contact_id:
                    selected_contacts_info.append(contact)
                    break

        if not selected_contacts_info:
            return

        # 创建分组设置对话框
        dialog = ContactGroupSettingDialog(
            parent=self,
            global_manager=self.global_manager,
            selected_contacts=selected_contacts_info
        )

        # 显示对话框并等待用户操作
        if dialog.exec() == QDialog.DialogCode.Accepted:
            # 分组设置成功，刷新显示
            self.refresh_after_group_update()

    def refresh_after_group_update(self):
        """分组更新后刷新显示，包括重新统计分组人数 - 使用强制刷新机制"""
        # 关键修复：强制重新加载当前分组的联系人数据（与remove_from_group保持一致）
        # 保存当前分组信息
        current_group = self.current_group
        current_item = self.group_list.currentItem()

        if current_item:
            # 临时清空当前分组，绕过on_group_selected的早期返回检查
            self.current_group = None

            # 重新加载分组数据（这会强制从数据库重新查询）
            self.on_group_selected(current_item)

            # 确保当前分组信息正确恢复
            self.current_group = current_group
        else:
            # 如果没有当前分组，回退到原始加载逻辑
            self.load_contacts()

        # 清空选择状态
        self.selected_contacts.clear()
        self.update_bottom_panel()

        # 刷新分组列表并重新统计人数
        self.refresh_group_list()

    def add_contacts_to_group(self, group_id):
        """添加联系人到指定分组（仅UI演示）"""
        target_group = None
        for group in self.groups:
            if group['id'] == group_id:
                target_group = group
                break

        if not target_group:
            return

        print(f"添加联系人 {self.selected_contacts} 到分组 '{target_group['name']}'")

        # 更新本地数据
        for contact in self.original_contacts:
            if contact['id'] in self.selected_contacts:
                # 从原分组移除
                old_group_id = contact.get('group_id', 0)
                if old_group_id != 0:
                    for old_group in self.groups:
                        if old_group['id'] == old_group_id:
                            old_group['count'] -= 1
                            if old_group['count'] < 0:
                                old_group['count'] = 0
                            break

                # 添加到新分组
                contact['group_id'] = group_id
                target_group['count'] += 1

        # 刷新显示
        if self.current_group:
            self.on_group_selected(self.group_list.currentItem())
        else:
            self.display_contacts()

        self.refresh_group_list()
        self.selected_contacts.clear()
        self.update_bottom_panel()

    def _start_theme_check_timer(self):
        """启动主题检查定时器"""
        self._current_theme = isDarkTheme()
        self._theme_check_timer = QTimer()
        self._theme_check_timer.timeout.connect(self._check_theme_change)
        self._theme_check_timer.start(1000)  # 每秒检查一次

    def _check_theme_change(self):
        """检查主题是否发生变化"""
        current_theme = isDarkTheme()
        if current_theme != self._current_theme:
            self._current_theme = current_theme
            self._update_panel_styles()

    def _update_panel_styles(self):
        """更新面板和按钮样式以适应主题变化"""
        if not hasattr(self, 'bottom_panel') or not self.bottom_panel:
            return

        # 根据当前主题设置颜色
        if isDarkTheme():
            bg_color = "#2d2d30"
            border_color = "#3e3e42"
            text_color = "#ffffff"
            button_bg = "#0e639c"
            button_hover = "#1177bb"
            button_pressed = "#0c4d7a"
        else:
            bg_color = "#ffffff"
            border_color = "#cccccc"
            text_color = "#333333"
            button_bg = "#007acc"
            button_hover = "#005a9e"
            button_pressed = "#004a80"

        # 更新面板背景
        self.bottom_panel.setStyleSheet(f"""
            QFrame {{
                background-color: {bg_color};
                border: 1px solid {border_color};
                border-radius: 5px;
            }}
        """)

        # 更新标签颜色
        if hasattr(self, 'selection_label') and self.selection_label:
            self.selection_label.setStyleSheet(f"color: {text_color};")

        # 更新按钮样式
        button_style = f"""
            QPushButton {{
                background-color: {button_bg};
                color: white;
                border: none;
                border-radius: 4px;
                padding: 6px 12px;
                font-weight: 500;
                min-width: 80px;
            }}
            QPushButton:hover {{
                background-color: {button_hover};
            }}
            QPushButton:pressed {{
                background-color: {button_pressed};
                padding: 7px 11px 5px 13px;
            }}
            QPushButton:disabled {{
                background-color: #888888;
                color: #cccccc;
            }}
        """

        # 更新所有按钮样式
        buttons = [self.cancel_selection_btn, self.remove_group_btn, self.add_group_btn]
        for btn in buttons:
            if hasattr(btn, 'setStyleSheet') and btn:
                btn.setStyleSheet(button_style)

    def cleanup(self):
        """清理资源"""
        # 停止主题检查定时器
        if hasattr(self, '_theme_check_timer') and self._theme_check_timer:
            self._theme_check_timer.stop()
            self._theme_check_timer = None

        # 停止checkbox定时器（防御性编程）
        if hasattr(self, '_checkbox_timer') and self._checkbox_timer:
            self._checkbox_timer.stop()
            self._checkbox_timer = None

        # 清空待处理变化（防御性编程）
        if hasattr(self, '_pending_checkbox_changes'):
            self._pending_checkbox_changes.clear()

        # 停止动画
        if hasattr(self, 'bottom_animation'):
            self.bottom_animation.stop()
            # 断开所有动画回调，防止幽灵回调
            try:
                self.bottom_animation.finished.disconnect()
            except TypeError:
                pass

        # 布局版本清理
        if hasattr(self, 'bottom_panel') and self.bottom_panel:
            self.bottom_panel.setVisible(False)

        if hasattr(self, '_animation_running'):
            self._animation_running = False
        if hasattr(self, '_pending_visibility_change'):
            self._pending_visibility_change = False
        if hasattr(self, '_target_visibility'):
            self._target_visibility = None

    def closeEvent(self, event):
        """对话框关闭事件"""
        self.cleanup()
        event.accept()

class contactManager(ScrollArea):
    """ 联系人管理页面 """
    log_message = Signal(str, str)  # 消息内容，级别
    
    def __init__(self, parent=None, global_manager=None):
        super().__init__(parent)
        
        # 保存全局管理器引用
        self.mainWindow = parent
        self.global_manager = global_manager
        self.contacts = []  # 联系人数据列表
        self.initialized = False  # 初始化状态标记
        self.fetch_worker = None  # 获取工作线程
        self.save_worker = None  # 保存工作线程
        self._threads_cleaned_up = False  # 线程清理标记
        self._is_refreshing_contacts = False  # 刷新状态标记
        
        # 日志处理相关 - 解决初始化时序问题
        self._log_buffer = []  # 日志缓冲区（UI创建前的日志）
        self._log_text_ready = False  # UI日志组件是否就绪
        
        self.setObjectName("contact-manager")
        self.setup_ui()
        self.applyStyleSheet()

        # 连接日志信号到临时处理方法（解决UI未创建时的日志处理问题）
        self.log_message.connect(self._on_log_message_buffered)
        
        # 检查微信连接状态并更新按钮
        self.update_wechat_button_status()
        
        # 连接微信状态变化信号
        if self.global_manager:
            self.global_manager.wechat_status_changed.connect(self.on_wechat_status_changed)

    def setup_ui(self):
        """ 初始化联系人管理UI """
        # 创建内部容器widget - 这是关键！
        self.view = QWidget(self)
        self.view.setObjectName('view')
        
        # 创建主布局
        main_layout = QVBoxLayout(self.view)
        main_layout.setContentsMargins(20, 20, 20, 20) # 统一边距
        main_layout.setSpacing(20)
        main_layout.setAlignment(Qt.AlignTop)
        
        # 设置滚动区域属性
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setWidget(self.view)
        self.setWidgetResizable(True)

        # 创建工具栏 
        self.create_toolbar(main_layout)
        
        # 创建主内容区域
        self.create_main_content(main_layout)
        
        self.setLayout(main_layout)

        # 使用定时器延迟加载联系人，确保 UI 完全初始化
        QTimer.singleShot(100, self.delayed_load_contacts)
    
    def delayed_load_contacts(self):
        """延迟加载联系人 - 严格按照三步执行"""
        try:
            # 第一步：加载日志（同时显示在全局日志和本地面板）
            self.log_message.emit("⏳ 正在初始化联系人列表...", "info")
            
            # 第二步：获取数据库中的联系人
            self.initialize_database_connection()
            
            # 第三步：将联系人加载到表格里
            self.load_contacts()
            
        except Exception as e:
            self.log_message.emit(f"❌ 联系人页面初始化失败：{str(e)}", "error")
            import traceback
            self.log_message.emit(f"❌ 详细错误：{traceback.format_exc()}", "error")
    
    def initialize_database_connection(self):
        """检查并确认数据库连接状态"""
        try:
            if not self.global_manager:
                append_log("❌ 全局管理器未初始化，无法连接数据库", "error")
                return False
                
            # 检查数据库管理器是否存在
            db_manager = self.global_manager.get_database()
            if db_manager is None:
                append_log("❌ 数据库管理器未初始化，程序启动时可能初始化失败", "error")
                return False
            
            # 测试数据库连接（同时显示在全局日志和本地面板）
            self.log_message.emit("🔍 正在测试数据库连接...", "info")
            db_manager.select("t_contacts", limit=1)
            self.log_message.emit("✅ 数据库连接测试通过", "success")
            return True
            
        except Exception as e:
            append_log(f"❌ 数据库连接测试失败: {str(e)}", "error")
            return False
    
    def load_contacts(self):
        """加载联系人列表"""
        try:
            # 检查是否有全局管理器
            if not self.global_manager:
                append_log("❌ 全局管理器未初始化，无法加载联系人", "error")
                self.contacts = []
                self.display_contacts()
                # show_error(self, "初始化失败", "全局管理器未初始化")
                FluentDialog.error(self, "初始化失败", "全局管理器未初始化")
                return
                
            db = self.global_manager.get_database()
            if db is None:
                append_log("❌ 数据库实例为None，检查程序启动时的初始化流程", "error")
                self.contacts = []
                self.display_contacts()
                # show_error(self, "数据库未就绪", "数据库实例未正确初始化")
                FluentDialog.error(self, "数据库未就绪", "数据库实例未正确初始化")
                return
                
            self.log_message.emit("📋 开始加载联系人列表...", "info")
            
            # 先检查表是否存在
            try:
                # 尝试查询，如果表不存在会抛出异常
                test_query = db.select("t_contacts", limit=1)
            except Exception as table_error:
                append_log(f"❌ 数据库表检查失败：{str(table_error)}", "error")
                self.contacts = []
                self.display_contacts()
                return
            
            # 加载联系人数据
            self.contacts = db.select("t_contacts", where="status = 1", order_by="nickname")
            
            # 如果没有数据，显示提示
            if not self.contacts:
                append_log('⚠️ 您还没有获取微信联系人，请点击"获取微信联系人按钮"获取联系人...', "warning")
            
            self.display_contacts()
            self.log_message.emit(f"✅ 联系人加载完成，共显示 {len(self.contacts)} 个联系人", "success")
            
            self.createDeskTopRightInfoBar(
                title="系统就绪", 
                content="联系人管理功能已就绪，请开始操作~", 
                infoType=4, 
                parent=self
            )
            # 初始化按钮状态
            self.update_button_states()
            
            self.initialized = True
            
        except Exception as e:
            error_msg = f"❌ 加载联系人失败：{str(e)}"
            append_log(error_msg, "error")
            self.contacts = []
            self.display_contacts()
            # show_error(self, "数据加载失败", error_msg)
            FluentDialog.error(self, "数据加载失败", error_msg)
    
    def display_contacts(self):
        """显示联系人列表"""
        # 先清除选择状态和详情面板
        self.contact_table.clearSelection()
        self.detail_text.clear()
        
        # 然后重新填充表格
        self.contact_table.setRowCount(len(self.contacts))
        
        for row, contact in enumerate(self.contacts):
            self.set_table_row_data(row, contact)
    
    def set_table_row_data(self, row, contact):
        """设置表格行数据"""
        
        # 添加数据到表格（所有字段都显示）
        self.contact_table.setItem(row, 0, QTableWidgetItem(contact['wechat_no'] or ''))
        self.contact_table.setItem(row, 1, QTableWidgetItem(contact['nickname'] or ''))
        self.contact_table.setItem(row, 2, QTableWidgetItem(contact['phone'] or ''))
        self.contact_table.setItem(row, 3, QTableWidgetItem(contact['area'] or ''))
        self.contact_table.setItem(row, 4, QTableWidgetItem(contact['remark'] or ''))
        self.contact_table.setItem(row, 5, QTableWidgetItem(contact['calling'] or ''))
        self.contact_table.setItem(row, 6, QTableWidgetItem(contact['birthday'] or ''))

        # 朋友圈互动
        friend_circle = "可互动" if contact['friend_circle'] == 1 else "不互动"
        self.contact_table.setItem(row, 7, QTableWidgetItem(friend_circle))
        
        # 私信消息
        private_message = "可发消息" if contact['private_message'] == 1 else "不发消息"
        self.contact_table.setItem(row, 8, QTableWidgetItem(private_message))

        self.contact_table.setItem(row, 9, QTableWidgetItem(contact['wechat_tag'] or ''))
        self.contact_table.setItem(row, 10, QTableWidgetItem(contact['common_group'] or ''))
        self.contact_table.setItem(row, 11, QTableWidgetItem(contact['signature'] or ''))
        self.contact_table.setItem(row, 12, QTableWidgetItem(contact['source'] or ''))
        self.contact_table.setItem(row, 13, QTableWidgetItem(contact['create_time'] or ''))
    
    def update_table_row(self, row, contact):
        """更新表格中指定行的数据"""
        self.set_table_row_data(row, contact)
    
    def on_contact_selected(self):
        """选择联系人时显示详情"""
        # 如果正在刷新联系人，不处理选择事件
        if self._is_refreshing_contacts:
            return
            
        # 使用selectedRows()检查是否有实际选中
        selected_rows = self.contact_table.selectionModel().selectedRows()
        if selected_rows:
            # 获取第一个选中的行
            current_row = selected_rows[0].row()
            # 获取当前行的微信号，然后找到对应的联系人
            wechat_no_item = self.contact_table.item(current_row, 0)  # 微信号在第2列
            if wechat_no_item:
                wechat_no = wechat_no_item.text()
                # 在原始联系人列表中查找匹配的联系人
                contact = None
                for c in self.contacts:
                    if c['wechat_no'] == wechat_no:
                        contact = c
                        break
                if contact:
                    self.display_contact_detail(contact)
        
        # 更新按钮状态
        self.update_button_states()
    
    def display_contact_detail(self, contact):
        """显示联系人详情"""
        detail_text = f"""
<b>微信号:</b> {contact['wechat_no'] or ''}<br>
<b>昵称:</b> {contact['nickname'] or ''}<br>
<b>电话:</b> {contact['phone'] or ''}<br>
<b>地区:</b> {contact['area'] or ''}<br>
<b>微信标签:</b> {contact['wechat_tag'] or ''}<br>
<b>共同群聊:</b> {contact['common_group'] or '0'}<br>
<b>个性签名:</b> {contact['signature'] or ''}<br>
<b>备注:</b> {contact['remark'] or ''}<br>
<b>来源:</b> {contact['source'] or ''}<br>
<b>称呼:</b> {contact['calling'] or ''}<br>
<b>生日:</b> {contact['birthday'] or ''}<br>
<b>朋友圈:</b> {'能互动' if contact['friend_circle'] == 1 else '不互动'}<br>
<b>私信消息:</b> {'能发消息' if contact['private_message'] == 1 else '不发消息'}<br>
<b>创建时间:</b> {contact['create_time'] or ''}<br>
        """
        self.detail_text.setHtml(detail_text.strip())
    
    def _on_log_message_buffered(self, message, level):
        """临时日志处理方法 - 解决UI创建前的日志处理问题"""
        if self._log_text_ready:
            # UI已就绪，直接处理到本地面板
            self.on_log_message(message, level)
        else:
            # UI未就绪，先记录到全局日志并缓存
            append_log(message, level.lower())
            self._log_buffer.append((message, level))
    
    def on_log_message(self, message, level):
        """处理日志消息 - 同时更新全局日志和本地日志面板"""
        # 记录到全局日志系统
        append_log(message, level.lower())
        
        # 同时显示在页面本地的日志面板中
        try:
            # 根据级别设置不同的颜色
            color_map = {
                "info": "#17a2b8",       # 蓝色
                "success": "#28a745",    # 绿色
                "warning": "#ffc107",    # 黄色
                "error": "#dc3545",      # 红色
                "process": "#007bff"    # 蓝色（处理中状态）
            }
            color = color_map.get(level.lower(), "#6c757d")  # 默认灰色
            
            # 格式化时间戳
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # 添加到本地日志文本区域
            if hasattr(self, 'log_text') and self.log_text:
                self.log_text.append(f'<span style="color: {color};">[{timestamp}] {message}</span>')
                
                # 自动滚动到最新日志
                scrollbar = self.log_text.verticalScrollBar()
                if scrollbar:
                    scrollbar.setValue(scrollbar.maximum())
                    
        except Exception as e:
            # 如果本地日志显示失败，至少保证全局日志正常记录
            print(f"日志显示异常: {e}")
    
    def _flush_log_buffer(self):
        """刷新日志缓冲区 - 将UI创建前缓存的日志显示到本地面板"""
        if not self._log_buffer:
            return
            
        try:
            print(f"正在刷新 {len(self._log_buffer)} 条缓冲日志到本地面板...")
            for message, level in self._log_buffer:
                # 使用正式的日志处理方法显示到本地面板
                self.on_log_message(message, level)
            
            # 清空缓冲区
            self._log_buffer.clear()
            print("日志缓冲区刷新完成")
            
        except Exception as e:
            print(f"刷新日志缓冲区失败: {e}")

    def applyStyleSheet(self):
        """ 应用样式表 """
        StyleSheet.CONTACT_MANAGER.apply(self)
        
    def reloadStyleSheet(self):
        """ 重新加载样式表 """
        self.applyStyleSheet()

    def createDeskTopRightInfoBar(self, title: str, content: str, infoType: int, parent=None):
        """创建桌面右下角信息提示条 - 已重构为工具函数"""
        create_desktop_top_right_info_bar(title, content, infoType, parent)

    def on_show_info_bar(self, title: str, content: str, infoType: int, parent=None):
        """处理显示信息条的槽函数"""
        self.createDeskTopRightInfoBar(title, content, infoType, parent)

    def create_toolbar(self, main_layout):
        """创建工具栏 - 统一控件高度"""
        toolbar = QHBoxLayout()
        # 搜索框
        self.search_edit = LineEdit()
        self.search_edit.setClearButtonEnabled(True)
        self.search_edit.setPlaceholderText("搜索联系人...")
        self.search_edit.textChanged.connect(self.filter_contacts)
        toolbar.addWidget(self.search_edit)

        # 刷新按钮 - 现在使用统一的工具栏样式
        refresh_btn = PrimaryPushButton("刷新联系人")
        refresh_btn.clicked.connect(self.refresh_contacts)
        toolbar.addWidget(refresh_btn)

        # 获取微信联系人按钮
        fetch_btn = PushButton("获取微信联系人")
        fetch_btn.clicked.connect(self.fetch_wechat_contacts)
        toolbar.addWidget(fetch_btn)
        
        # 微信链接按钮 - 状态联动版本
        self.link_wechat_btn = PushButton(FIF.UPDATE, "微信未连接")
        self.link_wechat_btn.clicked.connect(self.connect_wechat)
        toolbar.addWidget(self.link_wechat_btn)
       

        # 添加工具栏并设置顶部间距为10px
        main_layout.addLayout(toolbar)
        main_layout.setSpacing(10)  # 设置布局间距为10px

    def create_main_content(self, main_layout):
        """创建主内容区域"""
        # 创建分割器
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 设置分割器大小策略 - 关键修复
        splitter.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # 左侧联系人列表
        self.create_contact_list(splitter)
        
        # 右侧详情和日志面板
        self.create_right_panel(splitter)
        
        splitter.setStretchFactor(0, 4)
        splitter.setStretchFactor(1, 1)
        
        # 确保分割器填充可用空间
        main_layout.addWidget(splitter, 1)  # 添加拉伸因子

    def create_contact_list(self, parent_layout):
        """创建联系人列表"""
        list_group = QGroupBox("联系人列表")
        list_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #cccccc;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
        """)
        list_layout = QVBoxLayout()
        list_layout.setContentsMargins(15, 15, 15, 15)  # 设置内边距为15像素，确保与边框有10+像素间距
        list_layout.setSpacing(10)  # 设置组件间距

        # 创建表格
        self.contact_table = TableWidget()
        self.contact_table.setBorderVisible(True)
        self.contact_table.setBorderRadius(8)
        self.contact_table.setColumnCount(14)
        
        self.contact_table.setHorizontalHeaderLabels([
            "微信号", "昵称", "电话", "地区", "微信备注", "称呼", "生日", 
            "朋友圈", "私信消息", "微信标签", "共同群聊", "个性签名", 
            "来源", "创建时间"
        ])

        # 设置表格属性
        self.contact_table.setSelectionBehavior(TableWidget.SelectionBehavior.SelectRows)
        self.contact_table.setEditTriggers(TableWidget.EditTrigger.NoEditTriggers)
        self.contact_table.setAlternatingRowColors(True)
        self.contact_table.verticalHeader().setDefaultAlignment(Qt.AlignCenter)
        
        # 启用横向滚动条
        self.contact_table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.contact_table.setHorizontalScrollMode(TableWidget.ScrollMode.ScrollPerPixel)
        
        # 设置列宽策略，允许横向滚动
        header = self.contact_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        header.setStretchLastSection(True)
        
        # 设置默认列宽
        column_widths = [120, 140, 100, 120, 120, 80, 120, 80, 100, 160, 80, 180, 180, 180]
        for i, width in enumerate(column_widths):
            if i < self.contact_table.columnCount():
                self.contact_table.setColumnWidth(i, width)

        # 连接信号
        self.contact_table.itemSelectionChanged.connect(self.on_contact_selected)
        self.contact_table.itemDoubleClicked.connect(self.edit_selected_contact)
        
        list_layout.addWidget(self.contact_table)
        
        # 添加按钮
        button_layout = QHBoxLayout()
        edit_btn = PushButton("编辑联系人")
        delete_btn = PushButton("删除联系人")
        group_btn = PushButton("联系人分组")
        
        edit_btn.clicked.connect(self.edit_selected_contact)
        delete_btn.clicked.connect(self.delete_selected_contact)
        group_btn.clicked.connect(self.group_contact)

        button_layout.addWidget(edit_btn)
        button_layout.addWidget(delete_btn)
        button_layout.addWidget(group_btn)
        button_layout.addStretch()
        
        list_layout.addLayout(button_layout)
        list_group.setLayout(list_layout)

        parent_layout.addWidget(list_group)

    def create_right_panel(self, parent):
        """创建右侧详情和日志面板"""
        # 创建一个垂直分割器来包含详情和日志面板
        right_splitter = QSplitter(Qt.Orientation.Vertical)
        right_splitter.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        # 创建详情面板
        detail_group = QGroupBox("联系人详情")
        detail_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #cccccc;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
        """)
        detail_layout = QVBoxLayout()
        detail_layout.setContentsMargins(15, 15, 15, 15)  # 设置内边距为15像素
        detail_layout.setSpacing(10)  # 设置组件间距

        # 创建文本区域显示详细信息
        self.detail_text = QTextEdit()
        self.detail_text.setReadOnly(True)
        self.detail_text.setFont(QFont("Arial", 10))
        self.detail_text.setMinimumHeight(280)  # 设置最小高度以避免滚动条

        detail_layout.addWidget(self.detail_text)
        detail_group.setLayout(detail_layout)
        right_splitter.addWidget(detail_group)

        # 创建日志面板
        log_group = QGroupBox("操作日志")
        log_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #cccccc;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
        """)

        log_layout = QVBoxLayout()
        log_layout.setContentsMargins(15, 15, 15, 15)  # 设置内边距为15像素
        log_layout.setSpacing(10)  # 设置组件间距
        
        # 创建日志文本区域
        self.log_text = QTextEdit()
        self.log_text.setObjectName("logText")
        self.log_text.setReadOnly(True)
        # self.log_text.setFont(QFont("Courier New", 10))
        # self.log_text.setStyleSheet("""
        #     QTextEdit {
        #         background-color: #1e1e1e;
        #         border: 1px solid #404040;
        #         border-radius: 5px;
        #         padding: 10px;
        #         font-family: 'Courier New';
        #         font-size: 14px;
        #         color: #ffffff;
        #     }
        # """)

        # 创建日志工具栏
        log_toolbar = QHBoxLayout()
        log_toolbar.setSpacing(10)  # 设置工具栏按钮间距
        clear_log_btn = PushButton("清空日志")
        clear_log_btn.clicked.connect(self.clear_log)
        log_toolbar.addWidget(clear_log_btn)
        log_toolbar.addStretch()
        
        log_layout.addLayout(log_toolbar)
        log_layout.addWidget(self.log_text)
        log_group.setLayout(log_layout)
        right_splitter.addWidget(log_group)
        
        # 标记UI日志组件就绪，并刷新缓冲的日志
        self._log_text_ready = True
        self._flush_log_buffer()
        
        # 设置分割器比例，优化详情面板和日志面板的空间分配
        right_splitter.setStretchFactor(0, 2)  # 详情面板 - 增加权重
        right_splitter.setStretchFactor(1, 3)  # 日志面板 - 保持相对比例
        
        parent.addWidget(right_splitter)

    def filter_contacts(self, search_text):
        """过滤联系人"""
        if not search_text:
            self.display_contacts()
            return
        
        search_text = search_text.lower()
        filtered_contacts = []
        for contact in self.contacts:
            if (search_text in (contact['nickname'] or '').lower() or
                search_text in (contact['remark'] or '').lower() or
                search_text in (contact['calling'] or '').lower() or
                search_text in (contact['wechat_no'] or '').lower()):
                filtered_contacts.append(contact)
        
        # 清除当前表格
        self.contact_table.setRowCount(len(filtered_contacts))
        for row, contact in enumerate(filtered_contacts):
            self.set_table_row_data(row, contact)

    def refresh_contacts(self):
        """刷新联系人"""
        self.log_message.emit("🔄 正在刷新联系人列表...", "info")
        self.load_contacts()
        self.search_edit.clear()
        self.log_message.emit("✅ 联系人列表已刷新", "success")

    def fetch_wechat_contacts(self):
        """获取微信联系人（使用后台线程）"""
        # 检查全局管理器和微信管理器
        if not self.global_manager or not self.global_manager.get_wechat_manager():
            append_log("❌ 微信管理器未初始化", "error")
            # show_error(self, "微信未连接", "微信管理器未初始化，无法获取联系人")
            FluentDialog.error(self, "微信未连接", "微信管理器未初始化，无法获取联系人")
            return
        
        wechat_manager = self.global_manager.get_wechat_manager()
        
        # 禁用获取按钮，防止重复点击
        self.set_fetch_button_enabled(False)
        self.search_edit.clear()
        
        # 创建获取工作线程
        self.fetch_worker = ContactFetchWorker(wechat_manager)
        self.fetch_worker.log_message.connect(self.on_log_message)
        self.fetch_worker.finished.connect(self.on_contacts_fetched)
        self.fetch_worker.error.connect(self.on_fetch_error)
        self.fetch_worker.show_info_bar.connect(self.on_show_info_bar)
        self.fetch_worker.start()
        
        # 显示获取进度对话框（不确定进度）- 使用更简洁的提示
        self.progress_dialog = FetchContactsProgressBox(
            "读取微信联系人", 
            "🔄 正在读取微信联系人\n\n此过程预计需要10~30分钟时间，请稍候...",
            self.mainWindow
        )
        # self.progress_dialog.setClosableOnMaskClicked(True)
        # self.progress_dialog.setDraggable(True)
        self.progress_dialog.show()


    def on_contacts_fetched(self, contacts):
        """联系人获取完成后的处理"""
        if not contacts or len(contacts) == 0:
            if hasattr(self, 'progress_dialog') and self.progress_dialog:
                self.progress_dialog.close()
            self.set_fetch_button_enabled(True)
            return
        
        # 关闭获取进度对话框
        if hasattr(self, 'progress_dialog') and self.progress_dialog:
            self.progress_dialog.close()
        
        # 开始保存联系人
        self.start_save_contacts(contacts)

    def start_save_contacts(self, contacts):
        """开始保存联系人"""
        if not self.global_manager or not self.global_manager.get_current_nickname():
            append_log("❌ 无法获取当前微信昵称，无法保存联系人", "error")
            return
        
        # 获取数据库实例
        db = self.global_manager.get_database()
        if not db:
            append_log("❌ 无法获取数据库连接", "error")
            return
        
        # 创建保存工作线程
        self.save_worker = ContactSaveWorker(contacts)
        self.save_worker.log_message.connect(self.on_log_message)
        self.save_worker.progress.connect(self.on_save_progress)
        self.save_worker.error.connect(self.on_save_error)
        self.save_worker.contact_data_ready.connect(self.on_contact_data_ready)
        self.save_worker.show_info_bar.connect(self.on_show_info_bar)
        self.save_worker.start()
        
        # 显示保存进度对话框（确定进度）- 使用更友好的提示
        self.save_progress_dialog = SaveContactsProgressBox(
            "保存微信联系人",
            "🔄 正在保存微信联系人\n\n正在处理数据，请稍候...",
            len(contacts),
            self.mainWindow
        )
        self.save_progress_dialog.show()

    def on_save_progress(self, current, total):
        """保存进度更新"""
        if hasattr(self, 'save_progress_dialog') and self.save_progress_dialog:
            self.save_progress_dialog.update_progress(current, total)

    def on_contact_data_ready(self, contact_data_list):
        """处理工作线程准备好的联系人数据"""
        try:
            db = self.global_manager.get_database()
            if not db:
                append_log("❌ 无法获取数据库连接", "error")
                self.on_save_error("数据库连接失败")
                return
            
            # 在主线程中执行数据库操作
            added_count = 0
            updated_count = 0
            total_count = len(contact_data_list)
            
            # 当前时间
            from datetime import datetime
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            for index, contact_data in enumerate(contact_data_list):
                wechat_no = contact_data['wechat_no']
                
                # 检查是否已存在
                existing = db.select("t_contacts", 
                                   where="wechat_no = ?", 
                                   params=(wechat_no,))
                
                if existing:
                    contact_data["update_time"] = current_time
                    db.update("t_contacts", contact_data, "wechat_no = ?", (wechat_no,))
                    updated_count += 1
                else:
                    # 插入新记录
                    contact_data['birthday'] = ''
                    contact_data['friend_circle'] = 1
                    contact_data['private_message'] = 1
                    contact_data['calling'] = ''
                    contact_data['send_status'] = 1
                    contact_data['status'] = 1
                    contact_data['create_time'] = current_time

                    db.insert("t_contacts", contact_data)
                    added_count += 1
                
                # 更新进度对话框 - 同时更新进度条和标签
                self.on_save_progress(index + 1, total_count)
                text = f"正在保存联系人... ({index + 1}/{total_count})"
                self.save_progress_dialog.contentLabel.setText(text)

                # 强制处理事件，确保UI及时更新
                from PySide6.QtWidgets import QApplication
                QApplication.instance().processEvents()
            
            append_log(f"✅ 数据库操作完成！新增：{added_count}，更新：{updated_count}", "success")
            
            # 数据库操作完成后，手动调用保存完成处理
            if self.save_worker and self.save_worker.isRunning():
                self.save_worker.wait()  # 等待线程结束
            self.on_contacts_saved(added_count, updated_count, 0)
            
        except Exception as e:
            self.on_save_error(str(e))

    def on_contacts_saved(self, added_count, updated_count, skipped_count):
        """联系人保存完成后的处理"""
        if hasattr(self, 'save_progress_dialog') and self.save_progress_dialog:
            self.save_progress_dialog.close()
        self.set_fetch_button_enabled(True)
        
        # 显示完成消息
        append_log(f"🎉 微信联系人保存完成！新增: {added_count}个, 更新: {updated_count}个, 跳过: {skipped_count}个", "success")
        
        # 设置刷新标志，避免选择事件处理
        self._is_refreshing_contacts = True
        
        # 重新加载联系人数据
        self.load_contacts()
        
        # 确保清空详情面板和选中状态
        self.detail_text.clear()
        self.contact_table.clearSelection()
        self.search_edit.clear()
        
        # 更新按钮状态
        self.update_button_states()
        
        # 重置刷新标志
        self._is_refreshing_contacts = False
        
        FluentDialog.success(self, "微信联系人同步完成", 
            f"新增: {added_count}个, 更新: {updated_count}个, 跳过: {skipped_count}个")
        # show_success(self, "微信联系人同步完成", 
        #     f"微信联系人已成功同步完成\n新增: {added_count}个, 更新: {updated_count}个, 跳过: {skipped_count}个")

    def on_fetch_error(self, error_msg):
        """处理获取错误"""
        if hasattr(self, 'progress_dialog') and self.progress_dialog:
            self.progress_dialog.close()
        self.set_fetch_button_enabled(True)
        append_log(f"❌ 获取微信联系人失败：{error_msg}", "error")
        # show_error(self, "微信数据获取失败", f"获取微信联系人失败: {error_msg}")
        FluentDialog.error(self, "微信数据获取失败", f"获取微信联系人失败: {error_msg}")

    def on_save_error(self, error_msg):
        """处理保存错误"""
        if hasattr(self, 'save_progress_dialog') and self.save_progress_dialog:
            self.save_progress_dialog.close()
        self.set_fetch_button_enabled(True)
        append_log(f"❌ 保存微信联系人失败：{error_msg}", "error")
        # show_error(self, "数据保存失败", f"保存微信联系人失败: {error_msg}")
        FluentDialog.error(self, "数据保存失败", f"保存微信联系人失败: {error_msg}")

    def edit_selected_contact(self):
        """编辑选中的联系人"""
        selected_rows = self.contact_table.selectionModel().selectedRows()
        if not selected_rows:
            # show_warning(self, "操作提示", "未选择任何联系人")
            FluentDialog.warning(self, "操作提示", "未选择任何联系人")
            return
        
        # 获取第一个选中的行
        current_row = selected_rows[0].row()
        
        # 获取微信号
        wechat_no_item = self.contact_table.item(current_row, 0)  # 微信号在第1列
        if not wechat_no_item:
            # show_warning(self, "数据获取失败", "无法获取联系人详细信息")
            FluentDialog.warning(self, "数据获取失败", "无法获取联系人详细信息")
            return
            
        wechat_no = wechat_no_item.text()
        
        # 在原始联系人列表中查找匹配的联系人
        contact = None
        for c in self.contacts:
            if c['wechat_no'] == wechat_no:
                contact = c
                break
                
        if not contact:
            # show_warning(self, "数据查找失败", "未找到对应的联系人记录")
            FluentDialog.warning(self, "数据查找失败", "未找到对应的联系人记录")
            return
        
        dialog = ContactEditorDialog(self, contact)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            try:
                contact_data = dialog.get_contact_data()
                if contact_data is None:
                    return  # 验证失败
                    
                from datetime import datetime
                current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                contact_data['update_time'] = current_time
                
                # 更新数据库
                db = self.global_manager.get_database()
                if db:
                    db.update("t_contacts", contact_data, "id = ?", (contact['id'],))
                    self.log_message.emit(f"✨ 更新联系人：{contact['nickname'] or contact['wechat_no'] or '未知'} (ID: {contact['id']})", "success")
                    
                    # 直接更新联系人列表中的数据
                    contact.update(contact_data)
                    contact['update_time'] = current_time
                    
                    # 直接更新表格中当前行的显示
                    self.update_table_row(current_row, contact)
                    
                    # 重新显示当前联系人的详情
                    self.display_contact_detail(contact)
                    
                    # show_success(self, "操作完成", "联系人已成功更新")
                    FluentDialog.success(self, "操作完成", "联系人已成功更新")
                else:
                    raise Exception("数据库连接失败")
                    
            except ValueError as ve:
                # 捕获生日验证错误
                error_msg = str(ve)
                self.log_message.emit(f"❌ 更新联系人失败：{error_msg}", "error")
                # show_error(self, "数据验证失败", error_msg)
                FluentDialog.error(self, "数据验证失败", error_msg)
                
            except Exception as e:
                self.log_message.emit(f"❌ 更新联系人失败：{str(e)}", "error")
                # show_error(self, "数据更新失败", f"更新联系人失败: {str(e)}")
                FluentDialog.error(self, "数据更新失败", f"更新联系人失败: {str(e)}")

    def delete_selected_contact(self):
        """删除选中的联系人"""
        selected_rows = self.contact_table.selectionModel().selectedRows()
        if not selected_rows:
            # show_warning(self, "操作提示", "未选择任何联系人")
            FluentDialog.warning(self, "操作提示", "未选择任何联系人")
            return
        
        # 获取第一个选中的行
        current_row = selected_rows[0].row()
        
        # 获取微信号
        wechat_no_item = self.contact_table.item(current_row, 0)  # 微信号在第1列
        if not wechat_no_item:
            # show_warning(self, "数据获取失败", "无法获取联系人详细信息")
            FluentDialog.warning(self, "数据获取失败", "无法获取联系人详细信息")
            return
            
        wechat_no = wechat_no_item.text()
        
        # 在原始联系人列表中查找匹配的联系人
        contact = None
        for c in self.contacts:
            if c['wechat_no'] == wechat_no:
                contact = c
                break
                
        if not contact:
            # show_warning(self, "数据查找失败", "未找到对应的联系人记录")
            FluentDialog.warning(self, "数据查找失败", "未找到对应的联系人记录")
            return
        
        reply = show_confirm(self, "删除确认", 
            f"确定要删除联系人 '{contact['nickname']}' 吗？")
        
        if reply:
            try:
                from datetime import datetime
                current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                db = self.global_manager.get_database()
                if db:
                    db.update("t_contacts", {
                        "status": 2,  # 标记为已删除
                        "delete_time": current_time
                    }, "id = ?", (contact['id'],))
                    
                    self.log_message.emit(f"🗑️ 删除联系人：{contact['nickname'] or contact['wechat_no'] or '未知'} (ID: {contact['id']})", "warning")
                    
                    # 直接从联系人列表中删除
                    self.contacts = [c for c in self.contacts if c['id'] != contact['id']]
                    
                    # 直接从表格中删除当前行
                    self.contact_table.removeRow(current_row)
                    
                    # 清除右侧详情面板
                    self.detail_text.clear()
                    
                    # 更新按钮状态
                    self.update_button_states()
                    
                    # show_success(self, "操作完成", "联系人已成功删除")
                    FluentDialog.success(self, "操作完成", "联系人已成功删除")
                else:
                    raise Exception("数据库连接失败")
                    
            except Exception as e:
                self.log_message.emit(f"❌ 删除联系人失败：{str(e)}", "error")
                # show_error(self, "数据删除失败", f"删除联系人失败: {str(e)}")
                FluentDialog.error(self, "数据删除失败", f"删除联系人失败: {str(e)}")

    def group_contact(self):
        """给联系人分组（仅UI演示）"""
        try:
            # 显示分组管理对话框（仅UI演示）
            dialog = ContactGroupDialog(
                parent=self,
                global_manager=self.global_manager,
                contacts=self.contacts
            )

            dialog.exec()  # 显示对话框

        except Exception as e:
            error_msg = f"❌ 打开分组管理失败：{str(e)}"
            self.log_message.emit(error_msg, "error")
            FluentDialog.error(self, "错误", error_msg)

    def connect_wechat(self):
        """连接微信并重新初始化数据库 - 增强版本，支持状态联动"""
        self.log_message.emit("🔄 正在重新连接微信...", "info")
        
        if not self.global_manager:
            self.log_message.emit("❌ 全局管理器未初始化", "error")
            return
        
        try:
            # 获取当前微信管理器
            wechat_manager = self.global_manager.get_wechat_manager()
            if not wechat_manager:
                self.log_message.emit("❌ 微信管理器未初始化", "error")
                return
            
            # 检查激活状态
            if not self.global_manager.is_activated():
                self.log_message.emit("⚠️ 软件未激活，请先激活软件", "warning")
                # 这里可以调用激活对话框，暂时只记录日志
                return
            
            # 尝试重新连接微信
            self.log_message.emit("📱 正在初始化微信连接...", "info")
            
            # 调用微信管理器的初始化方法
            wx = wechat_manager.init_wechat()
            if wx is None:
                raise Exception("无法获取微信实例")
            
            # 获取当前微信昵称
            nickname = self.global_manager.get_current_nickname()
            if not nickname:
                raise Exception("无法获取微信昵称")
            
            self.log_message.emit(f"✅ 微信连接成功，当前用户: {nickname}", "success")
            
            # 重新初始化数据库
            self.log_message.emit("🔄 正在重新初始化数据库...", "info")
            
            # 关闭现有数据库连接
            self.global_manager.close_database()
            
            # 重新初始化数据库
            if self.global_manager.init_database(nickname):
                self.log_message.emit("✅ 数据库初始化成功", "success")
                
                # 重新加载联系人列表
                self.log_message.emit("🔄 正在重新加载联系人列表...", "info")
                self.load_contacts()
                
                # 更新按钮状态（这会触发状态联动）
                self.update_wechat_button_status()
                
                self.log_message.emit("🎉 微信连接和数据库初始化完成", "success")
            else:
                raise Exception("数据库初始化失败")
                
        except Exception as e:
            self.log_message.emit(f"❌ 连接微信失败: {str(e)}", "error")
            # 恢复按钮状态
            self.update_wechat_button_status()

    def set_fetch_button_enabled(self, enabled):
        """设置获取按钮状态"""
        # 查找获取微信联系人按钮
        for child in self.findChildren(PushButton):
            if child.text() == "获取微信联系人":
                child.setEnabled(enabled)
                break

    def update_button_states(self):
        """根据当前选中状态更新按钮状态"""
        # 使用selectedRows()而不是currentRow()，因为clearSelection后currentRow()可能不会立即变为-1
        has_selection = len(self.contact_table.selectionModel().selectedRows()) > 0
        # 查找编辑和删除按钮并设置状态
        for child in self.findChildren(PushButton):
            if child.text() in ["编辑联系人", "删除联系人"]:
                child.setEnabled(has_selection)

    def update_wechat_button_status(self):
        """更新微信连接按钮状态 - 基于home页status_type状态联动"""
        if not self.global_manager:
            return
            
        try:
            # 获取当前系统状态信息，模拟home页的状态判断逻辑
            is_wechat_connected = self.global_manager.is_wechat_connected()
            is_activated = self.global_manager.is_activated()
            has_nickname = bool(self.global_manager.get_current_nickname())
            
            # 确定状态类型（模拟home页的status_type逻辑）
            if not is_activated:
                status_type = 'warning'  # 未激活
            elif is_wechat_connected and has_nickname:
                status_type = 'ready'    # 微信已连接
            elif not is_wechat_connected:
                status_type = 'error'    # 连接失败
            else:
                status_type = 'normal'   # 其他情况
            
            # 根据状态类型设置按钮文本和颜色
            if status_type == 'ready':
                # ready状态显示"微信已连接"
                self.link_wechat_btn.setText("微信已连接")
            else:
                # 其他状态显示"微信未连接"
                self.link_wechat_btn.setText("微信未连接")
                # 根据具体状态类型设置颜色
                # color_map = {
                #     "normal": "#6c757d",
                #     "error": "#dc3545", 
                #     "warning": "#ffc107",
                #     "info": "#17a2b8"
                # }
                # color = color_map.get(status_type, "#6c757d")
                # self.link_wechat_btn.setStyleSheet(f"QPushButton {{ background-color: {color}; }}")
                
        except Exception as e:
            # 容错处理，默认显示未连接状态
            self.link_wechat_btn.setText("微信未连接")
            # self.link_wechat_btn.setStyleSheet("QPushButton { background-color: #6c757d; }")

    def on_wechat_status_changed(self, connected, message):
        """微信状态变化处理 - 增强版本，支持状态联动"""
        # 更新按钮状态
        self.update_wechat_button_status()
        
        # 日志输出到本地面板（同时记录到全局日志）
        log_level = "success" if connected else "warning"
        self.log_message.emit(f"微信状态更新: {message}", log_level)

    def clear_log(self):
        """清空日志"""
        self.log_text.clear()

    def closeEvent(self, event):
        """页面关闭事件，确保线程被正确清理"""
        self.cleanup_threads()
        event.accept()
        
    def cleanup_threads(self):
        """清理工作线程"""
        if self._threads_cleaned_up:
            return
            
        try:
            if self.fetch_worker and self.fetch_worker.isRunning():
                self.fetch_worker.stop()
                self.fetch_worker.wait()
        except (RuntimeError, AttributeError):
            # Qt对象已被删除，忽略异常
            pass
        
        try:
            if self.save_worker and self.save_worker.isRunning():
                self.save_worker.stop()
                self.save_worker.wait()
        except (RuntimeError, AttributeError):
            # Qt对象已被删除，忽略异常
            pass
        
        self._threads_cleaned_up = True