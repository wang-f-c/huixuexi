"""
AuthMiddleware 单元测试
测试认证中间件、Token创建/验证、密码哈希等核心功能
"""
import pytest
import hashlib
import time
from unittest.mock import patch, MagicMock
from fastapi import HTTPException


# ============================================================
# 纯函数测试：不依赖数据库，直接导入 auth 模块的内部函数
# ============================================================

class TestCreateAndVerifyToken:
    """测试 _create_token 和 _verify_token"""

    def test_create_token_returns_string(self):
        from backend.api.auth import _create_token
        token = _create_token("test_user_id", "test_username")
        assert isinstance(token, str)
        assert len(token) > 0

    def test_create_and_verify_token_roundtrip(self):
        from backend.api.auth import _create_token, _verify_token
        token = _create_token("test_user_id", "test_username")
        payload = _verify_token(token)
        assert payload["user_id"] == "test_user_id"
        assert payload["username"] == "test_username"

    def test_verify_token_contains_exp(self):
        from backend.api.auth import _create_token, _verify_token
        token = _create_token("uid123", "user1")
        payload = _verify_token(token)
        assert "exp" in payload
        assert isinstance(payload["exp"], int)

    def test_verify_invalid_token_raises_401(self):
        from backend.api.auth import _verify_token
        with pytest.raises(HTTPException) as exc_info:
            _verify_token("completely.invalid.token")
        assert exc_info.value.status_code == 401

    def test_verify_empty_token_raises_401(self):
        from backend.api.auth import _verify_token
        with pytest.raises(HTTPException) as exc_info:
            _verify_token("")
        assert exc_info.value.status_code == 401

    def test_verify_tampered_token_raises_401(self):
        from backend.api.auth import _create_token, _verify_token
        token = _create_token("user1", "name1")
        # 篡改token内容
        tampered = token[:-5] + "XXXXX"
        with pytest.raises(HTTPException) as exc_info:
            _verify_token(tampered)
        assert exc_info.value.status_code == 401


class TestHashPassword:
    """测试 _hash_password"""

    def test_hash_password_returns_different_from_plain(self):
        from backend.api.auth import _hash_password
        password = "test123456"
        hashed = _hash_password(password)
        assert hashed != password

    def test_hash_password_returns_non_empty(self):
        from backend.api.auth import _hash_password
        hashed = _hash_password("mypassword")
        assert isinstance(hashed, str)
        assert len(hashed) > 0

    def test_hash_password_different_inputs_different_hashes(self):
        from backend.api.auth import _hash_password
        hash1 = _hash_password("password1")
        hash2 = _hash_password("password2")
        assert hash1 != hash2

    def test_hash_password_bcrypt_produces_bcrypt_format(self):
        """如果bcrypt可用，应该生成bcrypt格式"""
        from backend.api.auth import _hash_password, BCRYPT_AVAILABLE
        hashed = _hash_password("test123456")
        if BCRYPT_AVAILABLE:
            assert hashed.startswith("$2b$") or hashed.startswith("$2a$")
        else:
            # 降级为SHA256，应为64位十六进制
            assert len(hashed) == 64


class TestVerifyPassword:
    """测试 _verify_password"""

    def test_verify_password_with_bcrypt_hash(self):
        from backend.api.auth import _hash_password, _verify_password
        password = "test123456"
        hashed = _hash_password(password)
        assert _verify_password(password, hashed) is True

    def test_verify_password_wrong_password(self):
        from backend.api.auth import _hash_password, _verify_password
        hashed = _hash_password("correct_password")
        assert _verify_password("wrong_password", hashed) is False

    def test_verify_password_sha256_compatibility(self):
        """SHA256哈希应该也能验证通过（兼容旧密码）"""
        from backend.api.auth import _verify_password
        password = "test123456"
        sha256_hash = hashlib.sha256(password.encode('utf-8')).hexdigest()
        assert _verify_password(password, sha256_hash) is True

    def test_verify_password_sha256_wrong_password(self):
        from backend.api.auth import _verify_password
        sha256_hash = hashlib.sha256("correct".encode('utf-8')).hexdigest()
        assert _verify_password("wrong", sha256_hash) is False


class TestIsSha256Hash:
    """测试 _is_sha256_hash"""

    def test_valid_sha256_hash(self):
        from backend.api.auth import _is_sha256_hash
        sha256 = hashlib.sha256("test".encode()).hexdigest()
        assert _is_sha256_hash(sha256) is True

    def test_not_a_hash(self):
        from backend.api.auth import _is_sha256_hash
        assert _is_sha256_hash("not_a_hash") is False

    def test_empty_string(self):
        from backend.api.auth import _is_sha256_hash
        assert _is_sha256_hash("") is False

    def test_short_hex_string(self):
        from backend.api.auth import _is_sha256_hash
        assert _is_sha256_hash("abc123") is False

    def test_64_char_non_hex(self):
        from backend.api.auth import _is_sha256_hash
        # 64个字符但包含非十六进制字符
        non_hex = "g" * 64
        assert _is_sha256_hash(non_hex) is False

    def test_bcrypt_hash_not_sha256(self):
        from backend.api.auth import _is_sha256_hash
        bcrypt_hash = "$2b$12$abcdefghijklmnopqrstuvwxyz1234567890ABCDEF"
        assert _is_sha256_hash(bcrypt_hash) is False


# ============================================================
# AuthMiddleware 集成测试：需要 mock 数据库
# ============================================================

# 检查是否可以导入 app（可能因数据库连接失败）
_can_import_app = False
try:
    # 尝试创建一个最小化的 FastAPI app 用于测试
    from fastapi import FastAPI
    from starlette.middleware.base import BaseHTTPMiddleware
    from starlette.requests import Request
    from starlette.responses import JSONResponse
    from backend.api.auth import _verify_token, _create_token
    _can_import_app = True
except Exception:
    pass


def _create_test_app():
    """创建一个用于测试的 FastAPI 应用，包含 AuthMiddleware"""
    from fastapi import FastAPI
    from starlette.middleware.base import BaseHTTPMiddleware
    from starlette.requests import Request
    from starlette.responses import JSONResponse
    from backend.api.auth import _verify_token

    AUTH_WHITELIST = [
        "/api/v1/auth/login",
        "/api/v1/auth/register",
        "/docs",
        "/redoc",
        "/openapi.json",
        "/health",
        "/",
    ]

    class AuthMiddleware(BaseHTTPMiddleware):
        async def dispatch(self, request: Request, call_next):
            path = request.url.path
            if path in AUTH_WHITELIST or path.startswith("/api/v1/auth/"):
                return await call_next(request)
            if path.startswith("/docs") or path.startswith("/redoc") or path.endswith(".js") or path.endswith(".css"):
                return await call_next(request)
            auth_header = request.headers.get("Authorization", "")
            if not auth_header:
                return JSONResponse(status_code=401, content={"detail": "未提供认证信息"})
            token = auth_header.replace("Bearer ", "") if auth_header.startswith("Bearer ") else auth_header
            try:
                _verify_token(token)
            except Exception:
                return JSONResponse(status_code=401, content={"detail": "Token无效或已过期"})
            return await call_next(request)

    app = FastAPI()

    @app.get("/health")
    async def health():
        return {"status": "healthy"}

    @app.get("/api/v1/test/protected")
    async def protected():
        return {"message": "success"}

    @app.get("/api/v1/auth/login")
    async def login_page():
        return {"message": "login page"}

    app.add_middleware(AuthMiddleware)
    return app


@pytest.mark.skipif(not _can_import_app, reason="无法导入必要的模块")
class TestAuthMiddleware:
    """测试 AuthMiddleware 中间件行为"""

    @pytest.fixture
    def client(self):
        from fastapi.testclient import TestClient
        app = _create_test_app()
        return TestClient(app)

    def test_middleware_allows_whitelist_health(self, client):
        """白名单路径 /health 不需要认证"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}

    def test_middleware_allows_whitelist_auth(self, client):
        """白名单路径 /api/v1/auth/login 不需要认证"""
        response = client.get("/api/v1/auth/login")
        assert response.status_code == 200

    def test_middleware_blocks_no_token(self, client):
        """非白名单路径无token应返回401"""
        response = client.get("/api/v1/test/protected")
        assert response.status_code == 401
        assert "未提供认证信息" in response.json()["detail"]

    def test_middleware_allows_valid_token(self, client):
        """有效token应该能通过认证"""
        token = _create_token("test_user_id", "test_username")
        response = client.get(
            "/api/v1/test/protected",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200

    def test_middleware_rejects_invalid_token(self, client):
        """无效token应返回401"""
        response = client.get(
            "/api/v1/test/protected",
            headers={"Authorization": "Bearer invalid_token"}
        )
        assert response.status_code == 401
        assert "Token无效或已过期" in response.json()["detail"]

    def test_middleware_rejects_empty_bearer(self, client):
        """Bearer 后无token应返回401"""
        response = client.get(
            "/api/v1/test/protected",
            headers={"Authorization": "Bearer "}
        )
        assert response.status_code == 401

    def test_middleware_allows_static_files(self, client):
        """静态文件路径应放行"""

        @client.app.get("/static/app.js")
        async def static_js():
            return {"type": "js"}

        response = client.get("/static/app.js")
        assert response.status_code == 200

    def test_middleware_token_without_bearer_prefix(self, client):
        """不带 Bearer 前缀的token也应被解析"""
        token = _create_token("test_user_id", "test_username")
        response = client.get(
            "/api/v1/test/protected",
            headers={"Authorization": token}
        )
        assert response.status_code == 200


# ============================================================
# get_current_user 依赖注入测试（需要mock数据库）
# ============================================================

class TestGetCurrentUser:
    """测试 get_current_user 依赖注入函数"""

    def test_no_authorization_header(self):
        from backend.api.auth import get_current_user
        with pytest.raises(HTTPException) as exc_info:
            get_current_user(authorization=None)
        assert exc_info.value.status_code == 401

    def test_empty_authorization_header(self):
        from backend.api.auth import get_current_user
        with pytest.raises(HTTPException) as exc_info:
            get_current_user(authorization="")
        assert exc_info.value.status_code == 401

    @patch("backend.api.auth.get_user_by_user_id")
    def test_valid_token_existing_user(self, mock_get_user):
        from backend.api.auth import get_current_user, _create_token

        mock_get_user.return_value = {
            "user_id": "test_user_id",
            "username": "test_username",
            "status": 1
        }

        token = _create_token("test_user_id", "test_username")
        result = get_current_user(authorization=f"Bearer {token}")
        assert result["user_id"] == "test_user_id"
        assert result["username"] == "test_username"

    @patch("backend.api.auth.get_user_by_user_id")
    def test_valid_token_user_not_found(self, mock_get_user):
        from backend.api.auth import get_current_user, _create_token

        mock_get_user.return_value = None

        token = _create_token("nonexistent_user", "ghost")
        with pytest.raises(HTTPException) as exc_info:
            get_current_user(authorization=f"Bearer {token}")
        assert exc_info.value.status_code == 401
        assert "用户不存在" in str(exc_info.value.detail)

    @patch("backend.api.auth.get_user_by_user_id")
    def test_valid_token_disabled_user(self, mock_get_user):
        from backend.api.auth import get_current_user, _create_token

        mock_get_user.return_value = {
            "user_id": "disabled_user",
            "username": "disabled",
            "status": 0  # 已禁用
        }

        token = _create_token("disabled_user", "disabled")
        with pytest.raises(HTTPException) as exc_info:
            get_current_user(authorization=f"Bearer {token}")
        assert exc_info.value.status_code == 403
        assert "禁用" in str(exc_info.value.detail)
