"""数据库迁移：添加 is_vectorized 和 vectorize_time 字段"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend.db.mysql import MySQLManager

db = MySQLManager()

# 检查并添加 is_vectorized
try:
    check = db.fetch_one("SHOW COLUMNS FROM tb_file_info LIKE 'is_vectorized'")
    if not check:
        db.execute("ALTER TABLE tb_file_info ADD COLUMN is_vectorized TINYINT(1) DEFAULT 0 COMMENT '是否已向量化'")
        print("is_vectorized 字段已添加")
    else:
        print("is_vectorized 字段已存在")
except Exception as e:
    print(f"is_vectorized 错误: {e}")

# 检查并添加 vectorize_time
try:
    check = db.fetch_one("SHOW COLUMNS FROM tb_file_info LIKE 'vectorize_time'")
    if not check:
        db.execute("ALTER TABLE tb_file_info ADD COLUMN vectorize_time DATETIME DEFAULT NULL COMMENT '向量化时间'")
        print("vectorize_time 字段已添加")
    else:
        print("vectorize_time 字段已存在")
except Exception as e:
    print(f"vectorize_time 错误: {e}")

print("迁移完成")