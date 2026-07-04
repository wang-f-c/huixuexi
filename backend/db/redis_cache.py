"""
Redis缓存管理模块 - 支持降级为本地缓存
"""
import json
import logging
import time
from typing import Optional, Any
from backend.config.settings import REDIS_CONFIG

logger = logging.getLogger(__name__)

REDIS_AVAILABLE = False
redis_client = None
local_cache: dict = {}

try:
    import redis
    try:
        redis_client = redis.Redis(
            host=REDIS_CONFIG["host"],
            port=REDIS_CONFIG["port"],
            db=REDIS_CONFIG["db"],
            decode_responses=True
        )
        redis_client.ping()
        REDIS_AVAILABLE = True
        logger.info("Redis连接成功")
    except Exception as e:
        logger.warning(f"Redis连接失败，降级为本地缓存: {e}")
        REDIS_AVAILABLE = False
except ImportError:
    logger.warning("Redis库未安装，使用本地缓存")

class RedisCache:
    def __init__(self, prefix: str = "ita:"):
        self.prefix = prefix
        self._local_cache: dict = {}
    
    def _get_key(self, key: str) -> str:
        return f"{self.prefix}{key}"
    
    def get(self, key: str) -> Optional[Any]:
        full_key = self._get_key(key)
        if REDIS_AVAILABLE and redis_client:
            try:
                value = redis_client.get(full_key)
                if value:
                    return json.loads(value)
            except Exception as e:
                logger.warning(f"Redis读取失败: {e}")
        else:
            if full_key in self._local_cache:
                cache_item = self._local_cache[full_key]
                if cache_item["expire"] > time.time():
                    return cache_item["value"]
                else:
                    del self._local_cache[full_key]
        return None
    
    def set(self, key: str, value: Any, expire: int = 3600) -> bool:
        full_key = self._get_key(key)
        if REDIS_AVAILABLE and redis_client:
            try:
                redis_client.setex(full_key, expire, json.dumps(value, ensure_ascii=False))
                return True
            except Exception as e:
                logger.warning(f"Redis写入失败: {e}")
        else:
            self._local_cache[full_key] = {
                "value": value,
                "expire": time.time() + expire
            }
        return True
    
    def delete(self, key: str) -> bool:
        full_key = self._get_key(key)
        if REDIS_AVAILABLE and redis_client:
            try:
                redis_client.delete(full_key)
            except Exception as e:
                logger.warning(f"Redis删除失败: {e}")
        else:
            self._local_cache.pop(full_key, None)
        return True
    
    def clear_pattern(self, pattern: str) -> bool:
        full_pattern = self._get_key(pattern)
        if REDIS_AVAILABLE and redis_client:
            try:
                keys = redis_client.keys(full_pattern)
                if keys:
                    redis_client.delete(*keys)
            except Exception as e:
                logger.warning(f"Redis批量删除失败: {e}")
        else:
            keys_to_delete = [k for k in self._local_cache if k.startswith(full_pattern.replace("*", ""))]
            for k in keys_to_delete:
                del self._local_cache[k]
        return True

cache = RedisCache()

def cache_rag_result(query: str, result: list, expire: int = 7200) -> bool:
    cache_key = f"rag:{hash(query)}"
    return cache.set(cache_key, result, expire)

def get_cached_rag_result(query: str) -> Optional[list]:
    cache_key = f"rag:{hash(query)}"
    return cache.get(cache_key)

def cache_chat_context(session_id: str, context: list, expire: int = 3600) -> bool:
    cache_key = f"chat:{session_id}"
    return cache.set(cache_key, context, expire)

def get_chat_context(session_id: str) -> Optional[list]:
    cache_key = f"chat:{session_id}"
    return cache.get(cache_key)

def clear_chat_context(session_id: str) -> bool:
    cache_key = f"chat:{session_id}"
    return cache.delete(cache_key)
