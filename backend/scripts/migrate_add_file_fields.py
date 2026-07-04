"""
数据库迁移脚本 - 添加文件元信息字段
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
        cursor.execute("DESCRIBE tb_chat_message")
        columns = [row[0] for row in cursor.fetchall()]
        print(f"当前表字段: {columns}")
        
        if 'file_id' not in columns:
            cursor.execute("""
                ALTER TABLE tb_chat_message 
                ADD COLUMN file_id VARCHAR(100) COMMENT '文件ID',
                ADD COLUMN file_name VARCHAR(255) COMMENT '文件名',
                ADD COLUMN file_type VARCHAR(50) COMMENT '文件类型',
                ADD COLUMN file_size BIGINT DEFAULT 0 COMMENT '文件大小'
            """)
            conn.commit()
            print("✅ 数据库迁移成功：已添加文件元信息字段")
        else:
            print("⚠️ 字段已存在，跳过迁移")
            
        cursor.execute("DESCRIBE tb_chat_message")
        columns = [row[0] for row in cursor.fetchall()]
        print(f"迁移后表字段: {columns}")
        
    except Exception as e:
        print(f"❌ 迁移失败: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    migrate()
