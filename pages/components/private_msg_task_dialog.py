# coding:utf-8

import sys
import os
import json
from datetime import datetime
from pathlib import Path
from PySide6.QtWidgets import (QWidget, QDialog, QVBoxLayout, QHBoxLayout, QSplitter,
                             QStyledItemDelegate, QGroupBox, QStackedWidget,
                             QTableWidgetItem, QAbstractItemView, QSizePolicy)
from PySide6.QtCore import Qt, QRect

from qfluentwidgets import (TableWidget, PrimaryPushButton, StrongBodyLabel,
                           RadioButton, LineEdit, CheckBox as FluentCheckBox, setTheme)
from qfluentwidgets import FluentIcon as FIF

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from tools.style_sheet import StyleSheet
from pages.components.checkbox_header_view import CheckBoxHeaderView, CheckBoxCheckState
from pages.components.checkbox_list_widget import CheckBoxListWidget
from pages.components.edit_table import EditTableWidget
from tools.fluent_message_box import FluentDialog

class LeftPanelWidget(QGroupBox):
    """左侧面板基类 - 提供统一的样式和布局"""

    def __init__(self, title, parent=None):
        super().__init__(title, parent)
        self.setup_ui()

    def setup_ui(self):
        """初始化面板UI"""
        # 应用统一的GroupBox样式

        # 创建布局
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)  # 统一内边距
        layout.setSpacing(15)  # 统一组件间距

        self.main_layout = layout
        self.setLayout(layout)

    def add_content_widget(self, widget):
        """添加内容组件"""
        widget.setMinimumHeight(400)  # 统一最小高度
        self.main_layout.addWidget(widget)

class PrivateMsgTaskDialog(QDialog):
    """创建新任务对话框"""
    def __init__(self, parent=None, global_manager=None):
        super().__init__(parent)
        self.privateMsgManagerWindow = parent
        self.global_manager = global_manager

        self.setWindowTitle("创建发私信新任务")
        self.setModal(True)
        self.resize(1200, 700)

        self.setup_ui()
        self.applyStyleSheet()
    
    def setup_ui(self):
        """初始化创建新任务界面"""
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)

         # 顶部工具栏
        self.create_toolbar(main_layout)

        # 创建主内容区域
        self.create_main_content(main_layout)
        
        self.setLayout(main_layout)

    def applyStyleSheet(self):
        """ 应用样式表 """
        StyleSheet.CONTACT_MANAGER.apply(self)
        
    def reloadStyleSheet(self):
        """ 重新加载样式表 """
        self.applyStyleSheet()

    def create_toolbar(self, main_layout):
        """创建工具栏 - 统一控件高度"""
        toolbar = QHBoxLayout()
        
        # # 左侧：选择类型
        type_label = StrongBodyLabel("选择类型")
        type_label.setStyleSheet("color: white;")
        toolbar.addWidget(type_label)
        
        self.contact_radio = RadioButton('按联系人明细发私信', self)
        self.contact_radio.setChecked(True)
        self.tag_radio = RadioButton('按微信标签发私信', self) 
        self.groups_radio = RadioButton('按联系人分组发私信', self)

        toolbar.addWidget(self.contact_radio, 0, Qt.AlignCenter)
        toolbar.addWidget(self.tag_radio, 0, Qt.AlignCenter)
        toolbar.addWidget(self.groups_radio, 0, Qt.AlignCenter)
       
        # 添加工具栏并设置顶部间距为10px
        main_layout.addLayout(toolbar)
        main_layout.setSpacing(10)  # 设置布局间距为10px

        toolbar.addStretch()

        # 右侧：保存按钮
        self.save_btn = PrimaryPushButton("保存任务")
        toolbar.addWidget(self.save_btn)

        # 连接单选按钮信号
        self.contact_radio.toggled.connect(self.on_radio_button_toggled)
        self.tag_radio.toggled.connect(self.on_radio_button_toggled)
        self.groups_radio.toggled.connect(self.on_radio_button_toggled)

        # 连接保存按钮信号
        self.save_btn.clicked.connect(self.on_save_task_clicked)

    def create_main_content(self, main_layout):
        """主布局"""
        # 创建分割器
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 设置分割器大小策略 - 关键修复
        splitter.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

         # 左侧内容面板
        self.create_left_panel(splitter)
        
        # 右侧消息编辑
        self.create_right_panel(splitter)
        
        # 3. 关键：设置初始宽度（各占一半）
        total_width = self.width() or 1200         # 如果主窗口还没显示，先给一个默认值
        # half_width  = total_width // 2
        left_width = int(total_width * 0.4)   
        right_width = total_width - left_width     # 右侧占60%      # 左侧占40%
        splitter.setSizes([left_width, right_width])   # 初始 1:2

        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        
        # 确保分割器填充可用空间
        main_layout.addWidget(splitter, 1)  # 添加拉伸因子

    def create_left_panel(self, parent_layout):
        """创建左侧面板内容"""
        # 保存QGroupBox引用以便动态更新标题
        self.left_group_box = QGroupBox("选择联系人")
        self.left_group_box.setStyleSheet("""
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

        # 左侧面板
        self.left_stacked = QStackedWidget()

        # 创建所有页面
        self.contacts_page = self.create_contacts_page()
        self.tags_page = self.create_tags_page()
        self.groups_page = self.create_groups_page()

        # 将所有页面添加到堆叠部件
        self.left_stacked.addWidget(self.contacts_page)
        self.left_stacked.addWidget(self.tags_page)
        self.left_stacked.addWidget(self.groups_page)

        list_layout.addWidget(self.left_stacked)
        self.left_group_box.setLayout(list_layout)
        parent_layout.addWidget(self.left_group_box)

    def create_right_panel(self, parent_layout):
        """创建右侧面板内容"""
        list_group = QGroupBox("编辑私信消息")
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

        # 创建 EditTableWidget 实例
        self.edit_table_widget = EditTableWidget()
        list_layout.addWidget(self.edit_table_widget)

        list_group.setLayout(list_layout)
        parent_layout.addWidget(list_group)

    def create_contacts_page(self):
        """创建联系人页面"""
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0) # 统一边距
        main_layout.setSpacing(20)
        main_layout.setAlignment(Qt.AlignTop)

        search_layout = QHBoxLayout()
        search_layout.setContentsMargins(0, 0, 0, 0) # 统一边距
        search_layout.setSpacing(20)
        # 搜索框
        self.search_edit = LineEdit()
        self.search_edit.setClearButtonEnabled(True)
        self.search_edit.setPlaceholderText("搜索联系人...")
        self.search_edit.textChanged.connect(self.filter_contacts)

        self.all_selected_checkbox = FluentCheckBox('显示已选联系人', self)
        self.all_selected_checkbox.stateChanged.connect(self.filter_selected_contacts)
        search_layout.addWidget(self.search_edit)
        search_layout.addWidget(self.all_selected_checkbox)

        self.contacts_table = ContactsTableWidget()

        # 添加工具栏并设置顶部间距为10px
        main_layout.addLayout(search_layout)
        main_layout.addWidget(self.contacts_table)
        main_layout.setSpacing(10)  # 设置布局间距为10px

        # 添加演示数据
        # demo_contacts = [
        #     {"id":"1", "wechat_no":"wx001", "nickname":"张三", "remark":"客户张三", "wechat_tag":"VIP客户", "contact_groups":"重要客户"},
        #     {"id":"2", "wechat_no":"wx002", "nickname":"李四", "remark":"朋友李四", "wechat_tag":"朋友", "contact_groups":"个人好友"},
        #     {"id":"3", "wechat_no":"wx003", "nickname":"王五", "remark":"同事王五", "wechat_tag":"同事", "contact_groups":"工作伙伴"},
        # ]

        # for contact in demo_contacts:
        #     self.contacts_table.add_contact(contact)

        db = self.global_manager.get_database()
        try:
            if db:
                self.contacts = db.select("t_contacts", where="status = 1", order_by="nickname")
            else:
                print("[ERROR] 无法获取数据库连接")
                self.contacts = []
        except Exception as e:
            print(f"❌ 从数据库查询所有联系人失败: {e}")
            self.contacts = []
        
        for contact in self.contacts:
            self.contacts_table.add_contact(contact)

        contacts_widget = QWidget()
        contacts_widget.setLayout(main_layout)
        return contacts_widget

    def filter_selected_contacts(self):
        """显示已选联系人 - 根据复选框状态筛选已选中的行"""
        show_selected_only = self.all_selected_checkbox.isChecked()
        search_text = self.search_edit.text().strip().lower()

        # 遍历所有行，根据复选框状态和搜索条件显示/隐藏
        for row in range(self.contacts_table.rowCount()):
            checkbox = self.contacts_table.cellWidget(row, 0)
            is_selected = checkbox and checkbox.isChecked()

            # 如果复选框选中，只显示已选中的行
            if show_selected_only and not is_selected:
                self.contacts_table.setRowHidden(row, True)
                continue

            # 如果搜索框有内容，还需要匹配搜索条件
            if search_text:
                nickname = self.contacts_table.item(row, 2).text().lower()
                remark = self.contacts_table.item(row, 3).text().lower()
                wechat_tag = self.contacts_table.item(row, 4).text().lower()
                contact_groups = self.contacts_table.item(row, 5).text().lower()

                is_match = (search_text in nickname or
                           search_text in remark or
                           search_text in wechat_tag or
                           search_text in contact_groups)

                if not is_match:
                    self.contacts_table.setRowHidden(row, True)
                    continue

            # 如果通过所有筛选条件，显示该行
            self.contacts_table.setRowHidden(row, False)

    def filter_contacts(self):
        """搜索联系人 - 按昵称、备注、微信标签、分组搜索，保留选中状态"""
        # 直接调用filter_selected_contacts，它会同时处理搜索和复选框筛选
        self.filter_selected_contacts()

    def create_tags_page(self):
        """创建微信标签页面"""
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(20)
        main_layout.setAlignment(Qt.AlignTop)

        self.tags_list = CheckBoxListWidget()

        # 从联系人中提取微信标签
        unique_tags = set()

        if hasattr(self, 'contacts') and self.contacts:
            for contact in self.contacts:
                wechat_tag = contact.get('wechat_tag', '')
                if wechat_tag:
                    # 使用中文逗号分割标签
                    tags = [tag.strip() for tag in wechat_tag.split('，') if tag.strip()]
                    unique_tags.update(tags)

        # 按字母顺序排序并添加到列表
        for tag in sorted(unique_tags):
            self.tags_list.add_checkable_item(tag)

        main_layout.addWidget(self.tags_list)

        tags_widget = QWidget()
        tags_widget.setLayout(main_layout)
        return tags_widget

    def create_groups_page(self):
        """创建联系人分组页面"""
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(20)
        main_layout.setAlignment(Qt.AlignTop)

        self.groups_list = CheckBoxListWidget()

        # 从contact_groups.json文件中加载分组数据
        import json
        import os

        try:
            # 构建配置文件路径
            config_path = os.path.join(os.path.dirname(__file__), '..', '..', 'config', 'contact_groups.json')

            # 读取JSON文件
            with open(config_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # 提取分组名称并添加到列表
            if 'groups' in data:
                for group in data['groups']:
                    group_name = group.get('name', '')
                    if group_name:  # 确保分组名称不为空
                        self.groups_list.add_checkable_item(group_name)
        except FileNotFoundError:
            print("❌ 找不到contact_groups.json文件")
        except json.JSONDecodeError:
            print("❌ contact_groups.json文件格式错误")
        except Exception as e:
            print(f"❌ 加载联系人分组失败: {e}")

        main_layout.addWidget(self.groups_list)

        groups_widget = QWidget()
        groups_widget.setLayout(main_layout)
        return groups_widget

    def on_radio_button_toggled(self):
        """处理单选按钮切换事件"""
        if self.contact_radio.isChecked():
            self.left_stacked.setCurrentWidget(self.contacts_page)
            self.left_group_box.setTitle("选择联系人")
            self.task_type = 1
        elif self.tag_radio.isChecked():
            self.left_stacked.setCurrentWidget(self.tags_page)
            self.left_group_box.setTitle("选择微信标签")
            self.task_type = 2
        elif self.groups_radio.isChecked():
            self.left_stacked.setCurrentWidget(self.groups_page)
            self.left_group_box.setTitle("选择联系人分组")
            self.task_type = 3

    def on_save_task_clicked(self):
        """保存任务按钮点击事件处理"""
        print("=" * 60)
        print("【保存任务】开始处理...")

        # 1. 获取task_type
        task_type = getattr(self, 'task_type', 1)
        task_type_map = {1: "联系人明细", 2: "微信标签", 3: "联系人分组"}
        print(f"【任务类型】: {task_type_map.get(task_type, '未知')} (task_type={task_type})")

        # 2. 根据task_type获取对应面板中选中的数据
        selected_data = []

        if task_type == 1:  # 联系人明细
            print("【正在获取联系人明细数据】...")
            if hasattr(self, 'contacts_table'):
                selected_data = self.contacts_table.get_selected_contacts()
                print(f"[选中联系人数量]: {len(selected_data)}")
                for i, contact in enumerate(selected_data, 1):
                    print(f"  {i}. 微信号: {contact.get('wechat_no', '')}, 昵称: {contact.get('nickname', '')}, 备注: {contact.get('remark', '')}")
            else:
                print("[WARNING] 联系人表格未初始化")
                selected_data = []

        elif task_type == 2:  # 微信标签
            print("【正在获取微信标签数据】...")
            selected_data = self.get_selected_tags()
            print(f"【选中标签数量】: {len(selected_data)}")
            for i, tag in enumerate(selected_data, 1):
                print(f"  {i}. 标签: {tag}")

        elif task_type == 3:  # 联系人分组
            print("【正在获取联系人分组数据】...")
            selected_data = self.get_selected_groups()
            print(f"【选中分组数量】: {len(selected_data)}")
            for i, group in enumerate(selected_data, 1):
                print(f"  {i}. 分组: {group}")

        # 3. 获取消息内容
        print("【正在获取消息内容】...")
        messages = self.edit_table_widget.get_table_data()
        print(f"【消息数量】: {len(messages)}")
        for i, msg in enumerate(messages, 1):
            print(f"  消息{i}: 类型={msg.get('message_type_text', '')}, 内容={msg.get('content', '')}, 带称呼={msg.get('with_salutation', False)}")

        # 数据有效性校验
        # 校验1：检查是否选择了联系人/标签/分组
        if not selected_data:
            FluentDialog.error(
                self,
                "保存失败",
                "请至少选择一个联系人、微信标签或联系人分组！"
            )
            return

        # 校验2：检查是否输入了消息内容
        if not messages:
            FluentDialog.error(
                self,
                "保存失败",
                "请至少添加一条消息！"
            )
            return
        else:
            for i, message in enumerate(messages, 1):
                # print(f"message: {message}")
                content = message.get('content', '') 
                message_type_text = message.get('message_type_text', '') 
                if not content.strip():
                    FluentDialog.error(
                        self,
                        "保存失败",
                        f"第 {i} 条{message_type_text}，消息内容不能为空！"
                    )
                    return

        # 4. 整合完整任务数据
        task_data = {
            'task_type': task_type,
            'task_type_name': task_type_map.get(task_type, '未知'),
            'selected_data': selected_data,
            'messages': messages,
            'total_selected': len(selected_data),
            'total_messages': len(messages)
        }

        # 更新任务表中的all_count字段（根据任务类型计算）
        if task_type == 1:  # 联系人明细
            task_data['all_count'] = len(selected_data)
        else:
            # 对于标签和分组类型，all_count会在处理联系人后更新
            task_data['all_count'] = 0

        # 5. 日志汇总
        print("=" * 60)
        print("【任务数据汇总】")
        print(f"任务类型: {task_data['task_type_name']}")
        print(f"选中数量: {task_data['total_selected']}")
        print(f"消息数量: {task_data['total_messages']}")
        print(f"数据完整性: {'[完整]' if task_data['total_selected'] > 0 and task_data['total_messages'] > 0 else '[不完整]'}")
        print("=" * 60)

        # 6. 保存任务到数据库
        try:
            print("【正在保存任务到数据库】...")
            task_id = self.save_task_to_database(task_data)
            if task_id:
                print(f"【任务保存成功】任务ID: {task_id}")

                # 7. 根据不同任务类型处理联系人
                if task_type == 1:  # 联系人明细
                    print("【正在处理联系人明细】...")
                    contacts = selected_data  # 直接就是联系人数据
                    self.save_contacts_to_detail(contacts, task_id)

                elif task_type == 2:  # 微信标签
                    print("【正在处理微信标签联系人】...")
                    self.save_contacts_by_tags(selected_data, task_id)

                elif task_type == 3:  # 联系人分组
                    print("【正在处理联系人分组】...")
                    self.save_contacts_by_groups(selected_data, task_id)

                # 8. 保存消息到文件
                print("【正在保存消息到文件】...")
                self.save_messages_to_file(messages, task_id)

                # 9. 显示成功提示
                FluentDialog.success(
                    self,
                    "保存成功",
                    f"任务已成功创建！\n任务ID: {task_id}\n任务类型: {task_data['task_type_name']}\n联系人数量: {task_data['total_selected']}\n消息数量: {task_data['total_messages']}"
                )

                # 10. 关闭对话框并返回成功
                self.accept()

            else:
                raise Exception("任务保存失败")

        except Exception as e:
            print(f"【保存失败】发生错误: {e}")
            FluentDialog.error(
                self,
                "保存失败",
                f"任务保存过程中发生错误:\n{str(e)}\n请检查数据库连接和文件权限。"
            )

    def get_selected_tags(self):
        """获取选中的微信标签"""
        selected_tags = []
        if hasattr(self, 'tags_list'):
            for i in range(self.tags_list.count()):
                item = self.tags_list.item(i)
                if item and item.checkState() == Qt.Checked:
                    selected_tags.append(item.text())
        return selected_tags

    def get_selected_groups(self):
        """获取选中的联系人分组"""
        selected_groups = []
        if hasattr(self, 'groups_list'):
            for i in range(self.groups_list.count()):
                item = self.groups_list.item(i)
                if item and item.checkState() == Qt.Checked:
                    selected_groups.append(item.text())
        return selected_groups

    def save_task_to_database(self, task_data):
        """保存任务到数据库"""
        try:
            db = self.global_manager.get_database()
            if not db:
                raise Exception("数据库连接失败")

            task_type = task_data['task_type']
            selected_data = task_data['selected_data']
            messages = task_data['messages']

            # 构建任务数据
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # 根据任务类型设置对应字段
            wx_label = None
            contact_groups = None

            if task_type == 2:  # 微信标签
                wx_label = ','.join(selected_data) if selected_data else ''
            elif task_type == 3:  # 联系人分组
                contact_groups = ','.join(selected_data) if selected_data else ''

            # 保存消息到临时文件，获取文件ID（这里简化处理，用时间戳作为msgs_id）
            msgs_id = int(datetime.now().timestamp())

            task_info = {
                'task_type': task_type,
                'wx_label': wx_label,
                'contact_groups': contact_groups,
                'msgs_id': msgs_id,
                'all_count': task_data.get('all_count', 0),
                'sent_count': 0,
                'status': 1,  # 1-未开始
                'create_time': current_time
            }

            # 插入任务记录
            task_id = db.insert("t_private_msg_task", task_info)
            if task_id:
                print(f"【任务保存】成功，任务ID: {task_id}")
                return task_id
            else:
                raise Exception("数据库插入失败")

        except Exception as e:
            print(f"【任务保存失败】{e}")
            raise e

    def save_contacts_by_tags(self, selected_tags, task_id):
        """按微信标签保存联系人 - 使用LIKE模糊匹配"""
        print(f"【按微信标签处理】选中标签: {selected_tags}")

        # 获取数据库连接
        db = self.global_manager.get_database()
        if not db:
            raise Exception("数据库连接失败")

        all_matched_contacts = []

        # 循环处理每个选中的标签值
        for tag_value in selected_tags:
            print(f"【处理标签】'{tag_value}'")

            # 使用LIKE模糊匹配查询联系人
            where_condition = f"status = 1 AND wechat_tag LIKE '%{tag_value}%'"
            matched_contacts = db.select("t_contacts", where=where_condition)

            print(f"  匹配到 {len(matched_contacts)} 个联系人")
            all_matched_contacts.extend(matched_contacts)

        # 去重处理
        unique_contacts = self.remove_duplicate_contacts(all_matched_contacts)
        print(f"【标签处理完成】共 {len(unique_contacts)} 个唯一联系人")

        # 保存到明细表（带存在性校验）
        saved_count = self.save_contacts_to_detail(unique_contacts, task_id)

        # 更新任务的联系人总数
        self.update_task_contact_count(task_id, len(unique_contacts))

    def save_contacts_by_groups(self, selected_groups, task_id):
        """按联系人分组保存联系人 - 使用LIKE模糊匹配"""
        print(f"【按联系人分组处理】选中分组: {selected_groups}")

        # 获取数据库连接
        db = self.global_manager.get_database()
        if not db:
            raise Exception("数据库连接失败")

        all_matched_contacts = []

        # 循环处理每个选中的分组值
        for group_value in selected_groups:
            print(f"【处理分组】'{group_value}'")

            # 使用LIKE模糊匹配查询联系人
            where_condition = f"status = 1 AND contact_groups LIKE '%{group_value}%'"
            matched_contacts = db.select("t_contacts", where=where_condition)

            print(f"  匹配到 {len(matched_contacts)} 个联系人")
            all_matched_contacts.extend(matched_contacts)

        # 去重处理
        unique_contacts = self.remove_duplicate_contacts(all_matched_contacts)
        print(f"【分组处理完成】共 {len(unique_contacts)} 个唯一联系人")

        # 保存到明细表（带存在性校验）
        saved_count = self.save_contacts_to_detail(unique_contacts, task_id)

        # 更新任务的联系人总数
        self.update_task_contact_count(task_id, len(unique_contacts))

    def update_task_contact_count(self, task_id, contact_count):
        """更新任务的联系人总数"""
        try:
            db = self.global_manager.get_database()
            if not db:
                return

            update_data = {
                'all_count': contact_count,
                'update_time': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }

            result = db.update("t_private_msg_task", update_data, f"id = {task_id}")
            if result:
                print(f"【更新任务统计】任务ID: {task_id}, 联系人总数: {contact_count}")
            else:
                print(f"【更新任务统计失败】任务ID: {task_id}")

        except Exception as e:
            print(f"【更新任务统计错误】{e}")

    def save_contacts_to_detail(self, contacts, task_id):
        """保存联系人到任务明细表（带存在性校验）"""
        if not contacts:
            print("【保存明细】没有联系人需要保存")
            return 0

        db = self.global_manager.get_database()
        if not db:
            raise Exception("数据库连接失败")

        # 查询已存在的联系人ID
        existing_details = db.select("t_private_msg_task_detail",
                                   where=f"task_id = {task_id}")
        existing_contact_ids = {detail['contact_id'] for detail in existing_details}

        print(f"【存在性校验】task_id={task_id} 已存在 {len(existing_contact_ids)} 个联系人")

        # 筛选需要新保存的联系人
        new_contacts = []
        for contact in contacts:
            contact_id = contact.get('contact_id')
            if contact_id and int(contact_id) not in existing_contact_ids:
                new_contacts.append(contact)

        print(f"【需要保存】新增 {len(new_contacts)} 个联系人")

        # 批量保存新联系人
        success_count = 0
        if new_contacts:
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            for contact in new_contacts:
                try:
                    detail_data = {
                        'task_id': int(task_id),
                        'contact_id': int(contact['contact_id']),
                        'send_status': 1,  # 1-未发送
                        'create_time': current_time
                    }

                    result = db.insert("t_private_msg_task_detail", detail_data)
                    if result:
                        success_count += 1
                        print(f"  保存联系人: {contact.get('nickname', '')} (ID: {contact['contact_id']})")
                    else:
                        print(f"  保存失败: {contact.get('nickname', '')} (ID: {contact['contact_id']})")

                except Exception as e:
                    print(f"  保存联系人失败: {contact.get('nickname', '')} (ID: {contact['contact_id']}) - {e}")

            print(f"【保存明细完成】成功保存 {success_count}/{len(new_contacts)} 个联系人")
        else:
            print("【保存完成】所有联系人均已存在，无需重复保存")

        return success_count

    def save_messages_to_file(self, messages, task_id):
        """保存消息到文件"""
        try:
            # 创建config目录
            config_dir = Path("config")
            config_dir.mkdir(exist_ok=True)

            # 构建消息文件路径
            file_path = config_dir / f"1v1_msg_{task_id}.json"

            # 消息数据结构
            message_data = {
                'task_id': task_id,
                'create_time': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'messages': messages,
                'total_count': len(messages)
            }

            # 写入JSON文件
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(message_data, f, ensure_ascii=False, indent=2)

            print(f"【消息文件保存】成功，路径: {file_path}")
            print(f"【消息统计】共 {len(messages)} 条消息")

        except Exception as e:
            print(f"【消息文件保存失败】{e}")
            raise e

    def remove_duplicate_contacts(self, contacts):
        """根据联系人ID去重"""
        seen_ids = set()
        unique_contacts = []

        for contact in contacts:
            contact_id = contact.get('id')
            if contact_id and contact_id not in seen_ids:
                seen_ids.add(contact_id)
                unique_contacts.append(contact)

        print(f"【去重处理】原始 {len(contacts)} 个联系人，去重后 {len(unique_contacts)} 个")
        return unique_contacts

    def get_selected_data_by_type(self, task_type):
        """根据任务类型获取选中的数据"""
        if task_type == 1:  # 联系人明细
            print(f"800行 {self.contacts_table.get_selected_contacts()}")
            return self.contacts_table.get_selected_contacts()
        elif task_type == 2:  # 微信标签
            return self.get_selected_tags()
        elif task_type == 3:  # 联系人分组
            return self.get_selected_groups()
        return []

class ContactsTableWidget(TableWidget):
    """联系人表格组件"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        # 添加状态锁机制，防止递归更新
        self._updating_state = False  # 标记是否正在更新状态，防止递归

    def setup_ui(self):
        """初始化表格UI"""

        # 设置基本属性
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.setAlternatingRowColors(True)
        self.setBorderVisible(True)
        self.setBorderRadius(8)
        self.setEditTriggers(TableWidget.EditTrigger.NoEditTriggers)
        self.verticalHeader().setVisible(False)  # 隐藏纵向表头

        # 设置列
        self.setColumnCount(7)
        self.setHorizontalHeaderLabels(['', '微信号', '昵称', '备注', '微信标签', '分组', 'ID'])

        # 关键：禁用TableWidget的表头样式，使用标准QHeaderView行为
        self.horizontalHeader().setStyleSheet("")

        # 设置自定义表头 - 关键：在其他属性之前设置
        self.header = CheckBoxHeaderView(0, Qt.Horizontal, self)
        self.setHorizontalHeader(self.header)

        # 初始化表头状态为未选中
        self.header.set_check_state(CheckBoxCheckState.UNCHECKED)

        # 连接表头复选框信号到槽函数
        self.header.checkStatusChange.connect(self.toggle_all_contacts)

        # 设置列属性
        self.setItemDelegateForColumn(0, CenterWidgetDelegate(self))

        # 列宽设置
        self.setColumnWidth(0, 60)   # 选择列
        self.setColumnWidth(1, 120)  # 微信号
        self.setColumnWidth(2, 120)  # 昵称
        self.setColumnWidth(3, 120)  # 备注
        self.setColumnWidth(4, 140)  # 微信标签
        self.setColumnWidth(5, 140)  # 分组
        self.setColumnWidth(6, 0)  # 联系人id

        # 表头设置
        header = self.horizontalHeader()
        header.setStretchLastSection(True)

    def toggle_all_contacts(self, state):
        """全选/取消全选所有联系人 - 完全重新设计，防止信号递归"""
        # 状态锁检查：如果正在更新状态，直接返回，防止递归
        if self._updating_state:
            return

        # 设置状态锁
        self._updating_state = True

        try:
            # 根据传入的状态值决定目标状态
            if state == CheckBoxCheckState.CHECKED.value:
                # 目标状态是选中 - 全选所有行
                target_checked = True
            elif state == CheckBoxCheckState.UNCHECKED.value:
                # 目标状态是未选中 - 取消所有选择
                target_checked = False
            else:
                # 部分选中状态传入时，转为全选
                target_checked = True

            # 批量更新所有行的checkbox状态
            for row in range(self.rowCount()):
                checkbox = self.cellWidget(row, 0)
                if checkbox and isinstance(checkbox, FluentCheckBox):
                    # 使用blockSignals避免递归触发
                    checkbox.blockSignals(True)
                    checkbox.setChecked(target_checked)
                    checkbox.blockSignals(False)

        finally:
            # 释放状态锁
            self._updating_state = False

    def update_header_checkbox_state(self):
        """根据当前选中状态更新表头复选框状态 - 完全重新设计"""
        # 状态锁检查：如果正在批量更新状态（来自表头），直接返回
        if self._updating_state:
            return

        if self.rowCount() == 0:
            return

        # 计算当前选中的行数
        checked_count = 0
        for row in range(self.rowCount()):
            checkbox = self.cellWidget(row, 0)
            if checkbox and isinstance(checkbox, FluentCheckBox) and checkbox.isChecked():
                checked_count += 1

        # 设置状态锁，防止递归更新
        self._updating_state = True
        try:
            # 根据选中数量确定表头状态
            if checked_count == 0:
                # 全不选
                new_state = CheckBoxCheckState.UNCHECKED
            elif checked_count == self.rowCount():
                # 全选
                new_state = CheckBoxCheckState.CHECKED
            else:
                # 部分选中
                new_state = CheckBoxCheckState.PARTIALLY_CHECKED

            # 更新表头状态（使用阻塞信号避免递归）
            current_header_state = self.header.get_check_state()
            if current_header_state != new_state:
                # 临时断开信号连接，避免递归
                self.header.checkStatusChange.disconnect(self.toggle_all_contacts)
                try:
                    self.header.set_check_state(new_state)
                finally:
                    # 重新连接信号
                    self.header.checkStatusChange.connect(self.toggle_all_contacts)

        finally:
            # 释放状态锁
            self._updating_state = False

    def add_contact(self, contact):
        """添加联系人数据"""
        row = self.rowCount()
        self.insertRow(row)

        # 选择复选框
        checkbox = FluentCheckBox()
        # 连接复选框状态变化信号
        checkbox.stateChanged.connect(self.on_checkbox_state_changed)
        self.setCellWidget(row, 0, checkbox)

        # 其他列数据
        self.setItem(row, 1, QTableWidgetItem(contact["wechat_no"]))
        self.setItem(row, 2, QTableWidgetItem(contact["nickname"]))
        self.setItem(row, 3, QTableWidgetItem(contact["remark"]))
        self.setItem(row, 4, QTableWidgetItem(contact["wechat_tag"]))
        self.setItem(row, 5, QTableWidgetItem(contact["contact_groups"]))
        self.setItem(row, 6, QTableWidgetItem(str(contact["id"])))

    def on_checkbox_state_changed(self, state):
        """单个复选框状态变化时更新表头状态 - 使用新的状态锁机制"""
        # 状态锁检查：如果正在批量更新状态（来自表头），直接返回
        if self._updating_state:
            return

        # 直接更新表头状态（状态锁机制会防止递归）
        self.update_header_checkbox_state()

    def get_selected_contacts(self):
        """获取选中的联系人"""
        selected = []
        for row in range(self.rowCount()):
            checkbox = self.cellWidget(row, 0)
            if checkbox and checkbox.isChecked():
                # 安全获取每一列的数据，避免None错误
                wechat_no = self.item(row, 1).text() if self.item(row, 1) else ""
                nickname = self.item(row, 2).text() if self.item(row, 2) else ""
                remark = self.item(row, 3).text() if self.item(row, 3) else ""
                wechat_tag = self.item(row, 4).text() if self.item(row, 4) else ""
                contact_groups = self.item(row, 5).text() if self.item(row, 5) else ""
                contact_id = self.item(row, 6).text() if self.item(row, 6) else ""
                
                selected.append({
                    'wechat_no': wechat_no,
                    'nickname': nickname,
                    'remark': remark,
                    'wechat_tag': wechat_tag,
                    'contact_groups': contact_groups,
                    'contact_id': contact_id
                })
        return selected

class CenterWidgetDelegate(QStyledItemDelegate):
    """让 setCellWidget 的任意 widget 在单元格水平 + 垂直居中"""
    def __init__(self, parent=None):
        super().__init__(parent)

    def initStyleOption(self, option, index):
        super().initStyleOption(option, index)
        # 关键：把矩形改成居中
        widget = self.parent().cellWidget(index.row(), index.column())
        if widget is None:
            return
        # 计算居中
        w = widget.sizeHint().width()
        h = widget.sizeHint().height()
        r = option.rect
        x = r.x() + max(0, (r.width() - w) // 2)
        y = r.y() + max(0, (r.height() - h) // 2)
        option.rect = QRect(x, y, w, h)

# 测试代码
if __name__ == "__main__":
    import sys
    from PySide6.QtWidgets import QApplication

    app = QApplication(sys.argv)
    
    # 初始化主题
    from config import cfg
    setTheme(cfg.themeMode.value)

    dialog = PrivateMsgTaskDialog()
    dialog.show()

    sys.exit(app.exec())

