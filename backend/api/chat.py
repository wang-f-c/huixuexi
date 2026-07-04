"""
对话接口 - 核心对话功能，支持流式输出、历史记录和文件解析
"""
from fastapi import APIRouter, HTTPException, UploadFile, File, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional, List, Any
from backend.core.model import get_model_response, get_model_stream, get_model_stream_async, model_manager, SYSTEM_PROMPT
from backend.core.rag import rag_manager
from backend.core.file_parser import parse_file, get_supported_types
from backend.db.mysql import (
    create_chat_session, get_chat_sessions, delete_chat_session,
    save_chat_message, get_chat_messages, update_session_title
)
from backend.api.auth import get_current_user
from backend.config.settings import UPLOAD_DIR
import uuid
import json
import os

router = APIRouter(prefix="/chat", tags=["对话"])

ALLOWED_DOWNLOAD_DIRS = [UPLOAD_DIR]

def _safe_file_path(filename: str, base_dir: str) -> Optional[str]:
    real_base = os.path.realpath(base_dir)
    real_path = os.path.realpath(os.path.join(base_dir, filename))
    if not real_path.startswith(real_base):
        return None
    if '..' in filename or filename.startswith('/') or filename.startswith('\\'):
        return None
    return real_path

WELCOME_MESSAGE = """同学你好！我是你的AI学习辅导助手，专门帮助你进行课程学习和知识掌握。

我可以帮助你：
- 📚 **知识讲解**：用通俗易懂的语言解释课程知识点
- 📝 **学习资料**：生成个性化的文档、思维导图、练习题、代码案例
- 💡 **智能辅导**：遇到问题随时提问，我会引导你理解而非直接给答案
- 🎯 **学习路径**：根据你的情况规划个性化学习步骤
- 📊 **学习评估**：跟踪学习效果，提供改进建议
- 📎 **文件解析**：支持上传Word、PDF、TXT、图片等文件

请问今天想学习什么内容呢？"""

CLARIFICATION_PROMPT = """
在回答完同学的问题后，如果需求不够明确，请主动提问澄清：
1. 学习目标：你想达到什么学习目标？
2. 知识基础：你目前对这个主题了解多少？
3. 学习方式：你偏好哪种学习方式（阅读、练习、视频等）？
4. 难度偏好：希望从基础开始还是直接深入？
5. 时间安排：你计划花多少时间学习？

请用友好的方式提问，不要一次性问太多问题，最多问2-3个关键问题。
"""

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    use_rag: bool = True
    model: Optional[str] = None
    file_context: Optional[str] = None
    file_info: Optional[dict] = None

class ChatResponse(BaseModel):
    code: int
    message: str
    data: Any = {}

@router.get("/welcome")
def get_welcome():
    return {
        "code": 1000,
        "message": "成功",
        "data": {
            "welcome_message": WELCOME_MESSAGE
        }
    }

@router.get("/sessions")
def list_sessions(current_user: dict = Depends(get_current_user)):
    sessions = get_chat_sessions()
    return {
        "code": 1000,
        "message": "成功",
        "data": {
            "sessions": sessions
        }
    }

@router.post("/session")
def create_session_api(body: dict = None):
    import uuid
    session_id = str(uuid.uuid4())
    title = None
    if body and isinstance(body, dict):
        title = body.get("title")
    create_chat_session(session_id, title)
    return {
        "code": 1000,
        "message": "会话已创建",
        "data": {
            "session_id": session_id
        }
    }

@router.delete("/session/{session_id}")
def delete_session(session_id: str):
    delete_chat_session(session_id)
    return {
        "code": 1000,
        "message": "会话已删除",
        "data": {}
    }

@router.get("/history/{session_id}")
def get_history(session_id: str, current_user: dict = Depends(get_current_user)):
    messages = get_chat_messages(session_id)
    return {
        "code": 1000,
        "message": "成功",
        "data": {
            "messages": messages
        }
    }

@router.get("/latest-session")
def get_latest_session():
    sessions = get_chat_sessions(1)
    if sessions:
        return {
            "code": 1000,
            "message": "成功",
            "data": {
                "session": sessions[0]
            }
        }
    return {
        "code": 1000,
        "message": "成功",
        "data": {
            "session": None
        }
    }

@router.get("/supported-files")
def get_supported_file_types():
    return {
        "code": 1000,
        "message": "成功",
        "data": {
            "supported_types": get_supported_types()
        }
    }

@router.post("/upload")
async def upload_chat_file(file: UploadFile = File(...)):
    try:
        os.makedirs(UPLOAD_DIR, exist_ok=True)
        file_id = str(uuid.uuid4())
        saved_filename = f"{file_id}_{file.filename}"
        file_path = os.path.join(UPLOAD_DIR, saved_filename)
        
        content = await file.read()
        file_size = len(content)
        with open(file_path, 'wb') as f:
            f.write(content)
        
        result = parse_file(file_path, file.filename)
        
        if not result["success"]:
            os.remove(file_path)
            return {
                "code": 3000,
                "message": result["error"],
                "data": {}
            }
        
        return {
            "code": 1000,
            "message": "文件解析成功",
            "data": {
                "file_id": file_id,
                "filename": file.filename,
                "saved_filename": saved_filename,
                "file_type": result["file_type"],
                "file_size": file_size,
                "content": result["content"],
                "need_ocr": result.get("need_ocr", False),
                "image_base64": result.get("image_base64")
            }
        }
    except Exception as e:
        return {
            "code": 3000,
            "message": f"文件上传失败: {str(e)}",
            "data": {}
        }

@router.get("/file/{filename}")
def download_chat_file(filename: str):
    safe_path = _safe_file_path(filename, UPLOAD_DIR)
    if not safe_path or not os.path.exists(safe_path):
        return {
            "code": 3003,
            "message": "文件不存在或路径不合法",
            "data": {}
        }
    from fastapi.responses import FileResponse
    return FileResponse(
        path=safe_path,
        filename=filename.split('_', 1)[-1] if '_' in filename else filename
    )

@router.post("/message", response_model=ChatResponse)
def chat_message(request: ChatRequest):
    try:
        session_id = request.session_id or str(uuid.uuid4())
        
        create_chat_session(session_id)
        
        history_messages = get_chat_messages(session_id)
        chat_history = []
        for msg in history_messages[-10:]:
            role = msg.get("role", "user")
            if role in ("user", "assistant"):
                chat_history.append({"role": role, "content": msg.get("content", "")})
        
        prompt = request.message
        if request.file_context:
            prompt = f"[文件内容]\n{request.file_context}\n\n[用户问题]\n{request.message}"
        
        if request.use_rag:
            rag_results = rag_manager.retrieve(request.message)
            context_str = rag_manager.format_context(rag_results)
            if context_str:
                prompt = rag_manager.build_prompt_with_context(request.message, context_str)
        
        enhanced_system_prompt = SYSTEM_PROMPT + CLARIFICATION_PROMPT
        
        result = get_model_response(
            prompt=prompt,
            system_prompt=enhanced_system_prompt,
            prefer_model=request.model,
            history=chat_history
        )
        
        if not result.get("success"):
            return ChatResponse(
                code=result.get("code", 2000),
                message=result.get("error", "模型调用失败"),
                data={"session_id": session_id}
            )
        
        save_chat_message(session_id, "user", request.message)
        save_chat_message(session_id, "assistant", result["content"], result.get("model"))
        
        if request.message and len(request.message) > 0:
            title = request.message[:50] + ("..." if len(request.message) > 50 else "")
            update_session_title(session_id, title)
        
        return ChatResponse(
            code=1000,
            message="成功",
            data={
                "session_id": session_id,
                "response": result["content"],
                "model": result.get("model"),
                "fallback": result.get("fallback", False)
            }
        )
    except Exception as e:
        return ChatResponse(
            code=2000,
            message=f"对话处理失败: {str(e)}",
            data={}
        )

@router.post("/stream")
async def chat_stream(request: ChatRequest):
    import asyncio
    loop = asyncio.get_running_loop()

    session_id = request.session_id or str(uuid.uuid4())

    await loop.run_in_executor(None, lambda: create_chat_session(session_id))

    history_messages = await loop.run_in_executor(None, lambda: get_chat_messages(session_id))
    chat_history = []
    for msg in history_messages[-10:]:
        role = msg.get("role", "user")
        if role in ("user", "assistant"):
            chat_history.append({"role": role, "content": msg.get("content", "")})

    prompt = request.message
    file_content_prompt = ""

    if request.file_context:
        file_content = request.file_context
        if len(file_content) > 4000:
            last_period = file_content[:4000].rfind('。')
            last_newline = file_content[:4000].rfind('\n')
            cut_pos = max(last_period, last_newline, 3000)
            file_content = file_content[:cut_pos] + "...(内容过长已截断)"
        file_content_prompt = f"""
【用户上传的文件内容】
{file_content}

请基于以上文件内容回答用户的问题。如果文件内容与问题相关，请详细分析文件内容并给出专业回答。
"""

    if request.use_rag:
        rag_results = await loop.run_in_executor(None, lambda: rag_manager.retrieve(request.message))
        context_str = rag_manager.format_context(rag_results)
        if context_str:
            prompt = f"{file_content_prompt}\n【知识库相关内容】\n{context_str}\n\n【用户问题】\n{request.message}"
        elif file_content_prompt:
            prompt = f"{file_content_prompt}\n【用户问题】\n{request.message}"
    elif file_content_prompt:
        prompt = f"{file_content_prompt}\n【用户问题】\n{request.message}"

    await loop.run_in_executor(None, lambda: save_chat_message(session_id, "user", request.message, file_info=request.file_info))

    if request.message and len(request.message) > 0:
        title = request.message[:50] + ("..." if len(request.message) > 50 else "")
        await loop.run_in_executor(None, lambda: update_session_title(session_id, title))
    
    enhanced_system_prompt = SYSTEM_PROMPT + CLARIFICATION_PROMPT
    
    async def generate():
        full_content = ""
        model_used = request.model or model_manager.current_model
        
        try:
            async for chunk in get_model_stream_async(prompt, enhanced_system_prompt, request.model, history=chat_history):
                if chunk.startswith("__STREAM_ERROR__:"):
                    error_msg = chunk[len("__STREAM_ERROR__:"):]
                    error_data = json.dumps({"error": error_msg, "done": True, "type": "error"}, ensure_ascii=False)
                    yield f"event: error\ndata: {error_data}\n\n"
                    return
                
                full_content += chunk
                data = json.dumps({"content": chunk, "done": False}, ensure_ascii=False)
                yield f"data: {data}\n\n"
            
            await loop.run_in_executor(None, lambda: save_chat_message(session_id, "assistant", full_content, model_used))
            
            data = json.dumps({
                "content": "", 
                "done": True, 
                "session_id": session_id,
                "model": model_used
            }, ensure_ascii=False)
            yield f"data: {data}\n\n"
        except Exception as e:
            error_data = json.dumps({"error": str(e), "done": True, "type": "error"}, ensure_ascii=False)
            yield f"event: error\ndata: {error_data}\n\n"
    
    return StreamingResponse(
        generate(), 
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )

@router.post("/clear", response_model=ChatResponse)
def clear_chat(session_id: str):
    from backend.db.redis_cache import clear_chat_context
    clear_chat_context(session_id)
    return ChatResponse(
        code=1000,
        message="会话已清空",
        data={"session_id": session_id}
    )

@router.get("/model/status", response_model=ChatResponse)
def get_model_status():
    status = model_manager.get_status()
    return ChatResponse(
        code=1000,
        message="成功",
        data=status
    )
