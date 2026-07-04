"""
知识库管理接口 - 支持多格式文件上传和向量化
"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from typing import List, Optional
import os
import shutil
from backend.config.settings import UPLOAD_DIR, KNOWLEDGE_BASE_DIR, MAX_UPLOAD_SIZE, ERROR_CODES
from backend.db.mysql import insert_file_info, get_file_list
from backend.db.faiss_db import load_knowledge_base, get_collection_count, delete_file_from_collection, init_faiss, is_faiss_ready
from backend.core.rag import rag_manager

router = APIRouter(prefix="/knowledge", tags=["知识库"])

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(KNOWLEDGE_BASE_DIR, exist_ok=True)

ALLOWED_EXTENSIONS = {'.txt', '.pdf', '.docx', '.pptx', '.md', '.doc', '.ppt', '.xlsx', '.csv', '.html', '.htm', '.epub', '.rtf', '.odt', '.png', '.jpg', '.jpeg', '.bmp', '.json', '.xml', '.yaml', '.yml', '.log', '.java', '.py', '.js', '.ts', '.go', '.rs', '.c', '.cpp', '.h', '.sql'}


def _safe_file_path(filename: str, base_dir: str) -> Optional[str]:
    """安全文件路径检查，防止路径遍历攻击"""
    real_base = os.path.realpath(base_dir)
    real_path = os.path.realpath(os.path.join(base_dir, filename))
    if not real_path.startswith(real_base):
        return None
    if '..' in filename or filename.startswith('/') or filename.startswith('\\'):
        return None
    return real_path

class KnowledgeResponse:
    def __init__(self, code: int, message: str, data: dict = None):
        self.code = code
        self.message = message
        self.data = data or {}

def _extract_text_from_file(file_path: str, filename: str) -> str:
    ext = os.path.splitext(filename)[1].lower()
    if ext == '.txt' or ext == '.md':
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    elif ext == '.pdf':
        try:
            import fitz
            doc = fitz.open(file_path)
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            return text
        except ImportError:
            try:
                from PyPDF2 import PdfReader
                reader = PdfReader(file_path)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() or ""
                return text
            except ImportError:
                raise Exception("PDF解析需要安装pymupdf或PyPDF2库")
    elif ext == '.docx':
        try:
            from docx import Document
            doc = Document(file_path)
            text = "\n".join([para.text for para in doc.paragraphs if para.text.strip()])
            return text
        except ImportError:
            raise Exception("Word解析需要安装python-docx库")
    elif ext == '.pptx':
        try:
            from pptx import Presentation
            prs = Presentation(file_path)
            text = ""
            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        text += shape.text + "\n"
                text += "\n"
            return text
        except ImportError:
            raise Exception("PPT解析需要安装python-pptx库")
    elif ext == '.doc' or ext == '.rtf' or ext == '.odt':
        # 旧版Word/RTF/ODT格式 - 尝试antiword或直接读取
        try:
            # 尝试用textract解析
            import textract
            text = textract.process(file_path).decode('utf-8')
            return text
        except ImportError:
            try:
                # 尝试直接读取（RTF可能包含可读文本）
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                # 简单清理RTF标记
                import re
                text = re.sub(r'\\[a-zA-Z]+-?\d*\s?', '', content)
                text = re.sub(r'[{}]', '', text)
                return text.strip()
            except Exception:
                raise Exception(f"解析{ext}格式文件需要安装textract库")
    elif ext == '.ppt':
        try:
            import textract
            text = textract.process(file_path).decode('utf-8')
            return text
        except ImportError:
            raise Exception("解析.ppt格式文件需要安装textract库")
    elif ext == '.xlsx':
        try:
            from openpyxl import load_workbook
            wb = load_workbook(file_path, read_only=True, data_only=True)
            text = ""
            for sheet in wb.sheetnames:
                ws = wb[sheet]
                for row in ws.iter_rows(values_only=True):
                    cells = [str(c) for c in row if c is not None]
                    if cells:
                        text += " | ".join(cells) + "\n"
            wb.close()
            return text
        except ImportError:
            raise Exception("Excel解析需要安装openpyxl库")
    elif ext == '.csv':
        import csv
        text = ""
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            reader = csv.reader(f)
            for row in reader:
                text += " | ".join(row) + "\n"
        return text
    elif ext == '.html' or ext == '.htm':
        try:
            from bs4 import BeautifulSoup
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                soup = BeautifulSoup(f.read(), 'html.parser')
            # 移除script和style标签
            for tag in soup(['script', 'style']):
                tag.decompose()
            return soup.get_text(separator='\n', strip=True)
        except ImportError:
            # 简单正则清理HTML标签
            import re
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            text = re.sub(r'<script[^>]*>.*?</script>', '', content, flags=re.DOTALL | re.IGNORECASE)
            text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL | re.IGNORECASE)
            text = re.sub(r'<[^>]+>', ' ', text)
            text = re.sub(r'\s+', ' ', text).strip()
            return text
    elif ext == '.epub':
        try:
            import ebooklib
            from ebooklib import epub
            from bs4 import BeautifulSoup
            book = epub.read_epub(file_path)
            text = ""
            for item in book.get_items_of_type(ebooklib.ITEM_DOCUMENT):
                soup = BeautifulSoup(item.get_content(), 'html.parser')
                text += soup.get_text(separator='\n', strip=True) + "\n"
            return text
        except ImportError:
            raise Exception("EPUB解析需要安装ebooklib和beautifulsoup4库")
    elif ext in ('.png', '.jpg', '.jpeg', '.bmp'):
        # 图片识别：优先使用多模态视觉模型，不支持/失败时回退到 OCR
        return _recognize_image(file_path, ext)
    elif ext in ('.json', '.xml', '.yaml', '.yml', '.log', '.java', '.py', '.js', '.ts', '.go', '.rs', '.c', '.cpp', '.h', '.sql'):
        # 代码和结构化文件直接以文本读取
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    else:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()


def _recognize_image(file_path: str, ext: str) -> str:
    """图片文字识别：先尝试多模态视觉模型，失败回退 OCR，均不可用则抛出明确异常"""
    # ---------- 1. 尝试多模态视觉模型 ----------
    try:
        from backend.core.model import ModelManager
        manager = ModelManager()
        # 获取当前默认模型
        default_model = "qwen"
        try:
            from backend.db.mysql import get_model_config
            default_model = get_model_config("default_model") or "qwen"
        except Exception:
            pass

        # ollama 视觉模型（如 llava）走专用 base_url
        if default_model == "ollama":
            ollama_cfg = manager._get_ollama_config()
            model_name = ollama_cfg.get("model_name", "")
            base_url = ollama_cfg.get("base_url", "") + "/v1"
            api_key = "ollama"
        else:
            cfg = manager.get_effective_config(default_model)
            model_name = cfg.get("model_name", "")
            base_url = cfg.get("base_url", "")
            api_key = cfg.get("api_key", "")

        if model_name and manager.is_vision_model(model_name) and base_url:
            import base64
            mime_map = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.bmp': 'image/bmp'}
            mime = mime_map.get(ext, 'image/png')
            with open(file_path, 'rb') as f:
                img_b64 = base64.b64encode(f.read()).decode('utf-8')
            result = manager.call_vision_model(
                image_base64=img_b64,
                prompt="请识别并提取这张图片中的所有文字内容，保持原始格式和排版。如果图片中没有文字，请简要描述图片内容。",
                base_url=base_url,
                api_key=api_key,
                model_name=model_name,
                system_prompt="你是一个专业的图片文字识别助手。请准确识别图片中的文字内容，按原文输出。",
                mime_type=mime
            )
            if result.get("success"):
                content = (result.get("content") or "").strip()
                if content:
                    logger.info(f"视觉模型识别成功({model_name})，文字长度: {len(content)}")
                    return content
                logger.warning("视觉模型返回空内容，回退 OCR")
            else:
                logger.warning(f"视觉模型识别失败({model_name}): {result.get('error')}，回退 OCR")
        else:
            logger.info(f"当前模型 {model_name} 不支持图像识别，回退 OCR")
    except Exception as e:
        logger.warning(f"视觉模型识别异常: {e}，回退 OCR")

    # ---------- 2. 回退到 Tesseract OCR ----------
    try:
        import pytesseract
        from PIL import Image
        # 自动定位 tesseract.exe（Windows 下安装但未加入 PATH 时兜底）
        if not getattr(pytesseract.pytesseract, "_cmd_configured", False):
            import shutil as _sh
            if not _sh.which("tesseract"):
                _candidates = [
                    r"C:\Program Files\Tesseract-OCR\tesseract.exe",
                    r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
                    r"C:\Tesseract-OCR\tesseract.exe",
                    os.path.join(os.environ.get("LOCALAPPDATA", ""), "Tesseract-OCR", "tesseract.exe"),
                ]
                for _p in _candidates:
                    if os.path.exists(_p):
                        pytesseract.pytesseract.tesseract_cmd = _p
                        break
            pytesseract.pytesseract._cmd_configured = True
        img = Image.open(file_path)
        try:
            text = pytesseract.image_to_string(img, lang='chi_sim+eng')
        except pytesseract.TesseractNotFoundError:
            # 缺少中文语言包时回退到英文
            text = pytesseract.image_to_string(img, lang='eng')
        return text.strip()
    except ImportError:
        raise Exception("当前模型不支持图像识别，且未安装 Tesseract OCR。请在「系统管理」中切换到视觉模型（如 qwen-vl-plus、llava 等）或安装 Tesseract-OCR 引擎")
    except Exception as e:
        raise Exception(f"图片识别失败（视觉模型不可用，OCR 也失败）: {str(e)}。建议在「系统管理」中切换到视觉模型或安装 Tesseract OCR")

@router.get("/list")
def list_knowledge(category: str = None):
    try:
        files = get_file_list(category)
        return {
            "code": 1000,
            "message": "成功",
            "data": {
                "files": files,
                "total": len(files)
            }
        }
    except Exception as e:
        return {
            "code": 4000,
            "message": f"获取文件列表失败: {str(e)}",
            "data": {}
        }

@router.post("/upload")
async def upload_knowledge(file: UploadFile = File(...)):
    try:
        ext = os.path.splitext(file.filename)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            return {
                "code": 3002,
                "message": f"仅支持以下格式: {', '.join(ALLOWED_EXTENSIONS)}",
                "data": {}
            }
        
        content = await file.read()
        if len(content) > MAX_UPLOAD_SIZE:
            return {
                "code": 3001,
                "message": f"文件大小超过限制({MAX_UPLOAD_SIZE // 1024 // 1024}MB)",
                "data": {}
            }
        
        os.makedirs(KNOWLEDGE_BASE_DIR, exist_ok=True)

        safe_path = _safe_file_path(file.filename, KNOWLEDGE_BASE_DIR)
        if not safe_path:
            return {"code": 3002, "message": "文件名不合法", "data": {}}
        with open(safe_path, 'wb') as f:
            f.write(content)
        
        file_type = ext.lstrip('.')
        category = file.filename.split('_')[0] if '_' in file.filename else "其他"
        
        file_id = insert_file_info(
            file_name=file.filename,
            file_path=safe_path,
            file_type=file_type,
            file_size=len(content),
            category=category
        )

        vectorize_warning = None
        try:
            from backend.db.faiss_db import add_text_to_collection
            text_content = _extract_text_from_file(safe_path, file.filename)
            if text_content.strip():
                add_text_to_collection(text_content, file.filename)
            else:
                vectorize_warning = "文件内容为空，未进行向量化"
        except Exception as e:
            vectorize_warning = f"向量化失败: {str(e)}"
        
        result_data = {
            "file_id": file_id,
            "file_name": file.filename,
            "file_type": file_type,
            "category": category
        }
        if vectorize_warning:
            result_data["warning"] = vectorize_warning
        
        message = "文件已上传到知识库"
        if vectorize_warning:
            message += f"（{vectorize_warning}）"
        
        return {
            "code": 1000,
            "message": message,
            "data": result_data
        }
    except Exception as e:
        return {
            "code": 3000,
            "message": f"文件上传失败: {str(e)}",
            "data": {}
        }

@router.post("/reload")
def reload_knowledge(force: bool = False):
    try:
        result = load_knowledge_base(reload_all=force)
        if result['new_files'] == 0:
            return {
                "code": 1000,
                "message": "知识库已是最新，无需重新加载",
                "data": result
            }
        return {
            "code": 1000,
            "message": f"知识库加载完成，处理 {result['new_files']} 个新文件，跳过 {result['skipped_files']} 个已处理文件",
            "data": result
        }
    except Exception as e:
        return {
            "code": 3000,
            "message": f"知识库加载失败: {str(e)}",
            "data": {}
        }

@router.get("/pending-count")
def get_pending_files_count():
    try:
        import os
        from backend.config.settings import KNOWLEDGE_BASE_DIR
        from backend.db.mysql import MySQLManager
        
        if not os.path.exists(KNOWLEDGE_BASE_DIR):
            return {
                "code": 1000,
                "message": "成功",
                "data": {"pending_count": 0}
            }
        
        txt_files = [f for f in os.listdir(KNOWLEDGE_BASE_DIR) if os.path.splitext(f)[1].lower() in ALLOWED_EXTENSIONS]
        
        if not txt_files:
            return {
                "code": 1000,
                "message": "成功",
                "data": {"pending_count": 0}
            }
        
        db = MySQLManager()
        
        unvectorized_records = db.fetch_all(
            "SELECT file_name FROM tb_file_info WHERE is_vectorized = 0 AND status = 1"
        )
        unvectorized_files = [f['file_name'] for f in unvectorized_records] if unvectorized_records else []
        
        unvectorized_and_exists = [f for f in unvectorized_files if f in txt_files]
        
        recorded_files = db.fetch_all(
            "SELECT file_name FROM tb_file_info WHERE status = 1"
        )
        recorded_names = [f['file_name'] for f in recorded_files] if recorded_files else []
        
        new_files = [f for f in txt_files if f not in recorded_names]
        
        pending_count = len(unvectorized_and_exists) + len(new_files)
        
        return {
            "code": 1000,
            "message": "成功",
            "data": {"pending_count": pending_count}
        }
    except Exception as e:
        return {
            "code": 3000,
            "message": f"获取待处理文件数量失败: {str(e)}",
            "data": {"pending_count": 0}
        }

@router.get("/stats")
def get_knowledge_stats():
    try:
        from backend.db.faiss_db import is_faiss_ready
        if not is_faiss_ready():
            return {
                "code": 1000,
                "message": "成功",
                "data": {
                    "total_chunks": 0,
                    "status": "initializing"
                }
            }
        stats = rag_manager.get_knowledge_stats()
        return {
            "code": 1000,
            "message": "成功",
            "data": stats
        }
    except Exception as e:
        return {
            "code": 1000,
            "message": "成功",
            "data": {
                "total_chunks": 0,
                "status": "unavailable",
                "error": str(e)
            }
        }

@router.get("/search")
def search_knowledge(query: str, top_k: int = 5):
    try:
        results = rag_manager.retrieve(query, use_cache=False)
        return {
            "code": 1000,
            "message": "成功",
            "data": {
                "query": query,
                "results": results[:top_k]
            }
        }
    except Exception as e:
        return {
            "code": 3000,
            "message": f"检索失败: {str(e)}",
            "data": {}
        }

@router.get("/raw-files")
def list_raw_files():
    try:
        files = []
        if os.path.exists(KNOWLEDGE_BASE_DIR):
            for f in os.listdir(KNOWLEDGE_BASE_DIR):
                if os.path.splitext(f)[1].lower() in ALLOWED_EXTENSIONS:
                    file_path = os.path.join(KNOWLEDGE_BASE_DIR, f)
                    files.append({
                        "name": f,
                        "size": os.path.getsize(file_path),
                        "modified": os.path.getmtime(file_path)
                    })
        return {
            "code": 1000,
            "message": "成功",
            "data": {
                "files": files,
                "total": len(files)
            }
        }
    except Exception as e:
        return {
            "code": 3000,
            "message": f"获取文件列表失败: {str(e)}",
            "data": {}
        }

@router.delete("/file/{filename}")
def delete_knowledge_file(filename: str):
    try:
        from backend.db.mysql import MySQLManager

        safe_path = _safe_file_path(filename, KNOWLEDGE_BASE_DIR)
        if not safe_path:
            return {"code": 3002, "message": "文件名不合法", "data": {}}

        if not os.path.exists(safe_path):
            db = MySQLManager()
            db.execute("UPDATE tb_file_info SET status = 0 WHERE file_name = %s", (filename,))
            return {
                "code": 3003,
                "message": "文件不存在",
                "data": {}
            }

        os.remove(safe_path)
        
        delete_file_from_collection(filename)
        
        db = MySQLManager()
        db.execute("UPDATE tb_file_info SET status = 0 WHERE file_name = %s", (filename,))
        
        return {
            "code": 1000,
            "message": "文件已删除",
            "data": {
                "filename": filename
            }
        }
    except Exception as e:
        return {
            "code": 3000,
            "message": f"删除文件失败: {str(e)}",
            "data": {}
        }

@router.get("/file/{filename}")
def get_knowledge_file_content(filename: str):
    try:
        safe_path = _safe_file_path(filename, KNOWLEDGE_BASE_DIR)
        if not safe_path:
            return {"code": 3002, "message": "文件名不合法", "data": {}}

        if not os.path.exists(safe_path):
            return {
                "code": 3003,
                "message": "文件不存在",
                "data": {}
            }

        with open(safe_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return {
            "code": 1000,
            "message": "成功",
            "data": {
                "filename": filename,
                "content": content,
                "size": len(content)
            }
        }
    except Exception as e:
        return {
            "code": 3000,
            "message": f"读取文件失败: {str(e)}",
            "data": {}
        }
