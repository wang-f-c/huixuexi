import logging
import hashlib
import os
import time
from fastapi import APIRouter, Depends, HTTPException, Header, Request
from pydantic import BaseModel
from typing import Optional
from backend.db.mysql import (
    create_user, get_user_by_username, get_user_by_user_id,
    update_user_profile, update_last_login, MySQLManager
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["用户认证"])

from backend.core.rate_limiter import limiter

SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "huixuexi_secret_key_2024_please_change_in_production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 1440

# bcrypt 密码哈希上下文
try:
    from passlib.context import CryptContext
    _pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", truncate_error=True)
    # 测试bcrypt是否可用
    _pwd_context.hash("test")
    BCRYPT_AVAILABLE = True
except Exception:
    BCRYPT_AVAILABLE = False
    logger.warning("passlib/bcrypt不可用，密码哈希将使用SHA256（不安全）")


def _hash_password(password: str) -> str:
    """使用bcrypt哈希密码，如果passlib不可用则降级为SHA256"""
    if BCRYPT_AVAILABLE:
        return _pwd_context.hash(password)
    return hashlib.sha256(password.encode('utf-8')).hexdigest()


def _verify_password(password: str, password_hash: str) -> bool:
    """验证密码，支持bcrypt和旧版SHA256哈希"""
    if BCRYPT_AVAILABLE:
        # 尝试bcrypt验证
        try:
            if _pwd_context.verify(password, password_hash):
                return True
        except Exception:
            pass
        # 降级：尝试SHA256验证（兼容旧密码）
        sha256_hash = hashlib.sha256(password.encode('utf-8')).hexdigest()
        if password_hash == sha256_hash:
            return True
        return False
    # 无bcrypt时直接比较SHA256
    return password_hash == hashlib.sha256(password.encode('utf-8')).hexdigest()


def _is_sha256_hash(password_hash: str) -> bool:
    """判断是否为旧版SHA256哈希（64位十六进制）"""
    if len(password_hash) != 64:
        return False
    try:
        int(password_hash, 16)
        return True
    except ValueError:
        return False


def _create_token(user_id: str, username: str) -> str:
    import jwt
    payload = {
        "user_id": user_id,
        "username": username,
        "exp": int(time.time()) + ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def _verify_token(token: str) -> dict:
    import jwt
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token已过期")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Token无效")


def get_current_user(authorization: str = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="未提供认证信息")
    if authorization.startswith("Bearer "):
        token = authorization[7:]
    else:
        token = authorization
    payload = _verify_token(token)
    user = get_user_by_user_id(payload.get("user_id", ""))
    if not user:
        raise HTTPException(status_code=401, detail="用户不存在")
    if user.get("status", 1) == 0:
        raise HTTPException(status_code=403, detail="用户已被禁用")
    return user


class RegisterRequest(BaseModel):
    username: str
    password: str
    nickname: Optional[str] = ""


class LoginRequest(BaseModel):
    username: str
    password: str


class UpdateProfileRequest(BaseModel):
    nickname: Optional[str] = None
    avatar: Optional[str] = None


@router.post("/register")
@limiter.limit("5/minute")
def register(request: Request, req: RegisterRequest):
    if not req.username or not req.password:
        return {"code": 1001, "message": "用户名和密码不能为空", "data": {}}
    if len(req.username) < 3 or len(req.username) > 20:
        return {"code": 1001, "message": "用户名长度需在3-20之间", "data": {}}
    if len(req.password) < 6:
        return {"code": 1001, "message": "密码长度不能少于6位", "data": {}}
    if not any(c.isalpha() for c in req.password) or not any(c.isdigit() for c in req.password):
        return {"code": 1001, "message": "密码需包含字母和数字", "data": {}}

    existing = get_user_by_username(req.username)
    if existing:
        return {"code": 1002, "message": "用户名已存在", "data": {}}

    import uuid
    user_id = f"user_{uuid.uuid4().hex[:12]}"
    password_hash = _hash_password(req.password)
    nickname = req.nickname or req.username

    try:
        create_user(
            user_id=user_id,
            username=req.username,
            password_hash=password_hash,
            nickname=nickname
        )
        token = _create_token(user_id, req.username)
        return {
            "code": 1000,
            "message": "注册成功",
            "data": {
                "token": token,
                "user_id": user_id,
                "username": req.username,
                "nickname": nickname
            }
        }
    except Exception as e:
        logger.error(f"注册失败: {e}")
        return {"code": 2000, "message": "注册失败", "data": {}}


@router.post("/login")
@limiter.limit("10/minute")
def login(request: Request, req: LoginRequest):
    # 调试日志：记录收到的请求
    logger.info(f"登录请求: username='{req.username}', password_len={len(req.password)}, password_preview='{req.password[:3]}***'")
    if not req.username or not req.password:
        return {"code": 1001, "message": "用户名和密码不能为空", "data": {}}

    user = get_user_by_username(req.username)
    if not user:
        logger.info(f"用户不存在: '{req.username}'")
        return {"code": 1003, "message": "用户名或密码错误", "data": {}}

    pwd_match = _verify_password(req.password, user["password_hash"])
    logger.info(f"密码验证: username='{req.username}', match={pwd_match}, stored_hash_len={len(user['password_hash'])}")
    if not pwd_match:
        return {"code": 1003, "message": "用户名或密码错误", "data": {}}

    if user.get("status", 1) == 0:
        return {"code": 1003, "message": "账号已被禁用", "data": {}}

    # 自动升级旧版SHA256密码为bcrypt
    if BCRYPT_AVAILABLE and _is_sha256_hash(user["password_hash"]):
        try:
            new_hash = _hash_password(req.password)
            db = MySQLManager()
            db.execute("UPDATE tb_user SET password_hash = %s WHERE user_id = %s", (new_hash, user["user_id"]))
            logger.info(f"用户 {user['username']} 密码已从SHA256升级为bcrypt")
        except Exception as e:
            logger.warning(f"密码升级失败: {e}")

    try:
        update_last_login(user["user_id"])
    except Exception:
        pass

    token = _create_token(user["user_id"], user["username"])
    return {
        "code": 1000,
        "message": "登录成功",
        "data": {
            "token": token,
            "user_id": user["user_id"],
            "username": user["username"],
            "nickname": user.get("nickname", user["username"]),
            "avatar": user.get("avatar", "")
        }
    }


@router.get("/me")
def get_me(user: dict = Depends(get_current_user)):
    return {
        "code": 1000,
        "message": "成功",
        "data": {
            "user_id": user["user_id"],
            "username": user["username"],
            "nickname": user.get("nickname", user["username"]),
            "avatar": user.get("avatar", ""),
            "create_time": str(user.get("create_time", "")),
            "last_login_time": str(user.get("last_login_time", ""))
        }
    }


@router.put("/profile")
def update_profile(req: UpdateProfileRequest, user: dict = Depends(get_current_user)):
    try:
        update_user_profile(user["user_id"], nickname=req.nickname, avatar=req.avatar)
        return {"code": 1000, "message": "更新成功", "data": {}}
    except Exception as e:
        logger.error(f"更新用户资料失败: {e}")
        return {"code": 2000, "message": "更新失败", "data": {}}
