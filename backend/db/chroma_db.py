"""
Chroma向量数据库管理模块 - 纯离线模式
"""
import os
import logging
from typing import List, Optional, Set, Dict
from backend.config.settings import CHROMA_PERSIST_DIR, KNOWLEDGE_BASE_DIR, RAG_CONFIG

logger = logging.getLogger(__name__)

chroma_client = None
embedding_function = None
collection = None
CHROMA_INITIALIZED = False
loaded_files: Set[str] = set()

def init_chroma():
    global chroma_client, embedding_function, collection, CHROMA_INITIALIZED
    
    try:
        from langchain_chroma import Chroma
        from langchain_huggingface import HuggingFaceEmbeddings
        
        os.makedirs(CHROMA_PERSIST_DIR, exist_ok=True)
        
        local_model_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "models", "all-MiniLM-L6-v2")
        logger.info(f"从本地加载嵌入模型: {local_model_path}")
        
        # 使用SentenceTransformer直接加载模型（避免LangChain HuggingFaceEmbeddings + ChromaDB崩溃）
        import os as _os2
        _os2.environ.setdefault("OMP_NUM_THREADS", "1")
        _os2.environ.setdefault("MKL_NUM_THREADS", "1")
        
        from sentence_transformers import SentenceTransformer
        st_model = SentenceTransformer(local_model_path, device="cpu")
        
        # 创建ChromaDB兼容的嵌入函数包装器
        class _SentenceTransformerWrapper:
            def __init__(self, model):
                self._model = model
            def __call__(self, input):
                return self._model.encode(input, show_progress_bar=False, batch_size=1).tolist()
        
        embedding_function = _SentenceTransformerWrapper(st_model)
        logger.info("嵌入模型加载成功（SentenceTransformer直接模式）")
        
        chroma_client = Chroma(
            persist_directory=CHROMA_PERSIST_DIR,
            embedding_function=embedding_function,
            collection_name="knowledge_base"
        )
        collection = chroma_client
        CHROMA_INITIALIZED = True
        logger.info(f"Chroma向量库初始化成功，持久化目录: {CHROMA_PERSIST_DIR}")
        return True
    except Exception as e:
        logger.error(f"Chroma向量库初始化失败: {e}")
        logger.warning("RAG功能暂不可用，但服务可正常使用")
        CHROMA_INITIALIZED = False
        return False

def is_chroma_ready() -> bool:
    return CHROMA_INITIALIZED

def clear_collection() -> bool:
    global loaded_files
    if collection is None:
        return False
    try:
        existing_ids = collection._collection.get()['ids']
        if existing_ids:
            collection._collection.delete(ids=existing_ids)
        loaded_files.clear()
        logger.info("向量库已清空")
        return True
    except Exception as e:
        logger.error(f"清空向量库失败: {e}")
        return False

def get_loaded_files() -> Set[str]:
    if collection is None:
        return set()
    try:
        results = collection._collection.get()
        sources = set()
        for meta in results.get('metadatas', []):
            if meta and 'source' in meta:
                sources.add(meta['source'])
        return sources
    except:
        return set()

def load_knowledge_base(reload_all: bool = False) -> Dict:
    """
    加载知识库到向量数据库
    返回: {
        'total_files': 总文件数,
        'new_files': 新处理文件数,
        'skipped_files': 跳过文件数,
        'total_chunks': 新增文本块数,
        'failed_files': 失败文件数
    }
    """
    from backend.db.mysql import MySQLManager
    
    if collection is None:
        init_chroma()
        if collection is None:
            logger.error("Chroma向量库未初始化")
            return {'total_files': 0, 'new_files': 0, 'skipped_files': 0, 'total_chunks': 0, 'failed_files': 0}
    
    if not os.path.exists(KNOWLEDGE_BASE_DIR):
        logger.warning(f"知识库目录不存在: {KNOWLEDGE_BASE_DIR}")
        return {'total_files': 0, 'new_files': 0, 'skipped_files': 0, 'total_chunks': 0, 'failed_files': 0}
    
    txt_files = [f for f in os.listdir(KNOWLEDGE_BASE_DIR) if f.endswith('.txt')]
    total_files = len(txt_files)
    
    if not txt_files:
        logger.info("知识库目录为空，没有文件需要加载")
        return {'total_files': 0, 'new_files': 0, 'skipped_files': 0, 'total_chunks': 0, 'failed_files': 0}
    
    db = MySQLManager()
    
    # 先注册数据库中不存在的文件
    existing_files = db.fetch_all("SELECT file_name FROM tb_file_info")
    existing_names = {f['file_name'] for f in existing_files} if existing_files else set()
    for txt_file in txt_files:
        if txt_file not in existing_names:
            file_path = os.path.join(KNOWLEDGE_BASE_DIR, txt_file)
            file_size = os.path.getsize(file_path) if os.path.exists(file_path) else 0
            db.execute(
                "INSERT INTO tb_file_info (file_name, file_path, file_type, file_size, category, is_vectorized, status) "
                "VALUES (%s, %s, %s, %s, %s, 0, 1)",
                (txt_file, file_path, 'txt', file_size, 'knowledge_base')
            )
            logger.info(f"注册新文件: {txt_file}")
    logger.info(f"新增注册文件: {len(txt_files) - len(existing_names)} 个")
    
    if reload_all:
        logger.info("强制重新加载所有文件...")
        db.execute("UPDATE tb_file_info SET is_vectorized = 0")
    
    db.execute("""
        UPDATE tb_file_info f
        INNER JOIN (SELECT file_name FROM tb_file_info WHERE is_vectorized = 0) n
        ON f.file_name = n.file_name
        SET f.is_vectorized = 0
        WHERE f.file_name IN (%s)
    """ % (','.join([f"'{f}'" for f in txt_files]), ))
    
    files_to_process = db.fetch_all(
        "SELECT file_name FROM tb_file_info WHERE is_vectorized = 0 AND file_name IN (%s)" 
        % (','.join([f"'{f}'" for f in txt_files]), )
    )
    files_to_process = [f['file_name'] for f in files_to_process] if files_to_process else []
    
    new_files = [f for f in txt_files if f in files_to_process]
    skipped_files = [f for f in txt_files if f not in files_to_process]
    
    if not new_files:
        logger.info("没有新文件需要加载，知识库已是最新")
        return {
            'total_files': total_files,
            'new_files': 0,
            'skipped_files': len(skipped_files),
            'total_chunks': 0,
            'failed_files': 0
        }
    
    logger.info(f"发现 {len(new_files)} 个新文件待处理")
    
    # 分批处理，避免内存溢出
    batch_size = 10
    new_files = new_files[:batch_size]
    logger.info(f"本次批次处理前 {batch_size} 个文件")
    
    try:
        from langchain_text_splitters import RecursiveCharacterTextSplitter
    except ImportError:
        from langchain.text_splitter import RecursiveCharacterTextSplitter
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=RAG_CONFIG["chunk_size"],
        chunk_overlap=RAG_CONFIG["chunk_overlap"],
        separators=["\n\n", "\n", "。", "；", "，", " ", ""]
    )
    
    total_chunks = 0
    failed_files = 0
    
    for txt_file in new_files:
        file_path = os.path.join(KNOWLEDGE_BASE_DIR, txt_file)
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if not content.strip():
                logger.warning(f"文件为空，跳过: {txt_file}")
                db.execute(
                    "UPDATE tb_file_info SET is_vectorized = 1, vectorize_time = NOW() WHERE file_name = %s",
                    (txt_file,)
                )
                loaded_files.add(txt_file)
                continue
            
            chunks = text_splitter.split_text(content)
            metadatas = [{"source": txt_file, "chunk_index": i} for i in range(len(chunks))]
            
            collection.add_texts(texts=chunks, metadatas=metadatas)
            loaded_files.add(txt_file)
            total_chunks += len(chunks)
            
            db.execute(
                "UPDATE tb_file_info SET is_vectorized = 1, vectorize_time = NOW() WHERE file_name = %s",
                (txt_file,)
            )
            
            logger.info(f"文件 {txt_file} 已处理，生成 {len(chunks)} 个文本块")
        except Exception as e:
            logger.error(f"处理文件 {txt_file} 失败: {e}")
            failed_files += 1
    
    logger.info(f"知识库加载完成，共新增 {total_chunks} 个文本块")
    return {
        'total_files': total_files,
        'new_files': len(new_files),
        'skipped_files': len(skipped_files),
        'total_chunks': total_chunks,
        'failed_files': failed_files
    }

def search_knowledge(query: str, top_k: int = None) -> List[dict]:
    if collection is None:
        logger.error("Chroma向量库未初始化")
        return []
    
    if top_k is None:
        top_k = RAG_CONFIG["top_k"]
    
    try:
        results = collection.similarity_search_with_score(query, k=top_k)
        
        formatted_results = []
        for doc, score in results:
            formatted_results.append({
                "content": doc.page_content,
                "source": doc.metadata.get("source", "未知"),
                "score": float(score)
            })
        return formatted_results
    except Exception as e:
        logger.error(f"知识检索失败: {e}")
        return []

def get_collection_count() -> int:
    if collection is None:
        return 0
    try:
        return collection._collection.count()
    except:
        return 0

def add_text_to_collection(content: str, source: str) -> int:
    if collection is None:
        logger.error("Chroma向量库未初始化，无法添加文本")
        return 0
    
    try:
        from langchain_text_splitters import RecursiveCharacterTextSplitter
    except ImportError:
        from langchain.text_splitter import RecursiveCharacterTextSplitter
    
    if not content.strip():
        logger.warning(f"内容为空，跳过: {source}")
        return 0
    
    delete_file_from_collection(source)
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=RAG_CONFIG["chunk_size"],
        chunk_overlap=RAG_CONFIG["chunk_overlap"],
        separators=["\n\n", "\n", "。", "；", "，", " ", ""]
    )
    
    chunks = text_splitter.split_text(content)
    metadatas = [{"source": source, "chunk_index": i} for i in range(len(chunks))]
    
    collection.add_texts(texts=chunks, metadatas=metadatas)
    loaded_files.add(source)
    logger.info(f"文件 {source} 已添加到向量库，生成 {len(chunks)} 个文本块")
    return len(chunks)

def delete_file_from_collection(source: str) -> bool:
    if collection is None:
        return False
    try:
        results = collection._collection.get(
            where={"source": source}
        )
        if results['ids']:
            collection._collection.delete(ids=results['ids'])
            loaded_files.discard(source)
            logger.info(f"已从向量库删除文件: {source}")
        return True
    except Exception as e:
        logger.error(f"删除文件失败: {e}")
        return False
