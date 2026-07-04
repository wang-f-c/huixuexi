"""
FAISS向量数据库管理 - 替代ChromaDB，避免Windows下崩溃
提供与chroma_db完全兼容的接口
"""
import os
import sys
import json
import logging
import pickle
import threading
from typing import List, Dict, Optional, Tuple, Set

import numpy as np

logger = logging.getLogger(__name__)

EMBEDDING_DIM = 768

_base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
FAISS_INDEX_DIR = os.path.join(_base_dir, "knowledge_base", "faiss_data")
FAISS_INDEX_PATH = os.path.join(FAISS_INDEX_DIR, "faiss_index.bin")
FAISS_METADATA_PATH = os.path.join(FAISS_INDEX_DIR, "faiss_metadata.json")
MODEL_PATH = os.path.join(_base_dir, "models", "text2vec-base-chinese")
KNOWLEDGE_BASE_DIR = os.path.join(_base_dir, "knowledge_base", "raw_text")

_faiss_initialized = False
_index = None
_metadata = []
_model = None
_faiss_lock = threading.Lock()


# ============================================================
# 初始化
# ============================================================

def init_faiss() -> bool:
    """初始化FAISS向量库"""
    global _faiss_initialized, _index, _metadata, _model
    
    if _faiss_initialized:
        return True
    
    try:
        os.environ.setdefault("OMP_NUM_THREADS", "1")
        os.environ.setdefault("MKL_NUM_THREADS", "1")
        
        os.makedirs(FAISS_INDEX_DIR, exist_ok=True)
        
        from sentence_transformers import SentenceTransformer
        cache_folder = os.path.join(_base_dir, "models")
        if os.path.exists(MODEL_PATH):
            logger.info(f"从本地加载嵌入模型: {MODEL_PATH}")
            _model = SentenceTransformer(MODEL_PATH, device="cpu")
        else:
            logger.info("本地模型目录不存在，从HuggingFace缓存加载 text2vec-base-chinese...")
            _model = SentenceTransformer("shibing624/text2vec-base-chinese", cache_folder=cache_folder, device="cpu")
        logger.info("嵌入模型加载成功")
        
        if os.path.exists(FAISS_INDEX_PATH) and os.path.exists(FAISS_METADATA_PATH):
            try:
                import faiss
                import tempfile
                import shutil
                # FAISS C++不支持中文路径，先复制到临时目录再加载
                tmp_dir = tempfile.mkdtemp()
                tmp_index = os.path.join(tmp_dir, "faiss_index.bin")
                shutil.copy2(FAISS_INDEX_PATH, tmp_index)
                _index = faiss.read_index(tmp_index)
                shutil.rmtree(tmp_dir, ignore_errors=True)
                with open(FAISS_METADATA_PATH, 'r', encoding='utf-8') as f:
                    _metadata = json.load(f)
                logger.info(f"加载已有FAISS索引: {_index.ntotal} 个向量")
            except Exception as e:
                logger.warning(f"加载已有索引失败: {e}，将创建新索引")
                _index = None
                _metadata = []
        
        if _index is None:
            import faiss
            _index = faiss.IndexFlatL2(EMBEDDING_DIM)
            _metadata = []
            logger.info(f"创建新的FAISS索引({EMBEDDING_DIM}维)")
        
        _faiss_initialized = True
        logger.info(f"FAISS向量库初始化成功")
        return True
        
    except Exception as e:
        logger.error(f"FAISS初始化失败: {e}")
        return False


def is_faiss_ready() -> bool:
    """检查FAISS是否就绪"""
    return _faiss_initialized and _index is not None


# ============================================================
# 嵌入
# ============================================================

def encode_texts(texts: List[str], batch_size: int = 8) -> np.ndarray:
    """编码文本为向量"""
    if _model is None:
        raise RuntimeError("模型未初始化")
    return _model.encode(texts, show_progress_bar=False, batch_size=batch_size)


# ============================================================
# CRUD操作
# ============================================================

def add_texts(texts: List[str], sources: List[str]) -> int:
    """添加文本到向量库"""
    if not _faiss_initialized or _index is None:
        logger.error("FAISS未初始化")
        return 0
    if not texts:
        return 0
    
    try:
        embeddings = encode_texts(texts)
        with _faiss_lock:
            _index.add(embeddings.astype(np.float32))
            for i, (text, source) in enumerate(zip(texts, sources)):
                _metadata.append({
                    "source": source,
                    "content": text[:1000],
                    "embedding_id": _index.ntotal - len(texts) + i
                })
        logger.info(f"添加 {len(texts)} 个文本，当前总数: {_index.ntotal}")
        return len(texts)
    except Exception as e:
        logger.error(f"添加文本失败: {e}")
        return 0


def search_knowledge(query: str, top_k: int = None) -> List[dict]:
    """搜索知识库（兼容旧接口）"""
    if top_k is None:
        from backend.config.settings import RAG_CONFIG
        top_k = RAG_CONFIG.get("top_k", 5)
    
    if not _faiss_initialized or _index is None or _index.ntotal == 0:
        return []
    
    try:
        query_vec = encode_texts([query])[0].astype(np.float32).reshape(1, -1)
        with _faiss_lock:
            distances, indices = _index.search(query_vec, min(top_k, _index.ntotal))
            meta_snapshot = list(_metadata)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if 0 <= idx < len(meta_snapshot):
                source = meta_snapshot[idx]["source"]
                file_name = source.split(" (chunk ")[0] if " (chunk " in source else source
                results.append({
                    "content": meta_snapshot[idx]["content"],
                    "source": source,
                    "file_name": file_name,
                    "score": float(1.0 / (1.0 + distances[0][i]))
                })
        return results
    except Exception as e:
        logger.error(f"搜索失败: {e}")
        return []


def add_text_to_collection(content: str, source: str) -> int:
    """添加单个文本（兼容旧接口）"""
    return add_texts([content], [source])


def delete_file_from_collection(source: str) -> bool:
    """从向量库删除文件（FAISS需重建索引，保留其他文件数据）"""
    global _metadata, _index
    if not _faiss_initialized:
        return False
    
    with _faiss_lock:
        removed = [m for m in _metadata if source in m.get("source", "")]
        if not removed:
            return False

        kept_metadata = [m for m in _metadata if source not in m.get("source", "")]

        import faiss
        if kept_metadata:
            kept_texts = [m["content"] for m in kept_metadata]
            embeddings = encode_texts(kept_texts)
            _index = faiss.IndexFlatL2(EMBEDDING_DIM)
            _index.add(embeddings.astype(np.float32))
            for i, m in enumerate(kept_metadata):
                m["embedding_id"] = i
            _metadata = kept_metadata
        else:
            _index = faiss.IndexFlatL2(EMBEDDING_DIM)
            _metadata = []

        logger.info(f"已删除文件 '{source}' 的 {len(removed)} 个向量，剩余 {_index.ntotal} 个")
        persist()
        return True


def get_collection_count() -> int:
    """获取向量数量"""
    if not _faiss_initialized or _index is None:
        return 0
    return _index.ntotal


def get_loaded_files() -> Set[str]:
    """获取已加载的文件名集合"""
    return set(m["source"].split(" (chunk ")[0] for m in _metadata) if _metadata else set()


def persist():
    """持久化索引到磁盘"""
    if not _faiss_initialized or _index is None:
        return
    try:
        import faiss
        import tempfile
        import shutil
        
        # FAISS C++底层不支持中文路径，先写入临时目录再复制
        tmp_dir = tempfile.mkdtemp()
        tmp_index = os.path.join(tmp_dir, "faiss_index.bin")
        faiss.write_index(_index, tmp_index)
        
        # 确保目标目录存在
        os.makedirs(FAISS_INDEX_DIR, exist_ok=True)
        
        # 复制到目标位置
        shutil.copy2(tmp_index, FAISS_INDEX_PATH)
        shutil.rmtree(tmp_dir, ignore_errors=True)
        
        with open(FAISS_METADATA_PATH, 'w', encoding='utf-8') as f:
            json.dump(_metadata, f, ensure_ascii=False, indent=2)
        logger.info(f"FAISS索引已持久化: {_index.ntotal} 个向量")
    except Exception as e:
        logger.error(f"持久化失败: {e}")


def clear():
    """清空索引"""
    global _index, _metadata
    with _faiss_lock:
        import faiss
        _index = faiss.IndexFlatL2(EMBEDDING_DIM)
        _metadata = []
    logger.info("FAISS索引已清空")


# ============================================================
# RAG兼容接口
# ============================================================

def retrieve(query: str, use_cache: bool = True) -> List[Dict]:
    """检索（兼容RAG接口）"""
    return search_knowledge(query, top_k=5)


def format_context(results: List[Dict], max_length: int = 3000) -> str:
    """格式化检索结果"""
    if not results:
        return ""
    
    context_parts = []
    total_len = 0
    for r in results:
        content = r.get("content", "")
        if total_len + len(content) > max_length:
            content = content[:max_length - total_len] + "..."
        context_parts.append(f"[来源: {r.get('source', 'unknown')}]\n{content}")
        total_len += len(content)
        if total_len >= max_length:
            break
    
    return "\n\n---\n\n".join(context_parts)


# ============================================================
# 知识库加载
# ============================================================

def load_knowledge_base(reload_all: bool = False) -> Dict:
    """从raw_text目录加载知识库文件到FAISS"""
    from backend.db.mysql import MySQLManager
    
    if not _faiss_initialized:
        init_faiss()
    
    db = MySQLManager()
    
    # 注册新文件
    SUPPORTED_EXTENSIONS = {'.txt', '.md'}
    all_files = sorted([f for f in os.listdir(KNOWLEDGE_BASE_DIR)
                        if os.path.splitext(f)[1].lower() in SUPPORTED_EXTENSIONS])
    existing_files = db.fetch_all("SELECT file_name FROM tb_file_info WHERE status = 1")
    existing_names = {f['file_name'] for f in existing_files} if existing_files else set()
    
    new_registered = 0
    for kb_file in all_files:
        if kb_file not in existing_names:
            file_path = os.path.join(KNOWLEDGE_BASE_DIR, kb_file)
            file_size = os.path.getsize(file_path) if os.path.exists(file_path) else 0
            file_ext = os.path.splitext(kb_file)[1].lower().lstrip('.')
            db.execute(
                "INSERT INTO tb_file_info (file_name, file_path, file_type, file_size, category, is_vectorized, status) "
                "VALUES (%s, %s, %s, %s, %s, 0, 1)",
                (kb_file, file_path, file_ext, file_size, 'knowledge_base')
            )
            new_registered += 1
    logger.info(f"新增注册文件: {new_registered} 个")
    
    if reload_all:
        db.execute("UPDATE tb_file_info SET is_vectorized = 0 WHERE status = 1")
    
    new_files = db.fetch_all(
        "SELECT id, file_name, file_path FROM tb_file_info WHERE file_type IN ('txt', 'md') AND is_vectorized = 0 AND status = 1"
    )
    
    if not new_files:
        logger.info("没有新文件需要加载")
        return {
            "total_files": len(all_files),
            "new_files": 0,
            "skipped_files": len(all_files),
            "total_chunks": 0,
            "failed_files": 0
        }
    
    logger.info(f"发现 {len(new_files)} 个新文件待处理")
    
    # 分批处理
    batch_size = 50
    new_files = new_files[:batch_size]
    logger.info(f"本次批次处理 {len(new_files)} 个文件")
    
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", "。", "！", "？", "，", " ", ""]
    )
    
    total_chunks = 0
    failed_files = 0
    
    for file_info in new_files:
        try:
            file_name = file_info["file_name"]
            file_path = file_info["file_path"]
            
            if not os.path.exists(file_path):
                file_path = os.path.join(KNOWLEDGE_BASE_DIR, file_name)
            
            if not os.path.exists(file_path):
                continue
            
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if not content.strip():
                db.execute("UPDATE tb_file_info SET is_vectorized = 1, vectorize_time = NOW() WHERE id = %s",
                          (file_info["id"],))
                continue
            
            chunks = text_splitter.split_text(content)
            
            if chunks:
                sources = [f"{file_name} (chunk {i+1}/{len(chunks)})" for i in range(len(chunks))]
                add_texts(chunks, sources)
                total_chunks += len(chunks)
            
            db.execute("UPDATE tb_file_info SET is_vectorized = 1, vectorize_time = NOW() WHERE id = %s",
                      (file_info["id"],))
            
            logger.info(f"  已处理: {file_name} ({len(chunks)} chunks)")
            
        except Exception as e:
            logger.error(f"处理文件 {file_info.get('file_name', 'unknown')} 失败: {e}")
            failed_files += 1
    
    persist()
    
    return {
        "total_files": len(all_files),
        "new_files": len(new_files) - failed_files,
        "skipped_files": len(all_files) - len(new_files),
        "total_chunks": total_chunks,
        "failed_files": failed_files
    }