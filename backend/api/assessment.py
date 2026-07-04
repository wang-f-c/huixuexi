import logging
import json
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional
from backend.api.auth import get_current_user
from backend.db.mysql import MySQLManager

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/assessment", tags=["学习评估"])

EXPECTED_RESOURCE_TYPES = {"document", "mindmap", "quiz", "reading"}
ACTIVITY_TYPES = {"study", "quiz", "practice", "qa"}
OPTIMAL_DAILY_MINUTES = 90
MAX_DAILY_MINUTES = 240


class EvaluateRequest(BaseModel):
    user_id: Optional[str] = None


def _calc_knowledge_score(db: MySQLManager, user_id: str) -> tuple:
    paths = db.fetch_all(
        "SELECT id FROM tb_learning_path WHERE user_id = %s",
        (user_id,)
    )
    if not paths:
        return 0, 0, 0, 0.0, []

    path_ids = [p["id"] for p in paths]
    # 批量查询所有路径的节点，避免N+1问题
    placeholders = ",".join(["%s"] * len(path_ids))
    all_nodes = db.fetch_all(
        f"SELECT path_id, status, mastery_level, knowledge_point FROM tb_learning_node WHERE path_id IN ({placeholders})",
        tuple(path_ids)
    )

    # 按path_id分组
    from collections import defaultdict
    nodes_by_path = defaultdict(list)
    for node in all_nodes:
        nodes_by_path[node["path_id"]].append(node)

    total_nodes = 0
    completed_nodes = 0
    mastery_sum = 0.0
    # 按 knowledge_point 聚合掌握度
    kp_stats = defaultdict(lambda: {"count": 0, "mastery_sum": 0.0})
    for path_id in path_ids:
        nodes = nodes_by_path.get(path_id, [])
        total_nodes += len(nodes)
        completed_nodes += sum(1 for n in nodes if n.get("status") == "completed")
        for n in nodes:
            ml = n.get("mastery_level")
            try:
                ml_val = float(ml) if ml is not None else 0.0
            except (TypeError, ValueError):
                ml_val = 0.0
            mastery_sum += ml_val
            kp = (n.get("knowledge_point") or "").strip()
            if kp:
                kp_stats[kp]["count"] += 1
                kp_stats[kp]["mastery_sum"] += ml_val

    completion_rate = completed_nodes / max(total_nodes, 1)
    avg_mastery = mastery_sum / max(total_nodes, 1)
    score = min(100, int(completion_rate * 60 + avg_mastery * 40))

    # 构造 knowledge_points 列表，按掌握度降序取前 10
    knowledge_points = []
    for kp, st in kp_stats.items():
        avg_kp_mastery = st["mastery_sum"] / max(st["count"], 1)
        knowledge_points.append({"name": kp, "mastery": round(avg_kp_mastery, 3)})
    knowledge_points.sort(key=lambda x: x["mastery"], reverse=True)
    knowledge_points = knowledge_points[:10]

    return score, total_nodes, completed_nodes, avg_mastery, knowledge_points


def _calc_efficiency_score(records: list, completion_rate: float) -> tuple:
    total_activities = len(records)
    if total_activities == 0:
        return 0, 0, 0, 0, 0

    study_count = sum(1 for r in records if r.get("activity_type") == "study")
    quiz_count = sum(1 for r in records if r.get("activity_type") == "quiz")
    qa_count = sum(1 for r in records if r.get("activity_type") == "qa")

    earliest = None
    for r in records:
        ct = r.get("create_time")
        if ct:
            try:
                if hasattr(ct, "year"):
                    dt = ct
                else:
                    dt = datetime.strptime(str(ct)[:19], "%Y-%m-%d %H:%M:%S")
                if earliest is None or dt < earliest:
                    earliest = dt
            except Exception:
                pass

    if earliest:
        weeks = max((datetime.now() - earliest).days / 7, 0.1)
    else:
        weeks = 1.0
    activities_per_week = total_activities / weeks
    activity_freq_normalized = min(1.0, activities_per_week / 20)

    unique_types = set(r.get("activity_type", "") for r in records if r.get("activity_type"))
    diversity_normalized = len(unique_types & ACTIVITY_TYPES) / len(ACTIVITY_TYPES)

    score = min(100, int(activity_freq_normalized * 40 + completion_rate * 30 + diversity_normalized * 30))
    return score, study_count, quiz_count, qa_count, total_activities


def _calc_resource_score(db: MySQLManager, user_id: str) -> tuple:
    resources = db.fetch_all(
        "SELECT resource_type, COUNT(*) as count FROM tb_generated_resource WHERE user_id = %s GROUP BY resource_type",
        (user_id,)
    )
    resource_stats = {r["resource_type"]: r["count"] for r in resources}
    total_resources = sum(resource_stats.values())

    covered_types = len(set(resource_stats.keys()) & EXPECTED_RESOURCE_TYPES)
    coverage_ratio = covered_types / len(EXPECTED_RESOURCE_TYPES)

    resource_count_normalized = min(1.0, total_resources / 10)

    score = min(100, int(coverage_ratio * 60 + resource_count_normalized * 40))
    return score, total_resources, resource_stats


def _calc_continuity_score(records: list) -> tuple:
    thirty_days_ago = datetime.now() - timedelta(days=30)
    active_dates = set()
    total_duration_seconds = 0
    # 按小时段聚合学习活动数，找出最佳学习时段
    from collections import Counter
    hour_counts = Counter()

    for r in records:
        ct = r.get("create_time")
        if not ct:
            continue
        try:
            if hasattr(ct, "strftime"):
                date_str = ct.strftime("%Y-%m-%d")
                dt = ct
            else:
                date_str = str(ct)[:10]
                dt = datetime.strptime(str(ct)[:19], "%Y-%m-%d %H:%M:%S")
            if dt >= thirty_days_ago:
                active_dates.add(date_str)
                hour_counts[dt.hour] += 1
        except Exception:
            continue

        dur = r.get("duration_seconds")
        try:
            if dur and hasattr(dur, "__float__"):
                dur_val = float(dur)
            else:
                dur_val = 0.0
        except (TypeError, ValueError):
            dur_val = 0.0
        total_duration_seconds += dur_val

    active_days_ratio = len(active_dates) / 30
    daily_avg_minutes = (total_duration_seconds / 30) / 60

    # 如果没有时长数据但存在活动记录，按每日10分钟估算
    if daily_avg_minutes <= 0 and len(active_dates) > 0:
        daily_avg_minutes = round(len(active_dates) * 10 / 30, 1)

    if daily_avg_minutes <= 0:
        reasonableness = 0.0
    elif daily_avg_minutes <= OPTIMAL_DAILY_MINUTES:
        reasonableness = daily_avg_minutes / OPTIMAL_DAILY_MINUTES
    elif daily_avg_minutes <= MAX_DAILY_MINUTES:
        overshoot = (daily_avg_minutes - OPTIMAL_DAILY_MINUTES) / (MAX_DAILY_MINUTES - OPTIMAL_DAILY_MINUTES)
        reasonableness = 1.0 - overshoot * 0.5
    else:
        reasonableness = 0.3

    score = min(100, int(active_days_ratio * 70 + reasonableness * 30))

    # 计算最佳学习时段
    best_period = "暂无数据"
    if hour_counts:
        # 把 24 小时按 2 小时段聚合，找出最活跃时段
        period_ranges = [
            (0, 6, "凌晨"),
            (6, 9, "早晨"),
            (9, 12, "上午"),
            (12, 14, "中午"),
            (14, 18, "下午"),
            (18, 22, "晚间"),
            (22, 24, "深夜"),
        ]
        period_counts = []
        for start, end, label in period_ranges:
            cnt = sum(hour_counts.get(h, 0) for h in range(start, end))
            period_counts.append((label, start, end, cnt))
        best = max(period_counts, key=lambda x: x[3])
        if best[3] > 0:
            best_period = f"{best[0]} {best[1]:02d}-{best[2]:02d} 点"

    return score, len(active_dates), daily_avg_minutes, best_period


def _calc_goal_achievement_score(db: MySQLManager, user_id: str, profile: dict) -> tuple:
    learning_goals = profile.get("learning_goals", [])
    if not learning_goals or not isinstance(learning_goals, list):
        return 0, 0, 0, []

    completed_goals = 0
    in_progress_goals = 0
    goal_details = []

    for goal in learning_goals:
        goal_str = str(goal).lower()
        nodes = db.fetch_all(
            "SELECT n.status, n.mastery_level FROM tb_learning_node n JOIN tb_learning_path p ON n.path_id = p.id WHERE p.user_id = %s AND (LOWER(n.title) LIKE %s OR LOWER(n.knowledge_point) LIKE %s)",
            (user_id, f'%{goal_str}%', f'%{goal_str}%')
        )

        if nodes:
            completed = sum(1 for n in nodes if n.get("status") == "completed")
            total = len(nodes)
            if completed == total and total > 0:
                completed_goals += 1
                goal_details.append({"goal": goal, "status": "completed", "progress": 100})
            elif completed > 0:
                in_progress_goals += 1
                progress = int(completed / total * 100)
                goal_details.append({"goal": goal, "status": "in_progress", "progress": progress})
            else:
                goal_details.append({"goal": goal, "status": "not_started", "progress": 0})
        else:
            goal_details.append({"goal": goal, "status": "no_path", "progress": 0})

    total_goals = len(learning_goals)
    completion_rate = completed_goals / max(total_goals, 1)
    progress_rate = (completed_goals + in_progress_goals * 0.5) / max(total_goals, 1)

    score = min(100, int(completion_rate * 60 + progress_rate * 40))
    return score, total_goals, completed_goals, goal_details


def _calc_style_match_score(db: MySQLManager, user_id: str, profile: dict) -> tuple:
    cognitive_style = profile.get("cognitive_style", "")
    if not cognitive_style:
        return 0, "", 0, 0

    resources = db.fetch_all(
        "SELECT resource_type, COUNT(*) as count FROM tb_generated_resource WHERE user_id = %s GROUP BY resource_type",
        (user_id,)
    )
    resource_stats = {r["resource_type"]: r["count"] for r in resources}
    total_resources = sum(resource_stats.values())

    style_resource_map = {
        "视觉型(偏好图表/视频)": ["mindmap", "video", "document"],
        "听觉型(偏好讲解/音频)": ["document", "reading"],
        "动手型(偏好实操/练习)": ["code", "quiz"],
        "阅读型(偏好文档/书籍)": ["document", "reading"],
    }

    matched_style = ""
    matched_count = 0
    for style, preferred_types in style_resource_map.items():
        # 精确匹配或关键词匹配
        if cognitive_style == style or cognitive_style in style or any(kw in cognitive_style for kw in style.split("(")[0]):
            matched_style = style
            for rt in preferred_types:
                matched_count += resource_stats.get(rt, 0)
            break

    if not matched_style:
        matched_count = total_resources

    match_ratio = matched_count / max(total_resources, 1)
    diversity = len(set(resource_stats.keys()) & {"document", "mindmap", "quiz", "code"})
    diversity_bonus = min(diversity / 4, 1.0) * 20

    score = min(100, int(match_ratio * 60 + diversity_bonus + 20))
    return score, cognitive_style, matched_count, total_resources


@router.post("/evaluate")
def evaluate(request: EvaluateRequest, current_user: dict = Depends(get_current_user)):
    request.user_id = request.user_id or current_user["user_id"]
    try:
        db = MySQLManager()

        records = db.fetch_all(
            "SELECT * FROM tb_learning_record WHERE user_id = %s ORDER BY create_time DESC LIMIT 100",
            (request.user_id,)
        )

        knowledge_score, total_nodes, completed_nodes, avg_mastery, knowledge_points = _calc_knowledge_score(db, request.user_id)
        completion_rate = completed_nodes / max(total_nodes, 1)

        efficiency_score, study_count, quiz_count, qa_count, total_activities = _calc_efficiency_score(records, completion_rate)

        resource_score, total_resources, resource_stats = _calc_resource_score(db, request.user_id)

        continuity_score, active_days, daily_avg_minutes, best_period = _calc_continuity_score(records)

        profile_record = db.fetch_one(
            "SELECT profile_data FROM tb_student_profile WHERE user_id = %s",
            (request.user_id,)
        )
        profile = {}
        if profile_record and profile_record.get("profile_data"):
            profile = profile_record["profile_data"]
            if isinstance(profile, str):
                profile = json.loads(profile)

        goal_score, total_goals, completed_goals, goal_details = _calc_goal_achievement_score(db, request.user_id, profile)
        style_score, cognitive_style, matched_count, total_style_resources = _calc_style_match_score(db, request.user_id, profile)

        overall_score = int(
            knowledge_score * 0.25 + efficiency_score * 0.15 +
            resource_score * 0.15 + continuity_score * 0.15 +
            goal_score * 0.15 + style_score * 0.15
        )

        weak_points = []
        error_patterns = profile.get("error_patterns", [])
        if isinstance(error_patterns, list):
            weak_points.extend(error_patterns[:3])
        if knowledge_score < 60:
            weak_points.append("知识掌握度偏低")
        if efficiency_score < 40:
            weak_points.append("学习活动不足")
        if continuity_score < 30:
            weak_points.append("学习连续性差")
        if goal_score < 40:
            weak_points.append("学习目标达成度低")
        if style_score < 40:
            weak_points.append("学习资源与认知风格不匹配")

        suggestions = []
        if knowledge_score < 60:
            suggestions.append("建议完成更多学习节点，巩固基础知识")
        if quiz_count < 3:
            suggestions.append("建议多做练习题，通过测试检验学习效果")
        if qa_count < 2:
            suggestions.append("遇到问题及时向智能辅导提问，加深理解")
        if total_resources < 3:
            suggestions.append("建议使用资源中心生成更多学习资料")
        if continuity_score < 50:
            suggestions.append("建议每天坚持学习，保持学习连续性")
        if goal_score < 50:
            suggestions.append("建议制定明确的学习目标，并按路径逐步完成")
        if style_score < 50:
            suggestions.append("建议根据自身认知风格选择更适合的学习资源类型")
        if not suggestions:
            suggestions.append("学习状态良好，继续保持！")

        assessment_data = {
            "overall_score": overall_score,
            "dimensions": {
                "knowledge": knowledge_score,
                "efficiency": efficiency_score,
                "resource_usage": resource_score,
                "continuity": continuity_score,
                "goal_achievement": goal_score,
                "style_match": style_score
            },
            "weak_points": weak_points,
            "suggestions": suggestions,
            "knowledge_points": knowledge_points,
            "study_habits": {
                "best_period": best_period,
                "avg_duration": round(daily_avg_minutes, 1),
                "weekly_days": round(active_days / 30 * 7, 1),
                "total_days": active_days
            },
            "stats": {
                "total_nodes": total_nodes,
                "completed_nodes": completed_nodes,
                "avg_mastery": round(avg_mastery, 3),
                "total_resources": total_resources,
                "total_activities": total_activities,
                "resource_stats": resource_stats,
                "study_count": study_count,
                "quiz_count": quiz_count,
                "qa_count": qa_count,
                "active_days_30d": active_days,
                "daily_avg_minutes": round(daily_avg_minutes, 1),
                "total_goals": total_goals,
                "completed_goals": completed_goals,
                "goal_details": goal_details,
                "cognitive_style": cognitive_style,
                "style_matched_resources": matched_count,
                "style_total_resources": total_style_resources
            }
        }

        dimensions_json = json.dumps(assessment_data["dimensions"], ensure_ascii=False)
        weak_points_json = json.dumps(weak_points, ensure_ascii=False)
        suggestions_json = json.dumps(suggestions, ensure_ascii=False)
        # detail 中同时保存 stats、knowledge_points、study_habits，供 get_report 读取
        detail_data = {
            **assessment_data["stats"],
            "knowledge_points": knowledge_points,
            "study_habits": assessment_data["study_habits"]
        }
        detail_json = json.dumps(detail_data, ensure_ascii=False)

        # 获取上一次评估的维度数据，用于能力对比
        previous_dimensions = {}
        try:
            prev_report = db.fetch_one(
                "SELECT dimensions FROM tb_assessment WHERE user_id = %s ORDER BY evaluated_at DESC LIMIT 1",
                (request.user_id,)
            )
            if prev_report and prev_report.get("dimensions"):
                prev_dims = prev_report["dimensions"]
                if isinstance(prev_dims, str):
                    previous_dimensions = json.loads(prev_dims)
                else:
                    previous_dimensions = prev_dims
        except Exception as prev_err:
            logger.warning(f"获取上次评估数据失败: {prev_err}")

        assessment_data["previous_dimensions"] = previous_dimensions

        try:
            db.execute(
                """INSERT INTO tb_assessment (user_id, overall_score, dimensions, weak_points, suggestions, detail)
                   VALUES (%s, %s, %s, %s, %s, %s)""",
                (request.user_id, overall_score,
                 dimensions_json, weak_points_json, suggestions_json, detail_json)
            )
        except Exception as insert_err:
            logger.warning(f"INSERT新记录失败，降级为ON DUPLICATE KEY UPDATE: {insert_err}")
            db.execute(
                """INSERT INTO tb_assessment (user_id, overall_score, dimensions, weak_points, suggestions, detail)
                   VALUES (%s, %s, %s, %s, %s, %s)
                   ON DUPLICATE KEY UPDATE overall_score=%s, dimensions=%s, weak_points=%s,
                   suggestions=%s, detail=%s, evaluated_at=NOW()""",
                (request.user_id, overall_score,
                 dimensions_json, weak_points_json, suggestions_json, detail_json,
                 overall_score,
                 dimensions_json, weak_points_json, suggestions_json, detail_json)
            )

        if overall_score < 60:
            _adjust_learning_path(request.user_id, weak_points, db)

        return {
            "code": 1000,
            "message": "评估完成",
            "data": assessment_data
        }
    except Exception as e:
        logger.error(f"学习评估失败: {e}")
        return {"code": 2000, "message": f"评估失败: {str(e)}", "data": {}}


@router.get("/report")
def get_report(current_user: dict = Depends(get_current_user), user_id: str = None, assessment_id: int = None):
    uid = user_id or current_user["user_id"]
    try:
        db = MySQLManager()
        if assessment_id:
            report = db.fetch_one(
                "SELECT * FROM tb_assessment WHERE id = %s AND user_id = %s",
                (assessment_id, uid)
            )
        else:
            report = db.fetch_one(
                "SELECT * FROM tb_assessment WHERE user_id = %s ORDER BY evaluated_at DESC LIMIT 1",
                (uid,)
            )
        if not report:
            return {"code": 3003, "message": "暂无评估报告，请先执行评估", "data": {}}

        for key in ["dimensions", "weak_points", "suggestions", "detail"]:
            if key in report and isinstance(report[key], str):
                try:
                    report[key] = json.loads(report[key])
                except Exception:
                    pass

        # 从 detail 中提取 knowledge_points 和 study_habits 到顶层，保持与 evaluate 返回结构一致
        detail = report.get("detail") or {}
        if isinstance(detail, dict):
            if "knowledge_points" in detail:
                report["knowledge_points"] = detail["knowledge_points"]
            if "study_habits" in detail:
                report["study_habits"] = detail["study_habits"]

        if "evaluated_at" in report and hasattr(report["evaluated_at"], "strftime"):
            report["evaluated_at"] = report["evaluated_at"].strftime("%Y-%m-%d %H:%M:%S")
        elif "evaluated_at" in report and report["evaluated_at"]:
            report["evaluated_at"] = str(report["evaluated_at"])

        return {"code": 1000, "message": "成功", "data": report}
    except Exception as e:
        return {"code": 4000, "message": f"获取报告失败: {str(e)}", "data": {}}


@router.get("/history")
def get_history(current_user: dict = Depends(get_current_user), user_id: str = None, limit: int = 10):
    uid = user_id or current_user["user_id"]
    try:
        db = MySQLManager()
        rows = db.fetch_all(
            "SELECT id, overall_score, dimensions, evaluated_at FROM tb_assessment WHERE user_id = %s ORDER BY evaluated_at DESC LIMIT %s",
            (uid, limit)
        )
        for row in rows:
            if "dimensions" in row and isinstance(row["dimensions"], str):
                try:
                    row["dimensions"] = json.loads(row["dimensions"])
                except Exception:
                    row["dimensions"] = {}
            if "evaluated_at" in row and hasattr(row["evaluated_at"], "strftime"):
                row["evaluated_at"] = row["evaluated_at"].strftime("%Y-%m-%d %H:%M:%S")
            elif "evaluated_at" in row and row["evaluated_at"]:
                row["evaluated_at"] = str(row["evaluated_at"])
        return {"code": 1000, "message": "成功", "data": rows}
    except Exception as e:
        return {"code": 4000, "message": f"获取历史记录失败: {str(e)}", "data": []}


@router.get("/trend")
def get_trend(current_user: dict = Depends(get_current_user), user_id: str = None, days: int = 30):
    uid = user_id or current_user["user_id"]
    try:
        db = MySQLManager()
        records = db.fetch_all(
            """SELECT DATE(create_time) as date, COUNT(*) as count,
                      activity_type
               FROM tb_learning_record
               WHERE user_id = %s AND create_time >= DATE_SUB(NOW(), INTERVAL %s DAY)
               GROUP BY DATE(create_time), activity_type
               ORDER BY date""",
            (uid, days)
        )

        assessments = db.fetch_all(
            """SELECT DATE(evaluated_at) as date, overall_score
               FROM tb_assessment
               WHERE user_id = %s AND evaluated_at >= DATE_SUB(NOW(), INTERVAL %s DAY)
               ORDER BY date""",
            (uid, days)
        )

        dates = []
        activity_counts = []
        score_map = {}

        for a in assessments:
            date_str = str(a["date"]) if a.get("date") else ""
            if date_str:
                score_map[date_str] = a["overall_score"]

        daily_activities = {}
        for r in records:
            date_str = str(r["date"]) if r.get("date") else ""
            if date_str:
                daily_activities[date_str] = daily_activities.get(date_str, 0) + r["count"]

        all_dates = sorted(set(list(daily_activities.keys()) + list(score_map.keys())))
        for d in all_dates:
            dates.append(d)
            activity_counts.append(daily_activities.get(d, 0))

        scores = [score_map.get(d, None) for d in dates]

        return {
            "code": 1000,
            "message": "成功",
            "data": {
                "dates": dates,
                "activities": activity_counts,
                "scores": scores,
                "days": days
            }
        }
    except Exception as e:
        return {"code": 4000, "message": f"获取趋势失败: {str(e)}", "data": {}}


def _adjust_learning_path(user_id: str, weak_points: list, db: MySQLManager):
    try:
        active_paths = db.fetch_all(
            "SELECT id FROM tb_learning_path WHERE user_id = %s AND status IN ('active', 'in_progress')",
            (user_id,)
        )

        for path in active_paths:
            all_nodes = db.fetch_all(
                "SELECT id, node_order, title, knowledge_point, status, mastery_level FROM tb_learning_node WHERE path_id = %s ORDER BY node_order ASC",
                (path["id"],)
            )

            if not all_nodes:
                next_order = 1
                for i, wp in enumerate(weak_points[:2]):
                    db.execute(
                        """INSERT INTO tb_learning_node
                           (path_id, node_order, title, knowledge_point, estimated_minutes, mastery_level, status)
                           VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                        (path["id"], next_order + i,
                         f"补充学习: {wp}", wp, 30, 0.0, "pending")
                    )
                continue

            for wp in weak_points[:3]:
                insert_pos = _find_insert_position(all_nodes, wp)
                if insert_pos is None:
                    continue

                for node in all_nodes:
                    if node["node_order"] >= insert_pos:
                        db.execute(
                            "UPDATE tb_learning_node SET node_order = node_order + 1 WHERE id = %s",
                            (node["id"],)
                        )

                db.execute(
                    """INSERT INTO tb_learning_node
                       (path_id, node_order, title, knowledge_point, estimated_minutes, mastery_level, status)
                       VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                    (path["id"], insert_pos,
                     f"针对性强化: {wp}", wp, 25, 0.0, "pending")
                )

                all_nodes = db.fetch_all(
                    "SELECT id, node_order, title, knowledge_point, status, mastery_level FROM tb_learning_node WHERE path_id = %s ORDER BY node_order ASC",
                    (path["id"],)
                )

            logger.info(f"路径 {path['id']} 已根据薄弱知识点插入针对性节点")
    except Exception as e:
        logger.error(f"路径调整失败: {e}")


def _find_insert_position(all_nodes: list, weak_point: str) -> int:
    if not all_nodes:
        return 1

    best_idx = None
    best_score = 0.0

    for i, node in enumerate(all_nodes):
        kp = node.get("knowledge_point", "") or ""
        title = node.get("title", "") or ""
        combined = f"{kp} {title}".lower()
        wp_lower = weak_point.lower()

        overlap = 0.0
        for word in wp_lower.split():
            if word in combined:
                overlap += 1.0
        if overlap > best_score:
            best_score = overlap
            best_idx = i

    if best_idx is not None and best_score > 0:
        if all_nodes[best_idx].get("status") == "completed":
            for j in range(best_idx + 1, len(all_nodes)):
                if all_nodes[j].get("status") != "completed":
                    return all_nodes[j]["node_order"]
            return all_nodes[-1]["node_order"] + 1
        else:
            return all_nodes[best_idx]["node_order"]
    else:
        first_incomplete = None
        for node in all_nodes:
            if node.get("status") != "completed":
                first_incomplete = node
                break
        if first_incomplete:
            return first_incomplete["node_order"]
        return all_nodes[-1]["node_order"] + 1
