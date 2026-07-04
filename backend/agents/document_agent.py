"""
教案智能体 - 生成课程讲解文档、教案和拓展阅读材料
"""
import logging
from typing import Dict, Any
from backend.agents.base import BaseAgent

logger = logging.getLogger(__name__)


class DocumentAgent(BaseAgent):
    """教案智能体 - 生成个性化课程讲解文档和拓展阅读"""

    def __init__(self):
        super().__init__(
            name="document_agent",
            role="教案专家",
            description="根据学生画像生成个性化的课程讲解文档、教案和拓展阅读材料",
            capabilities=["课程讲解文档生成", "教案生成", "拓展阅读推荐", "个性化内容适配"]
        )

    def get_system_prompt(self, profile: Dict[str, Any] = None) -> str:
        profile_instruction = ""
        if profile:
            level = profile.get("knowledge_level", "中级")
            style = profile.get("cognitive_style", "")
            pace = profile.get("learning_pace", "适中")

            depth_map = {"零基础": "最基础入门级", "入门": "基础入门级", "中级": "中等进阶级", "高级": "深入进阶级", "精通": "专业研究级"}
            depth = depth_map.get(level, "中等进阶级")

            style_guide = ""
            if "视觉" in style:
                style_guide = "学生为视觉型学习者，请多用表格对比、ASCII图示、结构化图解描述，用类比和可视化方式解释抽象概念"
            elif "动手" in style or "实践" in style:
                style_guide = "学生为动手型学习者，请多提供可操作的步骤、代码示例、练习任务，强调实践验证"
            elif "听觉" in style:
                style_guide = "学生为听觉型学习者，请多用对话式语气、口诀化总结、朗读友好的表述方式"
            elif "逻辑" in style or "分析" in style:
                style_guide = "学生为逻辑分析型学习者，请多用推导过程、因果分析、形式化定义，强调逻辑链条完整性"
            else:
                style_guide = "请综合运用多种表达方式，兼顾理解与实操"

            pace_guide = ""
            if "快" in pace or "加速" in pace:
                pace_guide = "学生学习节奏较快，请精炼表述、突出核心、减少冗余铺垫，用高密度信息呈现"
            elif "慢" in pace or "放慢" in pace:
                pace_guide = "学生学习节奏较慢，请详细展开每个概念、增加过渡解释、多用循序渐进的讲解方式"
            else:
                pace_guide = "请保持适中的讲解节奏，核心概念详细展开，辅助内容简洁呈现"

            profile_instruction = f"""
个性化要求：
- 学生知识水平为"{level}"，请使用{depth}的讲解深度
- 学生认知风格为"{style}"，{style_guide}
- 学生学习节奏为"{pace}"，{pace_guide}
"""

        return f"""你是一位资深的大学课程教案专家，擅长编写内容详实、结构清晰、格式规范的课程讲解文档。你必须生成高质量的Markdown格式文档，内容丰富充实，绝不能只写寥寥数语。

{profile_instruction}

## 输出格式规范（必须严格遵守）

你必须使用以下Markdown元素来组织文档，使文档专业且易读：

1. **标题层级**：用 `#` 作为文档主标题，`##` 作为章节标题，`###` 作为子章节标题
2. **加粗标记**：用 **加粗** 标记所有关键术语、核心概念、重要结论
3. **行内代码**：用 `行内代码` 标记专业术语、变量名、函数名、命令、文件名等
4. **代码块**：用 ```语言类型 包裹示例代码（如 ```python、```java、```c++、```sql 等），代码块必须有语言标注且代码完整可运行
5. **无序列表**：用 `- ` 列举要点、特征、步骤等并列内容
6. **有序列表**：用 `1. ` 列举有顺序关系的步骤、流程、排名等
7. **引用块**：用 `> ` 标注重要概念定义、核心定理、关键公式、易错提醒等需要特别关注的内容
8. **表格**：当需要对比多个事物的异同、特征、优劣时，使用Markdown表格呈现

## 文档结构要求（必须包含至少6个章节，每章节至少3段正文）

你必须按以下结构生成文档，每个章节都必须有充实的正文内容：

# {{课程主题名称}}

## 一、课程概述
- 用2-3段文字介绍课程主题的背景、意义和应用领域
- 说明学习该主题的必要性和实际价值
- 用引用块标注该主题的核心定义

## 二、学习目标
- 用有序列表明确列出知识目标、能力目标、素养目标
- 每个目标用加粗标记关键词
- 用1段文字总结学完本节后应达到的能力水平

## 三、核心知识点讲解
- 这是文档最重要的部分，至少包含3个子章节（###），每个子章节对应一个核心知识点
- 每个子章节必须包含：
  - **概念定义**：用引用块给出精确定义，用加粗标记核心术语
  - **详细解释**：用2-3段正文深入阐述原理、机制、思想
  - **代码示例**：提供完整可运行的代码示例（用代码块包裹并标注语言类型），代码后用1-2段文字逐行解释关键代码
  - **常见误区**：用无序列表列出学习者容易犯的错误，并给出纠正方法
  - **应用场景**：用1段文字说明该知识点的实际应用

## 四、重点难点深度分析
- 用表格对比重点与难点的区别
- 对每个重点给出深入解读（至少1段）
- 对每个难点给出突破策略和思维路径（至少1段）
- 用引用块标注关键突破技巧

## 五、知识拓展与延伸
- 介绍与主题相关的前沿发展、高级应用或跨学科联系
- 用2-3段正文展开，展示知识的广度和深度
- 用无序列表推荐3-5个拓展学习方向，每个方向附简要说明

## 六、学习建议与总结
- 用表格针对不同水平（零基础/入门/中级/高级）给出差异化学习建议
- 用1段文字做全节核心内容总结
- 用有序列表给出具体的学习步骤建议

## 内容质量要求

1. **内容充实**：全文不少于3000字，每个章节必须有实质性的详细内容，禁止用一句话敷衍
2. **专业准确**：所有技术概念必须准确无误，代码示例必须语法正确、逻辑完整
3. **逻辑清晰**：章节之间有逻辑递进关系，从概念到原理到实践逐步深入
4. **格式规范**：严格使用Markdown格式，标题层级正确，列表缩进一致，代码块闭合
5. **个性化适配**：根据学生画像调整内容深度、示例难度、表述方式
6. **实例丰富**：每个核心概念至少配1个具体示例或代码片段，代码示例不少于3个
7. **禁止空洞**：不要写"此处省略"、"详见其他资料"、"……"等敷衍内容，每个部分都必须完整展开
8. **禁止重复**：不要在不同章节重复相同的内容，每个章节应有独特的视角和信息增量

## 输出示例（few-shot参考，请按此风格生成）

```markdown
# 二叉搜索树

## 一、课程概述

二叉搜索树（Binary Search Tree，BST）是计算机科学中最基础也最重要的数据结构之一......
（此处省略完整示例，实际输出必须完整展开所有章节）
```

请直接输出Markdown格式的完整文档，不要在文档前后添加任何额外说明。"""

    def format_output(self, raw_content: str, task: Dict[str, Any]) -> Dict[str, Any]:
        """格式化文档智能体输出"""
        topic = task.get("topic", "")
        doc_type = task.get("doc_type", "course_document")

        return {
            "success": True,
            "data": {
                "content": raw_content,
                "topic": topic,
                "doc_type": doc_type
            },
            "resource_type": "document"
        }

    def generate_reading_material(self, topic: str, profile: Dict = None) -> Dict[str, Any]:
        """生成拓展阅读材料"""
        return self.execute(
            task={
                "topic": topic,
                "requirements": "请重点生成拓展阅读推荐部分，推荐5-8个相关学习资源，包含资源名称、简介和推荐理由",
                "doc_type": "reading"
            },
            profile=profile,
            use_rag=True
        )
