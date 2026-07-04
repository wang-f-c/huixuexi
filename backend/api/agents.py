"""
多智能体资源生成API - 协同生成多种个性化学习资源
支持异步任务模式、进度追踪、SSE流式推送
"""
import json
import asyncio
import logging
from fastapi import APIRouter, BackgroundTasks, Depends, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from backend.api.auth import get_current_user
from backend.agents.orchestrator import orchestrator
from backend.core.task_manager import task_manager, TaskStatus
from backend.db.mysql import (
    get_or_create_profile, save_generated_resource,
    get_generated_resources, get_resource_by_id, delete_resource,
    create_learning_path, get_learning_paths, get_learning_nodes,
    update_node_status, save_learning_record, get_learning_records,
    update_node_resource_ids, delete_learning_path, MySQLManager,
    update_path_status, update_node_info,
    toggle_resource_favorite, is_resource_favorited,
    get_favorite_resources, get_user_favorite_ids
)
from backend.core.safety import safety_checker

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/agents", tags=["多智能体系统"])

from backend.core.rate_limiter import limiter


def _generate_node_resources(path_id: int, nodes: list, user_id: str, topic: str):
    """
    为学习路径的每个节点生成多种关联资源（同步，在后台线程中调用）
    根据用户画像动态选择编程语言，为每个节点生成quiz和document两种资源
    """
    import threading

    def _worker():
        try:
            from backend.db.mysql import get_learning_nodes
            profile_record = get_or_create_profile(user_id)
            profile = profile_record.get("profile_data", {})

            interests = profile.get("interests", [])
            language = "python"
            if isinstance(interests, list):
                for interest in interests:
                    interest_str = str(interest).lower()
                    if "java" in interest_str and "javascript" not in interest_str:
                        language = "java"
                        break
                    elif "c++" in interest_str or "cpp" in interest_str:
                        language = "cpp"
                        break

            db_nodes = get_learning_nodes(path_id)
            for i, db_node in enumerate(db_nodes):
                try:
                    node_id = db_node["id"]
                    node_topic = nodes[i].get("knowledge_point", topic) if i < len(nodes) else topic

                    resource_ids = []
                    for agent_name in ["quiz_agent", "document_agent"]:
                        try:
                            task = {
                                "topic": node_topic,
                                "requirements": f"针对学习路径节点「{node_topic}」生成学习资源",
                                "language": language
                            }
                            result = orchestrator.execute_single(agent_name, task, profile, use_rag=True)
                            if result.get("success"):
                                content = result["data"].get("content", "")
                                safety_result = safety_checker.full_check(content, node_topic)
                                resource_type = agent_name.replace("_agent", "")
                                rid = save_generated_resource(
                                    user_id=user_id,
                                    resource_type=resource_type,
                                    title=f"{node_topic} - {'练习题' if agent_name == 'quiz_agent' else '学习文档'}",
                                    topic=node_topic,
                                    content=safety_result["content"],
                                    agent_name=agent_name,
                                    profile_snapshot=profile
                                )
                                if rid:
                                    resource_ids.append(rid)
                        except Exception as e:
                            logger.error(f"节点{node_id}的{agent_name}资源生成失败: {e}")

                    if resource_ids:
                        existing_ids = db_node.get("resource_ids", "[]")
                        try:
                            existing_list = json.loads(existing_ids) if isinstance(existing_ids, str) else (existing_ids or [])
                        except (json.JSONDecodeError, TypeError):
                            existing_list = []
                        all_ids = existing_list + resource_ids
                        update_node_resource_ids(node_id, all_ids)

                except Exception as e:
                    logger.error(f"节点{node_id}资源生成失败: {e}")
        except Exception as e:
            logger.error(f"路径{path_id}资源生成后台任务失败: {e}")

    t = threading.Thread(target=_worker, daemon=True)
    t.start()


class ResourceGenerateRequest(BaseModel):
    topic: str
    task_type: str = "full_resource"  # full_resource/document/mindmap/quiz/code/video/reading
    user_id: Optional[str] = None
    requirements: Optional[str] = None
    language: Optional[str] = "java"
    model: Optional[str] = None
    collaboration_mode: Optional[str] = None  # None/"planned" 使用协作链路模式


class SingleAgentRequest(BaseModel):
    agent_name: str
    topic: str
    user_id: Optional[str] = None
    requirements: Optional[str] = None
    language: Optional[str] = "java"
    model: Optional[str] = None


class LearningPathRequest(BaseModel):
    user_id: Optional[str] = None
    topic: str
    description: Optional[str] = None


class NodeStatusRequest(BaseModel):
    node_id: int
    status: str  # pending/in_progress/completed
    mastery_level: Optional[float] = None
    user_id: Optional[str] = None


class LearningRecordRequest(BaseModel):
    user_id: Optional[str] = None
    activity_type: str  # study/quiz/practice/qa
    duration_seconds: int = 0
    score: Optional[float] = None
    detail: Optional[Dict[str, Any]] = None
    node_id: Optional[int] = None


class PathStatusRequest(BaseModel):
    path_id: int
    status: str  # active/paused/completed


class NodeInfoRequest(BaseModel):
    node_id: int
    title: Optional[str] = None
    knowledge_point: Optional[str] = None
    estimated_minutes: Optional[int] = None
    resource_ids: Optional[str] = None


class FavoriteToggleRequest(BaseModel):
    resource_id: int


@router.get("/list")
def list_agents():
    """获取所有智能体信息"""
    return {
        "code": 1000,
        "message": "成功",
        "data": {
            "agents": orchestrator.get_all_agents_info(),
            "total": len(orchestrator.agents)
        }
    }


@router.post("/generate")
@limiter.limit("10/minute")
def generate_resources(request: Request, req: ResourceGenerateRequest, current_user: dict = Depends(get_current_user)):
    """协同生成多种个性化资源"""
    req.user_id = req.user_id or current_user["user_id"]
    try:
        # 获取学生画像
        profile_record = get_or_create_profile(req.user_id)
        profile = profile_record.get("profile_data", {})

        # 构建任务
        task = {
            "topic": req.topic,
            "requirements": req.requirements or "",
            "language": req.language
        }

        # 协同执行
        if req.collaboration_mode == "planned":
            import asyncio
            loop = asyncio.new_event_loop()
            try:
                result = loop.run_until_complete(
                    orchestrator.execute_with_plan(
                        task_type=req.task_type,
                        task=task,
                        profile=profile,
                        prefer_model=req.model
                    )
                )
            finally:
                loop.close()
        else:
            result = orchestrator.execute_collaborative(
                task_type=req.task_type,
                task=task,
                profile=profile,
                prefer_model=req.model
            )

        # 保存生成的资源
        saved_resources = []
        for agent_name, agent_result in result.get("results", {}).items():
            if agent_result.get("success"):
                data = agent_result.get("data", {})
                content = data.get("content", "")

                # 安全检查
                safety_result = safety_checker.full_check(content, req.topic)

                resource_id = save_generated_resource(
                    user_id=req.user_id,
                    resource_type=agent_result.get("resource_type", agent_name),
                    title=f"{req.topic} - {agent_result.get('resource_type', agent_name)}",
                    topic=req.topic,
                    content=safety_result["content"],
                    agent_name=agent_name,
                    profile_snapshot=profile,
                    model_used=agent_result.get("model")
                )
                saved_resources.append({
                    "resource_id": resource_id,
                    "resource_type": agent_result.get("resource_type", agent_name),
                    "agent_name": agent_name,
                    "confidence": safety_result["confidence"]
                })

        return {
            "code": 1000,
            "message": f"协同生成完成，{result['success_agents']}/{result['total_agents']} 个智能体成功",
            "data": {
                "task_type": req.task_type,
                "topic": req.topic,
                "total_agents": result["total_agents"],
                "success_agents": result["success_agents"],
                "resources": saved_resources,
                "errors": result.get("errors")
            }
        }
    except Exception as e:
        logger.error(f"资源生成失败: {e}")
        return {
            "code": 2000,
            "message": f"资源生成失败: {str(e)}",
            "data": {}
        }


@router.post("/generate-single")
def generate_single_resource(request: SingleAgentRequest, current_user: dict = Depends(get_current_user)):
    """单智能体生成资源"""
    request.user_id = request.user_id or current_user["user_id"]
    try:
        profile_record = get_or_create_profile(request.user_id)
        profile = profile_record.get("profile_data", {})

        task = {
            "topic": request.topic,
            "requirements": request.requirements or "",
            "language": request.language
        }

        result = orchestrator.execute_single(
            agent_name=request.agent_name,
            task=task,
            profile=profile,
            prefer_model=request.model
        )

        if result.get("success"):
            content = result["data"].get("content", "")
            resource_type = result.get("resource_type", request.agent_name)

            # quiz/mindmap 等结构化 JSON 资源跳过 safety_checker 的内容修改
            # （filter_sensitive 替换字符、add_source_annotation 追加 --- 标注会破坏 JSON 结构）
            # 仅执行防幻觉检查获取 confidence
            if resource_type in ("quiz", "mindmap"):
                hallucination_result = safety_checker.check_hallucination(content, [])
                confidence = hallucination_result.get("confidence", 0.5)
                final_content = content
            else:
                safety_result = safety_checker.full_check(content, request.topic)
                final_content = safety_result["content"]
                confidence = safety_result["confidence"]

            resource_id = save_generated_resource(
                user_id=request.user_id,
                resource_type=resource_type,
                title=f"{request.topic} - {resource_type}",
                topic=request.topic,
                content=final_content,
                agent_name=request.agent_name,
                profile_snapshot=profile,
                model_used=result.get("model")
            )

            return {
                "code": 1000,
                "message": "资源生成成功",
                "data": {
                    "resource_id": resource_id,
                    "content": final_content,
                    "resource_type": resource_type,
                    "agent_name": request.agent_name,
                    "confidence": confidence,
                    "quiz_data": result["data"].get("quiz_data"),
                    "mindmap_data": result["data"].get("mindmap_data")
                }
            }

        return {
            "code": 2000,
            "message": result.get("error", "生成失败"),
            "data": {}
        }
    except Exception as e:
        return {
            "code": 2000,
            "message": f"资源生成失败: {str(e)}",
            "data": {}
        }


@router.post("/generate-stream")
@limiter.limit("10/minute")
async def generate_stream(request: Request, req: SingleAgentRequest, current_user: dict = Depends(get_current_user)):
    """流式生成资源"""
    req.user_id = req.user_id or current_user["user_id"]
    try:
        profile_record = get_or_create_profile(req.user_id)
        profile = profile_record.get("profile_data", {})

        task = {
            "topic": req.topic,
            "requirements": req.requirements or "",
            "language": req.language
        }

        async def generate():
            full_content = ""
            # 使用 asyncio.Queue 将同步生成器的输出传递到异步上下文
            queue = asyncio.Queue()
            loop = asyncio.get_running_loop()

            def _run_sync_stream():
                try:
                    for chunk in orchestrator.execute_agent_stream(
                        req.agent_name, task, profile, prefer_model=req.model
                    ):
                        loop.call_soon_threadsafe(
                            queue.put_nowait, chunk
                        )
                except Exception as e:
                    loop.call_soon_threadsafe(
                        queue.put_nowait, f"__STREAM_ERROR__:{str(e)}"
                    )
                finally:
                    loop.call_soon_threadsafe(
                        queue.put_nowait, None
                    )

            from concurrent.futures import ThreadPoolExecutor
            executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="stream_worker")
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
                data = json.dumps({"content": chunk, "done": False}, ensure_ascii=False)
                yield f"data: {data}\n\n"

            data = json.dumps({
                "content": "",
                "done": True,
                "agent_name": req.agent_name,
                "resource_type": req.agent_name
            }, ensure_ascii=False)
            yield f"data: {data}\n\n"

        return StreamingResponse(
            generate(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "Connection": "keep-alive"}
        )
    except Exception as e:
        return {
            "code": 2000,
            "message": f"流式生成失败: {str(e)}",
            "data": {}
        }


@router.get("/resources")
def list_resources(user_id: str = None, resource_type: str = None, page: int = 1, page_size: int = 10, current_user: dict = Depends(get_current_user)):
    """获取生成的资源列表（支持分页）"""
    try:
        offset = (page - 1) * page_size
        result = get_generated_resources(user_id, resource_type, limit=page_size, offset=offset)
        return {
            "code": 1000,
            "message": "成功",
            "data": {
                "resources": result["resources"],
                "total": result["total"],
                "page": page,
                "page_size": page_size,
                "total_pages": (result["total"] + page_size - 1) // page_size
            }
        }
    except Exception as e:
        return {
            "code": 4000,
            "message": f"获取资源列表失败: {str(e)}",
            "data": {}
        }


@router.post("/generate-collaborative")
@limiter.limit("5/minute")
def generate_collaborative(request: Request, req: ResourceGenerateRequest, current_user: dict = Depends(get_current_user)):
    """协作链路模式生成资源（Planner→执行→Review）"""
    req.user_id = req.user_id or current_user["user_id"]
    req.collaboration_mode = "planned"
    try:
        profile_record = get_or_create_profile(req.user_id)
        profile = profile_record.get("profile_data", {})

        task = {
            "topic": req.topic,
            "requirements": req.requirements or "",
            "language": req.language
        }

        import asyncio as _asyncio
        loop = _asyncio.new_event_loop()
        try:
            result = loop.run_until_complete(
                orchestrator.execute_with_plan(
                    task_type=req.task_type,
                    task=task,
                    profile=profile,
                    prefer_model=req.model
                )
            )
        finally:
            loop.close()

        # 保存生成的资源
        saved_resources = []
        for agent_name, agent_result in result.get("results", {}).items():
            if agent_result.get("success") and agent_name not in ["planner_agent", "review_agent"]:
                data = agent_result.get("data", {})
                content = data.get("content", "")
                safety_result = safety_checker.full_check(content, req.topic)

                resource_id = save_generated_resource(
                    user_id=req.user_id,
                    resource_type=agent_result.get("resource_type", agent_name),
                    title=f"{req.topic} - {agent_result.get('resource_type', agent_name)}",
                    topic=req.topic,
                    content=safety_result["content"],
                    agent_name=agent_name,
                    profile_snapshot=profile,
                    model_used=agent_result.get("model")
                )
                saved_resources.append({
                    "resource_id": resource_id,
                    "resource_type": agent_result.get("resource_type", agent_name),
                    "agent_name": agent_name,
                    "confidence": safety_result["confidence"]
                })

        # 获取审核结果
        review_result = result.get("results", {}).get("review_agent", {})
        review_data = review_result.get("data", {}).get("review", {}) if review_result.get("success") else {}

        return {
            "code": 1000,
            "message": f"协作链路生成完成，{result['success_agents']}/{result['total_agents']} 个智能体成功",
            "data": {
                "task_type": req.task_type,
                "topic": req.topic,
                "collaboration_mode": "planned",
                "total_agents": result["total_agents"],
                "success_agents": result["success_agents"],
                "resources": saved_resources,
                "review": {
                    "overall_score": review_data.get("overall_score"),
                    "overall_level": review_data.get("overall_level"),
                    "need_regenerate": review_data.get("need_regenerate", False),
                    "suggestions": review_data.get("suggestions", [])
                } if review_data else None,
                "errors": result.get("errors")
            }
        }
    except Exception as e:
        logger.error(f"协作链路生成失败: {e}")
        return {"code": 2000, "message": f"协作链路生成失败: {str(e)}", "data": {}}


@router.get("/tts/status")
def get_tts_status():
    """获取TTS语音合成服务状态"""
    try:
        from backend.core.tts import get_tts_status
        return {"code": 1000, "message": "成功", "data": get_tts_status()}
    except Exception as e:
        return {"code": 4000, "message": f"获取TTS状态失败: {str(e)}", "data": {}}


@router.get("/video/animation-types")
def get_animation_types():
    """获取支持的教学动画类型"""
    try:
        from backend.agents.video_agent import VideoAgent
        agent = VideoAgent()
        return {"code": 1000, "message": "成功", "data": agent.get_animation_types()}
    except Exception as e:
        return {"code": 4000, "message": f"获取动画类型失败: {str(e)}", "data": {}}


@router.get("/resources/{resource_id}")
def get_resource_detail(resource_id: int):
    """获取资源详情"""
    try:
        resource = get_resource_by_id(resource_id)
        if not resource:
            return {"code": 3003, "message": "资源不存在", "data": {}}
        return {"code": 1000, "message": "成功", "data": resource}
    except Exception as e:
        return {"code": 4000, "message": f"获取资源失败: {str(e)}", "data": {}}


@router.delete("/resources/{resource_id}")
def delete_resource_api(resource_id: int):
    """删除资源"""
    try:
        resource = get_resource_by_id(resource_id)
        if not resource:
            return {"code": 3003, "message": "资源不存在", "data": {}}
        success = delete_resource(resource_id)
        if success:
            return {"code": 1000, "message": "资源删除成功", "data": {}}
        return {"code": 4000, "message": "删除失败", "data": {}}
    except Exception as e:
        return {"code": 4000, "message": f"删除失败: {str(e)}", "data": {}}


# ========== 学习路径 API ==========

@router.post("/path/generate")
def generate_learning_path(request: LearningPathRequest, current_user: dict = Depends(get_current_user)):
    """生成学习路径"""
    request.user_id = request.user_id or current_user["user_id"]
    try:
        profile_record = get_or_create_profile(request.user_id)
        profile = profile_record.get("profile_data", {})

        # 使用编排智能体生成路径
        task = {
            "topic": request.topic,
            "requirements": """请根据学生的画像和课程主题，规划一个分阶段、分步骤的学习路径。
将学习内容划分为3-5个阶段，每个阶段包含2-4个学习节点，每个阶段有一个简洁有意义的阶段名称（如"基础入门"、"核心原理"、"实战应用"等）。
输出格式要求：用以下JSON格式输出（用```json和```包裹）：
```json
{
  "path_name": "路径名称",
  "description": "路径描述",
  "stages": [
    {
      "stage_name": "阶段名称",
      "nodes": [
        {"title": "步骤标题", "knowledge_point": "知识点", "estimated_minutes": 30}
      ]
    }
  ]
}
```"""
        }

        result = orchestrator.execute_single(
            "document_agent", task, profile, use_rag=True
        )

        nodes = []
        path_name = f"{request.topic} 学习路径"
        description = request.description or ""

        if result.get("success"):
            content = result["data"].get("content", "")
            # 尝试提取路径JSON
            try:
                if "```json" in content:
                    start = content.index("```json") + 7
                    end = content.index("```", start)
                    path_data = json.loads(content[start:end].strip())
                    path_name = path_data.get("path_name", path_name)
                    description = path_data.get("description", description)
                    # 优先解析 stages 格式，将阶段展平为节点列表并附加 stage_name
                    stages = path_data.get("stages", [])
                    if stages:
                        for stage in stages:
                            stage_name = stage.get("stage_name", "")
                            for node in stage.get("nodes", []):
                                node["stage_name"] = stage_name
                                nodes.append(node)
                    else:
                        # 兼容旧格式（直接输出 nodes）
                        nodes = path_data.get("nodes", [])
            except (json.JSONDecodeError, ValueError):
                # 降级：从内容中提取标题行作为节点
                for line in content.split("\n"):
                    line = line.strip()
                    if line and (line.startswith("#") or line.startswith("-") or line.startswith("步骤")):
                        title = line.lstrip("#*-•0123456789. ").strip()
                        if title and len(title) > 2:
                            nodes.append({"title": title, "knowledge_point": title, "estimated_minutes": 30})

        if not nodes:
            nodes = [
                {"title": f"了解{request.topic}基础概念", "knowledge_point": "基础概念", "stage_name": "基础入门", "estimated_minutes": 30},
                {"title": f"掌握{request.topic}核心原理", "knowledge_point": "核心原理", "stage_name": "基础入门", "estimated_minutes": 45},
                {"title": f"练习{request.topic}实际应用", "knowledge_point": "实际应用", "stage_name": "实战应用", "estimated_minutes": 60},
                {"title": f"深入{request.topic}进阶内容", "knowledge_point": "进阶内容", "stage_name": "实战应用", "estimated_minutes": 45},
                {"title": f"总结与自测", "knowledge_point": "综合复习", "stage_name": "综合复习", "estimated_minutes": 30}
            ]

        path_result = create_learning_path(request.user_id, path_name, description, nodes)

        # 为每个节点生成关联资源（异步后台执行）
        path_id = path_result["path_id"]
        _generate_node_resources(path_id, nodes, request.user_id, request.topic)

        return {
            "code": 1000,
            "message": "学习路径生成成功，资源正在后台生成",
            "data": {
                "path_id": path_result["path_id"],
                "path_name": path_name,
                "description": description,
                "total_nodes": path_result["total_nodes"],
                "nodes": nodes
            }
        }
    except Exception as e:
        logger.error(f"学习路径生成失败: {e}")
        return {"code": 2000, "message": f"学习路径生成失败: {str(e)}", "data": {}}


@router.get("/path/list")
def list_learning_paths(current_user: dict = Depends(get_current_user), user_id: str = None):
    """获取学习路径列表"""
    uid = user_id or current_user["user_id"]
    try:
        paths = get_learning_paths(uid)
        return {"code": 1000, "message": "成功", "data": {"paths": paths}}
    except Exception as e:
        return {"code": 4000, "message": f"获取路径失败: {str(e)}", "data": {}}


@router.get("/path/{path_id}")
def get_path_detail(path_id: int):
    """获取学习路径详情（含节点）"""
    try:
        from backend.db.mysql import MySQLManager
        db = MySQLManager()
        path = db.fetch_one("SELECT * FROM tb_learning_path WHERE id = %s", (path_id,))
        if not path:
            return {"code": 3003, "message": "路径不存在", "data": {}}
        nodes = get_learning_nodes(path_id)
        return {"code": 1000, "message": "成功", "data": {"path": path, "nodes": nodes}}
    except Exception as e:
        return {"code": 4000, "message": f"获取路径详情失败: {str(e)}", "data": {}}


@router.put("/path/node/status")
def update_node_status_api(request: NodeStatusRequest, current_user: dict = Depends(get_current_user)):
    """更新学习节点状态"""
    request.user_id = request.user_id or current_user["user_id"]
    try:
        success = update_node_status(request.node_id, request.status, request.mastery_level)
        if success:
            # 触发画像自动更新
            if request.status == "completed":
                try:
                    from backend.core.profile_updater import on_learning_event
                    db = MySQLManager()
                    node = db.fetch_one("SELECT * FROM tb_learning_node WHERE id = %s", (request.node_id,))
                    on_learning_event(request.user_id, "node_complete", {
                        "knowledge_point": node.get("knowledge_point", "") if node else "",
                        "mastery_level": request.mastery_level or 0.5
                    })
                except Exception as e:
                    logger.error(f"画像自动更新触发失败: {e}")
            return {"code": 1000, "message": "节点状态更新成功", "data": {}}
        return {"code": 4000, "message": "更新失败", "data": {}}
    except Exception as e:
        return {"code": 4000, "message": f"更新失败: {str(e)}", "data": {}}


@router.delete("/path/{path_id}")
def delete_learning_path_api(path_id: int):
    try:
        success = delete_learning_path(path_id)
        if success:
            return {"code": 1000, "message": "路径删除成功", "data": {}}
        return {"code": 3003, "message": "路径不存在", "data": {}}
    except Exception as e:
        return {"code": 4000, "message": f"删除失败: {str(e)}", "data": {}}


@router.put("/path/status")
def update_path_status_api(request: PathStatusRequest, current_user: dict = Depends(get_current_user)):
    """更新学习路径状态（暂停/恢复/完成）"""
    try:
        if request.status not in ('active', 'paused', 'completed'):
            return {"code": 4000, "message": "无效的状态值，仅支持: active/paused/completed", "data": {}}
        success = update_path_status(request.path_id, request.status)
        if success:
            status_label = {'active': '已恢复', 'paused': '已暂停', 'completed': '已完成'}.get(request.status, '已更新')
            return {"code": 1000, "message": f"路径{status_label}", "data": {}}
        return {"code": 3003, "message": "路径不存在", "data": {}}
    except Exception as e:
        return {"code": 4000, "message": f"更新失败: {str(e)}", "data": {}}


@router.put("/path/node/info")
def update_node_info_api(request: NodeInfoRequest, current_user: dict = Depends(get_current_user)):
    """更新学习节点信息（标题/知识点/预计时长/关联资源）"""
    try:
        success = update_node_info(
            request.node_id,
            title=request.title,
            knowledge_point=request.knowledge_point,
            estimated_minutes=request.estimated_minutes,
            resource_ids=request.resource_ids
        )
        if success:
            return {"code": 1000, "message": "节点信息更新成功", "data": {}}
        return {"code": 4000, "message": "更新失败，请检查参数", "data": {}}
    except Exception as e:
        return {"code": 4000, "message": f"更新失败: {str(e)}", "data": {}}


# ========== 资源收藏 API ==========

@router.post("/resources/favorite/toggle")
def toggle_favorite_api(request: FavoriteToggleRequest, current_user: dict = Depends(get_current_user)):
    """切换资源收藏状态"""
    user_id = current_user["user_id"]
    try:
        # 检查资源是否存在
        resource = get_resource_by_id(request.resource_id)
        if not resource:
            return {"code": 3003, "message": "资源不存在", "data": {}}
        result = toggle_resource_favorite(user_id, request.resource_id)
        return {"code": 1000, "message": "已收藏" if result["favorited"] else "已取消收藏", "data": result}
    except Exception as e:
        return {"code": 4000, "message": f"操作失败: {str(e)}", "data": {}}


@router.get("/resources/favorites")
def list_favorites(page: int = 1, page_size: int = 10, current_user: dict = Depends(get_current_user)):
    """获取用户收藏的资源列表"""
    user_id = current_user["user_id"]
    try:
        offset = (page - 1) * page_size
        result = get_favorite_resources(user_id, limit=page_size, offset=offset)
        return {
            "code": 1000,
            "message": "成功",
            "data": {
                "resources": result["resources"],
                "total": result["total"],
                "page": page,
                "page_size": page_size,
                "total_pages": (result["total"] + page_size - 1) // page_size
            }
        }
    except Exception as e:
        return {"code": 4000, "message": f"获取收藏列表失败: {str(e)}", "data": {}}


@router.get("/resources/favorite/ids")
def get_favorite_ids_api(current_user: dict = Depends(get_current_user)):
    """获取用户所有收藏的资源ID列表（用于前端标记收藏状态）"""
    user_id = current_user["user_id"]
    try:
        ids = get_user_favorite_ids(user_id)
        return {"code": 1000, "message": "成功", "data": {"ids": ids}}
    except Exception as e:
        return {"code": 4000, "message": f"获取失败: {str(e)}", "data": {}}


# ========== 学习记录 API ==========

@router.post("/record")
def save_record(request: LearningRecordRequest, current_user: dict = Depends(get_current_user)):
    """保存学习记录"""
    request.user_id = request.user_id or current_user["user_id"]
    try:
        record_id = save_learning_record(
            user_id=request.user_id,
            activity_type=request.activity_type,
            duration_seconds=request.duration_seconds,
            score=request.score,
            detail=request.detail,
            node_id=request.node_id
        )
        # 触发画像自动更新
        try:
            from backend.core.profile_updater import on_learning_event
            if request.activity_type == "quiz":
                score = request.detail.get("score", 0) if request.detail else 0
                if score < 60:
                    on_learning_event(request.user_id, "quiz_low_score", {
                        "topic": request.detail.get("topic", ""),
                        "score": score
                    })
            elif request.activity_type == "study":
                duration = request.detail.get("duration_minutes", 0) if request.detail else 0
                if duration >= 30:
                    on_learning_event(request.user_id, "long_study_session", {
                        "duration_minutes": duration
                    })
            elif request.activity_type == "resource_view":
                on_learning_event(request.user_id, "resource_preference", {
                    "resource_type": request.detail.get("resource_type", "")
                })
        except Exception as e:
            logger.error(f"画像自动更新触发失败: {e}")

        return {"code": 1000, "message": "记录保存成功", "data": {"record_id": record_id}}
    except Exception as e:
        return {"code": 4000, "message": f"记录保存失败: {str(e)}", "data": {}}


@router.get("/records")
def list_records(current_user: dict = Depends(get_current_user), user_id: str = None, limit: int = 100):
    """获取学习记录"""
    uid = user_id or current_user["user_id"]
    try:
        records = get_learning_records(uid, limit)
        return {"code": 1000, "message": "成功", "data": {"records": records, "total": len(records)}}
    except Exception as e:
        return {"code": 4000, "message": f"获取记录失败: {str(e)}", "data": {}}


# ========== 异步任务 API ==========

@router.post("/generate-async")
async def generate_resources_async(request: ResourceGenerateRequest, background_tasks: BackgroundTasks, current_user: dict = Depends(get_current_user)):
    """
    异步协同生成多种资源（立即返回task_id，后台执行）
    前端可通过 GET /api/agents/task/{task_id} 轮询状态
    或 GET /api/agents/task/{task_id}/stream SSE接收进度
    """
    request.user_id = request.user_id or current_user["user_id"]
    try:
        loop = asyncio.get_running_loop()
        profile_record = await loop.run_in_executor(None, lambda: get_or_create_profile(request.user_id))
        profile = profile_record.get("profile_data", {})

        task = {
            "topic": request.topic,
            "requirements": request.requirements or "",
            "language": request.language
        }

        # 分析需要哪些智能体
        agent_names = await loop.run_in_executor(None, lambda: orchestrator.analyze_task(request.task_type, task))

        # 创建异步任务
        async_task = task_manager.create_task(
            task_type=request.task_type,
            topic=request.topic,
            user_id=request.user_id,
            agent_names=agent_names
        )

        # 后台执行
        async def run_background():
            try:
                if request.collaboration_mode == "planned":
                    result = await orchestrator.execute_with_plan(
                        task_type=request.task_type,
                        task=task,
                        profile=profile,
                        prefer_model=request.model,
                        task_id=async_task.task_id
                    )
                else:
                    result = await orchestrator.execute_collaborative_async(
                        task_type=request.task_type,
                        task=task,
                        profile=profile,
                        prefer_model=request.model,
                        task_id=async_task.task_id
                    )

                # 保存成功的资源
                for agent_name, agent_result in result.get("results", {}).items():
                    if agent_result.get("success"):
                        data = agent_result.get("data", {})
                        content = data.get("content", "")
                        safety_result = safety_checker.full_check(content, request.topic)
                        save_generated_resource(
                            user_id=request.user_id,
                            resource_type=agent_result.get("resource_type", agent_name),
                            title=f"{request.topic} - {agent_result.get('resource_type', agent_name)}",
                            topic=request.topic,
                            content=safety_result["content"],
                            agent_name=agent_name,
                            profile_snapshot=profile,
                            model_used=agent_result.get("model")
                        )

                # 触发画像自动更新（资源生成后）
                try:
                    from backend.core.profile_updater import on_learning_event
                    on_learning_event(request.user_id, "resource_generate", {
                        "user_id": request.user_id,
                        "resource_type": request.task_type,
                        "topic": request.topic
                    })
                except Exception:
                    pass
            except Exception as e:
                logger.error(f"后台任务执行失败: {e}")

        background_tasks.add_task(run_background)

        return {
            "code": 1000,
            "message": "任务已创建，后台执行中",
            "data": {
                "task_id": async_task.task_id,
                "task_type": request.task_type,
                "topic": request.topic,
                "total_agents": len(agent_names),
                "agents": agent_names,
                "status": "pending"
            }
        }
    except Exception as e:
        logger.error(f"创建异步任务失败: {e}")
        return {"code": 2000, "message": f"创建任务失败: {str(e)}", "data": {}}


@router.get("/task/{task_id}")
def get_task_status(task_id: str):
    """查询异步任务状态"""
    task = task_manager.get_task(task_id)
    if not task:
        return {"code": 3003, "message": "任务不存在", "data": {}}

    task_dict = task.to_dict()

    # 如果任务完成，附带结果
    if task.status in (TaskStatus.COMPLETED, TaskStatus.FAILED):
        task_dict["results"] = {}
        for agent_name, ap in task.agents_progress.items():
            if ap.result:
                task_dict["results"][agent_name] = {
                    "success": True,
                    "resource_type": ap.result.get("resource_type", agent_name),
                    "agent_name": agent_name
                }

    return {"code": 1000, "message": "成功", "data": task_dict}


@router.get("/task/{task_id}/stream")
async def stream_task_progress(task_id: str):
    """SSE推送异步任务进度"""
    task = task_manager.get_task(task_id)
    if not task:
        return {"code": 3003, "message": "任务不存在", "data": {}}

    async def event_stream():
        import time as _time
        last_status = {}

        while True:
            current_task = task_manager.get_task(task_id)
            if not current_task:
                yield f"data: {json.dumps({'type': 'error', 'message': '任务不存在'}, ensure_ascii=False)}\n\n"
                break

            # 检查每个智能体状态变化
            for agent_name, ap in current_task.agents_progress.items():
                old = last_status.get(agent_name)
                if old != ap.status:
                    last_status[agent_name] = ap.status
                    event_data = {
                        "type": "agent_status",
                        "agent_name": agent_name,
                        "status": ap.status,
                        "progress": ap.progress,
                        "message": ap.message,
                        "task_progress": int(current_task.completed_agents / max(current_task.total_agents, 1) * 100),
                        "task_status": current_task.status
                    }
                    yield f"data: {json.dumps(event_data, ensure_ascii=False)}\n\n"

            # 任务完成
            if current_task.status in (TaskStatus.COMPLETED, TaskStatus.FAILED):
                final_data = {
                    "type": "task_complete",
                    "task_status": current_task.status,
                    "total_agents": current_task.total_agents,
                    "completed_agents": current_task.completed_agents,
                    "errors": current_task.errors
                }
                yield f"data: {json.dumps(final_data, ensure_ascii=False)}\n\n"
                break

            await asyncio.sleep(0.5)

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"}
    )


# ========== 代码执行 API ==========

class CodeExecuteRequest(BaseModel):
    language: str
    code: str
    stdin: Optional[str] = ""

# Piston API 语言版本映射
PISTON_LANG_VERSIONS = {
    "python": "3.10.0",
    "javascript": "18.15.0",
    "java": "15.0.2",
    "c": "10.2.0",
    "cpp": "10.2.0",
    "go": "1.16.2",
    "rust": "1.68.2",
    "typescript": "5.0.3",
    "sql": "3.36.0",
}

PISTON_FILE_EXT = {
    "python": "py", "javascript": "js", "java": "java", "c": "c",
    "cpp": "cpp", "go": "go", "rust": "rs", "typescript": "ts", "sql": "sql",
}


@router.post("/code/execute")
async def execute_code(request: CodeExecuteRequest, current_user: dict = Depends(get_current_user)):
    """在线代码执行（代理 Piston API）"""
    import requests as req_lib

    lang = request.language.lower()
    version = PISTON_LANG_VERSIONS.get(lang)
    if not version:
        return {"code": 2000, "message": f"不支持的语言: {lang}", "data": {}}

    file_ext = PISTON_FILE_EXT.get(lang, "txt")
    payload = {
        "language": lang,
        "version": version,
        "files": [{"name": f"main.{file_ext}", "content": request.code}],
        "stdin": request.stdin or ""
    }

    try:
        loop = asyncio.get_running_loop()
        def _call_piston():
            resp = req_lib.post(
                "https://emkc.org/api/v2/piston/execute",
                json=payload,
                timeout=30
            )
            return resp.json()

        result = await loop.run_in_executor(None, _call_piston)

        run_info = result.get("run", {})
        return {
            "code": 1000,
            "message": "执行完成",
            "data": {
                "stdout": run_info.get("stdout", ""),
                "stderr": run_info.get("stderr", ""),
                "exit_code": run_info.get("code", -1),
                "signal": run_info.get("signal"),
                "language": lang,
                "version": result.get("version", version)
            }
        }
    except Exception as e:
        logger.error(f"代码执行失败: {e}")
        return {"code": 2000, "message": f"代码执行失败: {str(e)}", "data": {}}
