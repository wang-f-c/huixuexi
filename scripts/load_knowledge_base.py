"""
独立知识库加载脚本 - 分批加载文件到ChromaDB向量库
"""
import sys
import os
import logging
import time

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

from backend.db.faiss_db import init_faiss, load_knowledge_base, get_collection_count
from backend.db.mysql import MySQLManager
from backend.config.settings import KNOWLEDGE_BASE_DIR as RAW_TEXT_DIR


def reset_file_status():
    """重置所有文件的向量化状态"""
    db = MySQLManager()
    db.execute("UPDATE tb_file_info SET is_vectorized = 0")
    count = db.fetch_one("SELECT COUNT(*) as cnt FROM tb_file_info")
    logger.info(f"已重置 {count['cnt']} 个文件的向量化状态")


def load_batch(batch_size: int = 10):
    """分批加载知识库"""
    init_faiss()
    
    initial_count = get_collection_count()
    logger.info(f"初始向量库文本块数: {initial_count}")
    
    # 重置状态
    reset_file_status()
    
    # 获取所有文件
    txt_files = sorted([
        f for f in os.listdir(RAW_TEXT_DIR)
        if f.endswith('.txt')
    ])
    logger.info(f"共有 {len(txt_files)} 个文本文件")
    
    total_processed = 0
    failed_files = []
    
    # 分批处理
    for i in range(0, len(txt_files), batch_size):
        batch = txt_files[i:i + batch_size]
        logger.info(f"\n--- 处理批次 {i // batch_size + 1}/{(len(txt_files) + batch_size - 1) // batch_size}: {len(batch)} 个文件 ---")
        
        # 重新加载知识库（只处理未向量化的文件）
        result = load_knowledge_base(reload_all=False)
        
        current_count = get_collection_count()
        new_chunks = current_count - initial_count - total_processed
        
        logger.info(f"  新增: {result['new_files']}, 跳过: {result['skipped_files']}, 失败: {result['failed_files']}")
        logger.info(f"  当前向量库总块数: {current_count}")
        
        total_processed += result['total_chunks'] if result['total_chunks'] > 0 else 0
        
        if result['failed_files'] > 0:
            failed_files.extend([f for f in batch])
        
        # 短暂休息
        time.sleep(1)
    
    final_count = get_collection_count()
    logger.info(f"\n{'='*50}")
    logger.info(f"知识库加载完成!")
    logger.info(f"总文件数: {len(txt_files)}")
    logger.info(f"向量库文本块数: {final_count}")
    logger.info(f"失败文件数: {len(failed_files)}")
    if failed_files:
        logger.info(f"失败文件: {failed_files}")
    logger.info(f"{'='*50}")


if __name__ == "__main__":
    batch_size = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    load_batch(batch_size)