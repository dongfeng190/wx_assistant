from PySide6.QtCore import Qt
from qfluentwidgets import InfoBar, InfoBarPosition


def create_desktop_bottom_right_info_bar(title: str, content: str, info_type: int, parent=None):
    """
    创建桌面右下角信息提示条

    Args:
        title: 提示标题
        content: 提示内容
        info_type: 信息类型 (1=一般信息, 2=警告信息, 3=错误信息, 4=成功信息)
        parent: 父窗口，默认为桌面视图
    """
    if parent is None:
        parent = InfoBar.desktopView()

    if info_type == 1:  # 一般信息
        InfoBar.info(
            title=title,
            content=content,
            orient=Qt.Vertical,
            position=InfoBarPosition.BOTTOM_RIGHT,
            parent=parent
        )
    elif info_type == 2:  # 警告信息
        InfoBar.warning(
            title=title,
            content=content,
            orient=Qt.Vertical,
            position=InfoBarPosition.BOTTOM_RIGHT,
            parent=parent
        )
    elif info_type == 3:  # 错误信息
        InfoBar.error(
            title=title,
            content=content,
            orient=Qt.Vertical,
            position=InfoBarPosition.BOTTOM_RIGHT,
            parent=parent
        )
    elif info_type == 4:  # 成功信息
        InfoBar.success(
            title=title,
            content=content,
            orient=Qt.Vertical,
            position=InfoBarPosition.BOTTOM_RIGHT,
            parent=parent
        )

def create_desktop_top_right_info_bar(title: str, content: str, info_type: int, parent=None):
    """
    创建桌面右上角信息提示条

    Args:
        title: 提示标题
        content: 提示内容
        info_type: 信息类型 (1=一般信息, 2=警告信息, 3=错误信息, 4=成功信息)
        parent: 父窗口，默认为桌面视图
    """
    if parent is None:
        parent = InfoBar.desktopView()

    if info_type == 1:  # 一般信息
        InfoBar.info(
            title=title,
            content=content,
            orient=Qt.Vertical,
            position=InfoBarPosition.TOP_RIGHT,
            parent=parent
        )
    elif info_type == 2:  # 警告信息
        InfoBar.warning(
            title=title,
            content=content,
            orient=Qt.Vertical,
            position=InfoBarPosition.TOP_RIGHT,
            parent=parent
        )
    elif info_type == 3:  # 错误信息
        InfoBar.error(
            title=title,
            content=content,
            orient=Qt.Vertical,
            position=InfoBarPosition.TOP_RIGHT,
            parent=parent
        )
    elif info_type == 4:  # 成功信息
        InfoBar.success(
            title=title,
            content=content,
            orient=Qt.Vertical,
            position=InfoBarPosition.TOP_RIGHT,
            parent=parent
        )

def create_desktop_top_left_info_bar(title: str, content: str, info_type: int, parent=None):
    """
    创建桌面左下角信息提示条

    Args:
        title: 提示标题
        content: 提示内容
        info_type: 信息类型 (1=一般信息, 2=警告信息, 3=错误信息, 4=成功信息)
        parent: 父窗口，默认为桌面视图
    """
    if parent is None:
        parent = InfoBar.desktopView()

    if info_type == 1:  # 一般信息
        InfoBar.info(
            title=title,
            content=content,
            orient=Qt.Vertical,
            position=InfoBarPosition.TOP_LEFT,
            parent=parent
        )
    elif info_type == 2:  # 警告信息
        InfoBar.warning(
            title=title,
            content=content,
            orient=Qt.Vertical,
            position=InfoBarPosition.TOP_LEFT,
            parent=parent
        )
    elif info_type == 3:  # 错误信息
        InfoBar.error(
            title=title,
            content=content,
            orient=Qt.Vertical,
            position=InfoBarPosition.TOP_LEFT,
            parent=parent
        )
    elif info_type == 4:  # 成功信息
        InfoBar.success(
            title=title,
            content=content,
            orient=Qt.Vertical,
            position=InfoBarPosition.TOP_LEFT,
            parent=parent
        )

def create_desktop_bottom_left_info_bar(title: str, content: str, info_type: int, parent=None):
    """
    创建桌面左下角信息提示条

    Args:
        title: 提示标题
        content: 提示内容
        info_type: 信息类型 (1=一般信息, 2=警告信息, 3=错误信息, 4=成功信息)
        parent: 父窗口，默认为桌面视图
    """
    if parent is None:
        parent = InfoBar.desktopView()

    if info_type == 1:  # 一般信息
        InfoBar.info(
            title=title,
            content=content,
            orient=Qt.Vertical,
            position=InfoBarPosition.BOTTOM_LEFT,
            parent=parent
        )
    elif info_type == 2:  # 警告信息
        InfoBar.warning(
            title=title,
            content=content,
            orient=Qt.Vertical,
            position=InfoBarPosition.BOTTOM_LEFT,
            parent=parent
        )
    elif info_type == 3:  # 错误信息
        InfoBar.error(
            title=title,
            content=content,
            orient=Qt.Vertical,
            position=InfoBarPosition.BOTTOM_LEFT,
            parent=parent
        )
    elif info_type == 4:  # 成功信息
        InfoBar.success(
            title=title,
            content=content,
            orient=Qt.Vertical,
            position=InfoBarPosition.BOTTOM_LEFT,
            parent=parent
        )

def create_desktop_bottom_center_info_bar(title: str, content: str, info_type: int, parent=None):
    """
    创建桌面底部居中信息提示条

    Args:
        title: 提示标题
        content: 提示内容
        info_type: 信息类型 (1=一般信息, 2=警告信息, 3=错误信息, 4=成功信息)
        parent: 父窗口，默认为桌面视图
    """
    if parent is None:
        parent = InfoBar.desktopView()

    if info_type == 1:  # 一般信息
        InfoBar.info(
            title=title,
            content=content,
            orient=Qt.Vertical,
            position=InfoBarPosition.BOTTOM,
            parent=parent
        )
    elif info_type == 2:  # 警告信息
        InfoBar.warning(
            title=title,
            content=content,
            orient=Qt.Vertical,
            position=InfoBarPosition.BOTTOM,
            parent=parent
        )
    elif info_type == 3:  # 错误信息
        InfoBar.error(
            title=title,
            content=content,
            orient=Qt.Vertical,
            position=InfoBarPosition.BOTTOM,
            parent=parent
        )
    elif info_type == 4:  # 成功信息
        InfoBar.success(
            title=title,
            content=content,
            orient=Qt.Vertical,
            position=InfoBarPosition.BOTTOM,
            parent=parent
        )

def create_desktop_top_center_info_bar(title: str, content: str, info_type: int, parent=None):
    """
    创建桌面顶部居中信息提示条

    Args:
        title: 提示标题
        content: 提示内容
        info_type: 信息类型 (1=一般信息, 2=警告信息, 3=错误信息, 4=成功信息)
        parent: 父窗口，默认为桌面视图
    """
    if parent is None:
        parent = InfoBar.desktopView()

    if info_type == 1:  # 一般信息
        InfoBar.info(
            title=title,
            content=content,
            orient=Qt.Vertical,
            position=InfoBarPosition.TOP,
            parent=parent
        )
    elif info_type == 2:  # 警告信息
        InfoBar.warning(
            title=title,
            content=content,
            orient=Qt.Vertical,
            position=InfoBarPosition.TOP,
            parent=parent
        )
    elif info_type == 3:  # 错误信息
        InfoBar.error(
            title=title,
            content=content,
            orient=Qt.Vertical,
            position=InfoBarPosition.TOP,
            parent=parent
        )
    elif info_type == 4:  # 成功信息
        InfoBar.success(
            title=title,
            content=content,
            orient=Qt.Vertical,
            position=InfoBarPosition.TOP,
            parent=parent
        )

        