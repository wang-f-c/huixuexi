import pymysql
import sys

try:
    conn = pymysql.connect(
        host='localhost',
        port=3306,
        user='root',
        password='081204',
        database='interactive_teaching_agent',
        charset='utf8mb4'
    )
    cursor = conn.cursor()
    
    sql = "ALTER TABLE tb_courseware_record ADD COLUMN animation_file VARCHAR(500) AFTER animation_html"
    cursor.execute(sql)
    conn.commit()
    print("Column added successfully!")
    cursor.close()
    conn.close()
except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)
