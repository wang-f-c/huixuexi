"""
系统设置接口
"""
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional, Dict, Any
from backend.core.model import model_manager, SUPPORTED_MODELS
from backend.db.mysql import get_model_config, set_model_config
from backend.db.redis_cache import REDIS_AVAILABLE
from backend.db.faiss_db import get_collection_count
from backend.config.settings import MYSQL_CONFIG, REDIS_CONFIG

router = APIRouter(prefix="/settings", tags=["设置"])


class ModelConfigRequest(BaseModel):
    config_key: str
    config_value: str
    description: Optional[str] = None


class ModelConfigSaveRequest(BaseModel):
    configs: Dict[str, Any]


class ModelTestRequest(BaseModel):
    model: str


@router.get("/status")
def get_system_status():
    try:
        from backend.db.mysql import MySQLManager
        mysql_connected = False
        try:
            db = MySQLManager()
            db.get_connection()
            mysql_connected = True
        except Exception:
            pass

        model_status = model_manager.get_status()

        try:
            chroma_count = get_collection_count()
        except Exception:
            chroma_count = 0

        return {
            "code": 1000,
            "message": "成功",
            "data": {
                "mysql": {
                    "connected": mysql_connected,
                    "host": MYSQL_CONFIG["host"],
                    "port": MYSQL_CONFIG["port"],
                    "database": MYSQL_CONFIG["database"]
                },
                "redis": {
                    "available": REDIS_AVAILABLE,
                    "host": REDIS_CONFIG["host"],
                    "port": REDIS_CONFIG["port"]
                },
                "faiss": {
                    "total_chunks": chroma_count
                },
                "model": model_status
            }
        }
    except Exception as e:
        return {
            "code": 4000,
            "message": f"获取系统状态失败: {str(e)}",
            "data": {}
        }


@router.get("/model/config")
def get_model_config_api():
    try:
        config = model_manager.get_api_config()
        return {
            "code": 1000,
            "message": "成功",
            "data": {
                "current_model": model_manager.current_model,
                "supported_models": SUPPORTED_MODELS,
                "configs": config
            }
        }
    except Exception as e:
        return {
            "code": 4000,
            "message": f"获取配置失败: {str(e)}",
            "data": {}
        }


@router.post("/model/config")
def save_model_config_api(request: ModelConfigSaveRequest):
    try:
        success = model_manager.save_api_config(request.configs)
        if success:
            return {
                "code": 1000,
                "message": "配置保存成功",
                "data": {}
            }
        return {
            "code": 4000,
            "message": "配置保存失败",
            "data": {}
        }
    except Exception as e:
        return {
            "code": 4000,
            "message": f"保存配置失败: {str(e)}",
            "data": {}
        }


@router.post("/model/switch")
def switch_model(model: str):
    try:
        if model not in SUPPORTED_MODELS:
            return {
                "code": 4000,
                "message": f"无效的模型名称，支持: {', '.join(SUPPORTED_MODELS)}",
                "data": {}
            }

        success = model_manager.switch_model(model)
        if success:
            return {
                "code": 1000,
                "message": f"已切换到 {model} 模型",
                "data": {"current_model": model}
            }
        return {
            "code": 4000,
            "message": "切换模型失败",
            "data": {}
        }
    except Exception as e:
        return {
            "code": 4000,
            "message": f"切换模型失败: {str(e)}",
            "data": {}
        }


@router.post("/model/test")
def test_model_connection(request: ModelTestRequest):
    try:
        model = request.model
        if model not in SUPPORTED_MODELS:
            return {
                "code": 4000,
                "message": f"无效的模型名称，支持: {', '.join(SUPPORTED_MODELS)}",
                "data": {}
            }

        if model == "ollama":
            model_manager.ensure_ollama_checked()
            available = model_manager.ollama_available
        elif model == "qwen":
            available = model_manager.qwen_available
            if available:
                cfg = model_manager.get_effective_config("qwen")
                available = model_manager.check_api_availability(cfg["base_url"], cfg["api_key"])
        elif model == "doubao":
            available = model_manager.doubao_available
            if available:
                cfg = model_manager.get_effective_config("doubao")
                available = model_manager.check_api_availability(cfg["base_url"], cfg["api_key"])
        elif model == "deepseek":
            available = model_manager.deepseek_available
            if available:
                cfg = model_manager.get_effective_config("deepseek")
                available = model_manager.check_api_availability(cfg["base_url"], cfg["api_key"])
        else:
            available = False

        return {
            "code": 1000,
            "message": "连接测试成功" if available else "连接测试失败",
            "data": {"model": model, "available": available}
        }
    except Exception as e:
        return {
            "code": 4000,
            "message": f"连接测试失败: {str(e)}",
            "data": {}
        }
