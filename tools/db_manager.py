# db_manager.py
import os
import sqlite3
from typing import Any, List, Tuple, Dict, Optional

class SQLiteManager:
    def __init__(self, db_path: str = "data/app.db") -> None:
        """
        初始化：
        1. 如果目录不存在，自动创建
        2. 连接/创建数据库
        """
        self.db_path: str = db_path
        self._ensure_dir()
        self._conn: Optional[sqlite3.Connection] = None
        self._cursor: Optional[sqlite3.Cursor] = None
        self.connect()

    # ---------- 目录处理 ----------
    def _ensure_dir(self) -> None:
        """确保数据库所在目录存在"""
        dir_path = os.path.dirname(self.db_path)
        if dir_path and not os.path.exists(dir_path):
            os.makedirs(dir_path, exist_ok=True)

    # ---------- 连接/关闭 ----------
    def connect(self) -> None:
        self._conn = sqlite3.connect(self.db_path)
        self._cursor = self._conn.cursor()

    def close(self) -> None:
        if self._conn:
            self._conn.commit()
            self._cursor.close()
            self._conn.close()
            self._conn = None
            self._cursor = None

    # 上下文管理器
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    # ---------- 基础工具 ----------
    def commit(self) -> None:
        if self._conn:
            self._conn.commit()

    def execute(self, sql: str, params: Tuple = ()) -> sqlite3.Cursor:
        return self._cursor.execute(sql, params)

    def executemany(self, sql: str, seq_of_params: List[Tuple]) -> sqlite3.Cursor:
        return self._cursor.executemany(sql, seq_of_params)

    def fetchall(self, sql: str, params: Tuple = ()) -> List[Dict[str, Any]]:
        self._cursor.execute(sql, params)
        columns = [desc[0] for desc in self._cursor.description]
        return [dict(zip(columns, row)) for row in self._cursor.fetchall()]

    def fetchone(self, sql: str, params: Tuple = ()) -> Optional[Dict[str, Any]]:
        self._cursor.execute(sql, params)
        row = self._cursor.fetchone()
        if row:
            columns = [desc[0] for desc in self._cursor.description]
            return dict(zip(columns, row))
        return None

    # ---------- 建表 ----------
    def create_table(
        self,
        table: str,
        columns_sql: str,
        if_not_exists: bool = True
    ) -> None:
        if_sql = "IF NOT EXISTS" if if_not_exists else ""
        self.execute(f"CREATE TABLE {if_sql} {table} ({columns_sql})")
        self.commit()

    # ---------- 插入 ----------
    def insert(self, table: str, data: Dict[str, Any]) -> int:
        cols = ", ".join(data.keys())
        placeholders = ", ".join("?" * len(data))
        sql = f"INSERT INTO {table} ({cols}) VALUES ({placeholders})"
        self.execute(sql, tuple(data.values()))
        self.commit()
        return self._cursor.lastrowid

    def insert_many(self, table: str, data_list: List[Dict[str, Any]]) -> None:
        if not data_list:
            return
        cols = ", ".join(data_list[0].keys())
        placeholders = ", ".join("?" * len(data_list[0]))
        sql = f"INSERT INTO {table} ({cols}) VALUES ({placeholders})"
        self.executemany(sql, [tuple(d.values()) for d in data_list])
        self.commit()

    # ---------- 查询 ----------
    def select(
        self,
        table: str,
        where: str = "",
        params: Tuple = (),
        order_by: str = "",
        limit: int = 0
    ) -> List[Dict[str, Any]]:
        sql = f"SELECT * FROM {table}"
        if where:
            sql += f" WHERE {where}"
        if order_by:
            sql += f" ORDER BY {order_by}"
        if limit > 0:
            sql += f" LIMIT {limit}"
        return self.fetchall(sql, params)
    
    def count(
        self,
        table: str,
        where: str = "",
        params: Tuple = ()
    ) -> int:
        """获取记录数，比len(select())更高效"""
        sql = f"SELECT COUNT(*) as count FROM {table}"
        if where:
            sql += f" WHERE {where}"
        result = self.fetchone(sql, params)
        return result['count'] if result else 0

    # ---------- 更新 ----------
    def update(
        self,
        table: str,
        data: Dict[str, Any],
        where: str,
        params: Tuple = ()
    ) -> int:
        set_clause = ", ".join([f"{col}=?" for col in data.keys()])
        sql = f"UPDATE {table} SET {set_clause} WHERE {where}"
        self.execute(sql, tuple(data.values()) + params)
        self.commit()
        return self._cursor.rowcount

    # ---------- 批量更新 ----------
    def update_many_by_id(
        self,
        table: str,
        data_list: List[Dict[str, Any]],
        id_key: str = "id"
    ) -> int:
        if not data_list:
            return 0
        cols_to_update = [k for k in data_list[0].keys() if k != id_key]
        if not cols_to_update:
            return 0
        set_clause = ", ".join([f"{col}=?" for col in cols_to_update])
        sql = f"UPDATE {table} SET {set_clause} WHERE {id_key}=?"
        total = 0
        for row in data_list:
            params = [row[col] for col in cols_to_update] + [row[id_key]]
            self.execute(sql, tuple(params))
            total += self._cursor.rowcount
        self.commit()
        return total

    def update_many_by_where(
        self,
        table: str,
        data: Dict[str, Any],
        where: str,
        params: Tuple = ()
    ) -> int:
        if not data:
            return 0
        set_clause = ", ".join([f"{col}=?" for col in data.keys()])
        sql = f"UPDATE {table} SET {set_clause} WHERE {where}"
        self.execute(sql, tuple(data.values()) + params)
        self.commit()
        return self._cursor.rowcount

    # ---------- 删除 ----------
    def delete(self, table: str, where: str = "", params: Tuple = ()) -> int:
        sql = f"DELETE FROM {table}"
        if where:
            sql += f" WHERE {where}"
        self.execute(sql, params)
        self.commit()
        return self._cursor.rowcount