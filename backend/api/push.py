"""
资源推送API - 基于画像的学习资源精准推送
"""
import logging
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional
from backend.api.auth import get_current_user
from backend.db.mysql import (
    get_or_create_profile, get_generated_resources,
    create_resource_push, get_resource_pushes,
    mark_push_read, get_unread_push_count,
    get_learning_nodes, get_learning_paths
)
from backend.db.faiss_db import search_knowledge

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/push", tags=["资源推送"])


class PushRecommendRequest(BaseModel):
    user_id: Optional[str] = None
    topic: Optional[str] = None
    node_id: Optional[int] = None


class MarkReadRequest(BaseModel):
    push_id: int


def _get_pushed_resource_ids(user_id: str) -> set:
    from backend.db.mysql import MySQLManager
    db = MySQLManager()
    rows = db.fetch_all(
        "SELECT resource_id FROM tb_resource_push WHERE user_id = %s",
        (user_id,)
    )
    return {r["resource_id"] for r in rows} if rows else set()


def _match_score(resource: dict, profile: dict, topics: list) -> float:
    score = 0.0
    res_topic = resource.get("topic", "")
    res_type = resource.get("resource_type", "")

    for t in topics:
        if t and t in res_topic:
            score += 3.0

    interests = profile.get("interests", [])
    if isinstance(interests, list):
        for interest in interests:
            if interest and interest in res_topic:
                score += 2.0

    goals = profile.get("learning_goals", [])
    if isinstance(goals, list):
        for goal in goals:
            if goal and goal in res_topic:
                score += 2.0

    level = profile.get("knowledge_level", "中级")
    # 根据知识水平匹配资源类型偏好
    level_type_map = {
        "零基础": ["document", "mindmap", "reading"],
        "入门": ["document", "mindmap", "quiz", "reading"],
        "中级": ["quiz", "code", "video"],
        "高级": ["code", "video", "quiz"],
        "精通": ["code", "video"]
    }
    preferred_types = level_type_map.get(level, ["document", "quiz"])
    if res_type in preferred_types:
        score += 1.0

    return score


@router.post("/recommend")
def recommend_resources(request: PushRecommendRequest, current_user: dict = Depends(get_current_user)):
    """
    基于画像推荐资源并推送
    推荐逻辑：画像维度匹配 + 学习节点进度 + 知识库RAG检索
    """
    request.user_id = request.user_id or current_user["user_id"]
    try:
        profile_record = get_or_create_profile(request.user_id)
        profile = profile_record.get("profile_data", {})

        topics = []
        if request.topic:
            topics.append(request.topic)
        else:
            interests = profile.get("interests", [])
            goals = profile.get("learning_goals", [])
            if isinstance(interests, list):
                topics.extend(interests[:2])
            if isinstance(goals, list):
                topics.extend(goals[:2])

        if not topics:
            topics = ["编程基础", "数据结构"]

        search_query = " ".join(str(t) for t in topics if t)
        search_results = search_knowledge(search_query, top_k=5)

        pending_node_id = request.node_id
        pending_knowledge = ""
        if not pending_node_id:
            paths = get_learning_paths(request.user_id)
            for path in paths[:3]:
                nodes = get_learning_nodes(path["id"])
                for node in nodes:
                    if node.get("status") in ("pending", "in_progress"):
                        pending_node_id = node["id"]
                        pending_knowledge = node.get("knowledge_point", "")
                        break
                if pending_node_id:
                    break

        if pending_knowledge and pending_knowledge not in topics:
            topics.append(pending_knowledge)

        all_resources = get_generated_resources(request.user_id, limit=100)
        resource_list = all_resources.get("resources", []) if isinstance(all_resources, dict) else all_resources
        pushed_ids = _get_pushed_resource_ids(request.user_id)

        candidates = []
        for resource in resource_list:
            rid = resource.get("id")
            if rid is None or rid in pushed_ids:
                continue

            score = _match_score(resource, profile, topics)

            if search_results:
                res_content = resource.get("content", "")[:500]
                for sr in search_results:
                    sr_content = sr.get("content", "")[:200]
                    if sr_content and sr_content in res_content:
                        score += 1.5
                        break

            if pending_node_id:
                score += 0.5

            candidates.append((score, resource))

        candidates.sort(key=lambda x: x[0], reverse=True)

        pushed_count = 0
        for score, resource in candidates[:5]:
            rid = resource.get("id")

            reason_parts = []
            if profile.get("knowledge_level"):
                reason_parts.append(f"基于您的知识基础({profile['knowledge_level']})")
            if profile.get("learning_goals"):
                goals_str = "、".join(str(g) for g in profile["learning_goals"][:2])
                reason_parts.append(f"匹配学习目标: {goals_str}")
            if pending_node_id:
                reason_parts.append("推荐用于当前学习节点")
            if search_results:
                reason_parts.append("基于知识库匹配")
            if score >= 3:
                reason_parts.append("高度相关")

            push_reason = "；".join(reason_parts) if reason_parts else "基于学习画像推荐"

            create_resource_push(
                user_id=request.user_id,
                resource_id=rid,
                push_reason=push_reason,
                node_id=pending_node_id
            )
            pushed_count += 1

        return {
            "code": 1000,
            "message": f"已推送 {pushed_count} 条资源推荐",
            "data": {"pushed_count": pushed_count}
        }
    except Exception as e:
        logger.error(f"资源推荐失败: {e}")
        return {"code": 2000, "message": f"推荐失败: {str(e)}", "data": {}}


@router.get("/list")
def list_pushes(current_user: dict = Depends(get_current_user), user_id: str = None, is_read: bool = None):
    """获取推送列表"""
    uid = user_id or current_user["user_id"]
    try:
        pushes = get_resource_pushes(uid, is_read, limit=20)
        return {
            "code": 1000,
            "message": "成功",
            "data": {
                "pushes": pushes,
                "total": len(pushes)
            }
        }
    except Exception as e:
        return {"code": 4000, "message": f"获取推送失败: {str(e)}", "data": {}}


@router.get("/unread-count")
def unread_count(current_user: dict = Depends(get_current_user), user_id: str = None):
    """获取未读推送数量"""
    uid = user_id or current_user["user_id"]
    try:
        count = get_unread_push_count(uid)
        return {"code": 1000, "message": "成功", "data": {"count": count}}
    except Exception as e:
        return {"code": 4000, "message": f"获取失败: {str(e)}", "data": {}}


@router.put("/read/{push_id}")
def read_push(push_id: int):
    """标记推送已读"""
    try:
        success = mark_push_read(push_id)
        if success:
            return {"code": 1000, "message": "已标记已读", "data": {}}
        return {"code": 4000, "message": "标记失败", "data": {}}
    except Exception as e:
        return {"code": 4000, "message": f"标记失败: {str(e)}", "data": {}}
