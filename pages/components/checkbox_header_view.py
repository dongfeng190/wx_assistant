from enum import Enum
from PySide6.QtWidgets import QHeaderView, QStyleOptionButton, QStyle
from PySide6.QtCore import Qt, QRect, Signal
from PySide6.QtGui import QPainter, QColor, QPen, QPainterPath
from qfluentwidgets import isDarkTheme

class HeaderCheckBoxState(Enum):
    """表头复选框状态枚举，完全匹配qfluentwidgets CheckBox"""
    NORMAL = 0
    HOVER = 1
    PRESSED = 2
    CHECKED = 3
    CHECKED_HOVER = 4
    CHECKED_PRESSED = 5
    DISABLED = 6
    CHECKED_DISABLED = 7

class CheckBoxCheckState(Enum):
    """复选框选中状态枚举 - 支持三态"""
    UNCHECKED = 0
    CHECKED = 1
    PARTIALLY_CHECKED = 2  # 中间状态

class CheckBoxHeaderView(QHeaderView):
    """自定义表头，在第一列显示复选框 - 样式与FluentCheckBox一致"""
    checkStatusChange = Signal(int)  # 定义信号，参数改为int类型，支持三态

    def __init__(self, check_col_index=0, orientation=Qt.Orientation.Horizontal, parent=None):
        super().__init__(orientation, parent)
        self.check_state = CheckBoxCheckState.UNCHECKED  # 使用三态枚举
        self.check_col_index = check_col_index
        self.setSectionsClickable(True)  # 确保表头可点击
        self.setMinimumSectionSize(50)  # 关键修改：设置最小节宽

        # 状态跟踪，完全匹配qfluentwidgets - 8状态支持
        self.is_pressed = False
        self.is_hover = False
        self.is_disabled = False

        # 启用鼠标跟踪，更好地处理悬停状态
        self.setMouseTracking(True)

    def _get_border_color(self, state: HeaderCheckBoxState):
        """获取边框颜色 - 严格按qfluentwidgets标准，8状态完整支持，中间状态使用选中边框色"""
        if isDarkTheme():
            # 暗色主题精确颜色映射
            if state in [HeaderCheckBoxState.CHECKED, HeaderCheckBoxState.CHECKED_HOVER, HeaderCheckBoxState.CHECKED_PRESSED]:
                # 选中状态（包括中间状态）使用高亮边框色
                if state == HeaderCheckBoxState.CHECKED:
                    return QColor(41, 241, 255, 255)  # 修正主题色 - 暗色主题
                elif state == HeaderCheckBoxState.CHECKED_HOVER:
                    return QColor(37, 217, 230, 255)  # 选中悬停变体
                elif state == HeaderCheckBoxState.CHECKED_PRESSED:
                    return QColor(37, 198, 209, 255)  # 选中按下变体
            elif state == HeaderCheckBoxState.HOVER:
                return QColor(255, 255, 255, 141)  # 白色，透明度141
            elif state == HeaderCheckBoxState.PRESSED:
                return QColor(255, 255, 255, 40)   # 白色，透明度40
            elif state == HeaderCheckBoxState.DISABLED:
                return QColor(255, 255, 255, 41)   # 白色，透明度41
            elif state == HeaderCheckBoxState.CHECKED_DISABLED:
                return QColor(0, 0, 0, 0)          # 完全透明
            else:  # NORMAL
                return QColor(255, 255, 255, 141)  # 白色，透明度141
        else:
            # 亮色主题精确颜色映射
            if state in [HeaderCheckBoxState.CHECKED, HeaderCheckBoxState.CHECKED_HOVER, HeaderCheckBoxState.CHECKED_PRESSED]:
                # 选中状态（包括中间状态）使用高亮边框色
                if state == HeaderCheckBoxState.CHECKED:
                    return QColor(0, 159, 170, 255)  # 修正主题色 - 亮色主题
                elif state == HeaderCheckBoxState.CHECKED_HOVER:
                    return QColor(0, 167, 179, 255)  # 选中悬停变体
                elif state == HeaderCheckBoxState.CHECKED_PRESSED:
                    return QColor(45, 170, 179, 255)  # 选中按下变体
            elif state == HeaderCheckBoxState.HOVER:
                return QColor(0, 0, 0, 143)        # 黑色，透明度143
            elif state == HeaderCheckBoxState.PRESSED:
                return QColor(0, 0, 0, 69)         # 黑色，透明度69
            elif state == HeaderCheckBoxState.DISABLED:
                return QColor(0, 0, 0, 56)         # 黑色，透明度56
            elif state == HeaderCheckBoxState.CHECKED_DISABLED:
                return QColor(0, 0, 0, 0)          # 完全透明
            else:  # NORMAL
                return QColor(0, 0, 0, 122)        # 黑色，透明度122

    def _get_background_color(self, state: HeaderCheckBoxState):
        """获取背景颜色 - 严格按qfluentwidgets标准，8状态完整支持，中间状态使用选中颜色"""
        if isDarkTheme():
            # 暗色主题精确颜色映射
            if state in [HeaderCheckBoxState.CHECKED, HeaderCheckBoxState.CHECKED_HOVER, HeaderCheckBoxState.CHECKED_PRESSED]:
                # 选中状态（包括中间状态）使用高亮背景色
                if state == HeaderCheckBoxState.CHECKED:
                    return QColor(41, 241, 255, 255)  # 修正主题色 - 暗色主题
                elif state == HeaderCheckBoxState.CHECKED_HOVER:
                    return QColor(37, 217, 230, 255)  # 选中悬停变体
                elif state == HeaderCheckBoxState.CHECKED_PRESSED:
                    return QColor(37, 198, 209, 255)  # 选中按下变体
            elif state == HeaderCheckBoxState.HOVER:
                return QColor(255, 255, 255, 11)   # 白色，透明度11
            elif state == HeaderCheckBoxState.PRESSED:
                return QColor(255, 255, 255, 18)   # 白色，透明度18
            elif state == HeaderCheckBoxState.DISABLED:
                return QColor(0, 0, 0, 0)          # 完全透明
            elif state == HeaderCheckBoxState.CHECKED_DISABLED:
                return QColor(255, 255, 255, 41)   # 白色，透明度41
            else:  # NORMAL
                return QColor(0, 0, 0, 26)         # 黑色，透明度26
        else:
            # 亮色主题精确颜色映射
            if state in [HeaderCheckBoxState.CHECKED, HeaderCheckBoxState.CHECKED_HOVER, HeaderCheckBoxState.CHECKED_PRESSED]:
                # 选中状态（包括中间状态）使用高亮背景色
                if state == HeaderCheckBoxState.CHECKED:
                    return QColor(0, 159, 170, 255)  # 修正主题色 - 亮色主题
                elif state == HeaderCheckBoxState.CHECKED_HOVER:
                    return QColor(0, 167, 179, 255)  # 选中悬停变体
                elif state == HeaderCheckBoxState.CHECKED_PRESSED:
                    return QColor(45, 170, 179, 255)  # 选中按下变体
            elif state == HeaderCheckBoxState.HOVER:
                return QColor(0, 0, 0, 13)         # 黑色，透明度13
            elif state == HeaderCheckBoxState.PRESSED:
                return QColor(0, 0, 0, 31)         # 黑色，透明度31
            elif state == HeaderCheckBoxState.DISABLED:
                return QColor(0, 0, 0, 0)          # 完全透明
            elif state == HeaderCheckBoxState.CHECKED_DISABLED:
                return QColor(0, 0, 0, 56)         # 黑色，透明度56
            else:  # NORMAL
                return QColor(0, 0, 0, 6)          # 黑色，透明度6

    def _get_current_state(self) -> HeaderCheckBoxState:
        """获取当前状态 - 8状态完整判断逻辑，支持三态"""
        if not self.isEnabled() or self.is_disabled:
            if self.check_state == CheckBoxCheckState.CHECKED:
                return HeaderCheckBoxState.CHECKED_DISABLED
            else:
                return HeaderCheckBoxState.DISABLED

        if self.check_state in [CheckBoxCheckState.CHECKED, CheckBoxCheckState.PARTIALLY_CHECKED]:
            # 选中状态和中間状态都使用选中状态的视觉样式
            if self.is_pressed:
                return HeaderCheckBoxState.CHECKED_PRESSED
            elif self.is_hover:
                return HeaderCheckBoxState.CHECKED_HOVER
            else:
                return HeaderCheckBoxState.CHECKED
        else:  # UNCHECKED 使用未选中的视觉状态
            if self.is_pressed:
                return HeaderCheckBoxState.PRESSED
            elif self.is_hover:
                return HeaderCheckBoxState.HOVER
            else:
                return HeaderCheckBoxState.NORMAL

    def paintSection(self, painter, rect, logicalIndex):
        if logicalIndex != self.check_col_index:
            # 对于非复选框列，调用默认绘制
            super().paintSection(painter, rect, logicalIndex)
            return

        # 对于复选框列，完全自定义绘制 - 严格按qfluentwidgets标准
        # 1. 先绘制表头背景，确保与其他列一致
        # painter.save()
        # if isDarkTheme():
        #     header_bg = QColor(45, 45, 45)  # 深色主题表头背景
        # else:
        #     header_bg = QColor(240, 240, 240)  # 浅色主题表头背景
        # painter.fillRect(rect, header_bg)
        # painter.restore()

        # 2. 使用与FluentCheckBox匹配的自定义尺寸（不是系统标准尺寸）
        # FluentCheckBox实际尺寸约为20x20，但我们需要匹配表格中的视觉效果
        checkbox_size = 20  # 匹配FluentCheckBox的实际尺寸
        checkbox_rect = QRect(
            rect.center().x() - checkbox_size // 2,
            rect.center().y() - checkbox_size // 2,
            checkbox_size,
            checkbox_size
        )

        # 3. 绘制复选框 - 使用当前颜色系统
        painter.setRenderHints(QPainter.RenderHint.Antialiasing)

        # 使用8状态颜色方法 - 获取当前状态
        current_state = self._get_current_state()
        painter.setPen(self._get_border_color(current_state))
        painter.setBrush(self._get_background_color(current_state))
        painter.drawRoundedRect(checkbox_rect, 4.5, 4.5)

        # 关键修复：绘制表头单元格边框，确保与其他列一致
        # 使用系统边框颜色，确保与qfluentwidgets标准一致
        # 通过Qt系统调色板获取真实的表头边框颜色
        from PySide6.QtGui import QPalette
        palette = self.palette()

        if isDarkTheme():
            # 深色主题：使用系统调色板获取真实的边框颜色
            # 表头边框通常为分割线颜色或边框颜色
            cell_border_color = palette.color(QPalette.ColorRole.Mid).lighter(120)
            # 如果系统颜色不可用，使用qfluentwidgets标准色
            if cell_border_color == QColor(0,0,0):
                cell_border_color = QColor(60, 60, 60)  # qfluentwidgets标准深色边框
        else:
            # 亮色主题：使用系统调色板获取真实的边框颜色
            cell_border_color = palette.color(QPalette.ColorRole.Mid)
            # 如果系统颜色不可用，使用qfluentwidgets标准色
            if cell_border_color == QColor(0,0,0):
                cell_border_color = QColor(180, 180, 180)  # qfluentwidgets标准亮色边框

        # 关键修复：绘制单元格右边框，与其他列保持一致（不覆盖checkbox）
        # 深度分析：获取表头其他单元格边框的精确参数
        # 通过系统样式分析获取真实的边框设置
        from PySide6.QtWidgets import QStyleOptionHeader, QStyle
        from PySide6.QtGui import QPalette

        # 深度分析1：获取系统表头边框的精确参数
        # 创建样式选项来匹配真实的表头单元格样式
        system_header_opt = QStyleOptionHeader()
        system_header_opt.initFrom(self)
        system_header_opt.orientation = self.orientation()
        system_header_opt.state = QStyle.State_Enabled

        # 深度分析2：获取系统边框的精确参数
        # 分析其他单元格的边框：颜色、线宽、位置
        if isDarkTheme():
            # 深色主题：精确分析边框参数
            # 获取系统调色板中的分割线/边框颜色
            system_border_color = self.palette().color(QPalette.ColorRole.Mid)
            # 调整亮度确保是深色主题的边框色
            if system_border_color.lightness() > 60:
                system_border_color = QColor(45, 45, 45)  # 深色主题标准边框

            # 获取系统标准线宽（通常为1像素）
            system_border_width = 1

            # 精确位置：分析其他单元格的边框位置
            # 右侧边框位置：单元格右侧边缘
            right_border_exact_x = rect.right() - system_border_width + 3

        else:
            # 亮色主题：精确分析边框参数
            # 获取系统调色板中的分割线/边框颜色
            system_border_color = self.palette().color(QPalette.ColorRole.Mid)
            # 确保是亮色主题的边框色
            if system_border_color.lightness() < 180:
                system_border_color = QColor(200, 200, 200)  # 亮色主题标准边框

            # 获取系统标准线宽（通常为1像素）
            system_border_width = 1

            # 精确位置：分析其他单元格的边框位置
            # 右侧边框位置：单元格右侧边缘
            right_border_exact_x = rect.right() - system_border_width + 3

        # 深度分析3：获取底部边框的精确参数
        # 底部边框位置：精确对齐到其他单元格的底部边缘
        bottom_border_exact_y = rect.bottom() +1

        # 深度分析4：确保边框完美连接
        # 右侧边框：从顶部到底部，使用系统参数
        painter.setPen(QPen(system_border_color, system_border_width))
        painter.drawLine(right_border_exact_x, rect.top(), right_border_exact_x, rect.bottom() + 2)

        # 深度分析5：底部边框完美连接
        # 底部边框：从左到右，确保与右侧边框完美对接
        # 关键：精确连接到右侧边框的末端，形成完整的L形
        # 提亮底部边框颜色0.5
        lighter_border_color = system_border_color.lighter(110)  # 提亮5%  
        painter.setPen(QPen(lighter_border_color, system_border_width + 1))
        painter.drawLine(rect.left(), bottom_border_exact_y,
                        right_border_exact_x + system_border_width, bottom_border_exact_y)

        # 4. 绘制勾选图标（支持三态）
        if self.check_state != CheckBoxCheckState.UNCHECKED:
            self._draw_check_icon(painter, checkbox_rect)

    def _draw_check_icon(self, painter, rect):
        """绘制勾选图标 - 匹配FluentCheckBox的比例，支持三态"""
        if self.check_state == CheckBoxCheckState.UNCHECKED:
            return

        painter.save()

        # 关键修复：根据主题设置对号颜色
        if isDarkTheme():
            # 深色主题使用黑色对号
            check_color = QColor(0, 0, 0)
        else:
            # 亮色主题使用白色对号
            check_color = QColor(255, 255, 255)

        if self.check_state == CheckBoxCheckState.CHECKED:
            # 绘制勾选状态 - 原有逻辑
            painter.setPen(QPen(check_color, 1, Qt.SolidLine))  # 使用主题适配的颜色

            # 匹配FluentCheckBox的勾选图标比例
            margin = rect.width() // 3  # 标准边距
            x1 = rect.left() + margin - 1  # 稍微调整起点
            y1 = rect.center().y()
            x2 = rect.left() + rect.width() // 2 - margin // 4  # 中间点
            y2 = rect.bottom() - margin + 1  # 稍微调整终点
            x3 = rect.right() - margin + 1  # 稍微调整终点
            y3 = rect.top() + margin  # 顶点位置

            # 绘制勾选路径
            path = QPainterPath()
            path.moveTo(x1, y1)
            path.lineTo(x2, y2)
            path.lineTo(x3, y3)
            painter.drawPath(path)

        elif self.check_state == CheckBoxCheckState.PARTIALLY_CHECKED:
            # 绘制中间状态 - 横线
            painter.setPen(QPen(check_color, 1.5, Qt.SolidLine))  # 稍微粗一点，确保可见

            # 计算横线的位置和长度 - 匹配FluentCheckBox的比例
            margin = rect.width() // 4  # 比勾选状态稍微小一点的边距
            line_y = rect.center().y()  # 垂直居中
            line_start_x = rect.left() + margin
            line_end_x = rect.right() - margin

            # 绘制横线
            painter.drawLine(line_start_x, line_y, line_end_x, line_y)

        painter.restore()

    def mousePressEvent(self, event):
        # 处理鼠标点击事件 - 优化交互逻辑，只有选中和取消两种状态
        if event.button() == Qt.LeftButton:
            # 获取点击位置的逻辑索引
            index = self.logicalIndexAt(event.pos())

            if index == self.check_col_index:
                # 只在点击复选框列时处理 - 优化交互逻辑
                self.is_pressed = True

                # 优化后的交互逻辑：
                # 1. 未选中状态 -> 点击后变为选中状态
                # 2. 选中状态 -> 点击后变为未选中状态
                # 3. 中间状态 -> 点击后变为选中状态（从部分选择到全选）
                if self.check_state == CheckBoxCheckState.UNCHECKED:
                    self.check_state = CheckBoxCheckState.CHECKED
                elif self.check_state == CheckBoxCheckState.CHECKED:
                    self.check_state = CheckBoxCheckState.UNCHECKED
                else:  # PARTIALLY_CHECKED - 中间状态点击后变为选中
                    self.check_state = CheckBoxCheckState.CHECKED

                # 只更新一次，避免双重更新导致的闪烁
                self.updateSection(self.check_col_index)
                # 发射状态改变信号（参数改为int类型）
                self.checkStatusChange.emit(self.check_state.value)
                event.accept()
                return
            # 关键修复：点击其他列时完全不要更新复选框列，避免任何闪烁

        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        # 关键修复：只在需要时更新状态，避免闪烁
        if self.is_pressed:
            self.is_pressed = False
            # 只在鼠标实际在复选框列上释放时才更新，避免误触发
            index = self.logicalIndexAt(event.pos())
            if index == self.check_col_index:
                self.updateSection(self.check_col_index)
        super().mouseReleaseEvent(event)

    def mouseMoveEvent(self, event):
        # 智能处理鼠标移动，精确控制悬停状态
        index = self.logicalIndexAt(event.pos())

        if index == self.check_col_index:
            # 鼠标在复选框列上
            if not self.is_hover:
                self.is_hover = True
                self.updateSection(self.check_col_index)
        else:
            # 鼠标不在复选框列上
            if self.is_hover:
                self.is_hover = False
                self.updateSection(self.check_col_index)

        super().mouseMoveEvent(event)

    def leaveEvent(self, event):
        # 修复leaveEvent事件错误 - 鼠标离开整个表头区域
        if self.is_hover:
            self.is_hover = False
            # 鼠标离开表头区域，安全地更新复选框列
            self.updateSection(self.check_col_index)
        super().leaveEvent(event)

    def set_check_state(self, state):
        """设置复选框状态 - 支持三态"""
        if isinstance(state, int):
            state = CheckBoxCheckState(state)

        if self.check_state != state:
            self.check_state = state
            self.updateSection(self.check_col_index)
            self.checkStatusChange.emit(self.check_state.value)

    def get_check_state(self):
        """获取当前复选框状态"""
        return self.check_state

    def is_checked(self):
        """兼容旧版本 - 返回布尔值"""
        return self.check_state == CheckBoxCheckState.CHECKED

    def set_checked(self, checked):
        """兼容旧版本 - 设置布尔值"""
        new_state = CheckBoxCheckState.CHECKED if checked else CheckBoxCheckState.UNCHECKED
        self.set_check_state(new_state)