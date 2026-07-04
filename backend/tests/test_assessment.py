"""
学习评估模块单元测试
覆盖 _calc_knowledge_score 的 knowledge_points 聚合
和 _calc_continuity_score 的 best_period 时段聚合
"""
import sys
import os
from datetime import datetime, timedelta
from unittest.mock import MagicMock

# 将项目根目录加入 sys.path，便于导入 backend 模块
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))


def test_knowledge_score_returns_knowledge_points():
    """_calc_knowledge_score 返回 5 元组，第 5 项为 knowledge_points 列表"""
    from backend.api.assessment import _calc_knowledge_score

    db = MagicMock()
    # 模拟路径查询返回 2 条路径
    db.fetch_all.side_effect = [
        [{"id": 1}, {"id": 2}],  # 第一次调用：路径列表
        # 第二次调用：节点列表
        [
            {"path_id": 1, "status": "completed", "mastery_level": 0.8, "knowledge_point": "变量"},
            {"path_id": 1, "status": "pending", "mastery_level": 0.2, "knowledge_point": "函数"},
            {"path_id": 2, "status": "completed", "mastery_level": 0.6, "knowledge_point": "变量"},
        ],
    ]

    result = _calc_knowledge_score(db, "user1")
    assert len(result) == 5, "应返回 5 元组"
    score, total_nodes, completed_nodes, avg_mastery, knowledge_points = result

    assert total_nodes == 3
    assert completed_nodes == 2
    assert isinstance(knowledge_points, list)
    # "变量" 出现 2 次，平均掌握度 = (0.8 + 0.6) / 2 = 0.7
    # "函数" 出现 1 次，掌握度 = 0.2
    kp_names = [kp["name"] for kp in knowledge_points]
    assert "变量" in kp_names
    assert "函数" in kp_names
    # 按掌握度降序排列
    assert knowledge_points[0]["mastery"] >= knowledge_points[-1]["mastery"]
    # 验证"变量"的聚合掌握度
    var_kp = next(kp for kp in knowledge_points if kp["name"] == "变量")
    assert abs(var_kp["mastery"] - 0.7) < 0.01


def test_knowledge_score_empty_paths():
    """无学习路径时返回空 knowledge_points"""
    from backend.api.assessment import _calc_knowledge_score

    db = MagicMock()
    db.fetch_all.return_value = []

    result = _calc_knowledge_score(db, "user1")
    assert len(result) == 5
    score, total_nodes, completed_nodes, avg_mastery, knowledge_points = result
    assert score == 0
    assert knowledge_points == []


def test_knowledge_score_knowledge_point_limit():
    """knowledge_points 按掌握度降序，最多返回 10 个"""
    from backend.api.assessment import _calc_knowledge_score

    db = MagicMock()
    # 构造 15 个不同的知识点
    nodes = []
    for i in range(15):
        nodes.append({
            "path_id": 1, "status": "completed",
            "mastery_level": i * 0.05,
            "knowledge_point": f"知识点{i}"
        })
    db.fetch_all.side_effect = [
        [{"id": 1}],
        nodes,
    ]

    result = _calc_knowledge_score(db, "user1")
    knowledge_points = result[4]
    assert len(knowledge_points) <= 10
    # 降序排列
    for i in range(len(knowledge_points) - 1):
        assert knowledge_points[i]["mastery"] >= knowledge_points[i + 1]["mastery"]


def test_continuity_score_returns_best_period():
    """_calc_continuity_score 返回 4 元组，第 4 项为 best_period 字符串"""
    from backend.api.assessment import _calc_continuity_score

    # 构造学习记录：大部分在晚间 20 点
    now = datetime.now()
    records = []
    for i in range(10):
        ct = (now - timedelta(days=i)).replace(hour=20, minute=0, second=0)
        records.append({
            "create_time": ct,
            "duration_seconds": 1800,
        })
    # 几条在上午 10 点
    for i in range(3):
        ct = (now - timedelta(days=i)).replace(hour=10, minute=0, second=0)
        records.append({
            "create_time": ct,
            "duration_seconds": 1200,
        })

    result = _calc_continuity_score(records)
    assert len(result) == 4, "应返回 4 元组"
    score, active_days, daily_avg_minutes, best_period = result

    assert isinstance(best_period, str)
    assert best_period != "暂无数据", "有记录时不应返回'暂无数据'"
    # 晚间 18-22 点活动最多
    assert "晚间" in best_period


def test_continuity_score_no_records():
    """无记录时 best_period 为'暂无数据'"""
    from backend.api.assessment import _calc_continuity_score

    result = _calc_continuity_score([])
    score, active_days, daily_avg_minutes, best_period = result

    assert score == 0
    assert active_days == 0
    assert best_period == "暂无数据"


def test_continuity_score_best_period_format():
    """best_period 格式应为 '时段名 HH-HH 点'"""
    from backend.api.assessment import _calc_continuity_score

    now = datetime.now()
    # 全部在凌晨 2 点
    records = [
        {"create_time": now - timedelta(days=1), "duration_seconds": 600},
        {"create_time": now - timedelta(days=2), "duration_seconds": 600},
    ]
    # 修正小时为凌晨
    for r in records:
        r["create_time"] = r["create_time"].replace(hour=2, minute=0, second=0)

    result = _calc_continuity_score(records)
    best_period = result[3]
    assert "凌晨" in best_period
    assert "点" in best_period


if __name__ == '__main__':
    # 简单运行器
    test_knowledge_score_returns_knowledge_points()
    print("✓ test_knowledge_score_returns_knowledge_points")
    test_knowledge_score_empty_paths()
    print("✓ test_knowledge_score_empty_paths")
    test_knowledge_score_knowledge_point_limit()
    print("✓ test_knowledge_score_knowledge_point_limit")
    test_continuity_score_returns_best_period()
    print("✓ test_continuity_score_returns_best_period")
    test_continuity_score_no_records()
    print("✓ test_continuity_score_no_records")
    test_continuity_score_best_period_format()
    print("✓ test_continuity_score_best_period_format")
    print("\n全部测试通过！")
