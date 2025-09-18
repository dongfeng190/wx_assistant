# coding:utf-8
import os
import sys
from PySide6.QtWidgets import QListWidget, QListWidgetItem, QAbstractItemView
from PySide6.QtCore import Qt, QMimeData, QPoint, QSize
from PySide6.QtGui import QDrag, QDropEvent

from qfluentwidgets import (ListWidget, CheckBox as FluentCheckBox, setTheme)

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

class CheckBoxListWidget(ListWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSelectionMode(QAbstractItemView.ExtendedSelection)

        # 设置项目高度
        self.setUniformItemSizes(True)
        self.setGridSize(QSize(200, 45))  # 设置统一的项目尺寸

    def add_checkable_item(self, text, data=None, checked=False):
        """添加带复选框的项目"""
        item = QListWidgetItem(text)
        item.setCheckState(Qt.Checked if checked else Qt.Unchecked)
        if data:
            item.setData(Qt.UserRole, data)

        # 设置项目高度
        item.setSizeHint(QSize(200, 45))
        self.addItem(item)

    def get_checked_items(self):
        """获取所有选中的项目"""
        checked_items = []
        for i in range(self.count()):
            item = self.item(i)
            if item.checkState() == Qt.Checked:
                checked_items.append({
                    'text': item.text(),
                    'data': item.data(Qt.UserRole)
                })
        return checked_items

# 测试代码
if __name__ == "__main__":
    import sys
    from PySide6.QtWidgets import QApplication, QVBoxLayout, QWidget, QLabel

    app = QApplication(sys.argv)

    # 初始化主题
    from config import cfg
    setTheme(cfg.themeMode.value)

    window = QWidget()
    layout = QVBoxLayout()

    label = QLabel("拖拽排序测试 - 尝试拖拽下面的项目重新排序")
    layout.addWidget(label)


    # 创建可拖拽复选框列表
    checkbox_label = QLabel("带复选框的拖拽排序测试")
    layout.addWidget(checkbox_label)

    checkbox_list = CheckBoxListWidget()

    # 添加带复选框的测试项目
    checkbox_items = ["标签1", "标签2", "标签3", "标签4"]
    for item_text in checkbox_items:
        checkbox_list.add_checkable_item(item_text)

    layout.addWidget(checkbox_list)

    window.setLayout(layout)
    window.setWindowTitle("拖拽排序测试")
    window.resize(400, 500)
    window.show()

    sys.exit(app.exec())