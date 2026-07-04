"""
检查数据库中的聊天记录
"""
import pymysql

MYSQL_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '081204',
    'database': 'interactive_teaching_agent'
}

def check():
    conn = pymysql.connect(
        host=MYSQL_CONFIG['host'],
        port=MYSQL_CONFIG['port'],
        user=MYSQL_CONFIG['user'],
        password=MYSQL_CONFIG['password'],
        database=MYSQL_CONFIG['database'],
        charset='utf8mb4'
    )
    
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    
    try:
        cursor.execute("SELECT * FROM tb_chat_message ORDER BY id DESC LIMIT 10")
        messages = cursor.fetchall()
        print(f"最近10条消息记录:")
        for msg in messages:
            print(f"ID: {msg['id']}, Role: {msg['role']}, Content: {msg['content'][:50] if msg['content'] else 'None'}...")
            print(f"  file_id: {msg.get('file_id')}, file_name: {msg.get('file_name')}, file_type: {msg.get('file_type')}, file_size: {msg.get('file_size')}")
            print()
    except Exception as e:
        print(f"❌ 查询失败: {e}")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    check()
