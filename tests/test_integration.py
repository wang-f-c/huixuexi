"""
集成测试 - 验证完整学习流程（画像→路径→资源→评估）
使用 FastAPI TestClient 进行端到端API测试
"""
import pytest
import sys
import os
import json
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


# ============================================================
# 测试准备：Mock外部依赖
# ============================================================

@pytest.fixture
def mock_model_response():
    """Mock LLM模型调用，避免真实API调用"""
    mock_result = {
        "success": True,
        "content": json.dumps({
            "knowledge_level": "入门",
            "cognitive_style": "视觉型(偏好图表/视频)",
            "error_patterns": ["概念混淆"],
            "learning_goals": ["期末考试"],
            "learning_pace": "适中(平衡深度和进度)",
            "interests": ["算法与数据结构"]
        }, ensure_ascii=False),
        "model": "mock-model"
    }
    return mock_result


@pytest.fixture
def app_client(mock_model_response):
    """创建测试客户端，Mock模型调用"""
    from fastapi.testclient import TestClient

    with patch('backend.core.model.ModelManager.call_qwen', return_value=mock_model_response), \
         patch('backend.core.model.ModelManager.call_doubao', return_value=mock_model_response), \
         patch('backend.core.model.ModelManager.call_deepseek', return_value=mock_model_response), \
         patch('backend.core.model.ModelManager.call_spark', return_value=mock_model_response), \
         patch('backend.core.model.get_model_response', return_value=mock_model_response), \
         patch('backend.db.mysql.MySQLManager.get_connection') as mock_conn:

        # Mock数据库连接
        mock_cursor = MagicMock()
        mock_connection = MagicMock()
        mock_connection.cursor.return_value = mock_cursor
        mock_conn.return_value.__enter__.return_value = mock_connection

        from backend.main import app
        client = TestClient(app)
        yield client


def _get_auth_token(app_client):
    """获取认证token"""
    # 先注册
    app_client.post("/api/v1/auth/register", json={
        "username": f"test_user_{os.getpid()}",
        "password": "Test1234",
        "email": f"test_{os.getpid()}@test.com"
    })
    # 再登录
    response = app_client.post("/api/v1/auth/login", json={
        "username": f"test_user_{os.getpid()}",
        "password": "Test1234"
    })
    data = response.json()
    if data.get("code") == 1000:
        return data["data"]["token"]
    return "mock_token"


# ============================================================
# 测试1：API路由注册完整性
# ============================================================

class TestAPIRoutes:
    """验证所有API端点正确注册"""

    def test_auth_routes_exist(self, app_client):
        """认证路由应存在"""
        r = app_client.post("/api/v1/auth/login", json={"username": "x", "password": "x"})
        assert r.status_code in [200, 401, 422]

    def test_tutor_routes_exist(self, app_client):
        """辅导路由应存在"""
        r = app_client.get("/api/v1/tutor/multimodal-notifications")
        assert r.status_code in [200, 401, 403]

    def test_dashboard_routes_exist(self, app_client):
        """仪表盘路由应存在"""
        r = app_client.get("/api/v1/dashboard/overview")
        assert r.status_code in [200, 401, 403]

    def test_agents_routes_exist(self, app_client):
        """多智能体路由应存在"""
        r = app_client.get("/api/v1/agents/list")
        assert r.status_code in [200, 401, 403]

    def test_profile_routes_exist(self, app_client):
        """画像路由应存在"""
        r = app_client.get("/api/v1/profile/")
        assert r.status_code in [200, 401, 403]

    def test_assessment_routes_exist(self, app_client):
        """评估路由应存在"""
        r = app_client.get("/api/v1/assessment/report")
        assert r.status_code in [200, 401, 403]


# ============================================================
# 测试2：多模态检测集成
# ============================================================

class TestMultimodalIntegration:
    """验证多模态答疑增强的完整流程"""

    def test_detect_mindmap_need(self):
        """检测思维导图需求"""
        from backend.api.tutor import _detect_multimodal_needs
        needs = _detect_multimodal_needs("数据结构的分类体系有哪些？")
        types = [n["type"] for n in needs]
        assert "mindmap" in types

    def test_detect_video_need(self):
        """检测教学动画需求"""
        from backend.api.tutor import _detect_multimodal_needs
        needs = _detect_multimodal_needs("排序算法的执行过程是怎样的？")
        types = [n["type"] for n in needs]
        assert "video" in types

    def test_detect_code_need(self):
        """检测代码示例需求"""
        from backend.api.tutor import _detect_multimodal_needs
        needs = _detect_multimodal_needs("如何用Python实现快速排序代码？")
        types = [n["type"] for n in needs]
        assert "code" in types

    def test_no_need_for_simple_question(self):
        """简单问题不需要多模态"""
        from backend.api.tutor import _detect_multimodal_needs
        needs = _detect_multimodal_needs("你好")
        assert needs == []


# ============================================================
# 测试3：资源推荐匹配集成
# ============================================================

class TestRecommendationIntegration:
    """验证资源推荐匹配逻辑"""

    def test_beginner_gets_document(self):
        """零基础应推荐文档类资源"""
        from backend.api.push import _match_score
        resource = {"topic": "Python入门", "resource_type": "document"}
        profile = {"knowledge_level": "零基础", "interests": [], "learning_goals": []}
        score = _match_score(resource, profile, [])
        assert score >= 1.0

    def test_advanced_gets_code(self):
        """高级应推荐代码类资源"""
        from backend.api.push import _match_score
        resource = {"topic": "算法", "resource_type": "code"}
        profile = {"knowledge_level": "高级", "interests": [], "learning_goals": []}
        score = _match_score(resource, profile, [])
        assert score >= 1.0

    def test_interest_boosts_score(self):
        """兴趣匹配应提升评分"""
        from backend.api.push import _match_score
        resource = {"topic": "深度学习入门", "resource_type": "document"}
        profile_no_interest = {"knowledge_level": "入门", "interests": [], "learning_goals": []}
        profile_with_interest = {"knowledge_level": "入门", "interests": ["人工智能"], "learning_goals": []}
        score_no = _match_score(resource, profile_no_interest, [])
        score_with = _match_score(resource, profile_with_interest, [])
        assert score_with >= score_no


# ============================================================
# 测试4：评估风格匹配集成
# ============================================================

class TestAssessmentIntegration:
    """验证学习评估风格匹配"""

    def test_visual_style_mapping(self):
        """视觉型应映射到mindmap/video/document"""
        from backend.api.assessment import _calc_style_match_score
        from backend.db.mysql import MySQLManager
        db = MySQLManager()
        profile = {"cognitive_style": "视觉型(偏好图表/视频)"}
        score, style, matched, total = _calc_style_match_score(db, "test_user", profile)
        assert style != ""

    def test_empty_style_zero_score(self):
        """空风格应返回0分"""
        from backend.api.assessment import _calc_style_match_score
        from backend.db.mysql import MySQLManager
        db = MySQLManager()
        score, style, matched, total = _calc_style_match_score(db, "test_user", {})
        assert score == 0


# ============================================================
# 测试5：画像更新集成
# ============================================================

class TestProfileUpdateIntegration:
    """验证画像随学随新的完整流程"""

    def test_quiz_updates_error_patterns(self):
        """答题低分应更新易错点"""
        from backend.core.profile_updater import _update_from_quiz
        profile = {"error_patterns": [], "knowledge_level": "入门"}
        data = {"score": 30, "topic": "排序", "question_type": "choice", "errors": []}
        updated = _update_from_quiz(profile, data)
        assert updated
        assert len(profile["error_patterns"]) > 0

    def test_tutor_updates_interests(self):
        """辅导问答应更新兴趣"""
        from backend.core.profile_updater import _update_from_tutor
        profile = {"interests": [], "knowledge_level": "中级"}
        data = {"question": "机器学习怎么入门？", "topic": ""}
        updated = _update_from_tutor(profile, data)
        assert updated
        assert "人工智能" in profile["interests"]

    def test_resource_updates_cognitive_style(self):
        """资源浏览应更新认知风格"""
        from backend.core.profile_updater import _update_from_resource
        profile = {"cognitive_style": "", "interests": [], "knowledge_level": "中级"}
        # 不查数据库的简单场景
        data = {"resource_type": "mindmap", "topic": "数据结构", "user_id": "test"}
        # 这个可能不会更新（需要数据库查询），但不应崩溃
        try:
            _update_from_resource(profile, data)
        except Exception:
            pytest.fail("资源浏览更新画像不应崩溃")


# ============================================================
# 测试6：安全检查集成
# ============================================================

class TestSafetyIntegration:
    """验证安全检查完整流程"""

    def test_full_check_safe_content(self):
        """安全内容应通过完整检查"""
        from backend.core.safety import SafetyChecker
        checker = SafetyChecker()
        result = checker.full_check("Python是一种解释型编程语言", "Python")
        assert result["is_safe"]

    def test_full_check_unsafe_content(self):
        """敏感内容应被过滤"""
        from backend.core.safety import SafetyChecker
        checker = SafetyChecker()
        result = checker.full_check("暴力内容测试", "测试")
        assert not result["is_safe"] or len(result["detected_sensitive_words"]) > 0

    def test_hallucination_detection(self):
        """幻觉检测应工作"""
        from backend.core.safety import SafetyChecker
        checker = SafetyChecker()
        result = checker.full_check("这一定是100%正确的答案", "测试")
        assert len(result["warnings"]) > 0 or result["confidence"] < 0.8


# ============================================================
# 测试7：RAG缓存集成
# ============================================================

class TestRAGCacheIntegration:
    """验证RAG缓存降级机制"""

    def test_local_cache_works(self):
        """本地缓存应正常工作"""
        from backend.core.rag import _local_cache, RAGManager
        # 直接测试缓存读写
        _local_cache["test_query"] = [{"source": "test", "content": "test content"}]
        assert "test_query" in _local_cache
        assert _local_cache["test_query"][0]["source"] == "test"
        # 清理
        del _local_cache["test_query"]

    def test_redis_graceful_degradation(self):
        """Redis不可用时应优雅降级"""
        from backend.core.rag import _get_redis_cache
        cache_fn, get_fn = _get_redis_cache()
        # 如果Redis模块存在，应返回函数
        # 如果不存在，应返回None
        assert cache_fn is None or callable(cache_fn)
        assert get_fn is None or callable(get_fn)


# ============================================================
# 测试8：任务管理器集成
# ============================================================

class TestTaskManagerIntegration:
    """验证任务管理器完整流程"""

    def test_create_and_get_task(self):
        """创建并获取任务"""
        from backend.core.task_manager import TaskManager, TaskStatus
        tm = TaskManager()
        task = tm.create_task("test", "测试主题", "user1", ["agent1", "agent2"])
        assert task.task_id.startswith("task_")
        assert task.status == TaskStatus.PENDING

        retrieved = tm.get_task(task.task_id)
        assert retrieved is not None
        assert retrieved.topic == "测试主题"

    def test_update_agent_status(self):
        """更新智能体状态"""
        from backend.core.task_manager import TaskManager, AgentTaskStatus
        tm = TaskManager()
        task = tm.create_task("test", "测试", "user1", ["agent1"])

        tm.update_agent_status(task.task_id, "agent1", AgentTaskStatus.RUNNING, 50, "执行中")
        retrieved = tm.get_task(task.task_id)
        assert retrieved.agents_progress["agent1"].status == AgentTaskStatus.RUNNING

        tm.update_agent_status(task.task_id, "agent1", AgentTaskStatus.COMPLETED, 100, "完成", {"result": "ok"})
        retrieved = tm.get_task(task.task_id)
        assert retrieved.status == "completed"

    def test_auto_cleanup(self):
        """自动清理应工作"""
        from backend.core.task_manager import TaskManager
        import time
        tm = TaskManager()
        tm._last_cleanup = 0  # 强制触发清理
        task = tm.create_task("test", "测试", "user1", ["agent1"])
        # 清理应已执行（因为_last_cleanup设为0）
        assert tm._last_cleanup > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
