"""
文件解析模块 - 支持多种文件格式解析（Word、PDF、图片、TXT、视频）
完全对齐test01.py的可运行逻辑
"""
import os
import logging
import base64
import tempfile
import warnings
from typing import Dict, Any

warnings.filterwarnings('ignore', message='.*pin_memory.*')
warnings.filterwarnings('ignore', category=UserWarning, module='torch')

logger = logging.getLogger(__name__)

SUPPORTED_FILE_TYPES = {
    "txt": {"name": "文本文件", "parseable": True},
    "docx": {"name": "Word文档", "parseable": True},
    "doc": {"name": "Word旧版文档", "parseable": False, "note": "建议转换为docx格式"},
    "pdf": {"name": "PDF文档", "parseable": True},
    "png": {"name": "PNG图片", "parseable": True, "need_ocr": True},
    "jpg": {"name": "JPG图片", "parseable": True, "need_ocr": True},
    "jpeg": {"name": "JPEG图片", "parseable": True, "need_ocr": True},
    "bmp": {"name": "BMP图片", "parseable": True, "need_ocr": True},
    "mp4": {"name": "MP4视频", "parseable": True, "need_ocr": True},
    "avi": {"name": "AVI视频", "parseable": True, "need_ocr": True},
    "mov": {"name": "MOV视频", "parseable": True, "need_ocr": True},
}

_ocr_reader = None

def check_dependencies():
    """检查依赖库是否安装"""
    missing = []
    try:
        import docx
    except ImportError:
        missing.append("python-docx")
    try:
        import fitz
    except ImportError:
        missing.append("PyMuPDF")
    try:
        import cv2
    except ImportError:
        missing.append("opencv-python")
    try:
        import moviepy.editor
    except ImportError:
        missing.append("moviepy")
    try:
        import easyocr
    except ImportError:
        missing.append("easyocr")
    try:
        from PIL import Image
    except ImportError:
        missing.append("Pillow")
    
    if missing:
        raise ImportError(f"缺少以下依赖库，请运行: pip install {' '.join(missing)}")

def init_ocr_reader():
    """强制初始化OCR模型"""
    global _ocr_reader
    if _ocr_reader is None:
        logger.info("正在初始化OCR模型...")
        try:
            import easyocr
            import torch
            
            use_gpu = torch.cuda.is_available()
            if not use_gpu:
                os.environ['CUDA_VISIBLE_DEVICES'] = ''
            
            model_path = os.path.join(os.path.expanduser('~'), '.EasyOCR', 'model')
            logger.info(f"OCR模型路径: {model_path}, GPU: {use_gpu}")
            
            _ocr_reader = easyocr.Reader(
                ['ch_sim', 'en'],
                gpu=use_gpu,
                model_storage_directory=model_path,
                download_enabled=False
            )
            logger.info("OCR模型初始化成功")
        except Exception as e:
            logger.error(f"OCR模型初始化失败: {e}")
            raise RuntimeError(f"OCR模型初始化失败: {e}")
    return _ocr_reader

def get_ocr_reader():
    """获取OCR reader实例"""
    if _ocr_reader is None:
        return init_ocr_reader()
    return _ocr_reader

def compress_image(file_path: str, max_width: int = 1000) -> str:
    """图片压缩"""
    try:
        from PIL import Image
        img = Image.open(file_path)
        if img.width <= max_width:
            return file_path
        ratio = max_width / img.width
        new_height = int(img.height * ratio)
        img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)
        temp_dir = tempfile.gettempdir()
        temp_path = os.path.join(temp_dir, f"compressed_{os.path.basename(file_path)}")
        img.save(temp_path, quality=95)
        return temp_path
    except Exception as e:
        logger.warning(f"图片压缩失败: {e}")
        return file_path

def parse_txt(file_path: str) -> str:
    """解析TXT文件"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except UnicodeDecodeError:
        try:
            with open(file_path, 'r', encoding='gbk') as f:
                return f.read()
        except Exception as e:
            return f"[错误] 无法解析文件: {str(e)}"

def parse_docx(file_path: str) -> str:
    """解析Word文档"""
    try:
        import docx
        doc = docx.Document(file_path)
        content = []
        for para in doc.paragraphs:
            if para.text.strip():
                content.append(para.text)
        for table in doc.tables:
            for row in table.rows:
                row_text = [cell.text for cell in row.cells]
                content.append(" | ".join(row_text))
        return "\n".join(content)
    except ImportError:
        return "[错误] python-docx库未安装，请运行: pip install python-docx"
    except Exception as e:
        return f"[错误] Word解析失败: {str(e)}"

def parse_pdf(file_path: str) -> str:
    """解析PDF文档"""
    try:
        import fitz
        pdf = fitz.open(file_path)
        content = []
        for page in pdf:
            page_text = page.get_text().strip()
            if page_text:
                content.append(page_text)
        pdf.close()
        return "\n".join(content)
    except ImportError:
        try:
            import pdfplumber
            content = []
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        content.append(text)
            return "\n".join(content)
        except ImportError:
            return "[错误] PDF解析库未安装，请运行: pip install PyMuPDF 或 pip install pdfplumber"
    except Exception as e:
        return f"[错误] PDF解析失败: {str(e)}"

def parse_image(file_path: str) -> str:
    """解析图片（OCR识别）"""
    temp_files = []
    try:
        reader = get_ocr_reader()
        
        compressed_path = compress_image(file_path)
        if compressed_path != file_path:
            temp_files.append(compressed_path)
        
        result = reader.readtext(compressed_path, detail=0, paragraph=True)
        text = "\n".join(result)
        
        if text:
            logger.info(f"图片OCR识别成功，提取文字: {text[:100]}...")
            return text
        else:
            return "[图片中未识别到文字内容]"
    except Exception as e:
        return f"[错误] 图片识别失败: {str(e)}"
    finally:
        for f in temp_files:
            if os.path.exists(f):
                try:
                    os.remove(f)
                except:
                    pass

def parse_video(file_path: str) -> str:
    """解析视频（5秒采样+OCR识别）"""
    temp_files = []
    try:
        import cv2
        import moviepy.editor as mp
        
        video = mp.VideoFileClip(file_path)
        sample_interval = 5
        last_frame_text = ""
        content = []
        valid_frames = 0
        
        logger.info(f"视频时长: {video.duration:.1f}秒，开始5秒间隔采样识别...")
        
        reader = get_ocr_reader()
        
        for t in range(0, int(video.duration), sample_interval):
            try:
                frame = video.get_frame(t)
                temp_dir = tempfile.gettempdir()
                frame_path = os.path.join(temp_dir, f"temp_frame_{t}.jpg")
                cv2.imwrite(frame_path, frame)
                temp_files.append(frame_path)
                
                compressed_frame = compress_image(frame_path)
                if compressed_frame != frame_path:
                    temp_files.append(compressed_frame)
                
                result = reader.readtext(compressed_frame, detail=0, paragraph=True)
                current_text = "\n".join(result).strip()
                
                if current_text and current_text != last_frame_text:
                    content.append(f"【{t}秒帧内容】: {current_text}")
                    last_frame_text = current_text
                    valid_frames += 1
            except Exception as e:
                logger.warning(f"处理第{t}秒帧失败: {e}")
                continue
        
        video.close()
        
        if content:
            logger.info(f"视频识别完成，有效帧数量: {valid_frames}")
            return "\n\n".join(content)
        else:
            return "[视频中未识别到文字内容]"
    except ImportError:
        return "[错误] 视频解析库未安装，请运行: pip install opencv-python moviepy"
    except Exception as e:
        return f"[错误] 视频解析失败: {str(e)}"
    finally:
        for f in temp_files:
            if os.path.exists(f):
                try:
                    os.remove(f)
                except:
                    pass

def encode_image_to_base64(file_path: str) -> str:
    """将图片编码为base64"""
    try:
        with open(file_path, 'rb') as f:
            return base64.b64encode(f.read()).decode('utf-8')
    except Exception as e:
        logger.error(f"编码图片失败: {e}")
        return ""

def get_file_type(filename: str) -> str:
    """获取文件扩展名"""
    ext = filename.lower().split('.')[-1] if '.' in filename else ''
    return ext

def parse_file(file_path: str, filename: str) -> Dict[str, Any]:
    """解析文件主函数"""
    file_type = get_file_type(filename)
    
    if file_type not in SUPPORTED_FILE_TYPES:
        return {
            "success": False,
            "content": "",
            "error": f"不支持的文件类型: {file_type}",
            "file_type": file_type
        }
    
    file_info = SUPPORTED_FILE_TYPES[file_type]
    
    if not file_info["parseable"]:
        note = file_info.get("note", "")
        return {
            "success": False,
            "content": "",
            "error": f"该文件类型暂不支持解析。{note}",
            "file_type": file_type
        }
    
    try:
        content = ""
        need_ocr = file_info.get("need_ocr", False)
        
        if file_type == "txt":
            content = parse_txt(file_path)
        elif file_type == "docx":
            content = parse_docx(file_path)
        elif file_type == "pdf":
            content = parse_pdf(file_path)
        elif file_type in ["png", "jpg", "jpeg", "bmp"]:
            content = parse_image(file_path)
        elif file_type in ["mp4", "avi", "mov"]:
            content = parse_video(file_path)
        
        if content.startswith("[错误]"):
            return {
                "success": False,
                "content": "",
                "error": content,
                "file_type": file_type
            }
        
        return {
            "success": True,
            "content": content,
            "file_type": file_type,
            "need_ocr": need_ocr,
            "image_base64": encode_image_to_base64(file_path) if file_type in ["png", "jpg", "jpeg", "bmp"] else None
        }
    except Exception as e:
        logger.error(f"解析文件失败: {e}")
        return {
            "success": False,
            "content": "",
            "error": f"解析文件时发生错误: {str(e)}",
            "file_type": file_type
        }

def get_supported_types() -> Dict[str, Dict]:
    """获取支持的文件类型"""
    return SUPPORTED_FILE_TYPES

# OCR延迟加载：不在模块导入时初始化，改为首次使用时初始化
# init_ocr_reader() 在 get_ocr_reader() 中按需调用
