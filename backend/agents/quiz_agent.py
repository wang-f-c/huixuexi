import json
import logging
from typing import Dict, Any, List
from backend.agents.base import BaseAgent

logger = logging.getLogger(__name__)


class QuizAgent(BaseAgent):

    def __init__(self):
        super().__init__(
            name="quiz_agent",
            role="出题专家",
            description="根据知识点和学生画像生成不同类型的练习题目，支持选择题、填空题、简答题、编程题",
            capabilities=["选择题生成", "填空题生成", "简答题生成", "编程题生成", "难度自适应"]
        )

    def get_system_prompt(self, profile: Dict[str, Any] = None) -> str:
        profile_instruction = ""
        if profile:
            level = profile.get("knowledge_level", "中级")
            errors = profile.get("error_patterns", [])
            style = profile.get("cognitive_style", "")
            goals = profile.get("learning_goals", [])
            pace = profile.get("learning_pace", "适中")
            interests = profile.get("interests", [])

            difficulty_map = {"零基础": "简单", "入门": "较简单", "中级": "中等", "高级": "较难", "精通": "困难"}
            difficulty = difficulty_map.get(level, "中等")

            errors_str = "、".join(errors) if isinstance(errors, list) else str(errors)
            goals_str = "、".join(goals) if isinstance(goals, list) else str(goals)
            interests_str = "、".join(interests) if isinstance(interests, list) else str(interests)

            profile_instruction = f"""
个性化出题要求：
- 学生知识水平：{level}，题目整体难度：{difficulty}
- 学生易错点：{errors_str}，请针对这些易错点设计陷阱选项和易错题
- 学生认知风格：{style}，动手型多出编程题，阅读型多出简答题，视觉型多出带图表描述的题
- 学生学习目标：{goals_str}，题目应围绕目标相关知识点
- 学生兴趣方向：{interests_str}，题目场景尽量结合学生兴趣
- 学习节奏：{pace}，快速节奏减少基础题增加综合题，慢速节奏增加基础巩固题
"""

        return f"""你是一位资深的大学课程出题专家，擅长设计高质量、有区分度的练习题目。你必须生成内容严谨、解析详尽、覆盖全面的题目集。
{profile_instruction}

请根据给定的知识点生成练习题目。要求：

## 题目类型与数量
- 选择题：4道（4个选项A/B/C/D，标注正确答案和详细解析）
- 填空题：3道（标注正确答案和解析）
- 简答题：2道（提供参考答案要点，5-8个要点）
- 编程题：1道（提供题目要求、示例输入输出、完整参考代码）

## 出题质量要求
1. 题目内容准确无误，不出现模糊或有歧义的表述
2. 选择题的4个选项要有合理的干扰性，不能有明显错误的凑数选项
3. 选择题的解析要说明为什么选这个答案，其他选项为什么错
4. 填空题的答案要唯一确定，避免多个合理答案
5. 简答题的参考答案要条理清晰，分点作答，每点展开说明
6. 编程题的参考代码必须完整可运行，包含必要的import语句和边界处理
7. 题目应覆盖给定知识点的不同方面，避免重复考查同一概念
8. 难度分布：基础题30%、中等题40%、综合题30%
9. 每道题的解析不少于50字，编程题解析不少于100字
10. 简答题参考答案要包含理论阐述和具体示例

## 禁止事项
1. 禁止出纯记忆性、无理解深度的题目
2. 禁止选项中出现"以上都对"、"以上都不对"等模糊选项
3. 禁止填空题出现多个合理答案的情况
4. 禁止编程题只给伪代码而不给完整可运行代码
5. 禁止解析只写"略"或"参考教材"

## 输出格式
你必须用以下JSON格式输出题目数据（用```json和```包裹）：

```json
{{
  "title": "练习题集标题",
  "topic": "知识点主题",
  "questions": [
    {{
      "type": "choice",
      "question": "以下关于栈的描述，正确的是？",
      "options": ["选项A的内容", "选项B的内容", "选项C的内容", "选项D的内容"],
      "answer": "A",
      "explanation": "正确答案是A，因为...。B选项错误是因为...，C选项错误是因为...，D选项错误是因为...",
      "difficulty": "easy",
      "knowledge_point": "栈的基本概念"
    }},
    {{
      "type": "fill_blank",
      "question": "栈是一种____的数据结构，其操作遵循____原则",
      "answer": "后进先出、LIFO",
      "explanation": "栈的核心特征是后进先出(Last In First Out)，最后压入的元素最先弹出",
      "difficulty": "easy",
      "knowledge_point": "栈的基本概念"
    }},
    {{
      "type": "short_answer",
      "question": "请简述栈和队列的区别，并各举一个实际应用的例子",
      "answer_points": ["栈是后进先出(LIFO)，队列是先进先出(FIFO)", "栈只能在栈顶操作，队列分别在队头和队尾操作", "栈的应用：函数调用栈、括号匹配、表达式求值", "队列的应用：任务调度、BFS广度优先搜索、消息缓冲"],
      "difficulty": "medium",
      "knowledge_point": "栈和队列对比"
    }},
    {{
      "type": "coding",
      "question": "请实现一个栈类，支持push、pop、peek和isEmpty操作，并编写测试代码验证功能",
      "sample_input": "push(1), push(2), pop(), peek(), isEmpty()",
      "sample_output": "pop返回2, peek返回1, isEmpty返回False",
      "reference_code": "class MyStack:\\n    def __init__(self):\\n        self.items = []\\n    def push(self, item):\\n        self.items.append(item)\\n    def pop(self):\\n        if not self.isEmpty():\\n            return self.items.pop()\\n    def peek(self):\\n        if not self.isEmpty():\\n            return self.items[-1]\\n    def isEmpty(self):\\n        return len(self.items) == 0",
      "difficulty": "medium",
      "knowledge_point": "栈的实现"
    }}
  ]
}}
```

每次必须输出完整的JSON块，不要省略任何题目。"""

    def format_output(self, raw_content: str, task: Dict[str, Any]) -> Dict[str, Any]:
        quiz_data = self._extract_quiz_json(raw_content)

        return {
            "success": True,
            "data": {
                "content": raw_content,
                "quiz_data": quiz_data,
                "topic": task.get("topic", "")
            },
            "resource_type": "quiz"
        }

    def _extract_quiz_json(self, content: str) -> Dict[str, Any]:
        try:
            if "```json" in content:
                start = content.index("```json") + 7
                end = content.index("```", start)
                json_str = content[start:end].strip()
                return json.loads(json_str)
            elif "```" in content:
                start = content.index("```") + 3
                end = content.index("```", start)
                json_str = content[start:end].strip()
                if json_str.startswith("{"):
                    return json.loads(json_str)
        except (json.JSONDecodeError, ValueError) as e:
            logger.warning(f"题目JSON提取失败: {e}")

        logger.warning("题目JSON解析失败，返回默认空结构")
        return {
            "title": "解析失败",
            "topic": "",
            "questions": [],
            "error": "题目数据解析失败，请重新生成"
        }
