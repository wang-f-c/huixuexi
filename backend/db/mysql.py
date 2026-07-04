"""
MySQL数据库管理模块 - 连接池版，自动建表与CRUD操作
"""
import pymysql
from pymysql.cursors import DictCursor
from typing import Optional, List, Dict, Any
from contextlib import contextmanager
import logging
from backend.config.settings import MYSQL_CONFIG

logger = logging.getLogger(__name__)

CREATE_TABLES_SQL = {
    "tb_file_info": """
        CREATE TABLE IF NOT EXISTS tb_file_info (
            id INT AUTO_INCREMENT PRIMARY KEY,
            file_name VARCHAR(255) NOT NULL COMMENT '文件名',
            file_path VARCHAR(500) NOT NULL COMMENT '文件路径',
            file_type VARCHAR(50) NOT NULL COMMENT '文件类型',
            file_size BIGINT DEFAULT 0 COMMENT '文件大小(字节)',
            category VARCHAR(100) COMMENT '知识分类',
            is_vectorized TINYINT DEFAULT 0 COMMENT '是否已向量化:0否,1是',
            vectorize_time DATETIME DEFAULT NULL COMMENT '向量化时间',
            upload_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '上传时间',
            status TINYINT DEFAULT 1 COMMENT '状态:1正常,0删除',
            INDEX idx_category (category),
            INDEX idx_upload_time (upload_time)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='文件信息表'
    """,
    "tb_courseware_record": """
        CREATE TABLE IF NOT EXISTS tb_courseware_record (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(255) NOT NULL COMMENT '课件标题',
            topic TEXT COMMENT '主题/内容描述',
            ppt_template_id VARCHAR(100) COMMENT 'PPT模板ID',
            ppt_background_image_path VARCHAR(500) COMMENT 'PPT背景图片路径',
            ppt_file_name VARCHAR(255) COMMENT 'PPT文件名',
            ppt_file_path VARCHAR(500) COMMENT 'PPT文件路径',
            word_file_name VARCHAR(255) COMMENT 'Word文件名',
            word_file_path VARCHAR(500) COMMENT 'Word文件路径',
            content_summary TEXT COMMENT '内容摘要',
            teaching_objectives TEXT COMMENT '教学目标',
            teaching_process TEXT COMMENT '教学过程',
            teaching_methods TEXT COMMENT '教学方法',
            classroom_activities TEXT COMMENT '课堂活动设计',
            homework TEXT COMMENT '课后作业',
            animation_html TEXT COMMENT 'HTML5动画内容',
            animation_file VARCHAR(500) COMMENT '动画文件路径',
            model_used VARCHAR(50) COMMENT '使用的模型',
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            status TINYINT DEFAULT 1 COMMENT '状态:1正常,0删除',
            INDEX idx_create_time (create_time)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='课件生成记录表'
    """,
    "tb_model_config": """
        CREATE TABLE IF NOT EXISTS tb_model_config (
            id INT AUTO_INCREMENT PRIMARY KEY,
            config_key VARCHAR(100) NOT NULL UNIQUE COMMENT '配置键',
            config_value TEXT COMMENT '配置值',
            description VARCHAR(255) COMMENT '配置描述',
            update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='模型配置表'
    """,
    "tb_chat_session": """
        CREATE TABLE IF NOT EXISTS tb_chat_session (
            id INT AUTO_INCREMENT PRIMARY KEY,
            session_id VARCHAR(100) NOT NULL UNIQUE COMMENT '会话ID',
            title VARCHAR(255) COMMENT '会话标题',
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
            status TINYINT DEFAULT 1 COMMENT '状态:1正常,0删除',
            INDEX idx_create_time (create_time),
            INDEX idx_status (status)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='对话会话表'
    """,
    "tb_chat_message": """
        CREATE TABLE IF NOT EXISTS tb_chat_message (
            id INT AUTO_INCREMENT PRIMARY KEY,
            session_id VARCHAR(100) NOT NULL COMMENT '会话ID',
            role VARCHAR(20) NOT NULL COMMENT '角色:user/assistant',
            content TEXT NOT NULL COMMENT '消息内容',
            model VARCHAR(50) COMMENT '使用的模型',
            file_id VARCHAR(100) COMMENT '文件ID',
            file_name VARCHAR(255) COMMENT '文件名',
            file_type VARCHAR(50) COMMENT '文件类型',
            file_size BIGINT DEFAULT 0 COMMENT '文件大小',
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            INDEX idx_session_id (session_id),
            INDEX idx_create_time (create_time)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='对话消息表'
    """,
    "tb_student_profile": """
        CREATE TABLE IF NOT EXISTS tb_student_profile (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id VARCHAR(100) NOT NULL UNIQUE COMMENT '用户ID',
            profile_data JSON NOT NULL COMMENT '画像数据(JSON)',
            major VARCHAR(100) COMMENT '专业',
            course VARCHAR(100) COMMENT '课程',
            conversation_count INT DEFAULT 0 COMMENT '对话轮数',
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
            INDEX idx_user_id (user_id)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='学生画像表'
    """,
    "tb_generated_resource": """
        CREATE TABLE IF NOT EXISTS tb_generated_resource (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id VARCHAR(100) COMMENT '用户ID',
            resource_type VARCHAR(50) NOT NULL COMMENT '资源类型: document/mindmap/quiz/reading/code',
            title VARCHAR(255) NOT NULL COMMENT '资源标题',
            topic VARCHAR(255) COMMENT '主题',
            content MEDIUMTEXT COMMENT '资源内容',
            file_path VARCHAR(500) COMMENT '文件路径',
            agent_name VARCHAR(50) COMMENT '生成智能体',
            profile_snapshot JSON COMMENT '生成时的画像快照',
            model_used VARCHAR(50) COMMENT '使用的模型',
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            INDEX idx_user_id (user_id),
            INDEX idx_type (resource_type)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='生成资源表'
    """,
    "tb_learning_path": """
        CREATE TABLE IF NOT EXISTS tb_learning_path (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id VARCHAR(100) NOT NULL COMMENT '用户ID',
            path_name VARCHAR(255) COMMENT '路径名称',
            description TEXT COMMENT '路径描述',
            total_nodes INT DEFAULT 0 COMMENT '总节点数',
            completed_nodes INT DEFAULT 0 COMMENT '已完成节点数',
            status VARCHAR(20) DEFAULT 'active' COMMENT '状态: active/completed/paused',
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
            INDEX idx_user_id (user_id)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='学习路径表'
    """,
    "tb_learning_node": """
        CREATE TABLE IF NOT EXISTS tb_learning_node (
            id INT AUTO_INCREMENT PRIMARY KEY,
            path_id INT NOT NULL COMMENT '路径ID',
            node_order INT NOT NULL COMMENT '节点顺序',
            title VARCHAR(255) NOT NULL COMMENT '节点标题',
            knowledge_point VARCHAR(255) COMMENT '知识点',
            stage_name VARCHAR(100) COMMENT '阶段名称',
            resource_ids JSON COMMENT '关联资源ID列表',
            prerequisite_nodes JSON COMMENT '前置节点ID列表',
            estimated_minutes INT DEFAULT 30 COMMENT '预计学习时长(分钟)',
            status VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending/in_progress/completed',
            mastery_level FLOAT DEFAULT 0 COMMENT '掌握程度 0-1',
            start_time DATETIME COMMENT '开始时间',
            complete_time DATETIME COMMENT '完成时间',
            INDEX idx_path_id (path_id)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='学习节点表'
    """,
    "tb_learning_record": """
        CREATE TABLE IF NOT EXISTS tb_learning_record (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id VARCHAR(100) NOT NULL COMMENT '用户ID',
            node_id INT COMMENT '学习节点ID',
            activity_type VARCHAR(50) COMMENT '活动类型: study/quiz/practice/qa',
            duration_seconds INT DEFAULT 0 COMMENT '学习时长(秒)',
            score FLOAT COMMENT '得分',
            detail JSON COMMENT '详细数据',
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            INDEX idx_user_id (user_id)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='学习记录表'
    """,
    "tb_resource_push": """
        CREATE TABLE IF NOT EXISTS tb_resource_push (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id VARCHAR(100) NOT NULL COMMENT '用户ID',
            resource_id INT NOT NULL COMMENT '资源ID',
            push_reason VARCHAR(500) COMMENT '推送原因',
            node_id INT COMMENT '关联学习节点ID',
            is_read TINYINT DEFAULT 0 COMMENT '是否已读: 0未读, 1已读',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '推送时间',
            read_at DATETIME COMMENT '阅读时间',
            INDEX idx_user_id (user_id),
            INDEX idx_is_read (is_read)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='资源推送表'
    """,
    "tb_assessment": """
        CREATE TABLE IF NOT EXISTS tb_assessment (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id VARCHAR(100) NOT NULL COMMENT '用户ID',
            overall_score INT COMMENT '综合评分(0-100)',
            dimensions JSON COMMENT '各维度评分',
            weak_points JSON COMMENT '薄弱知识点',
            suggestions JSON COMMENT '改进建议',
            detail JSON COMMENT '详细统计',
            evaluated_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '评估时间',
            INDEX idx_user_id (user_id),
            INDEX idx_evaluated_at (evaluated_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='学习评估表'
    """,
    "tb_user": """
        CREATE TABLE IF NOT EXISTS tb_user (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id VARCHAR(100) NOT NULL UNIQUE COMMENT '用户ID',
            username VARCHAR(50) NOT NULL UNIQUE COMMENT '用户名',
            password_hash VARCHAR(255) NOT NULL COMMENT '密码哈希',
            nickname VARCHAR(100) COMMENT '昵称',
            avatar VARCHAR(500) COMMENT '头像URL',
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '注册时间',
            update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
            last_login_time DATETIME COMMENT '最后登录时间',
            status TINYINT DEFAULT 1 COMMENT '状态:1正常,0禁用',
            INDEX idx_username (username),
            INDEX idx_user_id (user_id)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表'
    """,
    "tb_resource_favorite": """
        CREATE TABLE IF NOT EXISTS tb_resource_favorite (
            id INT AUTO_INCREMENT PRIMARY KEY,
            user_id VARCHAR(100) NOT NULL COMMENT '用户ID',
            resource_id INT NOT NULL COMMENT '资源ID',
            create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '收藏时间',
            UNIQUE KEY uk_user_resource (user_id, resource_id),
            INDEX idx_user_id (user_id)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='资源收藏表'
    """
}

_pool = None


def _get_pool():
    global _pool
    if _pool is not None:
        return _pool
    try:
        from dbutils.pooled_db import PooledDB
        _pool = PooledDB(
            creator=pymysql,
            maxconnections=10,
            mincached=2,
            maxcached=8,
            maxshared=5,
            blocking=True,
            maxusage=None,
            setsession=[],
            ping=1,
            host=MYSQL_CONFIG["host"],
            port=MYSQL_CONFIG["port"],
            user=MYSQL_CONFIG["user"],
            password=MYSQL_CONFIG["password"],
            database=MYSQL_CONFIG["database"],
            charset=MYSQL_CONFIG["charset"],
            cursorclass=DictCursor
        )
        logger.info("MySQL连接池初始化成功(max=10, min_cached=2)")
    except ImportError:
        logger.warning("DBUtils未安装，降级为单例连接模式")
        _pool = "singleton"
    except Exception as e:
        logger.error(f"MySQL连接池初始化失败: {e}，降级为单例连接模式")
        _pool = "singleton"
    return _pool


class MySQLManager:
    _instance: Optional['MySQLManager'] = None
    _singleton_conn = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def _get_conn(self) -> pymysql.Connection:
        pool = _get_pool()
        if pool == "singleton":
            if self._singleton_conn is None or not self._singleton_conn.open:
                try:
                    self._singleton_conn = pymysql.connect(
                        host=MYSQL_CONFIG["host"],
                        port=MYSQL_CONFIG["port"],
                        user=MYSQL_CONFIG["user"],
                        password=MYSQL_CONFIG["password"],
                        database=MYSQL_CONFIG["database"],
                        charset=MYSQL_CONFIG["charset"],
                        cursorclass=DictCursor
                    )
                    logger.info("MySQL单例连接成功(降级模式)")
                except Exception as e:
                    logger.error(f"MySQL连接失败: {e}")
                    raise
            return self._singleton_conn
        return pool.connection()

    def _return_conn(self, conn):
        if _get_pool() == "singleton":
            return
        try:
            conn.close()
        except Exception:
            pass

    @contextmanager
    def connection(self):
        conn = self._get_conn()
        try:
            yield conn
        finally:
            self._return_conn(conn)

    def get_connection(self) -> pymysql.Connection:
        return self._get_conn()

    def close(self):
        if self._singleton_conn and self._singleton_conn.open:
            self._singleton_conn.close()

    def execute(self, sql: str, params: tuple = None) -> int:
        with self.connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, params)
                conn.commit()
                return cursor.rowcount

    def fetch_one(self, sql: str, params: tuple = None) -> Optional[Dict]:
        with self.connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, params)
                return cursor.fetchone()

    def fetch_all(self, sql: str, params: tuple = None) -> List[Dict]:
        with self.connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql, params)
                return cursor.fetchall()

    def execute_many(self, sql_list: list) -> int:
        total = 0
        with self.connection() as conn:
            with conn.cursor() as cursor:
                for sql, params in sql_list:
                    cursor.execute(sql, params)
                    total += cursor.rowcount
                conn.commit()
        return total


def init_database() -> bool:
    try:
        conn = pymysql.connect(
            host=MYSQL_CONFIG["host"],
            port=MYSQL_CONFIG["port"],
            user=MYSQL_CONFIG["user"],
            password=MYSQL_CONFIG["password"],
            charset=MYSQL_CONFIG["charset"]
        )
        with conn.cursor() as cursor:
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {MYSQL_CONFIG['database']} DEFAULT CHARSET utf8mb4")
            logger.info(f"数据库 {MYSQL_CONFIG['database']} 已就绪")
        conn.close()

        db_manager = MySQLManager()
        with db_manager.connection() as conn:
            with conn.cursor() as cursor:
                for table_name, create_sql in CREATE_TABLES_SQL.items():
                    cursor.execute(create_sql)
                    logger.info(f"表 {table_name} 检查/创建完成")
            conn.commit()

            try:
                with conn.cursor() as cursor:
                    cursor.execute("ALTER TABLE tb_courseware_record ADD COLUMN animation_file VARCHAR(500) AFTER animation_html")
                conn.commit()
                logger.info("字段 animation_file 添加成功")
            except Exception as e:
                if "1060" in str(e):
                    logger.info("字段 animation_file 已存在")
                else:
                    logger.warning(f"添加字段 animation_file 时出错: {e}")

            try:
                with conn.cursor() as cursor:
                    cursor.execute("ALTER TABLE tb_learning_node ADD COLUMN stage_name VARCHAR(100) COMMENT '阶段名称' AFTER knowledge_point")
                conn.commit()
                logger.info("字段 stage_name 添加成功")
            except Exception as e:
                if "1060" in str(e):
                    logger.info("字段 stage_name 已存在")
                else:
                    logger.warning(f"添加字段 stage_name 时出错: {e}")

        logger.info("数据库表初始化完成")
        return True
    except Exception as e:
        logger.error(f"数据库初始化失败: {e}")
        return False

def insert_file_info(file_name: str, file_path: str, file_type: str,
                     file_size: int, category: str = None) -> int:
    db = MySQLManager()
    sql = """
        INSERT INTO tb_file_info (file_name, file_path, file_type, file_size, category, is_vectorized)
        VALUES (%s, %s, %s, %s, %s, 0)
    """
    with db.connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(sql, (file_name, file_path, file_type, file_size, category))
            conn.commit()
            cursor.execute("SELECT LAST_INSERT_ID() as id")
            result = cursor.fetchone()
            return result["id"] if result else 0

def get_file_list(category: str = None, limit: int = 100) -> List[Dict]:
    db = MySQLManager()
    if category:
        sql = "SELECT * FROM tb_file_info WHERE category = %s AND status = 1 ORDER BY upload_time DESC LIMIT %s"
        return db.fetch_all(sql, (category, limit))
    else:
        sql = "SELECT * FROM tb_file_info WHERE status = 1 ORDER BY upload_time DESC LIMIT %s"
        return db.fetch_all(sql, (limit,))

def get_unvectorized_files() -> List[Dict]:
    db = MySQLManager()
    sql = "SELECT * FROM tb_file_info WHERE is_vectorized = 0 AND status = 1"
    return db.fetch_all(sql)

def get_vectorized_count() -> int:
    db = MySQLManager()
    sql = "SELECT COUNT(*) as count FROM tb_file_info WHERE is_vectorized = 1 AND status = 1"
    result = db.fetch_one(sql)
    return result["count"] if result else 0

def mark_file_vectorized(file_name: str) -> bool:
    db = MySQLManager()
    sql = """
        UPDATE tb_file_info
        SET is_vectorized = 1, vectorize_time = NOW()
        WHERE file_name = %s
    """
    return db.execute(sql, (file_name,)) > 0

def mark_file_modified(file_name: str) -> bool:
    db = MySQLManager()
    sql = """
        UPDATE tb_file_info
        SET is_vectorized = 0
        WHERE file_name = %s
    """
    return db.execute(sql, (file_name,)) > 0

def get_file_by_name(file_name: str) -> Optional[Dict]:
    db = MySQLManager()
    sql = "SELECT * FROM tb_file_info WHERE file_name = %s"
    return db.fetch_one(sql, (file_name,))

def insert_courseware_record(title: str, topic: str = None,
                             ppt_template_id: str = None, ppt_background_image_path: str = None,
                             ppt_file_name: str = None, ppt_file_path: str = None,
                             word_file_name: str = None, word_file_path: str = None,
                             content_summary: str = None, teaching_objectives: str = None,
                             teaching_process: str = None, teaching_methods: str = None,
                             classroom_activities: str = None, homework: str = None,
                             animation_html: str = None, animation_file: str = None,
                             model_used: str = None) -> int:
    db = MySQLManager()
    sql = """
        INSERT INTO tb_courseware_record
        (title, topic, ppt_template_id, ppt_background_image_path, ppt_file_name, ppt_file_path, word_file_name, word_file_path,
         content_summary, teaching_objectives, teaching_process, teaching_methods,
         classroom_activities, homework, animation_html, animation_file, model_used)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    db.execute(sql, (title, topic, ppt_template_id, ppt_background_image_path, ppt_file_name, ppt_file_path, word_file_name, word_file_path,
                     content_summary, teaching_objectives, teaching_process, teaching_methods,
                     classroom_activities, homework, animation_html, animation_file, model_used))
    with db.connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT LAST_INSERT_ID() as id")
            result = cursor.fetchone()
            return result["id"] if result else 0

def get_courseware_list(limit: int = 50) -> List[Dict]:
    db = MySQLManager()
    sql = """SELECT id, title, topic, ppt_file_name, ppt_file_path, word_file_name, word_file_path,
             animation_file, content_summary, model_used, create_time, status
             FROM tb_courseware_record WHERE status = 1 ORDER BY create_time DESC LIMIT %s"""
    return db.fetch_all(sql, (limit,))

def get_courseware_by_id(record_id: int) -> Optional[Dict]:
    db = MySQLManager()
    sql = "SELECT * FROM tb_courseware_record WHERE id = %s AND status = 1"
    return db.fetch_one(sql, (record_id,))

def get_model_config(config_key: str) -> Optional[str]:
    db = MySQLManager()
    sql = "SELECT config_value FROM tb_model_config WHERE config_key = %s"
    result = db.fetch_one(sql, (config_key,))
    return result["config_value"] if result else None

def set_model_config(config_key: str, config_value: str, description: str = None) -> bool:
    db = MySQLManager()
    sql = """
        INSERT INTO tb_model_config (config_key, config_value, description)
        VALUES (%s, %s, %s)
        ON DUPLICATE KEY UPDATE config_value = %s, description = COALESCE(%s, description)
    """
    db.execute(sql, (config_key, config_value, description, config_value, description))
    return True

def create_chat_session(session_id: str, title: str = None) -> bool:
    db = MySQLManager()
    sql = "INSERT INTO tb_chat_session (session_id, title) VALUES (%s, %s)"
    try:
        db.execute(sql, (session_id, title))
        return True
    except Exception:
        return False

def get_chat_sessions(limit: int = 50) -> List[Dict]:
    db = MySQLManager()
    sql = "SELECT * FROM tb_chat_session WHERE status = 1 ORDER BY update_time DESC LIMIT %s"
    return db.fetch_all(sql, (limit,))

def delete_chat_session(session_id: str) -> bool:
    db = MySQLManager()
    with db.connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("UPDATE tb_chat_session SET status = 0 WHERE session_id = %s", (session_id,))
            cursor.execute("DELETE FROM tb_chat_message WHERE session_id = %s", (session_id,))
            conn.commit()
    return True

def update_session_title(session_id: str, title: str) -> bool:
    db = MySQLManager()
    sql = "UPDATE tb_chat_session SET title = %s WHERE session_id = %s"
    db.execute(sql, (title, session_id))
    return True

def save_chat_message(session_id: str, role: str, content: str, model: str = None, file_info: Dict = None) -> int:
    db = MySQLManager()
    file_id = file_info.get('file_id') if file_info else None
    file_name = file_info.get('file_name') if file_info else None
    file_type = file_info.get('file_type') if file_info else None
    file_size = file_info.get('file_size') if file_info else 0

    sql = """INSERT INTO tb_chat_message
              (session_id, role, content, model, file_id, file_name, file_type, file_size)
              VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"""
    db.execute(sql, (session_id, role, content, model, file_id, file_name, file_type, file_size))
    with db.connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT LAST_INSERT_ID() as id")
            result = cursor.fetchone()
            return result["id"] if result else 0

def get_chat_messages(session_id: str) -> List[Dict]:
    db = MySQLManager()
    sql = """SELECT role, content, model, create_time, file_id, file_name, file_type, file_size
             FROM tb_chat_message WHERE session_id = %s ORDER BY create_time ASC"""
    messages = db.fetch_all(sql, (session_id,))
    result = []
    for msg in messages:
        item = {
            "role": msg["role"],
            "content": msg["content"],
            "model": msg["model"],
            "create_time": msg["create_time"]
        }
        if msg.get("file_name"):
            item["fileInfo"] = {
                "file_id": msg.get("file_id"),
                "name": msg.get("file_name"),
                "type": msg.get("file_type"),
                "size": msg.get("file_size")
            }
        result.append(item)
    return result

# ========== 学生画像 CRUD ==========

def get_or_create_profile(user_id: str) -> Dict:
    import json
    db = MySQLManager()
    result = db.fetch_one("SELECT * FROM tb_student_profile WHERE user_id = %s", (user_id,))
    if result:
        result["profile_data"] = json.loads(result["profile_data"]) if isinstance(result["profile_data"], str) else result["profile_data"]
        return result
    empty_profile = json.dumps({
        "knowledge_level": "",
        "cognitive_style": "",
        "error_patterns": [],
        "learning_goals": [],
        "learning_pace": "",
        "interests": []
    }, ensure_ascii=False)
    db.execute(
        "INSERT INTO tb_student_profile (user_id, profile_data) VALUES (%s, %s)",
        (user_id, empty_profile)
    )
    return {"user_id": user_id, "profile_data": json.loads(empty_profile), "conversation_count": 0}

def delete_profile(user_id: str) -> bool:
    db = MySQLManager()
    return db.execute("DELETE FROM tb_student_profile WHERE user_id = %s", (user_id,)) > 0

def update_profile(user_id: str, profile_data: Dict, major: str = None, course: str = None) -> bool:
    import json as _json
    db = MySQLManager()
    profile_json = _json.dumps(profile_data, ensure_ascii=False)
    if major and course:
        sql = """UPDATE tb_student_profile SET profile_data = %s, major = %s, course = %s,
                 conversation_count = conversation_count + 1 WHERE user_id = %s"""
        return db.execute(sql, (profile_json, major, course, user_id)) > 0
    elif major:
        sql = """UPDATE tb_student_profile SET profile_data = %s, major = %s,
                 conversation_count = conversation_count + 1 WHERE user_id = %s"""
        return db.execute(sql, (profile_json, major, user_id)) > 0
    else:
        sql = """UPDATE tb_student_profile SET profile_data = %s,
                 conversation_count = conversation_count + 1 WHERE user_id = %s"""
        return db.execute(sql, (profile_json, user_id)) > 0

# ========== 生成资源 CRUD ==========

def save_generated_resource(user_id: str, resource_type: str, title: str,
                            topic: str, content: str, agent_name: str,
                            profile_snapshot: Dict = None, model_used: str = None) -> int:
    import json
    db = MySQLManager()
    profile_json = json.dumps(profile_snapshot, ensure_ascii=False) if profile_snapshot else None
    sql = """INSERT INTO tb_generated_resource
             (user_id, resource_type, title, topic, content, agent_name, profile_snapshot, model_used)
             VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"""
    with db.connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(sql, (user_id, resource_type, title, topic, content, agent_name, profile_json, model_used))
            conn.commit()
            cursor.execute("SELECT LAST_INSERT_ID() as id")
            result = cursor.fetchone()
            return result["id"] if result else 0

def get_generated_resources(user_id: str = None, resource_type: str = None, limit: int = 50, offset: int = 0) -> Dict:
    db = MySQLManager()
    conditions = []
    params = []
    if user_id:
        conditions.append("user_id = %s")
        params.append(user_id)
    if resource_type:
        conditions.append("resource_type = %s")
        params.append(resource_type)
    where = " AND ".join(conditions) if conditions else "1=1"
    count_sql = f"SELECT COUNT(*) as total FROM tb_generated_resource WHERE {where}"
    count_result = db.fetch_one(count_sql, tuple(params))
    total = count_result["total"] if count_result else 0
    sql = f"""SELECT id, user_id, resource_type, title, topic, agent_name, model_used, create_time,
              SUBSTRING(content, 1, 80) as content_summary
              FROM tb_generated_resource WHERE {where} ORDER BY create_time DESC LIMIT %s OFFSET %s"""
    params.append(limit)
    params.append(offset)
    resources = db.fetch_all(sql, tuple(params))
    return {"resources": resources, "total": total}

def get_resource_by_id(resource_id: int) -> Optional[Dict]:
    db = MySQLManager()
    return db.fetch_one("SELECT * FROM tb_generated_resource WHERE id = %s", (resource_id,))

def delete_resource(resource_id: int) -> bool:
    db = MySQLManager()
    result = db.execute("DELETE FROM tb_generated_resource WHERE id = %s", (resource_id,))
    return result > 0

# ========== 学习路径 CRUD ==========

def create_learning_path(user_id: str, path_name: str, description: str = None, nodes: List[Dict] = None) -> Dict:
    import json
    db = MySQLManager()
    sql = """INSERT INTO tb_learning_path (user_id, path_name, description, total_nodes)
             VALUES (%s, %s, %s, %s)"""
    total = len(nodes) if nodes else 0
    with db.connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(sql, (user_id, path_name, description, total))
            conn.commit()
            cursor.execute("SELECT LAST_INSERT_ID() as id")
            result = cursor.fetchone()
            path_id = result["id"] if result else 0

    if nodes:
        sql_items = []
        for i, node in enumerate(nodes):
            sql_items.append((
                """INSERT INTO tb_learning_node
                          (path_id, node_order, title, knowledge_point, stage_name, resource_ids, prerequisite_nodes, estimated_minutes)
                          VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                (path_id, i + 1, node.get("title", ""),
                 node.get("knowledge_point", ""),
                 node.get("stage_name", ""),
                 json.dumps(node.get("resource_ids", []), ensure_ascii=False),
                 json.dumps(node.get("prerequisite_nodes", []), ensure_ascii=False),
                 node.get("estimated_minutes", 30))
            ))
        db.execute_many(sql_items)

    return {"path_id": path_id, "total_nodes": total}

def get_learning_paths(user_id: str) -> List[Dict]:
    db = MySQLManager()
    paths = db.fetch_all(
        """SELECT p.*,
                  COUNT(n.id) as total_nodes,
                  SUM(CASE WHEN n.status = 'completed' THEN 1 ELSE 0 END) as completed_nodes
           FROM tb_learning_path p
           LEFT JOIN tb_learning_node n ON p.id = n.path_id
           WHERE p.user_id = %s
           GROUP BY p.id
           ORDER BY p.create_time DESC""",
        (user_id,)
    )
    return paths

def get_learning_nodes(path_id: int) -> List[Dict]:
    db = MySQLManager()
    return db.fetch_all(
        "SELECT * FROM tb_learning_node WHERE path_id = %s ORDER BY node_order ASC",
        (path_id,)
    )

def update_node_status(node_id: int, status: str, mastery_level: float = None) -> bool:
    db = MySQLManager()
    if status == "in_progress":
        sql = "UPDATE tb_learning_node SET status = %s, start_time = NOW() WHERE id = %s"
        return db.execute(sql, (status, node_id)) > 0
    elif status == "completed":
        sql = """UPDATE tb_learning_node SET status = %s, complete_time = NOW(),
                 mastery_level = %s WHERE id = %s"""
        return db.execute(sql, (status, mastery_level or 1.0, node_id)) > 0
    else:
        sql = "UPDATE tb_learning_node SET status = %s WHERE id = %s"
        return db.execute(sql, (status, node_id)) > 0

def delete_learning_path(path_id: int) -> bool:
    db = MySQLManager()
    with db.connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM tb_learning_node WHERE path_id = %s", (path_id,))
            cursor.execute("DELETE FROM tb_learning_path WHERE id = %s", (path_id,))
            conn.commit()
            return cursor.rowcount > 0

# ========== 学习记录 CRUD ==========

def save_learning_record(user_id: str, activity_type: str, duration_seconds: int = 0,
                         score: float = None, detail: Dict = None, node_id: int = None) -> int:
    import json
    db = MySQLManager()
    detail_json = json.dumps(detail, ensure_ascii=False) if detail else None
    sql = """INSERT INTO tb_learning_record
             (user_id, node_id, activity_type, duration_seconds, score, detail)
             VALUES (%s, %s, %s, %s, %s, %s)"""
    db.execute(sql, (user_id, node_id, activity_type, duration_seconds, score, detail_json))
    with db.connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT LAST_INSERT_ID() as id")
            result = cursor.fetchone()
            return result["id"] if result else 0

def get_learning_records(user_id: str, limit: int = 100) -> List[Dict]:
    db = MySQLManager()
    return db.fetch_all(
        "SELECT * FROM tb_learning_record WHERE user_id = %s ORDER BY create_time DESC LIMIT %s",
        (user_id, limit)
    )

def update_node_resource_ids(node_id: int, resource_ids: List[int]) -> bool:
    import json
    db = MySQLManager()
    sql = "UPDATE tb_learning_node SET resource_ids = %s WHERE id = %s"
    return db.execute(sql, (json.dumps(resource_ids, ensure_ascii=False), node_id)) > 0

# ========== 资源推送 CRUD ==========

def create_resource_push(user_id: str, resource_id: int, push_reason: str,
                         node_id: int = None) -> int:
    db = MySQLManager()
    existing = db.fetch_one(
        "SELECT id FROM tb_resource_push WHERE user_id = %s AND resource_id = %s",
        (user_id, resource_id)
    )
    if existing:
        return existing['id']
    sql = """INSERT INTO tb_resource_push (user_id, resource_id, push_reason, node_id)
             VALUES (%s, %s, %s, %s)"""
    db.execute(sql, (user_id, resource_id, push_reason, node_id))
    with db.connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT LAST_INSERT_ID() as id")
            result = cursor.fetchone()
            return result["id"] if result else 0

def get_resource_pushes(user_id: str, is_read: bool = None, limit: int = 20) -> List[Dict]:
    db = MySQLManager()
    conditions = ["p.user_id = %s"]
    params = [user_id]
    if is_read is not None:
        conditions.append("p.is_read = %s")
        params.append(1 if is_read else 0)
    where = " AND ".join(conditions)
    sql = f"""SELECT p.*, r.title, r.resource_type, r.topic, r.agent_name
              FROM tb_resource_push p
              LEFT JOIN tb_generated_resource r ON p.resource_id = r.id
              WHERE {where} ORDER BY p.created_at DESC LIMIT %s"""
    params.append(limit)
    return db.fetch_all(sql, tuple(params))

def mark_push_read(push_id: int) -> bool:
    db = MySQLManager()
    sql = "UPDATE tb_resource_push SET is_read = 1, read_at = NOW() WHERE id = %s"
    return db.execute(sql, (push_id,)) > 0

def get_unread_push_count(user_id: str) -> int:
    db = MySQLManager()
    result = db.fetch_one(
        "SELECT COUNT(*) as count FROM tb_resource_push WHERE user_id = %s AND is_read = 0",
        (user_id,)
    )
    return result["count"] if result else 0

# ========== 用户认证 CRUD ==========

def create_user(user_id: str, username: str, password_hash: str, nickname: str = None) -> bool:
    db = MySQLManager()
    sql = """INSERT INTO tb_user (user_id, username, password_hash, nickname)
             VALUES (%s, %s, %s, %s)"""
    return db.execute(sql, (user_id, username, password_hash, nickname)) > 0

def get_user_by_username(username: str) -> Optional[Dict]:
    db = MySQLManager()
    sql = "SELECT * FROM tb_user WHERE username = %s"
    return db.fetch_one(sql, (username,))

def get_user_by_user_id(user_id: str) -> Optional[Dict]:
    db = MySQLManager()
    sql = "SELECT * FROM tb_user WHERE user_id = %s"
    return db.fetch_one(sql, (user_id,))

def update_user_profile(user_id: str, nickname: str = None, avatar: str = None) -> bool:
    db = MySQLManager()
    sets = []
    params = []
    if nickname is not None:
        sets.append("nickname = %s")
        params.append(nickname)
    if avatar is not None:
        sets.append("avatar = %s")
        params.append(avatar)
    if not sets:
        return False
    params.append(user_id)
    sql = f"UPDATE tb_user SET {', '.join(sets)} WHERE user_id = %s"
    return db.execute(sql, tuple(params)) > 0

def update_last_login(user_id: str) -> bool:
    db = MySQLManager()
    sql = "UPDATE tb_user SET last_login_time = NOW() WHERE user_id = %s"
    return db.execute(sql, (user_id,)) > 0

# ========== 学习路径编辑 ==========

def update_path_status(path_id: int, status: str) -> bool:
    """更新学习路径状态: active/paused/completed"""
    db = MySQLManager()
    if status not in ('active', 'paused', 'completed'):
        return False
    sql = "UPDATE tb_learning_path SET status = %s WHERE id = %s"
    return db.execute(sql, (status, path_id)) > 0

def update_node_info(node_id: int, title: str = None, knowledge_point: str = None,
                     estimated_minutes: int = None, resource_ids: str = None) -> bool:
    """更新学习节点信息"""
    db = MySQLManager()
    sets = []
    params = []
    if title is not None:
        sets.append("title = %s")
        params.append(title)
    if knowledge_point is not None:
        sets.append("knowledge_point = %s")
        params.append(knowledge_point)
    if estimated_minutes is not None:
        sets.append("estimated_minutes = %s")
        params.append(estimated_minutes)
    if resource_ids is not None:
        sets.append("resource_ids = %s")
        params.append(resource_ids)
    if not sets:
        return False
    params.append(node_id)
    sql = f"UPDATE tb_learning_node SET {', '.join(sets)} WHERE id = %s"
    return db.execute(sql, tuple(params)) > 0

# ========== 资源收藏 ==========

def toggle_resource_favorite(user_id: str, resource_id: int) -> Dict:
    """切换资源收藏状态，返回 {favorited: bool}"""
    db = MySQLManager()
    existing = db.fetch_one(
        "SELECT id FROM tb_resource_favorite WHERE user_id = %s AND resource_id = %s",
        (user_id, resource_id)
    )
    if existing:
        db.execute("DELETE FROM tb_resource_favorite WHERE id = %s", (existing["id"],))
        return {"favorited": False}
    else:
        db.execute(
            "INSERT INTO tb_resource_favorite (user_id, resource_id) VALUES (%s, %s)",
            (user_id, resource_id)
        )
        return {"favorited": True}

def is_resource_favorited(user_id: str, resource_id: int) -> bool:
    """检查资源是否已收藏"""
    db = MySQLManager()
    result = db.fetch_one(
        "SELECT id FROM tb_resource_favorite WHERE user_id = %s AND resource_id = %s",
        (user_id, resource_id)
    )
    return result is not None

def get_favorite_resources(user_id: str, limit: int = 50, offset: int = 0) -> Dict:
    """获取用户收藏的资源列表"""
    db = MySQLManager()
    count_result = db.fetch_one(
        "SELECT COUNT(*) as total FROM tb_resource_favorite WHERE user_id = %s",
        (user_id,)
    )
    total = count_result["total"] if count_result else 0
    sql = """SELECT r.id, r.user_id, r.resource_type, r.title, r.topic, r.agent_name,
             r.model_used, r.create_time, SUBSTRING(r.content, 1, 80) as content_summary,
             f.create_time as favorite_time
             FROM tb_resource_favorite f
             LEFT JOIN tb_generated_resource r ON f.resource_id = r.id
             WHERE f.user_id = %s
             ORDER BY f.create_time DESC LIMIT %s OFFSET %s"""
    resources = db.fetch_all(sql, (user_id, limit, offset))
    return {"resources": resources, "total": total}

def get_user_favorite_ids(user_id: str) -> List[int]:
    """获取用户所有收藏的资源ID列表"""
    db = MySQLManager()
    results = db.fetch_all(
        "SELECT resource_id FROM tb_resource_favorite WHERE user_id = %s",
        (user_id,)
    )
    return [r["resource_id"] for r in results]
