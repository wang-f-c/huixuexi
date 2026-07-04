"""
智能体基类 - 定义统一的智能体接口和核心能力
"""
import logging
from typing import Dict, Any, Optional, List
from abc import ABC, abstractmethod
from backend.core.model import get_model_response, get_model_stream
from backend.core.rag import rag_manager

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """
    智能体基类
    所有智能体必须继承此类并实现 execute 方法
    """

    def __init__(self, name: str, role: str, description: str, capabilities: List[str]):
        """
        初始化智能体

        Args:
            name: 智能体名称（唯一标识）
            role: 角色描述
            description: 功能描述
            capabilities: 能力列表
        """
        self.name = name
        self.role = role
        self.description = description
        self.capabilities = capabilities

    @abstractmethod
    def get_system_prompt(self, profile: Dict[str, Any] = None) -> str:
        """
        获取智能体的系统提示词

        Args:
            profile: 学生画像数据（可选）

        Returns:
            str: 系统提示词
        """
        pass

    @abstractmethod
    def format_output(self, raw_content: str, task: Dict[str, Any]) -> Dict[str, Any]:
        """
        格式化智能体输出为标准结构

        Args:
            raw_content: 模型原始输出
            task: 任务数据

        Returns:
            Dict: 标准化输出，包含 success, data, resource_type 等字段
        """
        pass

    def execute(self, task: Dict[str, Any], profile: Dict[str, Any] = None,
                use_rag: bool = True, prefer_model: str = None) -> Dict[str, Any]:
        """
        执行智能体任务（非流式）

        Args:
            task: 任务数据，包含 topic, requirements 等
            profile: 学生画像数据
            use_rag: 是否使用RAG检索
            prefer_model: 优先使用的模型

        Returns:
            Dict: 包含 success, data, agent_name, resource_type 的结果
        """
        try:
            prompt = self._build_prompt(task, profile, use_rag)
            system_prompt = self.get_system_prompt(profile)

            result = get_model_response(
                prompt=prompt,
                system_prompt=system_prompt,
                prefer_model=prefer_model
            )

            if not result.get("success"):
                return {
                    "success": False,
                    "error": result.get("error", "模型调用失败"),
                    "agent_name": self.name,
                    "resource_type": self.name
                }

            formatted = self.format_output(result["content"], task)
            formatted["agent_name"] = self.name
            formatted["model"] = result.get("model")
            return formatted

        except Exception as e:
            logger.error(f"智能体 {self.name} 执行失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "agent_name": self.name,
                "resource_type": self.name
            }

    def execute_stream(self, task: Dict[str, Any], profile: Dict[str, Any] = None,
                       use_rag: bool = True, prefer_model: str = None):
        """
        执行智能体任务（流式）

        Args:
            task: 任务数据
            profile: 学生画像数据
            use_rag: 是否使用RAG检索
            prefer_model: 优先使用的模型

        Yields:
            str: 模型生成的文本片段
        """
        try:
            prompt = self._build_prompt(task, profile, use_rag)
            system_prompt = self.get_system_prompt(profile)

            yield from get_model_stream(
                prompt=prompt,
                system_prompt=system_prompt,
                prefer_model=prefer_model
            )
        except Exception as e:
            logger.error(f"智能体 {self.name} 流式执行失败: {e}")
            yield f"智能体 {self.name} 执行出错: {str(e)}"

    def _build_prompt(self, task: Dict[str, Any], profile: Dict[str, Any] = None,
                      use_rag: bool = True) -> str:
        """
        构建完整的提示词，包含RAG上下文和画像信息

        Args:
            task: 任务数据
            profile: 学生画像
            use_rag: 是否使用RAG

        Returns:
            str: 完整提示词
        """
        topic = task.get("topic", "")
        requirements = task.get("requirements", "")

        prompt_parts = []

        # 添加画像上下文
        if profile:
            profile_context = self._format_profile_context(profile)
            prompt_parts.append(f"【当前学生画像】\n{profile_context}")

        # 添加RAG检索结果
        if use_rag and topic:
            rag_results = rag_manager.retrieve(topic)
            context_str = rag_manager.format_context(rag_results)
            if context_str:
                prompt_parts.append(f"【知识库参考资料】\n{context_str}")

        # 添加任务描述
        prompt_parts.append(f"【任务主题】\n{topic}")
        if requirements:
            prompt_parts.append(f"【具体要求】\n{requirements}")

        return "\n\n".join(prompt_parts)

    def _format_profile_context(self, profile: Dict[str, Any]) -> str:
        """
        格式化学生画像为文本上下文

        Args:
            profile: 学生画像数据

        Returns:
            str: 格式化的画像文本
        """
        if not profile:
            return ""

        parts = []
        dimension_map = {
            "knowledge_level": "知识基础",
            "cognitive_style": "认知风格",
            "error_patterns": "易错点偏好",
            "learning_goals": "学习目标",
            "learning_pace": "学习节奏",
            "interests": "兴趣方向"
        }

        for key, label in dimension_map.items():
            value = profile.get(key)
            if value:
                if isinstance(value, list):
                    value = "、".join(str(v) for v in value)
                parts.append(f"- {label}：{value}")

        return "\n".join(parts)

    def get_info(self) -> Dict[str, Any]:
        """
        获取智能体信息

        Returns:
            Dict: 智能体基本信息
        """
        return {
            "name": self.name,
            "role": self.role,
            "description": self.description,
            "capabilities": self.capabilities
        }
