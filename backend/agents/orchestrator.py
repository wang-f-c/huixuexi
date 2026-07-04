"""
编排智能体 - 协调多个智能体协同工作
负责任务分析、智能体调度、结果汇总
支持同步/异步/并行/协作链路执行模式
"""
import asyncio
import logging
from typing import Dict, Any, List, Optional
from concurrent.futures import ThreadPoolExecutor
from backend.agents.base import BaseAgent
from backend.agents.profile_agent import ProfileAgent
from backend.agents.document_agent import DocumentAgent
from backend.agents.mindmap_agent import MindmapAgent
from backend.agents.quiz_agent import QuizAgent
from backend.agents.code_agent import CodeAgent
from backend.agents.video_agent import VideoAgent
from backend.agents.planner_agent import PlannerAgent
from backend.agents.review_agent import ReviewAgent
from backend.agents.tutor_agent import TutorAgent
from backend.core.task_manager import task_manager, AgentTaskStatus

logger = logging.getLogger(__name__)

# 线程池用于并行执行同步的智能体任务
import os
_executor = ThreadPoolExecutor(max_workers=int(os.environ.get("ORCHESTRATOR_WORKERS", "8")))


class OrchestratorAgent:
    """
    编排智能体 - 多智能体协同的核心调度器
    负责任务分析、智能体选择、并行/串行/协作链路调度、结果汇总
    """

    def __init__(self):
        self.agents: Dict[str, BaseAgent] = {}
        self._register_agents()

    def _register_agents(self):
        """注册所有智能体"""
        agents_list = [
            ProfileAgent(),
            PlannerAgent(),
            DocumentAgent(),
            MindmapAgent(),
            QuizAgent(),
            CodeAgent(),
            VideoAgent(),
            ReviewAgent(),
            TutorAgent(),
        ]
        for agent in agents_list:
            self.agents[agent.name] = agent
        logger.info(f"已注册 {len(self.agents)} 个智能体: {list(self.agents.keys())}")

    def get_agent(self, agent_name: str) -> Optional[BaseAgent]:
        """获取指定智能体"""
        return self.agents.get(agent_name)

    def get_all_agents_info(self) -> List[Dict[str, Any]]:
        """获取所有智能体信息"""
        return [agent.get_info() for agent in self.agents.values()]

    def analyze_task(self, task_type: str, task: Dict[str, Any]) -> List[str]:
        """
        分析任务，决定调用哪些智能体
        """
        task_agent_map = {
            "profile_build": ["profile_agent"],
            "profile_update": ["profile_agent"],
            "full_resource": ["document_agent", "mindmap_agent", "quiz_agent", "code_agent", "video_agent"],
            "document": ["document_agent"],
            "mindmap": ["mindmap_agent"],
            "quiz": ["quiz_agent"],
            "code": ["code_agent"],
            "video": ["video_agent"],
            "tutor": ["tutor_agent"],
            "reading": ["document_agent"],
            "learning_path": ["document_agent", "mindmap_agent", "quiz_agent"],
        }

        agents = task_agent_map.get(task_type, [])

        if not agents:
            topic = task.get("topic", "").lower()
            requirements = task.get("requirements", "").lower()
            combined = topic + " " + requirements

            if any(kw in combined for kw in ["画像", "profile", "了解我", "我的情况"]):
                agents = ["profile_agent"]
            elif any(kw in combined for kw in ["思维导图", "知识结构", "mindmap"]):
                agents = ["mindmap_agent"]
            elif any(kw in combined for kw in ["题目", "练习", "quiz", "考试"]):
                agents = ["quiz_agent"]
            elif any(kw in combined for kw in ["代码", "编程", "code", "实操"]):
                agents = ["code_agent"]
            elif any(kw in combined for kw in ["动画", "视频", "video", "演示"]):
                agents = ["video_agent"]
            elif any(kw in combined for kw in ["答疑", "辅导", "tutor", "不懂", "为什么"]):
                agents = ["tutor_agent"]
            else:
                agents = ["document_agent", "mindmap_agent", "quiz_agent", "code_agent", "video_agent"]

        return agents

    def execute_single(self, agent_name: str, task: Dict[str, Any],
                       profile: Dict[str, Any] = None,
                       use_rag: bool = True,
                       prefer_model: str = None,
                       shared_context: Dict[str, Any] = None) -> Dict[str, Any]:
        """执行单个智能体任务（同步），支持注入共享上下文"""
        agent = self.agents.get(agent_name)
        if not agent:
            return {
                "success": False,
                "error": f"智能体 {agent_name} 不存在",
                "agent_name": agent_name
            }

        # 如果有共享上下文，注入到task中
        enriched_task = dict(task)
        if shared_context:
            enriched_task["shared_context"] = shared_context

        logger.info(f"调度智能体 {agent_name} 执行任务: {task.get('topic', '')[:50]}")
        return agent.execute(enriched_task, profile, use_rag, prefer_model)

    def execute_collaborative(self, task_type: str, task: Dict[str, Any],
                              profile: Dict[str, Any] = None,
                              prefer_model: str = None) -> Dict[str, Any]:
        """协同执行多个智能体任务（串行，兼容旧接口）"""
        agent_names = self.analyze_task(task_type, task)
        logger.info(f"任务类型 {task_type}，调度智能体: {agent_names}")

        results = {}
        errors = []
        success_count = 0

        for agent_name in agent_names:
            try:
                result = self.execute_single(
                    agent_name=agent_name,
                    task=task,
                    profile=profile,
                    use_rag=True,
                    prefer_model=prefer_model,
                    shared_context=results if results else None
                )
                results[agent_name] = result
                if result.get("success"):
                    success_count += 1
                else:
                    errors.append(f"{agent_name}: {result.get('error', '未知错误')}")
            except Exception as e:
                logger.error(f"智能体 {agent_name} 执行异常: {e}")
                results[agent_name] = {"success": False, "error": str(e), "agent_name": agent_name}
                errors.append(f"{agent_name}: {str(e)}")

        return {
            "success": success_count > 0,
            "task_type": task_type,
            "total_agents": len(agent_names),
            "success_agents": success_count,
            "results": results,
            "errors": errors if errors else None
        }

    async def execute_collaborative_async(self, task_type: str, task: Dict[str, Any],
                                          profile: Dict[str, Any] = None,
                                          prefer_model: str = None,
                                          task_id: str = None) -> Dict[str, Any]:
        """
        协同执行多个智能体任务（异步并行）
        使用线程池并行执行各智能体，通过task_manager追踪进度
        """
        agent_names = self.analyze_task(task_type, task)
        logger.info(f"[异步并行] 任务类型 {task_type}，调度智能体: {agent_names}")

        # 创建异步任务（如果未提供task_id）
        if task_id:
            async_task = task_manager.get_task(task_id)
        else:
            async_task = task_manager.create_task(task_type, task.get("topic", ""), "default", agent_names)

        # 定义单个智能体执行函数
        def run_agent(agent_name: str) -> tuple:
            """在线程池中执行单个智能体"""
            try:
                task_manager.update_agent_status(
                    async_task.task_id, agent_name,
                    AgentTaskStatus.RUNNING, 10, "正在生成..."
                )
                result = self.execute_single(
                    agent_name=agent_name,
                    task=task,
                    profile=profile,
                    use_rag=True,
                    prefer_model=prefer_model
                )
                if result.get("success"):
                    task_manager.update_agent_status(
                        async_task.task_id, agent_name,
                        AgentTaskStatus.COMPLETED, 100, "生成完成", result
                    )
                else:
                    task_manager.update_agent_status(
                        async_task.task_id, agent_name,
                        AgentTaskStatus.FAILED, 0, result.get("error", "生成失败")
                    )
                return (agent_name, result)
            except Exception as e:
                logger.error(f"智能体 {agent_name} 执行异常: {e}")
                task_manager.update_agent_status(
                    async_task.task_id, agent_name,
                    AgentTaskStatus.FAILED, 0, str(e)
                )
                return (agent_name, {"success": False, "error": str(e), "agent_name": agent_name})

        # 并行执行所有智能体
        loop = asyncio.get_running_loop()
        futures = []
        for agent_name in agent_names:
            future = loop.run_in_executor(_executor, run_agent, agent_name)
            futures.append(future)

        # 等待所有完成
        completed = await asyncio.gather(*futures, return_exceptions=True)

        # 汇总结果
        results = {}
        errors = []
        success_count = 0

        for item in completed:
            if isinstance(item, Exception):
                errors.append(str(item))
                continue
            agent_name, result = item
            results[agent_name] = result
            if result.get("success"):
                success_count += 1
            else:
                errors.append(f"{agent_name}: {result.get('error', '未知错误')}")

        return {
            "success": success_count > 0,
            "task_type": task_type,
            "total_agents": len(agent_names),
            "success_agents": success_count,
            "results": results,
            "errors": errors if errors else None,
            "task_id": async_task.task_id
        }

    async def execute_with_plan(self, task_type: str, task: Dict[str, Any],
                                profile: Dict[str, Any] = None,
                                prefer_model: str = None,
                                task_id: str = None) -> Dict[str, Any]:
        """
        基于规划智能体的计划执行（协作链路模式）
        流程：PlannerAgent规划 → 按依赖拓扑排序执行 → ReviewAgent审核
        """
        logger.info(f"[协作链路] 开始执行任务: {task_type}")

        # 创建异步任务
        if task_id:
            async_task = task_manager.get_task(task_id)
        else:
            all_agent_names = ["planner_agent", "document_agent", "mindmap_agent",
                               "quiz_agent", "code_agent", "video_agent", "review_agent"]
            async_task = task_manager.create_task(
                task_type, task.get("topic", ""), "default", all_agent_names
            )

        # ===== 第一步：PlannerAgent规划 =====
        task_manager.update_agent_status(
            async_task.task_id, "planner_agent",
            AgentTaskStatus.RUNNING, 10, "正在分析主题，制定生成计划..."
        )

        plan_result = self.execute_single(
            agent_name="planner_agent",
            task=task,
            profile=profile,
            prefer_model=prefer_model
        )

        if not plan_result.get("success"):
            task_manager.update_agent_status(
                async_task.task_id, "planner_agent",
                AgentTaskStatus.FAILED, 0, "规划失败，使用默认策略"
            )
            # 降级为普通并行执行
            return await self.execute_collaborative_async(task_type, task, profile, prefer_model, async_task.task_id)

        plan_data = plan_result.get("data", {}).get("plan", {})
        execution_order = plan_data.get("execution_order", [])
        agent_tasks = plan_data.get("agent_tasks", {})

        task_manager.update_agent_status(
            async_task.task_id, "planner_agent",
            AgentTaskStatus.COMPLETED, 100, "生成计划制定完成", plan_result
        )

        # ===== 第二步：按执行轮次执行 =====
        shared_context = {"plan": plan_data}
        results = {"planner_agent": plan_result}

        if not execution_order:
            # 默认两轮执行
            execution_order = [
                {"round": 1, "agents": ["document_agent"], "description": "先生成基础文档"},
                {"round": 2, "agents": ["mindmap_agent", "quiz_agent", "code_agent", "video_agent"], "description": "并行生成其他资源"}
            ]

        for round_info in execution_order:
            round_num = round_info.get("round", 0)
            round_agents = round_info.get("agents", [])
            round_desc = round_info.get("description", "")

            logger.info(f"[协作链路] 第{round_num}轮执行: {round_agents} - {round_desc}")

            # 更新每个Agent的状态为等待中
            for agent_name in round_agents:
                if agent_name in self.agents:
                    task_manager.update_agent_status(
                        async_task.task_id, agent_name,
                        AgentTaskStatus.RUNNING, 20, f"正在{round_desc}..."
                    )

            # 构建增强的task（注入前序结果）
            enriched_task = dict(task)
            if shared_context:
                enriched_task["shared_context"] = shared_context

            # 为每个Agent定制task参数
            def run_round_agent(agent_name: str) -> tuple:
                try:
                    # 从plan中获取该Agent的定制参数
                    agent_plan = agent_tasks.get(agent_name, {})
                    agent_task = dict(enriched_task)
                    if agent_plan:
                        # 注入plan中的定制参数
                        if agent_plan.get("topic"):
                            agent_task["topic"] = agent_plan["topic"]
                        if agent_plan.get("focus_points"):
                            agent_task["focus_points"] = agent_plan["focus_points"]
                        if agent_plan.get("question_types"):
                            agent_task["question_types"] = agent_plan["question_types"]
                        if agent_plan.get("animation_type"):
                            agent_task["animation_type"] = agent_plan["animation_type"]

                    task_manager.update_agent_status(
                        async_task.task_id, agent_name,
                        AgentTaskStatus.RUNNING, 40, "正在生成..."
                    )

                    result = self.execute_single(
                        agent_name=agent_name,
                        task=agent_task,
                        profile=profile,
                        use_rag=True,
                        prefer_model=prefer_model,
                        shared_context=shared_context
                    )

                    if result.get("success"):
                        task_manager.update_agent_status(
                            async_task.task_id, agent_name,
                            AgentTaskStatus.COMPLETED, 100, "生成完成", result
                        )
                    else:
                        task_manager.update_agent_status(
                            async_task.task_id, agent_name,
                            AgentTaskStatus.FAILED, 0, result.get("error", "生成失败")
                        )
                    return (agent_name, result)
                except Exception as e:
                    logger.error(f"智能体 {agent_name} 执行异常: {e}")
                    task_manager.update_agent_status(
                        async_task.task_id, agent_name,
                        AgentTaskStatus.FAILED, 0, str(e)
                    )
                    return (agent_name, {"success": False, "error": str(e), "agent_name": agent_name})

            # 同一轮内的Agent并行执行
            loop = asyncio.get_running_loop()
            futures = []
            for agent_name in round_agents:
                if agent_name in self.agents:
                    future = loop.run_in_executor(_executor, run_round_agent, agent_name)
                    futures.append(future)

            completed = await asyncio.gather(*futures, return_exceptions=True)

            # 收集本轮结果到shared_context
            for item in completed:
                if isinstance(item, Exception):
                    continue
                agent_name, result = item
                results[agent_name] = result
                if result.get("success"):
                    shared_context[agent_name] = result.get("data", {})

        # ===== 第三步：ReviewAgent审核 =====
        task_manager.update_agent_status(
            async_task.task_id, "review_agent",
            AgentTaskStatus.RUNNING, 10, "正在审核生成内容..."
        )

        review_agent = self.agents.get("review_agent")
        if review_agent:
            try:
                # 构建审核提示词
                review_prompt = review_agent.build_review_prompt(
                    {k: v for k, v in results.items() if k != "planner_agent"},
                    profile
                )
                review_task = dict(task)
                review_task["topic"] = review_prompt

                review_result = self.execute_single(
                    agent_name="review_agent",
                    task=review_task,
                    profile=profile,
                    prefer_model=prefer_model
                )

                if review_result.get("success"):
                    review_data = review_result.get("data", {}).get("review", {})
                    need_regenerate = review_data.get("need_regenerate", False)

                    task_manager.update_agent_status(
                        async_task.task_id, "review_agent",
                        AgentTaskStatus.COMPLETED, 100,
                        f"审核完成，评分: {review_data.get('overall_score', 'N/A')}",
                        review_result
                    )

                    results["review_agent"] = review_result

                    # 如果需要重新生成，对低分资源重新生成一次
                    if need_regenerate:
                        regenerate_targets = review_data.get("regenerate_targets", [])
                        logger.info(f"[协作链路] 审核未通过，重新生成: {regenerate_targets}")
                        for target in regenerate_targets:
                            if target in self.agents and target not in ["planner_agent", "review_agent"]:
                                task_manager.update_agent_status(
                                    async_task.task_id, target,
                                    AgentTaskStatus.RUNNING, 10, "根据审核意见重新生成..."
                                )
                                retry_result = self.execute_single(
                                    agent_name=target,
                                    task=enriched_task,
                                    profile=profile,
                                    use_rag=True,
                                    prefer_model=prefer_model,
                                    shared_context=shared_context
                                )
                                results[f"{target}_retry"] = retry_result
                                if retry_result.get("success"):
                                    task_manager.update_agent_status(
                                        async_task.task_id, target,
                                        AgentTaskStatus.COMPLETED, 100, "重新生成完成", retry_result
                                    )
                                    shared_context[target] = retry_result.get("data", {})
                else:
                    task_manager.update_agent_status(
                        async_task.task_id, "review_agent",
                        AgentTaskStatus.FAILED, 0, "审核失败"
                    )
            except Exception as e:
                logger.error(f"审核智能体执行异常: {e}")
                task_manager.update_agent_status(
                    async_task.task_id, "review_agent",
                    AgentTaskStatus.FAILED, 0, str(e)
                )

        # 汇总结果
        success_count = sum(1 for r in results.values() if r.get("success"))
        errors = [f"{k}: {v.get('error', '未知错误')}" for k, v in results.items() if not v.get("success")]

        return {
            "success": success_count > 0,
            "task_type": task_type,
            "total_agents": len(results),
            "success_agents": success_count,
            "results": results,
            "shared_context": shared_context,
            "errors": errors if errors else None,
            "task_id": async_task.task_id,
            "collaboration_mode": "planned"
        }

    def execute_agent_stream(self, agent_name: str, task: Dict[str, Any],
                             profile: Dict[str, Any] = None,
                             use_rag: bool = True,
                             prefer_model: str = None):
        """流式执行单个智能体"""
        agent = self.agents.get(agent_name)
        if not agent:
            yield f"智能体 {agent_name} 不存在"
            return

        yield from agent.execute_stream(task, profile, use_rag, prefer_model)


# 全局编排器实例
orchestrator = OrchestratorAgent()
