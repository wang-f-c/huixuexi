"""
RAG知识库管理模块
"""
import logging
from typing import List, Dict, Any, Optional
from backend.db.faiss_db import search_knowledge, get_collection_count, init_faiss, is_faiss_ready
from backend.config.settings import RAG_CONFIG

logger = logging.getLogger(__name__)

# 本地内存缓存（Redis不可用时降级使用）
_local_cache: Dict[str, List[Dict]] = {}
_LOCAL_CACHE_MAX = 200


def _get_redis_cache():
    """安全获取Redis缓存模块"""
    try:
        from backend.db.redis_cache import cache_rag_result, get_cached_rag_result
        return cache_rag_result, get_cached_rag_result
    except Exception:
        return None, None


class RAGManager:
    """
    RAG（检索增强生成）管理器
    负责从知识库中检索相关信息并构建上下文
    """
    def __init__(self):
        """
        初始化RAG管理器
        设置检索结果数量
        """
        self.top_k = RAG_CONFIG["top_k"]
    
    def retrieve(self, query: str, use_cache: bool = True) -> List[Dict[str, Any]]:
        """
        从知识库中检索相关信息
        
        Args:
            query: 查询语句
            use_cache: 是否使用缓存
        
        Returns:
            List[Dict[str, Any]]: 检索到的相关信息列表
        """
        if use_cache:
            # 先查本地缓存
            if query in _local_cache:
                logger.info(f"命中本地RAG缓存: {query[:50]}...")
                return _local_cache[query]

            # 再查Redis缓存
            _, get_cached = _get_redis_cache()
            if get_cached:
                try:
                    cached = get_cached(query)
                    if cached:
                        logger.info(f"命中Redis RAG缓存: {query[:50]}...")
                        # 同步到本地缓存
                        _local_cache[query] = cached
                        return cached
                except Exception as e:
                    logger.debug(f"Redis缓存读取失败: {e}")
        
        results = search_knowledge(query, self.top_k)
        
        if use_cache and results:
            # 写入本地缓存
            if len(_local_cache) >= _LOCAL_CACHE_MAX:
                # 简单LRU：清空一半
                keys = list(_local_cache.keys())
                for k in keys[:_LOCAL_CACHE_MAX // 2]:
                    del _local_cache[k]
            _local_cache[query] = results

            # 写入Redis缓存
            cache_fn, _ = _get_redis_cache()
            if cache_fn:
                try:
                    cache_fn(query, results)
                except Exception as e:
                    logger.debug(f"Redis缓存写入失败: {e}")
        
        return results
    
    def format_context(self, results: List[Dict[str, Any]]) -> str:
        """
        格式化检索结果为上下文文本
        
        Args:
            results: 检索到的相关信息列表
        
        Returns:
            str: 格式化后的上下文文本
        """
        if not results:
            return ""
        
        context_parts = []
        for i, item in enumerate(results, 1):
            source = item.get("source", "未知来源")
            content = item.get("content", "")
            context_parts.append(f"【参考资料{i} - {source}】\n{content}")
        
        return "\n\n".join(context_parts)
    
    def build_prompt_with_context(self, query: str, context: str = None) -> str:
        """
        构建包含上下文的提示词
        
        Args:
            query: 用户问题
            context: 上下文文本（可选）
        
        Returns:
            str: 包含上下文的提示词
        """
        if context is None:
            results = self.retrieve(query)
            context = self.format_context(results)
        
        if context:
            return f"""基于以下参考资料回答问题。如果参考资料中没有相关信息，请根据你的知识回答，但要说明这不是来自知识库。

参考资料：
{context}

用户问题：{query}

请给出详细、准确的回答："""
        else:
            return query
    
    def get_knowledge_stats(self) -> Dict[str, Any]:
        """
        获取知识库统计信息
        
        Returns:
            Dict[str, Any]: 包含知识库统计信息的字典
        """
        try:
            count = get_collection_count()
            return {
                "total_chunks": count,
                "status": "ready" if count > 0 else "empty"
            }
        except Exception as e:
            logger.error(f"获取知识库统计失败: {e}")
            return {
                "total_chunks": 0,
                "status": "unavailable",
                "error": str(e)
            }

rag_manager = RAGManager()
