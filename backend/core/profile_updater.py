"""
画像自动更新器 - 基于学习行为自动更新学生画像
在资源浏览、答题完成、辅导问答等场景自动触发画像更新
"""
import logging
import json
from typing import Dict, Any, Optional, List
from backend.db.mysql import MySQLManager, get_or_create_profile, update_profile

logger = logging.getLogger(__name__)

# 画像维度标准值（与profile_agent保持一致）
KNOWLEDGE_LEVELS = ["零基础", "入门", "中级", "高级", "精通"]
COGNITIVE_STYLES = ["视觉型(偏好图表/视频)", "听觉型(偏好讲解/音频)", "动手型(偏好实操/练习)", "阅读型(偏好文档/书籍)"]
ERROR_PATTERNS = ["概念混淆", "计算粗心", "逻辑遗漏", "语法错误", "理解偏差"]
LEARNING_PACES = ["慢速(深入理解每个细节)", "适中(平衡深度和进度)", "快速(抓住重点快速推进)"]

# 资源类型 → 认知风格映射
RESOURCE_STYLE_MAP = {
    "document": "阅读型(偏好文档/书籍)",
    "mindmap": "视觉型(偏好图表/视频)",
    "video": "视觉型(偏好图表/视频)",
    "quiz": "动手型(偏好实操/练习)",
    "code": "动手型(偏好实操/练习)",
    "reading": "阅读型(偏好文档/书籍)",
}


def on_learning_event(user_id: str, event_type: str, event_data: Dict[str, Any]) -> Optional[Dict]:
    """
    学习事件触发器 - 学习行为发生时调用

    event_type:
      - quiz_complete: 答题完成
      - quiz_low_score: 答题低分
      - resource_view: 浏览资源
      - resource_generate: 生成资源
      - tutor_chat: 辅导问答
      - node_complete: 完成学习节点
      - long_study_session: 长时间学习

    Returns:
      更新后的画像数据（如果有更新），否则返回None
    """
    try:
        profile_record = get_or_create_profile(user_id)
        profile = profile_record.get("profile_data", {})

        updated = False

        if event_type == "quiz_complete" or event_type == "quiz_low_score":
            updated = _update_from_quiz(profile, event_data)
        elif event_type == "resource_view" or event_type == "resource_generate":
            updated = _update_from_resource(profile, event_data)
        elif event_type == "tutor_chat":
            updated = _update_from_tutor(profile, event_data)
        elif event_type == "node_complete":
            updated = _update_from_node_complete(profile, event_data)
        elif event_type == "long_study_session":
            updated = _update_from_study_duration(profile, event_data)

        if updated:
            update_profile(user_id, profile)
            logger.info(f"画像自动更新: user={user_id}, event={event_type}")
            return profile

        return None
    except Exception as e:
        logger.error(f"画像自动更新失败: {e}")
        return None


def _update_from_quiz(profile: Dict, data: Dict) -> bool:
    """答题完成 → 更新易错点和知识基础"""
    score = data.get("score", 0)
    topic = data.get("topic", "")
    question_type = data.get("question_type", "")
    errors = data.get("errors", [])

    updated = False

    # 低分时更新易错点
    if score < 60:
        error_patterns = profile.get("error_patterns", [])
        if isinstance(error_patterns, str):
            error_patterns = [error_patterns] if error_patterns else []

        # 根据错误类型推断易错模式
        if question_type in ["choice", "fill"]:
            if "概念混淆" not in error_patterns:
                error_patterns.append("概念混淆")
                updated = True
        elif question_type in ["code", "programming"]:
            if "语法错误" not in error_patterns:
                error_patterns.append("语法错误")
                updated = True
        elif question_type in ["short_answer", "essay"]:
            if "逻辑遗漏" not in error_patterns:
                error_patterns.append("逻辑遗漏")
                updated = True

        # 添加主题到错误主题列表
        if topic and topic not in error_patterns:
            error_patterns.append(topic)
            updated = True

        profile["error_patterns"] = error_patterns[-8:]  # 保留最近8个

    # 高分时提升知识基础
    if score >= 80:
        current_level = profile.get("knowledge_level", "")
        if current_level and current_level in KNOWLEDGE_LEVELS:
            idx = KNOWLEDGE_LEVELS.index(current_level)
            # 不自动跳级，只在接近边界时考虑
        # 高分主题记入兴趣方向
        interests = profile.get("interests", [])
        if isinstance(interests, list) and topic and topic not in interests:
            interests.append(topic)
            profile["interests"] = interests[:6]
            updated = True

    return updated


def _update_from_resource(profile: Dict, data: Dict) -> bool:
    """资源浏览/生成 → 更新认知风格和兴趣方向"""
    resource_type = data.get("resource_type", "")
    topic = data.get("topic", "")
    updated = False

    # 更新认知风格：统计资源类型偏好
    if resource_type:
        # 简单策略：如果频繁浏览某类资源，更新认知风格
        style = RESOURCE_STYLE_MAP.get(resource_type)
        current_style = profile.get("cognitive_style", "")

        if style and current_style != style:
            # 使用计数器判断是否需要更新
            db = MySQLManager()
            try:
                resources = db.fetch_all(
                    "SELECT resource_type, COUNT(*) as cnt FROM tb_generated_resource WHERE user_id = %s GROUP BY resource_type ORDER BY cnt DESC",
                    (data.get("user_id", ""),)
                )
                if resources:
                    top_type = resources[0].get("resource_type", "")
                    top_count = resources[0].get("cnt", 0)
                    total = sum(r.get("cnt", 0) for r in resources)
                    # 如果某类资源占比超过40%，更新认知风格
                    if total > 3 and top_count / total > 0.4:
                        new_style = RESOURCE_STYLE_MAP.get(top_type)
                        if new_style and current_style != new_style:
                            profile["cognitive_style"] = new_style
                            updated = True
            except Exception:
                pass

    # 更新兴趣方向
    if topic:
        interests = profile.get("interests", [])
        if isinstance(interests, list):
            # 从主题中提取关键词匹配兴趣
            interest_keywords = {
                "算法": "算法与数据结构", "数据结构": "算法与数据结构", "排序": "算法与数据结构",
                "机器学习": "人工智能", "深度学习": "人工智能", "AI": "人工智能", "神经网络": "人工智能",
                "Web": "Web开发", "前端": "Web开发", "后端": "Web开发", "HTML": "Web开发", "CSS": "Web开发",
                "数据库": "数据库", "SQL": "数据库", "MySQL": "数据库",
                "操作系统": "操作系统", "进程": "操作系统", "内存": "操作系统",
                "网络": "计算机网络", "TCP": "计算机网络", "HTTP": "计算机网络",
                "安全": "网络安全", "加密": "网络安全",
            }
            for kw, interest in interest_keywords.items():
                if kw in topic and interest not in interests:
                    interests.append(interest)
                    updated = True
            profile["interests"] = interests[:6]  # 最多6个兴趣

    return updated


def _update_from_tutor(profile: Dict, data: Dict) -> bool:
    """辅导问答 → 更新知识基础和兴趣方向"""
    question = data.get("question", "")
    topic = data.get("topic", "")
    updated = False

    # 从问题中推断兴趣方向
    if question or topic:
        text = f"{question} {topic}"
        interests = profile.get("interests", [])
        if isinstance(interests, list):
            interest_keywords = {
                "算法": "算法与数据结构", "数据结构": "算法与数据结构",
                "机器学习": "人工智能", "深度学习": "人工智能", "AI": "人工智能",
                "Web": "Web开发", "前端": "Web开发", "后端": "Web开发",
                "数据库": "数据库", "SQL": "数据库",
                "操作系统": "操作系统", "进程": "操作系统",
                "网络": "计算机网络", "TCP": "计算机网络",
                "安全": "网络安全",
                "Python": "算法与数据结构", "Java": "Web开发",
            }
            for kw, interest in interest_keywords.items():
                if kw in text and interest not in interests:
                    interests.append(interest)
                    updated = True
            profile["interests"] = interests[:6]

    # 如果用户频繁问基础问题，可能知识基础较低
    basic_keywords = ["什么是", "怎么理解", "入门", "基础", "初学", "概念", "定义"]
    if question:
        basic_count = sum(1 for kw in basic_keywords if kw in question)
        if basic_count >= 2:
            current_level = profile.get("knowledge_level", "")
            if current_level not in ["零基础", "入门"]:
                # 不降级，但记录到 error_patterns 供后续分析
                error_patterns = profile.get("error_patterns", [])
                if isinstance(error_patterns, list):
                    note = "频繁提问基础概念，建议补充基础知识"
                    if note not in error_patterns:
                        error_patterns.append(note)
                        profile["error_patterns"] = error_patterns[-8:]
                        updated = True

    return updated


def _update_from_node_complete(profile: Dict, data: Dict) -> bool:
    """完成学习节点 → 更新知识基础"""
    knowledge_point = data.get("knowledge_point", "")
    mastery = data.get("mastery_level", 0.5)
    updated = False

    if not knowledge_point:
        return False

    # 根据掌握度调整知识基础
    current_level = profile.get("knowledge_level", "")
    if mastery >= 0.8 and current_level in KNOWLEDGE_LEVELS:
        idx = KNOWLEDGE_LEVELS.index(current_level)
        # 高掌握度完成多个节点后可考虑升级
        # 这里简单处理：如果当前是入门且完成了节点，提示可升级
        # 实际升级由ProfileAgent对话式确认

    # 添加到兴趣方向
    interests = profile.get("interests", [])
    if isinstance(interests, list):
        interest_keywords = {
            "算法": "算法与数据结构", "数据结构": "算法与数据结构",
            "机器学习": "人工智能", "深度学习": "人工智能",
            "Web": "Web开发", "数据库": "数据库",
            "操作系统": "操作系统", "网络": "计算机网络",
        }
        for kw, interest in interest_keywords.items():
            if kw in knowledge_point and interest not in interests:
                interests.append(interest)
                updated = True
        profile["interests"] = interests[:6]

    return updated


def _update_from_study_duration(profile: Dict, data: Dict) -> bool:
    """长时间学习 → 更新学习节奏"""
    duration_minutes = data.get("duration_minutes", 0)
    if duration_minutes < 10:
        return False

    current_pace = profile.get("learning_pace", "")
    updated = False

    # 根据平均学习时长推断节奏
    if duration_minutes >= 60:
        suggested_pace = "慢速(深入理解每个细节)"
    elif duration_minutes >= 30:
        suggested_pace = "适中(平衡深度和进度)"
    else:
        suggested_pace = "快速(抓住重点快速推进)"

    # 只在未设置时自动更新
    if not current_pace:
        profile["learning_pace"] = suggested_pace
        updated = True

    return updated
