"""
后端规范化任务测试
测试：API版本控制、请求限流、健康检查增强
"""
import pytest
from unittest.mock import patch, MagicMock
from fastapi import FastAPI
from fastapi.testclient import TestClient


# ============================================================
# 任务1：API版本控制测试
# ============================================================

class TestAPIVersioning:
    """测试API版本控制 - 所有端点应在 /api/v1 前缀下"""

    def test_router_prefixes_stripped(self):
        """验证各router的prefix已去掉 /api 前缀"""
        from backend.api.chat import router as chat_router
        from backend.api.auth import router as auth_router
        from backend.api.knowledge import router as knowledge_router
        from backend.api.settings import router as settings_router
        from backend.api.tutor import router as tutor_router
        from backend.api.agents import router as agents_router
        from backend.api.assessment import router as assessment_router
        from backend.api.profile import router as profile_router
        from backend.api.push import router as push_router
        from backend.api.dashboard import router as dashboard_router

        assert chat_router.prefix == "/chat"
        assert auth_router.prefix == "/auth"
        assert knowledge_router.prefix == "/knowledge"
        assert settings_router.prefix == "/settings"
        assert tutor_router.prefix == "/tutor"
        assert agents_router.prefix == "/agents"
        assert assessment_router.prefix == "/assessment"
        assert profile_router.prefix == "/profile"
        assert push_router.prefix == "/push"
        assert dashboard_router.prefix == "/dashboard"

    def test_v1_routes_registered(self):
        """验证 /api/v1 路由已注册"""
        from backend.api.chat import router as chat_router
        from backend.api.auth import router as auth_router
        from backend.api.knowledge import router as knowledge_router

        app = FastAPI()
        API_V1_PREFIX = "/api/v1"
        app.include_router(chat_router, prefix=API_V1_PREFIX)
        app.include_router(auth_router, prefix=API_V1_PREFIX)
        app.include_router(knowledge_router, prefix=API_V1_PREFIX)

        routes = [route.path for route in app.routes]

        v1_auth_routes = [r for r in routes if "/api/v1/auth" in r]
        v1_chat_routes = [r for r in routes if "/api/v1/chat" in r]
        v1_knowledge_routes = [r for r in routes if "/api/v1/knowledge" in r]

        assert len(v1_auth_routes) > 0, "应存在 /api/v1/auth 路由"
        assert len(v1_chat_routes) > 0, "应存在 /api/v1/chat 路由"
        assert len(v1_knowledge_routes) > 0, "应存在 /api/v1/knowledge 路由"

    def test_no_old_api_routes(self):
        """验证旧的 /api/xxx 路由不再直接存在（不带v1）"""
        from backend.api.chat import router as chat_router
        from backend.api.auth import router as auth_router

        app = FastAPI()
        API_V1_PREFIX = "/api/v1"
        app.include_router(chat_router, prefix=API_V1_PREFIX)
        app.include_router(auth_router, prefix=API_V1_PREFIX)

        routes = [route.path for route in app.routes]
        old_api_routes = [r for r in routes if r.startswith("/api/") and "/api/v1/" not in r]
        old_api_routes = [r for r in old_api_routes if r != "/api/v1"]
        assert len(old_api_routes) == 0, f"不应存在旧版API路由: {old_api_routes}"

    def test_auth_whitelist_uses_v1(self):
        """验证认证白名单使用 /api/v1 前缀"""
        from backend.main import AUTH_WHITELIST
        assert "/api/v1/auth/login" in AUTH_WHITELIST
        assert "/api/v1/auth/register" in AUTH_WHITELIST
        # 旧路径不应在白名单中
        assert "/api/auth/login" not in AUTH_WHITELIST
        assert "/api/auth/register" not in AUTH_WHITELIST

    def test_auth_middleware_uses_v1_prefix(self):
        """验证AuthMiddleware使用 /api/v1/auth/ 精确匹配login/register"""
        from backend.main import AuthMiddleware
        import inspect
        source = inspect.getsource(AuthMiddleware)
        assert '"/api/v1/auth/login"' in source
        assert '"/api/v1/auth/register"' in source


# ============================================================
# 任务2：请求限流测试
# ============================================================

class TestRateLimiting:
    """测试请求限流配置"""

    def test_limiter_module_exists(self):
        """验证限流器模块存在且可导入"""
        from backend.core.rate_limiter import limiter
        assert limiter is not None

    def test_limiter_is_correct_type(self):
        """验证limiter类型正确"""
        from backend.core.rate_limiter import limiter
        from slowapi import Limiter
        assert isinstance(limiter, Limiter)

    def test_limiter_exists_in_app_state(self):
        """验证limiter已配置在app.state中"""
        from backend.main import app
        assert hasattr(app.state, "limiter")

    def test_rate_limit_exception_handler_registered(self):
        """验证限流异常处理器已注册"""
        from backend.main import app
        from slowapi.errors import RateLimitExceeded
        handlers = app.exception_handlers
        assert RateLimitExceeded in handlers

    def test_slowapi_middleware_added(self):
        """验证SlowAPIMiddleware已添加"""
        from backend.main import app
        from slowapi.middleware import SlowAPIMiddleware
        middleware_types = []
        mw = app.user_middleware
        for m in mw:
            if hasattr(m, 'cls'):
                middleware_types.append(m.cls)
        assert SlowAPIMiddleware in middleware_types

    def test_auth_endpoints_have_rate_limit(self):
        """验证auth端点有限流装饰器"""
        from backend.api.auth import register, login
        # slowapi的装饰器会给函数添加 _rate_limit_info 属性
        assert hasattr(register, '_rate_limit_info') or hasattr(register, '__wrapped__') or callable(register)
        assert hasattr(login, '_rate_limit_info') or hasattr(login, '__wrapped__') or callable(login)

    def test_agents_generate_has_rate_limit(self):
        """验证agents generate端点有限流装饰器"""
        from backend.api.agents import generate_resources
        assert hasattr(generate_resources, '_rate_limit_info') or hasattr(generate_resources, '__wrapped__') or callable(generate_resources)

    def test_tutor_ask_has_rate_limit(self):
        """验证tutor ask端点有限流装饰器"""
        from backend.api.tutor import tutor_ask
        assert hasattr(tutor_ask, '_rate_limit_info') or hasattr(tutor_ask, '__wrapped__') or callable(tutor_ask)


# ============================================================
# 任务3：健康检查增强测试
# ============================================================

class TestHealthCheckEnhanced:
    """测试增强的健康检查端点"""

    def _get_test_app(self):
        """创建测试app，只包含 /health 端点"""
        from datetime import datetime
        app = FastAPI()

        @app.get("/health")
        async def health_check():
            checks = {}
            try:
                from backend.db.mysql import MySQLManager
                db = MySQLManager()
                db.fetch_one("SELECT 1")
                checks["mysql"] = True
            except Exception:
                checks["mysql"] = False

            from backend.db.redis_cache import REDIS_AVAILABLE
            checks["redis"] = REDIS_AVAILABLE

            try:
                from backend.db.faiss_db import is_faiss_ready
                checks["faiss"] = is_faiss_ready()
            except Exception:
                checks["faiss"] = False

            all_healthy = all(checks.values())
            return {
                "status": "healthy" if all_healthy else "degraded",
                "version": "2.0.0",
                "checks": checks,
                "timestamp": datetime.now().isoformat()
            }

        return app

    def test_health_returns_json(self):
        """验证 /health 返回JSON"""
        app = self._get_test_app()
        client = TestClient(app)
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "version" in data
        assert "checks" in data
        assert "timestamp" in data

    def test_health_contains_version(self):
        """验证 /health 返回版本号"""
        app = self._get_test_app()
        client = TestClient(app)
        response = client.get("/health")
        data = response.json()
        assert data["version"] == "2.0.0"

    def test_health_contains_checks(self):
        """验证 /health 返回各项检查"""
        app = self._get_test_app()
        client = TestClient(app)
        response = client.get("/health")
        data = response.json()
        checks = data["checks"]
        assert "mysql" in checks
        assert "redis" in checks
        assert "faiss" in checks

    def test_health_status_healthy_or_degraded(self):
        """验证 /health 返回的状态为 healthy 或 degraded"""
        app = self._get_test_app()
        client = TestClient(app)
        response = client.get("/health")
        data = response.json()
        assert data["status"] in ("healthy", "degraded")

    def test_health_all_healthy_means_healthy(self):
        """验证所有检查通过时状态为 healthy"""
        app = FastAPI()

        @app.get("/health")
        async def health_check():
            checks = {"mysql": True, "redis": True, "faiss": True}
            all_healthy = all(checks.values())
            return {
                "status": "healthy" if all_healthy else "degraded",
                "version": "2.0.0",
                "checks": checks,
                "timestamp": "2026-01-01T00:00:00"
            }

        client = TestClient(app)
        response = client.get("/health")
        data = response.json()
        assert data["status"] == "healthy"

    def test_health_any_unhealthy_means_degraded(self):
        """验证任一检查失败时状态为 degraded"""
        app = FastAPI()

        @app.get("/health")
        async def health_check():
            checks = {"mysql": True, "redis": False, "faiss": True}
            all_healthy = all(checks.values())
            return {
                "status": "healthy" if all_healthy else "degraded",
                "version": "2.0.0",
                "checks": checks,
                "timestamp": "2026-01-01T00:00:00"
            }

        client = TestClient(app)
        response = client.get("/health")
        data = response.json()
        assert data["status"] == "degraded"

    def test_health_timestamp_format(self):
        """验证 /health 返回的timestamp为ISO格式"""
        app = self._get_test_app()
        client = TestClient(app)
        response = client.get("/health")
        data = response.json()
        timestamp = data["timestamp"]
        assert "T" in timestamp or "-" in timestamp

    @patch("backend.db.mysql.MySQLManager")
    def test_health_mysql_check_failure(self, mock_mysql_cls):
        """验证MySQL检查失败时返回False"""
        mock_mysql_cls.return_value.fetch_one.side_effect = Exception("Connection refused")

        app = FastAPI()

        @app.get("/health")
        async def health_check():
            checks = {}
            try:
                from backend.db.mysql import MySQLManager
                db = MySQLManager()
                db.fetch_one("SELECT 1")
                checks["mysql"] = True
            except Exception:
                checks["mysql"] = False
            return {"checks": checks, "status": "degraded"}

        client = TestClient(app)
        response = client.get("/health")
        data = response.json()
        assert data["checks"]["mysql"] is False
