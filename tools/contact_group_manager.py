"""
联系人分组管理器 - 处理分组的JSON文件存储
"""
import json
import os
from typing import List, Dict, Any
from datetime import datetime


class ContactGroupManager:
    """联系人分组管理器 - 负责分组的CRUD操作和JSON文件管理"""

    def __init__(self, config_dir: str = ".\\config"):
        """
        初始化分组管理器

        Args:
            config_dir: 配置文件目录路径，默认为.\\config
        """
        self.config_dir = config_dir
        self.groups_file = os.path.join(config_dir, "contact_groups.json")
        self._ensure_config_dir()

    def _ensure_config_dir(self):
        """确保配置目录存在"""
        if not os.path.exists(self.config_dir):
            os.makedirs(self.config_dir)

    def load_groups(self) -> List[Dict[str, Any]]:
        """
        从JSON文件加载分组数据

        Returns:
            分组列表，如果文件不存在则返回默认分组
        """
        try:
            if os.path.exists(self.groups_file):
                with open(self.groups_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get('groups', [])
            else:
                # 创建默认分组
                default_groups = [
                    {"id": 0, "name": "无分组", "count": 0}
                ]
                self.save_groups(default_groups)
                return default_groups
        except (json.JSONDecodeError, IOError) as e:
            print(f"加载分组数据失败: {e}")
            # 返回默认分组
            return [{"id": 0, "name": "无分组", "count": 0}]

    def save_groups(self, groups: List[Dict[str, Any]]) -> bool:
        """
        保存分组数据到JSON文件

        Args:
            groups: 分组列表

        Returns:
            是否保存成功
        """
        try:
            self._ensure_config_dir()
            data = {
                "groups": groups,
                "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "version": "1.0"
            }

            with open(self.groups_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except (IOError, OSError) as e:
            print(f"保存分组数据失败: {e}")
            return False

    def add_group(self, name: str) -> Dict[str, Any]:
        """
        添加新分组

        Args:
            name: 分组名称

        Returns:
            新创建的分组信息
        """
        groups = self.load_groups()

        # 检查是否已存在同名分组
        for group in groups:
            if group['name'] == name:
                raise ValueError(f"分组 '{name}' 已存在")

        # 生成新ID
        max_id = max([group['id'] for group in groups]) if groups else 0
        new_group = {
            "id": max_id + 1,
            "name": name,
            "count": 0
        }

        groups.append(new_group)

        if self.save_groups(groups):
            return new_group
        else:
            raise RuntimeError("保存分组失败")

    def update_group_count(self, group_id: int, count: int) -> bool:
        """
        更新分组中的联系人数量

        Args:
            group_id: 分组ID
            count: 新的数量

        Returns:
            是否更新成功
        """
        groups = self.load_groups()

        for group in groups:
            if group['id'] == group_id:
                group['count'] = count
                return self.save_groups(groups)

        return False

    def delete_group(self, group_id: int) -> bool:
        """
        删除分组

        Args:
            group_id: 要删除的分组ID

        Returns:
            是否删除成功
        """
        # 不能删除默认的"无分组"
        if group_id == 0:
            return False

        groups = self.load_groups()

        # 过滤掉要删除的分组
        new_groups = [group for group in groups if group['id'] != group_id]

        # 如果分组数量没有变化，说明没有找到要删除的分组
        if len(new_groups) == len(groups):
            return False

        return self.save_groups(new_groups)

    def get_group_by_name(self, name: str) -> Dict[str, Any]:
        """
        根据名称获取分组

        Args:
            name: 分组名称

        Returns:
            分组信息，如果不存在返回None
        """
        groups = self.load_groups()

        for group in groups:
            if group['name'] == name:
                return group

        return None

    def get_group_by_id(self, group_id: int) -> Dict[str, Any]:
        """
        根据ID获取分组

        Args:
            group_id: 分组ID

        Returns:
            分组信息，如果不存在返回None
        """
        groups = self.load_groups()

        for group in groups:
            if group['id'] == group_id:
                return group

        return None

    def get_groups_file_path(self) -> str:
        """获取分组文件路径"""
        return self.groups_file