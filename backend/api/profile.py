"""
学生画像API - 对话式画像构建、获取、更新
"""
import json
import re
import logging
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any
from backend.api.auth import get_current_user
from backend.agents.profile_agent import ProfileAgent, PROFILE_DIMENSIONS
from backend.db.mysql import get_or_create_profile, update_profile, delete_profile
from backend.core.safety import safety_checker

logger = logging.getLogger(__name__)


def _strip_json_from_content(content: str) -> str:
    """从LLM回复内容中去掉JSON代码块和裸JSON对象，只保留自然语言部分"""
    # 去掉 ```json ... ``` 代码块
    result = re.sub(r'```json\s*[\s\S]*?```', '', content)
    # 去掉 ``` ... ``` 中以 { 开头的代码块
    result = re.sub(r'```\s*\{[\s\S]*?```', '', result)
    # 去掉裸JSON对象（包含画像维度关键词的）
    result = re.sub(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', '', result)
    # 清理多余空行
    result = re.sub(r'\n{3,}', '\n\n', result)
    return result.strip()

def _is_profile_complete(profile_data: dict) -> bool:
    """判断画像6个维度是否全部已填写"""
    dimension_keys = ["knowledge_level", "cognitive_style", "learning_pace", "error_patterns", "learning_goals", "interests"]
    for key in dimension_keys:
        val = profile_data.get(key)
        if not val or (isinstance(val, list) and len(val) == 0) or val == '':
            return False
    return True


def _generate_suggested_questions(profile_data: dict, last_user_msg: str = "") -> list:
    """根据画像缺失维度和对话上下文生成引导式建议问题"""
    import random

    is_complete = _is_profile_complete(profile_data)

    if is_complete:
        # 画像已完整，根据已有画像数据个性化深入探索问题
        interests = profile_data.get("interests", [])
        interests_str = "、".join(interests) if isinstance(interests, list) else str(interests) if interests else ""
        goals = profile_data.get("learning_goals", [])
        goals_str = "、".join(goals) if isinstance(goals, list) else str(goals) if goals else ""
        level = profile_data.get("knowledge_level", "")
        level_str = level if isinstance(level, str) else level.get("level", "") if isinstance(level, dict) else ""
        errors = profile_data.get("error_patterns", [])
        errors_str = "、".join(errors) if isinstance(errors, list) else str(errors) if errors else ""

        deep_questions = [
            "帮我制定一个针对性的学习计划",
            "推荐适合我水平的学习资源",
            "分析我的学习薄弱环节",
            "根据我的画像推荐学习路径",
            "我该如何提高学习效率",
            "给我一些针对性的练习建议",
            "帮我找到最适合我的学习方法",
            "我的学习风格有哪些优劣势",
        ]

        # 根据兴趣方向生成个性化问题
        if interests_str:
            deep_questions.append(f"推荐{interests_str}方向的进阶学习路线")
            deep_questions.append(f"如何深入学习{interests_str}相关内容")
        if goals_str:
            deep_questions.append(f"如何高效备考{goals_str}")
            deep_questions.append(f"帮我规划{goals_str}的冲刺计划")
        if level_str:
            deep_questions.append(f"作为{level_str}水平，我接下来该学什么")
        if errors_str:
            deep_questions.append(f"如何克服{errors_str}的问题")

        selected = random.sample(deep_questions, min(4, len(deep_questions)))
        return selected

    # 画像未完整，按缺失维度生成引导问题
    dimension_questions = {
        "knowledge_level": [
            ["我目前是零基础初学者", "我有一些编程基础", "我想评估一下自己的水平"],
            ["我是计算机专业的学生", "我学过一些基础课程", "我的基础比较薄弱"],
            ["我已经掌握了基础语法", "我想系统提升知识水平", "我是跨专业学习的"],
        ],
        "cognitive_style": [
            ["我更喜欢看视频来学习", "我喜欢动手练习来掌握", "我偏好阅读文档和书籍"],
            ["我习惯听老师讲解", "我喜欢做项目来学习", "我看图文教程学得最快"],
            ["我偏好互动式学习", "我喜欢边学边练", "我习惯先看懂再动手"],
        ],
        "learning_pace": [
            ["我喜欢慢慢深入理解每个细节", "我习惯适中节奏的学习", "我偏好快速抓住重点推进"],
            ["我需要反复练习才能掌握", "我按部就班地学习", "我喜欢高效率地学习"],
            ["我学习比较慢但很扎实", "我跟着课程节奏走", "我喜欢快速入门再深入"],
        ],
        "error_patterns": [
            ["我经常犯概念混淆的错误", "我容易计算粗心", "我有时会逻辑遗漏"],
            ["我容易记混相似概念", "我经常因为粗心丢分", "我有时思路不够严谨"],
            ["我容易搞混公式和定理", "我审题不够仔细", "我有时会遗漏条件"],
        ],
        "learning_goals": [
            ["我想准备期末考试", "我的目标是考研", "我想找一份编程工作"],
            ["我想通过课程作业", "我想参加编程竞赛", "我想转行做开发"],
            ["我想拿到好成绩", "我想深入学习某个方向", "我想准备面试"],
        ],
        "interests": [
            ["我对人工智能很感兴趣", "我想学Web开发", "我对数据分析感兴趣"],
            ["我想学算法和数据结构", "我对网络安全感兴趣", "我想学移动开发"],
            ["我对深度学习感兴趣", "我想做全栈开发", "我对云计算感兴趣"],
        ],
    }

    suggestions = []

    for key, question_groups in dimension_questions.items():
        val = profile_data.get(key)
        if not val or (isinstance(val, list) and len(val) == 0) or val == '':
            idx = random.randint(0, len(question_groups) - 1)
            group = question_groups[idx]
            count = min(2, len(group))
            selected = random.sample(group, count)
            suggestions.extend(selected)

    random.shuffle(suggestions)
    return suggestions[:4]


router = APIRouter(prefix="/profile", tags=["学习画像"])

profile_agent = ProfileAgent()


class ProfileChatRequest(BaseModel):
    message: str
    user_id: Optional[str] = None
    session_messages: Optional[list] = None


class ProfileUpdateRequest(BaseModel):
    user_id: Optional[str] = None
    profile_data: Dict[str, Any]
    major: Optional[str] = None
    course: Optional[str] = None


@router.get("/dimensions")
def get_dimensions():
    """获取画像维度定义"""
    return {
        "code": 1000,
        "message": "成功",
        "data": {
            "dimensions": PROFILE_DIMENSIONS
        }
    }


@router.get("/get")
def get_profile(current_user: dict = Depends(get_current_user), user_id: str = None):
    """获取学生画像"""
    uid = user_id or current_user["user_id"]
    try:
        profile = get_or_create_profile(uid)
        return {
            "code": 1000,
            "message": "成功",
            "data": profile
        }
    except Exception as e:
        return {
            "code": 4000,
            "message": f"获取画像失败: {str(e)}",
            "data": {}
        }


@router.post("/chat")
def profile_chat(request: ProfileChatRequest, current_user: dict = Depends(get_current_user)):
    """对话式画像构建（非流式）"""
    request.user_id = request.user_id or current_user["user_id"]
    try:
        # 获取当前画像
        current_profile = get_or_create_profile(request.user_id)
        profile_data = current_profile.get("profile_data", {})

        # 构建任务
        task = {
            "topic": request.message,
            "requirements": "请与学生对话，了解学习情况，更新画像"
        }

        # 执行画像智能体
        result = profile_agent.execute(task, profile_data, use_rag=False,
                                       session_messages=request.session_messages)

        if not result.get("success"):
            return {
                "code": 2000,
                "message": result.get("error", "画像智能体调用失败"),
                "data": {}
            }

        content = result["data"]["content"]
        new_profile = result["data"].get("profile_data")

        # 安全检查
        safety_result = safety_checker.full_check(content, request.message)
        safe_content = safety_result["content"]

        # 如果有画像更新，保存到数据库
        if new_profile:
            # 合并画像：新数据覆盖旧数据，保留旧数据中未更新的字段
            merged_profile = {**profile_data, **new_profile}
            # 清除空值（不覆盖已有数据为空）
            for key in list(merged_profile.keys()):
                if not merged_profile[key] and profile_data.get(key):
                    merged_profile[key] = profile_data[key]
            update_profile(request.user_id, merged_profile)

            return {
                "code": 1000,
                "message": "画像已更新",
                "data": {
                    "content": safe_content,
                    "profile_data": merged_profile,
                    "has_profile_update": True,
                    "confidence": safety_result["confidence"]
                }
            }

        return {
            "code": 1000,
            "message": "成功",
            "data": {
                "content": safe_content,
                "profile_data": profile_data,
                "has_profile_update": False,
                "confidence": safety_result["confidence"]
            }
        }
    except Exception as e:
        logger.error(f"画像对话失败: {e}")
        return {
            "code": 2000,
            "message": f"画像对话失败: {str(e)}",
            "data": {}
        }


@router.post("/chat/stream")
async def profile_chat_stream(request: ProfileChatRequest, current_user: dict = Depends(get_current_user)):
    """对话式画像构建（流式）"""
    import asyncio
    request.user_id = request.user_id or current_user["user_id"]
    try:
        loop = asyncio.get_running_loop()
        current_profile = await loop.run_in_executor(None, lambda: get_or_create_profile(request.user_id))
        profile_data = current_profile.get("profile_data", {})

        task = {
            "topic": request.message,
            "requirements": "请与学生对话，了解学习情况，更新画像"
        }

        async def generate():
            full_content = ""
            # 使用 asyncio.Queue 将同步生成器的输出传递到异步上下文
            queue = asyncio.Queue()
            loop = asyncio.get_running_loop()

            def _run_sync_stream():
                try:
                    for chunk in profile_agent.execute_stream(task, profile_data, use_rag=False,
                                                              session_messages=request.session_messages):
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
            executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="profile_stream")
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

            # 尝试提取画像数据
            new_profile = profile_agent.extract_profile_json(full_content)
            if new_profile:
                merged_profile = {**profile_data, **new_profile}
                for key in list(merged_profile.keys()):
                    if not merged_profile[key] and profile_data.get(key):
                        merged_profile[key] = profile_data[key]
                update_profile(request.user_id, merged_profile)

                # 从显示内容中去掉JSON部分
                display_content = _strip_json_from_content(full_content)

                # 根据缺失维度生成建议问题
                suggested = _generate_suggested_questions(merged_profile, request.message)
                suggestion_type = "deep" if _is_profile_complete(merged_profile) else "fill"

                data = json.dumps({
                    "content": display_content,
                    "done": True,
                    "profile_data": merged_profile,
                    "has_profile_update": True,
                    "replace_content": True,
                    "suggested_questions": suggested,
                    "suggestion_type": suggestion_type
                }, ensure_ascii=False)
            else:
                # 根据当前画像缺失维度生成建议问题
                suggested = _generate_suggested_questions(profile_data, request.message)
                suggestion_type = "deep" if _is_profile_complete(profile_data) else "fill"

                data = json.dumps({
                    "content": "",
                    "done": True,
                    "has_profile_update": False,
                    "suggested_questions": suggested,
                    "suggestion_type": suggestion_type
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
            "message": f"画像对话失败: {str(e)}",
            "data": {}
        }


@router.delete("/{user_id}")
def delete_profile_api(user_id: str, current_user: dict = Depends(get_current_user)):
    """重置学生画像"""
    try:
        success = delete_profile(user_id)
        if success:
            return {"code": 1000, "message": "画像已重置", "data": {}}
        return {"code": 3003, "message": "画像不存在", "data": {}}
    except Exception as e:
        return {"code": 4000, "message": f"重置画像失败: {str(e)}", "data": {}}


@router.put("/update")
def update_profile_api(request: ProfileUpdateRequest, current_user: dict = Depends(get_current_user)):
    """手动更新画像维度"""
    request.user_id = request.user_id or current_user["user_id"]
    try:
        success = update_profile(
            request.user_id,
            request.profile_data,
            request.major,
            request.course
        )
        if success:
            return {
                "code": 1000,
                "message": "画像更新成功",
                "data": {"profile_data": request.profile_data}
            }
        return {
            "code": 4000,
            "message": "画像更新失败",
            "data": {}
        }
    except Exception as e:
        return {
            "code": 4000,
            "message": f"画像更新失败: {str(e)}",
            "data": {}
        }
