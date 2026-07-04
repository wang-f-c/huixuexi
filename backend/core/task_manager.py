"""
异步任务管理器 - 管理多智能体生成任务的异步执行
支持任务创建、进度追踪、结果查询
"""
import asyncio
import json
import logging
import time
import uuid
from typing import Dict, Any, Optional, Callable
from dataclasses import dataclass, field, asdict
from enum import Enum

logger = logging.getLogger(__name__)


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class AgentTaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class AgentProgress:
    """单个智能体的执行进度"""
    agent_name: str
    status: str = AgentTaskStatus.PENDING
    progress: int = 0  # 0-100
    message: str = ""
    result: Optional[Dict[str, Any]] = None
    start_time: Optional[float] = None
    end_time: Optional[float] = None

    def to_dict(self):
        return {
            "agent_name": self.agent_name,
            "status": self.status,
            "progress": self.progress,
            "message": self.message,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "has_result": self.result is not None
        }


@dataclass
class AsyncTask:
    """异步任务"""
    task_id: str
    task_type: str
    topic: str
    user_id: str
    status: str = TaskStatus.PENDING
    total_agents: int = 0
    completed_agents: int = 0
    agents_progress: Dict[str, AgentProgress] = field(default_factory=dict)
    results: Dict[str, Any] = field(default_factory=dict)
    errors: list = field(default_factory=list)
    created_at: float = field(default_factory=time.time)
    started_at: Optional[float] = None
    completed_at: Optional[float] = None

    def to_dict(self):
        return {
            "task_id": self.task_id,
            "task_type": self.task_type,
            "topic": self.topic,
            "user_id": self.user_id,
            "status": self.status,
            "total_agents": self.total_agents,
            "completed_agents": self.completed_agents,
            "progress": int(self.completed_agents / max(self.total_agents, 1) * 100),
            "agents": {k: v.to_dict() for k, v in self.agents_progress.items()},
            "has_results": bool(self.results),
            "errors": self.errors,
            "created_at": self.created_at,
            "elapsed_seconds": round(time.time() - self.created_at, 1) if self.created_at else 0
        }


class TaskManager:
    """
    异步任务管理器
    管理所有异步生成任务的生命周期
    """

    def __init__(self):
        self._tasks: Dict[str, AsyncTask] = {}
        # 进度回调（用于SSE推送）
        self._callbacks: Dict[str, list] = {}
        self._last_cleanup = time.time()

    def _maybe_cleanup(self):
        """自动清理过期任务（每10分钟检查一次）"""
        now = time.time()
        if now - self._last_cleanup > 600:
            self.cleanup_old_tasks()
            self._last_cleanup = now

    def create_task(self, task_type: str, topic: str, user_id: str,
                    agent_names: list) -> AsyncTask:
        """创建异步任务"""
        task_id = f"task_{uuid.uuid4().hex[:12]}"
        task = AsyncTask(
            task_id=task_id,
            task_type=task_type,
            topic=topic,
            user_id=user_id,
            total_agents=len(agent_names)
        )
        for name in agent_names:
            task.agents_progress[name] = AgentProgress(agent_name=name)

        self._tasks[task_id] = task
        self._maybe_cleanup()
        logger.info(f"创建异步任务 {task_id}: {task_type}, 智能体={agent_names}")
        return task

    def get_task(self, task_id: str) -> Optional[AsyncTask]:
        """获取任务"""
        return self._tasks.get(task_id)

    def update_agent_status(self, task_id: str, agent_name: str,
                            status: str, progress: int = 0,
                            message: str = "", result: Dict = None):
        """更新智能体执行状态"""
        task = self._tasks.get(task_id)
        if not task:
            return

        ap = task.agents_progress.get(agent_name)
        if not ap:
            return

        old_status = ap.status
        ap.status = status
        ap.progress = progress
        ap.message = message

        if status == AgentTaskStatus.RUNNING and old_status == AgentTaskStatus.PENDING:
            ap.start_time = time.time()
            if task.status == TaskStatus.PENDING:
                task.status = TaskStatus.RUNNING
                task.started_at = time.time()

        if status == AgentTaskStatus.COMPLETED:
            ap.end_time = time.time()
            ap.progress = 100
            task.completed_agents += 1
            if result:
                ap.result = result
                task.results[agent_name] = result

        if status == AgentTaskStatus.FAILED:
            ap.end_time = time.time()
            task.completed_agents += 1
            if message:
                task.errors.append(f"{agent_name}: {message}")

        # 检查任务是否全部完成
        if task.completed_agents >= task.total_agents:
            task.status = TaskStatus.COMPLETED if task.results else TaskStatus.FAILED
            task.completed_at = time.time()

        # 触发回调
        self._notify_callbacks(task_id, {
            "type": "agent_status",
            "agent_name": agent_name,
            "status": status,
            "progress": progress,
            "message": message,
            "task_progress": int(task.completed_agents / max(task.total_agents, 1) * 100),
            "task_status": task.status
        })

    def add_callback(self, task_id: str, callback: Callable):
        """添加进度回调"""
        if task_id not in self._callbacks:
            self._callbacks[task_id] = []
        self._callbacks[task_id].append(callback)

    def remove_callbacks(self, task_id: str):
        """移除回调"""
        self._callbacks.pop(task_id, None)

    def _notify_callbacks(self, task_id: str, data: Dict):
        """通知回调"""
        callbacks = self._callbacks.get(task_id, [])
        for cb in callbacks:
            try:
                cb(data)
            except Exception as e:
                logger.error(f"回调执行失败: {e}")

    def cleanup_old_tasks(self, max_age_seconds: int = 3600):
        """清理过期任务"""
        now = time.time()
        expired = [
            tid for tid, task in self._tasks.items()
            if now - task.created_at > max_age_seconds
        ]
        for tid in expired:
            del self._tasks[tid]
            self._callbacks.pop(tid, None)
        if expired:
            logger.info(f"清理了 {len(expired)} 个过期任务")


# 全局任务管理器
task_manager = TaskManager()
