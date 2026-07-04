"""
科大讯飞TTS语音合成模块
使用讯飞开放平台WebSocket API进行流式语音合成
"""
import os
import json
import logging
import hashlib
import hmac
import base64
import asyncio
import struct
from datetime import datetime
from typing import Dict, Any, Optional
from urllib.parse import urlencode, urlparse

logger = logging.getLogger(__name__)

# 讯飞TTS配置
TTS_CONFIG = {
    "app_id": os.environ.get("XUNFEI_TTS_APP_ID", ""),
    "api_key": os.environ.get("XUNFEI_TTS_API_KEY", ""),
    "api_secret": os.environ.get("XUNFEI_TTS_API_SECRET", ""),
    "voice_name": os.environ.get("XUNFEI_TTS_VOICE", "xiaoyan"),
    "speed": int(os.environ.get("XUNFEI_TTS_SPEED", "50")),
    "volume": int(os.environ.get("XUNFEI_TTS_VOLUME", "50")),
    "pitch": int(os.environ.get("XUNFEI_TTS_PITCH", "50")),
}

# 输出目录
TTS_OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "output", "tts")
os.makedirs(TTS_OUTPUT_DIR, exist_ok=True)


def _is_configured() -> bool:
    """检查TTS是否已配置"""
    return bool(TTS_CONFIG["app_id"] and TTS_CONFIG["api_key"] and TTS_CONFIG["api_secret"])


def _create_auth_url() -> str:
    """生成讯飞WebSocket鉴权URL"""
    url = "wss://tts-api.xfyun.cn/v2/tts"
    now = datetime.utcnow().strftime("%a, %d %b %Y %H:%M:%S GMT")

    signature_origin = f"host: ws-api.xfyun.cn\ndate: {now}\nGET /v2/tts HTTP/1.1"
    signature_sha = hmac.new(
        TTS_CONFIG["api_secret"].encode("utf-8"),
        signature_origin.encode("utf-8"),
        digestmod=hashlib.sha256
    ).digest()
    signature = base64.b64encode(signature_sha).decode("utf-8")

    authorization_origin = (
        f'api_key="{TTS_CONFIG["api_key"]}", '
        f'algorithm="hmac-sha256", '
        f'headers="host date request-line", '
        f'signature="{signature}"'
    )
    authorization = base64.b64encode(authorization_origin.encode("utf-8")).decode("utf-8")

    params = {"authorization": authorization, "date": now, "host": "ws-api.xfyun.cn"}
    return url + "?" + urlencode(params)


async def synthesize(text: str, voice_name: str = None, speed: int = None,
                     output_filename: str = None) -> Dict[str, Any]:
    """
    异步语音合成

    Args:
        text: 待合成文本
        voice_name: 音色名称（可选，默认使用配置值）
        speed: 语速0-100（可选）
        output_filename: 输出文件名（可选）

    Returns:
        Dict: 包含 success, file_path, file_name 的结果
    """
    if not _is_configured():
        logger.warning("讯飞TTS未配置，使用降级方案（返回文本标记）")
        return _fallback_synthesize(text, output_filename)

    try:
        import websockets
    except ImportError:
        logger.warning("websockets库未安装，使用降级方案")
        return _fallback_synthesize(text, output_filename)

    voice = voice_name or TTS_CONFIG["voice_name"]
    spd = speed or TTS_CONFIG["speed"]

    if not output_filename:
        file_hash = hashlib.md5(text.encode("utf-8")).hexdigest()[:12]
        output_filename = f"tts_{file_hash}.pcm"

    output_path = os.path.join(TTS_OUTPUT_DIR, output_filename)

    # 如果文件已存在，直接返回
    if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
        return {
            "success": True,
            "file_path": output_path,
            "file_name": output_filename,
            "format": "pcm",
            "cached": True
        }

    auth_url = _create_auth_url()

    # 构建请求参数
    business_params = {
        "aue": "raw",
        "sfl": 0,
        "auf": "audio/L16;rate=16000",
        "vcn": voice,
        "speed": spd,
        "volume": TTS_CONFIG["volume"],
        "pitch": TTS_CONFIG["pitch"],
        "bgs": 0,
    }

    data_params = {
        "status": 2,
        "text": base64.b64encode(text.encode("utf-8")).decode("utf-8")
    }

    request_params = {
        "common": {"app_id": TTS_CONFIG["app_id"]},
        "business": business_params,
        "data": data_params,
    }

    try:
        audio_data = bytearray()

        async with websockets.connect(auth_url) as ws:
            await ws.send(json.dumps(request_params))

            while True:
                response = await ws.recv()
                response_data = json.loads(response)

                code = response_data.get("code", -1)
                if code != 0:
                    error_msg = response_data.get("message", "未知错误")
                    logger.error(f"讯飞TTS错误: code={code}, message={error_msg}")
                    return {
                        "success": False,
                        "error": f"TTS合成失败: {error_msg}",
                        "fallback": True
                    }

                audio = response_data.get("data", {}).get("audio", "")
                if audio:
                    audio_bytes = base64.b64decode(audio)
                    audio_data.extend(audio_bytes)

                status = response_data.get("data", {}).get("status", 1)
                if status == 2:
                    break

        # 保存PCM文件
        with open(output_path, "wb") as f:
            f.write(audio_data)

        logger.info(f"语音合成完成: {output_filename}, 大小: {len(audio_data)} bytes")

        return {
            "success": True,
            "file_path": output_path,
            "file_name": output_filename,
            "format": "pcm",
            "size": len(audio_data),
            "cached": False
        }

    except Exception as e:
        logger.error(f"讯飞TTS合成异常: {e}")
        return _fallback_synthesize(text, output_filename)


def _fallback_synthesize(text: str, output_filename: str = None) -> Dict[str, Any]:
    """
    降级方案：当TTS不可用时，生成文本标记文件
    前端可使用浏览器原生Web Speech API进行朗读
    """
    if not output_filename:
        file_hash = hashlib.md5(text.encode("utf-8")).hexdigest()[:12]
        output_filename = f"tts_{file_hash}.txt"

    output_path = os.path.join(TTS_OUTPUT_DIR, output_filename)

    # 保存文本文件，前端用Web Speech API朗读
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump({
            "text": text,
            "engine": "browser_speech_api",
            "voice": "default",
            "note": "讯飞TTS未配置，使用浏览器原生语音合成"
        }, f, ensure_ascii=False, indent=2)

    return {
        "success": True,
        "file_path": output_path,
        "file_name": output_filename,
        "format": "browser_tts",
        "fallback": True,
        "note": "使用浏览器Web Speech API朗读"
    }


def synthesize_scenes(storyboard: Dict[str, Any]) -> Dict[str, Any]:
    """
    为分镜脚本的每个场景生成语音

    Args:
        storyboard: 分镜脚本数据

    Returns:
        Dict: 包含每个场景的语音文件信息
    """
    if not storyboard or "scenes" not in storyboard:
        return {"success": False, "error": "无效的分镜脚本"}

    scenes = storyboard["scenes"]
    results = []

    for scene in scenes:
        narration = scene.get("narration", "")
        if not narration:
            results.append({"scene_id": scene.get("id", 0), "success": False, "error": "无讲解文本"})
            continue

        # 同步调用异步函数（在已有事件循环中使用run_until_complete会报错）
        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # 在已有事件循环中，创建任务但不等待
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor() as pool:
                    future = pool.submit(asyncio.run, synthesize(narration))
                    result = future.result(timeout=30)
            else:
                result = loop.run_until_complete(synthesize(narration))
        except RuntimeError:
            result = asyncio.run(synthesize(narration))

        results.append({
            "scene_id": scene.get("id", 0),
            "success": result.get("success", False),
            "file_path": result.get("file_path"),
            "file_name": result.get("file_name"),
            "format": result.get("format", "unknown"),
            "fallback": result.get("fallback", False),
            "narration": narration[:100]
        })

    success_count = sum(1 for r in results if r.get("success"))
    return {
        "success": success_count > 0,
        "total_scenes": len(scenes),
        "success_scenes": success_count,
        "results": results
    }


def get_tts_status() -> Dict[str, Any]:
    """获取TTS服务状态"""
    configured = _is_configured()
    return {
        "available": configured,
        "engine": "xunfei_tts" if configured else "browser_speech_api",
        "voice_name": TTS_CONFIG["voice_name"] if configured else "browser_default",
        "output_dir": TTS_OUTPUT_DIR
    }
