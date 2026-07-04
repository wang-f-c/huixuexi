"""
配置模块 - 全局配置管理
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

APP_BASE_URL = os.environ.get("APP_BASE_URL", "http://localhost:8000")

MYSQL_CONFIG = {
    "host": os.environ.get("MYSQL_HOST", "localhost"),
    "port": int(os.environ.get("MYSQL_PORT", "3306")),
    "user": os.environ.get("MYSQL_USER", "root"),
    "password": os.environ.get("MYSQL_PASSWORD", "12345678"),
    "database": os.environ.get("MYSQL_DATABASE", "interactive_teaching_agent"),
    "charset": "utf8mb4"
}

REDIS_CONFIG = {
    "host": os.environ.get("REDIS_HOST", "localhost"),
    "port": int(os.environ.get("REDIS_PORT", "6379")),
    "db": int(os.environ.get("REDIS_DB", "0"))
}

CHROMA_PERSIST_DIR = str(BASE_DIR / "knowledge_base" / "chroma_data")
KNOWLEDGE_BASE_DIR = str(BASE_DIR / "knowledge_base" / "raw_text")
UPLOAD_DIR = str(BASE_DIR / "upload")
OUTPUT_DIR = str(BASE_DIR / "output")
LOG_DIR = str(BASE_DIR / "logs")

QWEN_API_KEY = os.environ.get("QWEN_API_KEY", "")
QWEN_API_URL = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
QWEN_BASE_URL = os.environ.get("QWEN_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")
QWEN_MODEL_NAME = os.environ.get("QWEN_MODEL_NAME", "qwen-turbo")

DOUBAO_API_KEY = os.environ.get("DOUBAO_API_KEY", "")
DOUBAO_BASE_URL = os.environ.get("DOUBAO_BASE_URL", "https://ark.cn-beijing.volces.com/api/v3")
DOUBAO_MODEL_NAME = os.environ.get("DOUBAO_MODEL_NAME", "doubao-pro-4k")

DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
DEEPSEEK_MODEL_NAME = os.environ.get("DEEPSEEK_MODEL_NAME", "deepseek-chat")

SPARK_API_KEY = os.environ.get("SPARK_API_KEY", "")
SPARK_API_SECRET = os.environ.get("SPARK_API_SECRET", "")
SPARK_APP_ID = os.environ.get("SPARK_APP_ID", "")
SPARK_BASE_URL = os.environ.get("SPARK_BASE_URL", "https://spark-api-open.xf-yun.com/v1")
SPARK_MODEL_NAME = os.environ.get("SPARK_MODEL_NAME", "generalv3.5")

OLLAMA_CONFIG = {
    "base_url": "http://localhost:11434",
    "model": "qwen3:4b"
}

GEMINI_API_KEY = os.environ.get("AIHUBMIX_API_KEY", "")
GEMINI_BASE_URL = "https://aihubmix.com/v1"
GEMINI_IMAGE_MODEL = "doubao-seedream-5.0-lite"
GEMINI_IMAGE_API = "https://aihubmix.com/v1/models/doubao/doubao-seedream-5-0-260128/predictions"

PPT_TEMPLATE_DIR = str(BASE_DIR / "ppt")
PPT_BACKGROUND_DIR = str(BASE_DIR / "output" / "backgrounds")

RAG_CONFIG = {
    "chunk_size": 500,
    "chunk_overlap": 50,
    "top_k": 5
}

ERROR_CODES = {
    1000: "成功",
    2000: "模型调用失败",
    2001: "千问API调用失败",
    2002: "Ollama服务未启动",
    3000: "文件解析失败",
    3001: "文件大小超限",
    3002: "文件格式不支持",
    4000: "数据库操作失败",
    5000: "课件生成超时"
}

MAX_UPLOAD_SIZE = 100 * 1024 * 1024
COURSEWARE_TIMEOUT = 30
