import pymysql
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backend.config.settings import MYSQL_CONFIG


def migrate():
    print("开始迁移tb_assessment表: 移除user_id UNIQUE约束，支持历史评估记录...")

    conn = pymysql.connect(
        host=MYSQL_CONFIG["host"],
        port=MYSQL_CONFIG["port"],
        user=MYSQL_CONFIG["user"],
        password=MYSQL_CONFIG["password"],
        database=MYSQL_CONFIG["database"],
        charset=MYSQL_CONFIG["charset"]
    )

    cursor = conn.cursor()

    try:
        cursor.execute("SHOW INDEX FROM tb_assessment WHERE Key_name = 'idx_user_id'")
        index_info = cursor.fetchall()

        if index_info:
            is_unique = any(row[1] == 0 for row in index_info)
            if is_unique:
                print("  检测到UNIQUE索引，正在移除...")
                cursor.execute("ALTER TABLE tb_assessment DROP INDEX idx_user_id")
                cursor.execute("ALTER TABLE tb_assessment ADD INDEX idx_user_id (user_id)")
                conn.commit()
                print("  已将UNIQUE索引改为普通索引")
            else:
                print("  idx_user_id已是普通索引，无需修改")
        else:
            print("  未找到idx_user_id索引，添加普通索引...")
            cursor.execute("ALTER TABLE tb_assessment ADD INDEX idx_user_id (user_id)")
            conn.commit()

        cursor.execute("SHOW INDEX FROM tb_assessment WHERE Key_name = 'idx_evaluated_at'")
        if not cursor.fetchall():
            print("  添加idx_evaluated_at索引...")
            cursor.execute("ALTER TABLE tb_assessment ADD INDEX idx_evaluated_at (evaluated_at)")
            conn.commit()
        else:
            print("  idx_evaluated_at索引已存在")

        cursor.execute("SHOW COLUMNS FROM tb_assessment LIKE 'evaluated_at'")
        col_info = cursor.fetchone()
        if col_info and 'ON UPDATE CURRENT_TIMESTAMP' in str(col_info):
            print("  修改evaluated_at字段，移除ON UPDATE属性...")
            cursor.execute(
                "ALTER TABLE tb_assessment MODIFY COLUMN evaluated_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '评估时间'"
            )
            conn.commit()
        else:
            print("  evaluated_at字段属性正确")

        print("迁移完成! tb_assessment表现在支持历史评估记录")

    except Exception as e:
        print(f"迁移失败: {e}")
        conn.rollback()
    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    migrate()
