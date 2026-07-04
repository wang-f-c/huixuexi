"""
Dashboard API - 学习仪表盘数据聚合
"""
import logging
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends
from typing import Dict, Any
from backend.api.auth import get_current_user
from backend.db.mysql import (
    get_or_create_profile, get_learning_paths, get_learning_records,
    get_generated_resources, get_learning_nodes
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/dashboard", tags=["学习仪表盘"])


def _calc_streak_days(records: list) -> int:
    """计算连续学习天数"""
    if not records:
        return 0
    learned_dates = set()
    for r in records:
        ct = r.get("create_time")
        if ct:
            if isinstance(ct, datetime):
                learned_dates.add(ct.date())
            else:
                try:
                    learned_dates.add(datetime.strptime(str(ct)[:10], "%Y-%m-%d").date())
                except ValueError:
                    pass
    if not learned_dates:
        return 0
    streak = 0
    today = datetime.now().date()
    check_date = today
    # 如果今天还没学习，从昨天开始算
    if check_date not in learned_dates:
        check_date = today - timedelta(days=1)
    while check_date in learned_dates:
        streak += 1
        check_date -= timedelta(days=1)
    return streak


def _calc_today_stats(records: list) -> Dict[str, Any]:
    """计算今日学习统计"""
    today = datetime.now().date()
    today_seconds = 0
    today_count = 0
    for r in records:
        ct = r.get("create_time")
        if ct:
            try:
                if isinstance(ct, datetime):
                    rd = ct.date()
                else:
                    rd = datetime.strptime(str(ct)[:10], "%Y-%m-%d").date()
                if rd == today:
                    today_seconds += r.get("duration_seconds", 0) or 0
                    today_count += 1
            except ValueError:
                pass
    return {"today_minutes": round(today_seconds / 60, 1), "today_activities": today_count}


def _get_pending_nodes(user_id: str) -> list:
    """获取待学习的节点（今日任务）"""
    paths = get_learning_paths(user_id)
    pending = []
    for p in paths:
        if p.get("status") == "paused":
            continue
        nodes = get_learning_nodes(p["id"])
        for n in nodes:
            if n.get("status") in ("pending", "active"):
                pending.append({
                    "node_id": n["id"],
                    "node_title": n.get("title", ""),
                    "knowledge_point": n.get("knowledge_point", ""),
                    "path_name": p.get("path_name", ""),
                    "status": n.get("status", "pending"),
                    "estimated_minutes": n.get("estimated_minutes", 0)
                })
                if len(pending) >= 5:
                    return pending
    return pending


@router.get("/overview")
def get_dashboard_overview(current_user: dict = Depends(get_current_user)):
    """获取仪表盘概览数据：画像摘要、学习统计、最近活动、推荐资源"""
    user_id = current_user["user_id"]
    try:
        # 1. 画像摘要
        profile = get_or_create_profile(user_id)
        profile_data = profile.get("profile_data", {})
        profile_summary = {
            "knowledge_level": profile_data.get("knowledge_level", "未设置"),
            "cognitive_style": profile_data.get("cognitive_style", "未设置"),
            "learning_goals": profile_data.get("learning_goals", []),
            "learning_pace": profile_data.get("learning_pace", "未设置"),
            "interests": profile_data.get("interests", []),
            "major": profile.get("major", ""),
            "course": profile.get("course", ""),
            "conversation_count": profile.get("conversation_count", 0),
            "update_time": str(profile.get("update_time", "")),
        }

        # 2. 学习路径统计
        paths = get_learning_paths(user_id)
        total_paths = len(paths)
        total_nodes = sum(p.get("total_nodes", 0) for p in paths)
        completed_nodes = sum(p.get("completed_nodes", 0) for p in paths)
        path_progress = round(completed_nodes / total_nodes * 100, 1) if total_nodes > 0 else 0

        # 3. 资源统计
        resources_data = get_generated_resources(user_id=user_id, limit=1000)
        total_resources = resources_data.get("total", 0)
        resource_types = {}
        for res in resources_data.get("resources", []):
            rt = res.get("resource_type", "other")
            resource_types[rt] = resource_types.get(rt, 0) + 1

        # 4. 最近学习记录
        records = get_learning_records(user_id, limit=100)
        recent_activities = []
        for r in records[:10]:
            detail = r.get("detail", {})
            if isinstance(detail, str):
                import json
                try:
                    detail = json.loads(detail)
                except Exception:
                    detail = {}
            activity_desc = _get_activity_desc(r.get("activity_type", ""), detail)
            recent_activities.append({
                "activity_type": r.get("activity_type", ""),
                "activity_desc": activity_desc,
                "duration_seconds": r.get("duration_seconds", 0),
                "score": r.get("score"),
                "create_time": str(r.get("create_time", "")),
                "detail": detail
            })

        # 5. 最近资源
        recent_resources = resources_data.get("resources", [])[:8]

        # 6. 学习路径列表（取前3条）
        active_paths = []
        for p in paths[:3]:
            tn = p.get("total_nodes", 0)
            cn = p.get("completed_nodes", 0)
            active_paths.append({
                "id": p.get("id"),
                "path_name": p.get("path_name", ""),
                "status": p.get("status", "active"),
                "total_nodes": tn,
                "completed_nodes": cn,
                "progress": round(cn / tn * 100, 1) if tn > 0 else 0,
                "create_time": str(p.get("create_time", ""))
            })

        # 7. 推荐学习主题（基于画像兴趣）
        recommended_topics = []
        interests = profile_data.get("interests", [])
        topic_map = {
            "算法与数据结构": ["排序算法进阶", "图的遍历与应用", "动态规划专题"],
            "人工智能": ["神经网络基础", "机器学习入门", "深度学习框架"],
            "Web开发": ["前端框架实战", "RESTful API设计", "全栈项目实践"],
            "数据库": ["SQL优化技巧", "NoSQL入门", "数据库设计范式"],
            "操作系统": ["进程与线程", "内存管理", "文件系统原理"],
            "网络安全": ["Web安全攻防", "密码学基础", "渗透测试入门"],
            "移动开发": ["Flutter跨平台", "React Native", "小程序开发"],
        }
        for interest in interests[:3]:
            if interest in topic_map:
                recommended_topics.extend(topic_map[interest][:2])
        if not recommended_topics:
            recommended_topics = ["Python入门", "数据结构", "计算机网络", "操作系统"]

        # 8. 连续学习天数 & 今日统计
        streak_days = _calc_streak_days(records)
        today_stats = _calc_today_stats(records)

        # 9. 今日待办（未完成节点）
        pending_nodes = _get_pending_nodes(user_id)

        return {
            "code": 1000,
            "message": "成功",
            "data": {
                "profile_summary": profile_summary,
                "learning_stats": {
                    "total_paths": total_paths,
                    "total_nodes": total_nodes,
                    "completed_nodes": completed_nodes,
                    "path_progress": path_progress,
                    "total_resources": total_resources,
                    "resource_types": resource_types,
                    "streak_days": streak_days,
                    "today_minutes": today_stats["today_minutes"],
                    "today_activities": today_stats["today_activities"],
                    "total_learning_minutes": round(sum(r.get("duration_seconds", 0) or 0 for r in records) / 60, 1)
                },
                "recent_activities": recent_activities,
                "recent_resources": recent_resources,
                "active_paths": active_paths,
                "recommended_topics": recommended_topics[:8],
                "pending_nodes": pending_nodes
            }
        }
    except Exception as e:
        logger.error(f"获取仪表盘数据失败: {e}")
        return {"code": 4000, "message": f"获取仪表盘数据失败: {str(e)}", "data": {}}


def _get_activity_desc(activity_type: str, detail: dict) -> str:
    """生成活动描述"""
    if activity_type == "quiz":
        return f"完成答题，正确率 {detail.get('accuracy', '—')}" if detail else "完成答题练习"
    elif activity_type == "study":
        return f"学习了 {detail.get('topic', '知识点')}" if detail else "完成学习"
    elif activity_type == "resource_view":
        return f"查看了 {detail.get('resource_type', '资源')}：{detail.get('title', '')}" if detail else "浏览了学习资源"
    elif activity_type == "path_progress":
        return f"完成了节点「{detail.get('node_title', '')}」" if detail else "路径学习进展"
    elif activity_type == "qa":
        return "与AI导师互动答疑" if not detail else f"提问：{str(detail.get('question', ''))[:20]}"
    return activity_type


@router.get("/profile-changes")
def get_profile_changes(current_user: dict = Depends(get_current_user)):
    """检测画像是否有更新（前端轮询用）"""
    user_id = current_user["user_id"]
    try:
        profile = get_or_create_profile(user_id)
        profile_data = profile.get("profile_data", {})
        return {
            "code": 1000,
            "message": "成功",
            "data": {
                "profile_data": profile_data,
                "update_time": str(profile.get("update_time", "")),
                "conversation_count": profile.get("conversation_count", 0)
            }
        }
    except Exception as e:
        return {"code": 4000, "message": f"获取画像变更失败: {str(e)}", "data": {}}
