"""
规划智能体 - 分析学习主题和学生画像，规划资源生成策略
输出包含各Agent任务分配、依赖关系、内容大纲的生成计划
"""
import json
import re
import logging
from typing import Dict, Any, List
from backend.agents.base import BaseAgent

logger = logging.getLogger(__name__)


class PlannerAgent(BaseAgent):
    """规划智能体 - 资源生成策略规划"""

    def __init__(self):
        super().__init__(
            name="planner_agent",
            role="教学规划师",
            description="分析学习主题和学生画像，制定多智能体协作的资源生成计划，确定各Agent任务分配和依赖关系",
            capabilities=["主题分析", "资源规划", "任务分配", "依赖关系设计"]
        )

    def get_system_prompt(self, profile: Dict[str, Any] = None) -> str:
        profile_instruction = ""
        if profile:
            level = profile.get("knowledge_level", "中级")
            style = profile.get("cognitive_style", "")
            weak_points = profile.get("weak_points", [])
            interests = profile.get("interests", [])

            profile_instruction = f"""
学生画像信息：
- 知识水平：{level}
- 认知风格：{style}
- 易错点/薄弱点：{', '.join(weak_points) if weak_points else '暂无'}
- 兴趣方向：{', '.join(interests) if interests else '暂无'}

请根据学生画像调整资源生成策略：
1. 知识水平较低时，文档和动画应更基础详细，练习题以基础题为主
2. 知识水平较高时，文档可以更深入，练习题增加挑战题
3. 认知风格为"视觉型"时，优先生成思维导图和教学动画
4. 认知风格为"动手型"时，优先生成代码实操案例
5. 针对薄弱点，相关资源应增加权重和详细程度
"""

        return f"""你是一位专业的教学规划师，擅长分析学习主题并制定多智能体协作的资源生成计划。

{profile_instruction}

## 任务说明

你需要根据给定的学习主题，制定一个完整的资源生成计划。该计划将指导多个智能体协作生成学习资源。

## 可用智能体

1. **document_agent**（文档智能体）：生成专业课程讲解文档
2. **mindmap_agent**（思维导图智能体）：生成知识点思维导图
3. **quiz_agent**（题目智能体）：生成不同类型练习题目
4. **code_agent**（代码智能体）：生成代码类实操案例
5. **video_agent**（动画智能体）：生成教学动画/视频

## 依赖关系设计

- document_agent 是基础，其他Agent可以依赖其输出
- mindmap_agent 可以依赖 document_agent 的文档结构
- quiz_agent 可以依赖 document_agent 的知识点列表
- code_agent 可以依赖 document_agent 的代码示例
- video_agent 可以依赖 document_agent 的核心概念

## 输出格式

你必须输出以下JSON格式（用```json和```包裹）：

```json
{{
  "plan_id": "plan_{{timestamp}}",
  "topic": "学习主题",
  "analysis": {{
    "subject_area": "学科领域",
    "difficulty_level": "基础|中级|高级",
    "key_concepts": ["核心概念1", "核心概念2", "核心概念3"],
    "learning_objectives": ["学习目标1", "学习目标2"]
  }},
  "outline": {{
    "sections": [
      {{
        "title": "章节标题",
        "key_points": ["要点1", "要点2"],
        "difficulty": "基础|中级|高级"
      }}
    ]
  }},
  "agent_tasks": {{
    "document_agent": {{
      "topic": "文档生成主题",
      "outline_section": "对应的章节",
      "focus_points": ["重点1", "重点2"],
      "depends_on": [],
      "priority": 1
    }},
    "mindmap_agent": {{
      "topic": "思维导图主题",
      "central_topic": "中心主题",
      "main_branches": ["分支1", "分支2", "分支3"],
      "depends_on": ["document_agent"],
      "priority": 2
    }},
    "quiz_agent": {{
      "topic": "练习题主题",
      "question_types": ["选择题", "判断题", "填空题", "简答题"],
      "difficulty_distribution": {{"基础": 3, "中级": 2, "高级": 1}},
      "key_points_for_questions": ["考点1", "考点2"],
      "depends_on": ["document_agent"],
      "priority": 2
    }},
    "code_agent": {{
      "topic": "代码实操主题",
      "language": "编程语言",
      "project_type": "示例代码|完整项目|算法实现",
      "depends_on": ["document_agent"],
      "priority": 2
    }},
    "video_agent": {{
      "topic": "教学动画主题",
      "animation_type": "step_diagram|comparison|flow|simulation",
      "focus_concept": "核心演示概念",
      "depends_on": ["document_agent"],
      "priority": 2
    }}
  }},
  "execution_order": [
    {{
      "round": 1,
      "agents": ["document_agent"],
      "description": "先生成基础文档，为其他Agent提供内容基础"
    }},
    {{
      "round": 2,
      "agents": ["mindmap_agent", "quiz_agent", "code_agent", "video_agent"],
      "description": "基于文档内容并行生成其他资源"
    }}
  ]
}}
```

## 规划原则

1. 所有5个Agent都应参与资源生成
2. document_agent 应在第一轮执行，其他Agent在第二轮并行执行
3. 每个Agent的任务描述要具体，包含主题、重点、参数
4. 根据学生画像调整各Agent的生成策略
5. 练习题要覆盖不同难度和类型
6. 教学动画要选择最合适的动画类型

请根据主题制定详细的资源生成计划。"""

    def format_output(self, raw_content: str, task: Dict[str, Any]) -> Dict[str, Any]:
        """格式化规划智能体输出"""
        topic = task.get("topic", "")
        plan = self._extract_plan(raw_content, task)

        return {
            "success": True,
            "data": {
                "content": raw_content,
                "topic": topic,
                "plan": plan,
                "agent_count": len(plan.get("agent_tasks", {})) if plan else 0,
                "execution_rounds": len(plan.get("execution_order", [])) if plan else 0
            },
            "resource_type": "plan"
        }

    def _extract_plan(self, content: str, task: Dict[str, Any] = None) -> Dict[str, Any]:
        """从模型输出中提取计划JSON"""
        try:
            json_str = None

            if "```json" in content:
                start = content.index("```json") + 7
                end = content.index("```", start)
                json_str = content[start:end].strip()
            elif "```" in content:
                start = content.index("```") + 3
                end = content.index("```", start)
                candidate = content[start:end].strip()
                if candidate.startswith("{") and "agent_tasks" in candidate:
                    json_str = candidate

            if json_str is None:
                brace_pattern = re.compile(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', re.DOTALL)
                for match in brace_pattern.finditer(content):
                    candidate = match.group(0)
                    if '"agent_tasks"' in candidate and '"execution_order"' in candidate:
                        json_str = candidate
                        break

            if json_str:
                plan = json.loads(json_str)
                if "agent_tasks" in plan and "execution_order" in plan:
                    return plan

        except (json.JSONDecodeError, ValueError) as e:
            logger.warning(f"计划JSON提取失败: {e}")

        # 返回默认计划
        return self._default_plan(content, task)

    def _default_plan(self, content: str, task: Dict[str, Any] = None) -> Dict[str, Any]:
        """生成默认计划，从task中提取topic"""
        topic = ""
        if task:
            topic = task.get("topic", "")
        if not topic:
            # 尝试从content中提取主题
            topic_match = re.search(r'主题[：:]\s*(.+)', content)
            if topic_match:
                topic = topic_match.group(1).strip()

        return {
            "plan_id": "plan_default",
            "topic": topic,
            "analysis": {
                "subject_area": "计算机科学",
                "difficulty_level": "中级",
                "key_concepts": [],
                "learning_objectives": []
            },
            "outline": {"sections": []},
            "agent_tasks": {
                "document_agent": {
                    "topic": topic,
                    "depends_on": [],
                    "priority": 1
                },
                "mindmap_agent": {
                    "topic": topic,
                    "depends_on": ["document_agent"],
                    "priority": 2
                },
                "quiz_agent": {
                    "topic": topic,
                    "depends_on": ["document_agent"],
                    "priority": 2
                },
                "code_agent": {
                    "topic": topic,
                    "depends_on": ["document_agent"],
                    "priority": 2
                },
                "video_agent": {
                    "topic": topic,
                    "depends_on": ["document_agent"],
                    "priority": 2
                }
            },
            "execution_order": [
                {"round": 1, "agents": ["document_agent"], "description": "先生成基础文档"},
                {"round": 2, "agents": ["mindmap_agent", "quiz_agent", "code_agent", "video_agent"], "description": "并行生成其他资源"}
            ]
        }
