"""
数据库迁移脚本 - 添加文件向量化状态字段
"""
import pymysql

MYSQL_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '081204',
    'database': 'interactive_teaching_agent'
}

def migrate():
    conn = pymysql.connect(
        host=MYSQL_CONFIG['host'],
        port=MYSQL_CONFIG['port'],
        user=MYSQL_CONFIG['user'],
        password=MYSQL_CONFIG['password'],
        database=MYSQL_CONFIG['database'],
        charset='utf8mb4'
    )
    
    cursor = conn.cursor()
    
    try:
        cursor.execute("DESCRIBE tb_file_info")
        columns = [row[0] for row in cursor.fetchall()]
        print(f"当前表字段: {columns}")
        
        if 'is_vectorized' not in columns:
            cursor.execute("""
                ALTER TABLE tb_file_info 
                ADD COLUMN is_vectorized TINYINT(1) DEFAULT 0 COMMENT '是否已向量化',
                ADD COLUMN vectorize_time DATETIME COMMENT '向量化时间'
            """)
            conn.commit()
            print("✅ 已添加 is_vectorized 和 vectorize_time 字段")
        else:
            print("⚠️ 字段已存在，跳过迁移")
            
        cursor.execute("DESCRIBE tb_file_info")
        columns = [row[0] for row in cursor.fetchall()]
        print(f"迁移后表字段: {columns}")
        
    except Exception as e:
        print(f"❌ 迁移失败: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    migrate()
