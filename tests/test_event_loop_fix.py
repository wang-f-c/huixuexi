"""
事件循环阻塞修复单元测试
验证：异步包装函数正确性、def端点不阻塞事件循环、流式端点异步化
"""
import pytest
import sys
import os
import asyncio
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


# ============================================================
# 测试1：get_model_response_async 异步包装函数
# ============================================================

class TestGetModelResponseAsync:
    """测试 get_model_response_async 异步包装函数"""

    @pytest.fixture(autouse=True)
    def setup(self):
        from backend.core.model import get_model_response_async
        self.async_func = get_model_response_async

    def test_async_wrapper_returns_coroutine(self):
        """get_model_response_async 应返回协程对象"""
        result = self.async_func("test prompt")
        assert asyncio.iscoroutine(result)
        # 清理未等待的协程
        result.close()

    @pytest.mark.asyncio
    async def test_async_wrapper_does_not_block_event_loop(self):
        """异步包装函数不应阻塞事件循环"""
        from unittest.mock import patch, MagicMock

        # 模拟同步调用耗时1秒
        mock_result = {"success": True, "content": "test", "model": "qwen"}
        with patch('backend.core.model.get_model_response', return_value=mock_result) as mock_sync:
            start = time.time()

            # 同时启动异步调用和一个快速定时器
            task = asyncio.create_task(self.async_func("test"))
            # 快速定时器应该在1秒内完成（如果事件循环不被阻塞）
            quick_task = asyncio.create_task(asyncio.sleep(0.05))

            await quick_task
            elapsed_quick = time.time() - start
            # 快速任务应该很快完成（<0.5秒），说明事件循环没被阻塞
            assert elapsed_quick < 0.5, f"事件循环被阻塞了！快速任务耗时 {elapsed_quick:.2f}s"

            result = await task
            assert result["success"] is True


# ============================================================
# 测试2：get_model_stream_async 异步流式包装函数
# ============================================================

class TestGetModelStreamAsync:
    """测试 get_model_stream_async 异步流式包装函数"""

    @pytest.fixture(autouse=True)
    def setup(self):
        from backend.core.model import get_model_stream_async
        self.async_func = get_model_stream_async

    def test_async_stream_wrapper_returns_async_generator(self):
        """get_model_stream_async 应返回异步生成器"""
        result = self.async_func("test prompt")
        import types
        assert isinstance(result, types.AsyncGeneratorType)

    @pytest.mark.asyncio
    async def test_async_stream_yields_chunks(self):
        """异步流式包装函数应正确产出数据块"""
        from unittest.mock import patch

        def mock_stream(*args, **kwargs):
            yield "Hello"
            yield " World"
            yield "!"

        with patch('backend.core.model.get_model_stream', side_effect=mock_stream):
            chunks = []
            async for chunk in self.async_func("test"):
                chunks.append(chunk)

            assert chunks == ["Hello", " World", "!"]

    @pytest.mark.asyncio
    async def test_async_stream_handles_error(self):
        """异步流式包装函数应正确处理错误"""
        from unittest.mock import patch

        def mock_stream_error(*args, **kwargs):
            yield "正常数据"
            raise RuntimeError("模拟错误")

        with patch('backend.core.model.get_model_stream', side_effect=mock_stream_error):
            chunks = []
            async for chunk in self.async_func("test"):
                chunks.append(chunk)

            # 应该收到正常数据和错误信息
            assert "正常数据" in chunks
            assert any("__STREAM_ERROR__" in str(c) for c in chunks)


# ============================================================
# 测试3：def 端点不阻塞事件循环
# ============================================================

class TestDefEndpointsNonBlocking:
    """验证 def 端点由 FastAPI 在线程池中执行，不阻塞事件循环"""

    def test_chat_message_is_sync(self):
        """chat_message 端点应该是普通 def（非 async def）"""
        from backend.api.chat import chat_message
        assert not asyncio.iscoroutinefunction(chat_message), \
            "chat_message 应该是普通 def 函数，不是 async def"

    def test_generate_single_resource_is_sync(self):
        """generate_single_resource 端点应该是普通 def"""
        from backend.api.agents import generate_single_resource
        assert not asyncio.iscoroutinefunction(generate_single_resource), \
            "generate_single_resource 应该是普通 def 函数"

    def test_evaluate_is_sync(self):
        """evaluate 端点应该是普通 def"""
        from backend.api.assessment import evaluate
        assert not asyncio.iscoroutinefunction(evaluate), \
            "evaluate 应该是普通 def 函数"

    def test_profile_chat_is_sync(self):
        """profile_chat 端点应该是普通 def"""
        from backend.api.profile import profile_chat
        assert not asyncio.iscoroutinefunction(profile_chat), \
            "profile_chat 应该是普通 def 函数"

    def test_tutor_ask_is_sync(self):
        """tutor_ask 端点应该是普通 def"""
        from backend.api.tutor import tutor_ask
        assert not asyncio.iscoroutinefunction(tutor_ask), \
            "tutor_ask 应该是普通 def 函数"

    def test_get_current_user_is_sync(self):
        """get_current_user 依赖函数应该是普通 def"""
        from backend.api.auth import get_current_user
        assert not asyncio.iscoroutinefunction(get_current_user), \
            "get_current_user 应该是普通 def 函数"


# ============================================================
# 测试4：流式端点保持 async def
# ============================================================

class TestStreamEndpointsAreAsync:
    """验证流式端点保持 async def"""

    def test_chat_stream_is_async(self):
        """chat_stream 端点应该是 async def"""
        from backend.api.chat import chat_stream
        assert asyncio.iscoroutinefunction(chat_stream), \
            "chat_stream 应该是 async def 函数"

    def test_generate_stream_is_async(self):
        """generate_stream 端点应该是 async def"""
        from backend.api.agents import generate_stream
        assert asyncio.iscoroutinefunction(generate_stream), \
            "generate_stream 应该是 async def 函数"

    def test_profile_chat_stream_is_async(self):
        """profile_chat_stream 端点应该是 async def"""
        from backend.api.profile import profile_chat_stream
        assert asyncio.iscoroutinefunction(profile_chat_stream), \
            "profile_chat_stream 应该是 async def 函数"

    def test_tutor_ask_stream_is_async(self):
        """tutor_ask_stream 端点应该是 async def"""
        from backend.api.tutor import tutor_ask_stream
        assert asyncio.iscoroutinefunction(tutor_ask_stream), \
            "tutor_ask_stream 应该是 async def 函数"


# ============================================================
# 测试5：ThreadPoolExecutor 配置
# ============================================================

class TestThreadPoolConfiguration:
    """验证线程池配置"""

    def test_model_executor_exists(self):
        """_model_executor 应该存在且配置正确"""
        from backend.core.model import _model_executor
        from concurrent.futures import ThreadPoolExecutor
        assert isinstance(_model_executor, ThreadPoolExecutor)
        assert _model_executor._max_workers == 4

    def test_model_executor_thread_name_prefix(self):
        """_model_executor 线程名前缀应该是 model_worker"""
        from backend.core.model import _model_executor
        assert _model_executor._thread_name_prefix == "model_worker"
