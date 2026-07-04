"""
批量加载所有知识库文件到FAISS
"""
import sys
import os
import logging

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

from backend.db.faiss_db import init_faiss, load_knowledge_base, get_collection_count, get_loaded_files, persist
from backend.db.mysql import MySQLManager

def main():
    # 确保faiss_data目录存在
    os.makedirs(os.path.join(BASE_DIR, "knowledge_base", "faiss_data"), exist_ok=True)
    
    # 重置向量化状态
    db = MySQLManager()
    db.execute("UPDATE tb_file_info SET is_vectorized = 0")
    logger.info("已重置所有文件的向量化状态")
    
    init_faiss()
    logger.info(f"初始向量库块数: {get_collection_count()}")

    iteration = 0
    max_iterations = 20
    while iteration < max_iterations:
        iteration += 1
        result = load_knowledge_base(reload_all=False)
        count = get_collection_count()
        loaded = get_loaded_files()
        logger.info(
            f"第{iteration}轮: 新增={result['new_files']}, "
            f"跳过={result['skipped_files']}, "
            f"失败={result['failed_files']}, "
            f"总块数={count}, "
            f"已加载文件数={len(loaded)}"
        )
        if result['new_files'] == 0:
            logger.info("所有文件已处理完毕！")
            break

    # 最终持久化
    persist()
    logger.info(f"=== 加载完成！总块数: {get_collection_count()}, 已加载文件: {len(get_loaded_files())} ===")

if __name__ == "__main__":
    main()