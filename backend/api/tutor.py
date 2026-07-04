"""
智能辅导API - 对接TutorAgent
支持多模态答疑增强：异步后台生成配套资源 + SSE通知前端
"""
import logging
import re
import json
import threading
from fastapi import APIRouter, Depends, Request, BackgroundTasks
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional, List, Dict
from backend.api.auth import get_current_user
from backend.agents.orchestrator import orchestrator
from backend.db.mysql import get_or_create_profile, save_learning_record, save_chat_message, save_generated_resource
from backend.core.safety import safety_checker

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/tutor", tags=["智能辅导"])

from backend.core.rate_limiter import limiter


def _get_language_from_profile(profile: dict) -> str:
    interests = profile.get("interests", [])
    if isinstance(interests, list):
        for interest in interests:
            interest_str = str(interest).lower()
            if "python" in interest_str:
                return "python"
            if "java" in interest_str and "javascript" not in interest_str:
                return "java"
            if "c++" in interest_str or "cpp" in interest_str:
                return "cpp"
            if "javascript" in interest_str or "js" in interest_str:
                return "javascript"
    return "python"


# 多模态增强：检测问题是否适合生成图解/动画
MULTIMODAL_KEYWORDS = {
    "mindmap": [
        "体系", "框架", "分类", "组成", "结构图", "关系", "对比", "区别", "异同",
        "包含哪些", "有哪些类型", "分类体系", "知识体系", "思维导图"
    ],
    "video": [
        "过程", "流程", "步骤", "演示", "动画", "怎么运行", "执行过程", "排序",
        "搜索", "遍历", "算法流程", "工作原理", "运行机制", "动态", "变化过程",
        "数据结构操作", "插入", "删除", "入栈", "出栈"
    ],
    "code": [
        "代码", "编程", "实现", "程序", "写一个", "编写", "怎么写", "示例代码",
        "代码实现", "编程实现", "如何实现"
    ]
}


def _detect_multimodal_needs(question: str) -> List[dict]:
    """检测问题是否需要多模态增强，返回需要生成的资源类型列表"""
    needs = []
    question_lower = question.lower()

    for resource_type, keywords in MULTIMODAL_KEYWORDS.items():
        match_count = sum(1 for kw in keywords if kw in question_lower)
        if match_count >= 1:
            needs.append({
                "type": resource_type,
                "match_count": match_count,
                "priority": match_count
            })

    # 按匹配度排序，最多返回2个
    needs.sort(key=lambda x: x["priority"], reverse=True)
    return needs[:2]


def _generate_multimodal_resource_sync(user_id: str, question: str, resource_type: str, profile: dict, prefer_model: str = None) -> Optional[Dict]:
    """同步生成单个多模态资源"""
    try:
        task = {
            "topic": question,
            "requirements": f"基于学生提问生成配套{resource_type}资源，帮助学生更好理解"
        }

        result = orchestrator.execute_single(
            agent_name=f"{resource_type}_agent",
            task=task,
            profile=profile,
            use_rag=True,
            prefer_model=prefer_model
        )

        if result.get("success"):
            content = result["data"].get("content", "")
            safety_result = safety_checker.full_check(content, question)

            resource_id = save_generated_resource(
                user_id=user_id,
                resource_type=resource_type,
                title=f"{question[:30]} - {'思维导图' if resource_type == 'mindmap' else '教学动画' if resource_type == 'video' else '代码示例'}",
                topic=question,
                content=safety_result["content"],
                agent_name=f"{resource_type}_agent",
                profile_snapshot=profile,
                model_used=result.get("model")
            )

            return {
                "id": resource_id,
                "type": resource_type,
                "title": f"{'思维导图' if resource_type == 'mindmap' else '教学动画' if resource_type == 'video' else '代码示例'}",
                "description": _get_resource_description(resource_type, question)
            }
    except Exception as e:
        logger.error(f"多模态资源生成失败 ({resource_type}): {e}")
    return None


def _background_generate_multimodal(user_id: str, question: str, needs: List[dict], profile: dict, prefer_model: str = None):
    """后台线程：异步生成多模态资源"""
    resources = []
    for need in needs:
        res = _generate_multimodal_resource_sync(
            user_id=user_id,
            question=question,
            resource_type=need["type"],
            profile=profile,
            prefer_model=prefer_model
        )
        if res:
            resources.append(res)
            logger.info(f"多模态增强: 为问题 '{question[:30]}' 生成 {need['type']} 资源 (id={res['id']})")

    # 保存通知到内存缓存，供前端轮询获取
    if resources:
        _multimodal_notifications.setdefault(user_id, []).extend(resources)
        # 只保留最近10条通知
        _multimodal_notifications[user_id] = _multimodal_notifications[user_id][-10:]


def _get_resource_description(resource_type: str, question: str) -> str:
    """获取资源描述"""
    if resource_type == "mindmap":
        return f"关于「{question[:20]}」的知识结构思维导图"
    elif resource_type == "video":
        return f"「{question[:20]}」的动态演示动画"
    elif resource_type == "code":
        return f"「{question[:20]}」的代码实现示例"
    return ""


# 多模态资源通知缓存（内存，user_id -> List[resource_info]）
_multimodal_notifications: Dict[str, List[dict]] = {}


class TutorAskRequest(BaseModel):
    user_id: Optional[str] = None
    question: str
    use_rag: bool = True
    model: Optional[str] = None
    session_id: Optional[str] = None


@router.post("/ask")
@limiter.limit("15/minute")
def tutor_ask(request: Request, req: TutorAskRequest, background_tasks: BackgroundTasks, current_user: dict = Depends(get_current_user)):
    """智能辅导问答（非流式）- 多模态资源异步后台生成"""
    req.user_id = req.user_id or current_user["user_id"]
    try:
        profile_record = get_or_create_profile(req.user_id)
        profile = profile_record.get("profile_data", {})

        task = {
            "topic": req.question,
            "requirements": "请用引导式教学方式回答",
            "language": _get_language_from_profile(profile)
        }

        result = orchestrator.execute_single(
            agent_name="tutor_agent",
            task=task,
            profile=profile,
            use_rag=req.use_rag,
            prefer_model=req.model
        )

        if result.get("success"):
            content = result["data"].get("content", "")
            safety_result = safety_checker.full_check(content, req.question)

            # 多模态答疑增强：检测需求，异步后台生成
            multimodal_needs = _detect_multimodal_needs(req.question)
            pending_multimodal = []
            if multimodal_needs:
                for need in multimodal_needs:
                    pending_multimodal.append({
                        "type": need["type"],
                        "title": f"{'思维导图' if need['type'] == 'mindmap' else '教学动画' if need['type'] == 'video' else '代码示例'}",
                        "status": "generating"
                    })
                # 后台异步生成
                profile_copy = dict(profile)
                background_tasks.add_task(
                    _background_generate_multimodal,
                    req.user_id, req.question, multimodal_needs, profile_copy, req.model
                )

            # 记录学习行为
            save_learning_record(
                user_id=req.user_id,
                activity_type="qa",
                detail={"question": req.question[:200], "source": "tutor"}
            )

            # 触发画像自动更新
            try:
                from backend.core.profile_updater import on_learning_event
                on_learning_event(req.user_id, "tutor_chat", {
                    "question": req.question[:200],
                    "topic": req.question[:50]
                })
            except Exception:
                pass

            return {
                "code": 1000,
                "message": "成功",
                "data": {
                    "content": safety_result["content"],
                    "question": req.question,
                    "agent": "tutor_agent",
                    "model": result.get("model"),
                    "pending_multimodal": pending_multimodal
                }
            }
        else:
            return {"code": 2000, "message": result.get("error", "辅导失败"), "data": {}}
    except Exception as e:
        logger.error(f"智能辅导失败: {e}")
        return {"code": 2000, "message": f"辅导失败: {str(e)}", "data": {}}


@router.get("/multimodal-notifications")
def get_multimodal_notifications(current_user: dict = Depends(get_current_user)):
    """获取多模态资源生成完成通知（前端轮询）"""
    user_id = current_user["user_id"]
    notifications = _multimodal_notifications.pop(user_id, [])
    return {
        "code": 1000,
        "message": "成功",
        "data": {
            "notifications": notifications
        }
    }


@router.post("/ask/stream")
async def tutor_ask_stream(request: TutorAskRequest, background_tasks: BackgroundTasks, current_user: dict = Depends(get_current_user)):
    """智能辅导问答（SSE流式）- 多模态资源异步后台生成"""
    import asyncio
    loop = asyncio.get_running_loop()

    request.user_id = request.user_id or current_user["user_id"]
    profile_record = await loop.run_in_executor(None, lambda: get_or_create_profile(request.user_id))
    profile = profile_record.get("profile_data", {})

    task = {
        "topic": request.question,
        "requirements": "请用引导式教学方式回答",
        "language": _get_language_from_profile(profile)
    }

    # 检测多模态需求，在流式完成后异步生成
    multimodal_needs = _detect_multimodal_needs(request.question)
    if multimodal_needs:
        profile_copy = dict(profile)
        background_tasks.add_task(
            _background_generate_multimodal,
            request.user_id, request.question, multimodal_needs, profile_copy, request.model
        )

    async def event_stream():
        full_content = ""
        # 使用 asyncio.Queue 将同步生成器的输出传递到异步上下文
        queue = asyncio.Queue()
        stream_loop = asyncio.get_running_loop()

        def _run_sync_stream():
            try:
                for chunk in orchestrator.execute_agent_stream(
                    agent_name="tutor_agent",
                    task=task,
                    profile=profile,
                    use_rag=request.use_rag,
                    prefer_model=request.model
                ):
                    stream_loop.call_soon_threadsafe(
                        queue.put_nowait, chunk
                    )
            except Exception as e:
                stream_loop.call_soon_threadsafe(
                    queue.put_nowait, f"__STREAM_ERROR__:{str(e)}"
                )
            finally:
                stream_loop.call_soon_threadsafe(
                    queue.put_nowait, None
                )

        from concurrent.futures import ThreadPoolExecutor
        executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="tutor_stream")
        executor.submit(_run_sync_stream)

        while True:
            chunk = await queue.get()
            if chunk is None:
                break
            if isinstance(chunk, str) and chunk.startswith("__STREAM_ERROR__:"):
                error_msg = chunk[len("__STREAM_ERROR__:"):]
                data = json.dumps({"error": error_msg, "done": True, "type": "error"}, ensure_ascii=False)
                yield f"event: error\ndata: {data}\n\n"
                break
            full_content += chunk
            data = {"content": chunk, "done": False}
            yield f"data: {json.dumps(data, ensure_ascii=False)}\n\n"

        # 如果有异步生成的多模态资源，在流末尾通知前端
        if multimodal_needs:
            pending = [{"type": n["type"], "status": "generating"} for n in multimodal_needs]
            data = {"content": "", "done": False, "multimodal_pending": pending}
            yield f"data: {json.dumps(data, ensure_ascii=False)}\n\n"

        # 记录学习行为
        try:
            await loop.run_in_executor(None, lambda: save_learning_record(
                user_id=request.user_id,
                activity_type="qa",
                detail={"question": request.question[:200], "source": "tutor_stream"}
            ))
        except:
            pass

        # 触发画像自动更新
        try:
            from backend.core.profile_updater import on_learning_event
            await loop.run_in_executor(None, lambda: on_learning_event(request.user_id, "tutor_chat", {
                "question": request.question[:200],
                "topic": request.question[:50]
            }))
        except:
            pass

        # 保存对话消息到数据库
        if request.session_id:
            try:
                await loop.run_in_executor(None, lambda: save_chat_message(request.session_id, "user", request.question))
                await loop.run_in_executor(None, lambda: save_chat_message(request.session_id, "assistant", full_content))
            except Exception as e:
                logger.error(f"保存辅导对话消息失败: {e}")

        yield f"data: {json.dumps({'content': '', 'done': True, 'model': 'tutor_agent'}, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"}
    )
