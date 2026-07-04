"""
审核智能体 - 审核其他智能体生成内容的质量、准确性和画像匹配度
输出审核意见、修改建议和质量评分
"""
import json
import re
import logging
from typing import Dict, Any, List
from backend.agents.base import BaseAgent

logger = logging.getLogger(__name__)


class ReviewAgent(BaseAgent):
    """审核智能体 - 资源质量审核"""

    def __init__(self):
        super().__init__(
            name="review_agent",
            role="质量审核员",
            description="审核其他智能体生成的学习资源，评估内容质量、准确性和与学生画像的匹配度，提供修改建议",
            capabilities=["内容审核", "质量评估", "准确性检查", "画像匹配度评估"]
        )

    def get_system_prompt(self, profile: Dict[str, Any] = None) -> str:
        profile_instruction = ""
        if profile:
            level = profile.get("knowledge_level", "中级")
            style = profile.get("cognitive_style", "")
            weak_points = profile.get("weak_points", [])

            profile_instruction = f"""
学生画像参考：
- 知识水平：{level}
- 认知风格：{style}
- 薄弱点：{', '.join(weak_points) if weak_points else '暂无'}

审核时请特别关注：
1. 内容难度是否匹配学生知识水平
2. 内容呈现方式是否适合学生认知风格
3. 是否充分覆盖了学生的薄弱知识点
"""

        return f"""你是一位严格但公正的学习资源质量审核员。你需要审核其他智能体生成的学习资源，评估其质量并给出改进建议。

{profile_instruction}

## 审核维度

1. **内容准确性**（权重30%）：知识点是否正确、有无事实性错误
2. **内容完整性**（权重25%）：是否覆盖了主题的核心要点、有无遗漏
3. **画像匹配度**（权重25%）：内容难度、呈现方式是否匹配学生画像
4. **表达清晰度**（权重10%）：语言是否通顺、逻辑是否清晰
5. **格式规范性**（权重10%）：格式是否规范、结构是否合理

## 评分标准

- 90-100分：优秀，无需修改
- 75-89分：良好，有少量改进空间
- 60-74分：合格，需要部分修改
- 60分以下：不合格，需要重新生成

## 输出格式

你必须输出以下JSON格式（用```json和```包裹）：

```json
{{
  "overall_score": 85,
  "overall_level": "良好",
  "dimensions": {{
    "accuracy": {{
      "score": 90,
      "comment": "知识点准确，未发现事实性错误",
      "issues": []
    }},
    "completeness": {{
      "score": 80,
      "comment": "核心要点覆盖完整，但缺少XX方面的内容",
      "issues": ["缺少XX方面的内容"]
    }},
    "profile_match": {{
      "score": 85,
      "comment": "难度适中，匹配学生水平",
      "issues": []
    }},
    "clarity": {{
      "score": 88,
      "comment": "表达清晰，逻辑通顺",
      "issues": []
    }},
    "format": {{
      "score": 82,
      "comment": "格式规范，结构合理",
      "issues": ["部分代码缩进不一致"]
    }}
  }},
  "suggestions": [
    {{
      "priority": "high|medium|low",
      "target": "针对的资源类型",
      "description": "具体修改建议",
      "reason": "修改原因"
    }}
  ],
  "need_regenerate": false,
  "regenerate_targets": []
}}
```

## 审核原则

1. 严格把关内容准确性，发现事实性错误必须标记
2. 关注画像匹配度，确保个性化效果
3. 建议要具体可操作，不要泛泛而谈
4. 评分在75分以上时，need_regenerate应为false
5. 评分在60分以下时，need_regenerate应为true，并列出需要重新生成的资源

请对提供的资源内容进行审核。"""

    def format_output(self, raw_content: str, task: Dict[str, Any] = None) -> Dict[str, Any]:
        """格式化审核智能体输出"""
        review = self._extract_review(raw_content)

        return {
            "success": True,
            "data": {
                "content": raw_content,
                "review": review,
                "overall_score": review.get("overall_score", 0) if review else 0,
                "need_regenerate": review.get("need_regenerate", False) if review else False,
                "suggestion_count": len(review.get("suggestions", [])) if review else 0
            },
            "resource_type": "review"
        }

    def _extract_review(self, content: str) -> Dict[str, Any]:
        """从模型输出中提取审核结果JSON"""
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
                if candidate.startswith("{") and "overall_score" in candidate:
                    json_str = candidate

            if json_str is None:
                brace_pattern = re.compile(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', re.DOTALL)
                for match in brace_pattern.finditer(content):
                    candidate = match.group(0)
                    if '"overall_score"' in candidate and '"dimensions"' in candidate:
                        json_str = candidate
                        break

            if json_str:
                review = json.loads(json_str)
                if "overall_score" in review:
                    return review

        except (json.JSONDecodeError, ValueError) as e:
            logger.warning(f"审核结果JSON提取失败: {e}")

        # 返回默认审核结果
        return {
            "overall_score": 75,
            "overall_level": "合格",
            "dimensions": {
                "accuracy": {"score": 75, "comment": "无法解析审核结果，使用默认评分", "issues": []},
                "completeness": {"score": 75, "comment": "无法解析审核结果", "issues": []},
                "profile_match": {"score": 75, "comment": "无法解析审核结果", "issues": []},
                "clarity": {"score": 75, "comment": "无法解析审核结果", "issues": []},
                "format": {"score": 75, "comment": "无法解析审核结果", "issues": []}
            },
            "suggestions": [],
            "need_regenerate": False,
            "regenerate_targets": []
        }

    def build_review_prompt(self, resources: Dict[str, Any], profile: Dict[str, Any] = None) -> str:
        """
        构建审核提示词

        Args:
            resources: 各Agent生成的资源数据
            profile: 学生画像

        Returns:
            str: 审核提示词
        """
        resource_descriptions = []
        for agent_name, resource_data in resources.items():
            if isinstance(resource_data, dict) and resource_data.get("success"):
                content = resource_data.get("data", {}).get("content", "")
                resource_type = resource_data.get("resource_type", "unknown")
                # 截取前1000字避免过长
                content_preview = content[:1000] + "..." if len(content) > 1000 else content
                resource_descriptions.append(
                    f"### {agent_name}（{resource_type}）\n{content_preview}"
                )

        resources_text = "\n\n".join(resource_descriptions) if resource_descriptions else "无资源数据"

        return f"""请审核以下学习资源：

{resources_text}

请按照审核维度逐一评估，给出评分和改进建议。"""
