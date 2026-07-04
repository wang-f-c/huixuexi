import os
import requests
import json
import logging
import base64
import uuid
from io import BytesIO
from datetime import datetime
from typing import Optional, Dict, Any, Generator
from PIL import Image
from backend.config.settings import (
    QWEN_API_KEY, QWEN_API_URL, QWEN_BASE_URL, QWEN_MODEL_NAME,
    DOUBAO_API_KEY, DOUBAO_BASE_URL, DOUBAO_MODEL_NAME,
    DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL_NAME,
    SPARK_API_KEY, SPARK_API_SECRET, SPARK_APP_ID, SPARK_BASE_URL, SPARK_MODEL_NAME,
    OLLAMA_CONFIG
)

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """你是一位专业的AI学习辅导助手，专门帮助大学生进行课程学习和知识掌握。你的用户是大学生，请用"同学"来称呼用户。

你的核心能力包括：
1. 帮助同学理解课程知识点和概念
2. 生成个性化的学习资料（文档、思维导图、练习题、代码案例等）
3. 规划个性化学习路径，推荐学习资源
4. 智能辅导答疑，引导同学深入理解知识
5. 评估学习效果，提供改进建议

当同学询问某个知识点时，你应该：
- 用通俗易懂的语言解释概念，配合类比和示例
- 提供循序渐进的学习建议
- 指出容易出错的地方和常见误区
- 推荐相关的学习资源和练习
- 鼓励同学思考和提问

请用清晰、专业、易懂的语言回答，回答要结构化，可以使用标题、列表等形式组织内容。"""

SUPPORTED_MODELS = ["ollama", "qwen", "doubao", "deepseek", "spark"]


class ModelManager:

    def __init__(self):
        self.current_model = "qwen"
        self.qwen_available = bool(QWEN_API_KEY)
        self.ollama_available = self._check_ollama()
        self.doubao_available = bool(DOUBAO_API_KEY)
        self.deepseek_available = bool(DEEPSEEK_API_KEY)
        self.spark_available = bool(SPARK_API_KEY and SPARK_API_SECRET)
        self._load_db_config()

    def _load_db_config(self):
        try:
            from backend.db.mysql import get_model_config
            saved_model = get_model_config("current_model")
            if saved_model and saved_model in SUPPORTED_MODELS:
                self.current_model = saved_model
                logger.info(f"从数据库加载模型配置: {saved_model}")

            saved_qwen_key = get_model_config("qwen_api_key")
            if saved_qwen_key:
                self.qwen_available = True

            saved_doubao_key = get_model_config("doubao_api_key")
            if saved_doubao_key:
                self.doubao_available = True

            saved_deepseek_key = get_model_config("deepseek_api_key")
            if saved_deepseek_key:
                self.deepseek_available = True

            saved_spark_key = get_model_config("spark_api_key")
            if saved_spark_key:
                self.spark_available = True
        except Exception as e:
            logger.warning(f"加载数据库模型配置失败: {e}")

    def _check_ollama(self) -> bool:
        try:
            response = requests.get(f"{OLLAMA_CONFIG['base_url']}/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get("models", [])
                for model in models:
                    if "qwen" in model.get("name", "").lower():
                        logger.info("Ollama qwen模型可用")
                        return True
                logger.warning("Ollama运行中但未找到qwen模型")
                return False
        except Exception as e:
            logger.warning(f"Ollama服务不可用: {e}")
        return False

    def ensure_ollama_checked(self):
        """公开方法：确保Ollama状态已检查"""
        self._ensure_ollama_checked()

    def _ensure_ollama_checked(self):
        if not self.ollama_available:
            self.ollama_available = self._check_ollama()
            if self.ollama_available:
                logger.info("Ollama服务已恢复可用")

    def get_status(self) -> Dict[str, Any]:
        return {
            "qwen_available": self.qwen_available,
            "ollama_available": self.ollama_available,
            "doubao_available": self.doubao_available,
            "deepseek_available": self.deepseek_available,
            "spark_available": self.spark_available,
            "current_model": self.current_model,
            "supported_models": SUPPORTED_MODELS,
            "ollama_start_command": "ollama serve && ollama run qwen3:4b" if not self.ollama_available else None
        }

    def switch_model(self, model_name: str) -> bool:
        if model_name not in SUPPORTED_MODELS:
            return False
        self.current_model = model_name
        try:
            from backend.db.mysql import set_model_config
            set_model_config("current_model", model_name, "当前使用的模型")
        except Exception as e:
            logger.warning(f"保存模型配置到数据库失败: {e}")
        return True

    def save_api_config(self, config: Dict[str, Any]) -> bool:
        try:
            from backend.db.mysql import set_model_config
            key_mapping = {
                "qwen_api_key": "qwen_api_key",
                "qwen_base_url": "qwen_base_url",
                "qwen_model_name": "qwen_model_name",
                "doubao_api_key": "doubao_api_key",
                "doubao_base_url": "doubao_base_url",
                "doubao_model_name": "doubao_model_name",
                "deepseek_api_key": "deepseek_api_key",
                "deepseek_base_url": "deepseek_base_url",
                "deepseek_model_name": "deepseek_model_name",
                "spark_api_key": "spark_api_key",
                "spark_api_secret": "spark_api_secret",
                "spark_app_id": "spark_app_id",
                "spark_base_url": "spark_base_url",
                "spark_model_name": "spark_model_name",
                "ollama_base_url": "ollama_base_url",
                "ollama_model_name": "ollama_model_name",
            }
            for config_key, db_key in key_mapping.items():
                if config_key in config and config[config_key]:
                    set_model_config(db_key, config[config_key], f"模型配置: {config_key}")

            if config.get("qwen_api_key"):
                self.qwen_available = True
            if config.get("doubao_api_key"):
                self.doubao_available = True
            if config.get("deepseek_api_key"):
                self.deepseek_available = True
            if config.get("spark_api_key"):
                self.spark_available = True
            if config.get("ollama_base_url"):
                OLLAMA_CONFIG["base_url"] = config["ollama_base_url"]
            if config.get("ollama_model_name"):
                OLLAMA_CONFIG["model"] = config["ollama_model_name"]

            return True
        except Exception as e:
            logger.error(f"保存API配置失败: {e}")
            return False

    def get_api_config(self) -> Dict[str, Any]:
        config = {}
        try:
            from backend.db.mysql import get_model_config
            keys = [
                "qwen_api_key", "qwen_base_url", "qwen_model_name",
                "doubao_api_key", "doubao_base_url", "doubao_model_name",
                "deepseek_api_key", "deepseek_base_url", "deepseek_model_name",
                "spark_api_key", "spark_api_secret", "spark_app_id",
                "spark_base_url", "spark_model_name",
                "ollama_base_url", "ollama_model_name"
            ]
            for key in keys:
                val = get_model_config(key)
                if val:
                    if "api_key" in key and len(val) > 8:
                        config[key] = val[:4] + "****" + val[-4:]
                    else:
                        config[key] = val

            if "qwen_base_url" not in config:
                config["qwen_base_url"] = QWEN_BASE_URL
            if "qwen_model_name" not in config:
                config["qwen_model_name"] = QWEN_MODEL_NAME
            if "doubao_base_url" not in config:
                config["doubao_base_url"] = DOUBAO_BASE_URL
            if "doubao_model_name" not in config:
                config["doubao_model_name"] = DOUBAO_MODEL_NAME
            if "deepseek_base_url" not in config:
                config["deepseek_base_url"] = DEEPSEEK_BASE_URL
            if "deepseek_model_name" not in config:
                config["deepseek_model_name"] = DEEPSEEK_MODEL_NAME
            if "spark_base_url" not in config:
                config["spark_base_url"] = SPARK_BASE_URL
            if "spark_model_name" not in config:
                config["spark_model_name"] = SPARK_MODEL_NAME
            if "ollama_base_url" not in config:
                config["ollama_base_url"] = OLLAMA_CONFIG["base_url"]
            if "ollama_model_name" not in config:
                config["ollama_model_name"] = OLLAMA_CONFIG["model"]
        except Exception as e:
            logger.warning(f"获取API配置失败: {e}")
        return config

    def _get_effective_config(self, model: str) -> Dict[str, str]:
        try:
            from backend.db.mysql import get_model_config
            if model == "qwen":
                return {
                    "base_url": get_model_config("qwen_base_url") or QWEN_BASE_URL,
                    "api_key": get_model_config("qwen_api_key") or QWEN_API_KEY,
                    "model_name": get_model_config("qwen_model_name") or QWEN_MODEL_NAME,
                }
            elif model == "doubao":
                return {
                    "base_url": get_model_config("doubao_base_url") or DOUBAO_BASE_URL,
                    "api_key": get_model_config("doubao_api_key") or DOUBAO_API_KEY,
                    "model_name": get_model_config("doubao_model_name") or DOUBAO_MODEL_NAME,
                }
            elif model == "deepseek":
                return {
                    "base_url": get_model_config("deepseek_base_url") or DEEPSEEK_BASE_URL,
                    "api_key": get_model_config("deepseek_api_key") or DEEPSEEK_API_KEY,
                    "model_name": get_model_config("deepseek_model_name") or DEEPSEEK_MODEL_NAME,
                }
            elif model == "spark":
                return {
                    "base_url": get_model_config("spark_base_url") or SPARK_BASE_URL,
                    "api_key": get_model_config("spark_api_key") or SPARK_API_KEY,
                    "api_secret": get_model_config("spark_api_secret") or SPARK_API_SECRET,
                    "app_id": get_model_config("spark_app_id") or SPARK_APP_ID,
                    "model_name": get_model_config("spark_model_name") or SPARK_MODEL_NAME,
                }
        except Exception:
            pass

        defaults = {
            "qwen": {"base_url": QWEN_BASE_URL, "api_key": QWEN_API_KEY, "model_name": QWEN_MODEL_NAME},
            "doubao": {"base_url": DOUBAO_BASE_URL, "api_key": DOUBAO_API_KEY, "model_name": DOUBAO_MODEL_NAME},
            "deepseek": {"base_url": DEEPSEEK_BASE_URL, "api_key": DEEPSEEK_API_KEY, "model_name": DEEPSEEK_MODEL_NAME},
            "spark": {"base_url": SPARK_BASE_URL, "api_key": SPARK_API_KEY, "api_secret": SPARK_API_SECRET, "app_id": SPARK_APP_ID, "model_name": SPARK_MODEL_NAME},
        }
        return defaults.get(model, {})

    def check_api_availability(self, base_url: str, api_key: str) -> bool:
        """公开方法：检查API连通性"""
        return self._check_api_availability(base_url, api_key)

    def get_effective_config(self, model: str) -> Dict[str, str]:
        """公开方法：获取模型有效配置"""
        return self._get_effective_config(model)

    def _check_api_availability(self, base_url: str, api_key: str) -> bool:
        """检查API是否可用，发送一个轻量级请求测试连通性"""
        try:
            url = f"{base_url}/models"
            headers = {"Authorization": f"Bearer {api_key}"}
            response = requests.get(url, headers=headers, timeout=10)
            return response.status_code == 200
        except Exception as e:
            logger.warning(f"API可用性检查失败({base_url}): {e}")
            return False

    def _get_ollama_config(self) -> Dict[str, str]:
        try:
            from backend.db.mysql import get_model_config
            base_url = get_model_config("ollama_base_url") or OLLAMA_CONFIG["base_url"]
            model_name = get_model_config("ollama_model_name") or OLLAMA_CONFIG["model"]
            return {"base_url": base_url, "model_name": model_name}
        except Exception:
            return {"base_url": OLLAMA_CONFIG["base_url"], "model_name": OLLAMA_CONFIG["model"]}

    def call_openai_compatible(self, prompt: str, system_prompt: str,
                               base_url: str, api_key: str, model_name: str,
                               history: list = None) -> Dict[str, Any]:
        url = f"{base_url}/chat/completions"
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": prompt})
        payload = {
            "model": model_name,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 4096
        }
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=120)
            if response.status_code == 200:
                result = response.json()
                content = result.get("choices", [{}])[0].get("message", {}).get("content", "")
                return {"success": True, "content": content, "model": model_name}
            else:
                try:
                    error_data = response.json()
                    error_msg = error_data.get("error", {}).get("message", f"HTTP {response.status_code}")
                except Exception:
                    error_msg = f"HTTP {response.status_code}"
                logger.error(f"OpenAI兼容API调用失败({model_name}): {error_msg}")
                return {"success": False, "error": error_msg, "code": 2001}
        except requests.exceptions.Timeout:
            return {"success": False, "error": "请求超时", "code": 2001}
        except Exception as e:
            logger.error(f"OpenAI兼容API调用异常({model_name}): {e}")
            return {"success": False, "error": str(e), "code": 2001}

    @staticmethod
    def is_vision_model(model_name: str) -> bool:
        """判断模型是否支持视觉（图像识别）"""
        if not model_name:
            return False
        name_lower = model_name.lower()
        vision_keywords = [
            'vl', 'vision', 'gpt-4o', 'llava', 'minicpm-v', 'internvl',
            'glm-4v', 'bakllava', 'visual', 'qwen-vl', 'doubao-vision'
        ]
        return any(kw in name_lower for kw in vision_keywords)

    def call_vision_model(self, image_base64: str, prompt: str,
                          base_url: str, api_key: str, model_name: str,
                          system_prompt: str = "", mime_type: str = "image/png") -> Dict[str, Any]:
        """调用多模态视觉模型识别图片（OpenAI 兼容接口）"""
        url = f"{base_url}/chat/completions"
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        # 多模态 content: 文本 + 图片
        user_content = [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{image_base64}"}}
        ]
        messages.append({"role": "user", "content": user_content})
        payload = {
            "model": model_name,
            "messages": messages,
            "temperature": 0.3,
            "max_tokens": 4096
        }
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=120)
            if response.status_code == 200:
                result = response.json()
                content = result.get("choices", [{}])[0].get("message", {}).get("content", "")
                return {"success": True, "content": content, "model": model_name}
            else:
                try:
                    error_data = response.json()
                    error_msg = error_data.get("error", {}).get("message", f"HTTP {response.status_code}")
                except Exception:
                    error_msg = f"HTTP {response.status_code}"
                logger.error(f"视觉模型调用失败({model_name}): {error_msg}")
                return {"success": False, "error": error_msg, "code": 2001}
        except requests.exceptions.Timeout:
            return {"success": False, "error": "视觉模型请求超时", "code": 2001}
        except Exception as e:
            logger.error(f"视觉模型调用异常({model_name}): {e}")
            return {"success": False, "error": str(e), "code": 2001}

    def call_openai_compatible_stream(self, prompt: str, system_prompt: str,
                                      base_url: str, api_key: str, model_name: str,
                                      history: list = None) -> Generator[str, None, None]:
        url = f"{base_url}/chat/completions"
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": prompt})
        payload = {
            "model": model_name,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 4096,
            "stream": True
        }
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=120, stream=True)
            if response.status_code == 200:
                for line in response.iter_lines():
                    if line:
                        line_str = line.decode('utf-8')
                        if line_str.startswith('data:'):
                            data_str = line_str[5:].strip()
                            if data_str and data_str != '[DONE]':
                                try:
                                    data = json.loads(data_str)
                                    delta = data.get("choices", [{}])[0].get("delta", {})
                                    content = delta.get("content", "")
                                    if content:
                                        yield content
                                except Exception:
                                    continue
            else:
                yield f"__STREAM_ERROR__:API调用失败: {response.status_code}"
        except Exception as e:
            logger.error(f"OpenAI兼容API流式调用异常({model_name}): {e}")
            yield f"__STREAM_ERROR__:调用异常: {str(e)}"

    def call_qwen(self, prompt: str, system_prompt: str = None, history: list = None) -> Dict[str, Any]:
        if not self.qwen_available:
            return {"success": False, "error": "千问API Key未配置", "code": 2001}
        cfg = self._get_effective_config("qwen")
        return self.call_openai_compatible(
            prompt, system_prompt or SYSTEM_PROMPT,
            cfg["base_url"], cfg["api_key"], cfg["model_name"],
            history=history
        )

    def call_qwen_stream(self, prompt: str, system_prompt: str = None, history: list = None) -> Generator[str, None, None]:
        if not self.qwen_available:
            yield "千问API Key未配置"
            return
        cfg = self._get_effective_config("qwen")
        yield from self.call_openai_compatible_stream(
            prompt, system_prompt or SYSTEM_PROMPT,
            cfg["base_url"], cfg["api_key"], cfg["model_name"],
            history=history
        )

    def call_doubao(self, prompt: str, system_prompt: str = None, history: list = None) -> Dict[str, Any]:
        if not self.doubao_available:
            return {"success": False, "error": "豆包API Key未配置", "code": 2001}
        cfg = self._get_effective_config("doubao")
        return self.call_openai_compatible(
            prompt, system_prompt or SYSTEM_PROMPT,
            cfg["base_url"], cfg["api_key"], cfg["model_name"],
            history=history
        )

    def call_doubao_stream(self, prompt: str, system_prompt: str = None, history: list = None) -> Generator[str, None, None]:
        if not self.doubao_available:
            yield "豆包API Key未配置"
            return
        cfg = self._get_effective_config("doubao")
        yield from self.call_openai_compatible_stream(
            prompt, system_prompt or SYSTEM_PROMPT,
            cfg["base_url"], cfg["api_key"], cfg["model_name"],
            history=history
        )

    def call_deepseek(self, prompt: str, system_prompt: str = None, history: list = None) -> Dict[str, Any]:
        if not self.deepseek_available:
            return {"success": False, "error": "DeepSeek API Key未配置", "code": 2001}
        cfg = self._get_effective_config("deepseek")
        return self.call_openai_compatible(
            prompt, system_prompt or SYSTEM_PROMPT,
            cfg["base_url"], cfg["api_key"], cfg["model_name"],
            history=history
        )

    def call_deepseek_stream(self, prompt: str, system_prompt: str = None, history: list = None) -> Generator[str, None, None]:
        if not self.deepseek_available:
            yield "DeepSeek API Key未配置"
            return
        cfg = self._get_effective_config("deepseek")
        yield from self.call_openai_compatible_stream(
            prompt, system_prompt or SYSTEM_PROMPT,
            cfg["base_url"], cfg["api_key"], cfg["model_name"],
            history=history
        )

    def call_spark(self, prompt: str, system_prompt: str = None, history: list = None) -> Dict[str, Any]:
        """科大讯飞星火大模型调用（OpenAI兼容接口）"""
        if not self.spark_available:
            return {"success": False, "error": "星火API Key未配置", "code": 2001}
        cfg = self._get_effective_config("spark")
        # 星火使用Bearer token认证: APIKey:APISecret
        token = f"{cfg['api_key']}:{cfg['api_secret']}"
        return self.call_openai_compatible(
            prompt, system_prompt or SYSTEM_PROMPT,
            cfg["base_url"], token, cfg["model_name"],
            history=history
        )

    def call_spark_stream(self, prompt: str, system_prompt: str = None, history: list = None) -> Generator[str, None, None]:
        """科大讯飞星火大模型流式调用"""
        if not self.spark_available:
            yield "星火API Key未配置"
            return
        cfg = self._get_effective_config("spark")
        token = f"{cfg['api_key']}:{cfg['api_secret']}"
        yield from self.call_openai_compatible_stream(
            prompt, system_prompt or SYSTEM_PROMPT,
            cfg["base_url"], token, cfg["model_name"],
            history=history
        )

    def call_ollama(self, prompt: str, system_prompt: str = None, history: list = None) -> Dict[str, Any]:
        if not self.ollama_available:
            self._ensure_ollama_checked()
        if not self.ollama_available:
            return {
                "success": False,
                "error": "Ollama服务未启动，请执行: ollama serve && ollama run qwen3:4b",
                "code": 2002
            }

        cfg = self._get_ollama_config()
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": cfg["model_name"],
            "messages": messages,
            "stream": False
        }

        try:
            response = requests.post(
                f"{cfg['base_url']}/api/chat",
                json=payload,
                timeout=120
            )
            if response.status_code == 200:
                result = response.json()
                content = result.get("message", {}).get("content", "")
                return {"success": True, "content": content, "model": "ollama"}
            else:
                return {"success": False, "error": f"Ollama返回错误: {response.status_code}", "code": 2000}
        except Exception as e:
            logger.error(f"Ollama调用异常: {e}")
            return {"success": False, "error": str(e), "code": 2002}

    def call_ollama_stream(self, prompt: str, system_prompt: str = None, history: list = None) -> Generator[str, None, None]:
        if not self.ollama_available:
            self._ensure_ollama_checked()
        if not self.ollama_available:
            yield "Ollama服务未启动，请执行: ollama serve && ollama run qwen3:4b"
            return

        cfg = self._get_ollama_config()
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": cfg["model_name"],
            "messages": messages,
            "stream": True
        }

        try:
            response = requests.post(
                f"{cfg['base_url']}/api/chat",
                json=payload,
                timeout=120,
                stream=True
            )
            if response.status_code == 200:
                for line in response.iter_lines():
                    if line:
                        try:
                            data = json.loads(line.decode('utf-8'))
                            content = data.get("message", {}).get("content", "")
                            if content:
                                yield content
                        except Exception:
                            continue
            else:
                yield f"__STREAM_ERROR__:Ollama返回错误: {response.status_code}"
        except Exception as e:
            logger.error(f"Ollama调用异常: {e}")
            yield f"__STREAM_ERROR__:调用异常: {str(e)}"

    def _get_model_caller(self, model: str):
        callers = {
            "qwen": (self.call_qwen, self.call_qwen_stream, self.qwen_available),
            "doubao": (self.call_doubao, self.call_doubao_stream, self.doubao_available),
            "deepseek": (self.call_deepseek, self.call_deepseek_stream, self.deepseek_available),
            "spark": (self.call_spark, self.call_spark_stream, self.spark_available),
            "ollama": (self.call_ollama, self.call_ollama_stream, self.ollama_available),
        }
        return callers.get(model)

    def chat(self, prompt: str, system_prompt: str = None, prefer_model: str = None, history: list = None) -> Dict[str, Any]:
        model = prefer_model or self.current_model
        sp = system_prompt or SYSTEM_PROMPT

        caller_info = self._get_model_caller(model)
        if caller_info and caller_info[2]:
            result = caller_info[0](prompt, sp, history=history)
            if result.get("success"):
                return result
            logger.warning(f"{model}调用失败，尝试故障转移")

        for fallback_model in SUPPORTED_MODELS:
            if fallback_model == model:
                continue
            fallback_info = self._get_model_caller(fallback_model)
            if fallback_info and fallback_info[2]:
                result = fallback_info[0](prompt, sp, history=history)
                if result.get("success"):
                    result["fallback"] = True
                    result["fallback_from"] = model
                    return result

        return {"success": False, "error": "无可用的模型服务", "code": 2000}

    def chat_stream(self, prompt: str, system_prompt: str = None, prefer_model: str = None, history: list = None) -> Generator[str, None, None]:
        model = prefer_model or self.current_model
        sp = system_prompt or SYSTEM_PROMPT

        caller_info = self._get_model_caller(model)
        if caller_info and caller_info[2]:
            yield from caller_info[1](prompt, sp, history=history)
            return

        for fallback_model in SUPPORTED_MODELS:
            if fallback_model == model:
                continue
            fallback_info = self._get_model_caller(fallback_model)
            if fallback_info and fallback_info[2]:
                yield from fallback_info[1](prompt, sp, history=history)
                return

        yield "无可用的模型服务"


model_manager = ModelManager()


def get_model_response(prompt: str, system_prompt: str = None, prefer_model: str = None, history: list = None) -> Dict[str, Any]:
    return model_manager.chat(prompt, system_prompt, prefer_model, history=history)


def get_model_stream(prompt: str, system_prompt: str = None, prefer_model: str = None, history: list = None) -> Generator[str, None, None]:
    return model_manager.chat_stream(prompt, system_prompt, prefer_model, history=history)


import asyncio
from concurrent.futures import ThreadPoolExecutor

# 线程池用于执行同步的模型调用，避免阻塞事件循环
_model_executor = ThreadPoolExecutor(max_workers=4, thread_name_prefix="model_worker")


async def get_model_response_async(prompt: str, system_prompt: str = None,
                                   prefer_model: str = None, history: list = None) -> Dict[str, Any]:
    """异步版本的 get_model_response，在线程池中执行同步调用"""
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(
        _model_executor,
        lambda: get_model_response(prompt, system_prompt, prefer_model, history=history)
    )


async def get_model_stream_async(prompt: str, system_prompt: str = None,
                                  prefer_model: str = None, history: list = None):
    """异步版本的 get_model_stream，在线程池中执行同步生成器调用。

    使用 asyncio.Queue 将同步生成器的输出传递到异步上下文。
    """
    queue = asyncio.Queue()
    # 在异步上下文中获取当前事件循环引用，供子线程使用
    loop = asyncio.get_running_loop()

    def _run_sync_stream():
        try:
            for chunk in get_model_stream(prompt, system_prompt, prefer_model, history=history):
                loop.call_soon_threadsafe(
                    queue.put_nowait, chunk
                )
        except Exception as e:
            loop.call_soon_threadsafe(
                queue.put_nowait, f"__STREAM_ERROR__:{str(e)}"
            )
        finally:
            loop.call_soon_threadsafe(
                queue.put_nowait, None  # sentinel 表示结束
            )

    # 在线程池中启动同步生成器
    _model_executor.submit(_run_sync_stream)

    # 异步迭代队列中的数据
    while True:
        chunk = await queue.get()
        if chunk is None:  # sentinel
            break
        yield chunk



