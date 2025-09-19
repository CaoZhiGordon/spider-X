#!/usr/bin/env python3
"""
数据库迁移脚本：为comment表添加子评论支持字段
"""

import sqlite3
import os
from pathlib import Path

def migrate_database():
    """迁移数据库结构"""
    db_path = Path("data.db")
    
    if not db_path.exists():
        print("数据库文件不存在，无需迁移")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # 检查是否已经存在新字段
        cursor.execute("PRAGMA table_info(comment)")
        columns = [column[1] for column in cursor.fetchall()]
        
        # 添加缺失的字段
        if "parent_comment_id" not in columns:
            print("添加 parent_comment_id 字段...")
            cursor.execute("ALTER TABLE comment ADD COLUMN parent_comment_id INTEGER")
        
        if "comment_level" not in columns:
            print("添加 comment_level 字段...")
            cursor.execute("ALTER TABLE comment ADD COLUMN comment_level INTEGER DEFAULT 1")
        
        # 为现有数据设置默认值
        cursor.execute("UPDATE comment SET comment_level = 1 WHERE comment_level IS NULL")
        cursor.execute("UPDATE comment SET parent_comment_id = NULL WHERE parent_comment_id IS NULL")
        
        # 创建索引
        print("创建索引...")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_parent_comment ON comment(parent_comment_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_comment_level ON comment(comment_level)")
        
        conn.commit()
        print("数据库迁移完成！")
        
    except Exception as e:
        print(f"迁移失败: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    migrate_database() 