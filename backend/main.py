"""
后端主入口 - FastAPI应用启动
"""
import os
import sys
import asyncio
import logging
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from backend.core.rate_limiter import limiter
import uvicorn

from backend.config.settings import (
    LOG_DIR, UPLOAD_DIR, OUTPUT_DIR, KNOWLEDGE_BASE_DIR, 
    ERROR_CODES
)
from backend.db.mysql import init_database, MySQLManager
from backend.db.redis_cache import REDIS_AVAILABLE
from backend.db.faiss_db import init_faiss, load_knowledge_base, get_collection_count
from backend.core.model import model_manager
from backend.api import chat_router, knowledge_router, settings_router
from backend.api.profile import router as profile_router
from backend.api.agents import router as agents_router
from backend.api.push import router as push_router
from backend.api.tutor import router as tutor_router
from backend.api.assessment import router as assessment_router
from backend.api.auth import router as auth_router, _verify_token
from backend.api.dashboard import router as dashboard_router

os.makedirs(LOG_DIR, exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(KNOWLEDGE_BASE_DIR, exist_ok=True)

log_file = os.path.join(LOG_DIR, "app.log")
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="惠学习 - 基于大模型的个性化资源生成与学习多智能体系统",
    description="多智能体协同的个性化学习平台，支持学生画像构建、资源生成、学习路径规划、智能辅导",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 限流器配置（limiter实例从独立模块导入，避免循环依赖）
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.environ.get("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173,http://127.0.0.1:3000").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 认证白名单路径（不需要token）
AUTH_WHITELIST = [
    "/api/v1/auth/login",
    "/api/v1/auth/register",
    "/api/v1/chat/model/status",
    "/docs",
    "/redoc",
    "/openapi.json",
    "/health",
    "/",
]

class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        path = request.url.path
        # 白名单路径直接放行
        if path in AUTH_WHITELIST:
            return await call_next(request)
        # 仅放行login和register，不放行其他auth路径
        if path in ("/api/v1/auth/login", "/api/v1/auth/register"):
            return await call_next(request)
        # 静态文件和docs放行
        if path.startswith("/docs") or path.startswith("/redoc") or path.endswith(".js") or path.endswith(".css"):
            return await call_next(request)
        # 检查Authorization header
        auth_header = request.headers.get("Authorization", "")
        if not auth_header:
            return JSONResponse(status_code=401, content={"detail": "未提供认证信息"})
        token = auth_header.replace("Bearer ", "") if auth_header.startswith("Bearer ") else auth_header
        try:
            _verify_token(token)
        except Exception:
            return JSONResponse(status_code=401, content={"detail": "Token无效或已过期"})
        return await call_next(request)

app.add_middleware(AuthMiddleware)
app.add_middleware(SlowAPIMiddleware)

API_V1_PREFIX = "/api/v1"

app.include_router(chat_router, prefix=API_V1_PREFIX)
app.include_router(knowledge_router, prefix=API_V1_PREFIX)
app.include_router(settings_router, prefix=API_V1_PREFIX)
app.include_router(profile_router, prefix=API_V1_PREFIX)
app.include_router(agents_router, prefix=API_V1_PREFIX)
app.include_router(push_router, prefix=API_V1_PREFIX)
app.include_router(tutor_router, prefix=API_V1_PREFIX)
app.include_router(assessment_router, prefix=API_V1_PREFIX)
app.include_router(auth_router, prefix=API_V1_PREFIX)
app.include_router(dashboard_router, prefix=API_V1_PREFIX)

def migrate_vectorized_fields():
    """迁移：添加向量化相关字段"""
    try:
        db = MySQLManager()
        check = db.fetch_one("SHOW COLUMNS FROM tb_file_info LIKE 'is_vectorized'")
        if not check:
            db.execute("ALTER TABLE tb_file_info ADD COLUMN is_vectorized TINYINT(1) DEFAULT 0 COMMENT '是否已向量化'")
            logger.info("添加 is_vectorized 字段成功")
        else:
            logger.info("字段 is_vectorized 已存在")
        
        check = db.fetch_one("SHOW COLUMNS FROM tb_file_info LIKE 'vectorize_time'")
        if not check:
            db.execute("ALTER TABLE tb_file_info ADD COLUMN vectorize_time DATETIME DEFAULT NULL COMMENT '向量化时间'")
            logger.info("添加 vectorize_time 字段成功")
        else:
            logger.info("字段 vectorize_time 已存在")
        
        logger.info("向量化字段迁移完成")
        return True
    except Exception as e:
        logger.error(f"向量化字段迁移失败: {e}")
        return False

def migrate_default_user():
    try:
        from backend.db.mysql import get_user_by_username, create_user
        import hashlib
        existing = get_user_by_username("default_user")
        if existing:
            logger.info("默认用户已存在，无需创建")
            return True
        user_id = "default_user_id"
        password_hash = hashlib.sha256("default123".encode("utf-8")).hexdigest()
        create_user(user_id, "default_user", password_hash, "默认用户")
        logger.info("默认用户创建成功 (username=default_user)")
        return True
    except Exception as e:
        logger.error(f"创建默认用户失败: {e}")
        return False

def migrate_assessment_tables():
    """迁移：确保评估和学习记录表有user_id列"""
    try:
        db = MySQLManager()
        
        for table_name in ['tb_assessment', 'tb_learning_record']:
            check_sql = """
                SELECT COUNT(*) as cnt 
                FROM information_schema.COLUMNS 
                WHERE TABLE_SCHEMA = DATABASE() 
                AND TABLE_NAME = %s 
                AND COLUMN_NAME = 'user_id'
            """
            result = db.fetch_one(check_sql.replace('%s', f"'{table_name}'"))
            
            if result and result.get('cnt', 0) > 0:
                logger.info(f"{table_name} 已有 user_id 字段")
                continue
            
            add_sql = f"""
                ALTER TABLE {table_name} 
                ADD COLUMN user_id VARCHAR(100) NOT NULL DEFAULT 'default_user' COMMENT '用户ID'
            """
            try:
                db.execute(add_sql)
                logger.info(f"{table_name} 添加 user_id 字段成功")
            except Exception as e:
                if "Duplicate column name" not in str(e):
                    logger.error(f"{table_name} 添加 user_id 字段失败: {e}")
                else:
                    logger.info(f"{table_name} user_id 字段已存在")
        
        for table_name in ['tb_assessment', 'tb_learning_record']:
            try:
                db.execute(f"ALTER TABLE {table_name} ADD INDEX idx_user_id (user_id)")
                logger.info(f"{table_name} 添加 idx_user_id 索引成功")
            except Exception as e:
                if "Duplicate" not in str(e):
                    logger.error(f"{table_name} 添加索引失败: {e}")
        
        return True
    except Exception as e:
        logger.error(f"评估表迁移失败: {e}")
        return False

@app.on_event("startup")
async def startup_event():
    logger.info("=" * 60)
    logger.info("多模态AI互动式教学智能体 启动中...")
    logger.info(f"启动时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 60)
    
    logger.info("\n[环境检测]")
    
    mysql_ok = init_database()
    logger.info(f"MySQL数据库: {'✓ 连接成功' if mysql_ok else '✗ 连接失败'}")
    
    if mysql_ok:
        logger.info("正在检查数据库迁移...")
        migrate_vectorized_fields()
        migrate_default_user()
        migrate_assessment_tables()
    
    logger.info(f"Redis缓存: {'✓ 可用' if REDIS_AVAILABLE else '✗ 不可用(使用本地缓存)'}")
    
    logger.info("FAISS向量库: 后台初始化中...")
    asyncio.create_task(init_faiss_async())
    
    model_status = model_manager.get_status()
    logger.info(f"千问API: {'✓ 可用' if model_status['qwen_available'] else '✗ 不可用'}")
    logger.info(f"Ollama: {'✓ 可用' if model_status['ollama_available'] else '✗ 不可用'}")
    
    if not model_status['ollama_available']:
        logger.warning(f"Ollama启动命令: {model_status['ollama_start_command']}")
    
    logger.info("\n[目录配置]")
    logger.info(f"知识库目录: {KNOWLEDGE_BASE_DIR}")
    logger.info(f"向量库目录: {os.path.join(os.path.dirname(KNOWLEDGE_BASE_DIR), 'faiss_data')}")
    logger.info(f"上传目录: {UPLOAD_DIR}")
    logger.info(f"输出目录: {OUTPUT_DIR}")
    logger.info(f"日志目录: {LOG_DIR}")
    
    logger.info("\n" + "=" * 60)
    logger.info("服务启动完成！访问 http://localhost:8000 查看API文档")
    logger.info("=" * 60 + "\n")
    
    # FAISS已在上方异步初始化

async def init_faiss_async():
    """在独立线程中初始化FAISS，避免阻塞事件循环"""
    loop = asyncio.get_event_loop()
    try:
        ok = await loop.run_in_executor(None, init_faiss)
        if ok:
            count = get_collection_count()
            if count == 0:
                logger.info("向量库为空，可通过知识库管理页面或API手动加载")
            else:
                logger.info(f"向量库已有 {count} 个文本块")
        else:
            logger.warning("向量库初始化失败，RAG功能暂不可用")
    except Exception as e:
        logger.error(f"向量库初始化异常: {e}")

@app.get("/")
async def root():
    return {
        "name": "多模态AI互动式教学智能体",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    checks = {}

    # MySQL检查
    try:
        db = MySQLManager()
        db.fetch_one("SELECT 1")
        checks["mysql"] = True
    except Exception:
        checks["mysql"] = False

    # Redis检查
    checks["redis"] = REDIS_AVAILABLE

    # FAISS检查
    try:
        from backend.db.faiss_db import is_faiss_ready
        checks["faiss"] = is_faiss_ready()
    except Exception:
        checks["faiss"] = False

    # 整体状态
    all_healthy = all(checks.values())

    return {
        "status": "healthy" if all_healthy else "degraded",
        "version": "2.0.0",
        "checks": checks,
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
