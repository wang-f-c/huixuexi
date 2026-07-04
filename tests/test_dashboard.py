"""
Dashboard 功能测试
- 连续学习天数计算
- 今日学习统计
- 活动描述生成
- 待办节点获取
"""
import pytest
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock


class TestStreakDays:
    """测试连续学习天数计算"""

    def test_no_records(self):
        from backend.api.dashboard import _calc_streak_days
        assert _calc_streak_days([]) == 0

    def test_streak_today(self):
        from backend.api.dashboard import _calc_streak_days
        today = datetime.now()
        records = [
            {"create_time": today},
            {"create_time": today - timedelta(days=1)},
            {"create_time": today - timedelta(days=2)},
        ]
        assert _calc_streak_days(records) == 3

    def test_streak_from_yesterday(self):
        from backend.api.dashboard import _calc_streak_days
        today = datetime.now()
        records = [
            {"create_time": today - timedelta(days=1)},
            {"create_time": today - timedelta(days=2)},
        ]
        assert _calc_streak_days(records) == 2

    def test_streak_broken(self):
        from backend.api.dashboard import _calc_streak_days
        today = datetime.now()
        records = [
            {"create_time": today},
            {"create_time": today - timedelta(days=2)},  # 中间断了一天
        ]
        assert _calc_streak_days(records) == 1

    def test_streak_with_string_dates(self):
        from backend.api.dashboard import _calc_streak_days
        today = datetime.now()
        records = [
            {"create_time": today.strftime("%Y-%m-%d %H:%M:%S")},
            {"create_time": (today - timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")},
        ]
        assert _calc_streak_days(records) == 2

    def test_streak_none_create_time(self):
        from backend.api.dashboard import _calc_streak_days
        records = [{"create_time": None}, {"create_time": datetime.now()}]
        assert _calc_streak_days(records) == 1


class TestTodayStats:
    """测试今日学习统计"""

    def test_no_records(self):
        from backend.api.dashboard import _calc_today_stats
        result = _calc_today_stats([])
        assert result["today_minutes"] == 0
        assert result["today_activities"] == 0

    def test_today_records(self):
        from backend.api.dashboard import _calc_today_stats
        now = datetime.now()
        records = [
            {"create_time": now, "duration_seconds": 300},
            {"create_time": now, "duration_seconds": 600},
        ]
        result = _calc_today_stats(records)
        assert result["today_minutes"] == 15.0
        assert result["today_activities"] == 2

    def test_yesterday_records_excluded(self):
        from backend.api.dashboard import _calc_today_stats
        yesterday = datetime.now() - timedelta(days=1)
        records = [{"create_time": yesterday, "duration_seconds": 300}]
        result = _calc_today_stats(records)
        assert result["today_minutes"] == 0
        assert result["today_activities"] == 0

    def test_none_duration(self):
        from backend.api.dashboard import _calc_today_stats
        now = datetime.now()
        records = [{"create_time": now, "duration_seconds": None}]
        result = _calc_today_stats(records)
        assert result["today_minutes"] == 0
        assert result["today_activities"] == 1


class TestActivityDesc:
    """测试活动描述生成"""

    def test_quiz_with_detail(self):
        from backend.api.dashboard import _get_activity_desc
        desc = _get_activity_desc("quiz", {"accuracy": "80%"})
        assert "80%" in desc

    def test_quiz_no_detail(self):
        from backend.api.dashboard import _get_activity_desc
        desc = _get_activity_desc("quiz", {})
        assert "答题" in desc

    def test_study_with_detail(self):
        from backend.api.dashboard import _get_activity_desc
        desc = _get_activity_desc("study", {"topic": "Python"})
        assert "Python" in desc

    def test_resource_view_with_detail(self):
        from backend.api.dashboard import _get_activity_desc
        desc = _get_activity_desc("resource_view", {"resource_type": "文档", "title": "Python入门"})
        assert "Python入门" in desc

    def test_path_progress_with_detail(self):
        from backend.api.dashboard import _get_activity_desc
        desc = _get_activity_desc("path_progress", {"node_title": "基础语法"})
        assert "基础语法" in desc

    def test_qa_with_detail(self):
        from backend.api.dashboard import _get_activity_desc
        desc = _get_activity_desc("qa", {"question": "什么是递归？"})
        assert "递归" in desc

    def test_unknown_type(self):
        from backend.api.dashboard import _get_activity_desc
        desc = _get_activity_desc("unknown_type", {})
        assert desc == "unknown_type"


class TestPendingNodes:
    """测试待办节点获取"""

    @patch("backend.api.dashboard.get_learning_paths")
    @patch("backend.api.dashboard.get_learning_nodes")
    def test_no_paths(self, mock_nodes, mock_paths):
        from backend.api.dashboard import _get_pending_nodes
        mock_paths.return_value = []
        result = _get_pending_nodes("user1")
        assert result == []

    @patch("backend.api.dashboard.get_learning_paths")
    @patch("backend.api.dashboard.get_learning_nodes")
    def test_paused_path_skipped(self, mock_nodes, mock_paths):
        from backend.api.dashboard import _get_pending_nodes
        mock_paths.return_value = [{"id": 1, "path_name": "测试", "status": "paused"}]
        result = _get_pending_nodes("user1")
        mock_nodes.assert_not_called()
        assert result == []

    @patch("backend.api.dashboard.get_learning_paths")
    @patch("backend.api.dashboard.get_learning_nodes")
    def test_pending_nodes_found(self, mock_nodes, mock_paths):
        from backend.api.dashboard import _get_pending_nodes
        mock_paths.return_value = [{"id": 1, "path_name": "Python入门", "status": "active"}]
        mock_nodes.return_value = [
            {"id": 1, "title": "基础语法", "knowledge_point": "变量", "status": "pending", "estimated_minutes": 30},
            {"id": 2, "title": "函数", "knowledge_point": "def", "status": "completed", "estimated_minutes": 45},
            {"id": 3, "title": "类", "knowledge_point": "class", "status": "active", "estimated_minutes": 60},
        ]
        result = _get_pending_nodes("user1")
        assert len(result) == 2
        assert result[0]["node_title"] == "基础语法"
        assert result[1]["node_title"] == "类"
        assert result[0]["path_name"] == "Python入门"

    @patch("backend.api.dashboard.get_learning_paths")
    @patch("backend.api.dashboard.get_learning_nodes")
    def test_max_five_pending(self, mock_nodes, mock_paths):
        from backend.api.dashboard import _get_pending_nodes
        mock_paths.return_value = [{"id": 1, "path_name": "测试", "status": "active"}]
        mock_nodes.return_value = [
            {"id": i, "title": f"节点{i}", "knowledge_point": f"kp{i}", "status": "pending", "estimated_minutes": 30}
            for i in range(10)
        ]
        result = _get_pending_nodes("user1")
        assert len(result) == 5


class TestDashboardAPI:
    """测试Dashboard API端点"""

    @patch("backend.api.dashboard.get_generated_resources")
    @patch("backend.api.dashboard.get_learning_records")
    @patch("backend.api.dashboard.get_learning_paths")
    @patch("backend.api.dashboard.get_or_create_profile")
    def test_overview_success(self, mock_profile, mock_paths, mock_records, mock_resources):
        from backend.api.dashboard import get_dashboard_overview
        mock_profile.return_value = {
            "profile_data": {"knowledge_level": "中级", "cognitive_style": "视觉型"},
            "major": "CS", "course": "", "conversation_count": 5, "update_time": datetime.now()
        }
        mock_paths.return_value = []
        mock_records.return_value = []
        mock_resources.return_value = {"total": 0, "resources": []}

        result = get_dashboard_overview({"user_id": "u1"})
        assert result["code"] == 1000
        assert "streak_days" in result["data"]["learning_stats"]
        assert "today_minutes" in result["data"]["learning_stats"]
        assert "pending_nodes" in result["data"]


def await_sync(coro):
    """辅助函数：同步运行异步函数"""
    import asyncio
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None
    if loop and loop.is_running():
        import concurrent.futures
        with concurrent.futures.ThreadPoolExecutor() as pool:
            future = pool.submit(asyncio.run, coro)
            return future.result()
    else:
        return asyncio.run(coro)
